import serial

try:
    ser = serial.Serial("COM3", 115200, timeout=1)
    print("COM3 opened successfully")
    ser.close()
except Exception as e:
    print(e)