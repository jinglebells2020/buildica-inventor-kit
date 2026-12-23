"""Six lift-out modules. CadQuery 2.7. All dimensions in mm. Run python pockets.py outdir"""
import sys,os,math,itertools
from pathlib import Path
import cadquery as cq
import numpy as np
import lib3mf as mf
out=Path(sys.argv[1] if len(sys.argv)>1 else 'Prototype')
stl=out/'STL';plates=out/'X2D';cad=out/'STEP'
for f in [stl,plates,cad]:f.mkdir(exist_ok=True,parents=True)
def single(s):
 s=s.clean()
 assert s.isValid() and len(s.Solids())==1,(s.isValid(),len(s.Solids()))
 return s.Solids()[0]
def box(x,y,z,w,d,h):
 return cq.Solid.makeBox(w,d,h,(x-w/2,y-d/2,z))
def c(x,y,z,r,length=6,axis='y'):
 a=dict(x=(1,0,0),y=(0,1,0),z=(0,0,1))[axis]
 return cq.Solid.makeCylinder(r,length,(x-a[0]*length/2,y-a[1]*length/2,z-a[2]*length/2),a)
def blank(d):
 def rounded(w,l,h,r,z):
  return cq.Workplane('XY').box(w,l,h,centered=(True,True,False)).edges('|Z').fillet(r).val().translate((0,0,z))
 return rounded(142,d,36,3.5,0).cut(rounded(138,d-4,37,1.5,2))
def port(y,w=23,z=25):
 # radiused cable pass at top
 return cq.Workplane('XY').box(w,8,40-z,centered=(True,True,False)).edges('|Y').fillet(3).val().translate((0,y,z))
signs=(-1,1)
pins=[(65*a,29.25*b) for a in signs for b in signs]
def post():
 rest=box(0,0,1.8,10,10,34.2)
 pin=cq.Workplane('XY').circle(3.1).extrude(1.8).edges('>Z').chamfer(.4).val().translate((0,0,36))
 return rest.fuse(pin)
def eyes(y):
 return [c(u*s,y,20,r) for s in signs for u,r in [(13,8.75),(29,1.8)]]
def slot(x,y,z,w,d,h):
 return cq.Workplane('XY').box(w,d,h,centered=(True,True,False)).edges('|Z').fillet(min(w,d)/2-.05).val().translate((x,y,z))
def unit(n):
 b=blank(70.5)
 cuts=[];adds=[]
 for y in (-34.25,34.25):
  if n=='C' and y<0:
   cuts+=eyes(y)
   continue
  cuts.extend(c(s*35.5,y,z,1.8) for z in ((27,) if n=="A" else (9,27)) for s in signs)
  if n!='E' or y>0:cuts.append(port(y,18))
 if n=='A':return drive.modify(single(b.cut(*cuts)))
 for x,y in pins:
  adds.append(post().translate((x,y,0)))
  cuts.extend([c(x,y,.7,3.45,3.4,'z'),c(x,y,33,1.8,12,'z'),box(x-math.copysign(1.6,x),y,30,10,5.96,3)])
 for x in (-70,70):
  for z in (9,27):cuts.append(c(x,0,z,1.8,8,'x'))
 if n=='B':
  for x in (-55,-46,46,55):
   for y in (-16,16):cuts.append(slot(x,y,-1,3.6,16,5))
 if n=='D':
  # Two mounting stations, plus central 24 x 32 mm pan/tilt pattern
  for x in (-35.5,0,35.5):
   for s in signs:
    for t in signs:cuts.append(slot(x+s*12,t*16,-1,3.6,13,5))
 if n=='C':
  for s in signs:cuts.append(c(s*12,-8,1,1.8,6,'z'))
 if n=='E':
  cuts.append(box(5.48,-34.25,11.3,23.8,6,13.4))
  cuts+=[c(5.48+13.75*s,-34.25,18,1.15) for s in signs]
 return single(b.fuse(*adds).cut(*cuts))
def panel(n):
 b=cq.Workplane('XY').box(142,70.5,2,centered=(True,True,False)).edges('|Z').fillet(3.5).val()
 cuts=[c(x,y,1,3.45,5,'z') for x,y in pins]
 for x in (-57,57):cuts.append(slot(x,0,-1,6,18,5))
 if n=='S':
  for x,y in [(5.48,0)]+[(s*35.5,t*17.5) for t in signs for s in signs]:
   cuts.append(box(x,y,-1,23.8,13.4,5))
   cuts.extend([c(x+s*13.75,y,1,1.15,5,'z') for s in signs])
  for y in [-21,21]:cuts.append(slot(0,y,-1,16,6,5))
 else:
  for x in (-35.5,35.5):
   cuts.extend([c(x,0,1,3.7,5,'z'),box(x,-20,-1,9,4,5)])
   cuts.extend([c(x+s*9.5,-20,1,1.2,5,'z') for s in signs])
  for x in range(-35,36,10):cuts.append(c(x,20,1,2.675,5,'z'))
  # spare mounts for small panel or bracket
  for x in [-12,12]:
   for y in [-14,6]:cuts.append(c(x,y,1,1.8,5,'z'))
 return single(b.cut(*cuts))
def link():
 b=cq.Workplane('XY').box(8,2,27).edges('|Y').fillet(3.8).val()
 return single(b.cut(*[c(0,0,h,1.8) for h in (-9,9)]))
def sweep():
 # same paired guides as sensor bin C. Z20 acoustic axis.
 foot=cq.Workplane('XY').box(44,22,2,centered=(True,True,False)).edges('|Z').fillet(2).val().translate((0,-1,0))
 f=cq.Workplane('XY').box(74,2,34,centered=(True,True,False)).edges('|Y and >Z').fillet(4).val().translate((0,-11,0))
 # clear the horn centre screw and offer two slots for the opposing arms
 return single(foot.fuse(f).cut(*eyes(-11),c(0,0,1,4.45,5,'z'),*[slot(t*10.5,0,-1,7,1.8,5) for t in signs]))
def pointer():
 b=cq.Workplane('XY').box(82,9,2,centered=(True,True,False)).edges('|Z').fillet(4.3).val().translate((21,0,0))
 return single(b.cut(c(0,0,1,2.75,5,'z'),*[slot(t*10.5,0,-1,7,1.8,5) for t in signs]))
def rail():
 # invert to print. Lower lip covers only the unpopulated board edge
 r=box(45,0,11.4,10,60.4,2)
 r=r.fuse(box(45.95,0,2,8.1,60.4,9.5),*[box(41,y,2,2,2.3,9.6) for y in (-29.05,29.05)])
 return single(r.cut(*[c(46,t*16,8,1.8,20,'z') for t in signs]))
import drive
def cheek():
 # Right guide, mirrored about Z for the left by turning upside down about Y.
 # Slide over 1.6 mm PCB edges before insertion. Local Y = distance behind nose.
 block=box(28.4,6.2,9,13.2,8.4,22)
 # opening ends at 23.0. PCB extends to 22.5
 block=block.cut(box(21,7.2,7,4,2.2,26),c(29,6.2,20,1.8,12))
 return single(block)
def skid():
 # floor-side pad at z=0. Print rotated flat on this large bearing face.
 pad=cq.Workplane('XY').box(36,14,3).edges('|Z').fillet(3).val().translate((0,-8,-1.5))
 leg=cq.Workplane("XY",origin=(0,-8,-19.5)).circle(6).extrude(16.9).edges("<Z").fillet(5).val()
 return single(pad.fuse(leg).cut(*[c(s*12,-8,-1,1.8,8,'z') for s in [-1,1]]))
def align(v):
 b=v.BoundingBox();return v.translate((-b.xmin,-b.ymin,-b.zmin))
def assembly(comps,n):
 a=cq.Assembly(name=n)
 for k,v in comps.items():
  rgba=dict(A='teal',B='darkslategray',C='coral',D='cadetblue',E='tan',F='wheat').get(k,'darkslategray')
  a.add(v,name=k,color=cq.Color(rgba))
 for (j,m),(k,v) in itertools.combinations(comps.items(),2):
  assert m.intersect(v).Volume()<.0001,(j,k,'overlap')
 a.export(str(cad/(n+'.step')))
 assert len(cq.importers.importStep(str(cad/(n+'.step'))).solids().vals())==len(comps)
 print(n,len(comps),'parts OK')
names=dict(A='Drive',B='Controller',C='Sonar',D='Mounting-grid',E='Side-servo',F='Supply',G='Sensor-guide',H='Skid',J='Face-test',K='Motor-test',L='Link',M='Drive-bridge',N='Corner-test',P='Control-panel',S='Servo-panel',T='Sonar-head',W='Washer',U='Pointer',Q='Servo-test',R='Breadboard-rail')
V={n:unit(n) for n in 'ABCDEF'}
V.update(R=rail(),G=cheek(),H=skid(),L=link(),M=drive.parts()['Bridge'],K=drive.coupon(V['A']),P=panel('P'),S=panel('S'),T=sweep(),U=pointer(),W=single(c(0,0,.9,5,1.8,'z').cut(c(0,0,.9,1.8,4,'z'))))
V['J']=single(V['C'].intersect(box(0,-34.25,2.1,80,2,39)))
V['N']=single(V['F'].intersect(box(61.5,25.75,-1,19,19,42)))
V['Q']=single(V['S'].intersect(box(5.48,0,-1,40,21,6)))
for k,v in V.items():
 if os.environ.get('RENDER_DIR'):v.exportStl(str(Path(os.environ['RENDER_DIR'])/(k+'.stl')),tolerance=.02,angularTolerance=.09,relative=False,parallel=False)
stored=dict(A=(-71.5,71.25),B=(-71.5,0),C=(-71.5,-71.25),D=(71.5,-71.25),E=(71.5,0),F=(71.5,71.25))
# Also make one STEP for each individual part for easy editing
(cad/'Parts').mkdir(exist_ok=True)
for k,v in V.items():
 v.exportStep(str(cad/'Parts'/(k+'-'+names[k]+'.step')))
assembly({k:V[k].translate((x,y,3)) for k,(x,y) in stored.items()},'Storage')
def camera(r,y,z):
 r['Right']=V['G'].translate((0,y,z))
 r['Left']=V['G'].rotate((0,0,20),(0,1,20),180).translate((0,y,z))
def rover(short):
 y=35.25 if short else 105.75
 r={'A':V['A'].translate((0,y,0)),'C':V['C'].translate((0,-35.25,0)),'M':V['M'].translate((0,y,0))}
 if not short:
  r['B']=V['B'].translate((0,35.25,0))
  for j in (0,1):
   r['R'+str(j)]=V['R'].rotate((0,0,0),(0,0,1),180*j).translate((0,35.25,0))
 camera(r,-70.5,0)
 r['H']=V['H'].translate((0,-35.25,0))
 assembly(r,'Sprint' if short else 'Rover')
rover(False);rover(True)
r={'B':V['B'],'F':V['F'].translate((0,0,36)),'S':V['S'].translate((0,0,72))}
for i,(x,y) in enumerate(pins):r['W'+str(i)]=V['W'].translate((x,y,74))
for s in signs:r['Link'+str(s+1)]=V['L'].translate((s*35.5,s*36.25,36))
assembly(r,'Stack')
r={'Head':V['T']};camera(r,-12,0);assembly(r,'Pan-head')
p={k:align(v) for k,v in V.items()}
p['H']=align(V['H'].rotate((0,0,0),(1,0,0),180))
p['R']=align(V['R'].rotate((0,0,0),(1,0,0),180))
for key in ('J','L'):p[key]=align(V[key].rotate((0,0,0),(1,0,0),90))
def stl_mesh(k):
 o=p[k]
 assert o.isValid() and len(o.Solids())==1
 file=stl/(k+'-'+names[k]+'.stl')
 o.exportStl(str(file),tolerance=.012,angularTolerance=.08,relative=False,parallel=False)
 dt=[('normal','<f4',3),('pos','<f4',(3,3)),('attr','<u2')]
 arr=np.fromfile(str(file),dtype=dt,offset=84)
 tri=arr['pos'].astype(float)
 tri-=tri.min(axis=(0,1))
 tri[np.abs(tri)<1.e-5]=0
 arr['pos']=tri
 with open(file,'r+b') as dst:dst.seek(84);dst.write(arr.tobytes())
 verts,indices=np.unique(arr['pos'].reshape(-1,3),axis=0,return_inverse=True)
 faces=indices.reshape(-1,3)
 vol=(np.cross(tri[:,0],tri[:,1])*tri[:,2]).sum()/6.
 assert abs(vol/o.Volume()-1)<.001 and abs(verts[:,2].min())<.0001,(k,vol,o.Volume(),verts[:,2].min())
 print(k,round(vol/1000,2),round(vol,3),len(faces))
 return verts,faces
meshes={k:stl_mesh(k) for k in p}
w=mf.get_wrapper()
def buildplate(kind,stem,bed,layout):
 file=plates/(stem+'.3mf')
 mdl=w.CreateModel();mdl.SetUnit(mf.ModelUnit.MilliMeter)
 objs={};packed=[];names=[]
 for k,x,y in layout:
  if k not in objs:
   ob=mdl.AddMeshObject();ob.SetName(k);ob.SetPartNumber(k)
   vs,fs=meshes[k]
   ob.SetGeometry([mf.Position(tuple(z)) for z in vs.tolist()],[mf.Triangle(tuple(z)) for z in fs.tolist()])
   assert ob.IsManifoldAndOriented() and ob.IsValid(),k
   objs[k]=ob
  piece=p[k].translate((x,y,0))
  bb=piece.BoundingBox()
  assert bb.xmin>=7.5 and bb.ymin>=7.5 and bb.xmax<=bed[0]-7.5 and bb.ymax<=bed[1]-7.5,(k,stem,bb.xmax,bb.ymax)
  for old in packed:
   assert piece.distance(old)>4.9,(k,stem,piece.distance(old))
  names.append(k);packed.append(piece)
  mdl.AddBuildItem(objs[k],w.GetTranslationTransform(x,y,0))
 mdl.QueryWriter('3mf').WriteToFile(str(file))
 # Read back the deliverable using the 3MF Consortium's library
 q=w.CreateModel();rr=q.QueryReader('3mf');rr.ReadFromFile(str(file))
 assert q.GetUnit()==mf.ModelUnit.MilliMeter
 items=q.GetBuildItems();nr=0
 while items.MoveNext():
  it=items.GetCurrent();cur=it.GetObjectResource();obj=q.GetMeshObjectByID(cur.GetResourceID())
  k,x,y=layout[nr]
  assert obj.IsValid() and obj.IsManifoldAndOriented() and obj.GetName()==k
  assert obj.GetTriangleCount()==len(meshes[k][1])
  assert np.allclose(it.GetObjectTransform().Fields[3][:],[x,y,0])
  nr+=1
 assert nr==len(layout)
 print('Verified plate:',stem,names,flush=True)
bed=(256,256)

buildplate(None,'01-Drive-and-controller',bed,[('A',56,40),('B',56,122),('M',57,205),('R',210,90),('R',227,90)])
buildplate(None,'02-Sonar-and-grid',bed,[('C',56,40),('D',56,122),('G',56,206),('G',78,206),('H',104,206)])
buildplate(None,'03-Servo-and-supply',bed,[('E',56,40),('F',56,122)]+[('L',56+i*16,201) for i in range(4)]+[('W',125+i*16,209) for i in range(4)])
buildplate(None,'04-Panels-and-head',bed,[('P',56,29),('S',56,112),('T',44,196),('U',132,196)])
buildplate(None,'Test-interfaces',bed,[('N',60,120),('N',90,120),('Q',135,120),('W',190,124),('L',63,82),('J',92,71),('G',122,161),('G',148,161)])
buildplate(None,'Test-motor',bed,[('K',110,75),('M',58,157)])
# Project-first builds contain copies of normal parts, no extra production pieces.
buildplate(None,'Project-first-Servo-lab',bed,[('F',12,14),('E',12,93),('S',12,172),('T',164,24),('U',163,55),('G',172,78),('G',195,78)]+[('L',170+i*17,110) for i in range(4)]+[('W',169+i*17,153) for i in range(4)])
# Turn M in the plate plane without changing its shape.
p['M']=align(p['M'].rotate((0,0,0),(0,0,1),90))
v,t=meshes['M'];meshes['M']=(np.array([v[:,1].max()-v[:,1],v[:,0],v[:,2]]).T.copy(),t)
buildplate(None,'Project-first-Rover',bed,[('A',14,14),('B',14,93),('C',14,172),('R',176,27),('R',198,27),('H',172,106),('M',225,53),('G',169,155),('G',193,155)])
