"""Buildica / X2D tier. Run in a copy using the full Buildica folder as argument.
Python 3.12, CadQuery 2.7, NumPy 2, lib3mf 2.5. All dimensions in mm."""
from pathlib import Path
import sys,json,math
import cadquery as cq
import numpy as np,lib3mf as mf
out=Path(__file__).resolve().parents[1]
src=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else out.parent/'design'
sys.path.insert(0,str(src/'Outer-box'/'Source'))
from tray import locating_tab,zero,single,coupons
for k in ['CAD','Checks','X2D','STL']:(out/k).mkdir(exist_ok=True)
H=28.; base=2.2
def box(x,y,z,w,d,h,r=0):
 p=cq.Workplane('XY').box(w,d,h,centered=(True,True,False))
 if r:p=p.edges('|Z').fillet(r)
 return p.val().translate((x,y,z))
# Left half in assembly XY. Rotate this same print 180 degrees for the right half.
floor=box(-76.4,0,0,152.,228.6,base,5).translate((0,0,0))
# Round the two outer corners to R5. Minimal radius at the centre seam.
floor=single(floor.fuse(box(-7.4,0,0,14.,228.6,base,1.2)))
floor=cq.Workplane(obj=floor).faces('<Z').edges().chamfer(.25).val()
rim=box(-74.4,0,1.6,148.,220.6,H-1.6,1).cut(box(-74.1,0,1,142.6,214.6,H+1,1.4))
# Full-width stiffener between two storage bays, scooped in the middle.
rail=box(-74.1,0,2,144.,2,19.)
scoop=cq.Solid.makeCylinder(23,6,(-74.1,-3,32),(0,1,0))
rail=rail.cut(scoop)
tab=locating_tab().translate((0,0,H-43))
def orient(part,x,y,a):
 return part.rotate((0,0,0),(0,0,1),a).translate((x,y,0))
add=[];cut=[]
for x,y,a in [(-87.4,-108.8,0),(-87.4,108.8,0),(-146.9,0,90)]:
 add.extend([orient(box(0,0,1.8,14.,5.6,2.4,.7),x,y,a),orient(tab,x,y,a)])
 cut.append(orient(box(0,0,-1,10.8,3.8,4.2),x,y,a))
left=single(floor.fuse(rim,rail,*add).cut(*cut))
right=left.rotate((0,0,0),(0,0,1),180)
piece=single(left.intersect(box(-87.4,-104.3,-1,32,20,40)))
unit={'Half':zero(left),'Rim':zero(piece),'Peg':coupons()['Tab-sample'],'Gauge':coupons()['Gauge']}
ass=cq.Assembly(name='Buildica')
for key,p in [('Left',left),('Right',right)]:
 ass.add(p.translate((0,0,43)),name=key,color=cq.Color('gold' if key=='Left' else 'tomato'))
ass.export(str(out/'CAD'/'Tier.step'))
for key,p in unit.items():
 p.exportStep(str(out/'CAD'/(key+'.step')))
 q=cq.importers.importStep(str(out/'CAD'/(key+'.step'))).val()
 assert q.isValid() and abs(q.Volume()-p.Volume())<.1
 print(key,'volume cc',round(p.Volume()/1000,2),'dimensions',tuple(round(e,3) for e in (p.BoundingBox().xlen,p.BoundingBox().ylen,p.BoundingBox().zlen)),flush=True)
assert len(cq.importers.importStep(str(out/'CAD'/'Tier.step')).solids().vals())==2
def stl_mesh(k):
 o=unit[k];file=out/'STL'/(k+'.stl')
 o.exportStl(str(file),tolerance=.012,angularTolerance=.08,relative=False,parallel=False)
 arr=np.fromfile(str(file),dtype=[('normal','<f4',3),('pos','<f4',(3,3)),('attr','<u2')],offset=84)
 tri=arr['pos'].astype(float)
 tri-=tri.min(axis=(0,1));tri[np.abs(tri)<1.e-5]=0
 arr['pos']=tri
 with open(file,'r+b') as dst:dst.seek(84);dst.write(arr.tobytes())
 verts,indices=np.unique(arr['pos'].reshape(-1,3),axis=0,return_inverse=True)
 faces=indices.reshape(-1,3)
 vol=(np.cross(tri[:,0],tri[:,1])*tri[:,2]).sum()/6.
 assert abs(vol/o.Volume()-1)<.001 and abs(verts[:,2].min())<.0001
 return verts,faces
meshes={k:stl_mesh(k) for k in unit}
w=mf.get_wrapper()
def plate(stem,layout):
 path=out/'X2D'/(stem+'.3mf')
 mdl=w.CreateModel();mdl.SetUnit(mf.ModelUnit.MilliMeter)
 parts=[]
 for k,x,y in layout:
  ob=mdl.AddMeshObject();ob.SetName(k);ob.SetPartNumber(k)
  vs,fs=meshes[k]
  ob.SetGeometry([mf.Position(tuple(z)) for z in vs.tolist()],[mf.Triangle(tuple(z)) for z in fs.tolist()])
  assert ob.IsManifoldAndOriented() and ob.IsValid(),k
  piece=unit[k].translate((x,y,0));bb=piece.BoundingBox()
  assert bb.xmin>=10 and bb.ymin>=10 and bb.xmax<=246 and bb.ymax<=246
  assert all(piece.distance(old)>5 for old in parts)
  parts.append(piece);mdl.AddBuildItem(ob,w.GetTranslationTransform(x,y,0))
 mdl.QueryWriter('3mf').WriteToFile(str(path))
 q=w.CreateModel();rr=q.QueryReader('3mf');rr.ReadFromFile(str(path))
 assert q.GetUnit()==mf.ModelUnit.MilliMeter
 items=q.GetBuildItems();nr=0
 while items.MoveNext():
  it=items.GetCurrent();cur=it.GetObjectResource();obj=q.GetMeshObjectByID(cur.GetResourceID())
  k,x,y=layout[nr]
  assert obj.IsValid() and obj.IsManifoldAndOriented() and obj.GetName()==k
  assert obj.GetTriangleCount()==len(meshes[k][1])
  assert np.allclose(it.GetObjectTransform().Fields[3][:],[x,y,0]);nr+=1
 assert nr==len(layout)
 print('Verified plate',stem,flush=True)
plate('00-Tab-check',[('Peg',74,117),('Rim',113,117),('Gauge',152,117)])
plate('01-Half-print-twice',[('Half',52,13.7)])
# Use the real wall and plain lid, whose clearance slots match the marked one.
shell=cq.importers.importStep(str(src/'Outer-box'/'Buildica-R5.step')).val()
lid=cq.importers.importStep(str(src/'Cap'/'STEP'/'Whole-Flat.step')).val().translate((0,0,43+H))
storage=cq.importers.importStep(str(src/'Print'/'STEP'/'Storage.step')).val()
assert abs(left.distance(right)-.8)<.001
print('Centre gap',left.distance(right))
for name,p in [('L',left),('R',right)]:
 q=p.translate((0,0,43))
 assert q.intersect(lid).Volume()<1e-5 and q.intersect(shell).Volume()<1e-5
 assert abs(q.distance(storage)-2.2)<.001
 for dz in [0.6,1.4,2.6,3.1]:
  assert q.translate((0,0,dz)).intersect(shell).Volume()<1.e-5 and lid.translate((0,0,dz)).intersect(q).Volume()<1.e-5
 print(name, 'R5 → tier → cap verified seated and lifted. Bin post headroom',q.distance(storage),flush=True)
print('PASS',flush=True)
