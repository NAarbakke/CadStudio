# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Tip plates of the jet wing. Wing frame, mm.

Outline, height, the long lens-shaped doubler, its screws and the brass fitting are read from three photographs of the 2015 wing; the plate's
thickness and the inner angles are assumed. The place name is on the plates of the 2015 wing; the sponsor's emblem beside it is left out.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "jet_wing")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import jet_wing_frame  # noqa: F401  (first: it puts every component's folder on the path)

import build123d as bd
import wing_shape as w
from cad import glb, step, stl
from jet_wing_frame import button_head, component, sided
from lib.shapes import lathe

OUTLINE = [(0.0, 2.0), (281.0, 335.0), (461.0, 318.0), (461.0, -89.0), (342.0, -203.0), (222.0, -186.0)]     # (x, z) from the leading edge
Y0, Y1, Y2 = w.Y_TIP, w.HALF, w.HALF + 2.5      # inner and outer face of the plate, face of the doubler
SCREWS = (26.0, 126.0, 214.0, 300.0, 404.0)     # stations along the doubler, clear of the spars' ends
NUT = 181.0                                     # brass fitting


def mean(x):
    return w._line(w.Y_TIP, (x - w.lead(w.Y_TIP)) / w.chord(w.Y_TIP), 0)[1]


def upright(points, y0, y1):
    return bd.extrude(bd.Face(bd.Wire.make_polygon([(x, y0, z) for x, z in points], close=True)), amount=y1 - y0, dir=(0, 1, 0))


def across(x, r, y0, y1):
    return bd.Pos(x, (y0 + y1) / 2, mean(x)) * bd.Cylinder(r, y1 - y0, rotation=(90, 0, 0))


def plate():
    body = upright(OUTLINE, Y0, Y1)
    corners = [e for e in body.edges().filter_by(bd.Axis.Y) if e.center().X > 5]
    body = bd.fillet(corners, 14.0)
    body = bd.fillet([e for f in (body.faces().sort_by(bd.Axis.Y)[0], body.faces().sort_by(bd.Axis.Y)[-1]) for e in f.edges()], 0.8)
    return body - [across(x, 2.55, Y0 - 2, Y1 + 2) for x in SCREWS] - across(NUT, 5.05, Y0 - 2, Y1 + 2)


def doubler():
    """Lens with the outline of the wing's own tip section, a little shorter."""
    c, x0 = 432.0, 8.0

    def edge(side):
        return [(x0 + s * c, mean(x0 + s * c) + side * w._half(s) * c * 0.94) for s in w.shares(0, 1, 18)]
    up, low = edge(1), edge(-1)
    face = bd.Face(w._wire(Y1, [("curve", up), ("line", [up[-1], low[-1]]), ("curve", low[::-1])]))
    return bd.extrude(face, amount=Y2 - Y1, dir=(0, 1, 0)) - [across(x, 2.55, Y1 - 2, Y2 + 2) for x in SCREWS] - across(NUT, 9.0, Y1 - 2, Y2 + 2)


def screws():
    return [bd.Pos(x, Y2, mean(x)) * bd.Rot(-90, 0, 0) * button_head(9.5, 3.2, 3.5) + across(x, 2.5, Y0 - 1.4, Y2) for x in SCREWS]


def fitting():
    x, z = NUT, mean(NUT)
    body = lathe([(Y0 - 1.0, 0), (Y0 - 1.0, 5.0), (Y1, 5.0), (Y1, 8.0), (Y1 + 9.0, 8.0), (Y1 + 9.0, 0)], 0.0, (x, 0, z), (0, 1, 0))
    prism = bd.Pos(x, Y1 + 5.5, z) * bd.Rot(90, 0, 0) * bd.extrude(bd.RegularPolygon(7.0, 6, major_radius=False), amount=20, both=True)
    return (body & (prism + bd.Pos(x, Y1 - 10, z) * bd.Box(40, 20, 40))) - bd.Pos(x, Y1 + 8, z) * bd.Cylinder(3.0, 14, rotation=(90, 0, 0))


def lettering(side):
    y = side * Y1
    where = bd.Plane(origin=(250.0, y, 128.0), x_dir=(-side, 0, 0), z_dir=(0, side, 0))
    return bd.extrude(where * bd.Text("DUBAI", 46, font="Arial", font_style=bd.FontStyle.BOLDITALIC), amount=0.2)


PLATE = [("tip_plate", "tip_plate", "wing_black", [("part", "Plate", plate)]), ("tip_plate", "tip_doubler", "carbon_black", [("part", "Doubler", doubler)]),
         ("tip_plate", "tip_screws", "fastener", [("part", "Screws", screws)]), ("tip_plate", "tip_fitting", "brass", [("part", "Fitting", fitting)])]
SPEC = []
for name, sign in (("right", 1), ("left", -1)):
    SPEC += [(f"{name}_{g}", label, f, ops) for g, label, f, ops in sided(PLATE, name)] + [(f"{name}_tip_plate", f"{name}_tip_lettering", "marking_white", [("part", "Text", lettering, sign)])]
REPEATS = {}


@glb("../GLB/wing_tip_plates.glb", tolerance=0.3, angle=10)
@stl("../STL/wing_tip_plates.stl")
@step("../STEP/wing_tip_plates.step")
def wing_tip_plates():
    return component("tip_plates", SPEC, REPEATS)


if __name__ == "__main__":
    wing_tip_plates()
