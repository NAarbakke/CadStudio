# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Steering engine of the Sarmat's second stage: four chambers on one turbopump, each swivelling about one axis. Units mm, missile frame.

The state animation shows four small flames round the main engine, and four chambers fit the usual order of such stages. Which way they swivel, their size, the
turbopump, ring lines and brackets are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_x_29_sarmat")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from sarmat_frame import R_FRM, at, bell, component, fit
from lib.shapes import lathe
from stage2_tanks import SPEC as TANKS
from stage2_tanks import cone_x

FIRST, TILT = 45.0, 8.0                         # angle about X of the first chamber; how far the chambers lean outwards
HEAD = (9000.0, 1190.0)                         # injector face: station and radius
SEAT = bd.Pos(HEAD[0], HEAD[1], 0) * bd.Rot(0, 0, TILT)
CONTOUR = [(0, 46), (72, 46), (101, 31), (115, 22), (129, 31), (172, 60), (242, 86), (334, 104)]
R_OX, X_OX, R_FU, X_FU = 1010.0, 9062.0, 965.0, 9130.0      # ring lines
PUMP = (840.0, FIRST + 45)                      # turbopump: radius and angle
PY, PZ = at(*PUMP)


def tilted(make, *args):
    """A part made on the chamber's own axis."""
    return SEAT * make(*args)


def pump(points, c=3.0):
    return (points, c, (0, PY, PZ), (1, 0, 0))


SPEC = fit([
    ("thrust_chambers", "chambers", "nozzle_alloy", [("part", "Chamber", tilted, bell, CONTOUR, 6), ("part", "ExitBand", tilted, lathe, [(322, 106), (334, 109), (334, 117), (322, 117)], 1)]),
    ("thrust_chambers", "heads", "machined_steel", [("part", "Head", tilted, lathe, [(-52, 0), (-52, 30), (-34, 50), (-14, 57), (-14, 66), (0, 66), (0, 0)], 3)]),
    ("thrust_chambers", "manifolds", "machined_steel", [("part", "Manifold", lambda: SEAT * bd.Pos(226, 0, 0) * bd.Torus(96, 13, rotation=(0, 90, 0)))]),
    ("thrust_chambers", "swivel_pins", "polished_steel", [("pin_row", "Pins", (HEAD[0] - 12, HEAD[1], -82), (0, 0, 164), 2, (0, 0, 1), 30, 50)]),
    ("thrust_chambers", "swivel_brackets", "cast_alloy", [("fins", "Cheeks", [(8940, R_FRM), (9060, R_FRM), (HEAD[0] + 30, HEAD[1] - 40), (HEAD[0] - 60, HEAD[1] - 40)], 204, 1), ("cut_box", "Fork", (HEAD[0] - 10, HEAD[1] - 30, 0), (300, 260, 156))]),
    ("thrust_chambers", "swivel_actuators", "dark_steel", [("pipe", "Body", [(8700, 1290, 150), (8850, 1280, 150)], 52), ("pipe", "Rod", [(8850, 1280, 150), (HEAD[0] - 24, 1226, 130)], 22)]),
    ("thrust_chambers", "actuator_lugs", "machined_steel", [("box", "Lug", (8700, 1300, 150), (50, 130, 60))]),
    ("turbopump", "pump_casing", "cast_alloy", [("lathe", "Casing", *pump([(8900, 0), (8900, 38), (8930, 68), (9000, 68), (9018, 50), (9090, 50), (9108, 70), (9180, 70), (9204, 46), (9204, 0)]))]),
    ("turbopump", "turbine", "hot_alloy", [("lathe", "Turbine", *pump([(9204, 0), (9204, 98), (9270, 98), (9296, 64), (9296, 0)]))]),
    ("turbopump", "pump_volutes", "cast_alloy", [("lathe", f"Volute{i}", *pump([(x - 22, r), (x + 22, r), (x + 22, 96), (x - 22, 96)], 8)) for i, (x, r) in enumerate(((8965, 67), (9144, 69)))]),
    ("turbopump", "turbine_exhaust", "hot_alloy", [("sweep", "Duct", [(9296, PY, PZ), (9420, PY, PZ), (9620, *at(790, PUMP[1] + 6))], 80, 80)]),
    ("turbopump", "gas_generator", "hot_alloy", [("lathe", "Generator", [(9080, 0), (9080, 34), (9106, 52), (9206, 52), (9234, 30), (9234, 0)], 5, (0, *at(760, PUMP[1] - 14)), (1, 0, 0)),
                                                 ("sweep", "GasPipe", [(9234, *at(760, PUMP[1] - 14)), (9290, *at(760, PUMP[1] - 14)), (9237, *at(PUMP[0] - 10, PUMP[1] - 5))], 38, 24)]),
    ("turbopump", "pump_mounts", "machined_steel", [("pipe", f"Strut{i}", [(cone_x(r) + 4, *at(r, PUMP[1] + d)), (9052, *at(PUMP[0], PUMP[1] + d * 0.25))], 28) for i, (r, d) in enumerate(((1100, 0), (880, 10), (880, -10)))]),
    ("lines", "oxidizer_ring", "polished_steel", [("torus", "Ring", X_OX, R_OX, 17)]),
    ("lines", "fuel_ring", "machined_steel", [("torus", "Ring", X_FU, R_FU, 15)]),
    ("lines", "oxidizer_branches", "polished_steel", [("sweep", "Branch", [(X_OX, R_OX, 0), (X_OX - 118, 1040, 0), (HEAD[0] - 42, HEAD[1] - 8, 0)], 22, 24)]),
    ("lines", "fuel_branches", "machined_steel", [("sweep", "Branch", [(X_FU, R_FU, -60), (9222, 990, -60), (9226, 1115, -20)], 18, 24)]),
    ("lines", "oxidizer_delivery", "polished_steel", [("sweep", "Oxidizer", [(8965, *at(PUMP[0] + 88, PUMP[1])), (8965, *at(R_OX - 2, PUMP[1])), (X_OX, *at(R_OX - 2, PUMP[1]))], 28, 24)]),
    ("lines", "fuel_delivery", "machined_steel", [("sweep", "Fuel", [(9144, *at(PUMP[0] + 88, PUMP[1])), (X_FU, *at(R_FU, PUMP[1]))], 24, 24)]),
    ("lines", "ring_supports", "anodised_alu", [("fins", "Support", [(9045, R_FRM), (9066, R_FRM), (9086, 1030), (9150, 978), (9150, 950), (9044, 1000)], 10, 1)]),
], {"swivel_pins": ["heads"], "swivel_brackets": ["swivel_pins", "heads", "chambers"], "actuator_lugs": ["aft_bulkhead", "oxidizer_volume", "swivel_actuators"], "swivel_actuators": ["swivel_brackets", "aft_bulkhead", "oxidizer_volume"],
    "manifolds": ["chambers"], "turbine_exhaust": ["turbine"], "gas_generator": ["turbine"], "pump_mounts": ["aft_bulkhead", "oxidizer_volume", "pump_casing", "pump_volutes"],
    "oxidizer_branches": ["oxidizer_ring", "heads", "swivel_pins"], "fuel_branches": ["fuel_ring", "manifolds", "chambers"], "oxidizer_delivery": ["pump_volutes", "oxidizer_ring"], "fuel_delivery": ["pump_volutes", "fuel_ring"],
    "ring_supports": ["oxidizer_ring", "fuel_ring"]}, TANKS)
FOUR = (4, FIRST)
REPEATS = {label: FOUR for label in ("chambers", "heads", "manifolds", "swivel_pins", "swivel_brackets", "swivel_actuators", "actuator_lugs", "oxidizer_branches", "fuel_branches")}
REPEATS["ring_supports"] = (8, FIRST + 22.5)
WHOLE = "all"
PREFIX = "vernier_"


@glb("../GLB/stage2_vernier_engine.glb", tolerance=0.4, angle=9)
@stl("../STL/stage2_vernier_engine.stl")
@step("../STEP/stage2_vernier_engine.step")
def stage2_vernier_engine():
    return component("vernier_engine", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    stage2_vernier_engine()
