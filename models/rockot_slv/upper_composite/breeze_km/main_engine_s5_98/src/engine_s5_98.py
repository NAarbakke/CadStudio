# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""S5.98 main engine of the Breeze-KM: 20 kN, N2O4/UDMH, pump fed, gimballed. Units mm, vehicle frame.

It stands on the vehicle axis inside the recess of the lower tank. The exit, 250 in radius at x = 9,262, is drawn in Figure 2-2 of the
user's guide between the verniers. Encyclopedias quote 1,150 by 948 for the engine; the recess under the common bulkhead leaves about 930 of length, so
the quoted size is taken as an envelope with its pipework and not followed. Everything inside the outline is a typical
pump-fed layout and not a copy of the real unit.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "rockot_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from rockot_frame import at, bell, component, fit, ring, turned
from breeze_tanks import T, X_TOP, recess, recess_in

HEAD, EXIT = 8470.0, 9262.0
SKIRT = 8930.0                                  # cooled nozzle | radiation-cooled extension
CONTOUR = [(HEAD, 45), (8548, 45), (8590, 26), (8608, 18.5), (8626, 26), (8680, 66), (8760, 116), (SKIRT, 184)]
EXTENSION = [(SKIRT, 184), (9040, 213), (9150, 235), (EXIT, 250)]
PUMP_R, PUMP_A = 158.0, 45.0                    # turbopump axis: radius and angle about X
PY, PZ = at(PUMP_R, PUMP_A)
GY, GZ = at(150.0, 225.0)                       # gas generator


def pump(points, c=2.0):
    return (points, c, (0, PY, PZ), (1, 0, 0))


SPEC = fit([
    ("chamber", "chamber_and_nozzle", "nozzle_alloy", [("part", "Chamber", bell, CONTOUR, 7), ring("HeadFlange", HEAD, HEAD + 12, 52, 70, 1), ring("SkirtFlange", SKIRT - 10, SKIRT, 190, 204, 1)]),
    ("chamber", "nozzle_extension", "hot_alloy", [("part", "Extension", bell, EXTENSION, 3), ring("Flange", SKIRT, SKIRT + 10, 187, 204, 1), ring("ExitBead", EXIT - 8, EXIT, 252, 258, 1)]),
    ("chamber", "cooling_manifold", "machined_steel", [("torus", "Manifold", SKIRT - 34, 199, 14)]),
    ("chamber", "injector_head", "machined_steel", [turned("Head", [(HEAD - 76, 0), (HEAD - 76, 30), (HEAD - 58, 52), (HEAD - 12, 60), (HEAD - 12, 70), (HEAD, 70), (HEAD, 0)], 3)]),
    ("chamber", "head_bolts", "fastener", [("hex_circle", "Bolts", (HEAD - 16, 0, 0), (1, 0, 0), 66.6, 6, 8, 16)]),
    ("gimbal", "gimbal_ring", "cast_alloy", [ring("Ring", HEAD - 48, HEAD - 22, 84, 100, 3)]),
    ("gimbal", "gimbal_pins", "polished_steel", [("pins", "Inner", HEAD - 35, 52, 84, 18, 2, 0), ("pins", "Outer", HEAD - 35, 100, 128, 18, 2, 90)]),
    ("gimbal", "mounting_arms", "cast_alloy", [("fins", "Arm", [(X_TOP + T, 105), (X_TOP + T, 190), (HEAD - 60, 146), (HEAD - 20, 146), (HEAD - 20, 128), (HEAD - 60, 128)], 44, 2, 90)]),
    ("gimbal", "actuators", "dark_steel", [("pipe", "Body", [(8560, *at(300, a)), (8650, *at(244, a))], 46) for a in (0, 270)]
     + [("pipe", "Rod", [(8650, *at(244, a)), (8790, *at(165, a))], 22) for a in (0, 270)]),
    ("gimbal", "actuator_lugs", "machined_steel", [("box", f"Lug{a}", (8800, *at(166, a)), (40, 40, 40), (a, 0, 0)) for a in (0, 270)]
     + [("box", f"Wall{a}", (8552, *at(recess(8552) - T - 10, a)), (60, 44, 60), (a, 0, 0)) for a in (0, 270)]
     + [("cut_lathe", "Recess", [(8400, recess_in(8400)), (8700, recess_in(8700)), (8700, 500), (8400, 500)], 0)]),
    ("turbopump", "pump_casing", "cast_alloy", [("lathe", "Casing", *pump([(8420, 0), (8420, 26), (8448, 44), (8500, 44), (8512, 34), (8560, 34), (8572, 46), (8628, 46), (8640, 30), (8640, 0)]))]),
    ("turbopump", "turbine", "hot_alloy", [("lathe", "Turbine", *pump([(8640, 0), (8640, 54), (8686, 54), (8700, 38), (8700, 0)]))]),
    ("turbopump", "pump_volutes", "cast_alloy", [("lathe", f"Volute{i}", *pump([(x - 16, r), (x + 16, r), (x + 16, 62), (x - 16, 62)], 6)) for i, (x, r) in enumerate(((8474, 44), (8600, 46)))]),
    ("turbopump", "exhaust_duct", "hot_alloy", [("sweep", "Duct", [(8700, PY, PZ), (8760, PY, PZ), (8900, *at(275, PUMP_A)), (9160, *at(330, PUMP_A))], 44, 70)]),
    ("turbopump", "gas_generator", "hot_alloy", [("lathe", "Generator", [(8430, 0), (8430, 22), (8450, 36), (8540, 36), (8566, 16), (8566, 0)], 5, (0, GY, GZ), (1, 0, 0))]),
    ("lines", "oxidizer_line", "polished_steel", [("sweep", "Line", [(8474, *at(218, PUMP_A)), (8474, *at(238, 80)), (8400, *at(200, 120)), (8400, *at(40, 135))], 24, 40)]),
    ("lines", "fuel_line", "machined_steel", [("sweep", "Line", [(8600, *at(218, PUMP_A)), (8640, *at(262, 20)), (8896, *at(262, 8)), (8896, *at(210, 8))], 22, 40)]),
    ("lines", "generator_lines", "copper", [("sweep", "Oxidizer", [(8436, GY, GZ), (8395, GY, GZ), (8395, *at(215, 250)), (8395, *at(215, 300)), (8395, *at(215, 345)), (8424, *at(170, 20)), (8424, PY + 8, PZ - 24)], 12, 24)]),
    ("lines", "valves", "brass", [("box", "OxidizerValve", (8400, *at(136, 126)), (48, 48, 48)), ("box", "FuelValve", (8770, *at(262, 14)), (60, 44, 44))]),
    ("lines", "recess_screws", "fastener", [("pin_circle", "Screws", (X_TOP + T + 3, 0, 0), (1, 0, 0), 235, 12, 6, 24)]),
], {"gimbal_pins": ["injector_head", "gimbal_ring"], "actuator_lugs": ["actuators", "chamber_and_nozzle"], "oxidizer_line": ["pump_volutes", "injector_head"],
    "fuel_line": ["pump_volutes", "cooling_manifold"], "generator_lines": ["gas_generator", "pump_casing"], "valves": ["oxidizer_line", "fuel_line"]})
REPEATS = {}
WHOLE = {part[1] for part in SPEC} - {"recess_screws"}    # those go with the wall they sit in
PREFIX = "s5_98_"


@glb("../GLB/engine_s5_98.glb", tolerance=0.2, angle=8)
@stl("../STL/engine_s5_98.stl")
@step("../STEP/engine_s5_98.step")
def engine_s5_98():
    return component("main_engine_s5_98", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    engine_s5_98()
