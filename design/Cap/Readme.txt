Buildica Inventor Kit   /   Removable cap for the X2D

Open Print-the-lid.pdf first. The faces are 304.8 × 228.6 mm overall.
Use a real self-healing mat for blade work. The plastic prototype is a
lid and a visual reference for measuring. Keep both surfaces flat.

FIRST PRINT
X2D/00-Check-first.3mf makes a seam pair and one slot. Try the slot on
your tray. Check/Tab-sample.stl is an optional test tab if needed.
The other three STL pieces in Check are also in the test plate.
Use the main nozzle on the X2D at 100% scale. Set plate, filament,
layer height and machine in the slicer. 3MF files are geometry only.

CHOOSE ONE PAIR
X2D/01-Left-Grid and 02-Right-Grid have engraved front graphics.
Choose sunflower or tomato and fill the recesses with dark paint.
Test first. A filament swap after 1.60 mm is also possible, but a
light top colour may show a dark base through the last two layers.
X2D/01-Left-Flat and 02-Right-Flat have smooth surfaces for decals.
Both pairs fit the same unaltered R5 box and use five flat keys.
The joints allow vertical separation. To lift both sides together,
test the fit and bond the edges off the box. Do not bond the lid to
the tray. Each piece occupies 160.27 × 228.6 × 2 mm on the bed.
The box tabs align the lid. They do not lock it for transporting.

PRINT OR EDIT
Use 3MF or STL for slicing. STEP files retain original centred XY
coordinates, with Z zero at the lid underside. To assemble with the
R5 case in CAD, translate the cap by +43 mm in Z. The clearance is
0.30 mm per side around all six tabs. Bare tips stand 0.80 mm proud.
For a larger printer, use Whole-Grid or Whole-Flat by itself.
The rigid two-piece GLB and Blender previews show the grid with
contrast fill and optional reverse artwork. Print meshes have no
separate ink or film layer. The whole cover is a prototype.

ARTWORK
Use Front-metric for sunflower or Front-metric-tomato for red on
the Flat model. The optional inch side fits either
version. Each face has a true-size PDF and a two-sheet A4 alternative.
Use thin stock and avoid applying any adhesive on your cutting mat.
Material thickness affects tab exposure. Recheck against a ruler.
The drawings and STEP files use the nominal 12 × 9 inch size. Check
the real mat before using the layout as a reference for slot locations.

REGENERATE IN A COPY
Source/cap.py writes print meshes, plate layouts and the seam tests.
Source/solid.py --engrave writes all six mechanical STEP solids.
Source/front.py and Source/Reverse/reverse.py write the printed sheets.
Use front.py --red to regenerate the tomato version.
Run with Python 3.12 and dependencies listed in Source/requirements.txt.
Use Inkscape on PATH to convert the actual supplied logo for the artwork.
The complete kit has the tray and bin source for Check/Validation.
The small tab test is copied from Outer-box/Fit-test in the full kit.
