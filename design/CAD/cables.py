"""Representative breadboards, perfboards, jumper ribbons and USB lead. Units in mm."""
import bpy, math
from math import sin,cos,pi
from mathutils import Vector
from kitgeom import *

WARM='f5f6ec'
WHITE='e8ebe5'
MID='ccd5d1'
SIDES='9cabaf'
WELL='546060'
DEEP='28353b'
RED='d63743'
BLUE='245bbf'
INK='3e555e'
COPPER='e5af59'
PCB='046247'
BLACK='172127'
BLACK2='27333b'
STEEL='bbc5ca'
WIRES=['58311f','e82c37','fa8030','f6ce22','0daa75','1674d7','854fc7','969eaa','eceee5','13202c']

_mat=mat
def b(x,y,z,w,d,h,col,r=.0):return box('Detail',(x,y,z),(w,d,h),col,r)
def t(x,y,z,string,size,color):return txt(string,(x,y,z),size,color)

class Surf:
    def __init__(self):
        self.v=[]; self.f=[]; self.m=[]; self.cs=[]
    def loop(self,coords):
        i=len(self.v);self.v.extend(coords);return list(range(i,len(self.v)))
    def face(self,ring,c):
        if c not in self.cs:self.cs.append(c)
        self.f.append(ring);self.m.append(self.cs.index(c))
    def bridge(self,out,inn,c):
        for i in range(len(inn)):
            self.face((out[i-1],out[i],inn[i],inn[i-1]),c)
    def finish(self,name):
        me=bpy.data.meshes.new(name)
        me.from_pydata(self.v,[],self.f)
        o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
        for co in self.cs:me.materials.append(_mat(co))
        me.polygons.foreach_set('material_index',self.m)
        me.update()
        return o
def _rect(s,x,y,z,w,d):
    return s.loop([(x+a*w/2,y+v*d/2,z) for a,v in ((-1,-1),(1,-1),(1,1),(-1,1))])
def _circle(s,x,y,z,r,n):
    return s.loop([(x+r*cos((k/n-.375)*2*pi),y+r*sin((k/n-.375)*2*pi),z) for k in range(n)])

def bread():
    s=Surf()
    # The white moulded banks have tapered wells under the cap.
    def well(x,y):
        out=_rect(s,x,y,8.96,2.54,2.54)
        a=_rect(s,x,y,8.96,1.53,1.53)
        v=_rect(s,x,y,8.5,.94,.94)
        z=_rect(s,x,y,8.0,.94,.94)
        s.bridge(out,a,WARM);s.bridge(a,v,SIDES);s.bridge(v,z,WELL);s.face(z,DEEP)
    def band(x,y,w,d):
        a=_rect(s,x,y,8.96,w,d)
        g=_rect(s,x,y,7.99,w,d)
        s.bridge(g,a,WHITE);s.face(a,WARM)
    b(0,0,3.1,83,55,6.2,WHITE,.4)
    b(0,0,6.22,82.6,54.5,.10,SIDES,.03)
    b(0,0,6.4,82.5,2.93,.28,MID,.08)
    for k in (-1,1):
        center=9.4*k
        b(0,center,7.13,83,15.78,1.9,WHITE,.32)
        y=k*8.89
        for j in range(5):
            for i in range(30):well((i-14.5)*2.54,y+(j-2)*2.54)
        band(0,k*16.2,76.2,1.92)
        band(0,k*2.03,76.2,1.02)
        for side in [-1,1]:
            band(side*39.62,k*9.34,3.04,15.64)
            for r in range(5):
                t(side*39.5,y+(r-2)*2.54,8.976,'ABCDE'[(r)] if k==-1 else 'FGHIJ'[r],1.32,INK)
        for i in (1,5,10,15,20,25,30):
            t((i-15.5)*2.54,k*16.24,8.98,str(i),1.42,INK)
        b(0,22.5*k,7.1,83,9.83,1.91,WHITE,.33)
        for row,col in [(-1,BLUE),(1,RED)]:
            yr=22.4*k+row*1.27
            for ig in range(5):
                for j in range(5):
                    well((ig*6+j-14)*2.54,yr)
                if ig!=4:band((ig*6-9)*2.54,yr,2.54,2.54)
            band(0,22.4*k+row*3.56,82.28,2.04)
            b(0,22.4*k+row*3.53,8.98,73.7,.38,.04,col,.01)
            for sd in (-1,1):
                band(sd*38.99,yr,4.32,2.54)
                b(sd*39,yr,8.98,1.7,.26,.04,col)
                if row==1:b(sd*39,yr,8.98,.26,1.7,.04,col)
    # Moulded key slots visible at edge.
    for xx in [-27,27]:
        for k in (-1,1):
            b(xx,k*27.32,4.66,2.83,.31,2.43,SIDES,.10)
    s.finish('400 sockets')

def perf():
    # True plated through-holes on a 2.54 mm pitch.
    s=Surf()
    nx=26;ny=18;P=2.54
    for i in range(nx):
        for j in range(ny):
            x,y=(i-12.5)*P,(j-8.5)*P
            x0=-35 if i==0 else x-P/2
            x1=35 if i==nx-1 else x+P/2
            y0=-25 if j==0 else y-P/2
            y1=25 if j==ny-1 else y+P/2
            ck=i in (0,nx-1) and j in (0,ny-1)
            if ck:
                x=math.copysign(32.6,x);y=math.copysign(22.35,y)
            p=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
            verts=[(p[k][0]*(1-u/3)+p[(k+1)%4][0]*u/3,p[k][1]*(1-u/3)+p[(k+1)%4][1]*u/3) for k in range(4) for u in range(3)]
            top=s.loop([(u,v,1.66) for u,v in verts]);bot=s.loop([(u,v,.04) for u,v in verts])
            rings=[top]
            for z,r in [(1.66,.98),(1.7,.98),(1.7,.47),(0,.47),(0,.98),(.04,.98)]:
                r=(1.84 if r>.8 else 1.45) if ck else r
                rings.append(_circle(s,x,y,z,r,12))
            rings.append(bot)
            for n,col in enumerate([PCB,COPPER,COPPER,'865323',COPPER,COPPER,PCB]):
                s.bridge(rings[n],rings[n+1],col)
            for k,flag in enumerate([j==0,i==nx-1,j==ny-1,i==0]):
                if flag:
                    for v in range(3*k,3*k+3):
                        u=(v+1)%12
                        s.face((bot[v],bot[u],top[u],top[v]),'37634b')
    s.finish('26 by 18 plated through matrix')
    for k in (-1,1):
        b(0,k*23.85,1.68,59.8,.14,.02,WHITE)
        for i in range(2,24,2):
            t((i-12.5)*P,23.28*k,1.692,str(i+1),1.05,WHITE)
        for j in range(1,17):
            t(k*33.7,(j-8.5)*P,1.692,chr(65+j),1.30,WHITE)
def jump(kind):
    # Two contiguous 20-way strips. Dupont ends are spread to 2.54 mm centres.
    steel=mat(STEEL,.30,.78)
    def end(y,z,male):
        tip=-49.
        d=5.85 if male else 0.
        x=tip+d
        box('Connector shell',(x+6.25,y,z),(12.5,2.45,2.45),BLACK,.16)
        box('Contact window',(x+7.6,y,z+1.206),(3.27,1.16,.06),DEEP)
        box('Contact retention',(x+7.5,y,z+1.25),(1.96,.66,.055),steel)
        if male:
            box('Male contact',(x-d*.5,y,z),(d+.25,.62,.62),steel,.095)
        else:
            box('Female socket',(x-.015,y,z),(.040,1.11,1.11),'05070a')
            box('Socket keyway',(x+2.52,y,z+1.216),(1.56,.88,.04),BLACK2)
        return x+12.45
    for row in [0,1]:
        r=7.2-3.05*row; turn=41.10+1.4*row
        for i in range(20):
            color=WIRES[i%10]
            y=(i-9.5)*2.54;mid=(i-9.5)*1.52
            sticks=[end(y,8.46-r,kind in ('P17a','P17b')),end(y,8.46+r,kind=='P17a')]
            def lead(start,sgn):
                z=8.46+sgn*r
                pts=[(start-.22,y,z),(start+1.,y,z)]
                for k in range(1,9):
                    t=k/8;u=t*t*(3-2*t)
                    pts.append((start+1.+t*(-start-5),y+(mid-y)*u,z))
                return pts
            pts=lead(sticks[0],-1)
            pts.extend([(turn+r*sin(pi*k/16),mid,8.46-r*cos(pi*k/16)) for k in range(17)])
            pts.extend(lead(sticks[1],1)[::-1])
            wire('Jumper %02d'%(i+1+row*20),pts,.675,color)
    # Slim reusable paper band at the tie point.
    for z in [.32,16.6]:box('Paper strap',(13,0,z),(7,31.32,.38),'d4b88c',.1)
    for y in [-15.52,15.52]:box('Paper strap',(13,y,8.46),(7,.28,16.28),'cfac76',.1)
    txt({'P17a':'M – M','P17b':'M – F','P17c':'F – F'}[kind],(13,0,16.83),3.2,'443427',pi/2)
    
def usb():
    # Continuous rolled USB data lead, presented with both ends facing out.
    metal=mat(STEEL,.25,.83)
    dx=12.70
    core=mat('222b31',.63,.02)
    def pad(x,y,z,w,d,h,col,r=.0):
        return box('Connector',(x+dx if x<0 else x-dx if x>0 else 0,y,z),(w,d,h),col,r)
    def semic(x,y,r,a1,a2,z1,z2):
        return [(x+r*cos(a1+(a2-a1)*i/20),y+r*sin(a1+(a2-a1)*i/20),z1+(z2-z1)*i/20) for i in range(21)]
    # Coiled cord, spread at the two exit points.
    r=21.35;w=21.40
    pts=[(-8+dx,-5.6,3.6),(12,-5.6,2.4)]
    pts+=semic(w,(r-5.6)*.5,(r+5.6)*.5,-pi*.5,pi*.5,1.48,1.48)
    for i in range(7):
        z=1.48+1.50*i
        if i%2==0:
            pts+=semic(-w,0,r,pi*.5,pi*1.5,z+.34,z+1.5)
        else:
            pts+=semic(w,0,r,-pi*.5,pi*.5,z+.34,z+1.5)
    pts+=semic(-w,-(r-5.6)*.5,(r+5.6)*.5,-pi*.5,-pi*1.5,11.98,10.86)[1:]
    pts+=[(15-dx,5.6,10.86)]
    wire('Cable jacket',pts,1.45,BLACK2)
    for x,y,z,d in [(-11+dx,-5.6,3.6,1),(18-dx,5.6,10.86,-1)]:
        cyl('Strain relief',(x,y,z),2.06,8.1,core,'x',.19,20)
        for i in range(5):
            cyl('Grip',(x+(i-2)*1.27,y,z),2.18,.56,BLACK2,'x',.12,20)
    pad(-23.2,-5.6,3.6,17.6,14.9,7.2,core,.96)
    pad(-37.97,-5.6,3.6,12.05,12,4.5,metal,.19)
    pad(-43.99,-5.6,3.6,.05,11.48,4.06,DEEP)
    pad(-44,-5.6,2.63,.06,10.45,1.59,'2765b2',.018)
    for y in [-8.48,-2.72]:
        pad(-38.3,y,5.857,2.63,1.82,.035,DEEP)
    for i in range(3):
        pad(-17.1-i*1.45,-5.6,7.20,.42,10.8,.12,BLACK2,.06)
    t(-25.7+dx,-5.6,7.24,'USB',3.27,SIDES)
    pad(28.3,5.6,10.86,14.4,10.55,6.17,core,1.22)
    pad(39.65,5.6,10.86,8.40,8.57,2.59,metal,.96)
    pad(43.79,5.6,10.86,.18,6.84,1.65,DEEP,.06)
    pad(43.89,5.6,10.86,.1,6.25,.52,MID,.02)
    # Tie gathers the far side of the coil, allowing both plugs to remain visible.
    for y in (-22.98,-19.72):
        pad(0,y,6.73,6.3,.35,13.43,'987a5b',.1)
    for z in (.17,13.34):
        pad(0,-21.35,z,6.3,3.6,.30,'bc976e',.11)

def build(key):
    if key=='P15':bread()
    elif key=='P16':perf()
    elif key.startswith('P17'):jump(key)
    elif key=='P19':usb()
    else:raise ValueError(key)
