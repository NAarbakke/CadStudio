# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""What sits on the outside of the Shtil-1's third stage: pods of the steering chambers, their covers, painted fields and a wrapped cable. Units mm,
vehicle frame.

The four pods with orange covers, the white fields behind them, the white wedges between them, dark fields towards the joint and red covers show in the
photograph of the vehicle in its assembly hall (figures/habr_11.png) and in Makeyev's drawings (habr_18.png, habr_24.png). The wrapped
cable is on a photograph from behind (re_180713.jpg).
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "shtil_1_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from shtil_frame import V, body, component, fit, line, offset, patch, sheet
from engine_3d36 import X_FUEL, core

ORIGIN, AXIS = (1002.0, 640.0, 0.0), (373.0, 85.0, 0.0)       # front end and direction of a pod
LONG = (373.0 ** 2 + 85.0 ** 2) ** 0.5
POD = [(0, 0), (4, 50), (22, 92), (62, 126), (130, 152), (240, 174), (LONG, 190)]
INNER = [(5, 0)] + [(a, r) for a, r in offset(POD, -5)[1:-1]] + [(LONG, 185)]
AXES, BETWEEN = [0, 90, 180, 270], [45, 135, 225, 315]
WHITE = [(1420, -186), (1560, -240), (2015, -290), (2015, 290), (1560, 240), (1420, 186)]
DARK = [(2015, -290), (2200, -280), (2500, -165), (2866, -165), (2866, 165), (2500, 165), (2200, 280), (2015, 290)]
WEDGES = [(1700, 0), (2462, -170), (2462, 170)]
CABLE = V(120)
SPEC = fit([
    ("pods", "chamber_pods", "shtil_teal", [("lathe", "Pod", POD + INNER[::-1], 0, ORIGIN, AXIS), ("cut_part", "Body", core), ("cut_pins", "LinePort", X_FUEL, 640, 700, 16, 1, 3)]),
    ("pods", "pod_covers", "cover_orange", [("lathe", "Cover", [(LONG, 0), (LONG, 194), (LONG + 6, 197), (LONG + 26, 192), (LONG + 26, 0)], 2, ORIGIN, AXIS), ("cut_part", "Body", core)]),
    ("pods", "cover_straps", "machined_steel", [("box", f"Strap{s}", (1388.4, 796.8, 60 * s), (6, 130, 14), (0, 0, 12.84)) for s in (1, -1)] + [("cut_part", "Body", core)]),
    ("paint", "white_fields", "marking_white", [("part", "Fields", sheet, WHITE, AXES)]),
    ("paint", "dark_fields", "shtil_teal_dark", [("part", "Fields", sheet, DARK, AXES)]),
    ("paint", "white_wedges", "marking_white", [("part", "Wedges", sheet, WEDGES, BETWEEN)]),
    ("paint", "dark_patches", "shtil_teal_dark", [patch("Patches", 2668, 392, 340, BETWEEN)]),
    ("covers", "red_covers", "stripe_red", [patch("Covers", 2690, 110, 110, [62, 152, 242, 332], 12, 0, 55)]),
    ("covers", "cover_rims", "machined_steel", [patch("Rims", 2690, 140, 140, [62, 152, 242, 332], 5, 0, 70), ("cut_part", "Covers", sheet, *patch("Covers", 2690, 110, 110, [62, 152, 242, 332], 12, 0, 55)[3:])]),
    ("cable", "wrapped_cable", "glass_wrap", [("sweep", "Cable", line((1090, body(1090) + 34, CABLE), (2440, body(2440) + 34, CABLE), (2540, 959, CABLE), (2810, 959, CABLE)), 50, 120)]),
    ("cable", "cable_connectors", "dark_steel", [("box", "Front", (1072, *line((0, body(1072) + 32, CABLE))[0][1:]), (44, 74, 74), (CABLE, 0, 0)), ("box", "Aft", (2836, *line((0, 955, CABLE))[0][1:]), (56, 74, 80), (CABLE, 0, 0)), ("cut_part", "Body", core),
                                                ("cut_axial_pins", "Skirt", 2836, 0, 1850, 80, 1)]),
    ("cable", "cable_clamps", "machined_steel", [("box", f"Clamp{i}", (x, *line((0, body(x) + (34 if x < 2467 else 34), CABLE))[0][1:]), (26, 76, 84), (CABLE, 0, 0)) for i, x in enumerate((1300, 1580, 1860, 2140, 2400, 2700))]
     + [("cut_part", "Body", core), ("cut_axial_pins", "Skirt", 2690, 0, 1850, 440, 1)]),
], {"cover_straps": ["pod_covers"], "cable_clamps": ["wrapped_cable"], "cable_connectors": ["wrapped_cable"]})
REPEATS = {"chamber_pods": (4, 0), "pod_covers": (4, 0), "cover_straps": (4, 0)}
WHOLE = set()
PREFIX = "s3_"


@glb("../GLB/stage3_external.glb", tolerance=0.4, angle=10)
@stl("../STL/stage3_external.stl")
@step("../STEP/stage3_external.step")
def stage3_external():
    return component("external_equipment", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    stage3_external()
