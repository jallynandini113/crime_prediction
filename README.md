# 🔍 CrimeSight — Crime Hotspot Prediction
A beginner-friendly machine learning project built with Flask, Random Forest, and Chart.js.

---

## 📁 Folder Structure
```
crime_prediction/
│
├── app.py                  ← Flask web server (main file)
│
├── model/
│   ├── train_model.py      ← Trains and saves the ML model
│   ├── crime_model.pkl     ← Saved ML model (created after training)
│   └── label_encoder.pkl   ← Saved label encoder (created after training)
│
├── data/
│   └── crime_data.csv      ← Crime dataset (CSV file)
│
├── templates/
│   └── index.html          ← Main dashboard HTML page
│
├── static/
│   ├── css/style.css       ← Styling for the dashboard
│   └── js/main.js          ← Charts and prediction logic
│
├── requirements.txt        ← Python packages needed
└── README.md               ← This file
```

---

## 🚀 Step-by-Step Setup

### Step 1 — Install Python
Make sure Python 3.8 or higher is installed.
Check by running: `python --version`

### Step 2 — Open Terminal / Command Prompt
Navigate into the project folder:
```bash
cd crime_prediction
```

### Step 3 — Install Required Packages
```bash
pip install -r requirements.txt
```
This installs Flask, pandas, and scikit-learn.

### Step 4 — Train the ML Model
```bash
python model/train_model.py
```
You will see output like:
```
✅ Loaded dataset: 150 rows
✅ Model trained! Accuracy: 82.5%
✅ Model saved to model/crime_model.pkl
```

### Step 5 — Run the Flask App
```bash
python app.py
```
You will see:
```
 * Running on http://127.0.0.1:5000
```

### Step 6 — Open the Dashboard
Open your browser and go to:
```
http://127.0.0.1:5000
```

---

## 🎯 How to Use the Dashboard

1. **Stats Cards** — See total crimes, unique types, arrest rate
2. **Predict Section** — Enter hour, day, month, district, and coordinates → click "Run Prediction"
3. **Analytics Charts** — View crime distribution, hourly trends, daily patterns, arrest rates
4. **Hotspots Table** — See the top 30 crime hotspot locations

---

## 🧠 How It Works (Simple Explanation)

```
CSV Data → Clean Data → Train Random Forest Model → Save Model
                                                         ↓
User Input → Flask App → Load Model → Predict Crime Type → Show Result
```

1. **Random Forest** = Many decision trees voting together → more accurate
2. **Features used**: Hour, Day of Week, Month, Latitude, Longitude, District
3. **Target**: Crime Type (THEFT, BATTERY, ASSAULT, ROBBERY, BURGLARY)

---

## ❓ Common Errors & Fixes

| Error | Fix |
|-------|-----|
| `ModuleNotFoundError: flask` | Run `pip install -r requirements.txt` |
| `FileNotFoundError: crime_model.pkl` | Run `python model/train_model.py` first |
| Port already in use | Change port: `app.run(port=5001)` in app.py |
| `Address already in use` | Stop any other Flask apps running |

---

## 🎓 Technologies Used

| Tool | Purpose |
|------|---------|
| Python | Main programming language |
| Flask | Web framework (backend) |
| scikit-learn | Machine learning (Random Forest) |
| pandas | Data loading and processing |
| Chart.js | Interactive charts (frontend) |
| HTML + CSS | Dashboard design |

---

## 📊 Dataset Columns Explained

| Column | Meaning |
|--------|---------|
| hour | Hour when crime occurred (0–23) |
| day_of_week | Day (0=Sunday, 6=Saturday) |
| month | Month (1–12) |
| latitude | Location latitude |
| longitude | Location longitude |
| district | Police district (1–10) |
| crime_type | Type of crime (target to predict) |
| arrest | Whether arrest was made (1=Yes, 0=No) |
