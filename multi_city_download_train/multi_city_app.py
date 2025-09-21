from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import numpy as np
import requests
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for Flutter web calls

# Base directory for pickle files
MODEL_DIR = "."

def load_model(city: str):
    """Load the pickle model for a given city."""
    filename = f"rain_model_{city.lower()}.pkl"
    path = os.path.join(MODEL_DIR, filename)

    if not os.path.exists(path):
        raise FileNotFoundError(f"No model found for city: {city}")

    return joblib.load(path)

@app.route("/predict", methods=["POST"])
def predict():
    """Manual prediction: user posts city + weather features."""
    try:
        data = request.get_json()

        city = data.get("city", "rajkot")  # default = Rajkot
        model = load_model(city)

        features = [
            data["temp"],
            data["humidity"],
            data["pressure"],
            data["wind"],
            data["cloud"],
        ]

        X = np.array(features).reshape(1, -1)
        prediction = model.predict(X)[0]
        label = "Rain" if prediction == 1 else "No Rain"

        return jsonify({"city": city, "prediction": label})

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/forecast", methods=["GET"])
def forecast():
    """Fetch weather from Open-Meteo and predict rain for a given city."""
    try:
        city = request.args.get("city", "rajkot")
        lat = request.args.get("lat", default="22.3")
        lon = request.args.get("lon", default="70.8")

        model = load_model(city)

        url = (
            "https://api.open-meteo.com/v1/forecast?"
            f"latitude={lat}&longitude={lon}&hourly="
            "temperature_2m,relative_humidity_2m,surface_pressure,cloudcover,windspeed_10m"
        )
        response = requests.get(url)
        data = response.json()

        if "hourly" not in data:
            return jsonify({"error": "Invalid API response", "details": data}), 400

        # Use the first hour’s forecast
        features = {
            "temp": data["hourly"]["temperature_2m"][0],
            "humidity": data["hourly"]["relative_humidity_2m"][0],
            "pressure": data["hourly"]["surface_pressure"][0],
            "wind": data["hourly"]["windspeed_10m"][0],
            "cloud": data["hourly"]["cloudcover"][0],
        }

        X = np.array(list(features.values())).reshape(1, -1)
        prediction = model.predict(X)[0]
        label = "Rain" if prediction == 1 else "No Rain"

        return jsonify({
            "city": city,
            "location": {"lat": lat, "lon": lon},
            "weather": features,
            "prediction": label
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
