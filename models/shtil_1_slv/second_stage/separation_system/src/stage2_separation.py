# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Separation system at the front of the Shtil-1's second stage: a detonating cord round the skin that cuts the third stage free. Units mm, vehicle frame.

That detonating cords separate the stages is stated (Russian Wikipedia on the R-29RM); drawings and photographs show a raised band just behind the joint.
Section, clips, detonators and transfer lines are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "shtil_1_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from shtil_frame import JOINT_23, R, V, around, clear_of, component, fit, slab, turned

X_CUT = JOINT_23 + 46
DETONATORS = [V(p) for p in (15, 75, 195, 255)]


def charge(x):
    """Section of the cord's housing on the skin at station x: a low ridge with sloping sides."""
    return [(x - 20, R), (x - 16, R + 7), (x - 7, R + 12), (x + 7, R + 12), (x + 16, R + 7), (x + 20, R)]


def saddle(x, h, w, half, r=0.0):
    """Block over the cord's housing: h high, w along the body, `half` degrees to either side."""
    return slab(x - w / 2, x + w / 2, R + r, R + h, half)


CORD = ("cut_torus", "Cord", X_CUT, R + 4.5, 3.2)
SPEC = fit([
    ("cutting_charge", "cord_housing", "machined_steel", [turned("Housing", charge(X_CUT)), ("cut_torus", "Cord", X_CUT, R + 4.5, 3.2)]),
    ("cutting_charge", "detonating_cord", "stripe_red", [("torus", "Cord", X_CUT, R + 4.5, 3.2)]),
    ("cutting_charge", "cord_clips", "anodised_alu", [("part", "Clip", saddle, X_CUT, 15, 52, 0.7), CORD]),
    ("cutting_charge", "clip_screws", "fastener", [("pins", "Front", X_CUT - 23, R + 15, R + 18, 5, 1), ("pins", "Aft", X_CUT + 23, R + 15, R + 18, 5, 1)]),
    ("detonators", "detonator_blocks", "machined_steel", [("part", "Block", saddle, X_CUT, 34, 64, 1.7), CORD]),
    ("detonators", "detonator_caps", "brass", [("pins", "Cap", X_CUT, R + 34, R + 50, 26, 1), ("pins", "Plug", X_CUT, R + 50, R + 60, 16, 1)]),
], {"cord_clips": ["cord_housing"], "detonator_blocks": ["cord_housing"]})
REPEATS = {"cord_clips": clear_of(around(48, 0), [(15, 3.5), (75, 3.5), (195, 3.5), (255, 3.5), (60, 6.5), (120, 6.5)]), "detonator_blocks": DETONATORS, "detonator_caps": DETONATORS}
REPEATS["clip_screws"] = REPEATS["cord_clips"]
WHOLE = set()
PREFIX = "s2_"


@glb("../GLB/stage2_separation.glb", tolerance=0.3, angle=9)
@stl("../STL/stage2_separation.stl")
@step("../STEP/stage2_separation.step")
def stage2_separation():
    return component("separation_system", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    stage2_separation()
