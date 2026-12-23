Buildica   /   Jumper ribbon model    /    P17a, P17b, P17c

Run in a working copy. From this directory, use Blender 4.3 in batch mode.
    blender -b -P make.py

This regenerates Ribbon.blend, Ribbon.glb, bounds.txt and Ribbon.jpg.
The Blender file contains five meshes, all in mm, with a shared origin at
the centre of the bundle on the bottom plane. The GLB uses metres.

To check insulation clearance and jacket lengths with NumPy and SciPy, run
    python leads.py

These are representative components. The model uses 200 mm of insulated
jacket between the backs of two housings on each wire, 1.35 mm insulation
diameter and 1.52 mm pitch at the bend. Each of the 3 ribbons stays whole
through the bend. The factory ends must have enough slack to fan each row
out to 40 connectors at 2.54 mm pitch. The drawing allows about 60 mm of
free lead near each connector. It assumes the six rows can stagger slightly.
The innermost centreline bend is R7. Check the actual jacket rating.
The model does not simulate stiffness, slip, spring-back or packaging.
Use the real ribbons to confirm fit without pressure before a full build.
