# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""The four solid retro rockets of Rockot's first stage, which brake it after separation. Units mm, vehicle frame.

The user's guide states four and draws the unit twice in Figure 2-1: a bracket with two bolts, a nut, a neck and a body 185 across, 670 long in all, once
under the separation line and once on the tail. The drawing puts them 34 degrees off axis IV; two launch photographs show units of that shape and length on axes II and IV,
and at stations up to 500 further aft, which is where they stand here. Height above the skin after the photographs.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "rockot_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from rockot_frame import R, component, fit, patch, slab
from lib.shapes import hex_circle

FRONTS = (12230.0, 27130.0)                     # front ends of the forward and the tail unit
AXIS_R = R + 96.0


def body(x, points, c=4.0):
    return ("lathe", f"Part{x:.0f}", [(x + a, r) for a, r in points], c, (0, AXIS_R, 0), (1, 0, 0))


SPEC = fit([
    ("mounts", "brackets", "cast_alloy", [op for x in FRONTS for op in (patch(f"Base{x:.0f}", x + 90, 180, 350, 180, 26, 0, 84), ("box", f"Post{x:.0f}", (x + 120, R + 60, 0), (100, 72, 110)),
                                                                       ("box", f"Saddle{x:.0f}", (x + 560, R + 6, 0), (70, 32, 100)), ("cut_part", f"Skin{x:.0f}", slab, x - 50, x + 800, 1100, R, 14))]
     + [("cut_part", "Bodies", lambda: [_drum(x) for x in FRONTS])]),
    ("mounts", "bracket_bolts", "fastener", [("part", f"Bolts{x:.0f}", lambda x=x: [h for z in (-105, 105) for h in hex_circle((x + 92, R + 26, z), (0, 1, 0), 0.0, 44, 20, 1)]) for x in FRONTS]),
    ("motors", "motor_necks", "polished_steel", [op for x in FRONTS for op in (body(x, [(170, 0), (170, 54), (354, 54), (354, 0)]),)]),
    ("motors", "motor_nuts", "dark_steel", [op for x in FRONTS for op in (("hex_circle", f"Nut{x:.0f}", (x + 202, AXIS_R, 0), (1, 0, 0), 0.0, 156, 44, 1), ("cut_lathe", f"Bore{x:.0f}", [(x + 100, 0), (x + 300, 0), (x + 300, 54), (x + 100, 54)], 0, (0, AXIS_R, 0), (1, 0, 0)))]),
    ("motors", "motor_cases", "gelcoat_white", [op for x in FRONTS for op in (body(x, [(354, 0), (354, 80), (366, 90), (650, 90), (668, 74), (668, 0)], 5),)]),
    ("motors", "case_bands", "stripe_red", [("lathe", f"Band{x:.0f}", [(x + 470, 90), (x + 500, 90), (x + 500, 92), (x + 470, 92)], 0, (0, AXIS_R, 0), (1, 0, 0)) for x in FRONTS]),
], {"bracket_bolts": ["brackets"]})
REPEATS = {label: (2, 0) for _, label, _, _ in SPEC}
WHOLE = "all"


def _drum(x):
    """The space of a motor's case."""
    from lib.shapes import lathe
    return lathe([(x + 354, 0), (x + 354, 90), (x + 668, 90), (x + 668, 0)], 0, (0, AXIS_R, 0), (1, 0, 0))


@glb("../GLB/retro_rockets.glb", tolerance=0.4, angle=8)
@stl("../STL/retro_rockets.stl")
@step("../STEP/retro_rockets.step")
def retro_rockets():
    return component("retro_rockets", SPEC, REPEATS)


if __name__ == "__main__":
    retro_rockets()
