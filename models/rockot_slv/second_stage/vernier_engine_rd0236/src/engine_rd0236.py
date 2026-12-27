# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""RD-0236 vernier engine of Rockot's second stage: four swivelling chambers fed by one turbopump. Units mm, vehicle frame.

The user's guide states the four chambers, their single swivel axis and the one turbopump, and Figure 2-1 draws a chamber near the wall
leaning outwards. The hatches through which they fire stand 36 degrees off the body axes in two launch photographs, so the chambers do too.
Turbopump, ring lines and brackets are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "rockot_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from rockot_frame import V, at, bell, component, fit
from stage2_tanks import SPACE
from stage2_tanks import SPEC as TANKS
from stage2_tanks import cone_x

FIRST = V(36) % 90                              # angle about X of the first chamber; the others follow every 90 degrees
TILT = 10.0
HEAD = (12470.0, 1046.0)                        # injector face: station and radius
SEAT = bd.Pos(HEAD[0], HEAD[1], 0) * bd.Rot(0, 0, TILT)
CONTOUR = [(0, 40), (62, 40), (88, 27), (100, 19), (112, 27), (150, 52), (210, 75), (290, 90)]
R_OX, X_OX, R_FU, X_FU = 948.0, 12500.0, 916.0, 12560.0     # ring lines
PUMP = (795.0, FIRST + 45)                      # turbopump: radius and angle
PY, PZ = at(*PUMP)


def head(points, c):
    """Turned part on the chamber's own axis."""
    from lib.shapes import lathe
    return SEAT * lathe(points, c)


def vernier_manifold():
    """Cooling ring on the outside of the bell. The kernel splits it at the wall but keeps the piece inside the wall: only the outer one is taken."""
    ring_line = SEAT * bd.Pos(196, 0, 0) * bd.Torus(84, 11, rotation=(0, 90, 0))
    return max((ring_line - bell(CONTOUR, 5, SEAT)).solids(), key=lambda s: s.volume)


def pump(points, c=3.0):
    return (points, c, (0, PY, PZ), (1, 0, 0))


SPEC = fit([
    ("chambers", "vernier_chambers", "nozzle_alloy", [("part", "Chamber", bell, CONTOUR, 5, SEAT), ("part", "ExitBand", head, [(280, 93), (290, 94), (290, 101), (280, 101)], 1)]),
    ("chambers", "vernier_heads", "machined_steel", [("part", "Head", head, [(-46, 0), (-46, 26), (-30, 44), (-12, 50), (-12, 58), (0, 58), (0, 0)], 3)]),
    ("chambers", "vernier_manifolds", "machined_steel", [("part", "Manifold", vernier_manifold)]),
    ("chambers", "swivel_pins", "polished_steel", [("pin_row", "Pins", (HEAD[0] - 10, HEAD[1], -72), (0, 0, 144), 2, (0, 0, 1), 26, 44)]),
    ("chambers", "swivel_brackets", "cast_alloy", [("fins", "Cheeks", [(12107, 1186), (12107, 1214), (12200, 1204), (HEAD[0] + 26, HEAD[1] + 36), (HEAD[0] + 26, HEAD[1] - 36), (HEAD[0] - 60, HEAD[1] - 36), (12200, 1130)], 180, 1),
                                                    ("cut_box", "Fork", (HEAD[0] + 10, HEAD[1] - 20, 0), (260, 190, 136))]),
    ("chambers", "swivel_actuators", "dark_steel", [("pipe", "Body", [(12230, 1010, 130), (12360, 1010, 130)], 46), ("pipe", "Rod", [(12360, 1010, 130), (HEAD[0] - 20, 1022, 118)], 20)]),
    ("chambers", "actuator_lugs", "machined_steel", [("box", "Lug", (12226, 1072, 117), (44, 156, 54))]),
    ("turbopump", "pump_casing", "cast_alloy", [("lathe", "Casing", *pump([(12470, 0), (12470, 34), (12496, 60), (12560, 60), (12576, 44), (12640, 44), (12656, 62), (12720, 62), (12740, 40), (12740, 0)]))]),
    ("turbopump", "turbine", "hot_alloy", [("lathe", "Turbine", *pump([(12740, 0), (12740, 86), (12800, 86), (12822, 56), (12822, 0)]))]),
    ("turbopump", "pump_volutes", "cast_alloy", [("lathe", f"Volute{i}", *pump([(x - 20, r), (x + 20, r), (x + 20, 86), (x - 20, 86)], 8)) for i, (x, r) in enumerate(((12528, 60), (12688, 62)))]),
    ("turbopump", "turbine_exhaust", "hot_alloy", [("sweep", "Duct", [(12822, PY, PZ), (12900, PY, PZ), (13010, *at(700, PUMP[1] + 6))], 70, 70)]),
    ("turbopump", "gas_generator", "hot_alloy", [("lathe", "Generator", [(12640, 0), (12640, 30), (12664, 46), (12752, 46), (12776, 26), (12776, 0)], 5, (0, *at(700, PUMP[1] - 12)), (1, 0, 0)),
                                                 ("sweep", "GasPipe", [(12776, *at(700, PUMP[1] - 12)), (12815, *at(700, PUMP[1] - 12)), (12815, *at(PUMP[0] - 20, PUMP[1] - 6)), (12772, *at(PUMP[0] - 20, PUMP[1] - 6)), (12772, *at(PUMP[0], PUMP[1] - 3))], 34, 20)]),
    ("turbopump", "pump_mounts", "machined_steel", [("pipe", f"Strut{i}", [(cone_x(r) + 9, *at(r, PUMP[1] + d)), (12600, *at(PUMP[0], PUMP[1] + d * 0.25))], 24) for i, (r, d) in enumerate(((880, 0), (720, 9), (720, -9)))]),
    ("lines", "oxidizer_ring", "polished_steel", [("torus", "Ring", X_OX, R_OX, 15)]),
    ("lines", "fuel_ring", "machined_steel", [("torus", "Ring", X_FU, R_FU, 13)]),
    ("lines", "oxidizer_branches", "polished_steel", [("sweep", "Branch", [(X_OX, R_OX, 0), (X_OX - 62, 990, 0), (HEAD[0] - 36, HEAD[1] - 6, 0)], 20, 20)]),
    ("lines", "fuel_branches", "machined_steel", [("sweep", "Branch", [(X_FU, R_FU, -60), (12690, 940, -60), (12690, 1000, -40)], 16, 24)]),
    ("lines", "pump_deliveries", "polished_steel", [("sweep", "Oxidizer", [(12528, *at(PUMP[0] + 78, PUMP[1])), (12528, *at(R_OX, PUMP[1])), (X_OX, *at(R_OX, PUMP[1] - 3))], 24, 20)]),
    ("lines", "fuel_delivery", "machined_steel", [("sweep", "Fuel", [(12688, *at(PUMP[0] + 78, PUMP[1])), (12688, *at(R_FU + 4, PUMP[1])), (X_FU, *at(R_FU, PUMP[1]))], 22, 24)]),
    ("lines", "ring_supports", "anodised_alu", [("fins", "Support", [(cone_x(980) + 9, 980), (cone_x(880) + 9, 880), (X_FU + 8, 896), (X_FU + 8, 918), (X_OX + 8, 968), (X_OX - 26, 968)], 8, 1)]),
], {"swivel_pins": ["vernier_heads"], "swivel_brackets": ["aft_bulkhead", "fuel_space", "swivel_pins", "vernier_heads"], "actuator_lugs": ["aft_bulkhead", "fuel_space", "swivel_actuators"], "swivel_actuators": ["aft_bulkhead", "fuel_space", "swivel_brackets"],
    "turbine_exhaust": ["turbine"], "gas_generator": ["turbine"], "pump_mounts": ["aft_bulkhead", "fuel_space", "pump_casing", "pump_volutes"],
    "oxidizer_branches": ["oxidizer_ring", "vernier_heads"], "fuel_branches": ["fuel_ring", "vernier_manifolds"], "pump_deliveries": ["pump_volutes", "oxidizer_ring"], "fuel_delivery": ["pump_volutes", "fuel_ring"],
    "ring_supports": ["aft_bulkhead", "oxidizer_ring", "fuel_ring"]}, TANKS, SPACE)
FOUR = (4, FIRST)
REPEATS = {label: FOUR for label in ("vernier_chambers", "vernier_heads", "vernier_manifolds", "swivel_pins", "swivel_brackets", "swivel_actuators", "actuator_lugs", "oxidizer_branches", "fuel_branches")}
REPEATS["ring_supports"] = (8, FIRST + 22.5)
WHOLE = "all"
PREFIX = "rd0236_"


@glb("../GLB/engine_rd0236.glb", tolerance=0.3, angle=8)
@stl("../STL/engine_rd0236.stl")
@step("../STEP/engine_rd0236.step")
def engine_rd0236():
    return component("vernier_engine_rd0236", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    engine_rd0236()
