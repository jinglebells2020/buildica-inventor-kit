Buildica Inventor   /   Engraved panels and sliding lids

P and S have a 0.4 mm recess on the top face. The base thickness under
the artwork is 1.6 mm. The Glim mark on P is 22 mm tall. The mark on S
is 16.5 mm tall. Their nearest through-cut clearances are 4.91 mm and
2.55 mm. The sliding lids have a 0.4 mm recess over a 1.4 mm base.
All mounting holes, channels, stock thicknesses and assembly origins
are unchanged. The engraving is geometric and uses a single filament.
Contrasting colour in a recess can be added with paint after printing.
Test the surface finish, fine details and mechanical fit on a print.

Regeneration
Use a working copy. The following two commands run from the CAD folder.
Each command replaces generated files inside that working copy.
Use CadQuery 2.7, NumPy and lib3mf 2.5, as for the original R2 build.

    python Source/pockets.py ../Print
    python Brand/build.py ../Print ../Print

Run the second command only on an unmarked R2 output. It replaces the
P and S solid models in STEP and STL, the Stack STEP assembly and two
X2D plates, 04-Panels-and-head and Project-first-Servo-lab. The plate
part counts and placement transforms are checked after writing.
For an independent copy supply a fresh output directory as argument two.
The optional third argument is an existing folder for assembly-space
render meshes. The STL parts in the Print folder remain on Z zero.

To regenerate the two storage cases from the same CAD folder, run

    python ../Small-parts/Source/cases.py ../Print/STEP/Parts/F-Supply.step ../Small-parts

Small-parts/Source carries its own copy of engrave.py and art.json.
Keep the two copies together if revising the lid design. Geometry
uses the original Buildica logo and pixel Glim vector paths simplified
to closed outlines for one-colour engraving. The colour boundaries are
represented by recessed outlines. The supplied art.json contains the
millimetre coordinates and inner contours. No fonts or network calls
are needed. Panel-checks.txt and Panels.csv record digital checks.
