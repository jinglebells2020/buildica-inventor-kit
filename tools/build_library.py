"""Export individual STEP references, then read back and validate them.
Run without parameters for a full refresh. Supply model keys for a subset.
"""
from pathlib import Path
import csv
import sys
import math

import cadquery as cq

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from components.library import build

COMP = ROOT / "components"
STEP = COMP / "step"
BOM = ROOT / "design/Components/Manifest.csv"


def readcsv(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def dims(shape):
    b=shape.BoundingBox()
    return (b.xlen,b.ylen,b.zlen)


def validate(key, src, dest):
    restored=cq.importers.importStep(str(dest)).val()
    assert restored.isValid() and len(restored.Solids())==len(src.Solids()),key
    assert all(s.Volume()>0 for s in restored.Solids()),key
    assert all(abs(x-y)<.001 for x,y in zip(dims(src),dims(restored))), (key,dims(src),dims(restored))
    assert math.isclose(src.Volume(),restored.Volume(),rel_tol=.00001,abs_tol=.001),key


def main(keys=()):
    STEP.mkdir(exist_ok=True,parents=True)
    rows=readcsv(BOM)
    locations={r['Model']:r['Location'] for r in readcsv(ROOT/"storage/Pack-list.csv")}
    index=[]
    valid={r["Model file"] for r in rows}
    assert set(keys)<=valid, set(keys)-valid
    for row in rows:
        k=row["Model file"]
        if keys and k not in keys:
            continue
        model=build(k)
        obj=model.solid()
        assert obj.isValid() and obj.Volume()>0,k
        dest=STEP/f"{k}.step"
        model.as_assembly(k).export(str(dest))
        validate(k,obj,dest)
        size=[round(x,3) for x in dims(obj)]
        print(k,model.label,*size,len(obj.Solids()),flush=True)
        index.append([k,row["Order ID"],row["Component"],row["Qty per kit"],row["Unit"],
                      locations[k],*size,len(obj.Solids()),f"step/{k}.step",
                      f"../design/Components/GLB/{k}.glb",model.note])
    if keys and (COMP/"index.csv").is_file():
        # A partial rebuild also refreshes those rows in an existing index.
        with (COMP/"index.csv").open(encoding="utf-8-sig") as f:
            old=list(csv.reader(f))[1:]
        updated={row[0]:row for row in index}
        index=[updated.get(row[0],row) for row in old]
    if len(index)==len(rows):
        with (COMP/"index.csv").open("w",encoding="utf-8-sig",newline="") as f:
            w=csv.writer(f)
            w.writerow(["Model","Order ID","Item","Qty","Unit","Storage","X mm","Y mm","Z mm",
                        "Solids","CAD","Visual","CAD assumptions"])
            w.writerows(index)


if __name__=="__main__":
    main(sys.argv[1:])
