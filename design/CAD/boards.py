"""Representative kit controls. Nominal envelopes in mm. Components face up."""
from math import sin,cos,pi
K='151B21'; N='24272C'; G='3A4046'; A='E9B955'; S='BCC6CC'; C='F1F4E6'; D='59646B'; BLACK='050A13'
BLUE='1251A1'; TEAL='007C81'; RED='AC2838'; YEL='FAAD2D'; SKY='74E6FF'; RES='BF8556'
from kitgeom import *
def col(color):
    return mat(color,.34,.6) if color in (A,S) else color
def b(x,y,z,w,d,h,color,bevel=0):
    return box('Control parts',(x,y,z),(w,d,h),col(color),bevel)
def c(x,y,z,r,h,color,bevel=0,n=24):
    return cyl('Control details',(x,y,z),r,h,col(color),bevel=bevel,n=n)
def t(x,y,z,words,size,color):
    return txt(words,(x,y,z),size,color)
def pads(x,y,z,r=1.25):
    c(x,y,z+.04,r,.08,S)
    c(x,y,z+.09,r*.72,.04,BLACK)
def resistor(x,y,z,col=RES):
    b(x,y,z+.25,1.65,.85,.5,S,.07)
    b(x,y,z+.31,1.10,.88,.52,col,.07)
def dip(x,y,z,n,w,d,label):
    b(x,y,z+.78,w,d,1.45,N,.13)
    for u in range(n):
        for sign in (-1,1):
            b(x+(u-(n-1)*.5)*1.27,y+sign*(d/2+.38),z+.32,.44,1.04,.62,S,.08)
    c(x-w*.4,y-d*.3,z+1.51,.27,.03,D)
    if label:t(x,y,z+1.53,label,1.04,'A7B4B9')
def header(n,x,z):
    for j in range(n):
        y=(j-(n-1)*.5)*2.54
        b(x,y,z+2,7.6,.61,.61,A,.06)
        b(x+2.69,y,z+1.93,2.22,2.50,2.54,K,.17)
        b(x+3.43,y,z+1.04,.61,.61,2,A,.06)
def btn(x,y,z):
    b(x,y,z+.8,3.6,3.6,1.6,S,.31)
    c(x,y,z+1.85,1.12,.70,N)
    for i in (-1,1):
        for j in (-1,1):
            c(x+1.32*i,y+1.32*j,z+1.6,.22,.1,D)
def esp():
    z=9.25
    b(.6,0,z-.7,50.8,28,1.4,'132227',.48)
    labels=[('5V','G','13','12','14','27','26','25','33','32','35','34','VN','VP','EN'),
            ('3V','G','15','2','4','16','17','5','18','19','21','RX','TX','22','23')]
    for a,sign in enumerate((-1,1)):
        for i in range(15):
            x=(i-7)*2.54;y=sign*12.7
            b(x,y,6.575,2.49,2.42,2.55,K,.21)
            b(x,y,4.96,.61,.61,9.92,A,.05)
            c(x,y,z+.11,.89,.22,S)
            b(x,y,z+.35,.63,.63,.70,S,.05)
            t(x,y-sign*1.95,z+.034,labels[a][i],1.10,C)
        for x in (-22.35,23.6):pads(x,11.6*sign,z,1.40)
    # Controller radio module, shield and printed antenna.
    b(12.9,0,z+.47,25.4,18,.94,'122A31',.2)
    for i in range(13):
        for j in (-1,1):b(1.35+i*1.33,j*8.97,z+.56,.69,1.05,1.07,A,.15)
    for i in range(12):b(.28,(i-5.5)*1.36,z+.55,.91,.66,1.08,A,.14)
    b(9.44,0,z+2.23,16.8,15.6,2.76,S,.47)
    b(9.44,0,z+3.62,16.15,14.95,.10,'D2D7D9',.04)
    t(9.44,1.4,z+3.70,'ESP32',3.75,D)
    t(9.44,-1.66,z+3.70,'WROOM-32',1.7,D)
    t(9.44,-4.16,z+3.70,'Wi-Fi  +  BT',1.15,D)
    for i in range(7):
        y=(i-3)*2.17
        b(21.88,y,z+1.01,4.5,.58,.1,A)
        if i<6:b(23.86 if i%2==0 else 19.91,y+1.08,z+1.01,.58,2.22,.1,A)
    # USB-C face toward -X. Connector mouth with contact tongue.
    b(-22.1,0,z+1.65,7.8,9.05,3.30,S,.91)
    b(-25.99,0,z+1.65,.018,7.55,1.87,BLACK)
    b(-26,0,z+1.65,.011,6.35,.55,D)
    for j in range(10):b(-26.002,(j-4.5)*.56,z+1.79,.01,.24,.13,A)
    for j in (-1,1):
        btn(-22.3,j*7.13,z)
        t(-18.76,j*7.13,z+.02,'EN' if j>0 else 'BOOT',1.02,C)
    dip(-10.93,-2.56,z,8,10,4,'CH340C')
    dip(-6.1,5.73,z,3,4.54,2.48,'3V3')
    for x,y in [(-15,4.5),(-15,6.45),(-12,4.5),(-2,-2.55),(-2,-4.1),(-2,0),(-4,-7.42),(-7,-7.42),(-10,-7.42),(-13,-7.42)]:
        resistor(x,y,z,K if y<-6 else RES)
    for i in range(2):
        b(-16.2,(-1+2*i)*1.5,z+.5,1.8,1.5,1,C,.08)
        b(-16.2,(-1+2*i)*1.5,z+1.05,1.22,1.2,.3,('EE5252','52BBFF')[i],.055)
def oled():
    z=9.10
    b(0,0,z-.72,27,27,1.44,BLUE,.47)
    for i in (-1,1):
        for j in (-1,1):pads(11.52*i,11.56*j,z,1.37)
    for i,name in enumerate(['GND','VCC','SCL','SDA']):
        x=(i-1.5)*2.54
        b(x,12.18,6.40,2.51,2.37,2.52,N,.15)
        b(x,12.18,4.91,.65,.65,9.82,A,.06)
        c(x,12.18,z+.15,.95,.3,S)
        t(x,10.28,z+.025,name,1.02,C)
    b(0,-.53,z+.73,26.4,18.92,1.43,'1F2830',.42)
    b(0,-.53,z+1.79,25.69,18.32,.91,'344468',.24)
    b(0,-.36,z+2.24,24.0,16,.12,'101B35',.035)
    b(0,.30,z+2.34,21.8,11.17,.12,'060F21')
    # Recognition graphic for the catalogue display. Illustrative data.
    t(-.82,.0,z+2.44,'READY',4.32,SKY)
    for i in range(4):
        h=.53+.52*i
        b(-8.95+i*.86,2.86+h/2,z+2.43,.54,h,.055,SKY)
    for i in range(4):
        b(5.5+i*1.15,4.02,z+2.43,.84,1.31,.055,SKY)
    for i in range(15):b(-9+1.31*i,-3.15,z+2.43,.98,.60,.055,SKY if i<10 else D)
    b(0,-10.67,z+1,11,4,1.78,'8B4929',.23)
    for i in range(18):
        b((i-8.5)*.55,-10.72,z+1.93,.25,3.7,.06,A)
    b(0,-9.21,z+2.01,11.4,.81,.31,N,.08)
def ec11():
    z=1.43;x=6
    b(3,0,z/2,27,19,z,'3D2334',.63)
    header(5,-12.7,z)
    for i,name in enumerate(('CLK','DT','SW','+','G')):
        y=(i-2)*2.54
        t(-7.1,y,z+.025,name,1.22,C)
        if i in (0,1,3):resistor(-4.34,y,z,N)
    for sign in (-1,1):
        for u in (-2.16,14.70):pads(u,7.52*sign,z,1.36)
    b(x,0,z+2.67,12.2,12.2,5.34,'475057',.58)
    for j in (-1,1):
        b(x+j*6.09,0,z+2.38,.4,7.99,4.72,S,.08)
    for i in range(3):b(x-6.26,(i-1)*2.54,z+.63,2.13,.95,1.25,S,.12)
    b(x,0,6.65,12.7,12.63,1.73,S,.4)
    c(x,0,8.06,5.4,1.45,G,.17)
    cyl('EC11 mounting nut',(x,0,9.25),5.58,1.94,col(S),n=6,bevel=.17)
    c(x,0,11.96,3.27,5.45,S,.19)
    c(x,0,14.08,8.02,2.93,K,.52)
    c(x,0,20.72,7.14,12.72,'1B2026',.78)
    for i in range(24):
        a=2*pi*i/24
        c(x+7.06*cos(a),7.06*sin(a),20.75,.46,11.18,'383E43',.12,n=10)
    c(x,0,27.03,6.88,1.84,S,.25)
    c(x,0,28.14,6.26,.94,D,.25)
    c(x,0,28.57,5.91,.54,N,.15)
    b(x,4.28,28.88,1.01,3.62,.14,C,.06)
def joystick():
    z=1.54;x=6.25
    b(3,0,z/2,34,26,z,'182C39',.62)
    for i in (-1,1):
        for j in (-1,1):pads(3+14.3*i,10.21*j,z,1.69)
    header(5,-16.2,z)
    for i,name in enumerate(('GND','+5','VRX','VRY','SW')):
        y=(i-2)*2.54
        t(-10.75,y,z+.025,name,1.5,C)
    t(-4,-10.4,z+.025,'XY',1.64,C)
    b(x,0,6.34,16.7,16.70,9.45,S,1.01)
    # The two orthogonal potentiometers.
    for i in range(2):
        u=x if i else x-9.59
        v=9.54 if i else 0
        dims=(12.52,3.25,8.55) if i else (3.25,12.52,8.55)
        b(u,v,6.28,*dims,'379174',.66)
        cyl('Potentiometer trim',(u if i else u-1.72,v+1.72 if i else v,6.45),3,.99,col(D),axis='y' if i else 'x',bevel=.18)
        for j in (-1,0,1):
            b(u+j*2.54 if i else u-1.6,v+1.6 if i else v+j*2.54,2.07,.76,.78,2.77,S,.15)
    for i in (-1,1):
        for j in (-1,1):c(x+i*6.6,j*6.6,10.81,1.05,.75,D,.1)
    c(x,0,11.02,7.46,.84,K,.13)
    ball('Joystick gimbal',(x,0,11.7),(6.28,6.28,4.6),G)
    c(x,0,17.43,3.11,8.61,S,.24)
    ball('Joystick rubber hood',(x,0,19.52),(10.92,10.92,5.21),N)
    c(x,0,24.19,5.98,6.82,K,.38)
    c(x,0,27.54,9.09,4.12,N,1.25)
    torus('Raised thumb rim',(x,0,29.51),7.71,1.13,G)
    c(x,0,29.67,6.84,.53,'383C42',.15)
    for j in range(-3,4):
        for i in range(-3,4):
            if i*i+j*j<12: c(x+i*1.8,j*1.8,29.99,.33,.22,'555B60',.05,n=8)
def rgb():
    z=1.4
    b(0,0,z/2,51,10,z,'17242B',.41)
    for sign in (-1,1):
        for i in (-1,0,1):
            c(24.14*sign,2.54*i,z+.05,1,.10,A)
            c(24.14*sign,2.54*i,z+.12,.58,.04,BLACK)
    colors=['FF3D54','FF8D2B','FFD947','40E57C','33C5BE','458BFF','9960ED','FA5BC4']
    for i,led in enumerate(colors):
        x=(i-3.5)*5.73
        for sign in (-1,1):
            for j in (-1,1):
                b(x+j*1.51,sign*2.54,z+.32,1.05,.91,.6,S,.12)
        b(x,0,z+.89,4.99,4.99,1.77,C,.18)
        c(x,0,z+1.79,2.0,.16,D,.032)
        c(x,0,z+1.90,1.85,.16,led,.04)
        c(x-.25,.35,z+2.004,1.12,.07,led)
        b(x+.65,-.68,z+2.046,.53,.52,.06,'FFD9A2')
        resistor(x,3.97,z)
        if i%2==0:t(x,-4.03,z+.026,'>>',1.17,C)
def buzzer():
    z=1.4
    b(3,0,z/2,23,15,z,RED,.51)
    header(3,-10.7,z)
    for i,name in enumerate(('S','+','-')):
        t(-5.55,(i-1)*2.54,z+.025,name,1.4,C)
    for i in (-1,1):pads(-5.3,i*5.65,z,1.18)
    b(-2.25,0,z+.74,2.83,2.63,1.48,K,.26)
    resistor(-2.25,-3.22,z)
    resistor(-2.25,3.22,z,K)
    x=7.15
    c(x,0,z+.60,6.68,1.2,K,.21)
    c(x,0,z+5.69,6.15,10.82,N,.40)
    c(x,0,z+11.13,5.69,.31,'282D32',.1)
    c(x,0,z+11.30,1.66,.09,'070B0F')
    torus('Sound port rim',(x,0,z+11.35),1.74,.18,G)
    t(x+3.24,0,z+11.34,'+',2.43,'94999A')
def build(key):
    {'P01':esp,'P02':oled,'P13':ec11,'P14':joystick,'P12':rgb,'P33':buzzer}[key]()
