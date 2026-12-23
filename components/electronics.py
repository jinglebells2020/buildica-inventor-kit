"""Through-hole and panel parts. One reference per unit, including untrimmed leads."""
import cadquery as cq
from .geometry import (Model, box, cyl, tube, plate, stations, hexagon, X, Y, INK,
                       BLACK, GOLD, STEEL, SILVER, COPPER, WHITE, RED, BLUE, SKY)


def axial(k):
    label, length, case, r, lead, body, stripe = {
        "P28": ("Resistor",52,6.6,1.26,.24,SKY,INK),
        "P23-resistor": ("Divider",23,6.3,1.20,.24,SKY,INK),
        "P31c": ("Rectifier",52,5.2,1.37,.4,INK,SILVER),
        "P41": ("1N4148",51,3.94,.965,.235,"E87025",BLACK)
    }[k]
    resistor = k in ("P28","P23-resistor")
    m=Model(label, f"{length} overall along X. "+("Colour bands are illustrative." if resistor
                                                else "Cathode band at the negative X end of the drawing."))
    for x in (-length/2,case/2):
        m.add("Terminals",STEEL,cyl(x,0,r,lead,(length-case)/2,X))
    m.add("Body",body,cyl(-case/2,0,r,r-.04,case,X))
    if resistor:
        for x,shade in zip([-2.57,-1.51,-.45,.61,2.13],["793F24",INK,"79285B",RED,"763828"]):
            m.add("Bands",shade,tube(x,0,r,r,r-.04,.32,X))
    else:
        m.add("Band",stripe,tube(-case/2+.36,0,r,r,r-.04,.62,X))
    return m


def disc(short=False):
    h,r,l = (3.1,3.5,26.3) if short else (3.62,3.5,26)
    m=Model("Ceramic","7 mm dipped disk. Assumed 2.54 lead pitch. Value and voltage unselected.")
    m.add("Body","DC742B",cyl(0,-l/2+r,0,r,h))
    for x in [-1.27,1.27]:
        y0=-l/2+r
        pin=cyl(x,y0,h/2,.24,l-r,Y).cut(cyl(0,y0,-1,r,h+2))
        m.add("Leads",STEEL,pin)
    if short:
        for key,os in m.groups.items():
            m.groups[key]=[a.rotate((0,0,0),(0,0,1),-90) for a in os]
    return m


def dip(k):
    label,n,w={"P42":("NE555",8,9.72),"P43":("LM358",8,9.72),
               "P44":("74HC595",16,19.30),"P23":("74AHCT125",14,19.05)}[k]
    m=Model(label, f"DIP-{n} with 7.62 row spacing and 2.54 pin pitch. Index mark by pin 1.")
    case=box(0,0,3.42,w,6.32,3.30,.3)
    case=case.cut(cyl(-w/2,0,5.95,1.17,1),cyl(-w/2+1.52,-2.12,6.52,.4,.5))
    m.add("Body",INK,case)
    for x in stations(n//2):
        for s in [-1,1]:
            m.add("Pins",STEEL,box(x,s*3.81,0,.49,.27,4.58),
                  box(x,s*3.5525,4.58,.96,.785,.28))
    return m


def logic_set():
    m=Model("Logic_interface","Provisional set. One 74AHCT125, two short resistors and two ceramic discs.")
    m.append(dip("P23"),(0,0,0),"Buffer")
    for j,s in enumerate([-1,1]):
        m.append(disc(True),(0,8.5*s,0),f"Cap{j+1}")
        m.append(axial("P23-resistor"),(0,14*s,0),f"R{j+1}")
    return m


def semiconductor(k):
    if k=="P31a":
        m=Model("MOSFET_TO220","Uninsulated TO-220 mechanical example. Verify the actual tab and pinout.")
        m.add("Tab",STEEL,plate(-10.9,0,0,7.2,10.25,1.32,[(-11.45,0,1.78)],.5))
        m.add("Body",INK,box(-2.95,0,0,8.7,10.25,4.54,.23))
        for y in stations(3):
            m.add("Legs",STEEL,box(7.95,y,1.6,13.1,.85,.52))
        return m
    label="NPN" if k=="P31b" else "PNP"
    m=Model(label+"_TO92","TO-92 with the flat up. 1.27 pin pitch. Electrical pin order unspecified.")
    case=cyl(-10.5,0,2.4,2.4,5.06,X).cut(box(-7.97,0,3.72,7,7,4))
    m.add("Body",INK,case)
    for y in stations(3,1.27):
        m.add("Leads",STEEL,box(2.53,y,2.115,15.94,.44,.39))
    return m


def led(shade=RED):
    m=Model("LED_5mm","Single 5 mm LED with 5.8 flange. Twenty devices in kit, four each of five colours.")
    m.add("Dome",shade,cq.Solid.makeSphere(2.5,(0,-14,2.9),(0,-1,0),0,90,360))
    m.add("Lens",shade,cyl(0,-14,2.9,2.5,4.9,Y),cyl(0,-9.1,2.9,2.9,.86,Y))
    for s in (-1,1):
        end=16.5 if s==1 else 15.1
        m.add("Legs",STEEL,box(s*1.27,(end-8.24)/2,2.665,.47,end+8.24,.47))
    return m


def panel(k):
    if k=="P39":
        m=Model("Pot_10k","16 mm body, M7 bushing and 6 mm shaft. Washer and panel nut shown fitted.")
        m.add("Housing",STEEL,cyl(0,0,0,7.62,4.75),cyl(0,0,4.75,8,.82))
        m.add("Board",COPPER,cyl(0,0,5.57,7.94,1.7))
        m.add("Lid",SILVER,cyl(0,0,7.27,7.77,3.23))
        for x in (-4,0,4):
            lug=plate(x,-10,6.34,2.5,8,.48,[(x,-12.36,.84)],.4)
            m.add("Eyelets",STEEL,lug.cut(cyl(0,0,5,7.94,3)))
        m.add("M7_bushing",STEEL,cyl(0,0,10.5,3.5,6.5))
        m.add("Washer",SILVER,tube(0,0,12.5,5.5,3.56,.4))
        m.add("Panel_nut",STEEL,hexagon(0,0,12.9,10,2.4,3.53))
        m.add("Spindle",SILVER,cyl(0,0,17,3,8.5).cut(box(0,0,22.1,.72,7,4)))
    elif k=="P45":
        m=Model("Slide_SPDT","24 × 6.5 flange. Two 2.4 bores at 19 centres. Lever offset 2 to the left.")
        m.add("Case",INK,box(0,0,4.2,14,6.5,5.16,.23))
        m.add("Flange",STEEL,plate(0,0,9.36,24,6.5,.64,[(x,0,1.2) for x in (-9.5,9.5)],.44))
        m.add("Toggle",BLACK,box(-2,0,10,3.2,3,5,.18))
        for x in (-4,0,4):
            m.add("Pins",STEEL,box(x,0,0,.54,1.62,4.2))
    elif k=="P30":
        m=Model("Button_6mm","Four leads. 5 mm above board, 3.45 mm pins.")
        m.add("Shell",INK,box(0,0,3.45,6,6,3,.22))
        m.add("Plate",STEEL,box(0,0,6.45,5.92,5.92,.32,.15))
        m.add("Push",BLACK,cyl(0,0,6.77,1.72,1.68))
        for x in (-2.25,2.25):
            for s in (-1,1):
                m.add("Terminals",STEEL,box(x,s*3.5,0,.68,.4,3.7),box(x,s*3.35,3.7,.68,.7,.4))
    else:
        m=Model("Male_header_40","One straight 1 × 40 male strip on a 2.54 pitch. Pins lie along Y.")
        for x in stations(40):
            m.add("Spacers",INK,box(x,-1.42,0,2.54,2.54,2.54,.3))
            m.add("Pins",GOLD,box(x,-4.23,.95,.64,3.08,.64),box(x,2.81,.95,.64,5.92,.64))
    return m


def electrolytic():
    m=Model("Electrolytic","Largest modeled variant. 8 mm body with untrimmed leads.")
    m.add("Can","173A59",cyl(-13.6,0,4,4,12.6,X))
    m.add("Vent",STEEL,cyl(-14,0,4,3.6,.4,X))
    for y,L in [(-1.55,14),(1.55,15)]:
        m.add("Pins",SILVER,cyl(-1,y,4,.264,L,X))
    return m
