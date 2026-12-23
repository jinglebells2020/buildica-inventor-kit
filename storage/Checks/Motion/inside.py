"""Extra packing view, Buildica bins C D E. Call inside(render_module) after creating bins and setting that module's cache."""
from math import pi,sin,cos,dist
def motorwire(top):
 # Unrotated bin-local path, one conductor. Mirror the entire path for the second motor.
 sy=1 if top else -1
 y=11.8+6.4*sy
 points=[(22.7,y,13)]
 for i in range(1,13):
  a=(pi/2)*i/12
  points.append((22.7+3.7*sin(a),y,16.7-3.7*cos(a)))
 z=30.8 if top else 27
 points.append((26.4,y,z-4.0))
 for i in range(1,13):
  a=(pi/2)*i/12
  points.append((22.4+4*cos(a),y,z-4+4*sin(a)))
 for i in range(1,11):
  u=i/10
  points.append((22.4-18*u,y+(16.2+12.2*sy-y)*(.5-.5*cos(pi*u)),z))
 for i in range(61):
  a=2*pi*i/60
  points.append((-12.2*sin(a),16.2+12.2*sy*cos(a),z+2.2*i/60))
 points.extend([(-14,16.2+12.2*sy,z+2.2),(-17,16.2+12.2*sy,z+2.2)])
 return points
def servo_wire(i):
 off=i*1.38
 path=[(31.95,off,5)]
 for q in range(1,19):
  u=q/18
  path.append((31.95+(48.5-31.95)*u,off-5.21*(.5-.5*cos(pi*min(1,u*1.42))),5))
 # Two and a half broad loops, laid next to one another.
 side=10.1
 r=9.3
 per=2*pi*r+2*side
 def pt(x,z,d):
  path.append((x,off-5.21+10.42*d/(2.5*per),z))
 for j in range(5):
  s=1 if j%2==0 else -1
  cz=14.3 if s==1 else 24.4
  for u in range(1,19):
   a=pi*u/36
   pt(48.5+s*r*sin(a),cz-s*r*cos(a),j*per/2+a*r)
  pt(48.5+s*r,cz+s*side,j*per/2+pi*r/2+side)
  for u in range(1,19):
   a=pi*u/36
   pt(48.5+s*r*cos(a),cz+s*side+s*r*sin(a),j*per/2+pi*r/2+side+a*r)
 for u in range(1,19):
  a=pi*u/36
  path.append((48.5-5.4*sin(a),off+5.21,28.3+5.4*cos(a)))
 path.append((43.1,off+3.15,23.4))
 return path
def inside(r):
 # C
 for s in [-1,1]:
  r.addpart('P04',-71.5-32*s,-71.25+11.8*s,16,-s*pi/2)
  r.addpart('P26',-71.5+54*s,-71.25,5)
  for top,col in [(False,'272728'),(True,'D22C19')]:
   path=[(-71.5+s*x,-71.25+s*y,3+z) for x,y,z in motorwire(top)]
   r.wire('P37 • fitted lead',path[:-1],.73,col)
   r.wire('P37 • insulated tip',path[-2:],.85,'4F4E49')
 # D
 for s in [-1,1]:
  r.addpart('P05',71.5+33.5*s,-71.25,18,(0,pi/2,0))
 # E
 r.addpart('P24',71.5-32.5,0,5)
 for y0 in [-23.25,-7.75,7.75,23.25]:
  before=set(r.b.context.scene.objects)
  r.motion.servo_body()
  r.movegroup(before,(92,y0,5),(0,0,0))
  for i,col in [(-1,'642C23'),(0,'DD2726'),(1,'F48413')]:
   r.wire('P03 • folded servo lead',[(71.5+x,y0+y,3+z) for x,y,z in servo_wire(i)],.54,col)
  r.box('P03 • terminal',(71.5+43.1,y0+3.15,3+17.4),(4.1,7.55,12),'272728',.22)
  for i in (-1,0,1):
   r.box('P03 • contact',(71.5+43.1,y0+3.15+i*2.54,3+11.4),(1.1,1.1,.07),'D6A34F',.04)
if __name__=='__main__':
 for v in (servo_wire(0),motorwire(False),motorwire(True)):
  print('Wire length',sum(dist(a,b) for a,b in zip(v,v[1:])))
