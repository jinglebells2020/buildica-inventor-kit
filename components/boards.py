"""Controller, sensors and power modules. See design/CAD for the visual references."""
from .geometry import (Model, box, cyl, tube, plate, edge_header, trim, stations,
                       underside, X, Y, INK, BLACK, STEEL, SILVER, GOLD, WHITE,
                       GREY, RED, BLUE, GREEN, CREAM, SKY, TEAL)


def esp32():
    m = Model("ESP32_USB_C", "30-pin example. 2.54 pin pitch, 25.4 between rows. USB end at -X.")
    holes = [(x,y,1.1) for x in (-22.35,23.6) for y in (-11.6,11.6)]
    m.add("PCB", "172D30", plate(.6,0,7.85,50.8,28,1.4,holes))
    underside(m, 7.85, 1.4, (-12.7,12.7),15)
    m.add("Module", GREEN, box(12.25,0,9.25,24.3,18,.9,.3))
    m.add("RF_shield", STEEL, box(9.44,0,10.15,16.8,15.6,2.8,.7))
    for y in stations(7,2.15):
        m.add("Antenna", GOLD, box(21.6,y,10.15,4.2,.55,.04))
    for i,y in enumerate(stations(6,2.15)):
        m.add("Antenna", GOLD, box(19.8 if i%2 else 23.4,y,10.15,.55,1.6,.04))
    m.add("USB_C", SILVER, box(-22.1,0,9.25,7.8,9.05,3.3,.35).cut(box(-24,0,9.86,6,7.5,2)))
    m.add("Tongue", INK, box(-23.2,0,10.55,4.4,6,.55))
    for y in (-7.13,7.13):
        m.add("Switches",STEEL,box(-22.3,y,9.25,3.6,3.6,1.6,.15))
        m.add("Buttons",BLACK,cyl(-22.3,y,10.85,1.12,.75))
    m.add("ICs",INK,box(-10.93,-2.56,9.25,10,4,1.45,.15),box(-6.1,5.73,9.25,4.54,2.48,1.45,.18))
    for y in (-5, -.12):
        for x in stations(8,1.27,-10.93):
            m.add("IC_leads",STEEL,box(x,y,9.25,.45,.88,.54))
    return m


def oled():
    m=Model("SSD1306_OLED","27 mm PCB with four 2.2 mm corner holes. Four pins on +Y edge.")
    holes=[(x,y,1.1) for x in (-11.52,11.52) for y in (-11.56,11.56)]
    m.add("PCB",BLUE,plate(0,0,7.66,27,27,1.44,holes))
    underside(m,7.66,1.44,[12.18],4)
    return (m.add("Frame",INK,box(0,-.53,9.1,26.4,18.92,1.44,.4))
             .add("Glass","33425E",box(0,-.53,10.54,25.69,18.32,.91,.24))
             .add("Screen","101A31",box(0,.3,11.45,21.8,11.17,.11)))


def driver():
    m=Model("DRV8833","Two rows of eight pins. 16.6 between rows. Carrier boards vary.")
    m.add("PCB",BLUE,box(0,0,7.8,26,20,1.6,.42))
    underside(m,7.8,1.6,[-8.3,8.3],8,1.32)
    m.add("Bridge",INK,box(0,0,9.4,6.2,4.6,1.56,.24))
    for s in (-1,1):
        for x in stations(8,.68):
            m.add("Leads",STEEL,box(x,s*2.85,9.4,.36,1.1,.42))
        for y in stations(3,3):
            m.add("Caps",CREAM,box(7*s,y,9.4,2.3,1.34,1.1))
    return m


def sonar():
    m=Model("HC_SR04","Transducer diameter 16 on 26 centres. Pin edge at -Y. Check PCB revision.")
    holes=[(x,y,.72) for x in (-21.2,21.2) for y in (-8.7,8.7)]
    m.add("PCB",BLUE,plate(0,0,0,45,20,1.6,holes))
    edge_header(m,4,1.6,-10,Y,-1)
    for x in (-13,13):
        m.add("Barrel",STEEL,tube(x,0,1.6,8,6.9,12))
        m.add("Membrane",BLACK,cyl(x,0,1.6,6.86,10.75))
        m.add("Dish",GREY,cyl(x,0,12.35,5.4,.21))
        m.add("Mesh",SILVER,cyl(x,0,12.56,4.65,.05))
    m.add("Clock",SILVER,box(0,.95,1.6,8.5,3.41,3.04,.96))
    return m


def sensors(k):
    label, w, d, n, col, holes = {
        "P08": ("QMI8658",17,18,6,BLUE,[(x,-10.2,1.23) for x in (-6.25,6.25)]),
        "P10": ("DHT11",16,27,3,GREEN,[(0,-15.25,1.15)]),
        "P11": ("Microphone",16,37,4,RED,[(0,7.67,1.5)]),
        "P34": ("KY_018",15,18,3,INK,[(x,-10.4,.96) for x in (-5.54,5.54)]),
        "P35": ("TCRT5000",14,34,3,BLUE,[(0,6.49,1.38)])
    }[k]
    m=Model(label, f"Representative {w} × {d} PCB. {n} right-angle pins. Confirm vendor revision.")
    m.add("PCB",col,plate(0,-3.5,0,w,d,1.6,holes))
    edge_header(m,n,1.6,d/2-3.5)
    if k=="P08":
        m.add("IMU",INK,box(0,-4.2,1.6,3.1,3.1,1.15,.12))
        for x in (-5.6,5.6):
            for y in (-4.4,-1.4):
                m.add("Capacitors",CREAM,box(x,y,1.6,1.95,1.25,.83))
    elif k=="P10":
        shell = box(0,-4.9,1.6,12.3,15.8,6.4,.8)
        vents=[box(x,y,6.55,2.25,1.08,2) for x in stations(3,3.45)
               for y in stations(6,2.1,-4.9)]
        m.add("Vented_cap","3BA9EB",shell.cut(*vents))
    elif k=="P11":
        m.add("Electret",STEEL,cyl(0,-16.14,1.6,4.85,10))
        m.add("Mic_face",BLACK,cyl(0,-16.14,11.6,3.99,.14))
        trim(m,0,-6.65,1.6,8.63)
        m.add("Chip",INK,box(0,2.16,1.6,5.6,4.4,1.4))
    elif k=="P34":
        for x in (-1.72,1.72):
            m.add("Wires",STEEL,cyl(x,-7.38,1.6,.32,2.9))
        m.add("LDR","BF5728",cyl(0,-7.38,4.5,3.27,2.14))
        m.add("Face",CREAM,cyl(0,-7.38,6.64,2.89,.07))
        for x in stations(5,.8):
            m.add("Track","CA733E",box(x,-7.38,6.71,.25,4,.07))
        m.add("Divider",INK,box(0,-1.4,1.6,3.6,1.6,1.2))
    else:
        m.add("Optical_block",INK,box(0,-15,1.6,10.8,6.2,5.4,.6))
        for x,tint in [(-2.66,SKY),(2.66,BLACK)]:
            m.add("Optics",tint,cyl(x,-15,7,2.05,2.5))
        trim(m,0,-6,1.6,6.98)
        m.add("Chip",INK, box(0,.77,1.6,5.7,4.38,1.37))
    return m


def controls(k):
    if k=="P13":
        m=Model("EC11","Five pins. Nominal knob axis at X +6. Board extends to X +16.5.")
        holes=[(x,y,1.1) for x in (-2.16,14.70) for y in (-7.52,7.52)]
        m.add("PCB","5B3140",plate(3,0,0,27,19,1.43,holes))
        edge_header(m,5,1.43,-10.5,X,-1,6)
        m.add("Encoder",STEEL,box(6,0,1.43,12.2,12.2,6.07,.55))
        m.add("Sleeve",SILVER,cyl(6,0,7.5,3.55,5.1))
        m.add("Knob",BLACK,cyl(6,0,12.6,7.45,16.2))
        m.add("Pointer",WHITE,box(6,4.15,28.8,1,5,.15))
    elif k=="P14":
        m=Model("XY_joystick","Neutral cap position only. Check swept clearance and switch travel.")
        holes=[(x,y,1.38) for x in (-11.3,17.3) for y in (-10.21,10.21)]
        m.add("PCB",INK,plate(3,0,0,34,26,1.54,holes))
        edge_header(m,5,1.54,-14,X,-1,6)
        m.add("Gimbal",STEEL,box(6.25,0,1.54,16.7,16.7,9.5,1))
        m.add("Pots",GREEN,box(-3.73,0,1.54,3.24,12.5,8.5,.5),box(6.25,9.98,1.54,12.5,3.24,8.5,.5))
        m.add("Stem",STEEL,cyl(6.25,0,11.04,3.1,5.5))
        m.add("Boot",BLACK,cyl(6.25,0,16.54,10.92,5.73),cyl(6.25,0,22.27,6,3.32))
        m.add("Cap",GREY,cyl(6.25,0,25.59,9.09,4.99))
    elif k=="P33":
        m=Model("Buzzer","Three-pin module. Active-low behavior is a BOM selection, not simulated.")
        m.add("PCB", RED,plate(3,0,0,23,15,1.4,[(-5.3,y,1.05) for y in (-5.65,5.65)]))
        edge_header(m,3,1.4,-8.5,X,-1,6)
        m.add("Piezo",INK,cyl(7.15,0,1.4,6.15,11.52).cut(cyl(7.15,0,11.95,1.04,2)))
        m.add("Driver",BLACK,box(-2.25,0,1.4,2.8,2.65,1.5))
    else:
        m=Model("WS2812_8","Eight LED packages on 5.73 centres, three contacts at each end.")
        holes=[(x,y,.58) for x in (-24.14,24.14) for y in stations(3)]
        m.add("PCB",INK,plate(0,0,0,51,10,1.4,holes,.3))
        for x,shade in zip(stations(8,5.73),[RED,"FF9129","FFDF26","3AC563",TEAL,BLUE,"8848B6","FA5BC4"]):
            m.add("Package",WHITE,box(x,0,1.4,5,5,1.88,.16))
            m.add("Lens",shade,cyl(x,0,3.28,1.84,.2))
    return m


def power(k):
    if k=="P20":
        m=Model("Holder_4AA","Closed switched holder. No cells installed. Leads shown stowed within the outline.")
        m.add("Case",INK,box(0,0,0,64,60,14.7,1.42))
        m.add("Gasket",BLACK,box(0,0,14.7,63.25,59.3,.5,.5))
        m.add("Cover",INK,box(0,0,15.2,63.95,59.95,1.75,.83))
        m.add("Door",GREY,box(-5.2,0,16.95,48.5,54.5,.24,.4))
        for i in range(6):
            m.add("Grip",INK,box(-25.5+1.22*i,0,17.19,.7,17,.49))
        m.add("Bezel",BLACK,box(25.1,-5,16.95,8.4,17,.65,.7))
        m.add("Slider",GREY,box(25.1,-7.4,17.6,5.85,7.95,1.37,.35))
        m.add("Flag",RED,box(25.1,-.85,17.6,5.55,4.7,.14))
        m.add("Grommet",BLACK,box(25,18.2,16.95,7.5,6.2,1.95,.6))
        for y,s in [(16.9,RED),(19.15,BLACK)]:
            m.add("Leads",s,cyl(-12,y,18.08,.69,33.25,X))
    elif k=="P21":
        m=Model("LM2596","45 × 23 carrier. Four terminal holes. Verify the supplier layout and inductor height.")
        holes=[(x,y,1.1) for x in (-20.3,20.3) for y in (-8.91,8.91)]
        m.add("PCB",BLUE,plate(0,0,0,45,23,1.6,holes))
        for x in (-16.3,16.3):
            m.add("Capacitors",INK,cyl(x,0,1.6,4.16,11.1))
            m.add("Seal",SILVER,cyl(x,0,12.7,3.7,.2))
        m.add("Inductor",GREY,cyl(5.2,4.4,1.6,5.85,7.3))
        m.add("Switching_IC",INK,box(-6.1,4,1.6,8.7,10,4,.25))
        trim(m,-5,-6,1.6,9)
        m.add("Diode",BLACK,box(6,-6,1.6,7.9,4,2.9,.35))
    else:
        m=Model("Servo_breakout","Provisional board with terminal block and 2 × 3 pins. Confirm before drilling.")
        m.add("PCB",GREEN,box(0,0,0,26,14,1.58,.35))
        body=box(-8,0,1.58,8.51,10.51,7.29,.37)
        for y in (-2.54,2.54):
            body=body.cut(box(-11.5,y,2.75,4,3.5,3.4))
            m.add("Terminals",STEEL,cyl(-8,y,8.87,1.73,.41))
        m.add("Terminal_block",BLUE,body)
        for x in (3.32,10.1):
            for y,shade in zip(stations(3),[INK,RED,"DD9229"]):
                m.add("Header",shade,box(x,y,1.58,2.5,2.5,2.65,.16))
                m.add("Contacts",GOLD,box(x,y,4.23,.64,.64,5.75))
    return m
