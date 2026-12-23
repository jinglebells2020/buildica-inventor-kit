"""Export separate editable visual scenes. Run with Blender 4.3 in background mode."""
import importlib
from pathlib import Path
import sys
import bpy as b
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"design"/"CAD"))
from common import keys,rows,mods,fresh,bounds

DEST=ROOT/"components"/"blender"


def scene(key):
    s=fresh()
    # Leave the native curves, objects, labels and bevel modifiers editable.
    importlib.import_module(mods[key]).build(key)
    b.context.view_layer.update()
    objects=list(s.objects)
    assert objects,key
    points=bounds(objects)
    lo,hi=Vector(points.min(0)),Vector(points.max(0))
    center=(lo+hi)/2
    size=max(hi-lo)
    label=rows[keys.index(key)]["Component"]
    collection=b.data.collections.new(key+" • "+label)
    s.collection.children.link(collection)
    handle=b.data.objects.new(key+" • Move assembly",None)
    handle.empty_display_type="PLAIN_AXES"
    handle.empty_display_size=max(.9,size*.065)
    handle["Model"]=key
    handle["Component"]=label
    handle["Qty per kit"]=int(rows[keys.index(key)]["Qty per kit"])
    collection.objects.link(handle)
    for obj in objects:
        for c in list(obj.users_collection):
            c.objects.unlink(obj)
        collection.objects.link(obj)
        if not obj.parent:
            obj.parent=handle
        obj.select_set(False)
        if hasattr(obj.data,"materials") and obj.data.materials:
            for mat in obj.data.materials:
                if mat is not None and mat.use_nodes:
                    bsdf=mat.node_tree.nodes.get("Principled BSDF")
                    if bsdf:
                        mat.diffuse_color=bsdf.inputs["Base Color"].default_value
    handle.select_set(True)
    b.context.view_layer.objects.active=handle
    b.context.view_layer.update()
    for screen in b.data.screens:
        for area in screen.areas:
            if area.type!="VIEW_3D":
                continue
            space=area.spaces.active
            space.shading.type="SOLID"
            space.shading.color_type="MATERIAL"
            space.shading.show_cavity=True
            space.overlay.show_floor=False
            space.overlay.show_axis_x=False
            space.overlay.show_axis_y=False
            space.overlay.show_cursor=False
            space.region_3d.view_location=center
            space.region_3d.view_distance=size*1.65
            space.region_3d.view_perspective="ORTHO"
            space.region_3d.view_rotation=Vector((-.55,1.16,-1.64)).to_track_quat("-Z","Y")
    s.name=key+" • "+label
    file=DEST/(key+".blend")
    b.context.preferences.filepaths.save_version=0
    b.ops.wm.save_as_mainfile(filepath=str(file),compress=True,check_existing=False)
    b.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
    assert len(b.context.scene.objects)==len(objects)+1,key
    assert not len(b.data.libraries),key
    assert abs(b.context.scene.unit_settings.scale_length-.001)<1e-7
    print("Verified",key,len(objects),"editable objects",flush=True)


if __name__=="__main__":
    DEST.mkdir(parents=True,exist_ok=True)
    wanted=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    for item in (wanted or keys):
        scene(item)
