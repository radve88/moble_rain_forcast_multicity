from flask import Flask, request, jsonify
import joblib
import numpy as np

app = Flask(__name__)

# Load your trained model (saved earlier with joblib)
model = joblib.load("rain_model.pkl")  

@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.get_json()

        # Extract features (ensure order matches training)
        features = [
            data["temp"],
            data["humidity"],
            data["pressure"],
            data["wind"],
            data["cloud"]
        ]

        # Reshape for sklearn model
        X = np.array(features).reshape(1, -1)

        prediction = model.predict(X)[0]  # 0 or 1
        label = "Rain" if prediction == 1 else "No Rain"

        return jsonify({"prediction": label})

    except Exception as e:
        return jsonify({"error": str(e)}), 400


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
