#!/usr/bin/env python
# coding: utf-8

from flask import Flask, jsonify, request

from models import room

# Testing mode
#from serial_readerTest import start_serial, send_fan_command

# For real Arduino later use:
from serial_reader import start_serial, send_fan_command

app = Flask(__name__)

# Start background serial/simulation thread
start_serial()


@app.route("/")
def home():
    return "Room Digital Twin API Running"


# ---------------------------------------
# Send current room data to Unity
# ---------------------------------------
@app.route("/data")
def get_data():
    return jsonify({
        "temperature": room.temperature,
        "humidity": room.humidity,
        "status": room.status,
        "sensor1Temperature": getattr(room, "sensor_1_temperature", None),
        "sensor2Temperature": getattr(room, "sensor_2_temperature", None),
        "averageTemperature": getattr(room, "average_temperature", None),
        "recommendedFanSpeed": room.recommended_fan_speed,
        "currentFanSpeed": room.current_fan_speed,
    })


# ---------------------------------------
# Receive fan speed from Unity
# ---------------------------------------
@app.route("/updateFan", methods=["POST"])
def update_fan():

    data = request.get_json()

    if data is None or "fanSpeed" not in data:
        return jsonify({
            "success": False,
            "message": "fanSpeed not provided"
        }), 400

    speed = data["fanSpeed"]

    print("\n================================")
    print("Received from Unity :", speed)
    print("================================")

    success = send_fan_command(speed)

    return jsonify({
        "success": success,
        "currentFanSpeed": room.current_fan_speed
    })


# ---------------------------------------
# Run Flask Server
# ---------------------------------------
if __name__ == "__main__":

    print("===================================")
    print("Flask server starting...")
    print("Home URL      : http://127.0.0.1:5000/")
    print("Data URL      : http://127.0.0.1:5000/data")
    print("UpdateFan URL : http://127.0.0.1:5000/updateFan")
    print("===================================")
    
    app.run(host="0.0.0.0", port=5000)