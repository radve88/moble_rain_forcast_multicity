import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
import joblib
import matplotlib.pyplot as plt
import os

# --------------------------
# Config
# --------------------------
MODEL_DIR = "."
DATA_DIR = "data"
CITIES = ["rajkot", "mumbai", "delhi", "ahmedabad"]

# --------------------------
# Helper: Train + Save Model
# --------------------------
def train_city_model(city, filepath):
    print(f"\n📍 Training model for {city}...")

    # Check if file exists
    if not os.path.exists(filepath):
        print(f"⚠️ Skipping {city}: file not found")
        return

    # Load dataset
    df = pd.read_csv(filepath)

    # Skip if dataset is empty or too small
    if df.empty or len(df) < 100:
        print(f"⚠️ Skipping {city}: insufficient data ({len(df)} rows)")
        return

    # Features + target
    if not all(col in df.columns for col in ["temp","humidity","pressure","wind","cloud","rain"]):
        print(f"⚠️ Skipping {city}: missing required columns")
        return

    X = df[["temp", "humidity", "pressure", "wind", "cloud"]]
    y = df["rain"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    # Evaluate
    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"✅ {city} model accuracy: {acc:.2f}")

    # Save model
    out_path = os.path.join(MODEL_DIR, f"rain_model_{city}.pkl")
    joblib.dump(model, out_path)
    print(f"💾 Saved {out_path}")

    # Scatter plot (diagnostic)
    plt.scatter(y_test, y_pred, alpha=0.5)
    plt.xlabel("Actual Rain (0=No, 1=Yes)")
    plt.ylabel("Predicted Rain (0=No, 1=Yes)")
    plt.title(f"{city.title()} Model Fitting")
    plt.savefig(f"{city}_fit_plot.png")
    plt.close()

# --------------------------
# Train for all cities
# --------------------------
if __name__ == "__main__":
    for city in CITIES:
        filepath = os.path.join(DATA_DIR, f"{city}_weather.csv")
        train_city_model(city, filepath)
