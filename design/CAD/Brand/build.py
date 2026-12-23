"""Build branded deck parts from unmarked R2 data."""
from pathlib import Path
import sys
import cadquery as cq
import numpy as np
import lib3mf as mf
from engrave import engrave
source=Path(sys.argv[1])
out=Path(sys.argv[2])
if source.resolve()!=out.resolve():
    import shutil
    if out.exists() and any(out.iterdir()):
        raise FileExistsError("For a separate branded copy, use a new destination directory.")
    shutil.copytree(source,out,dirs_exist_ok=True)
def stem(k):return next((source/'STEP'/'Parts').glob(k+'-*.step')).stem
def load(k):return cq.importers.importStep(str(source/'STEP'/'Parts'/(stem(k)+'.step'))).val().Solids()[0]
V={}
for k in ('P','S'):
    s=engrave(load(k),k,2.)
    V[k]=s
    f=out/'STEP'/'Parts'/(stem(k)+'.step')
    s.exportStep(str(f))
    assert abs(cq.importers.importStep(str(f)).val().Volume()-s.Volume())<1e-4
    if len(sys.argv)>3:s.exportStl(str(Path(sys.argv[3])/(k+'.stl')),tolerance=.012,angularTolerance=.08,relative=False,parallel=False)
import itertools
for rel in ('STL','X2D'):
    (out/rel).mkdir(exist_ok=True,parents=True)
stl=out/'STL'
cad=out/'STEP'
for k in 'BFWL':V[k]=load(k)
pins=[(65*a,29.25*b) for a in [-1,1] for b in [-1,1]]
signs=(-1,1)
def align(v):
 b=v.BoundingBox();return v.translate((-b.xmin,-b.ymin,-b.zmin))
def assembly(comps,n):
 a=cq.Assembly(name=n)
 for k,v in comps.items():
  rgba=dict(A='teal',B='darkslategray',C='coral',D='cadetblue',E='tan',F='wheat').get(k,'darkslategray')
  a.add(v,name=k,color=cq.Color(rgba))
 for (j,m),(k,v) in itertools.combinations(comps.items(),2):
  assert m.intersect(v).Volume()<.0001,(j,k,'overlap')
 a.export(str(cad/(n+'.step')))
 assert len(cq.importers.importStep(str(cad/(n+'.step'))).solids().vals())==len(comps)
 print(n,len(comps),'parts OK')
r={'B':V['B'],'F':V['F'].translate((0,0,36)),'S':V['S'].translate((0,0,72))}
for i,(x,y) in enumerate(pins):r['W'+str(i)]=V['W'].translate((x,y,74))
for s in signs:r['Link'+str(s+1)]=V['L'].translate((s*35.5,s*36.25,36))
assembly(r,'Stack')
p={k:align(V[k]) for k in ('P','S')}
def stl_mesh(k):
 o=p[k]
 assert o.isValid() and len(o.Solids())==1
 file=stl/(stem(k)+'.stl')
 o.exportStl(str(file),tolerance=.012,angularTolerance=.08,relative=False,parallel=False)
 dt=[('normal','<f4',3),('pos','<f4',(3,3)),('attr','<u2')]
 arr=np.fromfile(str(file),dtype=dt,offset=84)
 tri=arr['pos'].astype(float)
 tri-=tri.min(axis=(0,1))
 tri[np.abs(tri)<1.e-5]=0
 arr['pos']=tri
 with open(file,'r+b') as dst:dst.seek(84);dst.write(arr.tobytes())
 verts,indices=np.unique(arr['pos'].reshape(-1,3),axis=0,return_inverse=True)
 faces=indices.reshape(-1,3)
 vol=(np.cross(tri[:,0],tri[:,1])*tri[:,2]).sum()/6.
 assert abs(vol/o.Volume()-1)<.001 and abs(verts[:,2].min())<.0001,(k,vol,o.Volume(),verts[:,2].min())
 print(k,round(vol/1000,2),round(vol,3),len(faces))
 return verts,faces
meshes={k:stl_mesh(k) for k in p}
w=mf.get_wrapper()
def patchplate(name,wanted):
    # Load and update in place so all original placement transforms are preserved.
    def read(path):
        m=w.CreateModel();m.QueryReader('3mf').ReadFromFile(str(path))
        assert m.GetUnit()==mf.ModelUnit.MilliMeter
        return m
    def objects(m):
        items=m.GetBuildItems()
        while items.MoveNext():
            it=items.GetCurrent()
            ob=m.GetMeshObjectByID(it.GetObjectResource().GetResourceID())
            yield ob.GetName(),ob,np.array([v[:] for v in it.GetObjectTransform().Fields])
    model=read(source/'X2D'/name)
    layout=[];seen=set()
    for k,ob,T in objects(model):
        layout.append((k,T,ob.GetTriangleCount()))
        if k in wanted and k not in seen:
            vs,fs=meshes[k]
            ob.SetGeometry([mf.Position(tuple(z)) for z in vs.tolist()],[mf.Triangle(tuple(z)) for z in fs.tolist()])
            seen.add(k)
    assert set(wanted)==seen
    target=out/'X2D'/name
    model.QueryWriter('3mf').WriteToFile(str(target))
    verified=read(target)
    count=0
    for k,ob,T in objects(verified):
        base_key,trisform,old_count=layout[count]
        assert ob.IsValid() and ob.IsManifoldAndOriented()
        assert k==base_key and np.allclose(T,trisform)
        assert ob.GetTriangleCount()==(len(meshes[k][1]) if k in wanted else old_count)
        count+=1
    assert count==len(layout)
    print('Updated and verified',name,count,'objects')
patchplate('04-Panels-and-head.3mf',('P','S'))
patchplate('Project-first-Servo-lab.3mf',('S',))
