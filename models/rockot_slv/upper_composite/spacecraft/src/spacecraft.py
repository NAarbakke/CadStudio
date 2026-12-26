# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Generic Earth-observation satellite that fills the Rockot payload bay. Units mm, vehicle frame.

A stand-in, not a copy of a satellite that flew: a foil-wrapped body with folded solar panels either side, the kind that the
photographs in the user's guide (section 1) show on the adapter. Every size here is assumed, and all of it stays inside the payload envelope of
Figure 4-3 (diameter 2,380 along the cylinder).
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "rockot_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from rockot_frame import component, fit, ring, turned
from payload_adapter import SEP

BUS = (3790.0, SEP - 110)                       # stations of the body
HALF = 560.0                                    # half its width
TOP = 3130.0                                    # front of the instrument module
PANEL_X, PANEL = (BUS[0] + BUS[1]) / 2, (1900.0, 1080.0)


def block(x0, x1, w, d, r):
    """Box along X with its long edges rounded."""
    b = bd.Pos((x0 + x1) / 2, 0, 0) * bd.Box(x1 - x0, w, d)
    return bd.fillet(b.edges().filter_by(bd.Axis.X), r)


def quilt(x0, x1, half, pitch):
    """Raised seams of a foil blanket: strips round the body, 3 proud."""
    n = round((x1 - x0) / pitch)
    return [block(x0 + (x1 - x0) * (i + 0.5) / n - 9, x0 + (x1 - x0) * (i + 0.5) / n + 9, 2 * half + 6, 2 * half + 6, 40) - block(x0 - 50, x1 + 50, 2 * half, 2 * half, 40) for i in range(n)]


def cells(y, nx=9, nz=5):
    """Solar cells on the face at height y, one module per tile."""
    px, pz = (PANEL[0] - 60) / nx, (PANEL[1] - 60) / nz
    return [bd.Pos(PANEL_X + (i - (nx - 1) / 2) * px, y, (k - (nz - 1) / 2) * pz) * bd.Box(px - 10, 2, pz - 10) for i in range(nx) for k in range(nz)]


RADIATORS = [(4700, 60, 564, 520, 520), (5250, -40, -564, 460, 640)]     # centre and size of what lies flat on the body
PATCHES = [(4100, 300, 565, 120, 120), (5500, -300, 565, 120, 120)]
SENSORS = [(3980, -380, 572, 60, 60), (3980, 380, -572, 60, 60)]
ON_BODY = [*RADIATORS, *PATCHES, *SENSORS, (4350, 0, -570, 90, 90)]
SPEC = fit([
    ("structure", "separation_ring", "machined_steel", [("lathe", "Ring", [(SEP - 5.7, 607.5), (SEP, 607.5), (SEP, 565.5), (SEP - 13, 565.5), (SEP - 13, 592), (BUS[1] + 14, 592), (BUS[1] + 14, 560),
                                                                           (BUS[1], 560), (BUS[1], 640), (BUS[1] + 14, 640), (BUS[1] + 14, 599), (SEP - 10, 599)], 1.0)]),
    ("structure", "body", "foil_gold", [("part", "Body", block, *BUS, 2 * HALF, 2 * HALF, 40)]),
    ("structure", "body_seams", "brass", [("part", "Seams", quilt, *BUS, HALF, 340)] + [("cut_box", f"Clear{i}", (x, y, z), (dx, dy, 40)) for i, (x, y, z, dx, dy) in enumerate(ON_BODY)]),
    ("structure", "base_plate", "anodised_alu", [("part", "Plate", block, BUS[1] - 24, BUS[1], 2 * HALF + 30, 2 * HALF + 30, 50), ("cut_part", "Body", block, *BUS, 2 * HALF, 2 * HALF, 40)]),
    ("instrument", "instrument_module", "foil_gold", [("part", "Module", block, TOP, BUS[0], 860, 860, 40)]),
    ("instrument", "instrument_seams", "brass", [("part", "Seams", quilt, TOP, BUS[0], 430, 330)]),
    ("instrument", "telescope_baffle", "satin_black", [ring("Baffle", TOP - 420, TOP, 236, 250, 2), ring("Lip", TOP - 420, TOP - 400, 250, 262, 2), ring("Foot", TOP - 14, TOP, 250, 290, 2)]),
    ("instrument", "telescope_mirror", "polished_alloy", [turned("Mirror", [(TOP - 30, 0), (TOP, 0), (TOP, 236), (TOP - 60, 236)])]),
    ("instrument", "star_trackers", "case_black", [("lathe", "Hood", [(0, 0), (150, 0), (150, 40), (60, 52), (0, 70)], 3, (TOP - 90, 330, 330), (1, 0, 0)), ("box", "Head", (TOP + 30 - 15, 330, 330), (90, 90, 90))]),
    ("solar_wings", "wing_panels", "composite", [("box", f"Panel{i}", (PANEL_X, 640 + 44 * i, 0), (PANEL[0], 24, PANEL[1])) for i in range(3)]),
    ("solar_wings", "wing_hinges", "machined_steel", [("box", f"Hinge{i}{k}", (PANEL_X + dx, 684, 548), (70, 112, 16)) for i, dx in enumerate((-620, 620)) for k in (0,)]),
    ("solar_wings", "wing_holddowns", "dark_steel", [("pin_row", f"Post{k}", (PANEL_X - 700, 594, 420 * k), (1400, 0, 0), 2, (0, 1, 0), 46, 68) for k in (-1, 1)]),
    ("solar_wings", "wing_cells", "solar_cell", [("part", "Cells", cells, 741)]),
    ("antennas", "downlink_dish", "gelcoat_white", [("lathe", "Dish", [(0, 0), (70, 120), (150, 190), (158, 186), (80, 112), (14, 0)], 0, (4350, 0, -650), (0, 0, -1)),
                                                    ("lathe", "Stem", [(-90, 0), (6, 0), (6, 34), (-90, 34)], 2, (4350, 0, -650), (0, 0, -1))]),
    ("antennas", "antenna_feed", "brass", [("pin_row", "Feed", (4350, 0, -723), (0, 0, -1), 1, (0, 0, 1), 26, 122)]),
    ("antennas", "s_band_patches", "gelcoat_white", [("box", f"Patch{i}", (x, y, z), (dx, dy, 10)) for i, (x, y, z, dx, dy) in enumerate(PATCHES)]),
    ("equipment", "radiator_panels", "gelcoat_white", [("box", f"Radiator{i}", (x, y, z), (dx, dy, 8)) for i, (x, y, z, dx, dy) in enumerate(RADIATORS)]),
    ("equipment", "sun_sensors", "electronics", [("box", f"Sensor{i}", (x, y, z), (dx, dy, 24)) for i, (x, y, z, dx, dy) in enumerate(SENSORS)]),
    ("equipment", "attitude_thrusters", "nozzle_alloy", [("lathe", f"Thruster{i}", [(-8, 0), (40, 0), (40, 24), (18, 9), (6, 16), (-8, 16)], 1, (BUS[1] + 8, y, z), (1, 0, 0))
                                                         for i, (y, z) in enumerate(((495, 495), (-495, 495), (495, -495), (-495, -495)))]),
], {"star_trackers": ["instrument_module"], "antenna_feed": ["downlink_dish"]})
REPEATS = {"star_trackers": [0, 180], "wing_panels": [0, 180], "wing_hinges": [0, 180], "wing_holddowns": [0, 180], "wing_cells": [0, 180]}
WHOLE = "all"


@glb("../GLB/spacecraft.glb", tolerance=0.5, angle=10)
@stl("../STL/spacecraft.stl")
@step("../STEP/spacecraft.step")
def spacecraft():
    return component("spacecraft", SPEC, REPEATS)


if __name__ == "__main__":
    spacecraft()
