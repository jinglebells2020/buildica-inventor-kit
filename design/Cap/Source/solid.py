"""Parametric smooth R5 STEP blanks. In this file the global underside is at z0."""
from cap import *
import cadquery as cq
def wire(r,z):
 return cq.Wire.makePolygon([cq.Vector(x,y,z) for x,y in list(r.coords)[:-1]],close=True)
def prism(p,z,h):
 return cq.Solid.extrudeLinear(wire(p.exterior,z),[wire(i,z) for i in p.interiors],(0,0,h))
def blank3d():
 b=cq.Workplane('XY').box(304.8,228.6,H,centered=(True,True,False)).edges('|Z').fillet(5).val()
 holes=[cq.Solid.makeBox(w,d,4,(x-w/2,y-d/2,-1)) for x,y,w,d in SLOTS]
 return b.cut(*holes)
def solids():
 whole=blank3d()
 a={'Whole':whole,'Left':whole.intersect(prism(left-seam,-1,4)),'Right':whole.intersect(prism(right-seam,-1,4))}
 return a
def export(s,name):
 assert s.isValid() and len(s.Solids())==1
 dst=str(OUT/'STEP'/(name+'.step'))
 s.exportStep(dst)
 copy=cq.importers.importStep(dst).val()
 assert copy.isValid() and len(copy.Solids())==1 and abs(copy.Volume()-s.Volume())<.01
 print(name,'mm3',round(copy.Volume(),3),flush=True)
if __name__=='__main__':
 shapes=solids()
 for k,s in shapes.items():export(s,k+'-Flat')
 if '--engrave' in sys.argv:
  details=clean(draw())
  for k in ['Left','Right','Whole']:
   v=shapes[k]
   cuts=[prism(g,FLOOR,1) for g in polylist(details) if g.intersects(regions[k])]
   print(k,len(cuts),'tools',flush=True)
   x=v.cut(*cuts)
   assert abs(v.Volume()-x.Volume()-(H-FLOOR)*(regions[k]&details).area)<.1
   export(x,k+'-Grid')
