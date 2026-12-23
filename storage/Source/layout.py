"""Buildica simultaneous pack. Store packed envelopes in world coordinates, mm.
Locations are XY centres, bottom Z. Positive Y away from the front wordmark.
Only the module B stack and A centre stack use layered protection allowances.
"""
from pathlib import Path
import csv, json
root=Path(__file__).resolve().parents[1]
origin={'A':(-71.5,71.25,3),'B':(-71.5,0,3),'C':(-71.5,-71.25,3),'D':(71.5,-71.25,3),'E':(71.5,0,3),'F':(71.5,71.25,3)}
items=[]
def place(zone,part,x,y,z,w,d,h,rot='',note=''):
 X,Y,Z=origin.get(zone,(0,0,45.2))
 items.append([zone,part,x+X,y+Y,z+Z,w,d,h,rot,note])
def upper(zone,part,x,y,w,d,h,rot='',note='',z=0):
 place(zone,part,x,y,z,w,d,h,rot,note)
# A. P20 is the original dimension-critical pocket. No cells.
place('A','P20',0,0,4.4,64,60,19,'180','Switch at left. Keep both tips insulated.')
place('A','P02',8,4,23.5,33,33,14,'','Covered screen up in padded sleeve. Keep switch and leads clear.')
place('A','P13',-57.5,0,4.8,21,37,31,'90','Upright')
for y in [-13.5,13.5]:place('A','P39',57.5,y,4.8,19,25,28,'','Shaft upright')
# B. Include thin packaging in each envelope.
for i in range(2):
 place('B','P16',-16.5,0,2+2*i,73,53,2)
 place('B','P15',-16.5,0,6+9.25*i,85,57,9.25)
 place('B','P01',-16.5,(i-.5)*30,24.5,57,29.5,14.0,'','Individually shield fitted pins')
place('B','P14',43,-11,2,30,43,33,'90','Stick upright')
place('B','P06',43,21.8,2,30,22,14)
# Upper left, one intact bundle and three other packets
upper('UL back','Jumpers',-74.1,53.5,126,104,23,'','P17a + b + c, 40 wires each. One U. Guard at left.')
for x in [-119,-67]:upper('UL front','P19',x,-55.6,50.6,96,20,'90','One coiled USB lead')
upper('UL front','P22',-22.4,-54,36,74,22,'90','Disconnected switch, fuse and leads')
# Upper right front, 14 individual modules
for part,x,y,w,d,h,r in [
 ('P09',30,-89.5,50,31,17,''),('P21',81,-89,49,28,16,''),('P33',125,-89,35,21,16,''),
 ('P11',14.7,-26.8,20,48,15,''),('P10',35.7,-27,20,39,11,''),('P35',55.7,-27,18,45,12,''),
 ('P35',74.7,-27,18,45,12,''),('P08',104,-40,30,21,7,'90'),('P34',104,-17,30,20,10,'90'),
 ('P12',136.4,-32,14.8,56,7,'90')]:
 upper('UR front',part,x,y,w,d,h,r)
for x in [20,51,82,113]:upper('UR front','P36',x,-62.9,30,18.4,13)
# Upper right back. Pack T on the pierced face, U on M.
for key,x,y,w,d,h,z,rot in [
 ('M',73.5,9.3,140,11,3.2,0,''),('U',73.5,9.3,82,9,2,3.2,''),
 ('T',42,34.5,74,34,22,0,'X90'),('R',36,59.5,60.4,10,11.4,0,'Z90X180'),
 ('R',36,72,60.4,10,11.4,0,'Z90X180'),('H',24,90,36,14,19.5,0,'X180'),
 ('G',51,89,13.2,8.4,22,0,''),('G',68,89,13.2,8.4,22,0,'')]:
 upper('UR back',key,x,y,w,d,h,rot,z=z)
upper('UR back','P27',112.5,53,63,72,8,'','Two rows of ten, lead length included')
upper('UR back','Links',111,98,54,14,11,'','4 L and 4 W, separated in packet')
if __name__=='__main__':
 with (root/'Checks'/'Positions.csv').open('w',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(['Zone','Model','X centre','Y centre','Z base','Width','Depth','Height','Rotation','Note'])
  for row in items:w.writerow([round(v,3) if type(v)==float else v for v in row])
