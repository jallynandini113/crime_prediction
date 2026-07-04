import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from sklearn.preprocessing import LabelEncoder
import pickle
import os

def train_and_save_model():
    # ── 1. Load the CSV dataset ──────────────────────────────────────────────
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_path = os.path.join(base_dir, "data", "crime_data.csv")
    df = pd.read_csv(data_path)

    print(f"✅ Loaded dataset: {len(df)} rows")
    print(f"   Columns: {list(df.columns)}")

    # ── 2. Select features & target ──────────────────────────────────────────
    features = ["hour", "day_of_week", "month", "latitude", "longitude", "district"]
    target   = "crime_type"

    X = df[features]
    y = df[target]

    # ── 3. Encode the target labels (THEFT → 0, BATTERY → 1 …) ──────────────
    encoder = LabelEncoder()
    y_encoded = encoder.fit_transform(y)
    print(f"   Crime types found: {list(encoder.classes_)}")

    # ── 4. Split into train / test sets ──────────────────────────────────────
    X_train, X_test, y_train, y_test = train_test_split(
        X, y_encoded, test_size=0.2, random_state=42
    )

    # ── 5. Train the Random Forest model ─────────────────────────────────────
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    # ── 6. Evaluate accuracy ──────────────────────────────────────────────────
    predictions = model.predict(X_test)
    accuracy    = accuracy_score(y_test, predictions)
    print(f"✅ Model trained! Accuracy: {accuracy * 100:.1f}%")

    # ── 7. Save model + encoder to disk ──────────────────────────────────────
    model_dir = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(model_dir, "crime_model.pkl"), "wb") as f:
        pickle.dump(model, f)
    with open(os.path.join(model_dir, "label_encoder.pkl"), "wb") as f:
        pickle.dump(encoder, f)

    print("✅ Model saved to model/crime_model.pkl")
    print("✅ Encoder saved to model/label_encoder.pkl")
    return accuracy, list(encoder.classes_)


if __name__ == "__main__":
    train_and_save_model()
