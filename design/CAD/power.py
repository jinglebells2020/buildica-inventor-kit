"""Representative power parts in millimetres. P22, P23 and P36 are illustrative
layouts pending part selection. Wires are for visual planning, not schematics.
"""
from kitgeom import *

carbon='171D23'
black='0C1015'
slate='333B43'
ash='646D75'
marble='F4F4EB'
red='D83027'
sun='FC9532'
navy='14549B'
pine='05705C'
blue='1678C8'

def screw(x,y,z,r=1.08,d=.26,head=True):
    cyl('recess',(x,y,z+.045), r+.21,.10,black,bevel=.03)
    cyl('screw',(x,y,z+.11),r,d,silver,bevel=.09)
    for angle in ([0,pi/2] if head else [0]):
        k=box('drive',(x,y,z+.115+d*.5),(r*1.48,.22*r,.035),carbon,.012)
        k.rotation_euler.z=.27+angle

def pad(x,y,z,r=1.3):
    cyl('solder ring',(x,y,z),r,.09,gold,bevel=.03)
    cyl('feed-through',(x,y,z+.04),r*.56,.03,black)

def smd(x,y,z,w=2.3,d=1.2,col='BE946B'):
    box('SMD pads',(x,y,z+.14),(w,d,.24),silver,.07)
    box('SMD body',(x,y,z+.25),(.69*w,d,.46),col,.05)

def p20():
    # Cover, parting line and retaining screws
    box('4 AA battery case',(0,0,7.35),(64,60,14.7),carbon,1.42)
    box('gasket',(0,0,14.6),(63.25,59.3,1.2),black,.52)
    box('sliding lid',(0,0,15.86),(63.95,59.95,2.18),carbon,.83)
    box('battery door seam',(-5.2,0,16.95),(49,55,.15),black,.07)
    box('battery door',(-5.2,0,17.03),(48.55,54.55,.25),'242C34',.11)
    for x in [-27.5,29]:
        for y in [-25,25]:
            screw(x,y,17.12 if x<0 else 16.95,.92)
    for i in range(6):
        x=-25.5+1.22*i
        box('molded grip',(x,0,17.39),(.7,17,.56),slate,.24)
    for j in [-1,1]:
        arrow=box('open arrow',(11.3,j*1.5,17.26),(.53,4.2,.23),ash,.09)
        arrow.rotation_euler.z=j*pi/4
    txt('4 x AA',(-5,0,17.18),5.8,'8F9BA4')
    txt('1.5 V',(-5,-5.6,17.18),2.8,ash)
    box('switch bezel',(25.1,-5,17.05),(8.4,17,.71),slate,.35)
    box('recess',(25.1,-5,17.45),(6.5,14,.18),black,.07)
    box('off flag',(25.1,-.85,17.55),(5.55,4.7,.14),red,.06)
    box('switch',(25.1,-7.4,18.05),(5.85,7.95,1.05),carbon,.38)
    for y in [-10,-8.75,-7.5,-6.25,-5]:
        box('grip',(25.1,y,18.73),(5.4,.65,.48),slate,.15)
    txt('ON',(25.1,6.3,17.0),2.8,marble)
    txt('OFF',(25.1,-17,17.0),2.8,marble)
    box('lead exit',(25,18.2,17.5),(7.5,6.2,1.95),black,.78)
    for i,col in enumerate([black,red]):
        y=17+2.35*i
        wire('battery cable',[(23.5,y,18.075),(18,y+.5,18.075),(14,y+1.7,18.075),(9,y+2.4,18.075),(3,y+2.4,18.075),(-4,y+1.1,18.075),(-10,y-1,18.075),(-15,y-2.2,18.075),(-19,y-2.55,18.075),(-25,y-2.55,18.075)],.79,col)
        cyl('tinned tip',(-27.15,y-2.55,18.075),.365,4.7,silver,'x')

def p21():
    box('buck PCB',(0,0,.8),(45,23,1.6),navy,.46)
    for side in [-1,1]:
        for pol in [-1,1]:
            pad(20.3*side,8.91*pol,1.64,1.72)
            txt(('IN' if side<0 else 'OUT')+('+' if pol==1 else '-'),(16.25*side,8.82*pol,1.68),1.48,marble)
        x=side*16.3
        box('can foot',(x,0,2.08),(8.8,8.8,1),carbon,.45)
        cyl('electrolytic',(x,0,7.47),4.16,10.7,carbon,bevel=.35)
        cyl('aluminum seal',(x,0,12.77),3.73,.20,silver,bevel=.07)
        for ang in [0,pi/3,-pi/3]:
            s=box('pressure vent',(x,0,12.884),(6.95,.14,.035),ash)
            s.rotation_euler.z=ang
        for z in [3.76,11.51]:
            torus('crimp',(x,0,z),4.12,.11,slate)
        box('polarity band',(x,-4.07,7.47),(1.65,.13,8.35),ash,.04)
    for i in range(5):
        x=-6+1.69*(i-2)
        box('solder pad',(x,-3.78,1.78),(1,3,.35),silver,.11)
        box('IC pin',(x,-3.09,2.38),(.73,2.8,1.09),silver,.14)
    box('thermal plate',(-6,5.23,2.21),(10,7,1.2),silver,.2)
    box('LM2596',(-6,1.38,3.65),(10,7.6,3.81),carbon,.36)
    txt('LM2596',(-6,2.3,5.58),1.72,'D1D9D9')
    txt('ADJ',(-6,.35,5.58),1.5,ash)
    cyl('pin 1',(-9.55,-1.18,5.58),.41,.035,slate)
    x,y=6,3
    box('inductor base',(x,y,2.19),(11,11,1.21),carbon,.45)
    cyl('ferrite core',(x,y,5.3),4.2,5.5,slate)
    for i in range(5):
        torus('copper winding',(x,y,3.25+.86*i),4.65,.41,copper)
    cyl('inductor lid',(x,y,8.07),5.46,1.7,slate,bevel=.24)
    txt('470',(x,y,8.94),3.27,'CFD4D4')
    box('trimmer',(-5.1,-8,6.39),(9.63,4.92,9.55),blue,.38)
    cyl('brass adjuster',(-8,-8,11.48),1.31,.73,gold,bevel=.1)
    s=box('slot',(-8,-8,11.86),(2.26,.34,.06),carbon,.03)
    s.rotation_euler.z=pi/3
    txt('103',(-3.32,-8,11.21),1.68,marble)
    smd(6,-5.65,1.62,8.2,3.45,carbon)
    box('cathode',(4.12,-5.65,2.12),(.5,3.12,.08),marble)
    txt('SS34',(6.54,-5.65,2.13),1.29,marble)
    for x in (3,7,11):smd(x,-9.24,1.62,2.4,1.29)
    txt('DC / DC',(1.26,10.05,1.63),1.28,marble)

def p22():
    # Representative harness: master switch, fuse holder, two distribution blocks
    for i,col in enumerate([red,carbon]):
        ys=1-i*2
        wire('supply wire',[(-26,ys*6,1.55),(-24,ys*6,1.55),(-21,ys*5.68,1.55),(-18,ys*4,1.55),(-15,ys*3.5,1.55)],1.05,col)
        cyl('tinned feed',(-28.5,ys*6,1.55),.5,5,silver,'x')
        y=ys*8
        wire('loom',[(-8,ys*4,3),(-6,ys*5.4,3),(-4,ys*7.2,3),(-1,y,3),(14,y,3),(16,ys*8.4,3),(18,ys*8.5,3),(23,ys*8.5,3)],1.05,col)
        box('distribution terminal',(24.5,y,5.45),(13,14.7,10.9),slate,.88)
        for j in [-1,0,1]:
            yy=y+4.65*j
            box('lever',(24.38,yy,11.28),(10.35,3.68,1.4),sun if not i else ash,.49)
            for dx in [-3.96,-3.14,-2.32]:
                box('lever grip',(24.38+dx,yy,12.02),(.35,2.86,.18),sun if not i else ash,.07)
            cyl('wire entry',(30.8,yy,4.39),1.83,.57,black,'x')
            cyl('contact',(31.04,yy,4.39),.95,.13,gold,'x')
    box('switch body',(-14,0,5.72),(12,20,11.44),black,1.3)
    box('switch flange',(-14,0,11.52),(14.65,22,2.15),slate,.87)
    rocker=box('rocker',(-14,0,13.25),(10.82,16.78,2.73),red,1.13)
    rocker.rotation_euler.x=.125
    box('on',(-14,4.75,15.26),(.55,2.6,.085),marble,.04).rotation_euler.x=.125
    torus('off',(-14,-4.35,14.12),1.28,.23,marble).rotation_euler.x=.125
    for y in [-4.2,4.2]:
        box('spade',(-21.1,y,2.21),(4.2,3.2,1.65),black,.6)
    box('fuse holder',(6.05,8,4.38),(14.6,9.75,8.66),black,.84)
    box('fuse',(6.05,8,9.85),(11.45,5.68,4.93),'D88C25',.63)
    for x in [2.17,9.93]:
        box('fuse test point',(x,8,12.33),(1.1,2,.1),silver,.045)
    txt('F',(6.05,8,12.35),2.67,marble)
    for x in [1.4,11.7]:
        cyl('sleeve',(x,-8,3),1.34,3.29,slate,'x',.15)

def p23():
    # DIP-14 and example passives. Band colours are illustrative only.
    box('AHCT125',(-9.3,-1,5.31),(19.1,6.55,3.7),carbon,.48)
    for j in range(7):
        x=-9.3+(j-3)*2.54
        for s in [-1,1]:
            box('pin shoulder',(x,-1+s*3.44,4.9),(1.04,1.31,.44),silver,.1)
            box('pin neck',(x,-1+s*3.8,4.18),(.97,.35,1.78),silver,.11)
            box('DIP pin',(x,-1+s*3.8,1.83),(.52,.31,3.66),silver,.06)
    txt('74AHCT125',(-9,-.61,7.21),2.27,'BBC4CF')
    cyl('index',(-17.42,-2.96,7.16),.54,.1,ash)
    for j in range(2):
        y=7.95+j*4.69
        cyl('resistor',(-9.3,y,1.25),1.16,6.55,'69A9CF','x',.37)
        for s in [-1,1]:
            cyl('resistor lead',(-9.3+s*7.25,y,1.25),.23,8.38,silver,'x')
        for ix,col in enumerate(['68432D', '858990' if j else '201A18', '201A18', '68432D', '68432D']):
            cyl('band',(-11.56+ix*1.12,y,1.25),1.18,.45,col,'x')
        x=6.4+j*9.23
        ball('bypass disc',(x,7.8,3.35),(3.47,3.55,1.41),sun)
        txt('104',(x,7.8,4.8),1.58,'6A3820')
        for s in [-1,1]:
            cyl('lead',(x+s*1.26,-4.9,3.22),.25,19.85,silver,'y')

def p36():
    box('servo adapter',(0,0,.79),(26,14,1.58),pine,.42)
    box('terminal block',(-8,0,5.2),(8.51,10.51,7.29),blue,.39)
    for y in (-2.54,2.54):
        screw(-8,y,8.82,1.73,.41,False)
        box('wire opening',(-12.19,y,4.25),(.23,3.7,3.47),black,.07)
        box('contact',(-12.32,y,4.25),(.07,2.6,1.67),gold,.03)
    txt('+',(-2.43,2.54,1.64),2.37,marble)
    txt('-',(-2.43,-2.54,1.64),2.37,marble)
    for x in [3.32,10.1]:
        for i,clr in enumerate([carbon,red,'DF9C29']):
            y=(i-1)*2.54
            box('header',(x,y,2.91),(2.5,2.5,2.65),clr,.23)
            box('pin',(x,y,6.92),(.64,.64,6.11),gold,.09)
            if x<5:txt('G+S'[i],(6.7,y,1.62),1.83,marble)
    txt('SERVO',(6.32,5.38,1.66),1.69,marble)
    txt('PWM',(6.32,-5.32,1.66),1.57,marble)

def build(key):
    global silver, gold, copper
    silver=mat('C9D3D8',.28,.83)
    gold=mat('D8A041',.27,.77)
    copper=mat('BE632F',.29,.68)
    before=set(bpy.data.objects) if key in ('P22','P23') else None
    {'P20':p20,'P21':p21,'P22':p22,'P23':p23,'P36':p36}[key]()
    if before is not None:
        offset=Vector((-.0525,0,0) if key=='P22' else (.82,.5025,0))
        for obj in set(bpy.data.objects)-before:
            obj.location+=offset
