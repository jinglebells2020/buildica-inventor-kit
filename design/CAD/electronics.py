"""Representative loose through-hole components. 1 unit = 1 mm.
Color selections, package variants and resistor bands are illustrative only.
"""
import bpy
from math import sin, cos, pi, sqrt, atan2
import kitgeom as K
SILVER='c2cbd2'; SOLDER='909ba8'; DARK='232834'; INK='131923'; IMPRINT='c4cbd1'; PLATE='dee3e4'
def mesh(name,points,faces,color):
    data=bpy.data.meshes.new(name);data.from_pydata(points,[],faces);data.update()
    obj=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    data.materials.append(paint(color))
    return obj
def spin(name,p,profile,col,axis='x',N=28):
    v=[]; f=[]; i,j,k={'x':(1,2,0),'y':(2,0,1),'z':(0,1,2)}[axis]
    for a,r in profile:
        for q in range(N):
            t=2*pi*q/N;x=list(p);x[i]+=r*cos(t);x[j]+=r*sin(t);x[k]+=a;v.append(x)
    for l in range(len(profile)-1):
        for q in range(N):
            a=l*N+q;b=l*N+(q+1)%N
            f.append((a,b,b+N,a+N))
    f.extend([tuple(reversed(range(N))),tuple(range(len(v)-N,len(v)))])
    ob=mesh(name,v,f,col)
    for poly in ob.data.polygons:
        poly.use_smooth=(poly.index<len(f)-2)
    return ob
def tube(name,p,axis,a,b,r,col,n=16):
    return spin(name,p,[(a,r),(b,r)],col,axis,n)
def through(name,x,y,zt,length=.8,d=.23):
    tube(name,(x,0,zt),'y',y,y+length,d,SILVER)
def column(name,x,y,z,r,h,c):
    return spin(name,(x,y,z),[(0,.93*r),(.08*h,r),(.9*h,r),(h,.92*r)],c,'z',24)
def tint(c,s):
    return ''.join('%02x'%min(255,int(int(c[i:i+2],16)*s)) for i in (0,2,4))
def led():
    for j,c in enumerate(('e92232','ff8a11','f2d517','14ba78','2886fa')):
        x=(j-2)*6.55
        origin=(x,0,2.9)
        rings=[(-16.5+2.5*(1-cos(i*pi/16)),max(.025,2.5*sin(i*pi/16))) for i in range(9)]
        rings.extend([(-9.15,2.5),(-9.1,2.5),(-9.01,2.42)])
        spin('Tinted epoxy lens',origin,rings,c,'y',32)
        spin('LED shoulder',origin,[(-9.1,2.74),(-9.02,2.9),(-8.32,2.9),(-8.24,2.72)],tint(c,.84),'y',32)
        for sign in (-1,1):
            x1=x+1.27*sign
            terminal=16.5 if sign==1 else 15.1
            b('LED terminal',x1,(terminal-8.6)/2,2.9,.47,terminal+8.6,.47,SILVER,.05)
            b('Lead stop',x1,-5.4,2.9,.75,1.4,.51,SILVER,.07)
def resistance():
    palette={'k':'181923','b':'743826','r':'d13233','o':'f17617','y':'ffd923','g':'157549','v':'723da2'}
    for i,code in enumerate(('brkbb','rrkbb','yvkkb','bkkbb','bkkgb','bkkob','yvkrb','rrkob','brkbb')):
        y=(i-4)*4.25
        o=(0,y,1.253)
        tube('Axial lead',o,'x',-26,26,.24,SILVER,12)
        spin('Metal film body',o,[(-3.27,.44),(-3.2,.84),(-3,1.17),(-2.76,1.235),(-2.33,1.235),(-1.82,1.115),(1.82,1.115),(2.33,1.235),(2.76,1.235),(3,1.17),(3.2,.84),(3.27,.44)],'499ec6','x',24)
        for j,(x,r) in enumerate(zip((-2.535,-1.52,-.56,.41,2.54),(1.24,1.12,1.12,1.12,1.24))):
            tube('Illustrative 1% color band',o,'x',x-.185,x+.185,r+.013,palette[code[j]],24)
    for x in (-21,21):
        b('Paper tape',x,0,.97,5.8,38,.15,'cfb382',.06)
        b('Paper tape',x,0,1.56,5.8,38,.14,'efdaab',.06)
        for j in range(9):
            b('Crease',x,(j-4)*4.25,1.65,5.81,.47,.09,'e0c99c',.04)
def ceramic():
    for j,c in enumerate(('c86423','ee8a20','e4a123','d85a23','e4851c')):
        x=(j-2)*7.4;y=-9.5
        for sign in (-1,1):
            through('Disc lead',x+1.27*sign,y+2,1.8+.25*sign,length=20.5)
            spin('Ceramic neck',(x+1.27*sign,y+2,1.8+.25*sign),[(-1,1.53),(.4,1.26),(1.2,.90),(2,.54),(2.25,.38)],c,'y')
        spin('Dipped ceramic disc',(x,y,1.8),[(-1.8,.43),(-1.68,2),(-1.45,2.84),(-.9,3.36),(0,3.5),(.9,3.36),(1.45,2.84),(1.70,2),(1.8,.43)],c,'z',32)
        b('Identification bar',x,y-.11,3.605,2.16,.19,.04,'873b20',.01)
        for n in (-1,0,1):
            b('Series mark',x+n*.61,y+.62,3.61,.29,.43,.03,'873b20',.01)
def button():
    for x in [-5.1,5.1]:
        for y in [-5,5]:
            b('Tactile switch shell',x,y,4.95,6,6,3.0,INK,.23)
            b('Retaining plate',x,y,6.55,5.93,5.93,.32,SILVER,.15)
            column('Plunger collar',x,y,6.67,1.93,.24,SOLDER)
            column('Switch plunger',x,y,6.81,1.68,1.64,DARK)
            for a in (-1,1):
                for d in (-1,1):
                    px=x+2.25*a;py=y+2.25*d
                    column('Rivet',px,py,6.68,.45,.29,INK)
                    b('Terminal foot',x+3.29*a,py,1.8,.33,.7,3.6,SILVER,.07)
                    b('Terminal elbow',x+2.90*a,py,3.55,1.10,.7,.45,SILVER,.11)
                    b('Terminal bend',x+3.35*a,py,1.74,.61,.72,.72,SILVER,.11)

def paint(c):
    if c in (SILVER,SOLDER,PLATE):
        return K.mat(c,.31,.62)
    if c in ('e92232','ff8a11','f2d517','14ba78','2886fa'):
        return K.mat(c,.18,.07)
    return K.mat(c,.39)
def b(name,x,y,z,w,d,h,col,bevel=0):
    return K.box(name,(x,y,z),(w,d,h),paint(col),bevel)
def heat_tab(x,y):
    points=[];faces=[]
    X,Y=5.02,3.24
    # intersection of a rectangular package outline with radial lines
    angles=sorted({round(2*pi*n/36,6) for n in range(36)} | {round(atan2(J*Y,I*X)%(2*pi),6) for I in (-1,1) for J in (-1,1)})
    N=len(angles)
    for z,t in [(0,0),(.045,1),(1.18,1),(1.23,0),(1.23,2),(1.16,3),(.07,3),(0,2)]:
        for a in angles:
            w=cos(a);d=sin(a)
            r=min(X/max(1e-6,abs(w)),Y/max(1e-6,abs(d)))
            l=[r-.05,r,1.88,1.80][t]
            points.append((x+l*w,y+l*d,z))
    for i in range(8):
        j=(i+1)%8
        for m in range(N):
            n=(m+1)%N
            faces.append((i*N+m,i*N+n,j*N+n,j*N+m))
    mesh('TO-220 heat tab',points,faces,SILVER)
def mosfet():
    for x in (-6.26,6.26):
        heat_tab(x,-11.26)
        b('Heat spreader',x,-4.8,.56,9.94,8.23,1.12,SILVER,.08)
        b('Epoxy case TO-220',x,-3.59,2.35,10.1,10.25,4.3,DARK,.24)
        b('Shoulder',x,-3.40,1.39,10.18,10.29,.32,INK,.07)
        column('Locator',x-3.41,-6.95,4.49,.48,.02,'171d24')
        K.txt('FET',(x,-3.54,4.518),2.05,'9ba3a7')
        b('Mark',x,-5.08,4.521,3.90,.19,.03,'7b858c',0)
        for u in [-2.54,0,2.54]:
            b('DIP lead',x+u,7.60,1.84,.85,13.8,.52,SILVER,.07)
            b('Lead shoulder',x+u,2.96,1.84,1.30,3.5,.56,SILVER,.07)
def transistor():
    for x in [-9.45,-3.15,3.15,9.45]:
        # TO-92 circular cross-section with a moulded flat
        contour=[]
        for n in range(24):
            a=.58+(pi-1.16-2*pi)*n/23
            contour.append((2.4*cos(a),2.3895+2.4*sin(a)))
        points=[(x+d,y,z) for y in (-10.5,-5.44) for d,z in contour]
        N=len(contour)
        faces=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)]
        obj=mesh('TO-92 moulding',points,faces,DARK)
        mod=obj.modifiers.new('Edges','BEVEL');mod.width=.11;mod.segments=2;mod.limit_method='ANGLE'
        obj.modifiers.new('Normals','WEIGHTED_NORMAL')
        K.txt('NPN',(x,-7.97,3.7245),1.14,'a0a3a5')
        for u in [-1.27,0,1.27]:
            b('Wire lead',x+u,2.35,2.31,.44,16.3,.39,SILVER,.047)
def diode():
    for j in range(4):
        y=(j-1.5)*4.4
        o=(0,y,1.37)
        tube('Axial terminal',o,'x',-26,26,.36,SILVER)
        spin('Rectifier moulding',o,[(-2.69,1.19),(-2.63,1.3),(-2.44,1.35),(2.44,1.35),(2.63,1.3),(2.69,1.19)],DARK)
        tube('Cathode band',o,'x',-2.36,-1.63,1.37,PLATE,28)
        for u in (-1,1):
            tube('Terminal collar',o,'x',2.56*u-.21,2.56*u+.21,.66,INK)
def can():
    for x,r,l,c in [(-8.98,2.9,10.62,'21314a'),(-1.2,3.45,11.97,'174f74'),(7.88,4.,12.9,'1a2737')]:
        z=r
        ya=-13.98875+(12.9-l)/2;yb=ya+l
        p=(x,ya,z)
        for s in (-1,1):
            through('Radial terminal',x+s*r*.39,yb-.39,z,length=14.01125-yb+.39-(1 if s==1 else 0),d=.263)
        tube('Vented end cap',p,'y',0,.56,.886*r,SILVER,32)
        b('Vent',x,ya-.01,z,r*1.45,.025,.13,SOLDER)
        b('Vent',x,ya-.01,z,.13,.025,r*1.45,SOLDER)
        tube('Rubber stopper',p,'y',l-.27,l,.92*r,INK,32)
        prof=[(.10,.84*r),(.15,.95*r),(.42,r),(l-2.4,r),(l-2.15,.97*r),(l-1.91,.912*r),(l-1.56,.912*r),(l-1.35,.98*r),(l-1.2,r),(l-.64,r),(l-.34,.95*r),(l-.21,.88*r)]
        spin('Electrolytic sleeve',p,prof,c,'y',40)
        q=7; v=[]; f=[]
        for idx,(u,R) in enumerate(prof):
            for a in range(q):
                t=.17+.65*a/(q-1)
                v.append((x+(R+.024)*sin(t),ya+u,z+(R+.024)*cos(t)))
            if idx:
                for j in range(q-1):
                    a=(idx-1)*q+j;f.append((a,a+1,a+1+q,a+q))
        mesh('Negative polarity strip',v,f,'e0e6e7')
        for h in [1.95,4.5,7.05]:
            m=b('Polarity',x+(r+.044)*sin(.495),ya+h,z+(r+.044)*cos(.495),r*.34,.31,.04,DARK)
            m.rotation_euler.y=.495
        K.txt('+',(x,ya+l*.5,z+.022),1.82,'e5eced')
def build(key):
    return {'P27':led,'P28':resistance,'P29':ceramic,'P30':button,'P31a':mosfet,'P31b':transistor,'P31c':diode,'P31d':can}[key]()
