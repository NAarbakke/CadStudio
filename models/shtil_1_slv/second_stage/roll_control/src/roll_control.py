# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Roll control of the Shtil-1's second stage: four pairs of nozzles fed with oxidizer-rich gas from the 3D38's turbopump. Units mm, vehicle frame.

That special nozzles burning on this gas control roll is stated (Russian Wikipedia on the R-29RM); the colour cutaway shows a nozzle near the wall behind
the bulkhead, at r = 760 and x = 7,830. Four pairs, the ring line and the duct are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "shtil_1_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from shtil_frame import component, fit, line
from engine_3d38 import SPEC as ENGINE
from engine_3d38 import Y_PUMP
from stage2_tanks import aft_x

R_NOZZLE, X_NOZZLE, X_RING, R_RING = 760.0, 7850.0, 8040.0, 700.0
BELL = [(34, 0), (34, 20), (52, 20), (60, 11), (112, 32), (112, 28), (60, 7), (54, 0)]
A_DUCT = 312.63                                 # angle about X at which the duct reaches the ring line


def post():
    return ("axial_pins", "Post", (aft_x(R_NOZZLE) + X_NOZZLE) / 2, R_NOZZLE, 44, X_NOZZLE - aft_x(R_NOZZLE), 1)


SPEC = fit([
    ("nozzles", "nozzle_blocks", "cast_alloy", [("box", "Block", (X_NOZZLE, R_NOZZLE, 0), (66, 62, 68))]),
    ("nozzles", "roll_nozzles", "nozzle_alloy", [("lathe", f"Nozzle{s}", BELL, 0, (X_NOZZLE, R_NOZZLE, 0), (0, 0, s)) for s in (1, -1)]),
    ("nozzles", "gas_valves", "brass", [("pins", "Valve", X_NOZZLE, R_NOZZLE + 31, R_NOZZLE + 74, 44, 1)]),
    ("nozzles", "nozzle_posts", "machined_steel", [post(), ("cut_lathe", "Bulkhead", [(7300, 600), (aft_x(600) + 8, 600), (aft_x(900) + 8, 900), (7300, 900)], 0)]),
    ("gas_lines", "gas_ring", "hot_alloy", [("torus", "Ring", X_RING, R_RING, 18)]),
    ("gas_lines", "gas_risers", "hot_alloy", [("sweep", "Riser", line((X_NOZZLE + 20, R_NOZZLE, 0), (X_RING, R_NOZZLE, 0), (X_RING, R_RING, 0)), 30, 30)]),
    ("gas_lines", "gas_duct", "hot_alloy", [("sweep", "Duct", [(7365, Y_PUMP, -70), (7365, Y_PUMP, -250), (X_RING, Y_PUMP, -250), line((X_RING, R_RING, A_DUCT))[0]], 44, 60)]),
    ("gas_lines", "duct_sleeves", "polished_alloy", [("lathe", f"Sleeve{i}", [(x, 20), (x, 31), (x + 50, 31), (x + 50, 20)], 2, (0, Y_PUMP, -250), (1, 0, 0)) for i, x in enumerate((7560, 7760, 7960))]),
], {"nozzle_posts": ["nozzle_blocks"], "gas_risers": ["nozzle_blocks", "gas_ring"], "gas_duct": ["turbine", "gas_ring"], "duct_sleeves": ["gas_duct"]}, ENGINE)
REPEATS = {label: (4, 45) for label in ("nozzle_blocks", "roll_nozzles", "gas_valves", "nozzle_posts", "gas_risers")}
WHOLE = "all"
PREFIX = "s2_"


@glb("../GLB/roll_control.glb", tolerance=0.3, angle=9)
@stl("../STL/roll_control.stl")
@step("../STEP/roll_control.step")
def roll_control():
    return component("roll_control", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    roll_control()
