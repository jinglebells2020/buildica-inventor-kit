"""Check the assembled reference positions using BRep solids from build_contents.py.

The shared fixture frame includes printed and purchased parts. Wires in a
ribbon are checked by the separate centre-line clearance calculation. This
script checks their surroundings, plus all pairs outside that exception.
"""
from itertools import combinations
from collections import Counter
import json
import sys

import cadquery as cq
from build_contents import DATA, loc
from build_case import overlap


def read(key):
    return cq.Shape.importBrep(str(DATA / (key+".brep")))


def check_pair(a,b):
    # Shared planes or edges have zero volume and are allowed.
    common=a.intersect(b)
    return sum(abs(s.Volume()) for s in common.Solids())


def check():
    rows=json.loads((DATA/"Buildica.json").read_text())
    definitions={key:read(key) for key in {r['key'] for r in rows}}
    for key,shape in definitions.items():
        # Solids within one part must not intersect each other either.
        parts=[(x,x.BoundingBox()) for x in shape.Solids()]
        for (a,b1),(b,b2) in combinations(parts,2):
            if overlap(b1,b2):
                v=check_pair(a,b)
                assert v<.0001,(key,"internal collision",v)
    print(f"Checked internal solids in {len(definitions)} packed definitions.",flush=True)
    objects=[(r['name'],definitions[r["key"]].moved(loc(r))) for r in rows]
    bbs={name:obj.BoundingBox() for name,obj in objects}
    print(f"Loaded {len(objects)} objects.",flush=True)
    audit=Counter()
    clashes=[]
    for (a,x),(b,y) in combinations(objects,2):
        if not overlap(bbs[a],bbs[b]):
            audit["disjoint boxes"]+=1
            continue
        if a.startswith("P17") and b.startswith("P17"):
            audit["use wire path check"]+=1
            continue
        # The open central prism lies entirely inside the seamless shell.
        p=bbs[b]
        if a=="01_Seamless_base" and p.zmin>=2.99999 and p.xmin>=-144 and p.xmax<=144 and p.ymin>=-106.6 and p.ymax<=106.6:
            audit["inside opening"]+=1
            continue
        overlap_mm3=check_pair(x,y)
        audit["BRep pairs"]+=1
        if overlap_mm3>1e-4:
            clashes.append((a,b,overlap_mm3))
            print("INTERFERENCE",a,b,overlap_mm3,flush=True)
        if audit["BRep pairs"]%100==0:
            print(a,b,dict(audit),flush=True)
    print("Pair counts",dict(audit))
    print("Overlaps",len(clashes))
    assert not clashes,clashes[:5]
    print("PASS. Use the separate nominal lead check for jumper-to-jumper spacing.")


if __name__=="__main__":
    check()
