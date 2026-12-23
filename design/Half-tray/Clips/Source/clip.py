"""R5 dry joint clips. Run python clip.py OUTPUT with cadquery 2.7, numpy, lib3mf."""
from pathlib import Path
import cadquery as cq, numpy as np
import lib3mf as mf
import os,sys
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path('Built')
out.mkdir(parents=True,exist_ok=True)
render=os.environ.get('CLIP_RENDER')
r5=os.environ.get('CLIP_STEP')
def clip(length,gap):
    # Y is local depth from the edge. The centre rib stops at the outer
    # base face. The upper tongue is free beyond the back of the channel.
    yz=[(-5.6,-2),(2.85,-2),(3.4,-1.45),(3.4,-.6),(2.8,0),
        (-3.45,0),(-3.8,.35),(-3.8,.7),(-3.5,1),(-.25,1),(0,1.25),
        (0,1.75),(-.25,2),(-3.5,2),(-3.8,2.3),(-3.8,2.9),(-3.4,3.3),
        (.8,3.3),(1.7,gap),(2.65,gap),(3.4,3.65),(3.4,4.35),
        (2.85,4.9),(-5.6,4.9)]
    shape=cq.Workplane('YZ',origin=(-length/2,0,0)).polyline(yz).close().extrude(length).val()
    assert shape.isValid() and len(shape.Solids())==1
    return shape
def forbed(o):
    b=o.rotate((0,0,0),(1,0,0),90)
    bb=b.BoundingBox()
    return b.translate((-bb.xmin,-bb.ymin,-bb.zmin))
def save(shape,path):
    shape.exportStl(str(path),tolerance=.01,angularTolerance=.1,relative=False)
def top(n):
    return n[0]=='B'
def plate(label,parts):
    w=mf.get_wrapper();m=w.CreateModel();m.SetUnit(mf.ModelUnit.MilliMeter)
    nr=0
    for k,(obj,pos) in parts.items():
        o=forbed(obj)
        fn=out/('STL' if label!='Test' else 'Samples')
        fn.mkdir(exist_ok=True)
        path=fn/(k+'.stl')
        save(o,path)
        arr=np.fromfile(path,dtype=[('n','<f4',3),('pts','<f4',(3,3)),('x','<u2')],offset=84)
        v=arr['pts'];v[np.abs(v)<1e-5]=0
        with path.open('r+b') as g:g.seek(84);g.write(arr.tobytes())
        verts,faces=np.unique(v.reshape(-1,3),axis=0,return_inverse=True)
        ob=m.AddMeshObject();ob.SetName(k);ob.SetPartNumber(k)
        ob.SetGeometry([mf.Position(tuple(q)) for q in verts.tolist()],[mf.Triangle(tuple(q)) for q in faces.reshape(-1,3).tolist()])
        assert ob.IsValid() and ob.IsManifoldAndOriented()
        for x,y in pos:
            assert 12<x<190 and 12<y<239
            m.AddBuildItem(ob,w.GetTranslationTransform(x,y,0));nr+=1
    filename=str(out/(label+'.3mf'))
    m.QueryWriter('3mf').WriteToFile(filename)
    frm=w.CreateModel();frm.QueryReader('3mf').ReadFromFile(filename)
    it=frm.GetBuildItems();test=0
    while it.MoveNext():test+=1
    assert test==nr
    print(label,nr,'pieces')
tests={}
for i,(tag,g) in enumerate([('Firm',2.90),('Standard',3.00),('Relaxed',3.10)]):
    b,f=clip(48,g),clip(18,g)
    plate(tag,{tag+'-Bridge':(b,[(104.,105.),(104.,120.)]),
        tag+'-Foot':(f,[(106.,135.),(132.,135.),(106.,150.),(132.,150.)])})
    tests[tag+'-Test']=(clip(10+4*i,g),[(98.+22*i,124.)])
    if tag=='Standard':
        placement=[]
        ass=cq.Assembly(name='Dry-fit clips')
        for sy in (-1,1):
            for x in (-122,0,122):
                p=f if x else b
                if sy==1:p=p.mirror('XZ')
                p=p.translate((x,sy*114.3,0));placement.append(p)
                ass.add(p,name='Clip-'+str(len(placement)))
        ass.export(str(out/'Standard-position.step'))
        if render:save(cq.Compound.makeCompound(placement),Path(render)/'Clips.stl')
        if r5:
            solids=cq.importers.importStep(r5).solids().vals()
            assert len(solids)==8
            assy=cq.Compound.makeCompound(solids)
            group=cq.Compound.makeCompound(placement)
            assert group.intersect(assy).Volume()<1.e-6
            for p in placement:
                bb=p.BoundingBox()
                assert abs(bb.zmin+2)<.0001 and bb.zmax<5
            print('PASS standard set × 6 collision-free on actual 8-part STEP')
plate('Test',tests)
