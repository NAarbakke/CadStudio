# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Propellant feed of Rockot's first stage. Units mm, vehicle frame.

Figure 2-1 of the user's guide draws a funnel under the common bulkhead and a line with rings that runs on the axis through the fuel tank. The
guide also names hot-gas pressurisation of the tanks. The distributor under the aft bulkhead, the four branches to each propellant's pumps and the
heat exchanger of the RD-0234 are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "rockot_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from rockot_frame import LENGTH, component, fit, ring, steps, turned
from engine_rd0233 import CASING, MOUNT, YP
from lib.shapes import tube
from stage1_tanks import AFT, COMMON, SPACE, T
from stage1_tanks import SPEC as TANKS

R_ENGINE = 808.0                                # circle of the four engines, which stand on the body axes
R_PUMP = R_ENGINE + YP
INLET, FUEL_IN = LENGTH - 1480, LENGTH - 1315   # stations of the pumps' inlets
FUEL_OUT = (600.0, 360.0)                       # fuel outlets in the aft bulkhead
R_LINE = 66.0
RINGS = steps(20700, 27120, 153)
FUNNEL = [(COMMON.apex + T - 40, 0), (COMMON.apex + T - 40, 210), (20330, 206), (20440, 120), (20540, 80), (20600, R_LINE + 12), (20600, 0)]
SPEC = fit([
    ("oxidizer_feed", "sump_funnel", "polished_steel", [turned("Funnel", FUNNEL, 0)]),
    ("oxidizer_feed", "oxidizer_line", "polished_steel", [ring("Line", 20600, AFT.x(R_LINE) - 0.1, R_LINE - 12, R_LINE)]),
    ("oxidizer_feed", "oxidizer_line_rings", "machined_steel", [("part", "Rings", lambda: [tube(x - 20, x + 20, R_LINE, R_LINE + 24) for x in RINGS])]),
    ("oxidizer_feed", "distributor", "cast_alloy", [turned("Distributor", [(27301, 0), (27301, 120), (27336, 120), (27376, 156), (27506, 156), (27546, 104), (27546, 0)], 8)]),
    ("oxidizer_feed", "oxidizer_branches", "polished_steel", [("sweep", "Branch", [(27440, 130, 0), (27440, R_PUMP, 0), (INLET, R_PUMP, 0)], 104, 120)]),
    ("oxidizer_feed", "branch_bellows", "machined_steel", [("lathe", "Bellows", [(27560, 52), (27560, 64), *[(27568 + 8 * i, 58 + 10 * (i % 2)) for i in range(9)], (27640, 64), (27640, 78), (INLET - 2, 78), (INLET - 2, 52)], 0, (0, R_PUMP, 0), (1, 0, 0))]),
    ("fuel_feed", "fuel_branches", "machined_steel", [("sweep", "Branch", [(27100, *FUEL_OUT), (FUEL_IN - 10, *FUEL_OUT), (FUEL_IN, R_PUMP, 66)], 88, 110), ("cut_lathe", "Pump", [(LENGTH + x, r) for x, r in CASING], 4, (0, R_PUMP, 0), (1, 0, 0))]),
    ("fuel_feed", "outlet_flanges", "machined_steel", [("lathe", "Flange", [(27110, 0), (27110, 76), (27178, 76), (27178, 0)], 4, (0, *FUEL_OUT), (1, 0, 0))]),
    ("pressurisation", "heat_exchanger", "hot_alloy", [("lathe", "Drum", [(LENGTH + MOUNT, 0), (LENGTH + MOUNT, 40), (27880, 56), (28060, 56), (28090, 30), (28090, 0)], 5, (0, -1000, 200), (1, 0, 0))]),
    ("pressurisation", "pressurisation_line", "copper", [("sweep", "Line", [(27970, -1000, 240), (27970, -1000, 320), (26820, -1000, 320)], 26, 40)]),
], {"sump_funnel": ["common_bulkhead", "oxidizer_space"], "distributor": ["aft_bulkhead"], "oxidizer_branches": ["distributor"], "branch_bellows": ["oxidizer_branches"], "fuel_branches": ["aft_bulkhead", "fuel_space"],
    "outlet_flanges": ["aft_bulkhead", "fuel_space", "fuel_branches"], "pressurisation_line": ["heat_exchanger", "aft_bulkhead", "fuel_space"]}, TANKS, SPACE)
FOUR = (4, 0)
REPEATS = {"oxidizer_branches": FOUR, "branch_bellows": FOUR, "fuel_branches": FOUR, "outlet_flanges": FOUR}
WHOLE = {label for _, label, _, _ in SPEC}
PREFIX = "s1_"


@glb("../GLB/stage1_feed.glb", tolerance=0.5, angle=10)
@stl("../STL/stage1_feed.stl")
@step("../STEP/stage1_feed.step")
def stage1_feed():
    return component("feed_system", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    stage1_feed()
