# Editing the Inventor Kit

## Pick a starting point

For enclosure edits, use [the mechanical assembly](../assemblies/Buildica.step). This has the actual solids of the shell, organizers, trays and loose fittings. For testing a new arrangement, use [the loaded FreeCAD document](../assemblies/Buildica.FCStd). Each bin or lift-out tray is a movable part group. The CAD files contain solid geometry with placements. The Python sources hold the construction dimensions and operations.

For example, to change the spacing between the ultrasonic barrels, first edit `sonar()` in [boards.py](../components/boards.py). Its two X centres currently sit at −13 and +13 mm. Change the corresponding openings in [pockets.py](../design/CAD/Source/pockets.py) and any carrier you intend to use. Update the hardware checks against measured parts. Regenerate the printed parts before rebuilding the complete assembly.

| Design area | Edit | Regenerated result |
|---|---|---|
| Base, bevel, tab pitch, rim | [tray.py](../design/Outer-box/Source/tray.py) and [brand.py](../design/Outer-box/Source/brand.py) | [Single base](../assemblies/Base-One-Piece.step) and optional print halves |
| Mat and six rectangular slots | [cap.py](../design/Cap/Source/cap.py), [solid.py](../design/Cap/Source/solid.py) | [Smooth and engraved STEP](../design/Cap/STEP) |
| Bin walls, through holes, decks and hardware | [pockets.py](../design/CAD/Source/pockets.py) · [drive.py](../design/CAD/Source/drive.py) · [branding](../design/CAD/Brand/Readme.txt) | [Bin and project parts](../design/Print/STEP) |
| Cases and sliding covers for F | [cases.py](../design/Small-parts/Source/cases.py) | [Organizer stack](../design/Small-parts/STEP/Stack.step) |
| Upper trays and tab pockets | [deck.py](../storage/Source/deck.py) | [Tier STEP](../storage/CAD/Tier.step) |
| Placement and packing | [layout.py](../storage/Source/layout.py) · [F pocket calculation](../storage/Checks/F/Check-F.py) · [loaded assembly script](../tools/build_contents.py) | [Placement table](../assemblies/Placements.csv) |
| Electronics and moving parts | [model dispatcher](../components/library.py), [boards](../components/boards.py), [mechanics](../components/motion.py), [wiring](../components/wiring.py), [discretes](../components/electronics.py) | [Individual STEPs](../components/step) and two libraries |
| Appearance and Blender | [Visual model scripts](../design/CAD/Readme.txt) · [editable scenes](../design/Studio) | [Component GLBs](../design/Components/GLB) and [rendered examples](../design/Components/Renders) |

The optional [half-shell vehicle](../design/Half-tray/Read-me.txt) and the bin set have their own copies of some geometry constants. A change to the shell dimensions must be carried through to the separate bin, tier, cap and template scripts. Existing rendered pictures, packing guides, plates and scenes are snapshots. Regenerate affected outputs after a design change.

## Coordinates

Use millimetres for CAD. The master origin is the centre of the outer underside. With the front logo facing you, X increases right, Y toward the back, Z upward. The bin centrelines are at X ±71.5 and Y −71.25, 0 and +71.25. Their bottoms sit at Z 3. The upper tray bottoms are at Z 43, and the mat underside sits at Z 71.

- [Hardware.csv](../assemblies/Hardware.csv) gives each structural solid’s footprint centre, bottom elevation, size, volume and display colour.
- [Placements.csv](../assemblies/Placements.csv) gives packed contents in the same coordinate system. Centre X, Centre Y and Base Z describe the resulting bounding box. For the actual transform, rotate about the recorded local axis through the origin, then apply Move X, Y and Z. The wheel and motor models have their origin on the axle.
- [F-positions.csv](../storage/Checks/F/F-positions.csv) uses the underside of bin F. Add (71.5, 71.25, 3) to convert to assembly coordinates.
- [Mat-profile.dxf](../assemblies/Mat-profile.dxf) and [Mat-slots.csv](../assemblies/Mat-slots.csv) have their origin at the **lower left of the bounding rectangle**. Subtract (152.4, 114.3) for assembly X and Y. The outline has four R5 arcs. Use only the SLOTS layer if your mat is already the correct size. Verify the scale and actual tab positions on scrap first.
- STEP files preserve solids and names. STL is unitless and the print meshes assume mm. GLB is a visual format using metres. The artwork uses real-size and tiled PDF pages.

## Rebuild with Python

All outputs are supplied. To change the geometry, work on a branch or a copy. The generators overwrite their matching outputs. Python 3.12 and CadQuery 2.7 were used for CAD. Run these commands at the repository root in an activated virtual environment.

```sh
python -m pip install -r requirements.txt
python tools/build_library.py
python tools/build_case.py
python tools/build_contents.py
python tools/build_index.py
python tools/check_placement.py
python storage/Checks/Jumper/Source/leads.py
```

The library script can also take one or more model keys, for example `python tools/build_library.py P03 P09 P39`. It refreshes the selected STEP files and the corresponding dimension rows. Rebuild the assemblies after changing any component. The contents generator also emits the five separately stored servo and logic-set subparts. It creates an ignored `out/transfer` folder used by FreeCAD and the placement checks.

### Native FreeCAD documents

Use the Python interpreter that matches the installed FreeCAD 1.0 libraries. This is often a separate interpreter from the CadQuery virtual environment. The exporter uses the FreeCAD application module and Part kernel in headless mode. It embeds shapes, positions and colour data. No macros run when opening the files. On Debian with FreeCAD 1.0 the command used was

```sh
FREECAD_LIB=/usr/lib/freecad/lib /usr/bin/python3 tools/build_freecad.py
FREECAD_LIB=/usr/lib/freecad/lib /usr/bin/python3 tools/build_freecad_parts.py
```

Run both commands after `build_contents.py`. The second command writes one native document per model with each solid individually movable. If FreeCAD is unavailable, use the STEP outputs. Re-run [the supplied checks](verification.md) after updating outputs.

### Blender component scenes

Use the [individual Blender files](../components/blender) to edit an LED material, remove a cable, or change visible labels without separating a joined mesh. Each scene has a parent empty for moving the entire example and maintains millimetre scene units. Some visuals show an assortment. These visual files and the CAD models use separate sources. The overview scenes use locally embedded meshes. Blender may retain historical append paths in their asset metadata.

To regenerate the individual scenes in Blender 4.3, run the following from the repository root. Append `-- P01` to rebuild only that board.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P tools/build_blender.py
```

### Regenerate printed designs when needed

The [outer shell](../design/Outer-box/Read-me.txt), [bins](../design/CAD/Readme.txt), [cases](../design/Small-parts/Readme.txt), [lid](../design/Cap/Readme.txt) and [upper tray](../storage/Start-here.txt) have independent generators. The commands below refresh bins, branding, cases and tier from the repository root in a working copy.

```sh
python design/CAD/Source/pockets.py design/Print
python design/CAD/Brand/build.py design/Print design/Print
python design/Small-parts/Source/cases.py design/Print/STEP/Parts/F-Supply.step design/Small-parts
python storage/Source/deck.py
python storage/Source/layout.py
```

Afterward regenerate the master assemblies. Use `design/Outer-box/Source/build.py` for the split shell. Check [the original cap sources](../design/Cap/Source) for the print mesh, true-solid cover and artwork. Re-slice changed models and replace affected print projects deliberately.

## Using the result

The [P1S and X2D folder](../manufacturing) is a nine-plate production queue plus a release test. It assumes the standard right bottom half is on hand. The [geometry-only copies](../manufacturing/Geometry-only) preserve placements for another slicer. Do not add duplicate production sets. Compare your build against [project fasteners](../design/Print/Hardware.csv) before assembling the rover, servo rig or scanner. Hardware in an example build can exceed the packed kit’s stock sizes.
