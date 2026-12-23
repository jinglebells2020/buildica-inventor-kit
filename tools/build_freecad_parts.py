"""Expand each reference into its named CAD subgroups in a standalone FreeCAD file.

Use the same FreeCAD interpreter as build_freecad.py. Inputs are the individual
STEP product names and the BREP transfer geometry from build_contents.py.
"""
import math
from pathlib import Path
import re
import tempfile

from build_freecad import ROOT, PRODUCTS, TRANSFER, DEFS, gui, group, camera, App, Part

PATH=ROOT/"components"
TARGET=PATH/"freecad"


def export(k):
    doc=App.newDocument("Part_"+k)
    doc.CreatedBy="Buildica"
    doc.Label=k+"   "+PRODUCTS[k]["Item"]
    styles={}
    g=group(doc,doc.Label,styles,part=True)
    g.addProperty("App::PropertyString","ModelKey","Buildica")
    g.ModelKey=k
    g.addProperty("App::PropertyString","ReferenceNote","Buildica")
    g.ReferenceNote=DEFS[k]["detail"]
    shape=Part.read(str(TRANSFER/(k+".brep")))
    assert shape.isValid()
    # Match each contiguous group of solids to its exported STEP product,
    # maintaining face order. Colour groups may contain repeated hardware.
    names=re.findall(r" = PRODUCT\('([^']+)'",(PATH/"step"/(k+".step")).read_text())[1:]
    solids=list(shape.Solids)
    for name,(shade,count) in zip(names,DEFS[k]["tints"],strict=True):
        subset=[]
        while count>0:
            subset.append(solids.pop(0))
            count-=len(subset[-1].Faces)
        assert count==0,(k,name)
        title=name.split("_",1)[-1].replace("_"," ")
        parent=group(doc,title,styles,g) if len(subset)>1 else g
        for j,part in enumerate(subset,1):
            obj=doc.addObject("Part::Feature","Piece")
            parent.addObject(obj)
            obj.Label=title if len(subset)==1 else title+f" {j:02}"
            obj.Shape=part
            styles[obj.Name]=([(shade,1)],True)
    assert not solids,k
    doc.recompute()
    target=TARGET/(k+".FCStd")
    with tempfile.TemporaryDirectory() as td:
        stage=Path(td)/(k+".FCStd")
        doc.saveAs(str(stage))
        App.closeDocument(doc.Name)
        gui(stage,target,styles,camera(shape.BoundBox,True))
    check=App.openDocument(str(target))
    check.recompute()
    parts=[o.Shape for o in check.Objects if o.TypeId=="Part::Feature"]
    assert len(parts)==len(shape.Solids) and all(p.isValid() for p in parts),k
    assert math.isclose(sum(p.Volume for p in parts),shape.Volume,abs_tol=.001,rel_tol=1e-6),k
    App.closeDocument(check.Name)
    print(k,len(parts),"named solids verified",flush=True)


if __name__=="__main__":
    TARGET.mkdir(exist_ok=True)
    for key in PRODUCTS:
        export(key)
