"""Inventor R2 drop-in drive cassette. CadQuery, dimensions in millimetres.

modify(base) modifies the 142 x 70.5 x 36 bin in local assembly coordinates.
parts() returns the sole printed retainer in the same coordinates.
coupon(modified_bin) returns a partial drive bin for a one-motor test.
The same final retainer works on both the full and the partial bin.
"""
import cadquery as cq

MOTOR_CENTRES=((-57.5,-21.95,13.0),(57.5,-21.95,13.0))  # shafts along X, cans toward +Y
WHEEL_CENTRES=((-85.0,-21.95,13.0),(85.0,-21.95,13.0))
BATTERY_ORIGIN=(0.,0.,4.4)  # P20 fitted switch and leads, rotate 180 degrees round Z
BOLT=(41.,-6.,17.)          # M3 x 10, thread tip here, button head bears at z=27
NUT=(41.,-6.,19.6)          # 5.5 across flats by 2.4 thick, flats normal to X
AXLE_Y=-21.95
BAR_Y=-6.
BAR_Z=23.8
BAR_WIDTH=11.
BAR_DEPTH=3.2
BAR_LENGTH=140.
def _box(x,y,z,w,d,h,r=0):
    s=cq.Workplane('XY').box(w,d,h,centered=(True,True,False))
    if r:s=s.edges('|Z').fillet(r)
    return s.val().translate((x,y,z))
def _cyl(origin,r,h,axis=(0,0,1)):
    return cq.Solid.makeCylinder(r,h,origin,axis)
def _solid(s):
    s=s.clean()
    if not s.isValid() or len(s.Solids())!=1:raise ValueError('Expected one connected solid')
    return s.Solids()[0]
def _shape(s):
    if isinstance(s,cq.Workplane):return s.val()
    return s
def _keyway():
    # Hex pocket open towards +Y, nut loads before installing power pack.
    a=2.98     # 5.96 across flats, 0.23 clearance per flat
    b=a/(3**.5)
    path=[(-a,9.),(a,9.),(a,-b),(0.,-2*b),(-a,-b)]
    return cq.Workplane('XY',origin=(41.,BAR_Y,17.8)).polyline(path).close().extrude(3.).val()
def modify(base):
    """Input a plain bin with 2 mm wall/floor and filleted exterior corners."""
    body=_shape(base)
    add=[]
    cut=[]
    for t in (-1,1):
        x=t*57.5
        # Round-bottom slots for the outer drive shafts. Drop P04 in from above.
        cut.extend([_box(t*70,AXLE_Y,13,7,7.6,26),
                    _cyl((t*70-3.5,AXLE_Y,13),3.8,7,(1,0,0))])
        # Anti-rub feature: the bar terminates inside the wall, screw locks X.
        cut.append(_box(t*70,BAR_Y,23.4,7,11.8,4.))
        # Feed *attached* motor leads up through these open rear notches.
        cut.append(_box(x,34.25,10.,18.,6.,30.))
        # Gear case flat and rear can pads stop rocking about output shaft.
        add.extend([_box(x,-6.,1.8,17,12,.8,.8),
                    _box(x,20.,1.8,15,8,3.,.8)])
        # Thin longitudinal ribs position the can and gearbox laterally.
        add.append(_box(t*44.85,16.,1.8,2.7,29.,10.2,.75))
        add.append(_box(t*44.85,-11.,1.8,2.7,9.,10.2,.75))
        # Battery cradle with 0.5 mm side-play, raised under the common bar.
        add.append(_box(t*24,0,1.8,8.,55.,2.6,1.3))
        add.append(_box(t*33.5,0.,1.8,2.,44.,7.,.65))
        add.append(_box(0,t*31.55,1.8,33.,2.1,7.,.7))
    add.append(_box(0,0,1.8,7.,55.,2.6,1.3))
    # Single support pillar for the bolted end. Metal-threaded, replaceable nut.
    add.append(_box(41.,BAR_Y,1.8,9.5,11.,22.,.8))
    cut.extend([_keyway(),_cyl((41.,BAR_Y,15.2),1.8,11.)])
    return _solid(body.fuse(*add).cut(*cut))
def parts():
    """Print flat as supplied. The right-hand Ø3.5 hole aligns with the nut post."""
    b=cq.Workplane('XY').box(BAR_LENGTH,BAR_WIDTH,BAR_DEPTH,
        centered=(True,True,False)).edges('|Z').fillet(.95).edges('|X').chamfer(.28).val()
    b=b.translate((0.,BAR_Y,BAR_Z))
    return {'Bridge':_solid(b.cut(_cyl((41.,BAR_Y,22.),1.75,7)))}
def coupon(modified_bin=None):
    """Representative right-wheel bay. Run a dry fit using the full Bridge."""
    if modified_bin is None:modified_bin=modify(sample())
    return _solid(_shape(modified_bin).intersect(_box(54.,0,-1.,38.,80,40)))
def sample():
    """Stand-in plain bin with the standard front and rear fixing pattern."""
    s=_box(0,0,0,142.,70.5,36,3.5).cut(_box(0,0,2,138.,66.5,36,1.5))
    cuts=[_cyl((x,-37,z),1.8,74,(0,1,0)) for x in (-35.5,35.5) for z in (9,27)]
    return _solid(s.cut(*cuts))
