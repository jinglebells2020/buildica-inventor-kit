# Buildica · Sweeping ultrasonic scanner

A stationary test for the Inventor kit. The SG90 turns the HC-SR04 in small steps. The ESP32 reports the commanded angle and median distance over USB. This measures sound reflections. The servo has no angle feedback, and a broad sound beam can see the same target at several positions.

## Gather the parts

- One P01 classic ESP32 with GPIO23, 25 and 34 available, a P19 USB data cable, P15 breadboard and P17 jumpers.
- One P09 HC-SR04 rated for 5 V, one P03 positional SG90 rated for 5 V, double horn and matching screws. Confirm the P36 adapter's pin order before use.
- A P23 **74AHCT125** DIP-14 buffer, two 10 kΩ pull-down resistors, one 2.2 kΩ and one 3.3 kΩ resistor for ECHO, and two P29 100 nF ceramic capacitors. Use 1% resistors. If needed, substitute two 1 kΩ in series for 2.2 kΩ and three 1 kΩ in series for 3.3 kΩ **as a pair** to preserve the ratio.
- A separate regulated 5 V supply with a switch and current capacity above the measured servo stall demand plus the sensor and buffer load. Verify the actual specifications. Keep motor current off the breadboard and use protected, properly rated leads.

The exact P23 contents, P28 values, P29 values and P36 wiring need confirmation. A regulated servo supply is outside the listed parts. Fresh alkaline cells in P20 can exceed 5 V. P21 cannot sustain 5 V through four-AA discharge. Leave the vehicle drive disconnected.

## Wire with power disconnected

USB powers the ESP32. External 5 V powers the servo, sensor and buffer. **Join grounds and keep the positive rails separate.** Check labels on the actual modules. Keep the signal pin names in mind when a connector is flipped.

| Point | Connect to |
|---|---|
| ESP32 GND | External ground, HC-SR04 GND, servo ground and buffer pin 7 |
| Regulated +5 V | Servo positive, sensor VCC and buffer pin 14 |
| Buffer supply | 100 nF across pins 14 and 7. Place the other 100 nF across the sensor supply |
| Servo signal | GPIO25 to buffer pin 2, pin 3 to servo signal. Ground enable pin 1 |
| Sensor trigger | GPIO23 to buffer pin 5, pin 6 to TRIG. Ground enable pin 4 |
| Reset protection | One 10 kΩ from pin 2 to ground and another from pin 5 to ground |
| Unused channels | Pins 10 and 13 to +5 V. Pins 9 and 12 to ground. Leave 8 and 11 open |
| Sensor return | ECHO → 2.2 kΩ → **GPIO34 junction** → 3.3 kΩ → ground |

Use the **74AHCT125** with its notch up, pin 1 at upper left and numbers running counterclockwise. A 5 V HC buffer can miss a 3.3 V high. The two active channels translate outgoing signals only.

**Never connect raw ECHO to the ESP32.** The divider gives about 3.0 V from a 5 V echo. Verify with the ESP32 disconnected and the divider input temporarily connected to regulated 5 V in place of ECHO. Check the junction with a meter, then switch off before restoring the circuit. GPIO34 is input-only and the lower resistor provides its pull-down.

## First movement

1. Use the Arduino IDE and **Arduino-ESP32 3.x**. Open the entire Radar-starter sketch folder and select the actual classic ESP32 board and port. No extra libraries are required. Upload with the servo disconnected. Open Serial Monitor at **115200 baud**.
2. Shut off power. Secure the bare servo in the central opening of deck **S**. Keep the horn off. Wire the servo, power the logic and external supply together, then let the shaft centre. The sketch holds **1500 µs at 50 Hz** from startup. Resetting or reopening the serial port can cause centring movement.
3. Send **s** alone to try the unloaded sweep. Send **x** alone to stop pings and disable the pulses. This releases the command and leaves the supply energized. Use the physical switch to remove power. A stop command can wait for a ping timeout of about 25 ms. Reset to re-enable centring.
4. Reset, let the shaft centre, then disconnect all power. Fit the double horn left to right, parallel to the long front wall, secure its retaining screw and fasten head **T** to both arms with compatible screws. Fit P09 with its transducers facing out and connect its leads. Leave a loose service loop clear of the pivot. Check fasteners, cable slack and clearance without forcing the gears.
5. Secure the stack **B → F → S** (E can replace B on the Servo-lab plate) on a flat bench. Keep hands clear and aim at a flat wall about 50 cm away. Restore power. Send **s** to scan. If the servo binds, buzzes continuously or resets the ESP32, cut power immediately.

## Read the scan

Each line gives **estimated angle in degrees, median range in centimetres, valid readings out of three**. For example, `-8,49.7,3` means the commanded position was eight degrees to one side and the median echo was 49.7 cm. `NA` means at least one echo timed out or fell outside the nominal 2–400 cm window. It does **not** indicate a clear path.

The sketch starts at centre and moves nominally ±20° in 2° increments. It allows 90 ms to settle, separates pings by at least 70 ms and assumes 343 m/s for sound. The default pulse range is **1300–1700 µs**. Calibrate the angle scale against a protractor and reduce the travel for your particular servo or cable clearance. The pulse limits and filtering are design choices awaiting real hardware tests.
