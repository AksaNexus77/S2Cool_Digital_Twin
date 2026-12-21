# S2Cool Digital Twin — Wiring Reference

This guide maps every connection between the Arduino Uno, the two DS18B20 temperature sensors, the L298N driver board, the 12 V supply, and the two 4-wire fans.

![Room digital twin wiring reference](photos/wiring-reference-cropped.jpeg)

## Pin quick reference

| Arduino pin | Connection |
| --- | --- |
| D2 | OneWire DATA for both DS18B20 sensors |
| D3 | Fan tachometer input (optional) |
| D5 | L298N IN4 |
| D6 | L298N IN3 |
| D9 | Fan PWM (pin 4 of both 4-wire fans) |
| D10 | L298N enable B (ENB) |
| 5V | DS18B20 VCC and 4.7 kΩ pull-up resistor |
| GND | Shared ground rail with the 12 V supply |

## DS18B20 temperature sensors

Both sensors share a single OneWire bus on Arduino pin **D2**.

| Pin | Connects to |
| --- | --- |
| VCC | Arduino 5V |
| GND | Arduino GND |
| DATA | Arduino D2 |
| 4.7 kΩ resistor | DATA to 5V rail (pull-up) |

## L298N driver (heater control)

| Pin | Connects to |
| --- | --- |
| ENB | Arduino D10 |
| IN3 | Arduino D6 |
| IN4 | Arduino D5 |
| GND | Shared ground rail |
| VCC | 12V share rail on the breadboard |
| ENA, IN1, IN2, OUT1, OUT2 | Not connected (unused) |

## 12 V power supply

| Pin | Connects to |
| --- | --- |
| Supply (+) | Breadboard 12V share rail |
| Supply GND | Shared ground rail |

## 4-wire fans (direct connection)

Both fans connect in parallel to the same rails:

| Fan pin | Connects to |
| --- | --- |
| GND (pin 1) | Shared ground rail |
| +12V (pin 2) | 12V share rail on the breadboard |
| Tach (pin 3) | Arduino D3 (optional) |
| PWM (pin 4) | Arduino D9 |

## Wiring notes

- Keep a **common ground** between the 12 V supply, L298N driver, both fans, and the Arduino Uno.
- Power the fans and the L298N driver from the **12 V rail**; never power them from the Arduino 5V pin.
- The DS18B20 sensors require the 4.7 kΩ pull-up resistor between DATA (D2) and the 5V rail.
- Fan PWM duty values in the firmware are `OFF=0`, `LOW=200`, `MEDIUM=225`, `HIGH=255`.
- The L298N inputs are driven as `IN3=HIGH`, `IN4=LOW`, and `ENB=HIGH` to enable the heater.
- The heater is automatically cut off if either temperature sensor reads ≥ **40.0 °C**.
