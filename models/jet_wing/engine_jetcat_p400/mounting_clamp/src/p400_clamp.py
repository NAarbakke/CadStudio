# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Mounting clamp delivered with the JetCat P400: two half bands and two lug plates. Engine frame, mm.

Stated in JetCat's drawing: plates 80 long from x = 131, holes of 4.2 mm at x = 135 and 35.5 / 71 mm further, hole lines 183.4 mm apart,
198.4 mm over the plates. The jet wing does not use this clamp: its engines stand closer together than the plates allow.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "jet_wing")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from jet_wing_frame import button_head, component
from lib.shapes import lathe
from p400_frame import CLAMP

X0, X1 = CLAMP[0] + 0.05, CLAMP[1] - 0.05
SEAT, T, HALF = 73.02, 1.2, 1.5                 # radius of the band, its thickness, half the plate's thickness
SCREWS = [(160.6, 83.2), (180.8, 83.2)]


def band(hole):
    """The half band above the plates; the lower one is the same part turned over, without the access hole."""
    body = lathe([(X0, SEAT), (X1, SEAT), (X1, SEAT + T), (X0, SEAT + T)], 0.0) & bd.Pos(170, 0, 50 + HALF) * bd.Box(60, 200, 100)
    for s in (1, -1):
        tab = bd.Pos((X0 + X1) / 2, s * 80.3, HALF + T / 2) * bd.Box(X1 - X0, 13.4, T)
        tab = bd.fillet([e for e in tab.edges().filter_by(bd.Axis.Z) if abs(e.center().Y) > 85], 4.0)
        body = body + tab
        for x, y in SCREWS:
            body = body - bd.Pos(x, s * y, 2) * bd.Cylinder(2.1, 8)
    if hole:
        body = body - bd.Rot(135.8, 0, 0) * bd.Pos(170.5, 74, 0) * bd.Cylinder(3.2, 10, rotation=(90, 0, 0))
    if len(body.solids()) != 1:
        raise ValueError("the band's tabs are not joined to it")
    return body


def lower_band():
    return bd.Rot(180, 0, 0) * band(False)


def plate(side):
    half = [(155.8, 76.0), (155.8, 81.0), (154.6, 84.2), (146.0, 85.6), (133.2, 84.4), (131.0, 86.6), (131.0, 95.2), (133.2, 97.4), (155.8, 99.2)]
    full = half + [(342.0 - x, y) for x, y in half[::-1]]
    body = bd.extrude(bd.make_face(bd.Polyline(*full, close=True)), amount=HALF, both=True)
    body = bd.fillet([e for e in body.edges().filter_by(bd.Axis.Z) if 82 < e.center().Y < 98], 1.6)
    for x, y in [(135.0, 91.7), (170.5, 91.7), (206.0, 91.7)] + SCREWS:
        body = body - bd.Pos(x, y, 0) * bd.Cylinder(2.1, 10)
    return bd.Rot(0 if side > 0 else 180, 0, 0) * body


def screws():
    """Four button-head screws with their nuts."""
    out = []
    for s in (1, -1):
        for x, y in SCREWS:
            out.append(bd.Pos(x, s * y, HALF + T) * button_head(8.0, 2.5, 3.0) + bd.Pos(x, s * y, -1.9) * bd.Cylinder(2.0, 9.2)
                       + bd.Pos(x, s * y, -HALF - T) * bd.extrude(bd.RegularPolygon(3.5, 6, major_radius=False), amount=-3.0))
    return out


SPEC = [
    (None, "clamp_band_upper", "polished_alloy", [("part", "Band", band, True)]),
    (None, "clamp_band_lower", "polished_alloy", [("part", "Band", lower_band)]),
    (None, "clamp_plate_right", "machined_steel", [("part", "Plate", plate, 1)]),
    (None, "clamp_plate_left", "machined_steel", [("part", "Plate", plate, -1)]),
    (None, "clamp_screws", "fastener", [("part", "Screws", screws)]),
]
REPEATS = {}
WHOLE = "all"
PREFIX = "p400_"


@glb("../GLB/p400_clamp.glb", tolerance=0.08, angle=10)
@stl("../STL/p400_clamp.stl")
@step("../STEP/p400_clamp.step")
def p400_clamp():
    return component("mounting_clamp", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    p400_clamp()
