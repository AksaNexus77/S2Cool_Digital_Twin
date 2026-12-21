# S2Cool Digital Twin — REST API Reference

The Flask backend (`S2Cool_Python/app.py`) exposes a small JSON API used by the Unity visualization and any other HTTP client. It listens on **port 5000** on all interfaces (`0.0.0.0`).

- Base URL (local): `http://127.0.0.1:5000`
- JSON request header: `Content-Type: application/json`
- State is held in memory in a single process; restarting the server resets it.

## Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/` | Health/status message |
| `GET` | `/data` | Current room state, sensor readings, and fan speeds |
| `POST` | `/updateFan` | Send a fan speed command to the Arduino |

## `GET /`

Returns the plain-text message:

```text
Room Digital Twin API Running
```

## `GET /data`

Returns the latest room state as JSON.

| Field | Type | Description |
| --- | --- | --- |
| `temperature` | number \| null | Average temperature in °C; `null` until both sensors provide valid readings |
| `humidity` | number | Humidity value from the serial line (firmware currently sends `0.00` placeholder) |
| `status` | string | Comfort status (`Cool`, `Comfortable`, `Warm`, `Hot`) or a connection/waiting state |
| `sensor1Temperature` | number \| null | First DS18B20 reading in °C |
| `sensor2Temperature` | number \| null | Second DS18B20 reading in °C |
| `averageTemperature` | number \| null | `(sensor1Temperature + sensor2Temperature) / 2` |
| `recommendedFanSpeed` | string | `OFF`, `LOW`, `MEDIUM`, `HIGH`, or `""` while waiting for valid data |
| `currentFanSpeed` | string | Last fan speed reported by the Arduino, or `""` while disconnected/waiting |

Example — normal reading:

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

Example — waiting for valid sensor data:

```json
{
  "temperature": null,
  "humidity": 0.0,
  "status": "Waiting for both temperature sensors",
  "sensor1Temperature": null,
  "sensor2Temperature": null,
  "averageTemperature": null,
  "recommendedFanSpeed": "",
  "currentFanSpeed": "OFF"
}
```

### Comfort status and fan recommendation

| Average temperature | `status` | `recommendedFanSpeed` |
| --- | --- | --- |
| < 28.8 °C | `Cool` | `OFF` |
| 28.8 – < 30 °C | `Comfortable` | `LOW` |
| 30 – < 33 °C | `Warm` | `MEDIUM` |
| ≥ 33 °C | `Hot` | `HIGH` |

The logic is defined in `S2Cool_Python/analysis.py`. If either sensor reading is invalid, the backend reports `"Waiting for both temperature sensors"` and waits for both sensors to recover.

## `POST /updateFan`

Sends a fan speed command to the Arduino over the serial connection.

### Request body

```json
{
  "fanSpeed": "MEDIUM"
}
```

Accepted values (case-insensitive, surrounding whitespace ignored):

- `OFF`
- `LOW`
- `MEDIUM` (or `MED` as an alias)
- `HIGH`

### Success response (`200 OK`)

```json
{
  "success": true,
  "currentFanSpeed": "MEDIUM"
}
```

> `currentFanSpeed` is the last value reported back by the Arduino. It may still show the previous speed until the next serial sample arrives.

### Failure responses

Missing body/field (`400 Bad Request`):

```json
{
  "success": false,
  "message": "fanSpeed not provided"
}
```

Invalid speed, non-string value, or serial port unavailable (`200 OK` with `success: false`):

```json
{
  "success": false,
  "currentFanSpeed": "LOW"
}
```

Notes:

- A request without `Content-Type: application/json` is rejected by Flask before reaching the handler.
- A `success: true` response only confirms the command was written to the serial port; the Arduino firmware validates and applies the speed.

## Quick tests

PowerShell:

```powershell
Invoke-RestMethod http://127.0.0.1:5000/data

Invoke-RestMethod -Method Post `
  -Uri http://127.0.0.1:5000/updateFan `
  -ContentType 'application/json' `
  -Body '{"fanSpeed":"MEDIUM"}'
```

curl:

```bash
curl http://127.0.0.1:5000/data
curl -X POST http://127.0.0.1:5000/updateFan \
  -H "Content-Type: application/json" \
  -d '{"fanSpeed":"MEDIUM"}'
```

## Simulation mode

If no Arduino is connected, switch `S2Cool_Python/app.py` to import from `serial_readerTest` instead of `serial_reader`. The simulator cycles through temperatures every 8 seconds, sets `humidity` to `60`, and updates `currentFanSpeed` one second after each accepted fan command. See the main [README](../README.md#python-backend) for setup details.
