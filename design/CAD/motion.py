"""Motor, servo, gear and fastener visualization. Units in mm."""
from kitgeom import *
import bpy, math
from math import sin, cos, pi
from mathutils import Vector, Matrix

yellow='ffbc13'; yd='dd8709'; edge='ffdd52'
rubber='1e2428'; tread='282e33'; dark='11191f'; black='262e38'
steel='bdc8cd'; nickel='a0abb2'; brass='d6a34f'; white='f4f4eb'; blue='234db9'; navy='193783'
def _raw(name,v,f,color):
    me=bpy.data.meshes.new(name)
    me.from_pydata(v,[],f);me.update()
    obj=bpy.data.objects.new(name,me)
    bpy.context.collection.objects.link(obj)
    me.materials.append(_mat(color))
    return obj
def _axes(ax):
    return {'x':(1,2,0),'y':(2,0,1),'z':(0,1,2)}[ax]
def _sweep(name,pos,loops,color,axis='z',n=40,normal=True):
    # each loop is (signed height, radius) or (height, radius, polygon sides)
    i,j,k=_axes(axis);v=[];f=[]
    for values in loops:
        h,r=values[:2]; sides=values[2] if len(values)>2 else None
        for q in range(n):
            a=q*2*pi/n;rad=r
            if sides:rad=r/cos((a%(2*pi/sides))-pi/sides)
            p=list(pos);p[i]+=rad*cos(a);p[j]+=rad*sin(a);p[k]+=h
            v.append(p)
    for a in range(len(loops)):
        b=(a+1)%len(loops)
        for q in range(n):
            m=(q+1)%n
            f.append((a*n+q,a*n+m,b*n+m,b*n+q))
    obj=_raw(name,v,f,color)
    if normal:
        for p in obj.data.polygons:p.use_smooth=True
    return obj
def _ring(name,p,r,ri,h,c,ax='z',n=36,b=.08,sides=None):
    d=h/2;b=min(b,(r-ri)*.42,d*.7)
    return _sweep(name,p,[(-d,r-b,sides),(-d+b,r,sides),(d-b,r,sides),(d,r-b,sides),(d,ri+b),(d-b,ri),(-d+b,ri),(-d,ri+b)],c,ax,n,not sides)
def _span(name,p0,p1,w,h,c,r=.05):
    v=Vector(p1)-Vector(p0)
    o=_b(name,(Vector(p0)+Vector(p1))/2,(v.length,w,h),c,r)
    o.rotation_euler.z=math.atan2(v.y,v.x)
    return o
_b=box
_c=cyl
def _mat(c):
    return mat(c) if isinstance(c,str) else c
def _motor():
    m=mat(steel,.26,.78)
    for off,w,c in [(0,20.7,yellow),(-8.6,.24,yd),(8.6,.24,yd)]:
        _b('Gear case',(off,13,0),(w,28,20.8),c,min(w/6,1.05))
        _c('Gear nose',(off,0,0),11,w,c,'x',min(.34,w/4),48)
    for i in (-1,1):
        _c('Bearing housing',(10.56*i,0,0),5.4,.86,yd,'x',.11)
        _ring('Bearing lip',(10.85*i,0,0),5,3,.3,edge,'x')
        _c('Nylon spindle',(14.95*i,0,0),2.67,10.1,white,'x',.09)
        _c('Axial pilot',(19.998*i,0,0),1.07,.01,'6a695f','x')
        _b('Casting relief',(10.4*i,11,0),(.2,10,13),yd,.08)
        _b('Raised panel',(10.61*i,11,0),(.5,9,12),yellow,.12)
        for z in (-7.45,7.45):
            _c('Gear case bore',(10.38*i,21,z),1.6,.16,'584421','x')
            _ring('Bore lip',(10.62*i,21,z),2.62,1.60,.5,edge,'x')
        for y in (-7,13):
            _c('Case fastener',(10.62*i,y,0),1.55,.49,m,'x',.18,24)
            _b('Cross bit',(10.88*i,y,0),(.08,1.8,.43),dark)
            _b('Cross bit',(10.88*i,y,0),(.08,.43,1.8),dark)
        for y in (17,24.8):
            _b('Stiffening rib',(10.46*i,y,0),(.6,.82,19),edge,.15)
    _b('Steel motor can',(0,38,0),(19.7,25,15.4),m,3.3)
    _c('Motor spindle body',(0,38,0),8.2,25.2,m,'y',.4)
    _b('Insulating end bell',(0,51,0),(18,3.6,14.5),black,1.5)
    _c('Bearing cap',(0,52.5,0),4,1.6,nickel,'y',.25)
    _c('End shaft',(0,53.6,0),1.28,1,'d9dce0','y',.14)
    for i in (-1,1):
        _b('Power lug',(i*6.4,53.7,0),(2.5,2.6,.48),brass,.13)
        _b('Gear case strap side',(i*10.23,34,0),(1.5,5.5,14),yellow,.38)
        _b('Retaining clip',(0,34,i*8.5),(21.7,5.5,2.4),yellow,.42)
        for y in (43,46):
            _b('Vent',(i*9.87,y,0),(.05,1.5,7),dark,.02)
        for x in (-4.5,4.5):
            _b('Cooling port',(x,44,i*7.7),(2.3,4.5,.1),dark,.04)
    txt('TT  •  3–6V',(0,14.3,10.42),3.1,'7c510c')
def _wheel():
    # Chevrons and chamfered sidewalls.
    _sweep('Rubber tyre',(0,0,0),[(-12.0,29),(-11.4,30.4),(-10,31.1),(10,31.1),(11.4,30.4),(12,29),(12,24.8),(11.6,24.4),(-11.6,24.4),(-12,24.8)],rubber,'x',72)
    _ring('Rim',(0,0,0),24.85,21.62,24.8,yellow,'x',72,.38)
    _ring('Drive boss',(0,0,0),6.7,2.7,26,yellow,'x',48,.28)
    for i in (-1,1):
        _ring('Side bead',(12.04*i,0,0),26.35,25.55,.41,'343839','x',64,.13)
        _ring('Hub collar',(12.46*i,0,0),6.7,5.54,.66,edge,'x',48,.19)
        _ring('Rim edge',(12.35*i,0,0),24.3,23.45,.45,edge,'x',72,.12)
    for k in range(6):
        a=pi/3*k
        _b('Spoke',(0,13.8*cos(a),13.8*sin(a)),(20,17.4,3.6),yellow,.72).rotation_euler.x=a
        _b('Spoke gusset',(0,21*cos(a),21*sin(a)),(21.3,3.1,6.3),yellow,.62).rotation_euler.x=a
    for k in range(32):
        a=pi/16*k
        for i in (-1,1):
            o=_b('Chevron',(i*6.3,31.6*cos(a),31.6*sin(a)),(12.35,1.8,3.59),tread,.25)
            o.rotation_euler=(Matrix.Rotation(a,3,'X')@Matrix.Rotation(.25*i,3,'Y')).to_euler()
def _leads():
    for j,col in enumerate(('c43320','24272a')):
        rr=14-j*1.9
        p=[(-19,-rr,1.2)]+[(rr*cos(a),rr*sin(a),1.2+1.6*k/48) for k,a in enumerate([-pi/2+2*pi*i/48 for i in range(49)])]+[(17,-rr,2.8)]
        wire('Motor lead',p,.73,col)
        wire('Stripped end',[(-21,-rr,1.2),(-19,-rr,1.2)],.38,brass)
        wire('Stripped end',[(17,-rr,2.8),(21,-rr,2.8)],.38,brass)
def _screw(x=0,y=0,z=0,h=10,k=1):
    m=mat('b7bdbf',.29,.79)
    _c('Machine screw',(x,y,z+h/2),1.32*k,h,m,'z',.06,24)
    _c('Button head',(x,y,z+h+1.00*k),2.79*k,2.06*k,m,'z',.53*k,32)
    for angle in (0,pi/2):
        _b('Phillips drive',(x,y,z+h+2.03*k),(3.45*k,.61*k,.05),dark,.02).rotation_euler.z=angle
    for i in range(int(h/.56)):
        _c('Thread',(x,y,z+.24+i*.56),1.5*k,.265,m,'z',.095,18)
def _hex(standoff=False):
    c=mat('d7a043',.27,.78) if standoff else mat('c4c9cc',.25,.8)
    h=10 if standoff else 2.4
    _ring('Hex',(0,0,h/2),2.75,1.38,h,c,'z',36,.17,6)
    for i in range(4):
        _ring('Thread',(0,0,h-.42-.5*i),1.48,1.26,.18,c,'z',24,.06)
    if standoff:
        _c('Stud',(0,0,12.55),1.33,6.9,c,'z',.07,24)
        for j in range(12):_c('Thread',(0,0,10.18+.51*j),1.49,.265,c,'z',.095,18)
def _driver():
    _b('Driver board',(0,0,8.6),(26,20,1.6),'1853a3',.26)
    m=mat('c7c8bd',.29,.76)
    for i in (-1,1):
        _b('Pin header',(0,8.3*i,6.56),(20.32,2.5,2.5),black,.25)
        for j in range(8):
            x=(j-3.5)*2.54
            _c('Solder pad',(x,8.3*i,9.45),.9,.2,m,'z',.1,16)
            _b('Square pin',(x,8.3*i,5.36),(.63,.63,10.72),brass,.055)
            txt((['IN1','IN2','IN3','IN4','SLP','FLT','VM','GND'] if i==-1 else ['B1','B2','A1','A2','M','G','V','G'])[j],(x,6.31*i,9.45),.88,white)
    _b('Dual H-bridge',(0,0,10.15),(6.2,4.6,1.56),dark,.25)
    txt('DRV8833',(0,0,10.96),1.22,'c4c7bd')
    for i in (-1,1):
        for j in range(8):_b('Lead',((j-3.5)*.68,i*2.84,9.75),(.36,1.28,.38),m,.075)
        for j in range(3):
            x=i*(5+j*2.4)
            _b('SMD',(x,-1.6,9.91),(1.27,2.8,1.03),('c89357',black,'b28643')[j],.1)
            for y in (-2.9,-.31):_b('SMD pad',(x,y,9.9),(1.32,.54,1.06),m,.08)
    txt('A',(8,3,9.45),2.35,white);txt('B',(-8,3,9.45),2.35,white)
def _boreplate(name,pos,dims,c,r,holes,axis='z'):
    # Parametric perforated plate with planar straight sides and through holes.
    from mathutils.geometry import tessellate_polygon
    i,j,k=_axes(axis); vv=[]; ff=[]
    x,y,z=dims[i]/2,dims[j]/2,dims[k]/2
    outline=[]
    for sx,sy,a in [(1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)]:
        for t in range(6):
            q=(a+t/5)*pi/2
            outline.append((sx*(x-r)+r*cos(q),sy*(y-r)+r*sin(q)))
    L=[outline]+[[(u+rad*cos(-t*pi/10),v+rad*sin(-t*pi/10)) for t in range(20)] for u,v,rad in holes]
    flat=sum(L,[])
    for h in [-z,z]:
        for u,v in flat:
            p=list(pos);p[i]+=u;p[j]+=v;p[k]+=h;vv.append(p)
    n=len(flat);q=0
    tris=tessellate_polygon([[Vector((u,v,0)) for u,v in row] for row in L])
    for a,b,c1 in tris:
        ff.append((c1,b,a));ff.append((n+a,n+b,n+c1))
    for row in L:
        for t in range(len(row)):
            a=q+t;b=q+(t+1)%len(row)
            ff.append((a,b,b+n,a+n))
        q+=len(row)
    return _raw(name,vv,ff,c)
def _bracket():
    m=mat('a7bdc7',.28,.76)
    _boreplate('Motor bracket',(-5.32,0,11),(1.36,37,22),m,1.35,[(i,j,1.72) for i in (-10,10) for j in (-7.3,7.3)]+[(0,0,3.65)],'x')
    _boreplate('Mounting foot',(0,0,.68),(12,37,1.36),m,1.33,[(.7,i,1.66) for i in (-12,0,12)])
def _servo():
    _b('Micro servo',(0,0,11.1),(23,12.2,22.2),blue,.65)
    _b('Upper joint',(0,0,19.1),(23.1,12.3,1.05),navy,.16)
    _b('Lower joint',(0,0,3.6),(23.1,12.3,.4),navy,.14)
    _boreplate('Mount ears',(0,0,16.55),(32.4,12,2.3),blue,1.2,[(-13.75,0,1.18),(13.75,0,1.18)])
    _c('Housing',(-5.48,0,23.4),5.9,4.4,blue,'z',.25)
    _c('Housing',(1.2,0,23.4),2.65,4.25,blue,'z',.14)
    _ring('Nylon spline',(-5.48,0,26.57),2.45,.68,3.8,white,'z',36,.12)
    for j in range(18):
        a=j*pi/9
        _b('Spline groove',(-5.48+2.43*cos(a),2.43*sin(a),27),(.22,.27,2.7),white,.044).rotation_euler.z=a
    _b('Nameplate',(0,-6.12,10.1),(20.5,.13,9.4),navy,.04)
    _b('Gold stripe',(0,-6.21,12.89),(20.5,.1,1.18),edge)
    for t,s,h in [('SG90',3.9,10.54),('MICRO SERVO',1.9,7.96)]:
        o=txt(t,(0,-6.26,h),s,white);o.rotation_euler.x=pi/2
    for i,col in enumerate(['642c23','dd2726','f48413']):
        off=(i-1)*1.32
        pts=[(11,off,3),(17,off,3),(20.2+off,-2.45,3),(20+off,-7,3),(17+off,-10+off,3),(-6,-10+off,3)]
        wire('Servo lead',pts,.63,col)
    _b('Servo terminal',(-12,-10,3),(12,7.55,4.1),black,.32)
    for i in (-1,0,1):_b('Pin window',(-13,-10+i*2.54,5.063),(3.75,1.21,.08),brass,.013)
    _boreplate('Servo horn',(1,11.25,.92),(33,5.5,1.8),white,2.66,[(p*d,0,.58) for d in [-1,1] for p in (5,7.3,9.6,11.9,14.2)]+[(0,0,1.16)])
    _ring('Horn socket',(1,11.25,2.34),3.56,1.24,4.6,white)
    _screw(-18.5,17.5,0,6,.6);_screw(-12.5,17.5,0,6,.6)
    _boreplate('Horn arm',(5,17.5,.9),(20,4.4,1.8),white,2.1,[(-6,0,1.2)]+[(i,0,.61) for i in (-1,1.5,4,6.5)])
    _ring('Horn socket',(-1,17.5,2.3),3.5,1.2,4.6,white)
def _pan():
    plastic='26313a'; face='3a464f'
    _boreplate('Swivel base',(-15,0,1.7),(34,42,3.4),plastic,4.1,[(0,0,3.45)]+[(x,y,1.45) for x in (-12,12) for y in (-16,16)])
    _ring('Pan hub',(-15,0,3.86),9.2,3.5,1.22,face,'z',48,.25)
    for i in (-1,1):
        _boreplate('Swivel arm',(-15+15.55*i,0,16),(2.8,19,29),plastic,5.5,[(0,6,3.55),(0,-6,1.8)],'x')
        _ring('Pivot',(-15+16.6*i,0,22),6,3.5,1.45,face,'x',32,.15)
        _b('Support',(-15+15.55*i,0,5),(2.8,29,7.5),plastic,1.0)
    _boreplate('Tilt platform',(17,0,1.6),(24,38,3.2),plastic,2.4,[(0,0,4.9)]+[(x,y,1.5) for x in (-7,7) for y in (-13,13)])
    for y in [-16,16]:
        _boreplate('Servo cage',(17,y,9.6),(24,3.6,18),plastic,1.45,[(2.3,0,1.67)],'y')
    for i in (-1,1):
        _boreplate('Tilt flange',(17+i*11.35,0,11),(2.7,34.5,20),plastic,3.5,[(0,2.35,3.1),(9,-2,1.44),(-9,-2,1.44)],'x')
        _ring('Pivot flange',(17+i*12.6,0,13.35),5.4,3.1,2.45,face,'x')
    for y in (-17,-10,10,17):_screw(34.5,y,0,6,.63)
def build(key):
    recenter={'P03':(-.96,-3.615,0.),'P24':(-1.96,0.,0.),'P37':(0.,0.,-.57)}
    old=set(bpy.context.scene.objects) if key in recenter else None
    {'P03':_servo,'P24':_pan,'P04':_motor,'P37':_leads,'P05':_wheel,'P06':_driver,
            'P26':_bracket,'P25':lambda:_hex(True),'P38a':_screw,'P38b':_hex}[key]()
    if old is not None:
        for o in set(bpy.context.scene.objects)-old:
            o.location+=Vector(recenter[key])
