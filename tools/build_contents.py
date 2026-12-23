"""Generate the placed contents, index arrangement and native FreeCAD transfer files.

The independent BOM counter validates net quantities, including kit subsets split
across multiple pockets. 'out' is disposable. No dependency on a user profile.
"""
from collections import Counter
from pathlib import Path
import csv
import json
import sys
import itertools

import cadquery as cq

from build_library import ROOT, readcsv, BOM, build
from build_case import OUT, assembly, items, origin, overlap
from components import motion, electronics, wiring
from components.geometry import Model, box, combine, color, Z, Y, X, ZERO
from storage.Checks.Jumper.Source import leads

TMP = ROOT / "out"
DATA = TMP / "transfer"
BILL = {r['Model file']:r for r in readcsv(BOM)}
ANGLES = {"":(Z,0),"90":(Z,90),"-90":(Z,-90),"180":(Z,180),
          "X90":(X,90),"Y90":(Y,90)}
MODELS = {}
GEOMETRY = {}
NATIVE = {}
GIVEN = Counter()


def define(key, model):
    if key in MODELS:
        return
    MODELS[key]=model
    shape = model.solid()
    assert shape.isValid(),key
    GEOMETRY[key]=shape
    shape.exportBrep(str(DATA / (key+".brep")))
    groups = [[shade, sum(len(p.Faces()) for p in parts)]
              for (_,shade),parts in model.groups.items()]
    assert sum(n for _,n in groups)==len(shape.Faces()),key
    NATIVE[key] = dict(label=model.label, detail=model.note, tints=groups,
                       volume=shape.Volume(), solids=len(shape.Solids()))


def loc(row):
    return cq.Location(tuple(row["xyz"]),tuple(row["axis"]),row["angle"])


def placed(record):
    return GEOMETRY[record["key"]].moved(loc(record))


def size(b):
    return (b.xlen,b.ylen,b.zlen)


def place(seq, zone, key, x, y, z, rotation="", raw=False, sku=None, check=None):
    """Place footprint by centre with Z at bottom. raw=True preserves the part datum."""
    if key not in MODELS:
        define(key,build(key))
    if sku is None:
        sku=key
    axis,degrees=ANGLES[rotation]
    rr = dict(key=key,sku=sku,zone=zone,axis=axis,angle=degrees,xyz=ZERO)
    b=placed(rr).BoundingBox()
    if check:
        assert all(d<=e+.002 for d,e in zip(size(b),check)), (key,size(b),check)
    if not raw:
        x,y,z=x-b.center.x,y-b.center.y,z-b.zmin
    rr["xyz"]=(x,y,z)
    if sku:
        GIVEN[sku]+=1
    rr["name"]=f"{key}_{sum(i['key']==key for i in seq)+1:02}"
    seq.append(rr)


def shell():
    records=[]
    for zone, key, shape, shade in assembly():
        define(key,Model(key,"Structural part. See assemblies/Hardware.csv.").add(key,shade,shape))
        place(records,zone,key,0,0,0,raw=True,sku="")
        records[-1]["name"]=key
    return records


def boards(out):
    for zone, key, x, y, z, w, d, h, turn, note in items:
        if key=="P27":
            for i in range(20):
                tint=["DF322E","FF8A21","F4D61C","1CA470","2384E8"][i//4]
                version=f"P27_{i//4+1}"
                define(version,electronics.led(tint))
                place(out,zone,version,x+((i%10)-4.5)*6.1,y+(i//10-.5)*34,z,
                      sku="P27",check=(6.1,34,h))
        elif key in BILL:
            place(out,zone,key,x,y,z,turn,check=(w,d,h))


def motors(out):
    define("P03_horn",motion.horn())
    define("P03_cord",motion.servo_cord())
    x,y,_=origin["C"]
    for s in (-1,1):
        place(out,"C","P04",x-32*s,y+11.8*s,16,str(-90*s),raw=True)
        place(out,"C","P37",x,y+16.2*s,28.8,"180" if s<0 else "",check=(56,30.5,8.4))
        place(out,"C","P26",x+54*s,y,5,check=(13,38,23))
        place(out,"D","P05",71.5+33.5*s,y,5,"Y90",check=(65.3,65.3,26.2))
    place(out,"E","P24",39,0,5,check=(70,44,32))
    for i,v in enumerate([-23.25,-7.75,7.75,23.25]):
        place(out,"E","P03",71.5+20.4,v,5,check=(32.5,14.5,33))
        place(out,"E","P03_cord",71.5+48,v,5,sku="",check=(21,14.5,33))
        place(out,"D","P03_horn",71.5+(i-1.5)*27,y,31.5,sku="",check=(27,60,6))


def small(out):
    x0, y0, z0=origin["F"]
    define("P23_chip",electronics.dip("P23"))
    for row in readcsv(ROOT / "storage/Checks/F/F-positions.csv"):
        a=row["Model"]
        zone="F "+row["Location"]
        x,y,z=[float(row[k])+offset for k,offset in zip(
              ("X centre","Y centre","Z base"),(x0,y0,z0))]
        w,d,h=[float(row[k]) for k in ("width X","depth Y","height Z")]
        if a=="P38a":
            # The screw points towards +Y and the nut is concentric with its shank.
            place(out,zone,a,x,y,z+(h-5.58)/2,"X90",check=(w,d,h))
            place(out,zone,"P38b",x,y+3.4,z+(h-5.5)/2,"X90",check=(w,d,h))
        else:
            key="P23_chip" if a=="P23" else a
            place(out,zone,key,x,y,z,"X90" if a in ("P25","P45") else "",
                  sku=a if a in BILL else "",check=(w,d,h))


def jumpers(out):
    zone, _, x, y, z, w,d,h, *_ = next(a for a in items if a[1]=="Jumpers")
    # Exact nominal packet limits including the protective sleeve and band.
    dx=x+(111.50-10.775)/2
    dz=z+h/2
    for k,sku in enumerate(leads.K):
        for i in range(40):
            key=f"{sku}_wire_{i+1:02}"
            define(key,wiring.folded(k,i,leads))
            place(out,zone,key,dx,y,dz,raw=True,sku=sku)
            b=placed(out[-1]).BoundingBox()
            for a,bound in zip("xyz",[(x-w/2,x+w/2),(y-d/2,y+d/2),(z,z+h)]):
                assert getattr(b,a+"min")>=bound[0]-.001 and getattr(b,a+"max")<=bound[1]+.001
    sleeve=Model("Wire_sleeve","Optional card protector, outside the electronics count.")
    band=Model("Wire_band","Optional reusable band, outside the electronics count.")
    for s in (-1,1):
        sleeve.add("Card","EDDDAC",box(-101.25,0,s*10.36-.15,20.5,103,.3),
                   box(-101.25,s*51.35,-10.21,20.5,.3,20.42))
        band.add("Paper","E1BC78",box(-11.7,0,s*10.94-.1,9.5,61.6,.2),
                 box(-11.7,s*30.7,-10.84,9.5,.2,21.68))
    sleeve.add("Edge","EDDDAC",box(-111.35,0,-10.21,.3,102.4,20.42))
    for obj in [sleeve,band]:
        define(obj.label,obj)
        place(out,zone,obj.label,dx,y,dz,raw=True,sku="")


def layout():
    GIVEN.clear()
    parts=[]
    boards(parts)
    motors(parts)
    small(parts)
    jumpers(parts)
    expected=Counter({k:int(a["Qty per kit"]) for k,a in BILL.items()})
    assert GIVEN==expected,(GIVEN-expected,expected-GIVEN)
    print(f"All {len(GIVEN)} rows, {sum(GIVEN.values())} mixed BOM units. {len(parts)} placement records.",flush=True)
    return parts


def catalogue():
    # Shelf layout by BOM category. Long jumpers can span most of a row.
    refs=[]
    x,y,row_depth=0,0,0
    previous=""
    for key,data in BILL.items():
        define(key,build(key))
        w,d,h=size(GEOMETRY[key].BoundingBox())
        if previous!=data["Category"] or (x+w>410 and x>0):
            x=0
            y-=row_depth+15
            row_depth=0
        place(refs,data["Category"],key,x+w/2,y-d/2,0)
        previous=data["Category"]
        row_depth=max(row_depth,d)
        x+=w+14
    return refs


def export_step(records,name):
    model=cq.Assembly(name=name)
    groups={}
    templates={}
    for row in records:
        zone,key=row["zone"],row["key"]
        if zone not in groups:
            groups[zone]=cq.Assembly(name=zone.replace(" ","_").replace("&","and").replace(",",""))
        if key not in templates:
            templates[key]=MODELS[key].as_assembly(key)
        groups[zone].add(templates[key],name=row["name"],loc=loc(row))
    for group in groups.values():
        model.add(group)
    file=OUT / f"{name}.step"
    model.export(str(file))
    if name=="Buildica-Full":
        # Omit optional whitespace around STEP entity assignments to keep
        # the combined assembly below 50 MiB without changing precision.
        import re
        clean=re.sub(rb"(?m)^(#\d+) = ",rb"\1=",file.read_bytes())
        file.write_bytes(clean)
    print(file.name,file.stat().st_size,flush=True)


def schedule(records):
    with (OUT/"Placements.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.writer(f)
        w.writerow(["Zone","Instance","BOM credit","Model","Centre X","Centre Y","Base Z",
                    "Width","Depth","Height","Axis","Rotation deg","Move X","Move Y","Move Z"])
        for row in records:
            b=placed(row).BoundingBox()
            xyz=[round(a,5) for a in (b.center.x,b.center.y,b.zmin,*size(b))]
            w.writerow([row["zone"],row["name"],row["sku"],row["key"],*xyz,
                      "XYZ"[row["axis"].index(1)],row["angle"],*[round(v,5) for v in row["xyz"]]])


def main():
    DATA.mkdir(parents=True,exist_ok=True)
    case=shell()
    contents=layout()
    schedule(contents)
    catalog=catalogue()
    for name,rows in [("Buildica",case+contents),("Components",catalog)]:
        (DATA/f"{name}.json").write_text(json.dumps(rows,indent=2))
    (DATA/"definitions.json").write_text(json.dumps(NATIVE,indent=2))
    print("Saved FreeCAD transfer solids",flush=True)
    export_step(catalog,"Components")
    export_step(contents,"Contents")
    export_step(case+contents,"Buildica-Full")
    accessory_dir=ROOT/"components"/"subparts"
    accessory_dir.mkdir(exist_ok=True)
    for key in ["P03_cord","P03_horn","P23_chip","P23-disc","P23-resistor"]:
        MODELS[key].as_assembly(key).export(str(accessory_dir/(key+".step")))


if __name__=="__main__":
    main()
