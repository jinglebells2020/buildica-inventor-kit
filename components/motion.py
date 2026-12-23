"""Motion references. Axle centre is local zero on TT motor and wheel."""
from .geometry import (Model, box, cyl, tube, plate, hexagon, X, Y, ZERO, INK, BLACK,
                       WHITE, GREY, STEEL, SILVER, GOLD, YELLOW, BLUE)


def servo():
    m=Model("SG90","Servo body with 27.5 mounting pitch. Shaft at X −5.48. Horn kit and lead modeled separately.")
    body=box(0,0,0,23.1,12.3,22.2,.61)
    ears=plate(0,0,15.4,32.4,12,2.3,[(x,0,1.18) for x in (-13.75,13.75)],1.2)
    top=cyl(-5.48,0,22.2,5.9,3.4).fuse(cyl(1.2,0,22.2,2.65,3.2))
    m.add("Housing",BLUE,body.fuse(ears,top).clean())
    m.add("Spline",WHITE,tube(-5.48,0,25.6,2.45,.68,2.87))
    return m


def horn():
    m=Model("SG90_hardware","One illustrative horn and two small screws. Fits in bin D above the tires.")
    arm=plate(0,0,0,20,4.4,1.8,[(-6,0,1.2)]+[(x,0,.61) for x in (-1,1.5,4,6.5)],2.1)
    m.add("Arm",WHITE,arm.fuse(tube(-6,0,1.8,3.5,1.2,2.8)).clean())
    for y in (-5.6,5.6):
        m.add("Fixings",STEEL,cyl(-3,y,1.7,.82,6,X),cyl(3,y,1.7,1.68,1.2,X))
    return m


def servo_cord():
    """A stowed lead allowance in the remaining side of an SG90 pocket."""
    m=Model("SG90_lead","Coiled harness reference. Bend and connector location are illustrative.")
    for y,shade in zip((-1.55,0,1.55),("703429","E33626","F79420")):
        for i in range(3):
            r=9-1.48*i
            m.add("Loop",shade,tube(0,y-.63,10,r+.62,r-.62,1.26,Y))
    m.add("Plug",INK,box(0,0,21,7.62,2.5,11,.2))
    return m


def motor():
    m=Model("TT_dual_shaft","Axle along X through local origin. 40 span, Ø5.34 nominal. M3 holes 14.9 apart.")
    case=cyl(-10.35,0,0,11,20.7,X).fuse(box(0,13,-10.4,20.7,28,20.8)).clean()
    bores=[cyl(-12,21,z,1.6,24,X) for z in (-7.45,7.45)]
    m.add("Gearbox",YELLOW,case.cut(*bores, cyl(-12,0,0,2.7,24,X)))
    m.add("Spindle",WHITE,cyl(-20,0,0,2.67,40,X))
    for x in (-10.99,10.35):
        m.add("Bearing","DE9821",tube(x,0,0,5.4,2.7,.64,X))
    m.add("Motor_can",STEEL,box(0,38.75,-7.7,19.7,23.5,15.4,2.25))
    m.add("End_cap",GREY,box(0,51.5,-7.4,18.5,2,14.8,.82))
    for x in (-5.5,5.5):
        m.add("Terminals",GOLD,box(x,53.75,-.4,2.6,2.5,.8))
    return m


def wheel():
    m=Model("Wheel_65mm","Axle along X. 26 overall width, 65 tread diameter. Smooth 5.4 bore proxy, confirm flats.")
    # An exact cylindrical OD keeps the rolling and mounting envelope simple.
    m.add("Tyre",BLACK,tube(-12,0,0,32.5,24.85,24,X))
    core=tube(-13,0,0,6.7,2.7,26,X)
    rim=tube(-12.4,0,0,24.85,21.62,24.8,X)
    ribs=[box(0,14, -1.8,20,17,3.6).rotate(ZERO,X,k*60) for k in range(6)]
    m.add("Wheel",YELLOW,core.fuse(rim,*ribs).clean())
    for x in (-12.4,12):
        m.add("Bead",GREY,tube(x,0,0,27.8,26.6,.4,X))
    return m


def bracket():
    m=Model("TT_bracket","1.36 L bracket. Vertical hole pattern 20 × 14.6. Check actual pattern against motor.")
    angle=box(-5.32,0,0,1.36,37,22).fuse(box(0,0,0,12,37,1.36)).clean()
    holes=[cyl(-7,y,z,1.72,4,X) for y in (-10,10) for z in (3.7,18.3)]
    holes += [cyl(-7,0,11,3.65,4,X)] + [cyl(.7,y,-1,1.66,4) for y in (-12,0,12)]
    m.add("Bracket",STEEL,angle.cut(*holes))
    return m


def pan_tilt():
    m=Model("Pan_tilt","Disassembled reference set with four loose screws. Check the purchased servo frame.")
    base=plate(-15,0,0,34,42,3.4,[(-15,0,3.45)]+
               [(x,y,1.45) for x in (-27,-3) for y in (-16,16)],3.2)
    for x in (-30.55,.55):
        wing=box(x,0,3.4,2.8,19,27.1)
        wing=wing.cut(cyl(x-2,0,22,3.55,4,X),cyl(x-2,0,10,1.8,4,X))
        base=base.fuse(wing)
    m.add("Pan",INK,base.clean())
    m.add("Hub",GREY,tube(-15,0,3.4,9.2,3.5,1.1))
    cradle=plate(17,0,0,24,38,3.2,[(17,0,4.9)]+
                 [(x,y,1.5) for x in (10,24) for y in (-13,13)],2.4)
    for x in (5.65,28.35):
        upright=box(x,0,3.2,2.7,34.5,17.8)
        upright=upright.cut(cyl(x-2,0,13.35,3.1,4,X),
                            *[cyl(x-2,y,9,1.44,4,X) for y in (-9,9)])
        cradle=cradle.fuse(upright)
    for y in (-16.5,16.5):
        cradle=cradle.fuse(box(17,y,3.2,24,3.6,15.4))
    m.add("Tilt",GREY,cradle.clean())
    for y in (-17,-10,10,17):
        m.add("Hardware",STEEL,cyl(34.5,y,0,.94,6),cyl(34.5,y,6,1.75,1.32))
    return m


def fasteners(k):
    if k=="P25":
        m=Model("Standoff_M3","5.5 across flats, 10 barrel plus 6 stud. Threads simplified.")
        m.add("Brass",GOLD,hexagon(0,0,0,5.5,10).cut(cyl(0,0,-1,1.5,8)),cyl(0,0,10,1.5,6))
    elif k=="P38a":
        m=Model("Screw_M3x10","10 under head. Smooth major diameter with a cross recess. Check length.")
        head=cyl(0,0,10,2.79,2.05).cut(box(0,0,11.34,3.45,.61,1),box(0,0,11.34,.61,3.45,1))
        m.add("Steel",STEEL,cyl(0,0,0,1.5,10).fuse(head))
    else:
        m=Model("Nut_M3","5.5 across flats, 2.4 high. Smooth bore for positioning on the simplified screw.")
        m.add("Steel",SILVER,hexagon(0,0,0,5.5,2.4,1.55))
    return m


def build(k):
    choices={"P03":servo,"P04":motor,"P05":wheel,"P24":pan_tilt,"P26":bracket}
    return choices[k]() if k in choices else fasteners(k)
