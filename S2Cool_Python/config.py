# config.py

# Serial port of the Arduino Uno
# Check in Arduino IDE: Tools → Port
SERIAL_PORT = "COM4"

# Must match Serial.begin() in Arduino code
BAUD_RATE = 9600

# Reserved placeholder (seconds); the serial reader loop is driven by incoming data
UPDATE_INTERVAL = 1

# Legacy temperature thresholds (°C), reserved for future use.
# Active fan recommendation thresholds are defined in analysis.py.
COOL_LIMIT = 24
COMFORT_LIMIT = 28
HOT_LIMIT = 31