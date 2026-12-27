# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Telemetry container of the Shtil-1, on the seat opposite the satellite capsule. Units mm, vehicle frame.

Stated: a special container of 72 kg on the third stage with telemetry equipment and radio gear to follow the orbit (Habr article 401753). Makeyev's drawing
(figures/habr_18.png) and a photograph of an open third stage (re_180710.jpg) show a short cone with its end cut off across from the capsule, dark with
white stencils. That this is the container is my reading of the two. What is inside is assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "shtil_1_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from math import cos, radians, sin

import build123d as bd
from cad import glb, step, stl
from shtil_frame import component, fit
from stage3_tanks import ahead

LEAN, R_SEAT = 5.0, 590.0
BASE = (3125.0, R_SEAT, 0.0)                    # on axis II
AXIS = (cos(radians(LEAN)), -sin(radians(LEAN)), 0.0)
PLACE = bd.Pos(*BASE) * bd.Rot(0, 0, -LEAN)
LONG, R0, R1 = 660.0, 215.0, 126.0


def there(points, c=1.0):
    return (points, c, BASE, AXIS)


def radius(a):
    return R0 + (R1 - R0) * a / LONG


def legs():
    out = []
    for i in range(4):
        x, y, z = (PLACE * bd.Pos(-12, *[196 * f(radians(90 * i + 45)) for f in (cos, sin)])).position
        out.append(bd.Pos((x + 2450) / 2, y, z) * bd.Cylinder(13, x - 2450, rotation=(0, 90, 0)))
    return out


def stencils():
    """White stencil bars on the outer side."""
    skin = bd.revolve(bd.Face(bd.Wire.make_polygon([(60, radius(60), 0), (600, radius(600), 0), (600, radius(600) + 2.5, 0), (60, radius(60) + 2.5, 0)], close=True)), bd.Axis.X)
    marks = [(470, 0, 60, 26), (470, 42, 60, 26), (400, 0, 14, 110), (520, 20, 14, 80)]
    return [PLACE * bd.Rot(70, 0, 0) * s for x, z, dx, dz in marks for s in (skin & (bd.Pos(x, 250, z) * bd.Box(dx, 500, dz))).solids()]


SPEC = fit([
    ("case", "container_skin", "shtil_teal_dark", [("lathe", "Skin", *there([(0, R0 - 5), (0, R0), (LONG, R1), (LONG, R1 - 5)], 0))]),
    ("case", "container_base", "machined_steel", [("lathe", "Base", *there([(-12, 0), (-12, R0 + 12), (0, R0 + 12), (0, 0)], 1))]),
    ("case", "container_lid", "gelcoat_white", [("lathe", "Lid", *there([(LONG, 0), (LONG, R1 + 6), (LONG + 34, R1 + 2), (LONG + 40, R1 - 14), (LONG + 40, 0)], 2))]),
    ("case", "container_frames", "anodised_alu", [("lathe", f"Frame{i}", *there([(a - 7, radius(a - 7) - 5), (a + 7, radius(a + 7) - 5), (a + 7, radius(a) - 24), (a - 7, radius(a) - 24)], 0)) for i, a in enumerate((200, 420, 600))]),
    ("case", "stencils", "marking_white", [("part", "Bars", stencils)]),
    ("case", "base_bolts", "fastener", [("hex_circle", "Bolts", tuple(b + 3 * a for a, b in zip(AXIS, BASE)), AXIS, R0 + 6.5, 9, 6, 24)]),
    ("equipment", "equipment_rack", "anodised_alu", [("part", "Rack", lambda: [PLACE * bd.Pos(280, 0, 0) * bd.Box(560, 8, 2 * 90), PLACE * bd.Pos(280, 0, 0) * bd.Box(560, 180, 8)])]),
    ("equipment", "transmitter", "electronics", [("part", "Unit", lambda: PLACE * bd.Pos(130, 48, 48) * bd.Box(200, 88, 88))]),
    ("equipment", "recorder", "medium_grey", [("part", "Unit", lambda: PLACE * bd.Pos(120, -48, 48) * bd.Box(180, 88, 88))]),
    ("equipment", "orbit_tracking_radio", "electronics", [("part", "Unit", lambda: PLACE * bd.Pos(350, 44, -44) * bd.Box(160, 80, 80))]),
    ("equipment", "container_battery", "paint_olive", [("part", "Unit", lambda: PLACE * bd.Pos(110, -48, -48) * bd.Box(170, 88, 88))]),
    ("equipment", "lid_antenna", "brass", [("lathe", "Antenna", *there([(LONG + 40, 0), (LONG + 40, 60), (LONG + 48, 60), (LONG + 48, 16), (LONG + 74, 10), (LONG + 74, 0)], 1))]),
    ("mount", "container_legs", "machined_steel", [("part", "Legs", legs), ("cut_part", "Bulkhead", ahead)]),
], {"base_bolts": ["container_skin"], "container_legs": ["container_base"]})
REPEATS = {}
WHOLE = "all"


@glb("../GLB/telemetry_container.glb", tolerance=0.3, angle=8)
@stl("../STL/telemetry_container.stl")
@step("../STEP/telemetry_container.step")
def telemetry_container():
    return component("telemetry_container", SPEC, REPEATS)


if __name__ == "__main__":
    telemetry_container()
