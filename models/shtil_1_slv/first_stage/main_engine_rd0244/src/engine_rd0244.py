# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""RD-0244, the main block of the Shtil-1's first-stage engine RD-0243 (3D37): one fixed chamber, N2O4/UDMH. Units mm, vehicle frame.

Stated: it is fixed to the fuel tank's lower bulkhead and stands in the fuel (Russian Wikipedia on the R-29RM; Astronautix on the RD-0243). The colour cutaway gives head,
throat, exit and the place of the turbopump. The shape of the units, the lines and the struts are assumed; only outsides are modelled.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "shtil_1_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from lib.shapes import flange_bolts
from shtil_frame import AXIS, at, bell, component, fit, line, manifold, ring, turned
from stage1_feed import A_MAIN, R_MAIN, X_MAIN
from stage1_tanks import CONE, T_AFT

HEAD, FLANGE, EXIT = 13480.0, CONE[1][0] + T_AFT, 14690.0
CONTOUR = [(HEAD, 152), (13590, 152), (13645, 118), (13700, 75), (13745, 108), (13820, 178), (13950, 254), (14100, 320), (FLANGE + 14, 386)]
EXTENSION = [(FLANGE + 14, 386), (14450, 424), (14580, 456), (EXIT, 480)]
Z = R_MAIN                                      # the turbopump's axis lies at y = 0, z = Z (axis I)


def pump(points, c=4.0):
    return (points, c, (0, 0, Z), (1, 0, 0))


SPEC = fit([
    ("chamber", "chamber_and_nozzle", "nozzle_alloy", [("part", "Chamber", bell, CONTOUR, 10), turned("Flange", [(FLANGE, 398), (FLANGE, 474), (FLANGE + 14, 474), (FLANGE + 14, 390)])]),
    ("chamber", "nozzle_extension", "hot_alloy", [("part", "Extension", bell, EXTENSION, 6), ring("Flange", FLANGE + 14, FLANGE + 26, 390, 430, 1)]),
    ("chamber", "nozzle_bands", "dark_steel", [ring("Exit", EXIT - 16, EXIT, 482, 502, 2), *[ring(f"Band{i}", x - 7, x + 7, r, r + 20, 1) for i, (x, r) in enumerate(((14410, 416), (14490, 438), (14575, 459)))]]),
    ("chamber", "tank_bolts", "fastener", flange_bolts("Tank", *AXIS, 452, 12, 48, [(FLANGE + 14, 1)])),
    ("chamber", "extension_bolts", "fastener", flange_bolts("Extension", *AXIS, 416, 8, 48, [(FLANGE + 26, 1)], 3.75)),
    ("chamber", "gas_dome", "hot_alloy", [turned("Dome", [(13306, 0), (13306, 86), (13336, 146), (13380, 172), (13440, 176), (13440, 212), (HEAD, 212), (HEAD, 0)], 4)]),
    ("chamber", "head_bolts", "fastener", flange_bolts("Head", *AXIS, 196, 10, 32, [(13440, -1)], 5.625)),
    ("chamber", "cooling_manifold", "machined_steel", [("part", "Manifold", manifold, CONTOUR, 10, 14200, 24)]),
    ("chamber", "throat_collar", "machined_steel", [turned("Collar", [(13664, 100), (13664, 128), (13736, 128), (13736, 110), (13700, 80)], 2)]),
    ("turbopump", "oxidizer_pump", "cast_alloy", [("lathe", "Pump", *pump([(X_MAIN, 0), (X_MAIN, 116), (13062, 116), (13082, 142), (13150, 142), (13170, 100), (13180, 100), (13180, 0)]))]),
    ("turbopump", "fuel_pump", "cast_alloy", [("lathe", "Pump", *pump([(13180, 0), (13180, 100), (13196, 118), (13254, 118), (13270, 96), (13270, 0)]))]),
    ("turbopump", "turbine", "hot_alloy", [("lathe", "Turbine", *pump([(13270, 0), (13270, 96), (13284, 116), (13366, 116), (13382, 80), (13382, 0)]))]),
    ("turbopump", "preburner", "hot_alloy", [("lathe", "Preburner", *pump([(13382, 0), (13382, 68), (13408, 68), (13408, 84), (13424, 84), (13424, 68), (13520, 68), (13556, 40), (13556, 0)]))]),
    ("turbopump", "pump_bolts", "fastener", flange_bolts("Preburner", (0, 0, Z), (1, 0, 0), 77, 6, 20, [(13424, 1)])),
    ("turbopump", "turbine_duct", "hot_alloy", [("pins", "Duct", 13338, 100, 220, 92, 1, A_MAIN)]),
    ("turbopump", "fuel_intake", "machined_steel", [("lathe", f"Intake{s}", [(80, 0), (80, 42), (150, 42), (176, 72), (182, 72), (182, 60), (156, 30), (126, 30), (126, 0)], 0, (13225, 0, Z), (0, s, 0)) for s in (1, -1)]),
    ("turbopump", "intake_strainers", "tube_bundle", [("lathe", f"Screen{s}", [(182, 0), (182, 72), (192, 72), (210, 46), (216, 0)], 0, (13225, 0, Z), (0, s, 0)) for s in (1, -1)]),
    ("lines", "main_fuel_line", "polished_steel", [("sweep", "Line", line((13225, 390, A_MAIN), (13225, 490, A_MAIN), (14200, 490, A_MAIN), (14200, 384, A_MAIN)), 84, 70)]),
    ("lines", "main_fuel_valve", "brass", [("axial_pins", "Valve", 13700, 490, 140, 150, 1, A_MAIN), ("pins", "Actuator", 13700, 550, 640, 70, 1, A_MAIN)]),
    ("lines", "preburner_lines", "copper", [("sweep", "Oxidizer", [(13116, -84, Z + 84), (13116, -134, Z + 150), (13470, -134, Z + 150), (13470, -34, Z + 40)], 36, 32), ("sweep", "Fuel", [(13225, 60, Z + 90), (13225, 130, Z + 150), (13500, 130, Z + 150), (13500, 40, Z + 40)], 26, 30)]),
    ("lines", "start_bottle", "polished_alloy", [("lathe", "Bottle", [(13240, 0), (13240, 16), (13262, 60), (13310, 88), (13470, 88), (13518, 60), (13540, 16), (13540, 0)], 8, (0, *at(360, 200)), (1, 0, 0))]),
    ("lines", "bottle_line", "copper", [("sweep", "Line", [(13530, *at(360, 200)), (13600, *at(360, 200)), (13600, *at(360, 150)), (13600, -60, Z), (13545, 0, Z)], 16, 26)]),
    ("mount", "thrust_struts", "machined_steel", [("pipe", "Strut", [(13462, 205, 0), (CONE[1][0] - 12, 540, 0)], 38), ("axial_pins", "Foot", CONE[1][0] - 10, 540, 90, 20, 1)]),
    ("mount", "bottle_stays", "anodised_alu", [("pipe", f"Stay{i}", [(x, *at(300, 200)), (x, *at(150, 200))], 26) for i, x in enumerate((13400, 13458))]),
], {"nozzle_bands": ["nozzle_extension"], "throat_collar": ["chamber_and_nozzle"], "turbine_duct": ["gas_dome", "turbine", "head_bolts"], "fuel_intake": ["fuel_pump"], "main_fuel_line": ["fuel_pump", "cooling_manifold"],
    "main_fuel_valve": ["main_fuel_line"], "preburner_lines": ["oxidizer_pump", "fuel_pump", "preburner", "pump_bolts"], "bottle_line": ["start_bottle", "preburner"], "thrust_struts": ["gas_dome", "head_bolts", "chamber_and_nozzle"], "bottle_stays": ["start_bottle", "gas_dome", "head_bolts"]})
REPEATS = {"thrust_struts": (6, 0)}
WHOLE = "all"
PREFIX = "rd0244_"


@glb("../GLB/engine_rd0244.glb", tolerance=0.4, angle=9)
@stl("../STL/engine_rd0244.stl")
@step("../STEP/engine_rd0244.step")
def engine_rd0244():
    return component("main_engine_rd0244", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    engine_rd0244()
