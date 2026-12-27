# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""3D38 engine of the Shtil-1's second stage: one chamber swinging in a cardan ring, closed cycle, N2O4/UDMH. Units mm, vehicle frame.

It stands on the bulkhead between the stages, its units in a round recess and its nozzle inside the first stage's oxidizer tank (Russian
Wikipedia on the R-29RM). The colour cutaway gives the recess, the head, throat, both nozzle flanges and the exit. Turbopump, preburner, cardan ring,
actuators and the run of the lines are assumed; only their outsides are modelled.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "shtil_1_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from lib.shapes import flange_bolts
from shtil_frame import AXIS, at, bell, component, fit, line, manifold, ring, turned
from stage2_feed import A_LINE, R_DOWN
from stage2_tanks import RIM, X_RIM, aft_x
from stage2_tanks import SPEC as TANKS

HEAD, FLANGE, FLANGE_2, EXIT = 7640.0, 8330.0, 8870.0, 9429.0
CONTOUR = [(HEAD, 110), (7780, 110), (7818, 84), (7850, 62), (7882, 84), (7930, 126), (8030, 192), (8180, 268), (FLANGE, 322)]
UPPER = [(FLANGE, 322), (8500, 389), (8690, 448), (FLANGE_2, 495)]
LOWER = [(FLANGE_2, 495), (9050, 545), (9240, 594), (EXIT, 636)]
X_CARDAN, A_OUT, A_IN = 7900.0, 45.0, 135.0     # cardan ring: station, angles of the outer and inner trunnions
Y_PUMP = 230.0                                  # the turbopump's axis lies this far from the engine's, on axis II
WALL = RIM - 8                                  # inside of the recess
A_ACT = (135.0, 225.0)


def pump(points, c=3.0):
    return (points, c, (0, Y_PUMP, 0), (1, 0, 0))


def beyond_wall():
    """Cuts parts back to the inside of the recess."""
    return ("cut_lathe", "Wall", [(7300, WALL), (7900, WALL), (7900, 700), (7300, 700)], 0)


SPEC = fit([
    ("chamber", "chamber_and_nozzle", "nozzle_alloy", [("part", "Chamber", bell, CONTOUR, 9), ring("Flange", FLANGE - 14, FLANGE, 326, 362, 1)]),
    ("chamber", "gas_dome", "hot_alloy", [turned("Dome", [(7560, 0), (7560, 56), (7584, 104), (7606, 126), (7626, 130), (7626, 158), (HEAD, 158), (HEAD, 0)], 3)]),
    ("chamber", "head_bolts", "fastener", flange_bolts("Head", *AXIS, 146, 8, 24, [(7626, -1)], 7.5)),
    ("chamber", "upper_extension", "nozzle_oxide", [("part", "Extension", bell, UPPER, 5), ring("Front", FLANGE, FLANGE + 14, 325, 362, 1), ring("Aft", FLANGE_2 - 12, FLANGE_2, 497, 528, 1)]),
    ("chamber", "lower_extension", "hot_alloy", [("part", "Extension", bell, LOWER, 4), ring("Front", FLANGE_2, FLANGE_2 + 12, 497, 528, 1)]),
    ("chamber", "nozzle_bands", "dark_steel", [ring("Exit", EXIT - 14, EXIT, 637, 654, 2), *[ring(f"Band{i}", x - 6, x + 6, r, r + 18, 1) for i, (x, r) in enumerate(((8520, 398), (8700, 452), (9060, 549), (9240, 595)))]]),
    ("chamber", "nozzle_cover", "vinyl_black", [turned("Cover", [(EXIT - 60, 0), (EXIT - 24, 380), (EXIT - 4, 638), (EXIT, 638), (EXIT - 20, 380), (EXIT - 56, 0)])]),
    ("chamber", "flange_bolts", "fastener", flange_bolts("Upper", *AXIS, 349, 8, 36, [(FLANGE - 14, -1)]) + flange_bolts("Lower", *AXIS, 517, 8, 48, [(FLANGE_2 - 12, -1)])),
    ("chamber", "cooling_manifold", "machined_steel", [("part", "Manifold", manifold, CONTOUR, 9, 8250, 22)]),
    ("cardan", "throat_collar", "machined_steel", [turned("Collar", [(7826, 100), (7826, 122), (7862, 122), (7870, 150), (7930, 150), (7930, 128), (7880, 80), (7850, 66)], 2)]),
    ("cardan", "cardan_ring", "cast_alloy", [turned("Ring", [(X_CARDAN - 26, 188), (X_CARDAN - 26, 230), (X_CARDAN + 26, 230), (X_CARDAN + 26, 188)], 4)]),
    ("cardan", "inner_trunnions", "polished_steel", [("pins", "Pin", X_CARDAN, 145, 195, 36, 2, A_IN)]),
    ("cardan", "outer_trunnions", "polished_steel", [("pins", "Pin", X_CARDAN, 222, 268, 36, 2, A_OUT)]),
    ("cardan", "bearing_blocks", "cast_alloy", [("box", f"Block{a:.0f}", (X_CARDAN, *at(290, a)), (76, 44, 84), (a, 0, 0)) for a in (A_OUT, A_OUT + 180)]),
    ("cardan", "thrust_struts", "machined_steel", [("pipe", f"Strut{a:.0f}{s}", [(7860, *at(545, a + 25 * s)), (X_CARDAN, *at(296, a + 4 * s))], 34) for a in (A_OUT, A_OUT + 180) for s in (1, -1)]
     + [("axial_pins", f"Pad{a:.0f}{s}", 7868, 541, 52, 12, 1, a + 25 * s) for a in (A_OUT, A_OUT + 180) for s in (1, -1)]),
    ("actuators", "actuator_brackets", "cast_alloy", [("box", f"Bracket{a:.0f}", (7878, *at(505, a)), (32, 124, 54), (a, 0, 0)) for a in A_ACT]),
    ("actuators", "actuator_bodies", "dark_steel", [("pipe", f"Body{a:.0f}", line((7888, 470, a), (8150, 404, a)), 62) for a in A_ACT]),
    ("actuators", "actuator_rods", "polished_steel", [("pipe", f"Rod{a:.0f}", line((8150, 404, a), (8300, 366, a)), 26) for a in A_ACT]),
    ("actuators", "actuator_lugs", "machined_steel", [("box", f"Lug{a:.0f}", (8293, *at(352, a)), (46, 52, 44), (a, 0, 0)) for a in A_ACT]),
    ("turbopump", "preburner", "hot_alloy", [("lathe", "Preburner", *pump([(7236, 0), (7236, 30), (7250, 52), (7300, 52), (7300, 66), (7314, 66), (7314, 0)]))]),
    ("turbopump", "turbine", "hot_alloy", [("lathe", "Turbine", *pump([(7314, 0), (7314, 66), (7326, 92), (7404, 92), (7418, 60), (7418, 0)]))]),
    ("turbopump", "oxidizer_pump", "cast_alloy", [("lathe", "Pump", *pump([(7418, 0), (7418, 60), (7432, 88), (7476, 88), (7488, 62), (7488, 0)]))]),
    ("turbopump", "fuel_pump", "cast_alloy", [("lathe", "Pump", *pump([(7488, 0), (7488, 62), (7500, 80), (7540, 80), (7552, 40), (7570, 40), (7570, 0)]))]),
    ("turbopump", "turbine_duct", "hot_alloy", [("sweep", "Duct", [(7366, Y_PUMP - 60, 0), (7366, 0, 0), (7562, 0, 0)], 100, 74)]),
    ("turbopump", "duct_bellows", "polished_alloy", [turned("Bellows", [(7472, 50), (7472, 58), *[(7476 + 8 * i, 58 + 12 * (i % 2)) for i in range(9)], (7544, 58), (7544, 50)])]),
    ("turbopump", "pump_struts", "machined_steel", [("pipe", f"Strut{i}", [(7455, *a), (7600, *at(575, b))], 26) for i, (a, b) in enumerate((((Y_PUMP + 40, 50), 36), ((Y_PUMP + 60, -20), -16)))] + [beyond_wall()]),
    ("lines", "fuel_line", "polished_steel", [("sweep", "Line", [*line((aft_x(R_DOWN) - 60, R_DOWN, A_LINE), (7955, R_DOWN, A_LINE), (7955, 420, A_LINE), (7520, 420, A_LINE)), (7520, 170, -154)], 92, 78), ("pipe", "Neck", [(7520, 160, -170), (7520, Y_PUMP, -60)], 60)]),
    ("lines", "oxidizer_line", "polished_steel", [("sweep", "Line", [*line((aft_x(R_DOWN) - 60, R_DOWN, 90), (7955, R_DOWN, 90), (7955, 420, 90), (7455, 420, 90)), (7455, 170, 161)], 92, 78), ("pipe", "Neck", [(7455, 160, 176), (7455, Y_PUMP, 70)], 60)]),
    ("lines", "line_flanges", "machined_steel", [("axial_pins", f"Flange{i}{a:.0f}", x, r, 130, 26, 1, a) for a in (90, 270) for i, (x, r) in enumerate(((7830, R_DOWN), (7700, 420)))]),
    ("lines", "cooling_line", "machined_steel", [("sweep", "Line", [(7520, Y_PUMP + 60, 0), (7520, 392, 0), (8250, 392, 0), (8250, 320, 0)], 52, 44)]),
    ("lines", "main_fuel_valve", "brass", [("axial_pins", "Valve", 7690, 392, 96, 110, 1, 0), ("pins", "Actuator", 7690, 430, 492, 50, 1, 0)]),
    ("lines", "preburner_lines", "copper", [("sweep", "Oxidizer", [(7455, Y_PUMP + 54, -54), (7455, Y_PUMP + 98, -98), (7280, Y_PUMP + 98, -98), (7280, Y_PUMP + 26, -26)], 28, 26), ("sweep", "Fuel", [(7520, Y_PUMP + 50, 40), (7520, Y_PUMP + 112, 64), (7280, Y_PUMP + 112, 64), (7280, Y_PUMP + 30, 20)], 20, 22)]),
    ("start", "start_bottles", "polished_alloy", [("lathe", f"Bottle{a}", [(7540, 0), (7540, 14), (7556, 46), (7590, 68), (7690, 68), (7724, 46), (7740, 14), (7740, 0)], 6, (0, *at(430, a)), (1, 0, 0)) for a in (160, 200)]),
    ("start", "bottle_brackets", "anodised_alu", [("pins", f"Stay{i}{a}", x, 430, 580, 24, 1, a) for i, x in enumerate((7604, 7676)) for a in (160, 200)] + [beyond_wall()]),
    ("start", "bottle_lines", "copper", [("sweep", "Line", [(7542, *at(430, 160)), (7490, *at(430, 160)), (7360, *at(330, 150)), (7270, 60, 60), (7270, Y_PUMP - 40, 14)], 14, 22)]),
    ("start", "harness_ring", "glass_wrap", [("torus", "Ring", 7640, WALL - 12, 12)]),
], {"nozzle_bands": ["upper_extension", "lower_extension"], "throat_collar": ["chamber_and_nozzle"], "turbine_duct": ["turbine", "gas_dome"], "inner_trunnions": ["cardan_ring", "throat_collar"], "outer_trunnions": ["cardan_ring"], "bearing_blocks": ["outer_trunnions"],
    "thrust_struts": ["engine_load_frame", "bearing_blocks"], "actuator_brackets": ["engine_load_frame", "load_frame_bolts"], "actuator_bodies": ["actuator_brackets"], "actuator_rods": ["actuator_bodies", "actuator_lugs"], "actuator_lugs": ["chamber_and_nozzle", "flange_bolts"],
    "pump_struts": ["oxidizer_pump", "fuel_pump"], "fuel_line": ["fuel_pump"], "oxidizer_line": ["oxidizer_pump"], "line_flanges": ["fuel_line", "oxidizer_line"], "cooling_line": ["fuel_pump", "cooling_manifold"],
    "main_fuel_valve": ["cooling_line"], "preburner_lines": ["oxidizer_pump", "fuel_pump", "preburner"], "bottle_brackets": ["start_bottles"], "bottle_lines": ["start_bottles", "preburner"], "nozzle_cover": ["lower_extension"]}, TANKS)
for i, (g, label, f, ops) in enumerate(SPEC):       # the feed lines begin at the bulkhead's aft face
    if label in ("fuel_line", "oxidizer_line"):
        SPEC[i] = (g, label, f, ops + [("cut_lathe", "Bulkhead", [(7400, RIM), (X_RIM + 8, RIM), (aft_x(900) + 8, 900), (7400, 900)], 0)])
REPEATS = {}
WHOLE = "all"
PREFIX = "3d38_"


@glb("../GLB/engine_3d38.glb", tolerance=0.4, angle=9)
@stl("../STL/engine_3d38.stl")
@step("../STEP/engine_3d38.step")
def engine_3d38():
    return component("main_engine_3d38", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    engine_3d38()
