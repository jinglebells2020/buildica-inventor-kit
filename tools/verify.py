"""Local offline checks. Use --cad to read and validate manufacturing exchange solids."""
from collections import Counter
import csv
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import struct
import sys
from xml.etree import ElementTree as ET
import zipfile

ROOT=Path(__file__).resolve().parents[1]
CAD=ROOT/"assemblies"
COM=ROOT/"components"


def rows(path):
    with (ROOT/path).open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def links(file,refs):
    for ref in refs:
        if ref.startswith(("#","http:","https:","mailto:")):
            continue
        dest=(file.parent/ref.split("#")[0]).resolve()
        assert dest.is_relative_to(ROOT) and dest.exists(),(file.name,ref)


class HTMLLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs=[]
        self.cards=0

    def handle_starttag(self,tag,attr):
        if tag=="article":
            self.cards+=1
        self.refs += [v for k,v in attr if k in ("href","src")]


def check():
    old=rows("reference/Original-components.csv")
    new=rows("design/Inventor-kit-components-R2.csv")
    original=rows("design/Components/Manifest.csv")
    assert len(old)==41 and len(new)==49 and new[:41]==old
    assert [i["Order ID"] for i in new[41:]]==[f"P{i}" for i in range(39,47)]
    assert rows("storage/Checks/Manifest.csv")==original
    assert [{k:v for k,v in i.items() if k!="Model file"} for i in original]==new
    qty=Counter({r["Model file"]:int(r["Qty per kit"]) for r in original})
    assert len(qty)==49 and sum(qty.values())==344
    pack=rows("storage/Pack-list.csv")
    assert all(p["Required"]==p["Allocated"] for p in pack)
    assert {p["Model"]:int(p["Required"]) for p in pack}==qty
    items=rows("components/index.csv")
    assert {r["Model"]:int(r["Qty"]) for r in items}==qty
    assert {f.stem for f in (COM/"step").glob("*.step")}==set(qty)
    for i in items:
        f=COM/i["CAD"]
        glb=COM/i["Visual"]
        assert f.is_file() and glb.is_file() and f.stem==glb.stem==i["Model"]
    placed=rows("assemblies/Placements.csv")
    hardware=rows("assemblies/Hardware.csv")
    assert len(hardware)==32 and len(placed)==358
    assert len({r["Instance"] for r in placed})==len(placed)
    assert Counter(r["BOM credit"] for r in placed if r["BOM credit"])==qty
    print("Manifest, per-item references and credited placements agree on 49 lines.",flush=True)
    for f in ROOT.rglob("*.3mf"):
        if "out" in f.parts:
            continue
        with zipfile.ZipFile(f) as z:
            assert z.testzip() is None,f
            assert "3D/3dmodel.model" in z.namelist(),f
            assert not any(n.lower().endswith(".gcode") for n in z.namelist()),f
    for base in ["design","storage"]:
        for f in (ROOT/base).rglob("*.glb"):
            with f.open("rb") as fh:
                magic,v,count,length,kind=struct.unpack("<4sIII4s",fh.read(20))
                assert magic==b"glTF" and v==2 and count==f.stat().st_size and kind==b"JSON",f
                doc=json.loads(fh.read(length))
                assert doc["meshes"],f
    for title,count in [("Components",49),("Buildica",390)]:
        with zipfile.ZipFile(CAD/f"{title}.FCStd") as z:
            assert z.testzip() is None
            root=ET.fromstring(z.read("Document.xml"))
            objects=root.findall("./Objects/Object[@type='Part::Feature']")
            assert len(objects)==count,(title,len(objects))
            views=ET.fromstring(z.read("GuiDocument.xml"))
            mats=views.findall(".//MaterialList")
            assert len(mats)==count
            for m in mats:
                data=z.read(m.get("file"))
                assert len(data)==4+36*struct.unpack("<I",data[:4])[0]
    for r in items:
        k=r["Model"]
        assert (COM/"blender"/(k+".blend")).stat().st_size>1000
        with zipfile.ZipFile(COM/"freecad"/(k+".FCStd")) as z:
            assert z.testzip() is None
            root=ET.fromstring(z.read("Document.xml"))
            defs=root.findall("./Objects/Object[@type='Part::Feature']")
            assert len(defs)==int(r["Solids"]),k
    print("GLB, 3MF and native CAD file checks passed.",flush=True)
    for doc in [ROOT/"README.md",COM/"README.md",*list((ROOT/"docs").glob("*.md"))]:
        text=doc.read_text()
        refs=re.findall(r"\]\(([^)]+)\)",text)+re.findall(r'src="([^"]+)"',text)
        links(doc,refs)
    html=COM/"Browse.html"
    parser=HTMLLinks()
    parser.feed(html.read_text())
    assert parser.cards==49
    links(html,parser.refs)
    print("Repository links and all 49 catalog cards verified.",flush=True)


def cad():
    import cadquery as cq
    import ezdxf
    from math import isclose

    def load(p):
        shape=cq.importers.importStep(str(p)).val()
        assert shape.isValid(),p
        return shape

    def dims(s):
        b=s.BoundingBox()
        return (b.xlen,b.ylen,b.zlen)

    for rec in rows("components/index.csv"):
        t=load(COM/rec["CAD"])
        assert all(isclose(x,float(rec[k+" mm"]),abs_tol=.002) for k,x in zip("XYZ",dims(t))),rec["Model"]
        assert len(t.Solids())==int(rec["Solids"]) and all(x.Volume()>0 for x in t.Solids())
    for f in sorted((COM/"subparts").glob("*.step")):
        load(f)
    print("STEP references for 49 items and 5 subparts are valid.",flush=True)
    mat=load(ROOT/"design/Cap/STEP/Whole-Flat.step")
    profile=ezdxf.readfile(CAD/"Mat-profile.dxf")
    assert profile.units==ezdxf.units.MM
    paths=list(profile.modelspace())
    assert len(paths)==7 and all(p.closed for p in paths)
    for poly,r in zip(paths[1:],rows("assemblies/Mat-slots.csv"),strict=True):
        x,y,a,d=(float(r[k]) for k in ("Centre X mm","Centre Y mm","Width mm","Depth mm"))
        pts=poly.get_points("xy")
        for i,values in enumerate([(x-a/2,x+a/2),(y-d/2,y+d/2)]):
            assert abs(min(t[i] for t in pts)-values[0])<.001
            assert abs(max(t[i] for t in pts)-values[1])<.001
        cut=cq.Solid.makeBox(a,d,4,(x-152.4-a/2,y-114.3-d/2,-1))
        assert mat.intersect(cut).Volume()<.00001
    print("DXF slots coincide with the holes in the solid cover.",flush=True)
    totals={}
    for name in ("Base-One-Piece","Buildica","Components","Contents","Buildica-Full"):
        shape=load(CAD/(name+".step"))
        totals[name]=(len(shape.Solids()),shape.Volume())
        print(name,totals[name][0],"solids, extents",[round(a,3) for a in dims(shape)],flush=True)
        if name in ("Buildica","Buildica-Full"):
            assert all(abs(x-y)<.002 for x,y in zip(dims(shape),(304.8,228.6,73.8)))
        del shape
    assert totals["Buildica"][0]==32 and totals["Base-One-Piece"][0]==1
    assert totals["Components"][0]==sum(int(r["Solids"]) for r in rows("components/index.csv"))
    for i in range(2):
        assert isclose(totals["Buildica-Full"][i],totals["Contents"][i]+totals["Buildica"][i],
                       rel_tol=.00001,abs_tol=.0001)
    print("Full STEP solid count and volume match its two subassemblies.",flush=True)


if __name__=="__main__":
    check()
    if "--cad" in sys.argv:
        cad()
