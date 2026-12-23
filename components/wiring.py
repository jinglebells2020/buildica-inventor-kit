"""Perfboard, solderless board, and leads. All coordinates and lengths in mm."""
from math import sqrt
import cadquery as cq
from .geometry import (Model, box, cyl, tube, stations, X, Z, WHITE, BLACK, INK,
                       GREY, STEEL, COPPER, GOLD, BLUE, RED, GREEN, YELLOW)


def breadboard():
    m=Model("Breadboard_400","400 socket centres on 2.54 pitch. Round blind holes stand in for spring sockets.")
    m.add("Base",WHITE,box(0,0,0,83,55,6.2,.48))
    count=0
    for s in (-1,1):
        y=s*9.4
        xy=[(x,v) for x in stations(30) for v in stations(5,2.54,s*8.89)]
        main=box(0,y,6.2,83,15.78,2.8,.3)
        m.add("Terminal_field",WHITE,main.cut(*[cyl(x,b,6.8,.66,3) for x,b in xy]))
        count+=len(xy)
        comb=[]
        for row,shade in [(-1,BLUE),(1,RED)]:
            for g in range(5):
                for j in range(5):
                    comb.append(cyl((6*g+j-14)*2.54,s*22.4+row*1.27,6.8,.66,3))
            m.add("Rail_marks",shade,box(0,s*22.4+row*3.58,8.94,73.7,.38,.06))
        rail=box(0,22.5*s,6.2,83,9.83,2.74,.32)
        m.add("Power_rows",WHITE,rail.cut(*comb))
        count+=len(comb)
    assert count==400
    return m


def perfboard():
    m=Model("Perfboard_70x50","26 × 18 holes. 2.54 grid with Ø0.94 through bores. Pads omitted.")
    plate=box(0,0,0,70,50,1.7,.36)
    drill=[cyl(x,y,-1,.47,4) for x in stations(26) for y in stations(18)]
    m.add("Drilled_laminate",GREEN,plate.cut(*drill))
    return m


def connector(m,x,y,z,direction,male):
    """Cable meets the housing at x. Positive direction means plug facing +X."""
    body=box(x+direction*6.25,y,z-1.225,12.5,2.45,2.45)
    if male:
        m.add("Pin",GOLD,box(x+direction*15.425,y,z-.315,5.85,.63,.63))
    else:
        body=body.cut(box(x+direction*10.3,y,z-.54,5.5,1.08,1.08))
    m.add("Plug" if male else "Socket",INK,body)


def jumper(k):
    code={"P17a":"MM","P17b":"MF","P17c":"FF"}[k]
    m=Model("Jumper_"+code,"One straight lead. 200 jacket between 12.5 housings. Male pins project 5.85.")
    m.add("Jacket",{"MM":RED,"MF":YELLOW,"FF":BLUE}[code],cyl(-100,0,1.225,.675,200,X))
    for sign,end in zip((-1,1),code):
        connector(m,100*sign,0,1.225,sign,end=="M")
    return m


def folded(k, i, leads):
    """Smooth the sampled paths from storage/Checks/Jumper/Source/leads.py.
    The two fan sections below are the exact cubic interpolation used there.
    """
    path=leads.row(k,i)
    start,h,z=path[0]
    _,t,neg_r=path[33]
    r=-neg_r
    assert abs(r-(7+1.55*k)) < .0001
    p,q=(-73,h,z),(-20,t,-r)
    p1,q1=(-73,h,-z),(-20,t,r)
    edges=[
        cq.Edge.makeLine((start,h,z),p),
        cq.Edge.makeBezier([cq.Vector(*a) for a in [p,(-73+53/3,h,z),(-20-53/3,t,-r),q]]),
        cq.Edge.makeLine(q,(0,t,-r)),
        cq.Edge.makeThreePointArc((0,t,-r),(r,t,0),(0,t,r)),
        cq.Edge.makeLine((0,t,r),q1),
        cq.Edge.makeBezier([cq.Vector(*a) for a in [q1,(-20-53/3,t,r),(-73+53/3,h,-z),p1]]),
        cq.Edge.makeLine(p1,(start,h,-z))
    ]
    spine=cq.Wire.assembleEdges(edges)
    assert abs(spine.Length()-200)<.03
    wire=cq.Solid.sweep(cq.Wire.makeCircle(.675,(start,h,z),X),[],spine,True,False)
    colors=("794632",RED,"EE8A21",YELLOW,GREEN,BLUE,"874AAF",GREY,WHITE,BLACK)
    m=Model("Folded","Single packed lead")
    m.add("Jacket",colors[i%10],wire)
    for sign in (-1,1):
        connector(m,start,h,-sign*z,-1,leads.male(k,sign))
    return m


def oval(x,y,z,a,r,radius):
    """A closed coil turn. The centre-to-centre length of straight runs is 2a."""
    outer=box(x,y,z,2*(a+r+radius),2*(r+radius),radius*2,r+radius-.001)
    inner=box(x,y,z-1,2*(a+r-radius),2*(r-radius),radius*2+2,r-radius-.001)
    return outer.cut(inner)


def motor_lead():
    m=Model("TT_lead_pair","One red/black pair in two turns at different heights. Count once per motor.")
    for j,shade in enumerate([RED,BLACK]):
        r=14
        z=.73+3.55*j
        rise=1.65
        # Two tangent semicircles connected by a smooth ramp at the far side.
        # The two conductors occupy different levels of the same 8.4 mm packet.
        a=3
        h=rise/2
        radius=(a*a+h*h)/(2*h)
        q=radius-sqrt(radius**2-(a/2)**2)
        line=cq.Edge.makeLine
        arc=cq.Edge.makeThreePointArc
        spine=cq.Wire.assembleEdges([
            line((-19,-r,z),(a,-r,z)),
            arc((a,-r,z),(a+r,0,z),(a,r,z)),
            arc((a,r,z),(a/2,r,z+q),(0,r,z+h)),
            arc((0,r,z+h),(-a/2,r,z+rise-q),(-a,r,z+rise)),
            arc((-a,r,z+rise),(-a-r,0,z+rise),(-a,-r,z+rise)),
            line((-a,-r,z+rise),(17,-r,z+rise))
        ])
        jacket=cq.Solid.sweep(cq.Wire.makeCircle(.73,(-19,-r,z),X),[],spine,True,False)
        m.add("Jacket",shade,jacket)
        m.add("Bare_ends",COPPER,cyl(-21,-r,z,.38,2,X),cyl(17,-r,z+rise,.38,4,X))
    return m


def usb():
    m=Model("USB_A_to_C","Coiled USB cable envelope. Four turns shown schematically. No data or power qualification.")
    for i in range(4):
        m.add("Coil",INK,oval(0,0,i*3,21.2,21.5,1.46))
    m.add("A_shell",GREY,box(-9,-6,0,18,14,7,.82))
    m.add("A_plug",STEEL,box(-24,-6,1.18,12,12,4.64,.21).cut(box(-26,-6,1.6,11,11.2,3.8)))
    m.add("A_contact",WHITE,box(-25,-6,2,9,10.9,1.8))
    m.add("A_boot",INK,box(3,-6,1.5,6,5,4,.8))
    m.add("C_shell",GREY,box(15.6,5.6,7.78,14.4,10.55,6.16,.95))
    m.add("C_plug",STEEL,box(27,5.6,9.56,8.4,8.57,2.59,.65).cut(box(29,5.6,10.09,6,7,1.53)))
    m.add("C_boot",INK,box(5.4,5.6,9,6,5,4,.8))
    return m


def harness():
    m=Model("Protected_harness","Provisional layout only. Switch, fuse holder, paired terminals. Ratings and wiring pending.")
    m.add("Switch",BLACK,box(-14,0,0,12,20,11.44,1.2))
    m.add("Bezel",GREY,box(-14,0,11.44,14.65,22,1.15,.8))
    m.add("Rocker",RED,box(-14,0,12.59,10.82,16.78,2.92,.96))
    m.add("Holder",INK,box(6,8,0,14.6,9.75,8.7,.75))
    m.add("Fuse","E28923",box(6,8,8.7,11.45,5.68,4.23,.58))
    for s,shade in [(1,RED),(-1,BLACK)]:
        y=8*s
        m.add("Tails",shade,cyl(-26,y,2,1.05,6,X))
        m.add("Exposed",STEEL,cyl(-31,y,2,.5,5,X))
        if s>0:
            m.add("Cord",shade,cyl(-8,y,3,1.05,6.7,X),cyl(13.3,y,3,1.05,4.7,X))
        else:
            m.add("Cord",shade,cyl(-8,y,3,1.05,26,X))
        block=box(24.5,y,0,13,14.7,10.9,.8)
        for j in (-1,0,1):
            v=y+j*4.65
            m.add("Lever",YELLOW if s>0 else STEEL,box(24.38,v,10.9,10.35,3.68,1.4,.4))
            block=block.cut(cyl(28,v,4.39,1.83,6,X))
        m.add("Distribution",GREY,block)
    return m


def build(k):
    if k in ("P17a","P17b","P17c"):
        return jumper(k)
    return {"P15":breadboard,"P16":perfboard,"P19":usb,"P22":harness,"P37":motor_lead}[k]()
