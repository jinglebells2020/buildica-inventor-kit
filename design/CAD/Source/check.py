import sys,os,math,itertools
from pathlib import Path
import cadquery as cq
from tray import whole
root=Path(__file__).resolve().parents[2]
def load(n):return cq.importers.importStep(str(root/'Print/STEP'/(n+'.step'))).val()
def box(x,y,z,w,d,h):return cq.Solid.makeBox(w,d,h,(x-w/2,y-d/2,z))
def c(x,y,z,r,h,axis='z'):
 return cq.Solid.makeCylinder(r,h,(x,y,z),dict(x=(1,0,0),y=(0,1,0),z=(0,0,1))[axis])
def test(label,a,b):
 v=a.intersect(b).Volume()
 print(label,'overlap %.5f mm3'%v,flush=True)
 assert v<.0001
s=whole()
store=load('Storage')
test('R5 vs storage',s,store)
for z in [1,12,32]:
 d=s.distance(store.translate((0,0,z)))
 print('Lift',z,'Min gap',round(d,3),flush=True)
 assert d>.79
rv=load('Rover')
test('P15 breadboard edge rails',rv,box(0,35.25,2,83,55,9))
test('P20 holder',rv,box(0,105.75,4.4,64,60,19))
test('M3 bridge shaft',rv,c(41,99.75,17,1.5,10))
stack=load('Stack')
for a in [-1,1]:
 x=a*57.5
 y=105.75-21.95
 test('TT shaft',rv,c(x-20,y,13,2.7,40,'x'))
 test('TT nose',rv,c(x-10.35,y,13,11,20.7,'x'))
 test('TT housing',rv,box(x,y+13,2.6,20.7,28,20.8))
 test('TT can',rv,c(x,y+25.4,13,8.2,25.2,'y'))
 test('Tire',rv,c(a*85-13,y,13,32.5,26,'x'))
 for z in [9,27]:
  test('C-B joint',rv,c(35.5*a,-2,z,1.5,8,'y'))
 test('B-A joint',rv,c(35.5*a,68.5,27,1.5,8,'y'))
 for z in [27,45]:test('Side link',stack,c(35.5*a,a*33.25-4,z,1.5,8,'y'))
 for t in [-1,1]:
  x,y=65*a,29.25*t
  test('Deck bolt',stack,c(x,y,65.8,1.5,10))
  nut=cq.Workplane('XY',origin=(x,y,66.3)).polygon(6,5.5*2/3**.5).extrude(2.4).val()
  for dist in [0,4,9]:test('M3 nut insertion',stack,nut.translate((-a*dist,0,0)))
for part,y,z in [(rv,-70.5,0),(load('Pan-head'),-12,0)]:
 test('HC-SR04 PCB',part,box(0,y+7.2,z+10,45,1.6,20))
 for t in [-1,1]:
  test('Transducer',part,c(13*t,y-5,z+20,8,11.4,'y'))
  test('Guide axis',part,c(29*t,y,z+20,1.5,14,'y'))
for x,y in [(5.48,0)]+[(s*35.5,t*17.5) for s in [-1,1] for t in [-1,1]]:
 test('SG90 body',stack,box(x,y,58.6,23.1,12.3,22.2))
 for t in [-1,1]:test('SG90 ear bolt',stack,c(x+t*13.75,y,68.3,1,8))
e=load('Parts/E-Side-servo')
test('Side servo body',e,box(5.48,-30.95,11.85,23.1,22.2,12.3))
p=load('Parts/P-Control-panel')
for x in [-35.5,35.5]:
 test('Control shaft',p,c(x,0,-.1,3.5,6.6))
 test('SPDT travel',p,box(x,-20,-.1,7.2,3,5))
 for t in [-1,1]:
  test('SPDT ears',p,c(x+t*9.5,-20,-4,1,6))
print('PASS • representative component envelopes and selected fastener paths. No real-world testing.')
