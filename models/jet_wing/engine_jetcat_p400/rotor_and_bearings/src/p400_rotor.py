# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Shaft of the JetCat P400 with its two ball bearings, spacers and preload spring. Engine frame, mm.

One shaft carries the impeller in front of the front bearing and the turbine wheel behind the rear one. All sizes are assumed: hybrid
bearings of 10 x 26 x 8 mm with ten ceramic balls, the rear one free to slide and pushed aft by a coil spring in the shaft tunnel.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "jet_wing")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from jet_wing_frame import component, ring, turned
from p400_frame import BEARINGS, LUBE

BALL, R_BALL, N_BALL = 4.0, 9.0, 10


def bearing(name, x0, x1):
    """Parts of one bearing: two grooved races, the balls and their cage. The balls run 0.05 mm clear of the grooves."""
    xm = (x0 + x1) / 2
    groove = ("cut_torus", "Groove", xm, R_BALL, BALL / 2 + 0.05)
    return [("bearings", f"{name}_inner_race", "polished_steel", [ring("Race", x0, x1, 5.0, 7.4, 0.3), groove]),
            ("bearings", f"{name}_outer_race", "polished_steel", [ring("Race", x0, x1, 10.6, 13.0, 0.3), groove]),
            ("bearings", f"{name}_balls", "ceramic_ball", [("ball_circle", "Balls", (xm, 0, 0), (1, 0, 0), R_BALL, BALL, N_BALL)]),
            ("bearings", f"{name}_cage", "rib_board", [ring("Cage", xm - 2.7, xm + 2.7, 8.3, 9.7, 0.2), ("cut_ball_circle", "Pockets", (xm, 0, 0), (1, 0, 0), R_BALL, BALL + 0.2, N_BALL)])]


SPEC = [
    ("shaft", "shaft", "machined_steel", [
        turned("Shaft", [(71.8, 0), (71.8, 2.6), (72.2, 3.0), (77.0, 3.0), (77.0, 4.0), (124.0, 4.0), (124.0, 5.0), (134.5, 5.0), (134.5, 6.6), (137.5, 8.0), (229.0, 8.0), (232.0, 6.6), (232.0, 5.0), (262.0, 5.0),
                         (262.0, 4.5), (280.0, 4.5), (280.0, 3.5), (288.6, 3.5), (289.0, 3.1), (289.0, 0)], 0.0),
        ("cut_lathe", "CentreHole", [(287.0, 0), (290.0, 0), (290.0, 1.4)], 0.0)]),
    ("shaft", "front_spacer", "polished_steel", [ring("Spacer", 124.0, 126.5, 5.0, 7.2, 0.2)]),
    ("shaft", "rear_spacer", "polished_steel", [ring("Spacer", 240.0, 262.0, 5.0, 7.5, 0.3)]),
    *[(g, n, f, ops + [("cut_pins", "OilHole", 130.5, 9.0, 14.0, 1.0, 1, LUBE)] if n == "front_bearing_outer_race" else ops)
      for g, n, f, ops in bearing("front_bearing", *BEARINGS[0])],
    *bearing("rear_bearing", *BEARINGS[1]),
    ("bearings", "rear_bearing_sleeve", "machined_steel", [ring("Sleeve", 231.0, 242.0, 13.0, 14.45, 0.2)]),
    ("bearings", "preload_spring", "polished_steel", [("helix", "Coil", 215.6, 229.8, 12.3, 0.8, 5)]),
    ("bearings", "spring_seat", "machined_steel", [ring("Seat", 213.0, 214.8, 10.8, 14.5, 0.2)]),
    ("bearings", "spring_washer", "machined_steel", [ring("Washer", 230.6, 232.0, 10.8, 12.95, 0.2)]),
]
REPEATS = {}
WHOLE = "all"
PREFIX = "p400_"


@glb("../GLB/p400_rotor.glb", tolerance=0.05, angle=12)
@stl("../STL/p400_rotor.stl")
@step("../STEP/p400_rotor.step")
def p400_rotor():
    return component("rotor_and_bearings", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    p400_rotor()
