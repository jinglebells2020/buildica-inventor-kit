"""Verify the Buildica motion layout against actual R2 bin STEP files using CadQuery. python check.py ../design/Print/STEP/Parts"""
import sys,math,itertools
from pathlib import Path
import cadquery as cq
folder=Path(sys.argv[1])
def box(x,y,z,w,d,h): return cq.Solid.makeBox(w,d,h,(x-w/2,y-d/2,z))
def cyl(x,y,z,r,h): return cq.Solid.makeCylinder(r,h,(x,y,z))
def test(k,parts):
 shell=cq.importers.importStep(str(next(folder.glob(k+'-*.step')))).val()
 print('Bin',k,'  bounding solids in bin-local coordinates, mm')
 for name,o in parts.items():
  bb=o.BoundingBox()
  assert 2.-1e-6 <=bb.zmin and bb.zmax<=36.
  print(f'{name:14}   X {bb.xmin:6.2f}..{bb.xmax:6.2f}   Y {bb.ymin:6.2f}..{bb.ymax:6.2f}   Z {bb.zmin:6.2f}..{bb.zmax:6.2f}')
  assert shell.intersect(o).Volume()<1e-6,name
  for dz in [1,18,35.8]:
   assert shell.intersect(o.translate((0.,0.,dz))).Volume()<1e-6,name
 for (k1,a),(k2,b) in itertools.combinations(parts.items(),2):
  assert a.intersect(b).Volume()<1e-6,(k1,k2)
 print('No volumetric overlap with other envelopes or bin walls. Bin insertion sampled at +1, +18, +35.8 mm.\n')
p={}
for s in [-1,1]:
 body=box(-10*s,11.8*s,2,67,22.8,23)
 axle=box(-32*s,11.8*s,10,6,41,6)
 p['P04 '+str(s)]=body.fuse(axle)
 p['P37 '+str(s)]=box(0,16.2*s,25.8,56,30.5,8.4).fuse(box(25.5*s,11.8*s,12,4,16,14))
 p['P26 '+str(s)]=box(54*s,0,2,13,38,23)
test('C',p)
test('D',{'P05 '+str(s):cyl(33.5*s,0,2,32.65,26.2) for s in [-1,1]}|{'P03 hardware':box(0,0,28.5,116,60,6)})
test('E',{'P24':box(-32.5,0,2,70,44,32)} | {'P03 '+str(i+1):box(31.25,y,2,55.5,14.5,33) for i,y in enumerate([-23.25,-7.75,7.75,23.25])})
