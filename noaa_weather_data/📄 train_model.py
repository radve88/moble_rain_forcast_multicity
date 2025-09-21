import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score
import joblib

# 1. Load your CSV (make sure weather_data.csv exists in same folder)
df = pd.read_csv("weather_data.csv")

# 2. Select features (adjust if your CSV has different column names)
# Example expected columns: temp, humidity, pressure, wind, cloud, rain_label
features = ["temp", "humidity", "pressure", "wind", "cloud"]
X = df[features]
y = df["rain_label"]

# 3. Train/test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# 4. Train model (Random Forest → simple & effective)
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# 5. Evaluate
y_pred = model.predict(X_test)
print("✅ Model training complete")
print("Accuracy:", accuracy_score(y_test, y_pred))
print("\nClassification Report:\n", classification_report(y_test, y_pred))

# 6. Save model
joblib.dump(model, "rain_model.pkl")
print("💾 Model saved as rain_model.pkl")
