"""Monochrome engraving directly from the supplied Buildica logo.svg paths."""
from pathlib import Path
from xml.etree import ElementTree as ET
import os
import cadquery as cq
import numpy as np
from shapely.geometry import Polygon, LineString
from shapely import affinity
from svgpathtools import parse_path
from tray import tray_parts, single, OUTER_Y, zero, slab

LOGO=Path(__file__).with_name('logo.svg')
# Front wall XZ plane. Dimensions refer to the tight outline of the ink.
WIDTH=104.
CX,CZ=-74.,23.
DEPTH=.4
Y=-OUTER_Y/2

def paths():
    root=ET.parse(LOGO).getroot()
    glim,letters=list(root.findall('{*}g'))
    assert glim.attrib['transform']=='translate(-739.2 -930) scale(29.0625)'
    ink=Polygon()
    # Paint in SVG stacking order. Non-ink fills occlude hidden strokes.
    for p in glim:
        path=parse_path(p.get('d'))
        pts=[(v.real,v.imag) for s in path for v in [s.point(k/16.) for k in range(16)]]
        pts.append((path.end.real,path.end.imag))
        if p.get('fill')!='none':
            shape=Polygon(pts).buffer(0)
            if p.get('fill')=='#16140f':ink=ink.union(shape)
            else:ink=ink.difference(shape)
        if p.get('stroke')=='#16140f':
            ink=ink.union(LineString(pts).buffer(float(p.get('stroke-width'))/2,quad_segs=12))
    ink=affinity.translate(affinity.scale(ink,29.0625,29.0625,origin=(0,0)),-739.2,-930)
    assert letters.get('fill')=='#16140f'
    for p in letters:
        inkshape=Polygon()
        for sub in parse_path(p.get('d')).continuous_subpaths():
            pts=[(v.real,v.imag) for s in sub for v in [s.point(k/18.) for k in range(18)]]
            inkshape=inkshape.symmetric_difference(Polygon(pts).buffer(0))
        ink=ink.union(inkshape)
    x0,y0,x1,y1=ink.bounds
    sc=WIDTH/(x1-x0)
    ink=affinity.affine_transform(ink,[sc,0,0,-sc,CX-sc*(x0+x1)/2,CZ+sc*(y0+y1)/2])
    # Polyline tolerance below the nominal layer and nozzle resolutions.
    regions=[g.simplify(.022,preserve_topology=True) for g in ink.geoms if g.area>.01]
    assert all(i.is_valid for i in regions)
    return regions
def engrave(face):
    def wire(w):
        return cq.Wire.makePolygon([cq.Vector(x,Y+DEPTH,z) for x,z in list(w.coords)[:-1]],close=True)
    regions=paths()
    cutters=[cq.Solid.extrudeLinear(wire(g.exterior),[wire(i) for i in g.interiors if Polygon(i).area>.01],(0,-DEPTH-.5,0)) for g in regions]
    assert all(o.isValid() for o in cutters)
    shape=single(face.cut(*cutters))
    expected=sum(s.Volume()*DEPTH/(DEPTH+.5) for s in cutters)
    assert abs(face.Volume()-shape.Volume()-expected)<.01
    print('Engraved ink area',round(expected/DEPTH,4),'mm2; removed volume',round(expected,5),'mm3',flush=True)
    return shape
def output(v,name):
    v.exportStl(str(name),tolerance=.012,angularTolerance=.08,relative=False,parallel=False)
def generate():
    a=tray_parts()[0]
    a['Tray-L']=engrave(a['Tray-L'])
    if os.getenv('RENDER_DIR'):
        for n,o in a.items():output(o,Path(os.environ['RENDER_DIR'])/(n+'.stl'))
    return a
if __name__=='__main__':generate()
