"""Run python Check-F.py to inspect the nominal F packet layout.
Optional argument /path/to/Buildica adds CAD checks using CadQuery 2.7.
Dimensions in mm. F centre is (0,0), its underside is z0. Z increases up.
The kit electronics library depicts examples and assortments. The checks here
use individual part envelopes with counts, plus a body and lead model for P28.
"""
from pathlib import Path
from itertools import combinations
from collections import Counter
from math import hypot
import csv, sys
here=Path(__file__).resolve().parent
checks=[]
def box(x,y,z,w,d,h):return x-w/2,y-d/2,z,x+w/2,y+d/2,z+h
def dims(q):return tuple(v-u for u,v in zip(q,q[3:]))
def inside(a,b):return all(A>=B-1e-6 and X<=Y+1e-6 for A,B,X,Y in zip(a,b,a[3:],b[3:]))
def overlap(a,b):return all(min(X,Y)-max(A,B)>1e-6 for A,B,X,Y in zip(a,b,a[3:],b[3:]))
def separate(d):
 for a,b in combinations(d,2):assert not overlap(d[a],d[b]),(a,b,d[a],d[b])
# Pocket walls taken from cases.py. Nominal bare lid underside 11 mm
# above floor. The usable height has been reduced to 10 mm.
slots={}
for tray,z in [('L',2.),('S',17.)]:
 def pocket(i,x,y,w):slots[tray+str(i)]=box(x,y,z+1.4,w,18.,10.)
 pocket(1,0.,19.6,111.6)
 if tray=='L':
  pocket(2,0.,0.,111.6)
  for i,(x,w) in enumerate([(-37.6,36.4),(0.,35.6),(37.6,36.4)],3):pocket(i,x,-19.6,w)
 else:
  pocket(2,-32.8,0.,46.)
  pocket(3,23.8,0.,64.)
  for i,(x,w) in enumerate([(-42.25,27.1),(-13.95,26.3),(13.95,26.3),(42.25,27.1)],4):pocket(i,x,-19.6,w)
slots['Left']=box(-63.5,0,2,11,48.5,34)
slots['Right']=box(63.5,0,2,11,48.5,34)
slots['Top']=box(0,0,32,116,63,5)
separate(slots)
pkts={}; loc={}; rel={}; tally=Counter(); meta={}
def packet(name,slot,w,d,h,x=0,y=0,z=0):
 sx,sy,sz,*_=slots[slot]
 sw,sd,_=dims(slots[slot])
 q=box(sx+sw/2+x,sy+sd/2+y,sz+z,w,d,h)
 assert inside(q,slots[slot]),(slot,q,slots[slot])
 pkts[name]=q
 loc[name]=slot
 rel[name]=box(0,0,0,w,d,h)
def part(name,sku,x,y,z,w,d,h):
 # All part envelopes below are relative to their packet.
 q=box(x,y,z,w,d,h)
 assert inside(q,rel[name]),(name,q,rel[name])
 X,Y,Z=pkts[name][:3];W,D,H=dims(pkts[name])
 tally[sku]+=1
 k=sku+'-'+str(tally[sku])
 meta[k]=(name,sku,box(X+W/2+x,Y+D/2+y,Z+z,w,d,h))
packet('Headers','L1',106,15,6.3)
for i in range(2):part('Headers','P46',0,0,.18+3.18*i,101.6,11.6,2.6)
packet('Rectifiers','L1',54,17.4,3.3,-27.5,0,6.5)
for i in range(6):part('Rectifiers','P31c',0,(i-2.5)*2.85,.2,52,2.74,2.74)
packet('Signals','L1',54,13,3.3,27.5,0,6.5)
for i in range(4):part('Signals','P41',0,(i-1.5)*2.8,.25,51,2,2)
packet('DIP foam','L2',78,16,9.8,-16)
# Pins enter 5 mm of conductive IC foam by 3 mm. The foam is part of
# the same packed envelope. It is not counted as a hard volume.
for x,sku,w in [(-32,'P42',10),(-20,'P42',10),(-8,'P43',10),(8.,'P44',19.4),(29,'P23',19.2)]:
 part('DIP foam',sku,x,0,2.1,w,8.4,7.4)
packet('MOSFETs','L2',31,14,9.9,39.5)
for i in range(2):part('MOSFETs','P31a',0,0,.2+4.85*i,29.1,10.3,4.6)
for i in ['L3','L5']:
 packet('Slide '+i,i,29,16.6,8)
 part('Slide '+i,'P45',0,0,.55,24.1,15.1,6.6)
packet('Buttons','L4',34.,16.8,9.8)
for i in range(10):part('Buttons','P30',(i%5-2)*6.5,(i//5-.5)*8,.55,6.1,7.4,8.5)
packet('Resistors','S1',110,17.5,9.9)
# 56 resistors with intact 52 mm leads. Coaxial cylinders enclose a 6.6 mm
# axial body and its leads. The bounding rectangular boxes intentionally
# overlap in the thin lead regions. Check all circular sections instead.
res=[]
for ix,(x,dy,dz) in enumerate([(-27.5,-.8,0),(-15,.8,.75),(15,-.8,.75),(27.5,.8,0)]):
 for i in range(14):
  y=(i%5-2)*3.2+dy;z=(i//5)*2.95+dz+1.62
  res.append((x,y,z))
  part('Resistors','P28',x,y,z-1.26,52,2.52,2.52)
rr=[]
for (x,y,z),(a,b,c) in combinations(res,2):
 dx=abs(x-a)
 for lx,rx in [(52,.24),(6.6,1.26)]:
  for la,ra in [(52,.24),(6.6,1.26)]:
   if dx<(lx+la)/2:
    rr.append(hypot(y-b,z-c)-rx-ra)
assert min(rr)>0
checks.append('P28 radial clearance in the example stagger, minimum %.2f mm.'%min(rr))
packet('Logic passives','S2',31,16,7)
for i in (-1,1):
 part('Logic passives','P23-disc',0,i*3.8,.35,26.3,7.2,3.1)
 part('Logic passives','P23-resistor',0,i*2.7,3.9,23,2.4,2.4)
packet('Electrolytics','S3',61,17.45,9.4)
for i in range(4):part('Electrolytics','P31d',(i%2-.5)*30,(i//2-.5)*8.54,.5,28.1,8.1,8.1)
for name,slot,n,sku in [('NPN','S4',4,'P31b'),('PNP','S5',2,'P40')]:
 packet(name,slot,24,14,9.)
 for i in range(n):part(name,sku,0,(i%2-.5)*5.8,.35+4.3*(i//2),21.1,4.9,3.9)
packet('Standoffs','Left',8,39,31)
for i in range(10):part('Standoffs','P25',0,(i%2-.5)*18,.6+(i//2)*6,6.5,16.2,5.6)
packet('Screws and nuts','Right',8,43,31)
for i in range(12):
 # One mounted M3 nut on each 10 mm screw, inside a common envelope.
 part('Screws and nuts','P38a',0,(i%3-1)*13.7,1.+7.3*(i//3),6.5,12.3,6.5)
 tally['P38b']+=1
packet('Ceramics','Top',114,57,5.)
for i in range(30):part('Ceramics','P29',(i%15-7)*7.44,(i//15-.5)*27,.55,7.1,26.2,3.7)
separate(pkts)
separate({k:q for k,(_,sku,q) in meta.items() if sku!='P28'})
checks.extend(['%d packet envelopes checked in bin F. Pocket contents stay 1 mm or more below each case lid.'%len(pkts),
'Pockets S6 and S7 remain available.',
'The cases are centred. Top of the ceramic packet is 37 mm from the bottom of F, or 40 mm from the outside bottom of the standard tray.'])
def write(name,rows):
 with (here/name).open('w',newline='',encoding='utf-8') as f:
  wr=csv.writer(f)
  for row in rows:wr.writerow([round(x,4) if isinstance(x,float) else x for x in row])
axes=['X centre','Y centre','Z base','width X','depth Y','height Z']
def fields(q):return ((q[0]+q[3])/2,(q[1]+q[4])/2,q[2],*dims(q))
write('F-packets.csv',[['Location','Packet',*axes]]+[[loc[k],k,*fields(q)] for k,q in pkts.items()])
write('F-positions.csv',[['Location','Packet','Model','Sequence',*axes]]+[[loc[k],k,sku,i,*fields(q)] for i,(k,sku,q) in meta.items()])
if len(sys.argv)>1:
 kit=Path(sys.argv[1])
 import cadquery as cq
 def step(path):return cq.importers.importStep(str(path)).val()
 def envelope(q):return cq.Solid.makeBox(*dims(q),q[:3])
 with (kit/'Components/Manifest.csv').open(encoding='utf-8-sig') as f:
  expected={r['Model file']:int(r['Qty per kit']) for r in csv.DictReader(f)}
 for sku,n in tally.items():
  if sku in ['P23-disc','P23-resistor']:assert n==2
  else:assert n==expected[sku],sku
 folder=kit/'Small-parts/STEP'
 pod=step(kit/'Print/STEP/Parts/F-Supply.step')
 rigid=[pod]
 for k,z in [('Long',2.),('Small',17.)]:
  for partname in [k,'Lid']:
   rigid.append(step(folder/(partname+'.step')).translate((0,0,z)))
 for i,j in combinations(rigid,2):assert i.intersect(j).Volume()<1e-6
 for k,q in pkts.items():
  e=envelope(q)
  for i,body in enumerate(rigid):
   assert e.intersect(body).Volume()<1e-6,(k,i)
 checks.extend(['Checked the imported STEP for F, two cases, two lids and all listed packet envelopes. No intersecting volumes.',
 'Kit quantities checked against Components/Manifest.csv. P38a includes one mounted P38b each. P23 is one DIP, two discs and two resistors.'])
checks.extend(['Design allowances only. No physical trial or tolerance test. See F-guide.txt for assumptions.',
 'All CSV coordinates in mm relative to the centre of the underside of F. Add 3 mm to Z for the position in the standard shell.'])
print('\n'.join(checks))
if len(sys.argv)>1:(here/'F-checks.txt').write_text('\n'.join(checks)+'\n')
