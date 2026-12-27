# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Annular combustor of the JetCat P400: flame tube, twelve vaporiser tubes, fuel ring and igniter. Engine frame, mm.

Published: fuel enters through twelve tubes of 1 mm diameter that rest in the vaporiser tubes; on the smaller P90 the flame tube stands
5 mm clear of the case, and that gap is used here. The hole rows, the tubes' size and the igniter's place are assumed. The vaporisers open
at the rear wall and carry fuel and air forward, as on other engines of this kind.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "jet_wing")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from jet_wing_frame import component, drilled, fit, turned
from lib.shapes import lathe, radial_hex
from p400_frame import FEED_PATH, IGNITER, LINER, R_STICK, RING_X, STICKS

X0, X1, RO, RI = LINER
T, JOINT, FIRST = 0.7, X0 + 4, 3.0              # sheet thickness, joint of the front wall, angle of the first vaporiser


def front():
    """Front wall, rolled over to meet the two tubes, with two rings of holes."""
    body = lathe([(JOINT, RO), (X0 + 2.5, RO), (X0, RO - 2.5), (X0, RI + 2.5), (X0 + 2.5, RI), (JOINT, RI), (JOINT, RI + T), (X0 + 2.8, RI + T), (X0 + T, RI + 2.8), (X0 + T, RO - 2.8),
                  (X0 + 2.8, RO - T), (JOINT, RO - T)], 0.0)
    hole = bd.Cylinder(1.1, 4, rotation=(0, 90, 0))
    for r, n in ((36, 18), (47, 24), (58, 24)):
        body = body - [bd.Rot(360 / n * i, 0, 0) * bd.Pos(X0, r, 0) * hole for i in range(n)]
    return body


OUTER = [(JOINT, RO), (X1 - 4, RO), (X1, RO - 4), (X1, 46.2), (243.0, 46.2), (243.0, 45.5), (X1 - T, 45.5), (X1 - T, RO - 4.3), (X1 - 4.3, RO - T), (JOINT, RO - T)]
INNER = [(JOINT, RI), (X1 - 6, RI), (240.0, 29.6), (243.0, 29.6), (243.0, 30.3), (239.8, 30.3), (X1 - 6.2, RI + T), (JOINT, RI + T)]
# rows of holes: (x, r inside, r outside, diameter, number, first angle)
OUTER_ROWS = [(156, 60, 72, 3.0, 24, 7.5), (166, 60, 72, 3.4, 24, 0), (180, 60, 72, 4.5, 18, 5), (200, 60, 72, 5.0, 12, FIRST + 15), (214, 60, 72, 8.0, 12, FIRST + 15), (226, 60, 72, 1.8, 36, 3)]
INNER_ROWS = [(154, 20, 32, 2.4, 18, 0), (168, 20, 32, 3.0, 18, 10), (186, 20, 32, 4.0, 12, 0), (206, 20, 32, 5.5, 12, 15), (222, 20, 32, 1.8, 24, 0)]


def igniter():
    """Kerosene start burner with its glow plug, on +Y: hexagon and boss outside the case, tip inside the flame tube."""
    body = lathe([(58.5, 0), (58.5, 1.6), (64.0, 2.9), (71.0, 2.9), (72.0, 3.4), (76.0, 3.4), (76.0, 4.4), (78.0, 4.4), (78.0, 0)], 0.2, (150, 0, 0), (0, 1, 0))
    cap = lathe([(81.0, 0), (81.0, 2.6), (89.0, 2.2), (91.0, 1.2), (91.0, 0)], 0.3, (150, 0, 0), (0, 1, 0))
    nipple = bd.Pos(144.5, 79.6, 0) * bd.Cylinder(1.6, 5.0, rotation=(0, 90, 0))            # fuel line from the hood
    return body + radial_hex(150, 78.0, 81.2, 7.0, 1) + cap + nipple


SPEC = fit([
    ("flame_tube", "flame_tube_front", "hot_alloy", [("part", "Front", front)]),
    ("flame_tube", "flame_tube_outer", "hot_alloy", [("part", "Outer", drilled, lathe, (OUTER, 0.0), OUTER_ROWS), ("cut_axial_pins", "TubeSeats", X1, R_STICK, 8.0, 6.0, STICKS, FIRST),
                                                    ("cut_pins", "IgniterHole", 150.0, 60.0, 72.0, 6.4, 1, IGNITER)]),
    ("flame_tube", "flame_tube_inner", "hot_alloy", [("part", "Inner", drilled, lathe, (INNER, 0.0), INNER_ROWS)]),
    ("flame_tube", "vaporiser_tubes", "hot_alloy", [turned("Tube", [(177.0, 4.0), (239.0, 4.0), (240.2, 5.0), (240.2, 4.5), (239.2, 3.55), (177.0, 3.55)], 0.0, (0, R_STICK, 0)),
                                                   ("cut_box", "Scarf", (176.0, R_STICK + 5, 0), (9, 9, 12), (0, 0, 35))]),
    ("fuel", "fuel_ring", "polished_steel", [("torus", "Ring", RING_X, R_STICK, 1.7)]),
    ("fuel", "fuel_tubes", "polished_steel", [("axial_pins", "Tube", 237.5, R_STICK, 1.0, 23.0, 1), ("cut_axial_pins", "Bore", 236.5, R_STICK, 0.6, 23.0, 1)]),
    ("fuel", "fuel_feed_pipe", "polished_steel", [("sweep", "Pipe", FEED_PATH, 3.0, 6.0)]),
    ("fuel", "igniter", "machined_steel", [("part", "Igniter", igniter)]),
], {"fuel_feed_pipe": ["fuel_ring"], "fuel_tubes": ["fuel_ring"]})
REPEATS = {"vaporiser_tubes": (STICKS, FIRST), "fuel_tubes": (STICKS, FIRST), "igniter": [IGNITER]}
WHOLE = ("vaporiser_tubes", "fuel_ring", "fuel_tubes", "fuel_feed_pipe", "igniter")
PREFIX = "p400_"


@glb("../GLB/p400_combustor.glb", tolerance=0.08, angle=12)
@stl("../STL/p400_combustor.stl")
@step("../STEP/p400_combustor.step")
def p400_combustor():
    return component("combustor", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    p400_combustor()
