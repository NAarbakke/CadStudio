# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""RD-0235 main engine of Rockot's second stage: fixed, closed cycle, N2O4/UDMH. Units mm, vehicle frame.

Figure 2-1 of the user's guide draws it on the vehicle axis: a pump block 350 across in the recess of the aft bulkhead, a flanged unit at its left side,
struts to the bulkhead's ring and a nozzle that ends 960 across at x = 13,697. The parts between those outlines follow the usual order of
such an engine and are not taken from a drawing of it.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "rockot_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from rockot_frame import AXIS, at, bell, component, fit, ring, turned
from lib.shapes import flange_bolts
from stage2_tanks import APEX, SPACE, T
from stage2_tanks import SPEC as TANKS

HEAD, SKIRT, EXIT = 12700.0, 13290.0, 13697.0
CONTOUR = [(HEAD, 96), (12850, 96), (12908, 66), (12940, 48), (12972, 66), (13040, 138), (13150, 232), (SKIRT, 319)]
EXTENSION = [(SKIRT, 319), (13420, 383), (13560, 438), (EXIT, 480)]
SIDE = 270.0                                    # the flanged unit stands towards axis III, left in the drawing
A_COOLING = 120.0                               # half way between two pairs of struts
COOLING = [(x, *at(r, A_COOLING)) for x, r in ((12437, 140), (12437, 280), (12760, 280), (13020, 430), (SKIRT - 44, 430), (SKIRT - 44, 342))]
SPEC = fit([
    ("chamber", "chamber_and_nozzle", "nozzle_alloy", [("part", "Chamber", bell, CONTOUR, 11), ring("SkirtFlange", SKIRT - 14, SKIRT, 328, 348, 1)]),
    ("chamber", "nozzle_extension", "hot_alloy", [("part", "Extension", bell, EXTENSION, 5), ring("Flange", SKIRT, SKIRT + 14, 325, 348, 1)]),
    ("chamber", "nozzle_bands", "nozzle_alloy", [ring("ExitBand", EXIT - 14, EXIT, 484, 496, 2), ring("Band1", 13420, 13434, 386, 400, 2), ring("Band2", 13553, 13567, 440, 454, 2)]),
    ("chamber", "cooling_manifold", "machined_steel", [("torus", "Manifold", SKIRT - 44, 342, 24)]),
    ("chamber", "throat_collar", "machined_steel", [turned("Collar", [(12880, 88), (12880, 118), (12990, 118), (12990, 98), (12960, 70), (12920, 70)], 3)]),
    ("chamber", "injector_head", "machined_steel", [turned("Head", [(12612, 0), (12612, 70), (12640, 104), (12676, 118), (12676, 143), (HEAD, 143), (HEAD, 0)], 4)]),
    ("chamber", "head_bolts", "fastener", flange_bolts("Head", *AXIS, 131, 7, 24, [(12676, -1)])),
    ("turbopump", "oxidizer_pump", "cast_alloy", [turned("Pump", [(12232, 0), (12232, 78), (12258, 90), (12270, 150), (12290, 175), (12340, 175), (12358, 140), (12380, 100), (12380, 0)], 5)]),
    ("turbopump", "fuel_pump", "cast_alloy", [turned("Pump", [(12380, 0), (12380, 100), (12396, 138), (12412, 160), (12462, 160), (12478, 130), (12478, 0)], 5)]),
    ("turbopump", "turbine", "hot_alloy", [turned("Turbine", [(12478, 0), (12478, 130), (12490, 172), (12545, 172), (12580, 100), (12612, 70), (12612, 0)], 4)]),
    ("turbopump", "pump_bolts", "fastener", [("hex_circle", "Bolts", (12264, 0, 0), (1, 0, 0), 120, 15, 12, 16)]),
    ("turbopump", "gas_generator", "hot_alloy", [("lathe", "Unit", [(150, 0), (150, 62), (196, 62), (196, 88), (222, 88), (222, 70), (244, 70), (244, 106), (270, 106), (270, 74), (318, 74), (340, 46), (340, 0)], 4,
                                                  (12430, 0, 0), (0, *at(1, SIDE)))]),
    ("turbopump", "gas_generator_bolts", "fastener", [("hex_circle", "Bolts", (12430, *at(275, SIDE)), (0, *at(1, SIDE)), 92, 14, 10, 12)]),
    ("turbopump", "starter", "brass", [("lathe", "Cartridge", [(140, 0), (140, 40), (250, 40), (262, 28), (262, 0)], 4, (12515, 0, 0), (0, *at(1, 90)))]),
    ("feed", "oxidizer_inlet", "polished_steel", [turned("Inlet", [(APEX + T, 50), (APEX + T, 86), (12104, 86), (12104, 62), *[(12112 + 9 * i, 62 + 12 * (i % 2)) for i in range(12)], (12219, 62), (12219, 86), (12232, 86), (12232, 50)])]),
    ("feed", "fuel_inlet", "polished_steel", [("sweep", "Line", [(12445, 700, 0), (12690, 700, 0), (12690, 255, 0), (12437, 255, 0), (12437, 140, 0)], 84, 80)]),
    ("feed", "fuel_inlet_flange", "machined_steel", [("axial_pins", "Flange", 12532, 700, 130, 20, 1), ("cut_axial_pins", "Bore", 12532, 700, 84, 40, 1)]),
    ("feed", "cooling_line", "machined_steel", [("sweep", "Line", COOLING, 46, 45)]),
    ("feed", "main_valves", "brass", [("axial_pins", "FuelValve", 12650, 280, 96, 110, 1, A_COOLING)]),
    ("feed", "generator_line", "copper", [("sweep", "Line", [(12315, *at(165, 300)), (12315, *at(325, 300)), (12430, *at(325, 292)), (12430, *at(325, 280))], 26, 30)]),
    ("mount", "mounting_struts", "machined_steel", [("pipe", f"Strut{s}", [(12606, 520, 30 * s), (12688, 122, 50 * s)], 30) for s in (1, -1)]),
    ("mount", "strut_feet", "cast_alloy", [("box", "Foot", (12628, 515, 0), (32, 40, 110))]),
], {"nozzle_bands": ["nozzle_extension"], "throat_collar": ["chamber_and_nozzle"], "oxidizer_inlet": ["engine_recess"], "pump_bolts": ["oxidizer_pump"],
    "mounting_struts": ["injector_head", "head_bolts", "thrust_ring"], "strut_feet": ["mounting_struts"], "gas_generator": ["fuel_pump", "turbine"], "starter": ["turbine"], "fuel_inlet": ["fuel_pump", "aft_bulkhead", "fuel_space"],
    "cooling_line": ["fuel_pump", "cooling_manifold"], "main_valves": ["cooling_line"], "generator_line": ["oxidizer_pump", "gas_generator"]}, TANKS, SPACE)
REPEATS = {"mounting_struts": (6, 30), "strut_feet": (6, 30)}
WHOLE = "all"
PREFIX = "rd0235_"


@glb("../GLB/engine_rd0235.glb", tolerance=0.3, angle=8)
@stl("../STL/engine_rd0235.stl")
@step("../STEP/engine_rd0235.step")
def engine_rd0235():
    return component("main_engine_rd0235", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    engine_rd0235()
