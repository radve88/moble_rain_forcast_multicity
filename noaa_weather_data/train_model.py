import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
import joblib

# --------------------------
# Step 1: Generate dummy weather dataset
# --------------------------
np.random.seed(42)
N = 1000

data = {
    "temp": np.random.uniform(15, 40, N),          # Celsius
    "humidity": np.random.uniform(30, 100, N),     # %
    "pressure": np.random.uniform(990, 1025, N),   # hPa
    "wind": np.random.uniform(0, 40, N),           # km/h
    "cloud": np.random.uniform(0, 100, N),         # %
}

df = pd.DataFrame(data)

# Rule-based label: Rain if high humidity + high clouds + low pressure
df["rain"] = ((df["humidity"] > 70) & (df["cloud"] > 60) & (df["pressure"] < 1010)).astype(int)

# --------------------------
# Step 2: Train/Test Split
# --------------------------
X = df[["temp", "humidity", "pressure", "wind", "cloud"]]
y = df["rain"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# --------------------------
# Step 3: Train Model
# --------------------------
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# --------------------------
# Step 4: Evaluate
# --------------------------
y_pred = model.predict(X_test)
acc = accuracy_score(y_test, y_pred)
print(f"Model Accuracy: {acc:.2f}")

# --------------------------
# Step 5: Save Model
# --------------------------
joblib.dump(model, "rain_model.pkl")
print("✅ Model saved as rain_model.pkl")
