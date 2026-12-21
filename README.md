# S2Cool Digital Twin

An end-to-end **room cooling digital twin** built with an Arduino Uno, a Python Flask bridge, and a Unity 3D visualization.

The Arduino reads two temperature sensors, controls a 4-wire PWM fan and an L298N-driven heater, and streams live readings over serial. The Python backend turns those readings into a room state and fan recommendation, exposes a small REST API, and forwards fan commands from Unity back to the Arduino. Unity polls the API to visualize the room, the two fans, and live temperature/humidity values.

## Highlights

- Dual DS18B20 temperature sensing with per-sensor, average, and comfort-status readings
- Arduino Uno firmware with PWM fan control, L298N heater control, and a 40 °C safety cutoff
- Flask REST API (`/data`, `/updateFan`) bridging USB serial and HTTP
- Hardware-free simulator mode for developing without an Arduino
- Unity 6 room visualization with twin fans and a live temperature/humidity overlay
- Wiring guide, API reference, and prototype/team photos under `docs/`

![Unity UI](docs/screenshots/unity-ui-cropped.png)

## Documentation

- [README.md](README.md) — project overview, setup, usage, and troubleshooting
- [docs/WIRING.md](docs/WIRING.md) — hardware wiring reference, pin mapping, and safety notes
- [docs/API.md](docs/API.md) — REST API endpoints, response fields, and test commands

## Architecture

```text
+----------------------------+      USB Serial (9600 baud)      +---------------------------+
| Arduino Uno                | <------------------------------> | Python Flask backend      |
| - 2x DS18B20 temperature   |   avg,humidity,currentFan,s1,s2  | - serial_reader.py        |
| - PWM fan on pin 9         |   OFF/LOW/MEDIUM/HIGH commands   | - analysis.py / models.py |
| - Heater driver ENB/IN3/IN4|                                  | - REST API on port 5000   |
+----------------------------+                                  +-------------+-------------+
                                                                              ^
                                                                              | HTTP / JSON
                                                                              v
                                                                +---------------------------+
                                                                | Unity 6 visualization     |
                                                                | - room + twin fans        |
                                                                | - temp/humidity UI        |
                                                                | - fan speed controls      |
                                                                +---------------------------+
```

## Repository layout

```text
.
├── S2Cool_Arduino/
│   └── room_twin_arduino.ino       # Arduino Uno firmware (sensors, fan, heater)
├── S2Cool_Python/
│   ├── app.py                      # Flask REST API
│   ├── config.py                   # Serial port, baud rate, intervals, thresholds
│   ├── models.py                   # Shared in-memory RoomData state
│   ├── analysis.py                 # Temperature -> comfort status / fan speed logic
│   ├── serial_reader.py            # Real Arduino serial bridge (background thread)
│   ├── serial_readerTest.py        # Hardware-free simulator / test bridge
│   ├── test.py                     # Quick serial port diagnostic helper
│   ├── app.ipynb                   # Exploration / development notebook
│   └── run.ipynb                   # Notebook helper to launch the server
├── Assets/                         # Unity scene assets (SampleScene)
├── docs/
│   ├── API.md                      # REST API reference and request/response examples
│   ├── WIRING.md                   # Wiring reference, pin mapping, and safety notes
│   ├── photos/                     # Hardware prototype, team, and wiring reference photos
│   └── screenshots/                # Unity editor screenshots
├── requirements.txt                # Python dependencies
└── README.md
```

## Quick start

1. Wire the hardware following [docs/WIRING.md](docs/WIRING.md) — both DS18B20 sensors on D2 (with 4.7 kΩ pull-up), fan PWM on D9, L298N driver on D10/D6/D5, and a shared ground.
2. In the Arduino IDE install **OneWire** and **DallasTemperature**, open `S2Cool_Arduino/room_twin_arduino.ino`, select **Arduino Uno**, and upload.
3. Set up Python and start the API from the repository root:

   ```powershell
   py -3.13 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   cd S2Cool_Python
   ..\.venv\Scripts\python.exe app.py
   ```

4. Confirm `http://127.0.0.1:5000/data` returns JSON, then open the Unity scene `Assets/Scenes/SampleScene.unity` and press Play.

## Hardware

![Hardware prototype: two fans, breadboard, motor driver, and Arduino Uno](docs/photos/hardware-prototype.jpeg)

*Hardware prototype — two DC fans, breadboard, motor driver module, and Arduino Uno.*

![Wiring reference for the room digital twin](docs/photos/wiring-reference-cropped.jpeg)

*Wiring reference — DS18B20 sensors, L298N driver, 12 V power rail, and 4-wire fans. See [docs/WIRING.md](docs/WIRING.md) for the full pin mapping, power rail connections, and safety notes.*

| Component | Arduino pin | Notes |
| --- | --- | --- |
| DS18B20 sensor 1 | D2 | OneWire bus; VCC → 5V, GND → GND |
| DS18B20 sensor 2 | D2 | Same OneWire bus, addressed by ROM |
| DS18B20 pull-up | — | 4.7 kΩ resistor between DATA (D2) and 5V |
| Fan PWM (4-wire fan, pin 4) | D9 | OFF=0, LOW=200, MEDIUM=225, HIGH=255 |
| Fan tachometer (pin 3) | D3 | Optional; `INPUT_PULLUP` |
| Fan +12V (pin 2) | — | 12V breadboard share rail (both fans) |
| Fan GND (pin 1) | — | Shared ground rail |
| L298N VCC | — | 12V breadboard share rail |
| L298N GND | — | Shared ground rail |
| 12V power supply | — | Supply (+) to 12V rail, GND to shared ground rail |
| Heater driver enable (L298N ENB) | D10 | `HIGH` = heater on |
| Heater driver IN3 (L298N) | D6 | `HIGH` |
| Heater driver IN4 (L298N) | D5 | `LOW` |
| L298N ENA, IN1, IN2, OUT1, OUT2 | — | Not connected (unused) |

### Firmware behaviour

- Samples both sensors every 2 seconds and sends one line over serial:
  `average,humidity,currentFanSpeed,sensor1,sensor2`
- Humidity is currently sent as `0.00` placeholder; invalid temperatures are sent as `NA`.
- Fan speeds: `OFF`, `LOW`, `MEDIUM`, `HIGH` (the firmware also accepts `MED` as an alias for `MEDIUM`).
- Heater control (automatic mode):
  - turns on when average temperature < **29.9 °C**
  - turns off when average temperature > **35.0 °C**
  - independent safety cutoff: heater is disabled if either sensor reads ≥ **40.0 °C**
- Serial commands from Python: `OFF`, `LOW`, `MEDIUM`, `HIGH`, `HEATON`, `HEATOFF` (force heater off), `HEATAUTO` (return to automatic control). Manual `HEATON` still requires both sensors to be valid and below the 40 °C safety cutoff.

## Python backend

### Prerequisites

- Python 3.10+ (developed/tested with Python 3.13 on Windows)
- Arduino IDE with the **OneWire** and **DallasTemperature** libraries (for the firmware)
- A connected Arduino on the configured serial port (default `COM4`)

### Setup

Run from the repository root:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

The virtual environment `.venv/` (and the older `S2Cool_Python/.venv/`) is ignored by Git.

Adjust the serial port and baud rate in `S2Cool_Python/config.py` if needed:

```python
SERIAL_PORT = "COM4"
BAUD_RATE = 9600
```

`UPDATE_INTERVAL`, `COOL_LIMIT`, `COMFORT_LIMIT`, and `HOT_LIMIT` in `config.py` are reserved/legacy constants and are not currently referenced at runtime. Fan recommendation thresholds live in `S2Cool_Python/analysis.py`; heater thresholds and the 2-second sensor send interval live in `S2Cool_Arduino/room_twin_arduino.ino`.

### Run the API server

```powershell
cd S2Cool_Python
..\.venv\Scripts\python.exe app.py
```

The server listens on `http://0.0.0.0:5000`:

- `http://127.0.0.1:5000/` — health message
- `http://127.0.0.1:5000/data` — current room state as JSON
- `http://127.0.0.1:5000/updateFan` — POST `{ "fanSpeed": "LOW" }`

> **No Arduino connected?** In `S2Cool_Python/app.py`, comment out
> `from serial_reader import start_serial, send_fan_command` and uncomment
> `from serial_readerTest import start_serial, send_fan_command` to run a
> simulated sensor loop that cycles through temperatures every 8 seconds.

### REST API

Full request/response details: [docs/API.md](docs/API.md).

`GET /data`

```json
{
  "temperature": 28.5,
  "humidity": 0.0,
  "status": "Cool",
  "sensor1Temperature": 27.5,
  "sensor2Temperature": 29.5,
  "averageTemperature": 28.5,
  "recommendedFanSpeed": "OFF",
  "currentFanSpeed": "LOW"
}
```

`POST /updateFan`

Request:

```json
{ "fanSpeed": "MEDIUM" }
```

Response:

```json
{ "success": true, "currentFanSpeed": "MEDIUM" }
```

Valid fan speeds: `OFF`, `LOW`, `MEDIUM`, `HIGH` (case-insensitive; `MED` is normalized to `MEDIUM`).
A missing `fanSpeed` field returns HTTP `400` with `"success": false`; an unknown/non-string value or an unavailable serial port returns HTTP `200` with `"success": false`. See [docs/API.md](docs/API.md) for the full API reference.

### Quick API test

PowerShell:

```powershell
Invoke-RestMethod http://127.0.0.1:5000/data
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/updateFan -ContentType 'application/json' -Body '{"fanSpeed":"MEDIUM"}'
```

curl:

```bash
curl http://127.0.0.1:5000/data
curl -X POST http://127.0.0.1:5000/updateFan -H "Content-Type: application/json" -d '{"fanSpeed":"MEDIUM"}'
```

### Temperature → fan recommendation logic

Defined in `S2Cool_Python/analysis.py`:

| Average temperature | Status | Recommended fan |
| --- | --- | --- |
| < 28.8 °C | Cool | OFF |
| 28.8 – < 30 °C | Comfortable | LOW |
| 30 – < 33 °C | Warm | MEDIUM |
| ≥ 33 °C | Hot | HIGH |

If either sensor is invalid/disconnected, the backend reports `"Waiting for both temperature sensors"` and waits for valid readings.

### Serial protocol

Arduino → Python (one line per sample):

```text
28.50,0.00,LOW,27.50,29.50
```

Python → Arduino (newline-terminated command):

```text
MEDIUM
```

### Serial diagnostic

```powershell
cd S2Cool_Python
..\.venv\Scripts\python.exe test.py
```

Opens `COM3` at 115200 baud and prints whether the port is available (edit the port for your board).

## Arduino firmware

1. Open `S2Cool_Arduino/room_twin_arduino.ino` in the Arduino IDE.
2. Install the **OneWire** and **DallasTemperature** libraries via Library Manager.
3. Select **Arduino Uno** and the correct port, then upload.
4. Close the Arduino Serial Monitor before starting the Python server — only one process can hold the serial port at a time.

## Unity visualization

The Unity project (Unity 6 LTS) polls the Flask API and renders a room containing two modeled fans, a temperature/humidity overlay, and fan-speed controls.

![Unity scripts](docs/screenshots/unity-scripts-cropped.png)

Included in this repository is the scene under `Assets/Scenes/SampleScene.unity` plus reference screenshots. Start the Flask server first, then run the Unity scene and confirm the API is reachable at `http://127.0.0.1:5000`.

## Notebooks

The notebooks in `S2Cool_Python/` document how the serial bridge and Flask API were developed. They are optional; you can open them with VS Code or Jupyter if you install Jupyter separately:

```powershell
.\.venv\Scripts\python.exe -m pip install jupyter
cd S2Cool_Python
..\.venv\Scripts\python.exe -m jupyter notebook
```

## Troubleshooting

- **`SerialException: could not open port COM4`** — check `config.SERIAL_PORT` and close the Arduino Serial Monitor. On Windows, confirm the port in Device Manager → Ports (COM & LPT).
- **`ModuleNotFoundError: No module named 'serial'`** — activate the `.venv` or install `requirements.txt` with the same Python interpreter used to run `app.py`.
- **Temperature shows `None` / "Waiting for both temperature sensors"** — verify both DS18B20 sensors are wired on D2 with a pull-up resistor and return valid readings.
- **Fan does not change speed / `/updateFan` returns `"success": false`** — ensure the serial port is open and connected, the request sends `Content-Type: application/json`, and `fanSpeed` is a string such as `"MEDIUM"`; recheck `currentFanSpeed` after the next serial sample.
- **Heater does not turn on** — automatic heating only turns on when both DS18B20 readings are valid and the average temperature is below 29.9 °C. Verify the L298N ENB/IN3/IN4 wiring and 12 V rail, and remember that `HEATOFF` overrides automatic control while the 40 °C safety cutoff disables heating.

## Project team

**Team lead:** Akbar Ali ([@AksaNexus77](https://github.com/AksaNexus77))

![Team assembling and wiring the S2Cool prototype](docs/photos/team-working.jpeg)

*The team assembling and wiring the fan prototype.*

![Team lead Akbar Ali wiring the Arduino and breadboard prototype](docs/photos/team-wiring.jpeg)

*Team lead Akbar Ali wiring the Arduino Uno, breadboard, L298N driver, and fans.*

## Notes / limitations

- Room state is held in memory in a single Flask process (no database/persistence).
- Humidity is a placeholder value until a humidity sensor is added.
- The serial thread is daemonized and exits with the process; reconnect the server after unplugging the Arduino.
