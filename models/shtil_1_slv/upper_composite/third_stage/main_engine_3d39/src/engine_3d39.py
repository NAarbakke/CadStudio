# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""3D39 main engine of the Shtil-1's third stage: one fixed chamber, closed cycle, N2O4/UDMH. Units mm, vehicle frame.

It hangs from the tank's aft bulkhead in the second stage's conical recess and drops off after burnout, with valves that shut its lines (Russian Wikipedia
on the R-29RM). The colour cutaway gives the exit, the bell and its flange; a photograph of the open third stage shows the dark bell with
bands near the exit and the crowded pipework above it. Turbopump, preburner and the run of the pipes are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "shtil_1_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from shtil_frame import AXIS, at, bell, component, fit, line, manifold, ring, turned
from lib.shapes import flange_bolts
from stage3_tanks import CONE, aft_face, ahead

SUMP, HEAD, FLANGE, EXIT = CONE[1][0] + 14, 3690.0, 4103.0, 4625.0
CONTOUR = [(HEAD, 88), (3790, 88), (3838, 62), (3866, 41), (3892, 58), (3950, 124), (4020, 196), (FLANGE, 262)]
EXTENSION = [(FLANGE, 262), (4240, 304), (4430, 345), (EXIT, 368)]
A_PUMP, R_PUMP = 90.0, 215.0
PY, PZ = at(R_PUMP, A_PUMP)


def pump(points, c=3.0):
    return (points, c, (0, PY, PZ), (1, 0, 0))


SPEC = fit([
    ("chamber", "chamber_and_nozzle", "nozzle_alloy", [("part", "Chamber", bell, CONTOUR, 8), ring("SkirtFlange", FLANGE - 12, FLANGE, 268, 290, 1)]),
    ("chamber", "nozzle_extension", "nozzle_oxide", [("part", "Extension", bell, EXTENSION, 4), ring("Flange", FLANGE, FLANGE + 12, 264, 290, 1)]),
    ("chamber", "nozzle_bands", "dark_steel", [ring("Exit", EXIT - 12, EXIT, 369, 382, 2), *[ring(f"Band{i}", x - 5, x + 5, r, r + 14, 1) for i, (x, r) in enumerate(((4300, 316), (4410, 340), (4500, 354)))]]),
    ("chamber", "flange_bolts", "fastener", flange_bolts("Skirt", *AXIS, 281, 6, 36, [(FLANGE - 12, -1)])),
    ("chamber", "cooling_manifold", "machined_steel", [("part", "Manifold", manifold, CONTOUR, 8, 4060, 18)]),
    ("chamber", "throat_collar", "machined_steel", [turned("Collar", [(3820, 80), (3820, 104), (3910, 104), (3910, 86), (3880, 60), (3850, 60)], 3)]),
    ("chamber", "gas_dome", "hot_alloy", [turned("Dome", [(3606, 0), (3606, 60), (3626, 98), (3650, 110), (3672, 112), (3672, 138), (HEAD, 138), (HEAD, 0)], 3)]),
    ("chamber", "head_bolts", "fastener", flange_bolts("Head", *AXIS, 126, 6, 24, [(3672, -1)], 7.5)),
    ("turbopump", "oxidizer_pump", "cast_alloy", [("lathe", "Pump", *pump([(3480, 0), (3480, 44), (3492, 62), (3502, 78), (3528, 78), (3540, 60), (3540, 0)]))]),
    ("turbopump", "fuel_pump", "cast_alloy", [("lathe", "Pump", *pump([(3540, 0), (3540, 60), (3552, 74), (3588, 74), (3600, 58), (3600, 0)]))]),
    ("turbopump", "turbine", "hot_alloy", [("lathe", "Turbine", *pump([(3600, 0), (3600, 58), (3612, 78), (3678, 78), (3692, 50), (3692, 0)]))]),
    ("turbopump", "turbine_duct", "hot_alloy", [("pins", "Duct", 3645, 70, 160, 78, 1, A_PUMP)]),
    ("turbopump", "preburner", "hot_alloy", [("lathe", "Preburner", *pump([(3692, 0), (3692, 40), (3712, 40), (3712, 52), (3724, 52), (3724, 40), (3776, 40), (3798, 22), (3798, 0)]))]),
    ("feed", "oxidizer_inlet", "polished_steel", [("sweep", "Inlet", line((SUMP, 0, 0), (3320, 0, 0), (3400, R_PUMP, A_PUMP), (3480, R_PUMP, A_PUMP)), 76, 52)]),
    ("feed", "oxidizer_cutoff_valve", "brass", [ring("Valve", SUMP, 3296, 38, 64, 4), ("pins", "Actuator", 3272, 60, 112, 34, 1, 270)]),
    ("feed", "fuel_inlet", "polished_steel", [("sweep", "Line", line((3180, 150, 270), (3568, 150, 270), (3568, 160, 90)), 54, 60), ("cut_part", "Bulkhead", ahead)]),
    ("feed", "fuel_cutoff_valve", "brass", [("axial_pins", "Valve", 3390, 150, 88, 64, 1, 270), ("box", "Actuator", (3390, *at(212, 270)), (44, 44, 44))]),
    ("feed", "fuel_outlet_flange", "machined_steel", [("axial_pins", "Flange", aft_face(150) + 14, 150, 76, 44, 1, 270), ("cut_part", "Bulkhead", ahead)]),
    ("feed", "cooling_line", "machined_steel", [("sweep", "Line", line((3570, 270, 90), (3570, 345, 90), (4060, 345, 90), (4060, 254, 90)), 34, 30)]),
    ("feed", "main_fuel_valve", "brass", [("axial_pins", "Valve", 3830, 345, 70, 84, 1, 90), ("pins", "Actuator", 3830, 378, 432, 40, 1, 90)]),
    ("feed", "preburner_line", "copper", [("sweep", "Line", [(3515, 70, PZ), (3515, 122, PZ), (3750, 122, PZ), (3750, 36, PZ)], 20, 20)]),
    ("feed", "start_bottle", "polished_alloy", [("lathe", "Bottle", [(3400, 0), (3400, 14), (3416, 40), (3440, 54), (3490, 54), (3514, 40), (3530, 14), (3530, 0)], 5, (0, *at(205, 215)), (1, 0, 0))]),
    ("feed", "bottle_line", "copper", [("sweep", "Line", line((3520, 205, 215), (3570, 205, 215), (3640, 100, 215)), 12, 14)]),
    ("mount", "thrust_struts", "machined_steel", [("pipe", "Strut", [(aft_face(190) - 20, 190, 0), (3684, 128, 0)], 26), ("cut_part", "Bulkhead", ahead)]),
    ("mount", "bottle_clamp", "anodised_alu", [("lathe", "Clamp", [(3455, 53), (3475, 53), (3475, 60), (3455, 60)], 1, (0, *at(205, 215)), (1, 0, 0)), ("pipe", "Stay", [(3465, *at(155, 212)), (3465, *at(120, 200))], 14)]),
    ("harness", "engine_harness", "glass_wrap", [("sweep", "Harness", line((3040, 430, 135), (3260, 430, 135), (3500, 300, 124), (3645, 268, 106)), 34, 70)]),
], {"nozzle_bands": ["nozzle_extension"], "throat_collar": ["chamber_and_nozzle"], "turbine": ["gas_dome"], "turbine_duct": ["gas_dome", "turbine", "head_bolts"], "oxidizer_cutoff_valve": ["oxidizer_inlet"],
    "fuel_inlet": ["fuel_pump"], "fuel_cutoff_valve": ["fuel_inlet"], "fuel_outlet_flange": ["fuel_inlet"], "cooling_line": ["fuel_pump", "cooling_manifold"], "main_fuel_valve": ["cooling_line"],
    "preburner_line": ["oxidizer_pump", "preburner"], "bottle_line": ["start_bottle", "gas_dome"], "thrust_struts": ["gas_dome", "head_bolts"], "bottle_clamp": ["start_bottle"],
    "engine_harness": ["turbine", "fuel_pump", "oxidizer_pump"]})
REPEATS = {"thrust_struts": [15, 165, 195, 345]}
WHOLE = "all"
PREFIX = "3d39_"


@glb("../GLB/engine_3d39.glb", tolerance=0.3, angle=8)
@stl("../STL/engine_3d39.stl")
@step("../STEP/engine_3d39.step")
def engine_3d39():
    return component("main_engine_3d39", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    engine_3d39()
