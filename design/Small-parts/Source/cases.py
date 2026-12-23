"""Rebuild using python cases.py /path/to/F-Supply.step destination. Needs CadQuery 2.7, lib3mf, numpy."""
from engrave import engrave
import sys,itertools
from pathlib import Path
import cadquery as cq,lib3mf as mf,numpy as np
out=Path(sys.argv[2]);stl=out/'STL';cad=out/'STEP'
for f in [out,stl,cad,out/'Tests']:f.mkdir(exist_ok=True,parents=True)
def box(x,y,z,w,d,h,r=0):
 p=cq.Workplane('XY').box(w,d,h,centered=(True,True,False))
 if r:p=p.edges('|Z').fillet(r)
 return p.val().translate((x,y,z))
def single(o):
 o=o.clean();assert o.isValid() and len(o.Solids())==1
 return o.Solids()[0]
def rail(x,d,pts):
 return cq.Workplane('YZ',origin=(x,0,0)).polyline(pts).close().extrude(d).val()
def tray(n):
 # Self-supporting 45 degree slide guides, open at +X.
 wall=box(0,0,0,116,63,15,1.6)
 void=box(0,0,1.4,111.6,57.2,16)
 guide=rail(-55.8,116,[(-29.8,12.4),(29.8,12.4),(28.6,13.6),(28.6,17),(-28.6,17),(-28.6,13.6)])
 p=wall.cut(void,guide)
 div=[box(0,y,1.2,112,1.6,10.8) for y in (-9.8,9.8)]
 div.extend(box(x,-19.6,1.2,1.6,18.4,10.8) for x in ((-18.6,18.6) if n==2 else (-27.9,0,27.9)))
 if n==1:div.append(box(-9,0,1.2,1.6,18.4,10.8))
 return single(p.fuse(*div))
def lid():
 p=rail(-55.4,113.,[(-29.35,12.4),(29.35,12.4),(28.25,13.5),(28.25,14.2),(-28.25,14.2),(-28.25,13.5)])
 return single(p.fuse(*[box(x,0,14,1.5,21,.8,.65) for x in [46,49.5,53]]))
def zero(s):
 b=s.BoundingBox();return s.translate((-b.xmin,-b.ymin,-b.zmin))
def export(s,f):s.exportStl(str(f),tolerance=.012,angularTolerance=.1,parallel=False,relative=False)
pod=cq.importers.importStep(sys.argv[1]).val()
bb=pod.BoundingBox()
print('F',bb.xmin,bb.xmax,bb.ymin,bb.ymax,bb.zmin,bb.zmax,flush=True)
assert abs(bb.xmin+71)<.001 and abs(bb.zmin)<.001
a={'Long':tray(2),'Small':tray(1),'Lid':engrave(lid(),'Lid',14.2)}
scene={'F':pod}
for k,o in a.items():
 o.exportStep(str(cad/(k+'.step')))
 for z in [1.5,5.1]:assert o.distance(box(0,19.6,z,101.6,12,3))>.08
print('2 header envelopes 101.6 x 12 x 3 pass')
for z,key in [(2.,'Long'),(17.,'Small')]:
 for dx in [0.,.5,55.,113.6]:
  assert a[key].intersect(a['Lid'].translate((dx,0,0))).Volume()<1e-5
 for name,part in [(key,a[key]),(key+'-lid',a['Lid'])]:
  scene[name]=part.translate((0,0,z))
  for dz in [1,15,35]:assert pod.intersect(scene[name].translate((0,0,dz))).Volume()<1.e-5
for k,j in itertools.combinations(scene,2):assert scene[k].intersect(scene[j]).Volume()<1.e-5,(k,j)
print('Two complete cases fit F, vertical insertion and lid travel checked')
assembl=cq.Assembly(name='Cases')
for k,s in scene.items():
 if k!='F':assembl.add(s,name=k)
assembl.export(str(cad/'Stack.step'))
assert len(cq.importers.importStep(str(cad/'Stack.step')).solids().vals())==4
p={k:zero(o) for k,o in a.items()}
test=stl
w=mf.get_wrapper()
meshes={}
for k,o in p.items():
    fn=(test if k=='Test-floor' else stl)/(k+'.stl')
    export(o,fn)
    ar=np.fromfile(fn,dtype=[('n','<f4',3),('pts','<f4',(3,3)),('x','<u2')],offset=84)
    v=np.copy(ar['pts']);v-=v.min((0,1));v[np.abs(v)<1.e-5]=0;ar['pts']=v
    with fn.open('r+b') as g:g.seek(84);g.write(ar.tobytes())
    verts,faces=np.unique(v.reshape(-1,3),axis=0,return_inverse=True)
    assert verts[:,2].min()==0
    meshes[k]=(verts,faces.reshape(-1,3))
def writeplate(mfile,layout):
    model=w.CreateModel();model.SetUnit(mf.ModelUnit.MilliMeter)
    packed=[];objs={}
    for k,x,y in layout:
        o=p[k].translate((x,y,0));bb=o.BoundingBox()
        assert min(bb.xmin,bb.ymin,256-bb.xmax,256-bb.ymax)>10
        for piece in packed:assert o.distance(piece)>5
        packed.append(o)
        if k not in objs:
            verts,tri=meshes[k]
            ob=model.AddMeshObject();ob.SetName(k);ob.SetPartNumber(k)
            ob.SetGeometry([mf.Position(tuple(q)) for q in verts.tolist()],[mf.Triangle(tuple(q)) for q in tri.tolist()])
            assert ob.IsValid() and ob.IsManifoldAndOriented(),k
            objs[k]=ob
        model.AddBuildItem(objs[k],w.GetTranslationTransform(x,y,0.))
    model.QueryWriter('3mf').WriteToFile(str(mfile))
    mm=w.CreateModel();mm.QueryReader('3mf').ReadFromFile(str(mfile))
    items=mm.GetBuildItems();n=0
    while items.MoveNext():
        spec=items.GetCurrent();k=spec.GetObjectResource().GetName()
        assert k==layout[n][0]
        assert np.allclose(spec.GetObjectTransform().Fields[3][:],[*layout[n][1:],0])
        n+=1
    assert n==len(layout)
    print('Plate passed',mfile,n,'parts')
writeplate(out/'Cases-X2D.3mf',[('Long',10.5,60.),('Small',10.5,133.),('Lid',132.5,62.15),('Lid',132.5,135.15)])
