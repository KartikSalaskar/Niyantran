from flask import Flask, request, jsonify
from flask_cors import CORS
from model_loader import predict_flood
import csv
from datetime import datetime
import pandas as pd
import os

app = Flask(__name__)
CORS(app)  # allow frontend access

DATA_FILE = "../data_logs/sensor_data.csv"

# ---------- Ensure CSV has header ----------
if not os.path.exists(DATA_FILE):
    with open(DATA_FILE, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["time", "rain", "water_level", "temperature", "humidity", "risk"])

# ---------- PREDICT ENDPOINT ----------
@app.route('/predict', methods=['POST'])
def predict():

    data = request.get_json()

    rain = data['rain']
    water = data['waterLevel']
    temp = data['temp']
    humidity = data['humidity']

    risk = predict_flood(rain, water, temp, humidity)

    # save to CSV
    with open(DATA_FILE, 'a', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([datetime.now(), rain, water, temp, humidity, risk])

    return jsonify({
        "rain": rain,
        "water_level": water,
        "temperature": temp,
        "humidity": humidity,
        "risk": risk
    })


# ---------- GET LATEST DATA ----------
@app.route('/latest', methods=['GET'])
def latest():
    try:
        df = pd.read_csv(DATA_FILE)
        last = df.iloc[-1].to_dict()
        return jsonify(last)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------- RUN SERVER ----------
if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000, debug=True)