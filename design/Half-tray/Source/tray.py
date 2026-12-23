"""All dimensions in mm. Global origin at the centre of the underside of the floor."""
import cadquery as cq
from functools import lru_cache

def vector(s):
    return s.BoundingBox()

def single(s):
    s=s.clean()
    assert s.isValid() and len(s.Solids())==1, (s.isValid(),len(s.Solids()))
    return s.Solids()[0]

def zero(s):
    b=vector(s)
    return s.translate((-b.xmin,-b.ymin,-b.zmin))

def slab(x,y,w,h,z=3,z0=0):
    return cq.Solid.makeBox(w,h,z,(x,y,z0))

# Reference profile. Length is measured along each wall.
# Equal base reveal. Base and exterior wall arcs are concentric.
BASE_X, BASE_Y = 304.8, 228.6    # Mat listing, 12 x 9 inches
BASE_R = 5.0                     # Estimated from mat photo
MARGIN = 4.
WALL = 3.
OUTER_R = BASE_R - MARGIN
INSIDE_R = 1.0    # Independent fillet. This adds material at the corners.
if OUTER_R <= 0:
    raise ValueError('The base radius must exceed the lip width.')
OUTER_X = BASE_X - 2*MARGIN
OUTER_Y = BASE_Y - 2*MARGIN
OPEN_X, OPEN_Y = OUTER_X-2*WALL, OUTER_Y-2*WALL
MAT_THICKNESS = 2.032   # Nominal 0.08 inches.
# Round to a whole number of nominal print layers in the printed parts.
LAYER = 0.2
GAUGE_THICKNESS = round(round(MAT_THICKNESS / LAYER)*LAYER, 4)
TIP_TARGET = 0.8
TAB_LENGTH, TAB_THICKNESS, BEVEL = 10., 3., .75
TAB_HEIGHT = round(round((MAT_THICKNESS+TIP_TARGET)/LAYER)*LAYER, 4)
TIP_EXPOSURE = TAB_HEIGHT - MAT_THICKNESS
if MAT_THICKNESS <= 0 or TIP_EXPOSURE <= 0:
    raise ValueError("Use positive mat thickness and tip exposure.")
RIM_Z = 43.

def locating_tab():
    """Flat crest and 45-degree ends. The root overlaps the wall for a solid union."""
    half=TAB_LENGTH/2
    shoulder=TAB_HEIGHT-BEVEL
    points=[(-half,-.55),(-half,shoulder),(-half+BEVEL,TAB_HEIGHT),
            (half-BEVEL,TAB_HEIGHT),(half,shoulder),(half,-.55)]
    return (cq.Workplane('XZ').polyline(points).close().extrude(TAB_THICKNESS)
            .val().translate((0,TAB_THICKNESS/2,RIM_Z)))

def tab_sample():
    """A short wall printed upright on a small foot. The rim matches the tray."""
    foot=slab(-16,-6,32,12,2)
    wall=slab(-16,-1.5,32,3,10,2)
    return single(foot.fuse(wall,locating_tab().translate((0,0,12-RIM_Z))))

def whole():
    foot=cq.Workplane('XY').box(BASE_X,BASE_Y,3,centered=(True,True,False)).edges('|Z').fillet(BASE_R).edges('<Z').chamfer(.25).val()
    outer=cq.Workplane('XY').box(OUTER_X,OUTER_Y,40,centered=(True,True,False)).edges('|Z').fillet(OUTER_R).val().translate((0,0,3))
    hollow=cq.Workplane('XY').box(OPEN_X,OPEN_Y,42,centered=(True,True,False)).edges('|Z').fillet(INSIDE_R).val().translate((0,0,2))
    ring=outer.cut(hollow)
    b=locating_tab()
    short=b.rotate((0,0,0),(0,0,1),90)
    u,v=(OUTER_X-WALL)/2,(OUTER_Y-WALL)/2
    peaks=[b.translate((x,y,0)) for x in (65-BASE_X/2,BASE_X/2-65) for y in (-v,v)]
    peaks += [short.translate((x,0,0)) for x in (-u,u)]
    return single(foot.fuse(ring,*peaks))

@lru_cache(None)
def joint(clear=False):
    """A floor key. Female contour has 0.25 mm nominal clearance on each flank."""
    side=.25 if clear else 0.
    depth=7+side
    h=6+side
    u=6+depth*(2/7)+side
    path=[(-3,-h),(0,-h),(depth,-u),(depth,u),(0,h),(-3,h)]
    obj=(cq.Workplane('XY').polyline(path).close().extrude(5 if clear else 3)
        .edges('|Z').fillet(1).val())
    return obj.translate((0,0,-1 if clear else 0))

def at_key(x,y,angle,clear):
    return joint(clear).rotate((0,0,0),(0,0,1),angle).translate((x,y,0))

def split(tray):
    """Left half has the keys. Drop the right half onto them from above."""
    left=tray.intersect(slab(-170,-125,170,250,RIM_Z+TAB_HEIGHT+4,-2))
    right=tray.intersect(slab(0,-125,170,250,RIM_Z+TAB_HEIGHT+4,-2))
    stations=(-84,-42,0,42,84)
    plugs=[at_key(0,y,0,False) for y in stations]
    cuts=[at_key(0,y,0,True) for y in stations]
    return {'Tray-L':single(left.fuse(*plugs)), 'Tray-R':single(right.cut(*cuts))}

def slot_gauge():
    """Small test block for checking the height of the tip beyond the mat."""
    # 2 mm gauge includes the same four R5 corners as the full base.
    blank=(cq.Workplane('XY').box(28,16,GAUGE_THICKNESS,centered=(True,True,False))
           .edges('|Z').fillet(BASE_R).val())
    w,d=TAB_LENGTH+.6,TAB_THICKNESS+.6
    gauge=single(blank.cut(slab(-w/2,-d/2,w,d,MAT_THICKNESS+2,-1)))
    seated=gauge.translate((0,0,12))
    sample=tab_sample()
    assert seated.intersect(sample).Volume()<1.e-5
    assert abs(sample.BoundingBox().zmax-seated.BoundingBox().zmax-(TAB_HEIGHT-GAUGE_THICKNESS))<1.e-5
    return zero(gauge)

def coupons():
    """Test the floor key, divider slots and locating tab."""
    a=single(slab(-18,-14,18,28).fuse(joint(False)))
    b=single(slab(0,-14,18,28).cut(joint(True)))
    q=single(slab(0,0,32,18,2).cut(slab(14.75,8.75,2.5,12,4,-1)))
    return {'Key-A':zero(a),'Key-B':zero(b),'Slot':zero(q),'Tab-sample':zero(tab_sample()), 'Gauge':slot_gauge()}

def tray_parts():
    tray=whole()
    a=split(tray)
    return a,{k:zero(v) for k,v in a.items()}
