# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Protective capsule for the satellites of the Shtil-1, on one of the four seats behind the third stage's tank. Units mm, vehicle frame.

The satellite rides backwards in a closed cone beside the third stage's engine, shielded from its heat and noise; the capsule leaves the stage in orbit and
opens later (Habr article 401753). Makeyev's photograph of the capsule (figures/habr_18.png) gives the proportions: two cones, wound skin, lettering, base ring
with release gear. Its size follows from the seat, the recess it hangs in and the stated 0.183 to 0.195 m3 for payload. The inside is assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "shtil_1_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from math import cos, radians, sin

import build123d as bd
from cad import glb, step, stl
from shtil_frame import component, fit
from stage3_tanks import R_SEAT, ahead

LEAN = 4.5                                      # degrees by which the axis runs in towards the engine
BASE = (3175.0, -R_SEAT, 0.0)                   # centre of the base ring, on axis IV
AXIS = (cos(radians(LEAN)), sin(radians(LEAN)), 0.0)
PLACE = bd.Pos(*BASE) * bd.Rot(0, 0, LEAN)      # local X runs from the base to the tip
LONG, SEAM = 1350.0, 747.0
CONE = [(0.0, 318.0), (SEAM, 206.0), (LONG - 40, 54.0)]
T, SHELF = 6.0, 158.0                           # skin; face the satellites stand on
SATELLITES = PLACE * bd.Pos(SHELF, 0, 0)


def there(points, c=1.0):
    return (points, c, BASE, AXIS)


def radius(a):
    (a0, r0), (a1, r1) = (CONE[0], CONE[1]) if a <= SEAM else (CONE[1], CONE[2])
    return r0 + (r1 - r0) * (a - a0) / (a1 - a0)


def name_on_cone(text, first, pitch, size, turn, h=2.5):
    """Capitals one under the other, upright with the tip up, on the side `turn` degrees about the capsule's axis."""
    out = []
    for i, letter in enumerate(text):
        a = first - pitch * i
        face = bd.Text(letter, font_size=size, font="Arial", font_style=bd.FontStyle.BOLD, align=(bd.Align.CENTER, bd.Align.CENTER))
        prism = bd.extrude(bd.Plane(origin=(a, 0, 0), x_dir=(0, 0, 1), z_dir=(0, 1, 0)) * face, amount=500)
        b0, b1 = max(a - size, 0), min(a + size, LONG - 40)
        cuts = [b0] + ([SEAM] if b0 < SEAM < b1 else []) + [b1]
        skin = bd.revolve(bd.Face(bd.Wire.make_polygon([(b, radius(b), 0) for b in cuts] + [(b, radius(b) + h, 0) for b in reversed(cuts)], close=True)), bd.Axis.X)
        out += [PLACE * bd.Rot(turn, 0, 0) * s for s in (skin & prism).solids()]
    return out


def shell(a0, a1):
    return [(a0, radius(a0) - T), (a0, radius(a0)), (a1, radius(a1)), (a1, radius(a1) - T)]


def legs():
    """Six legs from the base ring forward to the tank's aft bulkhead."""
    out = []
    for i in range(6):
        p = PLACE * bd.Pos(-14, *[304 * f(radians(60 * i + 30)) for f in (cos, sin)])
        x, y, z = p.position
        out.append(bd.Pos((x + 2450) / 2, y, z) * bd.Cylinder(14, x - 2450, rotation=(0, 90, 0)))
    return out


SPEC = fit([
    ("capsule", "capsule_skin", "haze_grey", [("lathe", "Skin", *there(shell(0, SEAM), 0))]),
    ("capsule", "capsule_nose", "haze_grey", [("lathe", "Nose", *there(shell(SEAM, LONG - 40), 0))]),
    ("capsule", "capsule_tip", "machined_steel", [("lathe", "Tip", *there([(LONG - 40, 0), (LONG - 40, 54), (LONG - 16, 46), (LONG - 4, 30), (LONG - 4, 12), (LONG + 10, 12), (LONG + 10, 0)], 2))]),
    ("capsule", "seam_ring", "machined_steel", [("lathe", "Ring", *there([(SEAM - 14, radius(SEAM - 14) - T), (SEAM, 200), (SEAM + 14, radius(SEAM + 14) - T), (SEAM + 14, 176), (SEAM - 14, 176)], 0))]),
    ("capsule", "base_ring", "machined_steel", [("lathe", "Ring", *there([(-14, 280), (-14, 330), (0, 330), (0, 300), (-4, 300), (-4, 280)], 0))]),
    ("capsule", "base_plate", "anodised_alu", [("lathe", "Plate", *there([(-4, 0), (4, 0), (4, 300), (-4, 300)], 0))]),
    ("capsule", "inner_frames", "anodised_alu", [("lathe", f"Frame{i}", *there([(a - 8, radius(a - 8) - T), (a + 8, radius(a + 8) - T), (a + 8, radius(a) - 26), (a - 8, radius(a) - 26)], 0)) for i, a in enumerate((420, 590, 900, 1060))]),
    ("capsule", "ring_bolts", "fastener", [("hex_circle", "Bolts", tuple(b + 3 * a for a, b in zip(AXIS, BASE)), AXIS, 324, 9, 6, 32)]),
    ("capsule", "lettering", "marking_white", [("part", "Name", name_on_cone, "TUBSAT-N", 1120, 118, 92, -100)]),
    ("capsule", "vent_plugs", "brass", [("lathe", f"Plug{i}", [(300, 0), (316, 0), (316, 11), (300, 11)], 1, tuple((PLACE * bd.Pos(70, 0, 0)).position), tuple(c for c in (bd.Vector(0, cos(radians(t)), sin(radians(t)))))) for i, t in enumerate((250, 262))]),
    ("satellite_support", "support_cone", "anodised_alu", [("lathe", "Cone", *there([(4, 150), (4, 190), (14, 190), (14, 160), (SHELF - 14, 118), (SHELF - 14, 112), (12, 150)], 0))]),
    ("satellite_support", "support_shelf", "anodised_alu", [("lathe", "Shelf", *there([(SHELF - 14, 0), (SHELF - 14, 236), (SHELF - 6, 236), (SHELF - 6, 0)], 1))]),
    ("satellite_support", "release_springs", "brass", [("pin_circle", "Springs", tuple(b + (SHELF - 3) * a for a, b in zip(AXIS, BASE)), AXIS, 170, 26, 6, 4, 45)]),
    ("satellite_support", "release_unit", "dark_steel", [("lathe", "Unit", *there([(SHELF - 60, 0), (SHELF - 60, 40), (SHELF - 14, 40), (SHELF - 14, 0)], 3))]),
    ("release_gear", "seat_legs", "machined_steel", [("part", "Legs", legs), ("cut_part", "Bulkhead", ahead)]),
    ("release_gear", "capsule_locks", "dark_steel", [("part", "Locks", lambda: [PLACE * bd.Rot(60 * i, 0, 0) * bd.Pos(-34, 304, 0) * bd.Box(40, 46, 70) for i in range(6)]), ("cut_part", "Bulkhead", ahead)]),
    ("release_gear", "push_rods", "polished_steel", [("part", "Rods", lambda: [PLACE * bd.Rot(120 * i + 60, 0, 0) * bd.Pos(-20, 240, 0) * bd.Cylinder(12, 32, rotation=(0, 90, 0)) for i in range(3)]), ("cut_part", "Bulkhead", ahead)]),
], {"ring_bolts": ["capsule_skin"], "vent_plugs": ["capsule_skin"], "lettering": ["vent_plugs"], "seat_legs": ["base_ring"], "capsule_locks": ["seat_legs"]})
REPEATS = {}
WHOLE = {"support_cone", "support_shelf", "release_springs", "release_unit", "capsule_tip", "lettering", "vent_plugs"}


@glb("../GLB/satellite_capsule.glb", tolerance=0.3, angle=8)
@stl("../STL/satellite_capsule.stl")
@step("../STEP/satellite_capsule.step")
def satellite_capsule():
    return component("satellite_capsule", SPEC, REPEATS)


if __name__ == "__main__":
    satellite_capsule()
