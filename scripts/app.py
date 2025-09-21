import os
import joblib
import requests
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use("Agg")   # ✅ force non-GUI backend
from io import BytesIO
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import io
from flask import send_file

# Flask app
app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.dirname(__file__)

# ---------------------------
# Utility: load model by city
# ---------------------------
def load_model(city):
    filename = os.path.join(BASE_DIR, f"rain_model_{city}.pkl")
    if not os.path.exists(filename):
        raise FileNotFoundError(f"Model file not found: {filename}")
    return joblib.load(filename)

# ---------------------------
# Root
# ---------------------------
@app.route("/", methods=["GET"])
def index():
    return jsonify({"message": "Rain Forecast API is running."})

# ---------------------------
# Prediction route
# ---------------------------
@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.get_json()
        city = data.get("city", "rajkot").lower()
        model = load_model(city)

        features = [
            data.get("temp", 0),
            data.get("humidity", 0),
            data.get("pressure", 0),
            data.get("wind", 0),
            data.get("cloud", 0),
        ]
        X = pd.DataFrame([features], columns=["temp", "humidity", "pressure", "wind", "cloud"])
        pred = model.predict(X)[0]
        label = "Rain" if pred == 1 else "No Rain"

        return jsonify({"city": city, "prediction": label})

    except Exception as e:
        return jsonify({"error": str(e)}), 400

# ---------------------------
# Forecast route (Open-Meteo + ML)
# ---------------------------
@app.route("/forecast", methods=["GET"])
def forecast():
    try:
        city = request.args.get("city", "rajkot").lower()
        lat = request.args.get("lat", "22.3")
        lon = request.args.get("lon", "70.8")

        model = load_model(city)

        url = (
            f"https://api.open-meteo.com/v1/forecast?"
            f"latitude={lat}&longitude={lon}&hourly=temperature_2m,relative_humidity_2m,"
            f"pressure_msl,cloudcover,windspeed_10m"
        )
        response = requests.get(url)
        data = response.json()

        if "hourly" not in data:
            return jsonify({"error": "Invalid API response", "details": data}), 400

        features = {
            "temp": data["hourly"]["temperature_2m"][0],
            "humidity": data["hourly"]["relative_humidity_2m"][0],
            "pressure": data["hourly"]["pressure_msl"][0],
            "wind": data["hourly"]["windspeed_10m"][0],
            "cloud": data["hourly"]["cloudcover"][0],
        }

        X = pd.DataFrame([features])
        pred = model.predict(X)[0]
        label = "Rain" if pred == 1 else "No Rain"

        return jsonify({
            "city": city,
            "weather": features,
            "prediction": label
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ---------------------------
# Plot route (scatter from CSV)
# ---------------------------
@app.route("/plot/<city>", methods=["GET"])
def plot_city(city):
    try:
        model = load_model(city)

        # Check if model has feature_importances_
        if not hasattr(model, "feature_importances_"):
            return jsonify({"error": "Model does not support feature importance"}), 400

        features = ["temp", "humidity", "pressure", "wind", "cloud"]
        importances = model.feature_importances_

        plt.figure(figsize=(6, 4))
        plt.barh(features, importances, color="skyblue")
        plt.xlabel("Importance")
        plt.title(f"Feature Importance - {city.capitalize()}")
        plt.tight_layout()

        # Save plot to memory instead of file
        img = io.BytesIO()
        plt.savefig(img, format="png")
        plt.close()
        img.seek(0)

        return send_file(img, mimetype="image/png")

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/scatter/<city>", methods=["GET"])
def scatter_city(city):
    try:
        # Load historical weather data
        data_path = os.path.join(BASE_DIR, "data", f"{city}_weather.csv")
        if not os.path.exists(data_path):
            return jsonify({"error": f"No data found for {city}"}), 404

        df = pd.read_csv(data_path)

        # Expecting columns like: temp, humidity, pressure, wind, cloud, rain
        plt.figure(figsize=(6, 4))
        plt.scatter(df["humidity"], df["temp"], 
                    c=df["rain"], cmap="coolwarm", alpha=0.6, edgecolor="k")
        plt.xlabel("Humidity (%)")
        plt.ylabel("Temperature (°C)")
        plt.title(f"Scatter Plot - {city.capitalize()} (Rain=red, No Rain=blue)")
        plt.tight_layout()

        # Stream image in memory
        img = io.BytesIO()
        plt.savefig(img, format="png")
        plt.close()
        img.seek(0)

        return send_file(img, mimetype="image/png")

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ---------------------------
# Main
# ---------------------------
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
