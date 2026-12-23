"""Create self-contained FreeCAD 1.0 assembly documents, without macros or external links.

Run build_contents.py first. Use a Python matching your FreeCAD version and point
FREECAD_LIB at its library directory. Only the FreeCAD and Part modules are needed.
"""
import csv
import json
import math
import os
from pathlib import Path
import struct
import sys
import tempfile
from xml.etree import ElementTree as ET
import zipfile

sys.path.insert(0,os.environ.get("FREECAD_LIB","/usr/lib/freecad/lib"))
import FreeCAD as App
import Part

ROOT=Path(__file__).resolve().parents[1]
TRANSFER=ROOT/"out"/"transfer"
OUT=ROOT/"assemblies"
DEFS=json.loads((TRANSFER/"definitions.json").read_text())
with (ROOT/"components/index.csv").open(encoding="utf-8-sig") as f:
    PRODUCTS={r["Model"]:r for r in csv.DictReader(f)}
HEADINGS={
    "00":"00   Shell","A":"01   A   Drive","B":"02   B   Controller",
    "C":"03   C   Sonar","D":"04   D   Mounting grid","E":"05   E   Servo",
    "F":"06   F   Organizers","UL":"07   Upper left   Cables",
    "UR":"08   Upper right   Modules","ZZ":"09   Cutting mat"
}


def group_of(row):
    z,k=row["zone"],row["key"]
    if z=="01_Outer":
        return "00"
    if z=="02_Bins":
        return k[0]
    if z=="03_Panels":
        return "C" if k.startswith("P") else "E"
    if z=="04_Organizers":
        return "F"
    if z=="05_Upper":
        return k[:2]
    if z=="06_Fittings":
        return "UR"
    if z=="07_Cover":
        return "ZZ"
    return z.split(" ")[0]


def gui(source, destination, styles, cam):
    """FreeCAD 1.0 GuiDocument view properties for a colour, shaded opening view.

    Each face material is a standard FreeCAD MaterialList v3 entry. All solids
    and placements live in the core file. No custom viewer or module is needed.
    """
    xml=ET.Element("Document",SchemaVersion="1",HasExpansion="1")
    ET.SubElement(xml,"Expand")
    views=ET.SubElement(xml,"ViewProviderData",Count=str(len(styles)))
    with zipfile.ZipFile(source) as inp, zipfile.ZipFile(destination,"w",compression=zipfile.ZIP_DEFLATED) as out:
        out.comment=b"FreeCAD Document"
        for f in inp.namelist():
            out.writestr(f,inp.read(f))
        materials={}
        for rank,(name,info) in enumerate(styles.items()):
            pv=ET.SubElement(views,"ViewProvider",name=name,expanded="0",treeRank=str(rank+1))
            colors,visible=info
            props=ET.SubElement(pv,"Properties",Count="4" if colors else "1",TransientCount="0")

            def prop(p,t):
                return ET.SubElement(props,"Property",name=p,type="App::Property"+t,status="1")

            ET.SubElement(prop("Visibility","Bool"),"Bool",value=str(visible).lower())
            if not colors:
                continue
            ET.SubElement(prop("DisplayMode","Enumeration"),"Integer",value="1")
            ET.SubElement(prop("Deviation","FloatConstraint"),"Float",value="0.18")
            file="ShapeAppearance"+str(rank)
            ET.SubElement(prop("ShapeAppearance","MaterialList"),"MaterialList",file=file,version="3")
            if len(colors)==1:
                colors=[(colors[0][0],1)]
            records=struct.pack("<I",sum(n for _,n in colors))
            for shade,n in colors:
                rgb=int(shade,16)<<8
                records+=struct.pack("<IIIIff",0x33333300,rgb,0,0,.2,0)*n
            # v3 writes three empty auxiliary fields per face following the colour array.
            materials[file]=records+bytes(12*sum(n for _,n in colors))
        ET.SubElement(xml,"Camera",settings=cam)
        ET.indent(xml)
        out.writestr("GuiDocument.xml",ET.tostring(xml,encoding="utf-8",xml_declaration=True))
        for file,records in materials.items():
            out.writestr(file,records)


def camera(bb,top):
    x,y,z=((bb.XMin+bb.XMax)/2,(bb.YMin+bb.YMax)/2,(bb.ZMin+bb.ZMax)/2)
    theta=(0 if top else 35)*math.pi/180
    r=App.Rotation(App.Vector(0,0,1),0 if top else 25).multiply(
                    App.Rotation(App.Vector(1,0,0),math.degrees(theta)))
    a=r.Axis
    p=App.Vector(x,y,z)+r.multVec(App.Vector(0,0,1000))
    h=max(bb.XLength,bb.YLength)*1.14 if top else 437
    return (f"#Inventor V2.1 ascii\n\nOrthographicCamera {{\n  viewportMapping ADJUST_CAMERA\n"
            f"  position {p.x} {p.y} {p.z}\n  orientation {a.x} {a.y} {a.z} {r.Angle}\n"
            f"  nearDistance 1\n  farDistance 2200\n  aspectRatio 1\n  focalDistance 1000\n  height {h}\n}}\n")


def group(doc, title, styles, parent=None, part=False):
    g=doc.addObject("App::Part" if part else "App::DocumentObjectGroup","Section")
    g.Label=title
    if part:
        g.Origin.Visibility=False
    if parent:
        parent.addObject(g)
    styles[g.Name]=(None,True)
    return g


def make(name):
    catalog=name=="Components"
    rows=json.loads((TRANSFER/(name+".json")).read_text())
    doc=App.newDocument(name)
    doc.Label="Buildica   /   "+("Component library" if catalog else "Inventor kit")
    doc.CreatedBy="Buildica"
    groups={}
    styles={}
    subgroups={}
    shapes={}
    saved=[]
    bounds=App.BoundBox()
    if not catalog:
        for k,t in HEADINGS.items():
            groups[k]=group(doc,t,styles,part=True)
    for i,row in enumerate(rows):
        key,sku,zone=row["key"],row["sku"],row["zone"]
        meta=DEFS[key]
        if key not in shapes:
            shapes[key]=Part.read(str(TRANSFER/(key+".brep")))
            s=shapes[key]
            assert s.isValid() and len(s.Solids)==meta["solids"],key
            assert sum(n for _,n in meta["tints"])==len(s.Faces),key
            assert math.isclose(s.Volume,meta["volume"],rel_tol=.00001,abs_tol=.001),key
        if catalog and zone not in groups:
            groups[zone]=group(doc,zone,styles)
        section=zone if catalog else group_of(row)
        parent=groups[section]
        if not catalog and i>=32:
            sub=sku if sku.startswith("P17") else zone
            if sub not in subgroups:
                caption={"P17a":"MM × 40","P17b":"MF × 40","P17c":"FF × 40"}.get(sub,"Parts")
                subgroups[sub]=group(doc,sub+"   "+caption,styles,parent)
            parent=subgroups[sub]
        obj=doc.addObject("Part::Feature","Item")
        parent.addObject(obj)
        obj.Shape=shapes[key]
        obj.Placement=App.Placement(App.Vector(*row["xyz"]),App.Rotation(App.Vector(*row["axis"]),row["angle"]))
        product=PRODUCTS.get(sku,{})
        if catalog:
            obj.Label=key+"   "+product["Item"]
        elif i<32:
            obj.Label=key.replace("_"," ").replace("-"," ")
        else:
            label=product.get("Item",meta["label"].replace("_"," "))
            obj.Label=row["name"].replace("_"," ")+"   "+label
        for field,value in (("Instance",row["name"]),("ModelKey",key),("BOMCredit",sku),
                            ("LocationID",zone),("KitQuantity",product.get("Qty","")),
                            ("SourceSTEP",("components/step/"+sku+".step") if sku else ""),
                            ("ReferenceNote",meta["detail"])):
            obj.addProperty("App::PropertyString",field,"Buildica")
            setattr(obj,field,value)
        obj.Visibility=zone!="07_Cover"
        styles[obj.Name]=(meta["tints"],obj.Visibility)
        bounds.add(obj.Shape.BoundBox)
        saved.append((obj.Name,key,obj.Shape.BoundBox.Center))
    doc.recompute()
    target=OUT/(name+".FCStd")
    with tempfile.TemporaryDirectory() as temp:
        base=Path(temp)/(name+".FCStd")
        doc.saveAs(str(base))
        App.closeDocument(doc.Name)
        gui(base,target,styles,camera(bounds,catalog))
    restored=App.openDocument(str(target))
    restored.recompute()
    objects=[x for x in restored.Objects if x.TypeId=="Part::Feature"]
    assert len(objects)==len(rows)
    for ident,key,point in saved:
        o=restored.getObject(ident)
        assert o.ModelKey==key and not o.Shape.isNull(),ident
        assert (o.Shape.BoundBox.Center-point).Length < .0001,ident
    App.closeDocument(restored.Name)
    print("Verified",target.name,len(objects),"movable references",flush=True)


if __name__=="__main__":
    for doc_name in ("Components","Buildica"):
        make(doc_name)
