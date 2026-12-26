# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Nitrogen pressurisation of the Breeze-KM: four spherical bottles, valve units and pipes on the aft bulkhead. Units mm, vehicle frame.

Figure 2-2 of the user's guide draws two bottles of about 440 on this side, a little above the interface plane; a photograph of the bare stage shows
valve units on small pads all over the black aft cover. Four bottles between the verniers are assumed, 424 wide so that they clear the cover.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "rockot_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from math import asin, atan2, degrees, sqrt

import build123d as bd
from cad import glb, step, stl
from rockot_frame import component, fit
from breeze_tanks import AFT, COVER, aft_ball

R_BOTTLE, X_BOTTLE, BALL = 900.0, 9148.0, 212.0
CENTRE = AFT.apex - AFT.rho + COVER             # of the cover's sphere
REACH = sqrt((X_BOTTLE - CENTRE) ** 2 + R_BOTTLE ** 2)
TILT = degrees(atan2(R_BOTTLE, X_BOTTLE - CENTRE))
R_LINE = 660.0
X_LINE = CENTRE + sqrt(AFT.rho ** 2 - R_LINE ** 2) + 14


def ball(r=BALL):
    return bd.Pos(X_BOTTLE, R_BOTTLE, 0) * bd.Sphere(r)


def on_cover(r, shape):
    """`shape`, built with its foot on x = 0, stood on the cover at radius r."""
    return bd.Pos(CENTRE, 0, 0) * bd.Rot(0, 0, degrees(asin(r / AFT.rho))) * bd.Pos(AFT.rho, 0, 0) * shape


def saddle():
    return bd.Pos(CENTRE, 0, 0) * bd.Rot(0, 0, TILT) * bd.Pos((AFT.rho + REACH) / 2 - 20, 0, 0) * bd.Cylinder(105, REACH - AFT.rho + 40, rotation=(0, 90, 0))


def strap(turn):
    """Band round the bottle in the plane that holds the line to the bulkhead."""
    hoop = bd.Rot(90, 0, 0) * (bd.Cylinder(BALL + 4, 30) - bd.Cylinder(BALL - 4, 40))
    return bd.Pos(X_BOTTLE, R_BOTTLE, 0) * bd.Rot(0, 0, TILT) * bd.Rot(turn, 0, 0) * hoop


def valve_unit():
    pad = bd.Pos(3, 0, 0) * bd.Box(6, 150, 170)
    body = bd.Pos(36, 0, 0) * bd.Box(60, 64, 96)
    body = bd.fillet(body.edges().filter_by(bd.Axis.X), 8)
    sides = [bd.Pos(40, 0, s * 62) * bd.Cylinder(17, 30) for s in (1, -1)]
    caps = [bd.Pos(80, y, 0) * bd.Cylinder(15, 28, rotation=(0, 90, 0)) for y in (-16, 18)]
    return on_cover(R_LINE + 96, pad + [body, *sides, *caps])


def regulator():
    pad = bd.Pos(3, 0, 0) * bd.Cylinder(74, 6, rotation=(0, 90, 0))
    body = bd.Pos(42, 0, 0) * bd.Cylinder(40, 72, rotation=(0, 90, 0))
    return on_cover(R_LINE + 100, pad + [body, bd.Pos(94, 0, 0) * bd.Cylinder(22, 32, rotation=(0, 90, 0)), bd.Pos(44, 0, 0) * bd.Cylinder(16, 130)])


SPEC = fit([
    ("bottles", "nitrogen_bottles", "polished_alloy", [("part", "Bottle", ball), ("pin_row", "Boss", (X_BOTTLE, R_BOTTLE - BALL - 8, 0), (1, 0, 0), 1, (0, 1, 0), 40, 40)]),
    ("bottles", "bottle_straps", "dark_steel", [("part", f"Strap{t}", strap, t) for t in (45, 135)] + [("cut_part", "Bottle", ball), ("cut_part", "Cover", aft_ball)]),
    ("bottles", "bottle_saddles", "cast_alloy", [("part", "Saddle", saddle), ("cut_part", "Bottle", ball), ("cut_part", "Cover", aft_ball), *[("cut_part", f"Strap{t}", strap, t) for t in (45, 135)]]),
    ("valves", "valve_units", "brass", [("part", "Unit", valve_unit), ("cut_part", "Cover", aft_ball)]),
    ("valves", "pressure_regulators", "polished_steel", [("part", "Regulator", regulator), ("cut_part", "Cover", aft_ball)]),
    ("lines", "ring_line", "copper", [("torus", "Ring", X_LINE, R_LINE, 9)]),
    ("lines", "bottle_lines", "copper", [("sweep", "Line", [(X_BOTTLE, R_BOTTLE - BALL - 26, 0), (X_BOTTLE - 60, R_LINE, 0), (X_LINE, R_LINE, 0)], 14, 20)]),
    ("lines", "ring_clips", "machined_steel", [("part", "Clip", lambda: bd.Pos(X_LINE - 6, R_LINE, 0) * bd.Box(28, 34, 20)), ("cut_torus", "Line", X_LINE, R_LINE, 9), ("cut_part", "Cover", aft_ball)]),
], {"bottle_lines": ["nitrogen_bottles", "ring_line"]})
REPEATS = {"nitrogen_bottles": (4, 45), "bottle_straps": (4, 45), "bottle_saddles": (4, 45), "bottle_lines": (4, 45), "valve_units": (4, 20), "pressure_regulators": (4, 70), "ring_clips": (16, 6)}
WHOLE = {label for _, label, _, _ in SPEC}


@glb("../GLB/pressurisation.glb", tolerance=0.3, angle=8)
@stl("../STL/pressurisation.stl")
@step("../STEP/pressurisation.step")
def pressurisation():
    return component("pressurisation", SPEC, REPEATS)


if __name__ == "__main__":
    pressurisation()
