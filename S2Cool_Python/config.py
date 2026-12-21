# config.py

# Serial port of the Arduino Uno
# Check in Arduino IDE: Tools → Port
SERIAL_PORT = "COM4"

# Must match Serial.begin() in Arduino code
BAUD_RATE = 9600

# Flask update interval (seconds)
UPDATE_INTERVAL = 1

# Temperature thresholds (°C)
COOL_LIMIT = 24
COMFORT_LIMIT = 28
HOT_LIMIT = 31