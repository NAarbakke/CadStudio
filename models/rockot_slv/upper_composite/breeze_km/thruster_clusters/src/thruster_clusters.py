# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Vernier engines and attitude thrusters of the Breeze-KM in four clusters. Units mm, vehicle frame.

The user's guide states four 400 N verniers and twelve 13 N attitude thrusters; Figure 2-2 draws one vernier on each body axis with
three small thrusters beside it, two facing outwards and one sideways. Positions and the outlines of the nozzles are read there; valves, brackets and lines are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "rockot_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from rockot_frame import bell, component, fit
from breeze_tanks import aft_ball

R_VERNIER, SHELF = 890.0, 9100.0
VERNIER = [(9172, 21), (9196, 21), (9212, 9), (9226, 18), (9262, 46), (9306, 68), (9358, 84)]


def small(name, origin, axis):
    """A 13 N thruster: valve, chamber, heat flange and nozzle, `origin` at the back of its valve."""
    return [("lathe", name, [(0, 0), (0, 20), (52, 20), (52, 11), (74, 11), (74, 40), (79, 40), (79, 11), (92, 7), (120, 26), (120, 23), (92, 4), (76, 8), (70, 0)], 0, origin, axis)]


SPEC = fit([
    ("bracket", "cluster_web", "cast_alloy", [("fins", "Web", [(8700, 800), (SHELF - 5, 800), (SHELF - 5, 1040), (8960, 1040), (8700, 960)], 14, 1), ("cut_part", "Bulkhead", aft_ball)]),
    ("bracket", "cluster_struts", "cast_alloy", [("pipe", f"Strut{s}", [(8840, 870, 30 * s), (SHELF - 5, 860, 130 * s)], 20) for s in (1, -1)] + [("cut_part", "Bulkhead", aft_ball), ("cut_box", "Shelf", (SHELF + 45, 900, 0), (100, 500, 400))]),
    ("bracket", "cluster_shelf", "machined_steel", [("box", "Shelf", (SHELF, 925, 0), (10, 290, 320)), ("cut_pin_row", "Holes", (SHELF, 830, -110), (0, 0, 220), 2, (1, 0, 0), 60, 40)]),
    ("vernier", "vernier_chamber", "nozzle_alloy", [("part", "Chamber", bell, VERNIER, 3, bd.Pos(0, R_VERNIER, 0)),
                                                    ("lathe", "ExitBead", [(9350, 85), (9358, 85), (9358, 91), (9350, 91)], 1, (0, R_VERNIER, 0), (1, 0, 0))]),
    ("vernier", "vernier_injector", "machined_steel", [("lathe", "Head", [(9148, 0), (9148, 24), (9164, 34), (9172, 34), (9172, 0)], 2, (0, R_VERNIER, 0), (1, 0, 0))]),
    ("vernier", "vernier_valves", "brass", [("box", "Block", (SHELF + 26.5, R_VERNIER, 0), (43, 56, 80)), ("pin_row", "Solenoids", (SHELF + 20, R_VERNIER, -58), (0, 0, 116), 2, (0, 0, 1), 28, 36)]),
    ("attitude_thrusters", "outward_thrusters", "nozzle_alloy", small("Left", (9150, 965, -104), (0, 1, 0)) + small("Right", (9150, 965, 104), (0, 1, 0))),
    ("attitude_thrusters", "sideways_thruster", "nozzle_alloy", small("Side", (9054, 1015, 8), (0, 0, 1))),
    ("attitude_thrusters", "thruster_mounts", "cast_alloy", [("box", f"Mount{s}", (SHELF + 17.5, 985, 104 * s), (25, 36, 40)) for s in (1, -1)] + [("box", "SideMount", (SHELF - 15.5, 1015, 34), (21, 40, 36))]),
    ("lines", "propellant_lines", "polished_steel", [("sweep", f"Line{s}", [(SHELF + 20, R_VERNIER, 76 * s), (SHELF + 20, R_VERNIER, 104 * s), (9150, 905, 104 * s), (9150, 966, 104 * s)], 10, 14) for s in (1, -1)]),
], {"propellant_lines": ["outward_thrusters", "vernier_valves"]})
REPEATS = {label: (4, 0) for _, label, _, _ in SPEC}
WHOLE = "all"


@glb("../GLB/thruster_clusters.glb", tolerance=0.2, angle=8)
@stl("../STL/thruster_clusters.stl")
@step("../STEP/thruster_clusters.step")
def thruster_clusters():
    return component("thruster_clusters", SPEC, REPEATS)


if __name__ == "__main__":
    thruster_clusters()
