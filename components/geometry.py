"""CadQuery building blocks. Boxes use footprint centre and bottom Z.
A cylinder's coordinates specify the centre of its starting face. Units are mm.
Material group names are descriptive only. Models have no electrical netlist.
"""
from collections import defaultdict
import math
import cadquery as cq

Z = (0, 0, 1)
X = (1, 0, 0)
Y = (0, 1, 0)
ZERO = (0, 0, 0)
PITCH = 2.54
INK, BLACK, GREY = "202B32", "12161C", "4C5961"
STEEL, SILVER, GOLD = "A2B1BC", "DCE1E1", "E6A940"
WHITE, CREAM = "F6F7F0", "EFE2BE"
RED, BLUE, GREEN, YELLOW = "D73D30", "235FAD", "12745C", "FFCA20"
COPPER, TEAL, SKY = "BB673A", "1A9DA2", "77C8FC"


def box(x, y, z, w, d, h, r=0):
    if r:
        return (cq.Workplane("XY").box(w, d, h, centered=(True, True, False))
                .edges("|Z").fillet(r).val().translate((x,y,z)))
    return cq.Solid.makeBox(w, d, h, (x-w/2, y-d/2, z))


def cyl(x, y, z, r, h, axis=Z):
    return cq.Solid.makeCylinder(r, h, (x,y,z), axis)


def tube(x, y, z, r, inner, h, axis=Z):
    a, b, c = axis
    return cyl(x,y,z,r,h,axis).cut(cyl(x-a,y-b,z-c,inner,h+2,axis))


def hexagon(x, y, z, flats, height, bore=0):
    shape = cq.Workplane("XY").polygon(6, 2*flats/math.sqrt(3)).extrude(height).val()
    if bore:
        shape = shape.cut(cyl(0, 0, -1, bore, height+2))
    return shape.translate((x,y,z))


def plate(x, y, z, w, d, h, holes=(), radius=.6):
    """Vertical round holes specified as absolute (x,y,radius)."""
    shape = box(x,y,z,w,d,h,radius)
    cutters = [cyl(a,b,z-1,r,h+2) for a,b,r in holes]
    return shape.cut(*cutters) if cutters else shape


def stations(n, pitch=PITCH, origin=0):
    return [origin+(i-(n-1)/2)*pitch for i in range(n)]


def combine(shapes):
    return cq.Compound.makeCompound(list(shapes))


def color(hexcode):
    return cq.Color(*[int(hexcode[i:i+2],16)/255 for i in (0,2,4)], 1., False)


class Model:
    """One physical reference, optionally split into multiple packed pieces."""
    def __init__(self, label, note):
        self.label, self.note = label, note
        self.groups = defaultdict(list)

    def add(self, group, shade, *shapes):
        self.groups[(group,shade)].extend(shapes)
        return self

    def solid(self):
        return combine(s for group in self.groups.values() for s in group)

    def as_assembly(self, key):
        out = cq.Assembly(name=key+"_"+self.label)
        for index, ((group,shade),parts) in enumerate(self.groups.items(),1):
            out.add(combine(parts), name=f"{key}_{index:02}_{group}", color=color(shade))
        return out

    def append(self, other, xyz, name):
        for (group, shade), shapes in other.groups.items():
            self.add(name+"_"+group,shade,*(obj.translate(xyz) for obj in shapes))
        return self


def underside(m, z, height, rows, n, tip=.68):
    """Model the exposed portion of each pin and its insulating rail."""
    for y in rows:
        m.add("Spacer",BLACK,box(0,y,z-2.5,PITCH*n,2.4,2.5,.22))
        for x in stations(n):
            m.add("Plugs",GOLD,box(x,y,0,.63,.63,z-2.5))
            m.add("Pin_tails",SILVER,box(x,y,z+height,.63,.63,tip))


def edge_header(m, n, z, face, axis=Y, sign=1, length=7):
    """Right-angle header on the selected straight edge of a PCB."""
    if axis == Y:
        m.add("Collar",INK,box(0,face-1.27*sign,z,PITCH*n,2.54,2.5,.2))
        for x in stations(n):
            m.add("Contacts",GOLD,box(x,face+length*.5*sign,z+.92,.61,length,.61))
    else:
        m.add("Collar",INK,box(face-1.27*sign,0,z,2.54,PITCH*n,2.5,.2))
        for y in stations(n):
            m.add("Contacts",GOLD,box(face+length*.5*sign,y,z+.92,length,.61,.61))


def trim(m,x,y,z,h):
    m.add("Trimmer", BLUE, box(x,y,z,6.8,4.2,h-1,.32))
    m.add("Adjuster", GOLD, cyl(x-1.5,y,z+h-1,1.22,1).cut(box(x-1.5,y,z+h-.45,3,.44,1)))
