# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Main engine of the Sarmat's second stage, sunk into the oxidizer tank. Units mm, missile frame.

The state animation shows one main engine and four small ones round it; the sources name only the maker, KBKhA. No picture of the engine is known, so everything here
is assumed: a chamber on the axis with the turbopump in front of it, the pipes, valves and mounts such an engine needs, and a nozzle that reaches into the hollow
in the first stage's front bulkhead. The shapes are for display; nothing in them is performance or design data.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_x_29_sarmat")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from sarmat_frame import AXIS, at, bell, closed, component, fit, ring, turned
from lib.shapes import flange_bolts
from stage2_tanks import POCKET, R_POCKET, T
from stage2_tanks import SPEC as TANKS

HEAD, SKIRT, EXIT = 8420.0, 9250.0, 10400.0
CONTOUR = [(HEAD, 132), (8580, 132), (8650, 92), (8690, 68), (8730, 92), (8830, 194), (9000, 312), (SKIRT, 425)]
EXTENSION = [(SKIRT, 425), (9550, 520), (9950, 598), (EXIT, 640)]
A_OX, A_COOLING, A_LINE, A_GAS, A_START = 0.0, 60.0, 300.0, 240.0, 120.0     # angles about X; the struts stand between them
SPEC = fit([
    ("chamber", "chamber_and_nozzle", "nozzle_alloy", [("part", "Chamber", bell, CONTOUR, 13), ring("SkirtFlange", SKIRT - 18, SKIRT, 436, 460, 1)]),
    ("chamber", "nozzle_extension", "hot_alloy", [("part", "Extension", bell, EXTENSION, 6), ring("Flange", SKIRT, SKIRT + 18, 431.5, 460, 1)]),
    ("chamber", "skirt_bolts", "fastener", [("hex_circle", "Bolts", (SKIRT - 23, 0, 0), (1, 0, 0), 452, 12, 10, 48)]),
    ("chamber", "nozzle_bands", "nozzle_alloy", [ring("Exit", EXIT - 18, EXIT, 645, 660, 2), *[ring(f"Band{i}", x, x + 18, r - 14, r + 18, 2) for i, (x, r) in enumerate(((9520, 520), (9780, 576), (10080, 620)))]]),
    ("chamber", "cooling_manifold", "machined_steel", [("torus", "Manifold", SKIRT - 60, 446, 30)]),
    ("chamber", "throat_collar", "machined_steel", [turned("Collar", [(8610, 118), (8610, 156), (8770, 156), (8770, 134), (8720, 96), (8660, 96)], 4)]),
    ("chamber", "injector_head", "machined_steel", [turned("Head", [(8238, 0), (8238, 82), (8300, 132), (8384, 150), (8384, 184), (HEAD, 184), (HEAD, 0)], 4)]),
    ("chamber", "head_bolts", "fastener", flange_bolts("Head", *AXIS, 168, 9, 28, [(8384, -1)])),
    ("turbopump", "fuel_pump", "cast_alloy", [turned("Pump", [(7800, 0), (7800, 92), (7826, 106), (7842, 176), (7862, 204), (7920, 204), (7940, 164), (7966, 118), (7966, 0)], 6)]),
    ("turbopump", "oxidizer_pump", "cast_alloy", [turned("Pump", [(7966, 0), (7966, 118), (7984, 164), (8002, 192), (8060, 192), (8080, 152), (8080, 0)], 6)]),
    ("turbopump", "turbine", "hot_alloy", [turned("Turbine", [(8080, 0), (8080, 152), (8094, 204), (8158, 204), (8200, 118), (8238, 82), (8238, 0)], 5)]),
    ("turbopump", "pump_bolts", "fastener", [("hex_circle", "Bolts", (7832, 0, 0), (1, 0, 0), 142, 17, 14, 16)]),
    ("turbopump", "gas_generator", "hot_alloy", [("lathe", "Unit", [(150, 0), (150, 72), (244, 72), (244, 104), (274, 104), (274, 82), (300, 82), (300, 126), (332, 126), (332, 88), (388, 88), (416, 54), (416, 0)], 5,
                                                  (8120, 0, 0), (0, *at(1, A_GAS)))]),
    ("turbopump", "gas_generator_bolts", "fastener", [("hex_circle", "Bolts", (8120, *at(338, A_GAS)), (0, *at(1, A_GAS)), 109, 16, 12, 12)]),
    ("turbopump", "starter", "brass", [("lathe", "Cartridge", [(150, 0), (150, 46), (290, 46), (306, 30), (306, 0)], 4, (8126, 0, 0), (0, *at(1, A_START)))]),
    ("feed", "fuel_inlet", "polished_steel", [turned("Inlet", [(POCKET.apex + T, 56), (POCKET.apex + T, 100), (7714, 100), (7714, 70), *[(7720 + 8 * i, 70 + 14 * (i % 2)) for i in range(9)], (7788, 70), (7788, 92), (7800, 92), (7800, 56)])]),
    ("feed", "oxidizer_inlets", "polished_steel", [("sweep", "Line", [(8500, 1300, 0), (8840, 1300, 0), (8840, 430, 0), (8031, 430, 0), (8031, 170, 0)], 110, 110)]),
    ("feed", "oxidizer_inlet_flanges", "machined_steel", [("axial_pins", "Flange", 8690, 1300, 160, 22, 1), ("cut_axial_pins", "Bore", 8690, 1300, 110, 40, 1)]),
    ("feed", "cooling_line", "machined_steel", [("sweep", "Line", [(x, *at(r, A_COOLING)) for x, r in ((7891, 180), (7891, 340), (8420, 340), (8760, 570), (SKIRT - 60, 570), (SKIRT - 60, 446))], 56, 55)]),
    ("feed", "main_valve", "brass", [("axial_pins", "Valve", 8240, 340, 116, 130, 1, A_COOLING), ("pins", "Actuator", 8240, 340, 470, 66, 1, A_COOLING)]),
    ("feed", "generator_line", "copper", [("sweep", "Line", [(8031, *at(180, A_LINE)), (8031, *at(390, A_LINE)), (8120, *at(410, A_LINE - 14)), (8120, *at(380, A_GAS + 8))], 30, 30)]),
    ("mount", "thrust_ring", "machined_steel", [ring("Ring", 8090, 8190, 700, 832, 3)]),
    ("mount", "mounting_struts", "machined_steel", [("pipe", f"Strut{s}", [(8176, 726, 40 * s), (8342, 138, 60 * s)], 40) for s in (1, -1)]),
], {"nozzle_bands": ["nozzle_extension"], "throat_collar": ["chamber_and_nozzle"], "fuel_inlet": ["engine_recess"], "pump_bolts": ["fuel_pump"], "cooling_manifold": ["chamber_and_nozzle"],
    "thrust_ring": ["engine_recess", "aft_bulkhead", "oxidizer_volume"], "mounting_struts": ["injector_head", "head_bolts", "thrust_ring"], "gas_generator": ["turbine", "oxidizer_pump"], "starter": ["turbine", "oxidizer_pump"],
    "oxidizer_inlets": ["oxidizer_pump", "aft_bulkhead", "oxidizer_volume"], "cooling_line": ["fuel_pump", "cooling_manifold", "skirt_bolts"], "main_valve": ["cooling_line"], "generator_line": ["oxidizer_pump", "gas_generator", "gas_generator_bolts"]}, TANKS)
REPEATS = {"oxidizer_inlets": (2, A_OX), "oxidizer_inlet_flanges": (2, A_OX), "mounting_struts": (6, 30)}
WHOLE = "all"
PREFIX = "main_"


@glb("../GLB/stage2_main_engine.glb", tolerance=0.4, angle=9)
@stl("../STL/stage2_main_engine.stl")
@step("../STEP/stage2_main_engine.step")
def stage2_main_engine():
    return component("main_engine", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    stage2_main_engine()
