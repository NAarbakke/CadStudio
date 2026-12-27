# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""The four fins of the DF-ZF: one upright, one level on each side, one below. Units mm, vehicle frame.

The outlines were measured on the parade photographs; they are swept in front, cut straight at the tip and upright behind. Thickness and bevel are
assumed. On the live rounds the fins are too small in the picture to be measured.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "df_zf_hgv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from df_zf_frame import component, glider, mirrored, one

THICK, NOSE, BEVEL = 26.0, 6.0, 110.0           # plate, its front edge, and how far behind the front edge the bevel ends; the tip's edges are broken by 3
SIDE_Z = -170.0                                 # height of the level fins, on the flat side wall
# front edge at the root, front and rear corner of the tip, rear edge at the root: station, distance from the middle
TOP = [(3816.0, 296.0), (4188.0, 536.0), (4474.0, 536.0), (4478.0, 289.0)]
BOTTOM = [(3827.0, 287.0), (4160.0, 504.0), (4472.0, 504.0), (4474.0, 272.0)]
SIDE = [(3829.0, 471.0), (4221.0, 758.0), (4496.0, 758.0), (4497.0, 474.0)]
ROOT_IN = 60.0                                  # the plate starts this far inside, and the body is then taken out of it


def plate(points):
    """Fin in the X-Y plane, its bevelled front edge running out along the outline."""
    (x0, r0), (x1, r1), tip, (x3, r3) = points
    k = ROOT_IN / (r1 - r0)
    outline = [(x0 - (x1 - x0) * k, r0 - ROOT_IN), (x1, r1), tip, (x3, r3 - ROOT_IN)]
    flat = bd.extrude(bd.Face(bd.Wire.make_polygon([(x, r, -THICK) for x, r in outline], close=True)), amount=2 * THICK, dir=(0, 0, 1))
    along = bd.Vector(x1 - x0, r1 - r0, 0).normalized()
    aft = bd.Vector(along.Y, -along.X, 0)
    section = bd.Plane(origin=bd.Vector(x0, r0, 0) - along * 500, x_dir=aft, z_dir=along)
    shape = [(0, -NOSE / 2), (BEVEL, -THICK / 2), (3000, -THICK / 2), (3000, THICK / 2), (BEVEL, THICK / 2), (0, NOSE / 2)]
    solid = one(flat & bd.extrude(section * bd.Face(bd.Wire.make_polygon([(u, v, 0) for u, v in shape], close=True)), amount=2500, dir=along))
    b, c = THICK / 2, 3.0                       # the edges of the tip are broken by cutting to this section, run along the vehicle
    tip_shape = [(-500, -b), (r1 - c, -b), (r1, c - b), (r1, b - c), (r1 - c, b), (-500, b)]
    return one(solid & bd.extrude(bd.Plane.YZ * bd.Face(bd.Wire.make_polygon([(u, v, 0) for u, v in tip_shape], close=True)), amount=6000))


def seated(solid):
    """The part of the fin outside the body."""
    return max((solid - glider()).solids(), key=lambda s: s.volume)


def upright(points, up):
    return seated(bd.Rot(90 * up, 0, 0) * plate(points))


def level():
    return mirrored([seated(bd.Pos(0, 0, SIDE_Z) * plate(SIDE))])


SPEC = [
    (None, "top_fin", "df17_green", [("part", "Fin", upright, TOP, 1)]),
    (None, "side_fins", "df17_green", [("part", "Fins", level)]),
    (None, "bottom_fin", "df17_green", [("part", "Fin", upright, BOTTOM, -1)]),
]
PREFIX = "fins_"


@glb("../GLB/fins.glb", tolerance=0.3, angle=10)
@stl("../STL/fins.stl")
@step("../STEP/fins.step")
def fins():
    return component("fins", SPEC, PREFIX)


if __name__ == "__main__":
    fins()
