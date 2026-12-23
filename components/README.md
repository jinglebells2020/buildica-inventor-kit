# Component library

Open the [FreeCAD library](../assemblies/Components.FCStd) or the [STEP library](../assemblies/Components.step) for one example per row. Open [Browse.html](Browse.html) from a local checkout to search by pocket, model or part name.

Each STEP file represents one mechanical reference in millimetres. Each [individual FreeCAD file](freecad) lets you move constituent solids separately. The [individual Blender scenes](blender) retain editable details inside a parent collection. Quantities apply to the whole kit. A GLB may show several examples or a colour assortment. [index.csv](index.csv) lists envelopes and modeling assumptions. [Placements.csv](../assemblies/Placements.csv) lists actual kit positions.

Use the **model key** when looking up an item. P17, P31 and P38 each have more than one model. The last eight additions are P39 through P46.

The [servo horn and screws](subparts/P03_horn.step) travel in D. The [servo lead](subparts/P03_cord.step) sits beside the servo in E. The provisional P23 set has separate [buffer](subparts/P23_chip.step), [disc](subparts/P23-disc.step) and [resistor](subparts/P23-resistor.step) models for the two small cases.

## Editing a model

Start with the source link in the part row. Adjust the example geometry there, then run the following from the repository root with the [Python dependencies](../requirements.txt) installed. Replace P09 with the required key.

```sh
python tools/build_library.py P09
```

To update assemblies and retest the pack, follow [Rebuilding and checking](../docs/engineering.md). Supplier part numbers, hole patterns, cable flexibility and electrical behavior require separate validation.

## Boards, display & controls

| Preview | Model | Component | Qty | Pocket | X × Y × Z (mm) | Files |
|---|---|---|---:|---|---|---|
| <img src="../design/Components/Renders/P01.jpg" width="96" alt="P01"> | [P01](step/P01.step) | ESP32 development boards | 2 pieces | B | 52 × 28 × 12.95 | [STEP](step/P01.step) · [FreeCAD](freecad/P01.FCStd) · [Blender](blender/P01.blend) · [GLB](../design/Components/GLB/P01.glb) · [Source](boards.py) |
| <img src="../design/Components/Renders/P02.jpg" width="96" alt="P02"> | [P02](step/P02.step) | 0.96″ SSD1306 OLED display | 1 piece | A | 27 × 27 × 11.56 | [STEP](step/P02.step) · [FreeCAD](freecad/P02.FCStd) · [Blender](blender/P02.blend) · [GLB](../design/Components/GLB/P02.glb) · [Source](boards.py) |
| <img src="../design/Components/Renders/P13.jpg" width="96" alt="P13"> | [P13](step/P13.step) | EC11 rotary encoder with knob | 1 piece | A | 33 × 19 × 28.95 | [STEP](step/P13.step) · [FreeCAD](freecad/P13.FCStd) · [Blender](blender/P13.blend) · [GLB](../design/Components/GLB/P13.glb) · [Source](boards.py) |
| <img src="../design/Components/Renders/P14.jpg" width="96" alt="P14"> | [P14](step/P14.step) | Two-axis joystick with cap | 1 piece | B | 40 × 26 × 30.58 | [STEP](step/P14.step) · [FreeCAD](freecad/P14.FCStd) · [Blender](blender/P14.blend) · [GLB](../design/Components/GLB/P14.glb) · [Source](boards.py) |
| <img src="../design/Components/Renders/P12.jpg" width="96" alt="P12"> | [P12](step/P12.step) | 8-pixel WS2812 RGB LED board | 1 piece | UR front | 51 × 10 × 3.48 | [STEP](step/P12.step) · [FreeCAD](freecad/P12.FCStd) · [Blender](blender/P12.blend) · [GLB](../design/Components/GLB/P12.glb) · [Source](boards.py) |
| <img src="../design/Components/Renders/P33.jpg" width="96" alt="P33"> | [P33](step/P33.step) | Active buzzer module | 1 piece | UR front | 29 × 15 × 12.92 | [STEP](step/P33.step) · [FreeCAD](freecad/P33.FCStd) · [Blender](blender/P33.blend) · [GLB](../design/Components/GLB/P33.glb) · [Source](boards.py) |

## Sensors

| Preview | Model | Component | Qty | Pocket | X × Y × Z (mm) | Files |
|---|---|---|---:|---|---|---|
| <img src="../design/Components/Renders/P08.jpg" width="96" alt="P08"> | [P08](step/P08.step) | QMI8658 accelerometer + gyroscope | 1 piece | UR front | 17 × 25 × 4.1 | [STEP](step/P08.step) · [FreeCAD](freecad/P08.FCStd) · [Blender](blender/P08.blend) · [GLB](../design/Components/GLB/P08.glb) · [Source](boards.py) |
| <img src="../design/Components/Renders/P09.jpg" width="96" alt="P09"> | [P09](step/P09.step) | HC-SR04 ultrasonic distance sensor | 1 piece | UR front | 45 × 27 × 13.6 | [STEP](step/P09.step) · [FreeCAD](freecad/P09.FCStd) · [Blender](blender/P09.blend) · [GLB](../design/Components/GLB/P09.glb) · [Source](boards.py) |
| <img src="../design/Components/Renders/P10.jpg" width="96" alt="P10"> | [P10](step/P10.step) | DHT11 temperature + humidity sensor | 1 piece | UR front | 16 × 34 × 8 | [STEP](step/P10.step) · [FreeCAD](freecad/P10.FCStd) · [Blender](blender/P10.blend) · [GLB](../design/Components/GLB/P10.glb) · [Source](boards.py) |
| <img src="../design/Components/Renders/P11.jpg" width="96" alt="P11"> | [P11](step/P11.step) | Microphone / sound detector | 1 piece | UR front | 16 × 44 × 11.74 | [STEP](step/P11.step) · [FreeCAD](freecad/P11.FCStd) · [Blender](blender/P11.blend) · [GLB](../design/Components/GLB/P11.glb) · [Source](boards.py) |
| <img src="../design/Components/Renders/P34.jpg" width="96" alt="P34"> | [P34](step/P34.step) | KY-018 light sensor | 1 piece | UR front | 15 × 25 × 6.78 | [STEP](step/P34.step) · [FreeCAD](freecad/P34.FCStd) · [Blender](blender/P34.blend) · [GLB](../design/Components/GLB/P34.glb) · [Source](boards.py) |
| <img src="../design/Components/Renders/P35.jpg" width="96" alt="P35"> | [P35](step/P35.step) | TCRT5000 line sensors | 2 pieces | UR front | 14 × 41 × 9.5 | [STEP](step/P35.step) · [FreeCAD](freecad/P35.FCStd) · [Blender](blender/P35.blend) · [GLB](../design/Components/GLB/P35.glb) · [Source](boards.py) |

## Motion & mounting

| Preview | Model | Component | Qty | Pocket | X × Y × Z (mm) | Files |
|---|---|---|---:|---|---|---|
| <img src="../design/Components/Renders/P03.jpg" width="96" alt="P03"> | [P03](step/P03.step) | SG90 positional micro servos | 4 pieces | E + D (horns) | 32.4 × 12.3 × 28.47 | [STEP](step/P03.step) · [FreeCAD](freecad/P03.FCStd) · [Blender](blender/P03.blend) · [GLB](../design/Components/GLB/P03.glb) · [Source](motion.py) |
| <img src="../design/Components/Renders/P24.jpg" width="96" alt="P24"> | [P24](step/P24.step) | Pan-and-tilt bracket with screws | 1 set | E | 68.25 × 42 × 30.5 | [STEP](step/P24.step) · [FreeCAD](freecad/P24.FCStd) · [Blender](blender/P24.blend) · [GLB](../design/Components/GLB/P24.glb) · [Source](motion.py) |
| <img src="../design/Components/Renders/P04.jpg" width="96" alt="P04"> | [P04](step/P04.step) | 3–6 V TT geared DC motors | 2 pieces | C | 40 × 66 × 22 | [STEP](step/P04.step) · [FreeCAD](freecad/P04.FCStd) · [Blender](blender/P04.blend) · [GLB](../design/Components/GLB/P04.glb) · [Source](motion.py) |
| <img src="../design/Components/Renders/P37.jpg" width="96" alt="P37"> | [P37](step/P37.step) | Pairs of motor leads | 2 pairs | C | 42 × 29.46 × 6.66 | [STEP](step/P37.step) · [FreeCAD](freecad/P37.FCStd) · [Blender](blender/P37.blend) · [GLB](../design/Components/GLB/P37.glb) · [Source](wiring.py) |
| <img src="../design/Components/Renders/P05.jpg" width="96" alt="P05"> | [P05](step/P05.step) | 65 mm rubber wheels | 2 pieces | D | 26 × 65 × 65 | [STEP](step/P05.step) · [FreeCAD](freecad/P05.FCStd) · [Blender](blender/P05.blend) · [GLB](../design/Components/GLB/P05.glb) · [Source](motion.py) |
| <img src="../design/Components/Renders/P06.jpg" width="96" alt="P06"> | [P06](step/P06.step) | DRV8833 dual motor driver | 1 piece | B | 26 × 20 × 10.96 | [STEP](step/P06.step) · [FreeCAD](freecad/P06.FCStd) · [Blender](blender/P06.blend) · [GLB](../design/Components/GLB/P06.glb) · [Source](boards.py) |
| <img src="../design/Components/Renders/P26.jpg" width="96" alt="P26"> | [P26](step/P26.step) | TT motor mounting brackets | 2 pieces | C | 12 × 37 × 22 | [STEP](step/P26.step) · [FreeCAD](freecad/P26.FCStd) · [Blender](blender/P26.blend) · [GLB](../design/Components/GLB/P26.glb) · [Source](motion.py) |
| <img src="../design/Components/Renders/P25.jpg" width="96" alt="P25"> | [P25](step/P25.step) | M3 brass standoffs | 10 pieces | F | 6.351 × 5.5 × 16 | [STEP](step/P25.step) · [FreeCAD](freecad/P25.FCStd) · [Blender](blender/P25.blend) · [GLB](../design/Components/GLB/P25.glb) · [Source](motion.py) |
| <img src="../design/Components/Renders/P38a.jpg" width="96" alt="P38a"> | [P38a](step/P38a.step) | M3 screws | 12 pieces | F | 5.58 × 5.58 × 12.05 | [STEP](step/P38a.step) · [FreeCAD](freecad/P38a.FCStd) · [Blender](blender/P38a.blend) · [GLB](../design/Components/GLB/P38a.glb) · [Source](motion.py) |
| <img src="../design/Components/Renders/P38b.jpg" width="96" alt="P38b"> | [P38b](step/P38b.step) | M3 nuts | 12 pieces | F | 6.351 × 5.5 × 2.4 | [STEP](step/P38b.step) · [FreeCAD](freecad/P38b.FCStd) · [Blender](blender/P38b.blend) · [GLB](../design/Components/GLB/P38b.glb) · [Source](motion.py) |

## Prototyping & cables

| Preview | Model | Component | Qty | Pocket | X × Y × Z (mm) | Files |
|---|---|---|---:|---|---|---|
| <img src="../design/Components/Renders/P15.jpg" width="96" alt="P15"> | [P15](step/P15.step) | 400-point solderless breadboards | 2 pieces | B | 83 × 55 × 9 | [STEP](step/P15.step) · [FreeCAD](freecad/P15.FCStd) · [Blender](blender/P15.blend) · [GLB](../design/Components/GLB/P15.glb) · [Source](wiring.py) |
| <img src="../design/Components/Renders/P16.jpg" width="96" alt="P16"> | [P16](step/P16.step) | 5 × 7 cm solderable perfboards | 2 pieces | B | 70 × 50 × 1.7 | [STEP](step/P16.step) · [FreeCAD](freecad/P16.FCStd) · [Blender](blender/P16.blend) · [GLB](../design/Components/GLB/P16.glb) · [Source](wiring.py) |
| <img src="../design/Components/Renders/P17a.jpg" width="96" alt="P17a"> | [P17a](step/P17a.step) | Male-to-male jumpers | 40 wires | UL back | 236.7 × 2.45 × 2.45 | [STEP](step/P17a.step) · [FreeCAD](freecad/P17a.FCStd) · [Blender](blender/P17a.blend) · [GLB](../design/Components/GLB/P17a.glb) · [Source](wiring.py) |
| <img src="../design/Components/Renders/P17b.jpg" width="96" alt="P17b"> | [P17b](step/P17b.step) | Male-to-female jumpers | 40 wires | UL back | 230.85 × 2.45 × 2.45 | [STEP](step/P17b.step) · [FreeCAD](freecad/P17b.FCStd) · [Blender](blender/P17b.blend) · [GLB](../design/Components/GLB/P17b.glb) · [Source](wiring.py) |
| <img src="../design/Components/Renders/P17c.jpg" width="96" alt="P17c"> | [P17c](step/P17c.step) | Female-to-female jumpers | 40 wires | UL back | 225 × 2.45 × 2.45 | [STEP](step/P17c.step) · [FreeCAD](freecad/P17c.FCStd) · [Blender](blender/P17c.blend) · [GLB](../design/Components/GLB/P17c.glb) · [Source](wiring.py) |
| <img src="../design/Components/Renders/P19.jpg" width="96" alt="P19"> | [P19](step/P19.step) | USB-A to USB-C data cables | 2 pieces | UL front | 88.32 × 45.92 × 13.94 | [STEP](step/P19.step) · [FreeCAD](freecad/P19.FCStd) · [Blender](blender/P19.blend) · [GLB](../design/Components/GLB/P19.glb) · [Source](wiring.py) |

## Power & signal connections

| Preview | Model | Component | Qty | Pocket | X × Y × Z (mm) | Files |
|---|---|---|---:|---|---|---|
| <img src="../design/Components/Renders/P20.jpg" width="96" alt="P20"> | [P20](step/P20.step) | Switched 4-AA holder with leads | 1 piece | A | 64 × 60 × 18.97 | [STEP](step/P20.step) · [FreeCAD](freecad/P20.FCStd) · [Blender](blender/P20.blend) · [GLB](../design/Components/GLB/P20.glb) · [Source](boards.py) |
| <img src="../design/Components/Renders/P21.jpg" width="96" alt="P21"> | [P21](step/P21.step) | LM2596 adjustable step-down board | 1 piece | UR front | 45 × 23 × 12.9 | [STEP](step/P21.step) · [FreeCAD](freecad/P21.FCStd) · [Blender](blender/P21.blend) · [GLB](../design/Components/GLB/P21.glb) · [Source](boards.py) |
| <img src="../design/Components/Renders/P22.jpg" width="96" alt="P22"> | [P22](step/P22.step) | Protected power harness | 1 set | UL front | 62 × 30.7 × 15.51 | [STEP](step/P22.step) · [FreeCAD](freecad/P22.FCStd) · [Blender](blender/P22.blend) · [GLB](../design/Components/GLB/P22.glb) · [Source](wiring.py) |
| <img src="../design/Components/Renders/P23.jpg" width="96" alt="P23"> | [P23](step/P23.step) | Logic-level interface set | 1 set | F | 26.3 × 30.4 × 6.72 | [STEP](step/P23.step) · [FreeCAD](freecad/P23.FCStd) · [Blender](blender/P23.blend) · [GLB](../design/Components/GLB/P23.glb) · [Source](electronics.py) |
| <img src="../design/Components/Renders/P36.jpg" width="96" alt="P36"> | [P36](step/P36.step) | Three-pin servo breakout adapters | 4 pieces | UR front | 26 × 14 × 9.98 | [STEP](step/P36.step) · [FreeCAD](freecad/P36.FCStd) · [Blender](blender/P36.blend) · [GLB](../design/Components/GLB/P36.glb) · [Source](boards.py) |

## Loose electronic parts

| Preview | Model | Component | Qty | Pocket | X × Y × Z (mm) | Files |
|---|---|---|---:|---|---|---|
| <img src="../design/Components/Renders/P27.jpg" width="96" alt="P27"> | [P27](step/P27.step) | 5 mm LEDs in five colors | 20 pieces | UR back | 5.8 × 33 × 5.8 | [STEP](step/P27.step) · [FreeCAD](freecad/P27.FCStd) · [Blender](blender/P27.blend) · [GLB](../design/Components/GLB/P27.glb) · [Source](electronics.py) |
| <img src="../design/Components/Renders/P28.jpg" width="96" alt="P28"> | [P28](step/P28.step) | Assorted ¼ W, 1% resistors | 56 pieces | F | 52 × 2.52 × 2.52 | [STEP](step/P28.step) · [FreeCAD](freecad/P28.FCStd) · [Blender](blender/P28.blend) · [GLB](../design/Components/GLB/P28.glb) · [Source](electronics.py) |
| <img src="../design/Components/Renders/P29.jpg" width="96" alt="P29"> | [P29](step/P29.step) | Assorted ceramic capacitors | 30 pieces | F | 7 × 26 × 3.62 | [STEP](step/P29.step) · [FreeCAD](freecad/P29.FCStd) · [Blender](blender/P29.blend) · [GLB](../design/Components/GLB/P29.glb) · [Source](electronics.py) |
| <img src="../design/Components/Renders/P30.jpg" width="96" alt="P30"> | [P30](step/P30.step) | Momentary pushbuttons | 10 pieces | F | 6 × 7.4 × 8.45 | [STEP](step/P30.step) · [FreeCAD](freecad/P30.FCStd) · [Blender](blender/P30.blend) · [GLB](../design/Components/GLB/P30.glb) · [Source](electronics.py) |
| <img src="../design/Components/Renders/P31a.jpg" width="96" alt="P31a"> | [P31a](step/P31a.step) | Logic-level MOSFETs | 2 pieces | F | 29 × 10.25 × 4.54 | [STEP](step/P31a.step) · [FreeCAD](freecad/P31a.FCStd) · [Blender](blender/P31a.blend) · [GLB](../design/Components/GLB/P31a.glb) · [Source](electronics.py) |
| <img src="../design/Components/Renders/P31b.jpg" width="96" alt="P31b"> | [P31b](step/P31b.step) | NPN transistors | 4 pieces | F | 21 × 4.8 × 3.72 | [STEP](step/P31b.step) · [FreeCAD](freecad/P31b.FCStd) · [Blender](blender/P31b.blend) · [GLB](../design/Components/GLB/P31b.glb) · [Source](electronics.py) |
| <img src="../design/Components/Renders/P31c.jpg" width="96" alt="P31c"> | [P31c](step/P31c.step) | Rectifier diodes | 6 pieces | F | 52 × 2.74 × 2.74 | [STEP](step/P31c.step) · [FreeCAD](freecad/P31c.FCStd) · [Blender](blender/P31c.blend) · [GLB](../design/Components/GLB/P31c.glb) · [Source](electronics.py) |
| <img src="../design/Components/Renders/P31d.jpg" width="96" alt="P31d"> | [P31d](step/P31d.step) | Electrolytic capacitors | 4 pieces | F | 28 × 8 × 8 | [STEP](step/P31d.step) · [FreeCAD](freecad/P31d.FCStd) · [Blender](blender/P31d.blend) · [GLB](../design/Components/GLB/P31d.glb) · [Source](electronics.py) |

## Additional electronics

| Preview | Model | Component | Qty | Pocket | X × Y × Z (mm) | Files |
|---|---|---|---:|---|---|---|
| <img src="../design/Components/Renders/P39.jpg" width="96" alt="P39"> | [P39](step/P39.step) | 10 kΩ potentiometers | 2 pieces | A | 16 × 22 × 25.5 | [STEP](step/P39.step) · [FreeCAD](freecad/P39.FCStd) · [Blender](blender/P39.blend) · [GLB](../design/Components/GLB/P39.glb) · [Source](electronics.py) |
| <img src="../design/Components/Renders/P40.jpg" width="96" alt="P40"> | [P40](step/P40.step) | PNP transistors | 2 pieces | F | 21 × 4.8 × 3.72 | [STEP](step/P40.step) · [FreeCAD](freecad/P40.FCStd) · [Blender](blender/P40.blend) · [GLB](../design/Components/GLB/P40.glb) · [Source](electronics.py) |
| <img src="../design/Components/Renders/P41.jpg" width="96" alt="P41"> | [P41](step/P41.step) | 1N4148 signal diodes | 4 pieces | F | 51 × 1.93 × 1.93 | [STEP](step/P41.step) · [FreeCAD](freecad/P41.FCStd) · [Blender](blender/P41.blend) · [GLB](../design/Components/GLB/P41.glb) · [Source](electronics.py) |
| <img src="../design/Components/Renders/P42.jpg" width="96" alt="P42"> | [P42](step/P42.step) | NE555 timer ICs | 2 pieces | F | 9.72 × 7.89 × 6.72 | [STEP](step/P42.step) · [FreeCAD](freecad/P42.FCStd) · [Blender](blender/P42.blend) · [GLB](../design/Components/GLB/P42.glb) · [Source](electronics.py) |
| <img src="../design/Components/Renders/P43.jpg" width="96" alt="P43"> | [P43](step/P43.step) | LM358 dual operational amplifier | 1 piece | F | 9.72 × 7.89 × 6.72 | [STEP](step/P43.step) · [FreeCAD](freecad/P43.FCStd) · [Blender](blender/P43.blend) · [GLB](../design/Components/GLB/P43.glb) · [Source](electronics.py) |
| <img src="../design/Components/Renders/P44.jpg" width="96" alt="P44"> | [P44](step/P44.step) | 74HC595 shift register | 1 piece | F | 19.3 × 7.89 × 6.72 | [STEP](step/P44.step) · [FreeCAD](freecad/P44.FCStd) · [Blender](blender/P44.blend) · [GLB](../design/Components/GLB/P44.glb) · [Source](electronics.py) |
| <img src="../design/Components/Renders/P45.jpg" width="96" alt="P45"> | [P45](step/P45.step) | Slide switches | 2 pieces | F | 24 × 6.5 × 15 | [STEP](step/P45.step) · [FreeCAD](freecad/P45.FCStd) · [Blender](blender/P45.blend) · [GLB](../design/Components/GLB/P45.glb) · [Source](electronics.py) |
| <img src="../design/Components/Renders/P46.jpg" width="96" alt="P46"> | [P46](step/P46.step) | Pin header strips | 2 strips | F | 101.6 × 11.54 × 2.54 | [STEP](step/P46.step) · [FreeCAD](freecad/P46.FCStd) · [Blender](blender/P46.blend) · [GLB](../design/Components/GLB/P46.glb) · [Source](electronics.py) |
