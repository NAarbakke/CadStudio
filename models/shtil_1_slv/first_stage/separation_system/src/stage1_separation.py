# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Separation system of the Shtil-1's first stage: detonating cords round the body at both ends of the oxidizer tank and four along it. Units mm, vehicle frame.

Stated: stages part by detonating cords, with cords along the first stage's oxidizer tank that lay its shell open (Russian Wikipedia on the R-29RM).
A drawing shows one such line at axis IV; three more, a quarter turn apart, are assumed. A recovered piece of the stage begins with a clean cut round the body at
station 10,885, just in front of the common bulkhead (profile/README.md): the second ring charge stands there. The cords' section, clips and detonators are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "shtil_1_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from shtil_frame import JOINT_12, R, V, around, bd, clear_of, component, fit, slab, steps, turned
from stage2_separation import charge, saddle

X_CUT, X_AFT = JOINT_12 + 46, 10885.0
X0, X1 = X_CUT + 44, X_AFT - 44
LINES = [V(p) for p in (0, 90, 180, 270)]
DETONATORS = [V(p) for p in (15, 75, 195, 255)]
CLIPS = steps(X0 + 60, X1 - 60, 249)
CORD, AFT_CORD = [("cut_torus", "Cord", x, R + 4.5, 3.2) for x in (X_CUT, X_AFT)]
LONG_CORD = ("cut_axial_pins", "Cord", (X0 + X1) / 2, R + 4.5, 6.4, X1 - X0 + 200, 1)


def ridge():
    """The lengthwise housing on +Y."""
    prism = bd.extrude(bd.Plane.YZ.offset(X0) * bd.Face(bd.Wire.make_polygon([(R - 5, -20), (R + 7, -16), (R + 12, -7), (R + 12, 7), (R + 7, 16), (R - 5, 20)], close=True)), amount=X1 - X0)
    return prism - bd.Pos((X0 + X1) / 2, 0, 0) * bd.Cylinder(R, X1 - X0 + 10, rotation=(0, 90, 0))


SPEC = fit([
    ("ring_charge", "ring_housing", "machined_steel", [turned("Housing", charge(X_CUT)), CORD]),
    ("ring_charge", "ring_cord", "stripe_red", [("torus", "Cord", X_CUT, R + 4.5, 3.2)]),
    ("ring_charge", "ring_clips", "anodised_alu", [("part", "Clip", saddle, X_CUT, 15, 52, 0.7), CORD]),
    ("aft_ring_charge", "aft_housing", "machined_steel", [turned("Housing", charge(X_AFT)), AFT_CORD]),
    ("aft_ring_charge", "aft_cord", "stripe_red", [("torus", "Cord", X_AFT, R + 4.5, 3.2)]),
    ("aft_ring_charge", "aft_clips", "anodised_alu", [("part", "Clip", saddle, X_AFT, 15, 44, 0.7), AFT_CORD]),
    ("lengthwise_charges", "long_housings", "machined_steel", [("part", "Ridge", ridge), LONG_CORD]),
    ("lengthwise_charges", "long_cords", "stripe_red", [("axial_pins", "Cord", (X0 + X1) / 2, R + 4.5, 6.4, X1 - X0, 1)]),
    ("lengthwise_charges", "long_clips", "anodised_alu", [("part", "Clips", lambda: [slab(x - 12, x + 12, R, R + 15, 1.7) for x in CLIPS])]),
    ("lengthwise_charges", "clip_screws", "fastener", [("part", "Screws", lambda: [bd.Rot(1.4 * s, 0, 0) * bd.Pos(x, R + 17, 0) * bd.Cylinder(4, 4, rotation=(90, 0, 0)) for x in CLIPS for s in (1, -1)])]),
    ("detonators", "detonator_blocks", "machined_steel", [("part", "Block", saddle, X_CUT, 34, 64, 2.2), CORD]),
    ("detonators", "aft_detonator_blocks", "machined_steel", [("part", "Block", saddle, X_AFT, 34, 44, 2.2), AFT_CORD]),
    ("detonators", "detonator_caps", "brass", [("pins", "Cap", X_CUT, R + 34, R + 50, 26, 1), ("pins", "Plug", X_CUT, R + 50, R + 60, 16, 1), ("pins", "AftCap", X_AFT, R + 34, R + 50, 26, 1), ("pins", "AftPlug", X_AFT, R + 50, R + 60, 16, 1)]),
    ("detonators", "end_blocks", "machined_steel", [("part", "Block", lambda: [slab(X0 - 44, X0, R, R + 26, 2.0), slab(X1, X1 + 44, R, R + 26, 2.0)]), ("pins", "Caps", X0 - 20, R + 26, R + 40, 24, 1), ("pins", "Cap2", X1 + 20, R + 26, R + 40, 24, 1), *[("cut_part", "Housing", lambda x=x: bd.Pos(x, 0, 0) * bd.Cylinder(R + 60, 52.4, rotation=(0, 90, 0))) for x in (X_CUT, X_AFT)]]),
], {"ring_clips": ["ring_housing"], "detonator_blocks": ["ring_housing"], "aft_clips": ["aft_housing"], "aft_detonator_blocks": ["aft_housing"], "long_clips": ["long_housings"]})
SPEC = [(g, label, f, ops + [LONG_CORD] if label == "long_clips" else ops) for g, label, f, ops in SPEC]
CLEAR = clear_of(around(48, 0), [(p, 3.5) for p in (15, 75, 195, 255)] + [(60, 7.5), (120, 7.5)])
REPEATS = {"ring_clips": CLEAR, "aft_clips": CLEAR, "detonator_blocks": DETONATORS, "aft_detonator_blocks": DETONATORS, "detonator_caps": DETONATORS,
           **{label: LINES for label in ("long_housings", "long_cords", "long_clips", "clip_screws", "end_blocks")}}
WHOLE = set()
PREFIX = "s1_"


@glb("../GLB/stage1_separation.glb", tolerance=0.3, angle=9)
@stl("../STL/stage1_separation.stl")
@step("../STEP/stage1_separation.step")
def stage1_separation():
    return component("separation_system", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    stage1_separation()
