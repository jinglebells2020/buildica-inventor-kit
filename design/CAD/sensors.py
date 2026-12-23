"""Illustrative component shapes. Millimetres, room for supplier-dependent board layouts."""
from math import sqrt,pi,cos,sin
from kitgeom import *
BLUE='164ea2'; BLACK='171c22'; GRAPHITE='384653'; CORE='285757'
WHITE='f4f9f1'; PALE='bcc2cf'; CERAMIC='ce9d73'; STEEL='c4cdd3'; GOLD='e7b85a'; GRID='9ba3aa'
def shade(c):
    if c==STEEL:return mat(c,.31,.66)
    if c==GOLD:return mat(c,.31,.54)
    if c==GRID:return mat(c,.42,.46)
    return c
def B(name,x,y,z,w,d,h,c,b=.0):
    return box(name,(x,y,z),(w,d,h),shade(c),b)
def C(name,x,y,z,r,h,c,b=.0):
    return cyl(name,(x,y,z),r,h,shade(c),bevel=b,n=64 if r>4 else 24 if r>1.5 else 16)
def T(s,x,y,z,h,c):
    return txt(s.replace('−','-'),(x,y,z),h,c)
def lip(x):
    # Raised, spun aluminium lip, recessed grille.
    profile=[(8,12.78),(8,13.27),(7.87,13.49),(7.61,13.6),(6.99,13.60),(6.72,13.47),(6.58,13.24),(6.58,12.78)]
    n=64
    p=[(r*cos(i*2*pi/n),r*sin(i*2*pi/n),z) for r,z in profile for i in range(n)]
    f=[]
    for j in range(len(profile)):
        k=(j+1)%len(profile)
        for i in range(n):
            f.append((j*n+i,j*n+(i+1)%n,k*n+(i+1)%n,k*n+i))
    m=bpy.data.meshes.new('Rolled aluminium');m.from_pydata(p,[],f);m.update()
    o=bpy.data.objects.new('Lip',m);bpy.context.collection.objects.link(o);o.location.x=x
    for poly in m.polygons: poly.use_smooth=poly.index//n not in (3,7)
    o.data.materials.append(shade(STEEL))


# Back face at zero; top of each 1.6 mm printed circuit board at z=1.6.
def panel(w,d,c,y=0):
    B('Circuit board',0,y,.8,w,d,1.6,c,.18)
    B('FR4 core',0,y,.74,w-.04,d-.04,.42,CORE,.15)
    for i in (-1,1):
        B('Silkscreen',i*(w/2-.42),y,1.614,.095,d-1,.025,WHITE)
        B('Silkscreen',0,y+i*(d/2-.42),1.614,w-.74,.095,.025,WHITE)

def hole(x,y,r=1):
    C('Mounting pad',x,y,1.65,r+.37,.095,STEEL,.02)
    C('Via dark',x,y,1.705,r,.036,BLACK,.01)
    C('Via bottom',x,y,.01,r,.02,BLACK)
    
def head(n,y,s=1,cx=0):
    # right-angle, 0.1 inch pin strip; y corresponds to circuit board edge.
    for i in range(n):
        x=cx+2.54*(i-(n-1)/2)
        B('Header',x,y-s*1.27,2.85,2.52,2.5,2.5,BLACK,.28)
        B('Header contact',x,y+s*2.95,2.85,.62,8.1,.62,GOLD,.09)
        C('Solder',x,y-s*1.3,.07,.8,.14,STEEL)
def chip(x,y,legs=4):
    B('LM393',x,y,2.43,3.8,4.8,1.5,BLACK,.19)
    C('Pin one',x-1.24,y+1.66,3.19,.29,.055,GRAPHITE)
    for j in range(legs):
        for s in (-1,1):
            yy=y+1.27*(j-(legs-1)*.5)
            B('Gull wing',x+s*2.29,yy,2.27,.94,.45,.32,STEEL,.065)
            B('Toe',x+s*2.67,yy,1.98,.49,.45,.73,STEEL,.056)
    T('393',x,y,3.22,1.1,PALE)
def smd(x,y,c=None):
    B('Chip',x,y,1.96,1.79,1.15,.64,c or BLACK,.09)
    for s in (-1,1): B('Electrode',x+s*.88,y,1.94,.51,1.2,.66,STEEL,.08)
def trimmer(x,y,h=6):
    B('Trimmer',x,y,1.6+h/2,8.4,5.1,h,'146bb7',.36)
    C('Trim insert',x+2.24,y,1.78+h,1.56,.57,GOLD,.08)
    B('Trim slot',x+2.24,y,2.075+h,2.8,.42,.1,'713a1a',.045)
    T('103',x-1.55,y,1.62+h,1.52,WHITE)
def grille(x,y,z,r,n=10):
    for i in range(-n+1,n):
        a=r*i/n
        b=2*sqrt(r*r-a*a)
        a0=.20*r/n
        B('Screen weft',x,y+a,z,b,a0,.054,GRID)
        B('Screen warp',x+a,y,z+.032,a0,b,.054,GRID)

def P09():
    panel(45,20,BLUE)
    for cx in [-21.20,21.20]:
        for cy in [-8.7,8.7]: hole(cx,cy,.72)
    for x in [-13.,13.]:
        C('Base seat',x,0,1.87,7.7,.52,GRAPHITE,.18)
        C('Transducer',x,0,7.4,8,10.96,STEEL,.06)
        lip(x)
        C('Aperture',x,0,12.86,6.93,.12,'45515c',.045)
        C('Membrane',x,0,12.93,6.53,.11,'131b22',.025)
        grille(x,0,13.04,6.59,15)
    T('HC-SR04',0,8.08,1.64,2.1,WHITE)
    T('T',-17.95,8.5,1.64,1.84,WHITE)
    T('R',17.95,8.5,1.64,1.84,WHITE)
    # Silver rectangular quartz resonator
    B('Quartz foot',0,.95,1.94,8.78,3.56,.63,GRAPHITE,.24)
    B('Quartz',0,.95,3.36,8.5,3.41,2.56,STEEL,.97)
    T('40.0',0,.95,4.65,1.21,GRAPHITE)
    smd(-2,4.63,CERAMIC)
    smd(2,4.63)
    smd(0,-2.56)
    T('VCC  TRIG  ECHO  GND',0,-6,1.646,1.03,WHITE)
    head(4,-10,-1)

def P08():
    panel(17,18,'2b508d',-3.5)
    head(6,5.5)
    for x in [-6.25,6.25]:hole(x,-10.2,1.23)
    B('QMI8658',0,-5.42,2.17,3.32,3.32,1.14,BLACK,.09)
    C('Pin one',-1.08,-4.3,2.749,.19,.025,STEEL)
    T('QMI',0,-5.62,2.76,.86,PALE)
    T('QMI8658',0,-10.37,1.64,1.65,WHITE)
    T('V  G  CL DA  S  I',0,1.52,1.64,1.39,WHITE)
    for i,x in enumerate((-5.9,-2.,2.,5.9)): smd(x,-.58,CERAMIC if i%2 else BLACK)
    smd(5.09,-6.6)
    smd(5.09,-4.13,CERAMIC)
    B('X axis',-4.8,-7.08,1.64,3.8,.21,.065,WHITE)
    B('Y axis',-6.59,-5.57,1.64,.21,3.2,.065,WHITE)
    T('Y',-6.59,-3.17,1.65,1.6,WHITE)
    T('X',-3.0,-8.04,1.65,1.6,WHITE)
    
def P10():
    panel(16,27,'126655',-3.5)
    head(3,10)
    shell='0a94e1'; deep='004e89'
    B('DHT11',0,-5.95,4.67,12.4,15.5,6.13,shell,.42)
    B('DHT11 grille field',0,-6.69,7.69,10.66,12.7,.22,deep,.12)
    for i in range(6):
        B('DHT11 louvre',0,-13.05+i*2.55,7.88,11.65,.88,.24,shell,.095)
    for i in range(5):
        B('DHT11 ribs',-5.38+i*2.69,-6.65,7.88,.91,13.55,.24,shell,.10)
    for s in [-1,1]:
        B('Sensor border',s*5.74,-6.62,7.76,.8,13.95,.45,shell,.08)
        for j in range(4):
            B('Intake',s*6.208,-11.4+j*3.2,4.73,.046,1.64,3.1,deep,.013)
    T('DHT11',0,.67,7.741,1.55,WHITE)
    T('S    +    −',0,6.28,1.65,1.47,WHITE)
    for x in [-3.81,-1.27,1.27,3.81]:
        B('Lead',x,2.38,3.62,.62,1.7,.37,STEEL,.084)
        B('Lead',x,3.05,2.63,.62,.37,2.05,STEEL,.084)
    smd(-5.36,5.26,'ea3a3b')
    smd(5.36,5.26)
    hole(0,-15.25,1.15)
    
def P11():
    panel(16,37,'b31728',-3.5)
    head(4,15.)
    # Metal electret microphone
    C('Mic base',0,-16.14,1.94,4.91,.68,GRAPHITE,.18)
    C('Electret',0,-16.14,6.9,4.85,9.4,STEEL,.28)
    C('Wind screen',0,-16.14,11.595,3.99,.12,BLACK,.03)
    grille(0,-16.14,11.68,3.9,12)
    trimmer(-.07,-6.65,8.63)
    chip(-.32,2.16)
    T('A0   G   +   D0',0,11.04,1.65,1.49,WHITE)
    T('SOUND',0,-10.39,1.64,1.45,WHITE)
    for x in (-5.46,5.46):
        smd(x,-1.13)
        smd(x,1.08,CERAMIC)
        smd(x,3.35)
        smd(x,6.03,'47cf59' if x>0 else 'f4273f')
    hole(0,7.67,1.5)

def P34():
    panel(15,18,'242b38',-3.5)
    head(3,5.5)
    smd(-5.3,-4.1)
    smd(5.3,-4.1)
    T('S    +    −',0,1.25,1.64,1.5,WHITE)
    T('KY-018',0,-1.26,1.64,1.55,WHITE)
    for s in [-1,1]:
        C('Photocell leads',s*1.72,-7.38,3.26,.32,3.35,STEEL,.05)
        C('Joint',s*1.72,-7.38,1.74,.82,.28,STEEL,.1)
    C('Photocell',0,-7.38,5.58,3.27,2.18,'c44c12',.27)
    C('Ceramic',0,-7.38,6.62,2.89,.18,'eecb95',.08)
    for i in range(6):
        y=-7.38+(i-2.5)*.70
        B('LDR track',0,y,6.736,3.68,.24,.079,'953729',.032)
        if i!=5:B('LDR track',1.725*(-1)**i,y+.35,6.736,.25,.75,.079,'953729',.032)
    for x in (-5.54,5.54):hole(x,-10.4,.96)
    
def P35():
    panel(14,34,'1659a4',-3.5)
    head(3,13.5)
    T('OUT   G   V',0,9.60,1.64,1.4,WHITE)
    B('TCRT5000',0,-15.,4.58,10.25,5.92,5.96,BLACK,.57)
    for s in [-1,1]:
        C('Optic seat',s*2.66,-15.,7.515,2.38,.47,GRAPHITE,.16)
        C('Detector' if s>0 else 'Emitter',s*2.66,-15.,8.22,2.05,2.56,'151127' if s>0 else '597fc4',1.08)
    T('TCRT5000',0,-10.5,1.65,1.35,WHITE)
    trimmer(0,-6.,6.98)
    chip(0,.77)
    hole(0,6.49,1.38)
    for x in (-5.11,5.11):
        smd(x,-1.63)
        smd(x,.74,CERAMIC)
        smd(x,3.25)
        smd(x,6.14,'29df75' if x>0 else 'f93846')

def build(key):
    {'P08':P08,'P09':P09,'P10':P10,'P11':P11,'P34':P34,'P35':P35}[key]()
