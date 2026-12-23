"""Representative 1:1 electronics visuals, dimensions in mm. Verify stock before cutting.
P39/P45 local z=0 is the rear face of the mounting panel. P39 washer/nut
float at the front of a 2 mm panel. All other parts rest on z=0.
"""
from math import pi, cos, sin, atan2
import bpy
import kitgeom as K

steel='BBC4C9'; light='E4E6E5'; tin='9AA7B4'; shadow='66707D'
brass='DFA44E'; amber='F8C55F'; oxide='9D5A27'; gun='313844'
epoxy='242A31'; grey='373F47'; black='10161E'; white='DFE0D7'
def paint(c):
    if c in (steel,light,tin,shadow,brass,amber,gun):
        return K.mat(c,.27,.72)
    return K.mat(c,.42)
def obj(name,points,faces,c,edge=0):
    data=bpy.data.meshes.new(name)
    data.from_pydata(points,[],faces);data.update()
    ob=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(ob)
    data.materials.append(paint(c))
    if edge:
        m=ob.modifiers.new('Break edge','BEVEL')
        m.width=edge;m.segments=2;m.limit_method='ANGLE'
        ob.modifiers.new('Weighted edges','WEIGHTED_NORMAL')
    return ob
def b(name,x,y,z,w,d,h,c,bevel=0):
    return K.box(name,(x,y,z),(w,d,h),paint(c),bevel)
def cyl(name,x,y,z,r,depth,col,edge=.035,n=36):
    return K.cyl(name,(x,y,z),r,depth,paint(col),axis='z',bevel=edge,n=n)
def bridge(N,i,j):
    return [(i*N+m,i*N+(m+1)%N,j*N+(m+1)%N,j*N+m) for m in range(N)]
def loft(name,rings,c,edge=0,closed=False):
    n=len(rings[0]);l=len(rings)
    f=[]
    for i in range(l-1):f+=bridge(n,i,i+1)
    if closed:f+=bridge(n,l-1,0)
    else:f+=[tuple(reversed(range(n))),tuple(range((l-1)*n,l*n))]
    return obj(name,[v for ring in rings for v in ring],f,c,edge)
def extrude(name,outline,z0,z1,c,edge=0):
    return loft(name,[[(x,y,z) for x,y in outline] for z in (z0,z1)],c,edge)
def through(name,x,y,z0,z1,rad,wx,wy,c):
    # Shaped mixed-metal tabs with true through-holes
    angles=sorted([2*pi*n/24 for n in range(24)]+[atan2(j*wy,i*wx)%(2*pi) for i in(-1,1) for j in(-1,1)])
    rs=[]
    for z,inside in ((z0,False),(z1,False),(z1,True),(z0,True)):
        ring=[]
        for a in angles:
            dx,dy=cos(a),sin(a)
            r=rad if inside else min(wx/max(abs(dx),1e-6),wy/max(abs(dy),1e-6))
            ring.append((x+r*dx,y+r*dy,z))
        rs.append(ring)
    return loft(name,rs,c,.047,True)
def annular(name,z0,z1,ri,ro,c,hexagon=False):
    rs=[]
    N=48
    for z,inside in ((z0,False),(z1,False),(z1,True),(z0,True)):
        ring=[]
        for i in range(N):
            theta=2*pi*i/N
            r=ri if inside else ro/cos(theta%(pi/3)-pi/6) if hexagon else ro
            ring.append((r*cos(theta),r*sin(theta),z))
        rs.append(ring)
    return loft(name,rs,c,.07,True)
def pot():
    cyl('Pot can',0,0,-7.53,7.62,5.94,tin,.25,56)
    cyl('Rolled lip',0,0,-5.86,8,.82,steel,.16,56)
    cyl('Carbon track plate',0,0,-4.68,7.94,1.82,'A65225',.14,56)
    cyl('Front cover',0,0,-2.18,7.77,3.2,steel,.23,56)
    cyl('Rolled shoulder',0,0,-.75,7.52,.84,tin,.16,56)
    cyl('Collar',0,0,-.34,4.43,.68,light,.11,56)
    # Copper terminals and phenolic carrier
    b('Phenolic tab',0,-7.35,-4.68,13.65,4.12,1.82,'AD5429',.3)
    for x in (-5,0,5):
        b('Stamped lug',x,-9.65,-3.59,1.82,2.96,.48,steel,.08)
        through('Solder eye',x,-12.36,-3.835,-3.355,.84,1.25,1.64,steel)
        cyl('Terminal rivet',x,-8.39,-3.4,.80,.50,brass,.10)
        cyl('Rivet well',x,-8.39,-3.14,.35,.03,oxide,.005)
    for a in (.25,2.89,4.05,5.37):
        x=7.68*cos(a);y=7.68*sin(a)
        o=b('Folded crimp',x,y,-3.2,.52,1.92,5.24,tin,.105)
        o.rotation_euler.z=a
        o=b('Tab end',7.14*cos(a),7.14*sin(a),-.57,1.57,1.92,.44,steel,.067)
        o.rotation_euler.z=a
    K.txt('10K',(0,5.78,-.317),1.60,'394249')
    cyl('M7 threaded bush',0,0,3.25,3.29,6.50,tin,.10,48)
    # Thread envelope major diameter 7 mm
    coil=[]
    for i in range(359):
        t=i/36
        coil.append((3.372*cos(t*2*pi),3.372*sin(t*2*pi),.165+t*.616))
    K.wire('Thread',coil,.125,paint(steel))
    annular('Shim washer',2,2.4,3.56,5.50,steel)
    annular('M7 locknut',2.4,4.80,3.53,5,light,True)
    cyl('Retaining ring',0,0,6.48,3.24,.09,shadow,.03,48)
    cyl('Shaft',0,0,7.82,2.62,2.72,light,.09,48)
    # Split 6 mm shaft, 18 shallow splines
    for s in (-1,1):
        ring=[]
        for q in range(37):
            a=.09+(pi-.18)*q/36
            r=(2.76,3.0,3.0,2.76)[q%4]
            ring.append((s*r*cos(a),s*r*sin(a)))
        extrude('Knurled shaft',ring,8.51,15,steel,.066)
    cyl('Shaft split',0,0,9.21,2.20,.05,shadow,.01)
def switch():
    # 14 mm SPDT body with 19 mm between mounting hole centres
    b('Phenolic base',0,0,-5.46,13.84,6.25,1.15,'A9592A',.24)
    b('Contact carrier',0,0,-3.25,13.85,6.31,4.23,black,.32)
    for s in (-1,1):
        b('Stamped side',0,3.01*s,-2.68,14,.48,4.50,tin,.085)
        b('Sliding mask guide',0,2.63*s,-.32,14,1.24,.64,steel,.06)
        b('Slide end',5.72*s,0,-.32,2.56,4.14,.64,steel,.06)
        through('Mounting flange',9.5*s,0,-.64,0,1.2,2.50,3.25,steel)
        b('Return',6.76*s,0,-2.49,.42,5.78,4.01,tin,.09)
        for t in (-1,1):
            b('Clinched tab',4.87*t,3.04*s,-5.14,1.74,.4,1.68,steel,.11)
    b('Mask',0,0,-.88,12.92,4.42,.68,epoxy,.17)
    b('Lever',-2,0,1.97,3.2,3,5.90,epoxy,.16)
    for i in range(5):
        b('Grip ridge',-2+(i-2)*.585,0,4.91,.29,2.88,.18,grey,.065)
    for x in (-4,0,4):
        b('Switch pin',x,0,-7.9,.54,1.62,4.2,steel,.095)
        b('Shoulder',x,0,-6.13,.87,2.2,.84,light,.105)
        b('Solder recess',x+.274,0,-8.73,.032,.84,1.45,shadow,.009)
def transistor():
    for x in (-3.15,3.15):
        arc=[.58+(pi-1.16-2*pi)*n/23 for n in range(24)]
        bottom=-min(2.4*sin(a) for a in arc)
        loft('TO-92 PNP',[[(x+2.4*cos(a),y,bottom+2.4*sin(a)) for a in arc] for y in(-10.5,-5.44)],epoxy,.116)
        z=bottom+2.4*sin(.58)+.015
        K.txt('PNP',(x,-7.97,z),1.29,'c3c9c5')
        for u in (-1.27,0,1.27):
            b('Radial lead',x+u,2.35,2.31,.44,16.3,.39,steel,.047)
def glass():
    for i in range(4):
        y=(i-1.5)*4.7;z=.965
        K.cyl('Copper-clad terminal',(0,y,z),.235,51,paint(steel),'x',.02,16)
        # Amber glass DO-35 with ferrules and a black polarity band
        profile=[(-1.97,.40),(-1.90,.67),(-1.78,.84),(-1.63,.923),(-1.50,.946),(-1.03,.946),(-.95,.94),(-.25,.94),(.08,.94),(1.49,.943),(1.65,.922),(1.79,.818),(1.92,.64),(1.97,.40)]
        shell=loft('DO-35 glass',[[(x,y+r*cos(i*pi/16),z+r*sin(i*pi/16)) for i in range(32)] for x,r in profile],K.mat('D65915',.16,.11))
        for color in ('A7250A','FF8523','F9A23B','AE3916'):
            shell.data.materials.append(K.mat(color,.16,.12))
        for f in shell.data.polygons:
            k=f.index//32
            f.use_smooth=(k<13)
            f.material_index=[2,3,2,4,1,1,0,1,0,4,2,3,2,3][k]
        K.cyl('Cathode stripe',(-1.12,y,z),.965,.62,paint(black),'x',.013,32)
        for side in (-1,1):
            K.cyl('Seal',(1.93*side,y,z),.52,.24,paint(tin),'x',.074,24)
def dip(label,count):
    # 0.30-inch dual-in-line case. Pin 1 is nearest the lower left corner.
    n=count//2; length=9.72 if count==8 else 19.30
    def outline(a,b,g):
        return [(-a+g,-b),(a-g,-b),(a,-b+g),(a,b-g),(a-g,b),(-a+g,b),(-a,b-g),(-a,-b+g)]
    def points(a,r,z,rim=False):
        arr=outline(a,r,.23)
        if rim:
            arr.extend([(-a+.87*cos(t*pi/24),.87*sin(t*pi/24)) for t in range(12,-13,-1)])
        return [(x,y,z) for x,y in arr]
    loft('Injection molded carrier',[points(length/2-.16,3.01,3.44),points(length/2,3.22,4.58),points(length/2,3.22,5.12),points(length/2-.05,3.18,5.44)],epoxy,.052)
    loft('Locator notch',[points(length/2-.05,3.18,5.44,True),points(length/2-.17,3.05,6.68,True)],epoxy,.079)
    # Polished pin 1 dimple
    cyl('Pin 1 recess',-.5*length+1.41,-2.06,6.687,.398,.036,black,.011)
    cyl('Recess floor',-.5*length+1.41,-2.06,6.709,.29,.014,grey,.005)
    for side in (-1,1):
        for i in range(n):
            x=(i-.5*(n-1))*2.54
            b('Contact',x,side*3.81,1.85,.476,.27,3.34,steel,.043)
            b('Shoulder',x,side*3.81,4.02,1.29,.27,1.09,steel,.045)
            # Bend at the IC body, joint to the narrow through-hole pin.
            arc=[]
            for j in range(7):
                a=pi*j/12
                arc.append((3.405+.541*cos(a),4.52+.541*sin(a)))
            arc.append((3.04,5.061));arc.append((3.04,4.79))
            for j in range(6,-1,-1):
                a=pi*j/12
                arc.append((3.405+.27*cos(a),4.52+.27*sin(a)))
            if side<0: arc.reverse()
            loft('Stamped lead bend',[[(u,y*side,z) for y,z in arc] for u in (x-.645,x+.645)],steel,.025)
            loft('Tapered contact tip',[[(x+w*h1,y*side*3.81+h2*.133,z) for h1,h2 in [(-1,-1),(1,-1),(1,1),(-1,1)]] for z,w,y in [(0,.144,1),(.242,.238,1)]],steel,.021)
            b('Standoff shoulder',x,3.80*side,3.47,.93,.244,.36,tin,.025)
    K.txt(label,(.4,.38,6.70),1.78 if count==8 else 2.04,'D8DADC')
    # Unbranded traceability bars, no invented lot code
    for j,q in enumerate([.07,.18,.21,.10,.07,.18,.07,.10,.14,.11,.18,.09]):
        b('Etch',.37+(j-5.5)*.29,-1.12,6.699,q,.44,.018,'869192',.002)
    if count==16:
        for s in [-1,1]:
            cyl('Mold tooling mark',s*7.23,0,6.687,.67,.026,'1D2227',.007)
            cyl('Mark',s*7.23,0,6.701,.53,.01,'2A3036',0)
def header():
    for y in (-7.48,7.48):
        # Housing lies along x, gold pins parallel to y for catalog readability.
        center=y+1.45
        for i in range(40):
            x=(i-19.5)*2.54
            w=1.27;c=.39
            profile=[(-w,-w+c),(-w+c,-w),(w-c,-w),(w,-w+c),(w,w-c),(w-c,w),(-w+c,w),(-w,w-c)]
            housing=[[(x+xx,b,1.27-zz) for xx,zz in profile] for b in (center-1.27,center+1.27)]
            loft('Breakaway insulator',housing,epoxy,.063)
            # true stepped tip on both sides
            loft('Square male pin',[[(x+h*u,dy,1.27-h*v) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]] for dy,h in [(y-5.77,.17),(y-5.29,.32),(y+5.25,.32),(y+5.77,.17)]],amber,.026)

def build(key):
    return {'P39':pot,'P40':transistor,'P41':glass,'P42':lambda:dip('NE555',8),'P43':lambda:dip('LM358',8),'P44':lambda:dip('74HC595',16),'P45':switch,'P46':header}[key]()
