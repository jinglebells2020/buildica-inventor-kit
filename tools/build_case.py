"""Build the branded, unsplit design master from the existing manufacturing solids.

Usage from the repository root: python tools/build_case.py
All dimensions in mm. This is the simultaneous-storage arrangement.
"""
from collections import Counter
from functools import lru_cache
import csv
import itertools
from pathlib import Path
import sys

import cadquery as cq
import ezdxf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assemblies"
DESIGN = ROOT / "design"
PARTS = DESIGN / "Print/STEP/Parts"
sys.path[:0] = [str(DESIGN / "Outer-box/Source"), str(ROOT / "storage/Source")]
import tray
import brand
from layout import origin, items

PALETTE = dict(cream="F5E9CE", ink="252323", yellow="FFCC19", red="E74833", green="5AB26B")
BIN_COLORS = dict(A="red", B="cream", C="yellow", D="green", E="red", F="cream",
                  P="yellow", S="red", L="yellow", U="yellow", M="yellow")


def color(hexcode):
    return cq.Color(*[int(hexcode[i:i + 2], 16) / 255 for i in (0, 2, 4)], 1., False)


def read(path):
    value = cq.importers.importStep(str(path)).val()
    assert value.isValid(), path
    return value


@lru_cache(None)
def part(key):
    return read(next(PARTS.glob(key + "-*.step")))


def center(shape, x, y, z):
    """Move the centre of the footprint to (x,y), with the bottom at z."""
    b = shape.BoundingBox()
    return shape.translate((x-b.center.x, y-b.center.y, z-b.zmin))


def overlap(a, b, eps=1e-5):
    return all(min(getattr(a, q+"max"), getattr(b, q+"max")) -
               max(getattr(a, q+"min"), getattr(b, q+"min")) > eps for q in "xyz")


def assembly():
    rows = []

    def put(section, name, solid, shade):
        assert solid.isValid() and len(solid.Solids()) == 1, name
        rows.append((section, name, solid, PALETTE[shade]))

    master = brand.engrave(tray.whole())
    put("01_Outer", "01_Seamless_base", master, "cream")
    for k, xyz in origin.items():
        put("02_Bins", next(PARTS.glob(k + "-*.step")).stem,
            part(k).translate(xyz), BIN_COLORS[k])
    for panel, key in [("P", "C"), ("S", "E")]:
        put("03_Panels", next(PARTS.glob(panel + "-*.step")).stem,
            part(panel).translate(origin[key]).translate((0, 0, 36)), BIN_COLORS[panel])
    for name, z in [("Long", 2), ("Small", 17)]:
        for what in (name, "Lid"):
            solid = read(DESIGN / f"Small-parts/STEP/{what}.step")
            put("04_Organizers", f"F_{name}_{'lid' if what == 'Lid' else 'case'}",
                solid.translate(origin["F"]).translate((0, 0, z)),
                "yellow" if name == "Small" else "red")
    halves = read(ROOT / "storage/CAD/Tier.step").Solids()
    left, right = sorted(halves, key=lambda sh: sh.Center().x)
    put("05_Upper", "UL_Wire_tray", left, "yellow")
    put("05_Upper", "UR_Module_tray", right, "red")
    seq = Counter()

    def store(key, obj, x, y, z):
        seq[key] += 1
        name = next(PARTS.glob(key + "-*.step")).stem
        put("06_Fittings", f"{name}_{seq[key]:02}", center(obj, x, y, z),
            BIN_COLORS.get(key, "ink"))

    for zone, key, x, y, z, w, d, h, turn, note in items:
        if zone != "UR back" or key == "P27":
            continue
        if key == "Links":
            link = part("L").rotate((0, 0, 0), (0, 1, 0), 90).rotate((0, 0, 0), (1, 0, 0), 90)
            for i in range(4):
                store("L", link, x-8, y, z+2*i)
                store("W", part("W"), x+13, y, z+2*i)
            continue
        shape = part(key)
        if turn.startswith("Z90"):
            shape = shape.rotate((0, 0, 0), (0, 0, 1), 90)
        if "X" in turn:
            shape = shape.rotate((0, 0, 0), (1, 0, 0), int(turn.split("X")[1]))
        bb = shape.BoundingBox()
        assert all(abs(a-b)<.002 for a, b in zip((bb.xlen, bb.ylen, bb.zlen), (w,d,h))), key
        store(key, shape, x, y, z)
    put("07_Cover", "Mat_2mm", read(DESIGN / "Cap/STEP/Whole-Flat.step").translate((0, 0, 71)), "yellow")
    assert len(rows) == 32 and len({a[1] for a in rows}) == 32
    return rows


def mat_profile():
    """A separate, true-scale drawing. DXF origin is the lower left of the 12 x 9 blank."""
    doc = ezdxf.new("R2010", units=ezdxf.units.MM)
    m = doc.modelspace()
    doc.layers.add("OUTLINE", color=7)
    doc.layers.add("SLOTS", color=1)
    w, d, r = tray.BASE_X, tray.BASE_Y, tray.BASE_R
    b = 2**.5 - 1
    m.add_lwpolyline([(r,0,0),(w-r,0,b),(w,r,0),(w,d-r,b),(w-r,d,0),
                      (r,d,b),(0,d-r,0),(0,r,b)], format="xyb", close=True,
                     dxfattribs={"layer":"OUTLINE"})
    u = tray.MARGIN + tray.WALL / 2
    slots = [(x,y,10.6,3.6) for x in (65,w-65) for y in (u,d-u)]
    slots += [(x,d/2,3.6,10.6) for x in (u,w-u)]
    with (OUT / "Mat-slots.csv").open("w",newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Slot","Centre X mm","Centre Y mm","Width mm","Depth mm"])
        for i,(x,y,a,c) in enumerate(slots,1):
            writer.writerow([i,round(x,3),round(y,3),a,c])
            m.add_lwpolyline([(x+i*a/2, y+j*c/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],
                             close=True, dxfattribs={"layer":"SLOTS"})
    doc.saveas(OUT / "Mat-profile.dxf")


def main():
    OUT.mkdir(exist_ok=True)
    rows = assembly()
    outer = rows[0][2]
    outer.exportStep(str(OUT / "Base-One-Piece.step"))
    model = cq.Assembly(name="Buildica_Inventor_Kit")
    groups = {}
    for section, name, solid, shade in rows:
        if section not in groups:
            groups[section] = cq.Assembly(name=section)
        groups[section].add(solid, name=name, color=color(shade))
    for group in groups.values():
        model.add(group)
    model.export(str(OUT / "Buildica.step"))
    mat_profile()
    with (OUT / "Hardware.csv").open("w", newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["Group","Part","sRGB","Centre X","Centre Y","Base Z","Width","Depth","Height","Volume mm3"])
        for section,name,obj,col in rows:
            bb=obj.BoundingBox()
            writer.writerow([section,name,col]+[round(v,4) for v in
                           (bb.center.x,bb.center.y,bb.zmin,bb.xlen,bb.ylen,bb.zlen,obj.Volume())])
    reread = read(OUT / "Buildica.step")
    assert len(reread.Solids()) == 32
    b = reread.BoundingBox()
    assert max(abs(x-y) for x,y in zip((b.xlen,b.ylen,b.zlen),(304.8,228.6,73.8)))<.001
    for (_, n, a, _), (_, m, b, _) in itertools.combinations(rows, 2):
        if overlap(a.BoundingBox(), b.BoundingBox()):
            volume = a.intersect(b).Volume()
            assert abs(volume) < 1e-4, (n,m,volume)
    print("32 distinct mechanical pieces checked. No positive volume overlap.")


if __name__ == "__main__":
    main()
