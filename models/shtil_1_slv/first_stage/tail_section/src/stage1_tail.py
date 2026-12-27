# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Tail section of the Shtil-1's first stage: skin, frames, oval windows, a hatch, connectors and wrapped cables. Units mm, vehicle frame.

Photographs of the RD-0243 (figures/re_180712.jpg) and of the missile's tail (re_180711.jpg) show the ring round the engine with oval windows and brackets, the
row of connectors beside axis IV, an open tail without a heat shield and thick white-wrapped cables and pipes. Number and size of the windows, frames,
bottles and the cables' run are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "shtil_1_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from shtil_frame import BODY_END, R, R_LON, RI, TAIL, V, around, at, bars, component, disc_screws, fit, frames, line, opening, patch, ring, screws, turned
from engine_rd0245 import not_in_tank

WINDOWS, X_WINDOW = [25.0, 155.0, 205.0, 335.0], 14150.0        # view angles of the oval windows
HATCH = (13985.0, 0.0)
CONNECTORS = [-21.0, -15.0, -9.0, -3.0, 3.0, 9.0, 15.0, 21.0]
FRAMES = (14060.0, 14250.0, 14352.0)

SPEC = fit([
    ("shell", "tail_skin", "shtil_teal", [ring("Skin", TAIL, 14425, RI, R, 0), opening("Windows", X_WINDOW, 150, 90, WINDOWS, 45), opening("Hatch", HATCH[0], 140, 320, HATCH[1], 20)]),
    ("shell", "end_ring", "machined_steel", [turned("Ring", [(14425, 938), (14425, R), (BODY_END, R), (BODY_END, 900), (14443, 900), (14443, 938)])]),
    ("shell", "tail_frames", "anodised_alu", [*frames("Frame", FRAMES, 18, 905), opening("Windows", X_WINDOW, 170, 110, WINDOWS, 55)]),
    ("shell", "tail_stringers", "anodised_alu", [bars("Stringer", TAIL + 4, 14421, R_LON, RI, 8)]),
    ("openings", "window_rims", "machined_steel", [patch("Rims", X_WINDOW, 182, 122, WINDOWS, 5, 0, 61), opening("Windows", X_WINDOW, 150, 90, WINDOWS, 45)]),
    ("openings", "hatch_cover", "shtil_teal_dark", [patch("Cover", HATCH[0], 137, 317, HATCH[1], 0, -4.9, 19)]),
    ("openings", "hatch_backing", "machined_steel", [patch("Backing", HATCH[0], 176, 356, HATCH[1], -5, -10, 38), opening("Hole", HATCH[0], 104, 284, HATCH[1], 6)]),
    ("openings", "hatch_screws", "fastener", [("part", "Screws", lambda: [s for p in (-8.6, -4.3, 0, 4.3, 8.6) for x in (-58, 58) for s in patch("S", HATCH[0] + x, 12, 12, p, 2, 0, 6)[2](*patch("S", HATCH[0] + x, 12, 12, p, 2, 0, 6)[3:])])]),
    ("openings", "connector_plate", "shtil_teal_dark", [patch("Plate", 14288, 78, 780, 0, 5, 0, 12)]),
    ("openings", "connectors", "brass", [patch("Plugs", 14288, 46, 46, CONNECTORS, 24, 5, 23)]),
    ("cables", "base_harness", "glass_wrap", [("torus", "Ring", 14378, 878, 27)]),
    ("cables", "harness_bundles", "glass_wrap", [("sweep", "Bundle", line((14056, 850, 0), (14240, 850, 0), (14300, 860, 0), (14378, 878, 0)), 40, 50)]),
    ("cables", "harness_clamps", "machined_steel", [("box", "Clamp", (14378, 890, 0), (18, 74, 40)), ("cut_lathe", "Frame", [(14300, R_LON), (14420, R_LON), (14420, 980), (14300, 980)], 0)]),
    ("cables", "cable_connectors", "dark_steel", [("axial_pins", "Shell", 13990, 850, 60, 140, 1), ("cut_part", "Tank", not_in_tank)]),
    ("equipment", "gas_bottles", "polished_alloy", [("lathe", f"Bottle{p:.0f}", [(14030, 0), (14030, 14), (14046, 42), (14080, 58), (14230, 58), (14264, 42), (14280, 14), (14280, 0)], 6, (0, *at(835, p)), (1, 0, 0)) for p in (30, 150, 210, 330)]),
    ("equipment", "bottle_straps", "machined_steel", [("pins", f"Strap{i}{p:.0f}", x, 840, R_LON, 34, 1, p) for i, x in enumerate((14100, 14210)) for p in (30, 150, 210, 330)]),
    ("equipment", "control_units", "electronics", [("box", f"Unit{p:.0f}", (14155, *at(882, p)), (150, 80, 170), (p, 0, 0)) for p in (52, 128, 232, 308)]
     + [("pins", f"Stud{i}{p:.0f}", x, 915, 950, 20, 1, p) for i, x in enumerate((14110, 14200)) for p in (52, 128, 232, 308)] + [("cut_lathe", "Skin", [(13900, RI), (14400, RI), (14400, 960), (13900, 960)], 0)]),
    ("fasteners", "tail_screws", "fastener", [screws("Front", TAIL + 14), screws("Aft", 14412)]),
], {"bottle_straps": ["gas_bottles"], "harness_clamps": ["base_harness"], "harness_bundles": ["base_harness"], "cable_connectors": ["harness_bundles"]})
FREE = [a for a in around(48, 3.75) if all(abs((a - V(p) + 180) % 360 - 180) > 4.2 for p in WINDOWS) and abs(a - 180) > 13]
REPEATS = {"tail_stringers": FREE, "harness_bundles": (8, 22.5), "harness_clamps": (8, 0), "cable_connectors": (8, 22.5),
           "tail_screws": [a for a in around(72, 2.5) if abs(a - 180) > 13 and min(abs((a - V(p) + 180) % 360 - 180) for p in (60, 120)) > 7]}
WHOLE = set()
PREFIX = "tail_"


@glb("../GLB/stage1_tail.glb", tolerance=0.5, angle=10)
@stl("../STL/stage1_tail.stl")
@step("../STEP/stage1_tail.step")
def stage1_tail():
    return component("tail_section", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    stage1_tail()
