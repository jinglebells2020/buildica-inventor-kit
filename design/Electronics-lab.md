# Buildica Inventor Kit · Five bench experiments

Use **B** as the electronics base. Place a P15 breadboard on it and bring control panel **P** alongside. Label the two P39 knobs **1** and **2** and the two P45 switches **L** and **R**. Try the last build on servo deck **S** or in the side opening of **E** for a vertical gate.

Build one circuit at a time. Disconnect all power before moving wires. Keep the drive motors disconnected throughout.

| Build | What to try | Power |
|---|---|---|
| 01 · Beacon | Change the flash rate with knob 1 | Four AA cells or regulated 5 V |
| 02 · Signal amplifier | Compare a voltage with twice its value | USB and ESP32 3V3 |
| 03 · Two-station call light | Make either switch light one LED | USB and ESP32 3V3 |
| 04 · Running lights | Send eight outputs over three data and clock wires | USB and ESP32 3V3 |
| 05 · Gate pointer | Set the arm angle with knob 2 | USB plus separate regulated 5 V for motion |

## Before connecting power

- Use P17 jumpers. For USB builds use one P01 classic ESP32, P19 data cable and a computer. Feed the breadboard from **3V3** and **GND**. Check rail breaks. Keep 5 V and battery voltage away from ESP32 GPIOs and the 3V3 pin.
- Fit each through-hole IC across the breadboard centre gap. Looking down with the notch up, pin 1 is at the upper left. Count down the left side and back up the right. Verify the actual package, pinout and supply rating against its data sheet.
- Put one P29 **100 nF** ceramic capacitor directly across each IC's supply pins. Use P28 **¼ W** resistors. Values below are requirements for these exercises. The parts list leaves several values and component versions open.
- Confirm P39 has a linear 10 kΩ track. Its wiper is usually the middle terminal. Confirm each P45 common terminal and its two throws. Panel parts with solder lugs need prepared insulated leads. A bare lug can slip out of a jumper socket.
- For each LED, current enters the anode and exits the cathode, usually the flat side of the package. Give each LED its own series resistor.
- Each code block is a separate Arduino sketch for the **classic ESP32** with the **Arduino-ESP32 3.x** board package. Select the actual board and port. Pin numbers refer to GPIO labels. Open Serial Monitor at **115200 baud** for builds 02 and 05.

> **Check the inventory first.** Across the five builds, reusing parts, set aside eight 1 kΩ, four 10 kΩ, one 2.2 kΩ, one 4.7 kΩ and one 47 kΩ resistor. Also reserve two 100 nF ceramics, one 10 nF ceramic and one 100 µF electrolytic rated at least 10 V. A meter is useful to confirm voltages and terminals. Cells, a regulated servo supply and a meter are outside the kit list.

## 01 · Beacon

**Build with** one P42 NE555, knob 1, three 1 kΩ resistors, 100 nF and 10 nF ceramics, one P31 100 µF electrolytic and one red P27 LED.

Use the switched P20 holder with four matching AA cells and properly terminated leads, or a regulated 5 V bench supply. Check the supply is between **4.5 and 6.4 V** for this exercise. Keep the entire circuit separate from the ESP32. A standard bipolar NE555 needs more than 3.3 V.

| NE555 pin | Connection |
|---|---|
| 1 · Ground | Negative rail |
| 8 · Supply and 4 · Reset | Positive rail. Put 100 nF between 8 and 1 |
| 2 · Trigger and 6 · Threshold | Join them. Connect the positive lead of the 100 µF capacitor here and its striped negative lead to ground |
| 7 · Discharge | One 1 kΩ to the positive rail. A second 1 kΩ from 7 to one outer terminal of knob 1 |
| Knob 1 | Join its wiper to its remaining outer terminal. Connect that pair to the junction of 2 and 6 |
| 5 · Control | 10 nF to ground |
| 3 · Output | Third 1 kΩ to LED anode. LED cathode to ground |

**Try it.** Turn the knob from end to end. Count flashes in ten seconds. Expect roughly **6 to 48 flashes**. Capacitor tolerance changes the timing. The fixed resistor in series with the knob keeps the discharge path resistive at both limits.

## 02 · Signal amplifier

**Build with** knob 1, one P43 LM358 rated for 3.3 V operation, one 47 kΩ and two 10 kΩ resistors, and one 100 nF ceramic.

Set the input range with **3V3 → 47 kΩ → knob 1 outer terminal**. Ground the opposite outer terminal. This keeps the wiper below about 0.58 V. The LM358 needs room below its positive supply rail.

| LM358 pin | Connection |
|---|---|
| 8 and 4 | 8 to 3V3, 4 to GND, 100 nF between them |
| 3 · First input | Knob 1 wiper |
| 1 and 2 · Follower | Join 1 to 2. Connect this junction to pin 5 and ESP32 GPIO34 |
| 5 · Second input | Already fed by pin 1 |
| 6 · Feedback | One 10 kΩ to ground and another 10 kΩ to pin 7 |
| 7 · Amplified output | ESP32 GPIO35 |

```cpp
void setup() {
  Serial.begin(115200);
}

void loop() {
  int input = analogReadMilliVolts(34);
  int output = analogReadMilliVolts(35);
  Serial.printf("Follower %d mV    Amplified %d mV\n", input, output);
  delay(250);
}
```

**Try it.** Look for about **400 mV in and 800 mV out**. The first amplifier copies the input. Equal feedback resistors give the second amplifier a gain of two. Compare midrange readings because the ESP32 ADC loses accuracy close to zero.

## 03 · Two-station call light

**Build with** one P40 small-signal PNP transistor, two P41 1N4148 diodes, both P45 switches, one red P27 LED and one each of 1 kΩ, 4.7 kΩ and 10 kΩ. If switch leads are unavailable, substitute two P30 pushbuttons using contacts that close only when pressed.

1. Identify the transistor's **emitter, base and collector** from the actual part number. Lead order varies. Connect the emitter to 3V3.
2. Connect the collector through 1 kΩ to the LED anode. Connect its cathode to ground.
3. Connect 10 kΩ from base to emitter. Connect 4.7 kΩ from the base to a fresh breadboard row.
4. Put the **unbanded** ends of both diodes in that row. Take each **banded** end to a different switch common.
5. Ground one throw of each switch. Leave the other throw open. With pushbuttons, connect the opposite contact to ground.

**Try it.** Start with both switches open. The 10 kΩ resistor holds the transistor off. Either grounded switch pulls the base down through its diode and turns the light on. With both switches grounded, opening just one should leave the light on.

## 04 · Running lights

**Build with** one P44 **74HC595**, one 100 nF ceramic, four 10 kΩ resistors, eight P27 LEDs and eight 1 kΩ resistors. Red and amber LEDs tend to be easier to see at 3.3 V. Start with fewer outputs if needed.

Test-fit the LEDs in the eight holes across panel **P**. Insulate adjacent leads and keep each series resistor on the breadboard. You can also keep all eight LEDs on the board.

Use a prepared three-pin length of breakaway P46 header in **three separate breadboard rows** for a removable P17 signal connection. Direct jumper wires also work. Supply this HC chip at **3.3 V** so the ESP32's high signal is recognized reliably.

| 74HC595 pin | Connection |
|---|---|
| 16 and 8 | 16 to 3V3, 8 to GND, 100 nF between them |
| 10 · Clear, active low | 3V3 |
| 13 · Enable, active low | GPIO21 and a 10 kΩ pull-up to 3V3 |
| 14 · Serial data | GPIO23 and a 10 kΩ pull-down to GND |
| 11 · Shift clock | GPIO18 and a 10 kΩ pull-down to GND |
| 12 · Latch clock | GPIO19 and a 10 kΩ pull-down to GND |
| 15, 1, 2, 3, 4, 5, 6, 7 | Outputs Q0 through Q7 in order. Each output feeds its own 1 kΩ and LED anode. All cathodes go to GND |
| 9 · Serial out | Leave open |

```cpp
void showByte(uint8_t bits) {
  digitalWrite(19, LOW);
  shiftOut(23, 18, MSBFIRST, bits);
  digitalWrite(19, HIGH);
}

void setup() {
  pinMode(23, OUTPUT);
  pinMode(18, OUTPUT);
  pinMode(19, OUTPUT);
  digitalWrite(18, LOW);
  showByte(0);
  pinMode(21, OUTPUT);
  digitalWrite(21, LOW);
}

void loop() {
  for (int i = 0; i < 8; ++i) {
    showByte(1u << i);
    delay(180);
  }
}
```

**Try it.** A single lit dot should move from Q0 to Q7. Replace `1u << i` with `128u >> i` to reverse it. The latch updates all eight outputs together.

## 05 · Gate pointer

**Build with** knob 2, one P30 pushbutton, one 2.2 kΩ and one 1 kΩ resistor. To add motion, use one P03 SG90, its horn and screw, a verified P36 adapter or equivalent connector, and a regulated 5 V supply rated for the actual servo's stall current. Confirm the servo accepts 5 V.

**Test the control first.** Leave the servo disconnected. Wire **3V3 → 2.2 kΩ → knob 2 track → 1 kΩ → GND**. Take the wiper to GPIO34. Wire the button between GPIO26 and GND. The sketch limits commands to a narrow range and returns toward centre when you release the button.

```cpp
bool ready;
int pulseUs = 1500;

void setup() {
  Serial.begin(115200);
  pinMode(26, INPUT_PULLUP);
  ready = ledcAttach(25, 50, 16);
  if (ready) ledcWrite(25, 4915);
  else Serial.println("PWM unavailable");
}

void loop() {
  if (!ready) return;
  int mv = analogReadMilliVolts(34);
  int target = 1500;
  if (digitalRead(26) == LOW && mv > 120 && mv < 3100) {
    target = map(constrain(mv, 250, 2750), 250, 2750, 1200, 1800);
  }
  int step = target - pulseUs;
  pulseUs += constrain(step, -10, 10);
  ledcWrite(25, (pulseUs * 65535UL + 10000UL) / 20000UL);
  Serial.printf("%d mV    %d us\n", mv, pulseUs);
  delay(20);
}
```

**Try it.** Hold the button and turn knob 2. The monitor should show roughly **1200–1800 µs**. Release it and check for **1500 µs**. This completes the control experiment even without a servo supply.

**Add motion only after checking power.**

1. With all power off, mount one unloaded servo in the central opening of **S** for a tabletop dial, or in the front wall of **E** for a gate that swings vertically. Keep the horn off. Verify the adapter's signal, positive and ground labels against the servo. Power the servo directly from its separate regulated supply. Join servo ground and ESP32 ground. Keep the two positive rails separate.
2. If the servo accepts 3.3 V control, use GPIO25 for its signal. Otherwise use the verified P23 option below. Never power a servo from an ESP32 GPIO, 3V3 pin or breadboard signal path.
3. Start with the button released. Centre the unloaded shaft, turn power off, then fit the horn and its retaining screw. Start with the short horn alone. To add pointer **U**, use a compatible double horn and two matching fasteners through the slots. Check thread engagement and full clearance first. For the gate, orient the long arm upward at centre and keep the sweep clear of the table.
4. Keep fingers clear. Hold the button briefly and move the knob slowly. Stop and disconnect power if the servo buzzes continuously, binds, heats up or resets the controller. Never force the shaft against a stop.

**Optional 5 V signal buffer.** If P23 actually includes a 74AHCT125 DIP-14, supply pin 14 from regulated 5 V and pin 7 from common ground. Bypass these pins with 100 nF. Ground pin 1, take GPIO25 to pin 2 and pin 3 to the servo signal. Tie unused enable pins 4, 10 and 13 to 5 V, and unused inputs 5, 9 and 12 to ground. Leave outputs 6, 8 and 11 open. Keep the 5 V output away from ESP32 inputs.

**Power limit.** Fresh alkaline cells in P20 may exceed the servo's rating. P21 only reduces voltage and cannot hold 5 V as four AA cells discharge. Use the USB-only check until you have a suitable servo supply.

---

These are prototype exercises. The voltage, timing and travel figures are design targets. Check the real hardware before using them in a class.
