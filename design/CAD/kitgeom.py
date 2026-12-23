import bpy,math
from math import pi,sin,cos
from mathutils import Vector
def mat(hexcolor,rough=.45,metal=0):
 if not isinstance(hexcolor,str):return hexcolor
 h=hexcolor.lstrip('#')
 name=f'{h}_{rough}_{metal}'
 if (m:=bpy.data.materials.get(name)):return m
 m=bpy.data.materials.new(name);m.use_nodes=True
 def s(n):
  t=int(h[n:n+2],16)/255
  return t/12.92 if t<=.04045 else ((t+.055)/1.055)**2.4
 c=tuple(s(i) for i in [0,2,4])+(1.,)
 m.diffuse_color=c;m.metallic=metal;m.roughness=rough
 nd=m.node_tree.nodes.get('Principled BSDF')
 for k,v in [('Base Color',c),('Roughness',rough),('Metallic',metal)]:nd.inputs[k].default_value=v
 return m
def _finish(o,name,color,bevel=0):
 o.name=name;o.data.materials.append(mat(color))
 if bevel:
  b=o.modifiers.new('Fillet','BEVEL');b.width=bevel;b.segments=2;b.limit_method='ANGLE'
  o.modifiers.new('Normals','WEIGHTED_NORMAL')
 return o
def _rot(axis):return dict(z=(0,0,0),x=(0,pi/2,0),y=(-pi/2,0,0))[axis.lower()]
def box(name,xyz,dims,color,bevel=0):
 x,y,z=[d/2 for d in dims]
 verts=[(i*x,j*y,k*z) for k in [-1,1] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 faces=[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
 o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.location=xyz
 return _finish(o,name,color,bevel)
def cyl(name,xyz,radius,height,color,axis='z',bevel=0,n=32):
 v=[(radius*cos(i*2*pi/n),radius*sin(i*2*pi/n),z) for z in [-height*.5,height*.5] for i in range(n)]
 f=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update()
 o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.location=xyz;o.rotation_euler=_rot(axis)
 for p in o.data.polygons:p.use_smooth=p.index>=2
 return _finish(o,name,color,bevel)
def ball(name,xyz,radii,color):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=xyz)
 o=bpy.context.object;o.scale=radii if hasattr(radii,'__len__') else (radii,)*3
 for f in o.data.polygons:f.use_smooth=True
 return _finish(o,name,color)
def torus(name,xyz,major,minor,color,axis='z'):
 bpy.ops.mesh.primitive_torus_add(major_segments=40,minor_segments=10,major_radius=major,minor_radius=minor,location=xyz,rotation=_rot(axis))
 o=bpy.context.object
 for f in o.data.polygons:f.use_smooth=True
 return _finish(o,name,color)
def wire(name,points,radius,color):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=radius;c.bevel_resolution=1;c.use_fill_caps=True
 p=c.splines.new('POLY');p.points.add(len(points)-1)
 for j,q in enumerate(points):p.points[j].co=tuple(q)+(1.,)
 o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o)
 return _finish(o,name,color)
def txt(text,xyz,size,color,rot=0):
 f=bpy.data.curves.new(str(text),'FONT');f.body=str(text);f.align_x='CENTER';f.align_y='CENTER';f.resolution_u=3;f.size=size
 o=bpy.data.objects.new(str(text),f);bpy.context.collection.objects.link(o);o.location=xyz;o.rotation_euler.z=rot
 return _finish(o,str(text),color)
