#!/usr/bin/env python
# coding: utf-8

import threading
import time

from models import room
from analysis import analyze_temperature


def simulate_sensor():
    average_temperature = 22.0
    room.current_fan_speed = "LOW"

    while True:
        # Simulate two sensors with a 2 °C difference.
        sensor_1_temperature = average_temperature - 1.0
        sensor_2_temperature = average_temperature + 1.0
        average = (sensor_1_temperature + sensor_2_temperature) / 2.0

        status, recommended_fan_speed = analyze_temperature(average)

        room.sensor_1_temperature = sensor_1_temperature
        room.sensor_2_temperature = sensor_2_temperature
        room.average_temperature = average

        # Keep the existing /data temperature field usable during testing.
        room.temperature = average
        room.humidity = 60
        room.status = status
        room.recommended_fan_speed = recommended_fan_speed

        print("\n--------------------------------")
        print(f"Sensor 1            : {sensor_1_temperature:.1f} °C")
        print(f"Sensor 2            : {sensor_2_temperature:.1f} °C")
        print(f"Average Temperature : {average:.1f} °C")
        print(f"Status              : {status}")
        print(f"Recommended Fan     : {recommended_fan_speed}")
        print(f"Current Fan Setting : {room.current_fan_speed}")
        print("--------------------------------")

        average_temperature += 1.0
        if average_temperature > 42.0:
            average_temperature = 22.0

        time.sleep(8)


def send_fan_command(speed):
    if not isinstance(speed, str):
        return False

    speed = speed.strip().upper()
    if speed not in {"OFF", "LOW", "MEDIUM", "HIGH"}:
        return False

    print(f"\nCommand received for both fans: {speed}")

    time.sleep(1)
    room.current_fan_speed = speed

    print(f"Current setting for both fans: {room.current_fan_speed}")
    return True


def start_serial():
    thread = threading.Thread(target=simulate_sensor, daemon=True)
    thread.start()


def stop_serial():
    # Retained for compatibility with the existing test module.
    # The background thread exits when the Python process exits.
    pass