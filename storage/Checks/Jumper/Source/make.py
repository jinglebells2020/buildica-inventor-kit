"""Blender 4.3 bundled Python. Run with blender -b -P make.py"""
import sys,os,bpy as b
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(OUT))
from leads import *
from mathutils import Matrix, Vector
from kitgeom import box,mat,wire,txt
import numpy as np
def fresh():
 b.ops.wm.read_factory_settings(use_empty=True)
 s=b.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=.001;s.unit_settings.length_unit='MILLIMETERS'
 return s
def bounds(objs):
 b.context.view_layer.update()
 return np.array([tuple(o.matrix_world@Vector(v)) for o in objs for v in o.bound_box])
def saveglb(path,objs):
 b.ops.object.select_all(action='DESELECT')
 mats=[]
 for o in objs:
  mats.append(o.matrix_world.copy());o.matrix_world=Matrix.Scale(.001,4)@o.matrix_world;o.select_set(True)
 b.context.view_layer.update()
 b.ops.export_scene.gltf(filepath=str(path),use_selection=True,export_format='GLB',export_animations=False,export_cameras=False,export_lights=False,export_apply=True)
 for o,m in zip(objs,mats):o.matrix_world=m
 b.context.view_layer.update()
def aim(o,t):
 o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def photo(path,objs,look=(.63,-1.22,1.18),w=800,h=570,samples=7,extra=1.15,ground=None,lookat=None,viewwidth=None,base='EFF0EA',quality=93):
 s=b.context.scene
 pts=bounds(objs)
 low,high=pts.min(0),pts.max(0);ctr=(low+high)/2
 scale=max(high-low)
 if ground is None:ground=low[2]
 s.world=b.data.worlds.new('Studio');s.world.use_nodes=True
 s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.48,.50,.52,1)
 floor=box('Ground',(float(ctr[0]),float(ctr[1]),ground-.052*scale),(scale*80,scale*80,.1*scale),base)
 for pos,weight,sz in [((-1.3,-1.45,2.3),88,1.85),((1,1.8,1.8),62,1.8),((1.9,-1,.9),30,1.5)]:
  b.ops.object.light_add(type='AREA',location=Vector(ctr)+Vector(pos)*scale)
  o=b.context.object;o.data.shape='DISK';o.data.size=sz*scale;o.data.energy=weight*.72*scale**2;aim(o,ctr)
 b.ops.object.camera_add(location=Vector(ctr)+Vector(look).normalized()*scale*5)
 cam=b.context.object;s.camera=cam;cam.data.type='ORTHO';cam.data.clip_start=.005;cam.data.clip_end=scale*500
 aim(cam,ctr)
 rot=cam.rotation_euler.to_matrix()
 if len(objs)==1 and objs[0].type=='MESH':
  coords=np.empty(len(objs[0].data.vertices)*3,np.float32);objs[0].data.vertices.foreach_get('co',coords)
  pts=coords.reshape(-1,3)@np.array(objs[0].matrix_world)[:3,:3].T+np.array(objs[0].matrix_world)[:3,3]
 screen=(pts-ctr)@np.array(rot)
 center=(screen.max(0)+screen.min(0))*.5
 cam.location+=rot@Vector(center)
 if lookat is not None:cam.location=Vector(lookat)+Vector(look).normalized()*scale*5
 cam.data.ortho_scale=viewwidth or max(np.ptp(screen,0)[:2]*np.array([1,w/h]))*extra
 s.render.engine='CYCLES';s.cycles.samples=samples;s.cycles.max_bounces=2;s.cycles.use_denoising=False;s.cycles.sample_clamp_indirect=2
 s.view_settings.exposure=-.28
 s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
 s.view_settings.view_transform='Khronos PBR Neutral';s.view_settings.look='None'
 s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=quality;s.render.filepath=str(path)
 b.ops.render.render(write_still=True)

s=fresh()
STEEL=mat('bbc5ca',.30,.78)
BLACK='172127'
DEEP='28353b'
BLK2='27333b'
WIRES=['58311f','e82c37','fa8030','f6ce22','0daa75','1674d7','854fc7','969eaa','eceee5','13202c']
def connect(p,m,sg):
    a,y,z=p
    x=a-12.5
    box('Connector shell',(x+6.25,y,z),(12.5,2.45,2.45),BLACK,.135)
    box('Contact window',(x+7.6,y,z+1.206*sg),(3.27,1.16,.06),DEEP)
    box('Contact retention',(x+7.5,y,z+1.25*sg),(1.96,.66,.055),STEEL)
    if m:
        box('Male contact',(x-5.85*.5,y,z),(5.85,.62,.62),STEEL,.065)
    else:
        box('Female socket',(x-.015,y,z),(.040,1.11,1.11),'05070a')
        box('Socket keyway',(x+2.52,y,z+1.216*sg),(1.56,.88,.04),BLK2)
mobs=[]
def collapse(name):
    o=[t for t in s.objects if t not in mobs]
    b.ops.object.select_all(action='DESELECT')
    b.context.view_layer.objects.active=o[0]
    for t in o:t.select_set(True)
    b.ops.object.convert(target='MESH')
    for t in s.objects:t.select_set(t not in mobs)
    b.ops.object.join()
    one=b.context.object
    b.ops.object.transform_apply(location=True,rotation=True,scale=True)
    one.name=name;one.data.name=name
    mobs.append(one)
for k in range(3):
    for i in range(40):
        path=row(k,i)
        connect(path[0],male(k,-1),-1)
        connect(path[-1],male(k,1),1)
        wire('Wire',path,DIA/2,WIRES[i%10])
    collapse(['P17a • M-M × 40','P17b • M-F × 40','P17c • F-F × 40'][k])
# Folded, uncoated card sleeve closed at the tip end. Crease it loosely without compressing pins.
CARD='EDDDAC';INK='211F17';SUN='FFD92E';RED='EC4E2D'
for sg in [-1,1]:
    box('Panel',(-101.25,0,sg*10.36),(20.5,103,.3),CARD,.04)
    box('Side',(-101.25,sg*51.35,0),(20.5,.3,20.42),CARD,.04)
box('End',(-111.35,0,0),(.3,102.4,20.42),CARD,.04)
box('Label',(-101.25,0,10.515),(15,97,.01),'FFF9DE')
box('Ink',(-101.25,-37,10.528),(15,23,.01),SUN)
txt('P17',(-101.25,-37,10.55),7.8,INK,pi/2)
txt('JUMPERS   /   120',(-101.25,11.2,10.55),6.6,INK,pi/2)
collapse('P17 • Tip sleeve')
# 0.2 mm reusable paper band around the flat ribbon, not around the bend.
for sg in [-1,1]:
    box('Band',(-11.7,0,sg*10.94),(9.5,61.6,.20),'E1BC78',.04)
    box('Band edge',(-11.7,sg*30.70,0),(9.5,.20,21.68),'DBB277',.04)
txt('M-M    M-F    F-F',(-11.7,0,11.052),4.2,INK,pi/2)
collapse('P17 • Band')
b.context.view_layer.update()
p=bounds(mobs)
delta=Vector((-(p[:,0].min()+p[:,0].max())/2,-(p[:,1].min()+p[:,1].max())/2,-p[:,2].min()))
for o in mobs:
    for v in o.data.vertices:v.co+=delta
    o.data.update()
b.context.view_layer.update()
p=bounds(mobs)
with (OUT/'bounds.txt').open('w') as fp:
    print(p.min(0),p.max(0),np.ptp(p,0),file=fp)
    for ob in mobs:
        t=bounds([ob])
        print(ob.name, t.min(0),t.max(0),file=fp)
assert all(np.ptp(p,0)<np.array([125,104,23]))
# Objects in the file are all meshes in millimetres, local origin at pack centre, underside z0.
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(OUT/'Ribbon.blend'),compress=True)
saveglb(OUT/'Ribbon.glb',mobs)
photo(OUT/'Ribbon.jpg',mobs,look=(.54,-1.36,1.85),w=1240,h=980,samples=10,extra=1.095,base='DDD4B2')
