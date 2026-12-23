"""Rebuild the two 3MF plates, STEP model and test pieces. Run python build.py OUTPUT."""
from pathlib import Path
import sys, os
import numpy as np
import cadquery as cq
import lib3mf as mf
from tray import zero, single, slab, coupons
from brand import generate, DEPTH, CX, CZ, WIDTH, Y

out=Path(sys.argv[1]) if len(sys.argv)>1 else Path('Rebuilt')
out.mkdir(exist_ok=True,parents=True)
stl=out/'STL'
stl.mkdir(exist_ok=True)
plates='Plates'; test='Fit-test'
folder={k:out/k for k in (plates,test)}
for p in folder.values():p.mkdir(exist_ok=True)
a=generate()
assert a['Tray-L'].intersect(a['Tray-R']).Volume()<1e-5
ass=cq.Assembly(name='Buildica R5 shell')
for k,s in a.items():ass.add(s,name=k,color=cq.Color('wheat'))
afile=out/'Buildica-R5.step'
ass.export(str(afile))
reloaded=cq.importers.importStep(str(afile)).solids().vals()
assert len(reloaded)==2 and all(x.isValid() for x in reloaded)
assert abs(sum(x.Volume() for x in reloaded)-sum(x.Volume() for x in a.values()))<.01

# Printed at exactly the same size and orientation as the real wall.
# Extract the debossed region of the completed left tray to avoid any
# differences between the sample and production tool paths.
zone=slab(CX-56,Y-.5,112,4,31,CZ-15.5)
sample=single(a['Tray-L'].intersect(zone))
foot=slab(CX-56,Y-4,112,12,2,CZ-17)
sample=single(foot.fuse(sample))
p={k:zero(s) for k,s in a.items()}
p.update({k:v for k,v in coupons().items() if k!='Slot'})
p['Logo-test']=zero(sample)
def dimensions(v):
 b=v.BoundingBox();return [round(d,4) for d in [b.xlen,b.ylen,b.zlen]]
def stl_mesh(k):
 o=p[k]
 assert o.isValid() and len(o.Solids())==1
 file=(stl if k in a else folder[test])/(k+'.stl')
 o.exportStl(str(file),tolerance=.012,angularTolerance=.08,relative=False,parallel=False)
 dt=[('normal','<f4',3),('pos','<f4',(3,3)),('attr','<u2')]
 arr=np.fromfile(str(file),dtype=dt,offset=84)
 tri=arr['pos'].astype(float)
 tri-=tri.min((0,1));tri[np.abs(tri)<1.e-5]=0
 arr['pos']=tri
 with open(file,'r+b') as dst:dst.seek(84);dst.write(arr.tobytes())
 verts,indices=np.unique(arr['pos'].reshape(-1,3),axis=0,return_inverse=True)
 faces=indices.reshape(-1,3)
 vol=(np.cross(tri[:,0],tri[:,1])*tri[:,2]).sum()/6.
 assert abs(vol/o.Volume()-1)<.001 and abs(verts[:,2].min())<.0001,(k,vol,o.Volume(),verts[:,2].min())
 print(k,dimensions(o),round(vol,3),len(faces))
 return verts,faces
meshes={k:stl_mesh(k) for k in p}
w=mf.get_wrapper()
def buildplate(kind,stem,bed,layout):
 file=folder[kind]/(stem+'.3mf')
 mdl=w.CreateModel();mdl.SetUnit(mf.ModelUnit.MilliMeter)
 objs={};packed=[];names=[]
 for k,x,y in layout:
  if k not in objs:
   ob=mdl.AddMeshObject();ob.SetName(k);ob.SetPartNumber(k)
   vs,fs=meshes[k]
   ob.SetGeometry([mf.Position(tuple(z)) for z in vs.tolist()],[mf.Triangle(tuple(z)) for z in fs.tolist()])
   assert ob.IsManifoldAndOriented() and ob.IsValid(),k
   objs[k]=ob
  piece=p[k].translate((x,y,0))
  bb=piece.BoundingBox()
  assert bb.xmin>=7.5 and bb.ymin>=7.5 and bb.xmax<=bed[0]-7.5 and bb.ymax<=bed[1]-7.5,(k,stem,bb.xmax,bb.ymax)
  for old in packed:
   assert piece.distance(old)>4.9,(k,stem,piece.distance(old))
  names.append(k);packed.append(piece)
  mdl.AddBuildItem(objs[k],w.GetTranslationTransform(x,y,0))
 mdl.QueryWriter('3mf').WriteToFile(str(file))
 # Read back the deliverable using the 3MF Consortium's library
 q=w.CreateModel();rr=q.QueryReader('3mf');rr.ReadFromFile(str(file))
 assert q.GetUnit()==mf.ModelUnit.MilliMeter
 items=q.GetBuildItems();nr=0
 while items.MoveNext():
  it=items.GetCurrent();cur=it.GetObjectResource();obj=q.GetMeshObjectByID(cur.GetResourceID())
  k,x,y=layout[nr]
  assert obj.IsValid() and obj.IsManifoldAndOriented() and obj.GetName()==k
  assert obj.GetTriangleCount()==len(meshes[k][1])
  assert np.allclose(it.GetObjectTransform().Fields[3][:],[x,y,0])
  nr+=1
 assert nr==len(layout)
 print('Verified plate:',stem,names,flush=True)
bed=(256,256)

buildplate(plates,'01-Buildica-left',bed,[('Tray-L',48.3,13.7)])
buildplate(plates,'02-Right',bed,[('Tray-R',51.8,13.7)])
buildplate(test,'Test-plate',bed,[('Logo-test',72,103),('Key-A',68,125),('Key-B',100,125),('Tab-sample',125,131),('Gauge',163,130)])
print('ALL FILES PASS')
