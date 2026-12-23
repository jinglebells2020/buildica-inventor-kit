# Verification and open dimensions

The checked model is a design reference. A positive fit result applies to the nominal geometry. Only the standard right printed base half was reported complete. The assembled two-tier kit, real hardware and actual cutting mat still need a physical trial.

## Digital checks

| Check | Result |
|---|---|
| Parts list | The 41 source entries are unchanged. Eight added entries give 49 distinct model keys under 43 order codes. |
| Stored quantity | The 49 rows account for 344 mixed units, including individual wires, pairs, strips and sets. A total of 358 placed content objects includes separately stored subparts and two packaging references. |
| Mechanical CAD | A single branded base, six bins, two panels, four organizer pieces, two upper trays, 16 fittings and a mat make 32 mechanical pieces. The assembly measures 304.8 × 228.6 × 73.8 mm. The combined [loaded STEP](../assemblies/Buildica-Full.step) reimported with 2,487 constituent solids and matched the total volume of the separate 32-piece and 2,455-solid assemblies. |
| Component CAD | 49 single-item or set references and five extra subpart files were read back as solid STEP geometry. One library arrangement contains 731 constituent solids. |
| Individual documents | 49 FreeCAD component documents reopened with 731 named solids in total. The 49 separate Blender scenes reopened with 4,072 editable objects plus the parent handles. |
| Loaded FreeCAD | 390 movable references across ten groups. Reopened in FreeCAD 1.0. Both upper groups were moved up 60 mm in a scratch copy. All 126 left and 51 right children followed. |
| Interference | All 208 packed shape definitions were checked internally. The loaded scene passed a bounding-box screen and 894 solid pair checks with a 0.0001 mm³ intersection threshold. Nominal jumper-to-jumper separation was calculated separately. |
| Folded leads | Three ribbons of 40. The sampled centre-line check covers all 7,140 pairs and estimates a conservative minimum separation of 1.433 mm for a 1.35 mm jacket. The assumed inside centre-line bend radius is 7 mm. |
| Cover | Six slot centres and dimensions in the DXF were checked against the plain cap solid. Actual mat thickness and radius need confirmation. |
| Printer files | The 46 project and geometry 3MF packages passed ZIP checks and have a model entry with no embedded G-code. Existing print projects need local slicing. |

**Reading the numbers.** A single component may contain many solids such as pins, a board and a connector. P23 counts once in the inventory, even though the buffer, two capacitors and two divider resistors have individual positions. The 12 P38b nuts are positioned on the matching P38a screws. Each servo has an additional lead and horn set. The jumper sleeve and band take space without adding to order quantities. The 390 objects therefore represent 32 mechanical pieces and 358 placed contents.

## Physical checks to prioritize

1. Measure the delivered mat. The nominal model uses 304.8 × 228.6 × 2 mm and R5 corners. A 0.08-inch sheet is 2.032 mm, leaving 0.768 mm nominal tab exposure. Align the pattern on scrap and test the [tab gauge](../storage/X2D/00-Tab-check.3mf) before cutting a real mat. Each 10 × 3 tab enters a 10.6 × 3.6 opening with 0.3 mm per side. The six bevels locate the mat without retaining it against inversion.
2. Measure the two TT gearboxes, their mounting brackets, shaft flats and wheel widths. The model uses a round axle and bore for clearance. The assumed hole pattern on a loose bracket may differ from that of the purchased motor. Test the actual drive interface before relying on torque transfer.
3. Check the SG90 ear spacing, spline diameter, leads and horn screw length. Confirm the exact ESP32 layout, USB connector height, joystick travel and sensor projection. The ESP32 example has 30 pins. The selected QMI8658 and microphone modules may vary.
4. Trial-pack the actual 120 wires. Flexible, separately fanned lead ends and the specified pitch are assumptions. The cable models show storage envelopes or representative bends. Do not force a stiff bonded ribbon into the modeled turn.
5. Test all parts with necessary insulation, static protection and sleeves. The assumed clearance above B is only 1.5 mm. Layer positions reserve space for protective material that may be hidden in the models. A nominal fit does not evaluate shock, friction, flex, heat or repeated use.
6. Verify P22 protection hardware, P23 logic set, P36 adapters and P38 screw lengths with a supplier. P28 values, individual transistor types and some ratings remain undecided. Reference leads and pinouts do not define a circuit. Remove cells for storage and disconnect power while assembling. Use proper level conversion for 5 V signals going into 3.3 V ESP32 inputs.

## Repeat the checks

From the repository root in a working copy, run the first command with Python’s standard library. The other commands use the [CAD environment](engineering.md). The storage checks may rewrite their corresponding reports and CSVs. The last command consumes transfer files created by `python tools/build_contents.py`.

```sh
python tools/verify.py
python tools/verify.py --cad
python design/CAD/Source/check.py
python storage/Checks/Motion/check.py design/Print/STEP/Parts
python storage/Checks/F/Check-F.py design
python storage/Checks/Jumper/Source/leads.py
python storage/Source/verify.py
python tools/check_placement.py
```

The checks cover storage and selected project mounting paths. [The project hardware table](../design/Print/Hardware.csv) lists extra fixings that may be needed. Project examples and the spare half-car shell are outside the simultaneous packing count.
