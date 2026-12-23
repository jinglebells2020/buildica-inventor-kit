"""Generate 0.4 mm recesses from the millimetre polygons derived from Buildica SVG artwork."""
import cadquery as cq
import json
from pathlib import Path

def engrave(s,key,top):
    v=json.loads(Path(__file__).with_name('art.json').read_text())[key]
    floor=top-.4
    def rr(pts):
        return cq.Wire.makePolygon([cq.Vector(x,y,floor) for x,y in pts],close=True)
    tools=[cq.Solid.extrudeLinear(rr(outer),[rr(r) for r in inner],cq.Vector(0,0,.8)) for outer,*inner in v]
    assert all(q.isValid() for q in tools)
    f=cq.Compound.makeCompound([q for q in s.Faces() if q.BoundingBox().zlen>.5])
    gap=f.distance(cq.Compound.makeCompound(tools))
    print('Face clearance',key,round(gap,3),'mm',flush=True)
    assert gap>=1.9999
    result=s.cut(*tools).clean()
    assert result.isValid() and len(result.Solids())==1
    assert abs(s.Volume()-result.Volume()-.5*sum(q.Volume() for q in tools))<1e-3
    return result.Solids()[0]
