from flask import Flask, request, jsonify
import joblib
import pandas as pd

# Load trained model
MODEL_PATH = "rain_model.pkl"
model = joblib.load(MODEL_PATH)

app = Flask(__name__)

@app.route("/")
def home():
    return {"message": "Rain Prediction API is running 🚀"}

@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.json  # JSON from Flutter or Postman
        # Expecting keys: temp, humidity, pressure, wind, cloud
        features = pd.DataFrame([data])  # wrap in list for single sample
        prediction = model.predict(features)[0]
        
        result = "Rain" if prediction == 1 else "No Rain"
        return jsonify({
            "input": data,
            "prediction": result
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 400

if __name__ == "__main__":
    # Run locally on port 5000
    app.run(host="0.0.0.0", port=5000, debug=True)
