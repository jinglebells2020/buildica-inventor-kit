from pathlib import Path
import bpy as b, math,sys,os,csv,json
from mathutils import Vector,Matrix,Euler
import numpy as np
from math import *
from kitgeom import box,mat,wire,cyl,ball,txt
d=Path(__file__).resolve().parent
(d/'lib').mkdir(exist_ok=True)
root=d.parent
rows=list(csv.DictReader(open(root/'Inventor-kit-components-R2.csv',encoding='utf-8-sig')))
keys=[]; mods={}
for i,r in enumerate(rows):
 a=r['Order ID']
 if a in ('P31','P17','P38'):a+=chr(97+sum(k.startswith(a) for k in keys))
 keys.append(a);mods[a]=['boards','sensors','motion','cables','power','electronics','newparts'][[i<j for j in (6,12,22,28,33,41,49)].index(True)]
def fresh():
 b.ops.wm.read_factory_settings(use_empty=True)
 s=b.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=.001;s.unit_settings.length_unit='MILLIMETERS'
 return s
def combine(name):
 b.ops.object.select_all(action='SELECT')
 b.context.view_layer.objects.active=next(iter(b.context.scene.objects))
 b.ops.object.convert(target='MESH')
 z=box('pivot',(0,0,0),(0,0,0),'000000');z.data.clear_geometry();z.data.materials.clear()
 z.select_set(True);b.context.view_layer.objects.active=z;b.ops.object.join()
 z.name=name;z.data.name=name
 return z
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
 s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.56,.59,.63,1)
 floor=box('Ground',(float(ctr[0]),float(ctr[1]),ground-.052*scale),(scale*80,scale*80,.1*scale),base)
 for pos,weight,sz in [((-1.3,-1.45,2.3),88,1.85),((1,1.8,1.8),62,1.8),((1.9,-1,.9),30,1.5)]:
  b.ops.object.light_add(type='AREA',location=Vector(ctr)+Vector(pos)*scale)
  o=b.context.object;o.data.shape='DISK';o.data.size=sz*scale;o.data.energy=weight*scale**2;aim(o,ctr)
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
 s.render.engine='CYCLES';s.cycles.samples=samples;s.cycles.max_bounces=3;s.cycles.use_denoising=False;s.cycles.sample_clamp_indirect=2
 s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
 s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=quality;s.render.filepath=str(path)
 b.ops.render.render(write_still=True)
