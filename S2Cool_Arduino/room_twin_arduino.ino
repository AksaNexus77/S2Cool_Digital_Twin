#include <OneWire.h>
#include <DallasTemperature.h>

const uint8_t ONE_WIRE_BUS = 2;
const uint8_t FAN_TACH_PIN = 3;
const uint8_t FAN_PWM_PIN = 9;

const uint8_t ENB = 10;
const uint8_t IN3 = 6;
const uint8_t IN4 = 5;

const int FAN_OFF = 0;
const int FAN_LOW = 200;
const int FAN_MED = 225;
const int FAN_HIGH = 255;

const float HEATER_ON_BELOW = 29.9;
const float HEATER_OFF_ABOVE = 35.0;
const float HEATER_SAFETY_CUTOFF = 40.0;

const unsigned long SEND_INTERVAL = 2000;

OneWire oneWire(ONE_WIRE_BUS);
DallasTemperature sensors(&oneWire);

DeviceAddress sensor1Address;
DeviceAddress sensor2Address;
bool sensor1Found = false;
bool sensor2Found = false;

String currentFanSpeed = "OFF";
bool heaterOn = false;
bool manualHeaterOverride = false;
unsigned long lastSendTime = 0;

void setup() {
  Serial.begin(9600);
  Serial.setTimeout(100);

  pinMode(FAN_PWM_PIN, OUTPUT);
  pinMode(FAN_TACH_PIN, INPUT_PULLUP);
  setFanSpeed("OFF");

  pinMode(ENB, OUTPUT);
  pinMode(IN3, OUTPUT);
  pinMode(IN4, OUTPUT);
  setHeater(false);
  digitalWrite(IN3, HIGH);
  digitalWrite(IN4, LOW);

  sensors.begin();

  // Discover the addresses at startup, then read each probe by address.
  sensor1Found = sensors.getAddress(sensor1Address, 0);
  sensor2Found = sensors.getAddress(sensor2Address, 1);
}

void loop() {
  if (millis() - lastSendTime < SEND_INTERVAL) {
    return;
  }
  lastSendTime = millis();

  sensors.requestTemperatures();

  float sensor1C = sensor1Found
      ? sensors.getTempC(sensor1Address)
      : DEVICE_DISCONNECTED_C;

  float sensor2C = sensor2Found
      ? sensors.getTempC(sensor2Address)
      : DEVICE_DISCONNECTED_C;

  bool bothValid = isValidTemperature(sensor1C) &&
                   isValidTemperature(sensor2C);

  float averageC = bothValid
      ? (sensor1C + sensor2C) / 2.0f
      : DEVICE_DISCONNECTED_C;

  // The average controls normal heating. Either probe can trip the cutoff.
  bool heaterAllowed = bothValid &&
                       sensor1C < HEATER_SAFETY_CUTOFF &&
                       sensor2C < HEATER_SAFETY_CUTOFF;

  if (Serial.available()) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();
    cmd.toUpperCase();

    if (cmd == "HEATON") {
      manualHeaterOverride = heaterAllowed;
      setHeater(heaterAllowed);
    } else if (cmd == "HEATOFF") {
      manualHeaterOverride = true;
      setHeater(false);
    } else if (cmd == "HEATAUTO") {
      manualHeaterOverride = false;
    } else {
      setFanSpeed(cmd);
    }
  }

  if (!heaterAllowed) {
    setHeater(false);
    manualHeaterOverride = false;
  } else if (!manualHeaterOverride) {
    if (averageC < HEATER_ON_BELOW) {
      setHeater(true);
    } else if (averageC > HEATER_OFF_ABOVE) {
      setHeater(false);
    }
  }

  printTemperature(averageC);
  Serial.print(F(",0.00,"));
  Serial.print(currentFanSpeed);
  Serial.print(',');
  printTemperature(sensor1C);
  Serial.print(',');
  printTemperature(sensor2C);
  Serial.println();
}

bool isValidTemperature(float temperatureC) {
  return temperatureC >= -55.0f && temperatureC <= 125.0f;
}

void printTemperature(float temperatureC) {
  if (isValidTemperature(temperatureC)) {
    Serial.print(temperatureC, 2);
  } else {
    Serial.print(F("NA"));
  }
}

void setFanSpeed(String speed) {
  if (speed == "MED") {
    speed = "MEDIUM";
  }

  int pwmValue;
  if (speed == "OFF") {
    pwmValue = FAN_OFF;
  } else if (speed == "LOW") {
    pwmValue = FAN_LOW;
  } else if (speed == "MEDIUM") {
    pwmValue = FAN_MED;
  } else if (speed == "HIGH") {
    pwmValue = FAN_HIGH;
  } else {
    return;
  }

  analogWrite(FAN_PWM_PIN, pwmValue);
  currentFanSpeed = speed;
}

void setHeater(bool on) {
  heaterOn = on;
  digitalWrite(ENB, heaterOn ? HIGH : LOW);
}