# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""What sits on the outside of Rockot's second stage: cable conduit, red cover and the halves of the guide shoes. Units mm, vehicle frame.

Conduit, its end box and the shoes are drawn in Figure 2-1 of the user's guide. The dark red cover beside the conduit shows in two
launch photographs, 82 degrees round from the side the drawing is seen from; what it covers is not stated.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "rockot_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from rockot_frame import SEPARATION, UPPER_JOINT, component, conduit, patch, shoes, steps

A_CONDUIT = -58.7
CONDUIT = (9890.0, SEPARATION - 6)
SPEC = [
    (None, "cable_conduit", "gunship_grey", [("part", "Conduit", conduit, *CONDUIT, 32, A_CONDUIT)]),
    (None, "conduit_clips", "machined_steel", [patch(f"Clip{i}", x, 30, 116, A_CONDUIT, 4) for i, x in enumerate(steps(10060, SEPARATION - 150, 300))] + [("cut_part", "Conduit", conduit, *CONDUIT, 32, A_CONDUIT)]),
    (None, "conduit_end_box", "gunship_grey", [patch("Box", 9806, 168, 300, -51, 46, 0, 14), ("cut_part", "Conduit", conduit, *CONDUIT, 32, A_CONDUIT)]),
    (None, "red_cover", "airframe_red", [patch("Cover", 10230, 690, 580, -82, 5, 0, 20)]),
    (None, "guide_shoes", "dark_steel", [("part", "Shoes", shoes, (9711.0, UPPER_JOINT, 92.0))]),
    (None, "fill_ports", "machined_steel", [patch(f"Port{i}", x, 110, 110, phi, 8, 0, 55) for i, (x, phi) in enumerate(((10800, 40), (11350, 40), (10800, 220), (11350, 220)))]),
    (None, "port_plugs", "brass", [patch(f"Plug{i}", x, 60, 60, phi, 16, 8, 30) for i, (x, phi) in enumerate(((10800, 40), (11350, 40), (10800, 220), (11350, 220)))]),
]
REPEATS = {}
WHOLE = set()
PREFIX = "s2_"


@glb("../GLB/stage2_external.glb", tolerance=0.5, angle=10)
@stl("../STL/stage2_external.stl")
@step("../STEP/stage2_external.step")
def stage2_external():
    return component("external_equipment", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    stage2_external()
