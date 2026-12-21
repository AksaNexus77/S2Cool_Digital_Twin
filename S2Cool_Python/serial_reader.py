#!/usr/bin/env python
# coding: utf-8

import math
import threading
import time

import serial

import config
from analysis import analyze_temperature
from models import room


FAN_SETTINGS = {"OFF", "LOW", "MEDIUM", "HIGH"}
ser = None


def parse_temperature(value):
    try:
        temperature = float(value)
    except ValueError:
        return None

    if math.isfinite(temperature) and -55.0 <= temperature <= 125.0:
        return temperature

    return None


def normalize_fan_speed(speed):
    speed = speed.strip().upper()
    return "MEDIUM" if speed == "MED" else speed


def clear_temperature_readings(status):
    room.recommended_fan_speed = ""
    room.sensor_1_temperature = None
    room.sensor_2_temperature = None
    room.average_temperature = None
    room.temperature = None
    room.status = status


def read_serial():
    while True:
        try:
            line = ser.readline().decode("ascii", errors="replace").strip()
        except (serial.SerialException, OSError) as error:
            clear_temperature_readings("Arduino disconnected")
            room.current_fan_speed = ""
            print(f"Arduino connection lost: {error}")
            return

        if not line:
            continue

        # Expected: average,humidity,current fan,sensor 1,sensor 2
        fields = [field.strip() for field in line.split(",")]
        if len(fields) != 5:
            print(f"Ignoring unexpected serial line: {line}")
            continue

        average_text, humidity_text, speed_text, sensor1_text, sensor2_text = fields

        current_speed = normalize_fan_speed(speed_text)
        if current_speed not in FAN_SETTINGS:
            print(f"Ignoring unknown fan setting: {speed_text}")
            continue

        try:
            humidity = float(humidity_text)
        except ValueError:
            print(f"Ignoring invalid humidity field: {humidity_text}")
            continue

        sensor1 = parse_temperature(sensor1_text)
        sensor2 = parse_temperature(sensor2_text)
        average = parse_temperature(average_text)

        if sensor1 is None or sensor2 is None or average is None:
            room.recommended_fan_speed = ""
            average = None
            status = "Waiting for both temperature sensors"
            recommended_speed = ""
        else:
            status, recommendation = analyze_temperature(average)
            recommended_speed = normalize_fan_speed(recommendation or "")

        room.sensor_1_temperature = sensor1
        room.sensor_2_temperature = sensor2
        room.average_temperature = average
        room.temperature = average
        room.humidity = humidity  # Arduino sends 0.00 as a placeholder.
        room.status = status
        room.current_fan_speed = current_speed
        room.recommended_fan_speed = recommended_speed

        print(
            f"Sensor 1: {sensor1} °C | Sensor 2: {sensor2} °C | "
            f"Average: {average} °C | Current: {current_speed} | "
            f"Recommended: {recommended_speed or '—'}"
        )


def send_fan_command(speed):
    if not isinstance(speed, str):
        return False

    speed = normalize_fan_speed(speed)
    if speed not in FAN_SETTINGS or ser is None or not ser.is_open:
        return False

    try:
        ser.write(f"{speed}\n".encode("ascii"))
        ser.flush()
    except (serial.SerialException, OSError) as error:
        print(f"Could not send fan command: {error}")
        return False

    print(f"Fan command sent: {speed}")
    return True


def start_serial():
    global ser

    if ser is not None and ser.is_open:
        return

    clear_temperature_readings("Waiting for Arduino data")
    room.current_fan_speed = ""

    ser = serial.Serial(
        config.SERIAL_PORT,
        config.BAUD_RATE,
        timeout=1,
        write_timeout=1,
    )

    # The Uno can reset when Python opens the serial port.
    time.sleep(2)
    threading.Thread(target=read_serial, daemon=True).start()