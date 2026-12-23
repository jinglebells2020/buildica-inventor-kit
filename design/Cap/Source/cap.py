"""Buildica flat prototype lid, X2D. Millimetres. See Readme for dependencies."""
from pathlib import Path
import os, math, sys
from xml.etree import ElementTree as et
import numpy as np
from svgpathtools import parse_path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
import shapely as sh
from shapely import affinity as af
from shapely.geometry import LineString, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union as union
import manifold3d as m, lib3mf as mf
HERE=Path(__file__).resolve().parent
OUT=HERE.parent
for sub in ('STL','STEP','X2D','Check','Artwork'):(OUT/sub).mkdir(exist_ok=True)
H=2.0
FLOOR=1.6
GAP=.26
def centered(x,y,w,d):return box(x-w/2,y-d/2,x+w/2,y+d/2)
def polylist(g):return [p for p in sh.get_parts(g) if p.geom_type=='Polygon' and p.area>.00001]
def pathpts(p,n=12):
 return [(p.start.real,p.start.imag)]+[(v.real,v.imag) for s in p for v in ([s.end] if s.__class__.__name__=='Line' else [s.point(i/n) for i in range(1,n+1)])]
def fill(s):
 g=Polygon()
 for p in parse_path(s).continuous_subpaths():
  g=g.symmetric_difference(Polygon(pathpts(p)).buffer(0))
 return g
def brand(w=93):
 # Convert the drawn ink, including Glim's smile, to a printable one-colour relief.
 svg=et.parse(HERE/'logo.svg').getroot()
 mascot,word=svg.findall('{*}g')
 mark=Polygon()
 for p in mascot:
  geom=parse_path(p.attrib['d'])
  pts=pathpts(geom,20)
  if p.get('fill')!='none':
   shape=Polygon(pts).buffer(0)
   mark=mark.union(shape) if p.get('fill')=='#16140f' else mark.difference(shape)
  if p.get('stroke')=='#16140f':
   mark=mark.union(LineString(pts).buffer(float(p.get('stroke-width'))/2,quad_segs=9))
 g=union([af.affine_transform(mark,[29.0625,0,0,29.0625,-739.2,-930])]+[fill(i.get('d')) for i in word])
 x0,y0,x1,y1=g.bounds
 scale=w/(x1-x0)
 return af.affine_transform(g,[scale,0,0,-scale,70-(x0+x1)*scale/2,60+(y0+y1)*scale/2]).simplify(.035)
font=TTFont(HERE/'GeistMono-Bold.ttf')
glyphs=font.getGlyphSet()
def chars(txt,x,y,angle=0,size=6.3):
 xx=0;curves=[]
 for c in txt:
  glyph=glyphs[font.getBestCmap()[ord(c)]]
  p=SVGPathPen(glyphs);glyph.draw(p)
  curves.append(af.translate(fill(p.getCommands()),xx,0))
  xx+=glyph.width
 g=union(curves)
 a,b,c,d=g.bounds
 f=size/font['head'].unitsPerEm
 g=af.affine_transform(g,[f,0,0,f,-(a+c)*f/2,-(b+d)*f/2])
 return af.translate(af.rotate(g,angle,origin=(0,0)),x,y).simplify(.028)
def line(a,b,w=.54):
 return LineString([a,b]).buffer(w/2,cap_style=2)
def draw():
 bars=[]
 for x in range(-130,131,10):
  bars.append(line((x,-90.35),(x,90.35 if x<=10 or x==130 else 30),.76 if (x+130)%50==0 or x==130 else .54))
 for y in range(-90,91,10):
  bars.append(line((-130,y),(130 if y<=30 or y==90 else 10,y),.76 if (y+90)%50==0 or y in [30,90] else .54))
 for x in range(-130,131,5):
  u=4 if (x+130)%50==0 else (2.9 if x%10==0 else 1.5)
  bars.extend([centered(x,-90-u/2,.58,u),centered(x,90+u/2,.58,u)])
 for y in range(-90,91,5):
  u=4 if (y+90)%50==0 else (2.9 if y%10==0 else 1.5)
  bars.extend([centered(-130-u/2,y,u,.58),centered(130+u/2,y,u,.58)])
 for j in range(0,260,50):bars.append(chars(str(j),j-130,-99))
 for j in range(0,180,50):bars.append(chars(str(j),-138,j-90,90))
 bars.append(chars('mm',136,98,0,6))
 # Two diagonals. 45 degrees and 60 degrees, each from a grid intersection.
 bars.extend([line((-120,-80),(0,40),.7),line((-120,-80),(-120+160/math.sqrt(3),80),.7)])
 # Avoid tiny raised slivers at oblique intersections.
 full=union(bars)
 graph=centered(0,0,260,180)
 spots=graph.difference(full)
 full=union([full]+[s for s in polylist(spots) if s.area<1 or s.buffer(-.28).is_empty])
 return union([full,brand()])
SLOTS=[(x,y,10.6,3.6) for x in (-87.4,87.4) for y in (-108.8,108.8)]+[(x,0,3.6,10.6) for x in (-146.9,146.9)]
outer=centered(0,0,294.8,218.6).buffer(5,quad_segs=32)
slots=union([centered(*a) for a in SLOTS])
blank=outer-slots
# Vertical assembly. Five alternating keys locate in-plane, same thickness throughout.
path=[(0,-120)]
for i,h in enumerate([-80,-40,0,40,80]):
 t=(-1)**i
 path+=[(0,h-6),(8*t,h-8.6),(8*t,h+8.6),(0,h+6)]
path.append((0,120))
edge=LineString(path)
seam=edge.buffer(GAP/2,join_style=2)
left=Polygon([(-160,-120)]+path+[(-160,120)])
right=box(-160,-120,160,120)-left
regions={'Left':blank.intersection(left)-seam,'Right':blank.intersection(right)-seam,'Whole':blank}
# Remove tiny redundant edges where line strokes meet. Compare meshes against planar areas.
def clean(g):return sh.set_precision(g,.001).simplify(.003)
def section(g):
 paths=[]
 for p in polylist(clean(g)):
  a=orient(p)
  for ring in [a.exterior]+list(a.interiors):paths.append(np.array(ring.coords)[:-1])
 return m.CrossSection(paths)
def mesh(g,detail=None,h=H):
 base=section(g)
 a=base.extrude(h)
 if detail is not None:
  cut=section(detail).extrude(h-FLOOR+.25).translate((0,0,FLOOR))
  a=a-cut
 assert a.status()==m.Error.NoError and len(a.decompose())==1
 return a
def raw(a):
 data=a.to_mesh()
 vs=np.asarray(data.vert_properties[:,:3],dtype=np.float32)
 fs=np.asarray(data.tri_verts,dtype=np.int32)
 assert len(np.unique(vs,axis=0))==len(vs)
 assert np.all(np.linalg.norm(np.cross(vs[fs[:,1]]-vs[fs[:,0]],vs[fs[:,2]]-vs[fs[:,0]]),axis=1)>1e-9)
 return vs,fs
def stl(a,file):
 v,f=raw(a)
 tri=v[f]
 buf=np.zeros(len(f),dtype=[('n','<f4',3),('p','<f4',(3,3)),('pad','<u2')])
 normals=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);normals/=np.linalg.norm(normals,axis=1)[:,None]
 buf['n']=normals;buf['p']=tri
 with file.open('wb') as fi:
  fi.write(b'Buildica | Inventor Kit | R5 | mm'.ljust(80,b' '));fi.write(len(f).to_bytes(4,'little'));fi.write(buf.tobytes())
w=mf.get_wrapper()
def plate(name,items):
 mdl=w.CreateModel()
 mdl.SetUnit(mf.ModelUnit.MilliMeter)
 rectangles=[]
 for key,shape,x,y in items:
  v,f=raw(shape)
  v=v.copy()
  v[:,:2]+=[x,y]-(v[:,:2].min(0)+v[:,:2].max(0))/2
  assert v[:,2].min()==0 and v[:,:2].min()>=8 and v[:,:2].max()<=248
  outline=box(*v[:,:2].min(0),*v[:,:2].max(0))
  assert all(outline.distance(q)>6 for q in rectangles)
  rectangles.append(outline)
  ob=mdl.AddMeshObject()
  ob.SetName(key)
  ob.SetGeometry([mf.Position(tuple(z)) for z in v.tolist()],[mf.Triangle(tuple(z)) for z in f.tolist()])
  assert ob.IsManifoldAndOriented() and ob.IsValid()
  mdl.AddBuildItem(ob,w.GetIdentityTransform())
 path=str(OUT/'X2D'/(name+'.3mf'))
 mdl.QueryWriter('3mf').WriteToFile(path)
 verify=w.CreateModel(); rd=verify.QueryReader('3mf');rd.ReadFromFile(path)
 assert verify.GetUnit()==mf.ModelUnit.MilliMeter
 it=verify.GetBuildItems()
 n=0
 while it.MoveNext():
  check=verify.GetMeshObjectByID(it.GetCurrent().GetObjectResource().GetResourceID())
  assert check.IsManifoldAndOriented() and check.IsValid() and check.GetName()==items[n][0]
  n+=1
 assert n==len(items)
 print('Plate verified',name,n,flush=True)
def build():
 lines=clean(draw())
 assert lines.distance(slots)>3 and blank.contains(lines)
 assert abs(regions['Left'].distance(regions['Right'])-GAP)<.001
 assert abs(blank.area- sum(regions[k].area for k in ['Left','Right']) - (seam&blank).area)<.001
 assert len(blank.interiors)==6
 print('Grid',round(lines.area,2),'Slot to engraving',round(lines.distance(slots),3), 'Widths',[(k,g.bounds) for k,g in regions.items()])
 for key,g in regions.items():
  assert len(g.interiors)==(6 if key=='Whole' else 3)
  for style,detail in [('Grid',lines),('Flat',None)]:
   a=mesh(g,detail)
   name=key+'-'+style
   expect=g.area*H-(0 if detail is None else (lines&g).area*(H-FLOOR))
   print(name,a.volume(),expect,len(a.to_mesh().tri_verts),flush=True)
   assert abs(a.volume()-expect)<1.
   stl(a,OUT/'STL'/(name+'.stl'))
   if key!='Whole':plate(('01-' if key=='Left' else '02-')+name,[(name,a,128,128)])
 # A single sample with one real slot and one full size dovetail.
 sample=box(-24,-114.3,24,-65)
 unitL=mesh(regions['Left']&sample,lines)
 unitR=mesh(regions['Right']&sample,lines)
 tab=mesh(blank&box(70,96,105,114.3))
 stl(unitL,OUT/'Check/Joint-A.stl');stl(unitR,OUT/'Check/Joint-B.stl');stl(tab,OUT/'Check/Slot.stl')
 plate('00-Check-first',[('Joint-A',unitL,103,120),('Joint-B',unitR,140,120),('Slot',tab,124,164)])
 print('Pass. All models in mm. Front up. Check samples on hardware.')
if __name__=='__main__':build()
