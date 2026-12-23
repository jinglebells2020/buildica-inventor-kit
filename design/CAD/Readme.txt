BUILDICA INVENTOR R2   /   DESIGN AND VERIFICATION

Mechanical source in Source
Run in a copy of the full package, with the current directory here in CAD.
Python with cadquery 2.7.0, numpy 2.3.5, lib3mf 2.5.0. The layer checker also uses SciPy and VTK.

  python Source/pockets.py ../Print
  python Brand/build.py ../Print ../Print
  python Source/check.py
  python Source/sections.py ../Print/STL --csv section.csv

The first command regenerates the plastic X2D parts, including the optional
project plates, and will overwrite matching outputs. Work in millimetres.
The STEP parts retain assembly coordinates. The STL parts sit on Z zero
and are oriented for printing. Use the STEP solids for adjustment in CAD.
The STEP assemblies contain printed bodies only. The moving head and
panel are separate assemblies, since the servo and horn are purchased.

Source/check.py tests the STEP assemblies against a reference R5 shell
and selected simplified hardware envelopes. Clearances.txt is the run
log. The checks do not establish that every electronic part fits at once,
that a wiring route works, or that joints survive repeated loads.
section.csv records topology, solid volume and closed loops at 0.2 mm
section spacing. The guide covers the intended fit checks. See the
dedicated folders for the separate right half and small parts cases.

Blender component scripts here in CAD
Blender 4.3 with Python, Cycles CPU. To regenerate one visual in a copy
of the package, for example a dial control, run from this directory

  blender -b -P catalog.py -- P39

This overwrites its matching Components/GLB and Components/Renders
files and writes an object library under CAD/lib. Omit P39 after --
to rebuild every component in CSV order. P17, P31 and P38 use suffixes
a, b and so on to distinguish lines. The component library is visual.
Use measured parts or supplier drawings for final engineering.

Studio contains the actual editable Blender scenes. Select all and
frame selected if needed. GLB uses metres according to glTF convention.
Use Print/STL or Print/X2D for manufacturing. The viewer and the Blender
scenes do not update automatically after CAD or component changes.
