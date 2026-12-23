"""R2 reusable clamp kit for the 12 x 9 in tray. Units mm. Run 'python half.py OUTPUT' from Source.
Requires CadQuery 2.7, NumPy 2.3 and lib3mf 2.5.0. The shell is built by the
included tray.py. The mating floor is at Z=0 with front toward negative Y.
"""
import sys,os,itertools
from pathlib import Path
import numpy as np
import cadquery as cq
from tray import tray_parts,zero,single
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path('Built')
renders=os.environ.get('HALF_RENDER')
stl=out/'STL'
stl.mkdir(exist_ok=True,parents=True)
def box(x,y,z,X,Y,Z):
    return cq.Solid.makeBox(X,Y,Z,(x-X/2,y-Y/2,z))
def rounded(x,y,z,X,Y,Z,r):
    return cq.Workplane('XY').box(X,Y,Z,centered=(True,True,False)).edges('|Z').fillet(r).val().translate((x,y,z))
def drill(x,y):
    return cq.Solid.makeCylinder(1.75,20,(x,y,-10))
holes=[(x,y) for x in [28.5,123.9] for y in [-47.,-15.]]+[(x,85.) for x in [60.2,92.2]]
def shell():
    orig=tray_parts()[0]['Tray-R']
    chassis=single(orig.cut(*(drill(x,y) for x,y in holes)))
    assert abs(orig.Volume()-chassis.Volume()-6*np.pi*1.75**2*3)<.001
    return chassis

# Relative to the TT output axle projected onto the tray underside.
# The left motor uses positive X inboard. Mirror the saddle only for the right.
AXLE_Y=-57.
AXLE_Z=-15.6
LOCS=[('L',8.5,-18.),('R',143.9,170.4)]
POSTS=[(-18.,6.4),(64.,5.4)]
AF=5.9 # hex recess across flats
M3=3.5
def cyl(x,y,z,r,h):
    return cq.Solid.makeCylinder(r,h,(x,y,z))
def bore(y):
    return cyl(0,y,-36,M3/2,40)
def saddle():
    # Broad face to tray. Relieve the circular nose and the raised strap on a
    # conventional TT motor. The inner wall carries the two chassis screws.
    o=rounded(0,23,-5.2,18,96,5.2,5.)
    o=o.fuse(rounded(10,26,-5.2,31,44,5.2,3.),
             rounded(0,16,-5.2,24.8,18,5.2,2),
             rounded(0,43,-5.2,26,11,5.2,2))
    o=o.cut(box(0,0,-6.5,25,12,2.5))
    # Side cheeks locate the gearbox and the motor can. Neither extends
    # into the wheel nor touches the drive shaft.
    o=o.fuse(rounded(0,43,-7.4,15,11,2.6,1.2))
    for side in [-1,1]:
        o=o.fuse(rounded(side*11.8,16,-10.2,1.2,14,5.5,.38),
                 rounded(side*11.625,43,-11.5,2.75,7,6.8,.7))
    for y in [10.,42.]:
        o=o.cut(drill(20,y))
    for y,r in POSTS:
        cap=(cq.Workplane('XY',origin=(0,y,-4.8)).polygon(6,AF*2/np.sqrt(3)).extrude(6).val())
        # Two 0.20 mm bridge steps ease the transition from a hex nut
        # pocket to the round bore with the flat plate on the bed.
        bridge1=box(0,y,-5.,7.0,M3,.3)
        bridge2=box(0,y,-5.2,M3,M3,.3)
        o=o.fuse(cyl(0,y,-15.2,r,10.6)).cut(cap,bore(y),bridge1,bridge2)
    return single(o)

def bar():
    # Flat face down on print bed. Modelled blank with raised circular
    # seats straddling the motor. The two screws engage the saddle nuts.
    o=rounded(0,23,-31.2,18,96,5.2,5)
    o=o.cut(box(0,0,-27.2,20,12,3.))
    o=o.fuse(rounded(0,43,-26.4,15,11,2.6,1.2))
    for y,r in POSTS:
        o=o.fuse(cyl(0,y,-26.6,r,10.6)).cut(bore(y))
    return single(o)

def coupon():
    # A test strip represents the original 3 mm floor and keeps the nuts
    # captive. The saddle and bridge from the test plate are production parts.
    o=rounded(8.5,23,0,34,96,3,2.8)
    return single(o.cut(drill(20,10),drill(20,42)))
def skid():
    base=rounded(76.2,85,-5.2,45,24,5.2,5)
    # A mostly round heel with a tiny wear flat. The broad side prints down.
    stem=cq.Solid.makeCone(8,10.5,31,(76.2,85,-36))
    foot=(cq.Workplane('XY').circle(8).extrude(12.5).edges('<Z')
          .fillet(6.8).val().translate((76.2,85,-48.1)))
    return single(base.fuse(stem,foot).cut(*(drill(x,y) for x,y in holes[-2:])))

ad,bridge=saddle(),bar()
a={'Tray-R':shell(),'Skid':skid()}
for tag,x,wx in LOCS:
    a['Saddle-'+tag]=(ad if tag=='L' else ad.mirror('YZ')).translate((x,AXLE_Y,0))
    a['Clamp-'+tag]=bridge.translate((x,AXLE_Y,0))
def fastener(x,y,clamp):
    z=-31.2 if clamp else 3
    length=30 if clamp else 12
    head=cq.Workplane('XY',origin=(0,0,0)).circle(2.8).extrude(2.2).edges('>Z').fillet(.68).faces('>Z').workplane().polygon(6,2.87).cutBlind(-1.2).val()
    if clamp:head=head.rotate((0,0,0),(1,0,0),180)
    flank=cyl(0,0,z if clamp else z-length,1.5,length)
    nut=(cq.Workplane('XY',origin=(0,0,-4.8 if clamp else -7.6)).polygon(6,5.5*2/np.sqrt(3)).extrude(2.4)
         .edges('>Z or <Z').chamfer(.15).val())
    return single(head.translate((0,0,z)).fuse(flank,nut)).translate((x,y,0))
hardware=[fastener(x,y,False) for x,y in holes]
hardware.extend(fastener(x,AXLE_Y+yy,True) for tag,x,wx in LOCS for yy,r in POSTS)
def tall(bb):return [round(v,4) for v in (bb.xlen,bb.ylen,bb.zlen)]
def validate(parts):
    # Collision checks against representative supplier envelopes.
    for (n,i),(m,j) in itertools.combinations(parts.items(),2):
        assert i.intersect(j).Volume()<.0001,(n,m)
    print('Checked shell, adapters and representative envelopes',len(parts),flush=True)
parts=dict(a)
for tag,x,wx in LOCS:
    y,z=-57,-15.6
    parts['gearbox-'+tag]=box(x,y+13,-26,20.7,28,20.8).fuse(
        cq.Solid.makeCylinder(11,20.7,(x-10.35,y,z),(1,0,0)),
        box(x,y+38,-23.3,19.7,25,15.4),
        cq.Solid.makeCylinder(8.2,25.2,(x,y+25.4,z),(0,1,0)),
        box(x,y+34,-25.3,21.96,5.5,19.4),
        box(x,y+51,-22.85,18,3.6,14.5))
    parts['wheel-'+tag]=cq.Solid.makeCylinder(32.5,26,(wx-13,y,z),(1,0,0))
    assert parts['wheel-'+tag].distance(a['Tray-R'])>4.99
    print('Wheel/body gap',tag,parts['wheel-'+tag].distance(a['Tray-R']))

    # Extra skirt, casting and fastener allowances. Shaft engagement
    # is checked separately since it intentionally enters the wheel hub.
    model=parts['gearbox-'+tag]
    model=model.fuse(box(x,y+53.7,z-.5,15.4,2.6,1.),
                     box(x,y+11,z-6.5,21.8,10,13),
                     box(x,y+17,z-9.5,21.6,.82,19),
                     box(x,y+24.8,z-9.5,21.6,.82,19),
                     cq.Solid.makeCylinder(5.4,22,(x-11,y,z),(1,0,0)))
    for dz in [-7.45,7.45]:
        model=model.fuse(cq.Solid.makeCylinder(2.62,21.8,(x-10.9,y+21,z+dz),(1,0,0)))
    parts['gearbox-'+tag]=model
    wheel=parts['wheel-'+tag]
    gap=min(wheel.distance(a['Saddle-'+tag]),wheel.distance(a['Clamp-'+tag]))
    assert gap>=1.099
    print('Wheel vs. printed clamp / mm',tag,round(gap,3),flush=True)
    shaft=cq.Solid.makeCylinder(2.7,40,(x-20,y,z),(1,0,0))
    gapshaft=min(shaft.distance(a[k+'-'+tag]) for k in ['Saddle','Clamp'])
    print('Output shaft gap',gapshaft)
    assert gapshaft>6.
    # With the wheel and outer bridge off, the body drops straight
    # down while the saddle stays on the tray.
    for drop in (0.2,1,7,14):
        assert model.translate((0,0,-drop)).intersect(a['Saddle-'+tag]).Volume()<1.e-4
parts['bolts and nuts']=cq.Compound.makeCompound(hardware)
validate(parts)
for k,o in a.items():
    assert o.isValid() and len(o.Solids())==1
    print(k,tall(o.BoundingBox()),round(o.Volume(),1),flush=True)
assembly=cq.Assembly(name='Half-shell rover')
for k,v in a.items():assembly.add(v,name=k,color=cq.Color('wheat' if k=='Tray-R' else 'teal'))
assembly.export(str(out/'Half-shell.step'))
assert len(cq.importers.importStep(str(out/'Half-shell.step')).solids().vals())==6
def export(o,f):
    o.exportStl(str(f),tolerance=.015,angularTolerance=.1,relative=False,parallel=False)
if renders:
    Path(renders).mkdir(parents=True,exist_ok=True)
    for k,v in a.items():export(v,Path(renders)/(k+'.stl'))

    export(parts['bolts and nuts'],Path(renders)/'Hardware.stl')
    export(coupon().translate((8.5,AXLE_Y,0)),Path(renders)/'Test-floor.stl')
# Print the saddle upside down and the bar flat. Both bars are identical.
# The STEP model intentionally excludes purchased hardware.
p={k:zero(v.rotate((0,0,0),(0,1,0),180) if k.startswith('Saddle') or k=='Skid' else v)
   for k,v in a.items() if k!='Clamp-R'}
p['Clamp-print-2']=p.pop('Clamp-L')
p['Test-floor']=zero(coupon())
test=out/'Fit-test'
test.mkdir(exist_ok=True)
import lib3mf as mf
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
L,R='Saddle-L','Saddle-R'
C='Clamp-print-2'
writeplate(out/'Half-shell-X2D.3mf',[('Tray-R',12,13.7),(L,171,13),(R,171,116),
                                     (C,217,13),(C,217,116),('Skid',180,219)])
writeplate(out/'Hardware-only-X2D.3mf',[(L,69,61),(R,115,61),(C,161,61),(C,187,61),('Skid',88,168)])
writeplate(test/'One-motor-X2D.3mf',[(L,73,80),(C,119,80),('Test-floor',145,80)])
print('PASS')
