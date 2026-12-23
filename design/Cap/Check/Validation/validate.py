"""Recheck assembled geometry from the delivered files. Run from the kit tree.
Requires Python 3.12, cadquery, numpy, scipy, vtk, shapely 2 and manifold3d.
"""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
from xml.etree import ElementTree as ET
from zipfile import ZipFile
from itertools import combinations
import numpy as np
import shapely as sh
from shapely.geometry import Polygon,box,LineString
import manifold3d as md

here=Path(__file__).resolve().parent
cap=here.parents[1]
kit=cap.parent
sys.path[:0]=[str(kit/'Outer-box'/'Source'),str(kit/'CAD'/'Source')]
import sections
from tray import whole
import cadquery as cq

def mesh(tri):
    v,idx=np.unique(tri.reshape(-1,3),axis=0,return_inverse=True)
    m=md.Manifold(md.Mesh(np.ascontiguousarray(v,np.float32),np.ascontiguousarray(idx.reshape(-1,3),np.uint32)))
    assert m.status()==md.Error.NoError and m.volume()>0
    return m
def profile(m,z):
    loops=[Polygon(p) for p in m.slice(z).to_polygons()]
    assert all(p.is_valid for p in loops)
    return xor(loops)
def xor(loops):
    result=Polygon()
    for p in loops:result=result.symmetric_difference(p)
    return result
def same(a,b,t=.005):
    assert a.hausdorff_distance(b)<t,(a.bounds,b.bounds,a.hausdorff_distance(b))
def overlap(a,b):assert (a^b).volume()<.0001
files=sorted((cap/'STL').glob('*.stl'))+sorted(p for p in (cap/'Check').glob('*.stl') if p.name!='Tab-sample.stl')
assert len(files)==9
tris={p.stem:sections.tri_data(p) for p in files}
M={key:mesh(t) for key,t in tris.items()}
P={key:profile(m,.7) for key,m in M.items()}
for f in files:
    assert sections.audit(f)['result']=='PASS',f.name
    assert np.allclose(np.unique(tris[f.stem][:,:,2]),[0,2] if 'Flat' in f.stem or f.stem=='Slot' else [0,1.6,2],atol=.0001)
print('9 watertight STL meshes passed. Horizontal loops closed at ten test planes per mesh.')
mf=sorted((cap/'X2D').glob('*.3mf'))
assert len(mf)==5
seen=[]
for f in mf:
    with ZipFile(f) as z:root=ET.fromstring(z.read('3D/3dmodel.model'))
    assert root.get('unit','millimeter')=='millimeter'
    objects={o.get('id'):o for o in root.findall('.//{*}object')}
    items=root.findall('.//{*}item')
    assert len(items)==len(objects)==(3 if f.stem.startswith('00') else 1)
    bounds=[]
    for it in items:
        o=objects[it.get('objectid')];name=o.get('name');seen.append(name)
        v=np.array([[float(i.get(k)) for k in 'xyz'] for i in o.findall('.//{*}vertex')])
        tri=np.array([[int(i.get(k)) for k in ['v1','v2','v3']] for i in o.findall('.//{*}triangle')])
        T=np.array(it.get('transform','1 0 0 0 1 0 0 0 1 0 0 0').split(),float).reshape(4,3)
        w=v@T[:3]+T[3]; t=w[tri]
        off=np.mean(t-tris[name],axis=(0,1))
        assert np.max(abs(t-tris[name]-off))<.0001
        assert np.isclose(w[:,2].min(),0) and np.isclose(w[:,2].max(),2)
        assert np.min(w[:,:2])>=8 and np.max(w[:,:2])<=248
        bounds.append(box(*w[:,:2].min(0),*w[:,:2].max(0)))
    assert all(x.distance(y)>6 for x,y in combinations(bounds,2))
    print('3MF',f.name,len(bounds),'objects, minimum bed edge',round(min(g.distance(box(0,0,256,256).exterior) for g in bounds),3))
assert set(seen)==set(M)-{'Whole-Grid','Whole-Flat'}
# Confirm dimensional equivalence of all cap undersides and the actual test pieces.
for stem in ['Left','Right','Whole']:
    same(P[stem+'-Flat'],P[stem+'-Grid'])
L,R,W=[P[n+'-Flat'] for n in ['Left','Right','Whole']]
assert len(W.interiors)==6 and len(L.interiors)==len(R.interiors)==3
ideal=box(-147.4,-109.3,147.4,109.3).buffer(5,quad_segs=120)
same(W.exterior,ideal.exterior,.005)
for style in ['Flat','Grid']:
    overlap(M['Left-'+style],M['Right-'+style])
assert L.disjoint(R) and abs(L.distance(R)-.26)<.002
# Recreate independent alternating centres and edge offsets.
q=[(0,-120)]
for n,y in enumerate((-80,-40,0,40,80)):
    x=8 if n%2==0 else -8
    q.extend([(0,y-6),(x,y-8.6),(x,y+8.6),(0,y+6)])
q.append((0,120))
seam=LineString(q).buffer(.13,join_style=2)
same(W-seam,L.union(R))
same(P['Joint-A'],L.intersection(box(-24,-114.3,24,-65)))
same(P['Joint-B'],R.intersection(box(-24,-114.3,24,-65)))
same(P['Slot'],W.intersection(box(70,96,105,114.3)))
for sample,main,x0,y0,x1,y1 in [
        ('Joint-A','Left-Grid',-24,-114.3,24,-65),
        ('Joint-B','Right-Grid',-24,-114.3,24,-65),
        ('Slot','Whole-Grid',70,96,105,114.3)]:
    crop=md.Manifold.cube([x1-x0,y1-y0,4.]).translate([x0,y0,-1])
    ref=M[main]^crop
    discrepancy=(M[sample]-ref).volume()+(ref-M[sample]).volume()
    print('Sample volume disagreement / cubic mm',sample,round(discrepancy,5))
    assert discrepancy<.05
assert abs(P['Joint-A'].distance(P['Joint-B'])-.26)<.002
print('Five matching alternating keys. Minimum measured gap',L.distance(R),'mm. Three samples match the cap.')
# Read the actual six protrusions from the production tray and compare each
# against the corresponding hole at the underside and the top of the cap.
shell=whole()
v,t=shell.tessellate(.01,.08)
m=mesh(np.array([p.toTuple() for p in v])[t])
holed=[Polygon(q) for q in W.interiors]
for z in (43.05,44.,45.,45.42,45.79):
    bumps=[Polygon(p) for p in m.slice(z).to_polygons()]
    assert len(bumps)==6
    for bump in bumps:
        slots=[s for s in holed if s.contains(bump)]
        assert len(slots)==1
        slot=slots[0]
        assert np.allclose(sorted(np.subtract(slot.bounds[2:],slot.bounds[:2])),[3.6,10.6],atol=.0001)
        assert abs(slot.exterior.distance(bump)-.3)<.0001
        assert slot.centroid.distance(bump.centroid)<.0001
    print('Tab profiles at',z,'mm each clear the corresponding slot by at least 0.3 mm.')
for k in ('Left-Flat','Right-Flat','Whole-Flat','Left-Grid','Right-Grid','Whole-Grid'):
    overlap(m,M[k].translate([0,0,43.]))
    assert abs(shell.BoundingBox().zmax-45.8)<.01
assembled=cq.importers.importStep(str(kit/'Print'/'STEP'/'Storage.step')).solids().vals()
assert len(assembled)==6
high=max(s.BoundingBox().zmax for s in assembled)
assert abs(high-40.8)<.0001
print('All cap versions seat at Z43, tip exposure 0.8. Clearance over the six STEP trays',round(43-high,3),'mm.')
print('PASS')
