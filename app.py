from flask import Flask, render_template, request, jsonify
import pandas as pd
import pickle, os, json
from collections import Counter

app = Flask(__name__)

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "model", "crime_model.pkl")
ENC_PATH   = os.path.join(BASE_DIR, "model", "label_encoder.pkl")
DATA_PATH  = os.path.join(BASE_DIR, "data",  "crime_data.csv")

# ── Load model + encoder (train first if missing) ────────────────────────────
def load_model():
    if not os.path.exists(MODEL_PATH):
        print("Model not found — training now…")
        from model.train_model import train_and_save_model
        train_and_save_model()
    with open(MODEL_PATH, "rb") as f:
        model = pickle.load(f)
    with open(ENC_PATH, "rb") as f:
        encoder = pickle.load(f)
    return model, encoder

model, encoder = load_model()

# ── Load dataset for charts ───────────────────────────────────────────────────
df = pd.read_csv(DATA_PATH)

# ──────────────────────────────────────────────────────────────────────────────
# ROUTES
# ──────────────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    """Main dashboard page."""
    total_crimes   = len(df)
    unique_types   = df["crime_type"].nunique()
    arrest_rate    = round(df["arrest"].mean() * 100, 1)
    top_crime      = df["crime_type"].value_counts().idxmax()
    return render_template(
        "index.html",
        total_crimes=total_crimes,
        unique_types=unique_types,
        arrest_rate=arrest_rate,
        top_crime=top_crime,
    )


@app.route("/predict", methods=["POST"])
def predict():
    """Receive form data and return a crime type prediction."""
    try:
        hour       = int(request.form["hour"])
        day        = int(request.form["day"])
        month      = int(request.form["month"])
        latitude   = float(request.form["latitude"])
        longitude  = float(request.form["longitude"])
        district   = int(request.form["district"])

        features   = [[hour, day, month, latitude, longitude, district]]
        pred_code  = model.predict(features)[0]
        pred_label = encoder.inverse_transform([pred_code])[0]

        # Probability of each crime type
        proba      = model.predict_proba(features)[0]
        proba_dict = {
            encoder.inverse_transform([i])[0]: round(float(p) * 100, 1)
            for i, p in enumerate(proba)
        }
        # Risk level based on crime type
        high_risk  = {"ROBBERY", "ASSAULT", "BATTERY"}
        risk_level = "HIGH" if pred_label in high_risk else "MEDIUM" if pred_label == "BURGLARY" else "LOW"

        return jsonify({
            "success"    : True,
            "prediction" : pred_label,
            "risk_level" : risk_level,
            "probabilities": proba_dict,
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})


@app.route("/chart-data")
def chart_data():
    """Return JSON data for all dashboard charts."""
    # Crime type counts
    crime_counts = df["crime_type"].value_counts().to_dict()

    # Crimes by hour
    hourly = df.groupby("hour").size().reset_index(name="count")
    hourly_data = {"hours": hourly["hour"].tolist(), "counts": hourly["count"].tolist()}

    # Crimes by day of week
    day_names = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
    daily = df.groupby("day_of_week").size().reset_index(name="count")
    daily_data = {
        "days"  : [day_names[d] for d in daily["day_of_week"].tolist()],
        "counts": daily["count"].tolist(),
    }

    # Crimes by month
    monthly = df.groupby("month").size().reset_index(name="count")
    month_names = ["", "Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    monthly_data = {
        "months": [month_names[m] for m in monthly["month"].tolist()],
        "counts": monthly["count"].tolist(),
    }

    # Arrest rate by crime type
    arrest_rate = df.groupby("crime_type")["arrest"].mean().mul(100).round(1).to_dict()

    return jsonify({
        "crime_counts" : crime_counts,
        "hourly"       : hourly_data,
        "daily"        : daily_data,
        "monthly"      : monthly_data,
        "arrest_rate"  : arrest_rate,
    })


@app.route("/hotspots")
def hotspots():
    """Return top hotspot coordinates for the heatmap."""
    hotspot_df = df.groupby(["latitude", "longitude"]).size().reset_index(name="count")
    hotspot_df = hotspot_df.nlargest(30, "count")
    return jsonify(hotspot_df.to_dict(orient="records"))


if __name__ == "__main__":
    app.run(debug=True)
