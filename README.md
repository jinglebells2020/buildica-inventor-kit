<img src="design/Outer-box/Source/logo.svg" width="172" alt="Buildica">

# Inventor Kit · CAD

**[Open the loaded FreeCAD model](assemblies/Buildica.FCStd)**  ·  **[Get the full STEP assembly](assemblies/Buildica-Full.step)**  ·  **[Find a component](components/README.md)**

<img align="right" src="storage/Views/Stack.jpg" width="38%" alt="Buildica prototype with the mat lifted above the cable and electronics trays and the six lower project bins">

The kit has a one-piece base, six removable project bins, two covered organizers, two lift-out trays and a removable cutting mat. The full assembly places the entire 49-line parts list inside the case.

## Start here

**FreeCAD 1.0** — Open [Buildica.FCStd](assemblies/Buildica.FCStd). The mat starts hidden. Select the mat inside **09 Cutting mat** and press Space to reveal it. Hide **07 Upper left** and **08 Upper right** to see the bins underneath. Change a tray’s Placement to move it with its contents.

**Fusion, SolidWorks, Onshape and other STEP readers** — Import [Buildica-Full.step](assemblies/Buildica-Full.step) in millimetres. Hide the cover in the assembly tree. For a lighter file, start with [Buildica.step](assemblies/Buildica.step) and add [Contents.step](assemblies/Contents.step) at the same origin when needed.

**Blender** — Open an [individual, unjoined component scene](components/blender) for access to its smaller parts. For a visual overview start with [All-components.blend](design/Studio/All-components.blend) or import the [exploded product GLB](storage/Views/Stack.glb). The image shows the branded print prototype. The CAD master uses an unsplit base and a smooth, unsplit mat.

<br clear="right">

## Choose the file for the job

| I want to… | Open |
|---|---|
| Change a part dimension | [CadQuery sources and rebuild instructions](docs/engineering.md) |
| Select one of the 49 component models | [Illustrated catalog](components/README.md) · [STEP](components/step) · [FreeCAD](components/freecad) · [Blender](components/blender) · [Dimension index](components/index.csv) |
| Place components in a new assembly | [FreeCAD library](assemblies/Components.FCStd) · [STEP library](assemblies/Components.step) |
| Inspect the complete pack | [Packing guide](storage/Packing-guide.pdf) · [Inventory](storage/Pack-list.csv) · [All positions](assemblies/Placements.csv) |
| Modify the shell | [One-piece base](assemblies/Base-One-Piece.step) · [Two print halves](design/Outer-box/Buildica-R5.step) |
| Work on the lid | [Smooth cap](design/Cap/STEP/Whole-Flat.step) · [Engraved cap](design/Cap/STEP/Whole-Grid.step) · [Double-sided artwork](design/Cap/Artwork) |
| Locate the six mat slots | [1:1 DXF](assemblies/Mat-profile.dxf) · [Slot centres from lower left](assemblies/Mat-slots.csv) |
| Change the storage | [Bins, panels and fittings](design/Print/STEP/Parts) · [Cases and sliding lids](design/Small-parts/STEP) · [Upper trays](storage/CAD/Tier.step) |
| Prototype a project | [Build guide](design/Build-guide.pdf) · [Rover](design/Print/STEP/Rover.step) · [Pan head](design/Print/STEP/Pan-head.step) · [Alternate car half](design/Half-tray) |
| Print the current kit | [X2D and P1S queue](manufacturing/Start-here.txt) · [Plate list](manufacturing/Plate-list.csv) · [Geometry-only plates](manufacturing/Geometry-only) |

After cloning or unzipping, open **[Browse.html](components/Browse.html)** locally for a searchable visual parts shelf. The [packing finder](storage/Find-a-part.html) and [print planner](manufacturing/Print-planner.html) also work offline. GitHub displays source when you follow an HTML link on the site.

## What fits where

| Section | Contents and reuse |
|---|---|
| A · Drive | Battery case, OLED, encoder and pots. The bin carries the TT drive assembly in the rover. |
| B · Controller | Two ESP32 boards, two breadboards, two perfboards, joystick and motor driver. |
| C · Sonar | TT motors, motor leads and brackets. Its face accepts the ultrasonic module during a build. |
| D · Mounting grid | Both wheels and the servo hardware. The grid accepts prototype hardware. |
| E · Servo | Four SG90 servos with lead space and a pan-and-tilt set. |
| F · Supply | Two lidded small-parts cases, standoffs, screws with nuts and a ceramic-capacitor layer. |
| Upper left | 40 male–male, 40 male–female and 40 female–female jumper wires, two USB leads and a provisional power harness. |
| Upper right | Sensor and interface boards, LEDs, the motor bridge, rails, sonar head, links, guides, pointer, skid and washers. |

The [original supplier list](reference/Original-components.csv) had 41 lines. The [current list](design/Inventor-kit-components-R2.csv) retains all 41 and adds P39–P46. The [manifest](design/Components/Manifest.csv) gives each part variant a unique model key.

## Design limits

- The nominal footprint is **304.8 × 228.6 mm**. The loaded case is **73.8 mm** tall to the tips. The mat rests at 71 mm. Six beveled locating tabs extend 0.8 mm above a 2 mm mat. They lift straight out. The lid has no hinge or latch.
- A **5 mm corner radius** was estimated from the supplied photo. Check the real outline, thickness and slot coordinates before modifying a purchased mat. Use a proper cutting mat for blades. Printed caps are fit prototypes.
- The electronic models are dimensioned layout references based on representative variants. Check your supplier’s boards, connectors, fasteners and protected cable bundles before fabrication. Read the [verification notes](docs/verification.md).
- The stored layout uses both upper trays. The earlier one-tier pictures and optional project builds in [design](design) illustrate other configurations. A physical pack-out and durability trial remain outstanding.

The two-printer queue assumes the standard **right base half is already printed**. Its [original plate](design/Outer-box/Plates/02-Right.3mf) is included for a fresh build. Keep the optional car half separate. All 3MF projects require slicing and review on your own printer.

[Source map and rebuild commands](docs/engineering.md) · [Checks and assumptions](docs/verification.md) · [Component visual catalog PDF](design/Components/Parts-catalog.pdf)

[Open an offline Git copy or publish privately](docs/github.md)
