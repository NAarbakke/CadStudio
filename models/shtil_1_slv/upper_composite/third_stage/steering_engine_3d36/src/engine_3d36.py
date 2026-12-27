# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""3D36 steering engine of the Shtil-1's third stage: four chambers on swing-out arms, one turbopump. Units mm, vehicle frame.

It steers the third stage while the main engine burns and then takes the satellite to its orbit. Stated (Russian Wikipedia on the R-29RM): four chambers on
brackets that swing out of the body, open cycle, turbine exhaust through six nozzles. The arms are modelled folded, under the pods of
external_equipment. Where the turbopump stands, the ring lines and all sizes are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "shtil_1_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
import stage3_tanks
from shtil_frame import DECK, KINK, at, bell, body, component, fit, line, parts_of
from stage3_tanks import A_FEED, R_PIPES, X_FUEL, X_OX, ahead
from stage3_tanks import SPEC as TANKS

SEAT = bd.Pos(1112, 746, 0) * bd.Rot(0, 0, 14)  # injector face of a folded chamber; its axis leans outwards by 14 degrees
CONTOUR = [(0, 26), (50, 26), (70, 18), (80, 13), (92, 18), (128, 42), (176, 61), (228, 72)]
A_PUMP = 315.0
R_FUEL, R_OX = 570.0, 510.0                     # ring lines between the compartment and the front bulkhead
EXHAUST = (2740.0, 800.0)                       # ring line of the turbine exhaust


def turned_there(points, c=2.0):
    from lib.shapes import lathe
    return SEAT * lathe(points, c)


def core():
    """The body's cone as a solid, for parts that stand on it."""
    face = bd.Face(bd.Wire.make_polygon([(DECK, 0, 0), (DECK, body(DECK), 0), (KINK, body(KINK), 0), (KINK, 0, 0)], close=True))
    return bd.revolve(face, bd.Axis.X)


def bend(x, r, a0, a1, dia):
    """Pipe that runs round the vehicle's axis from angle a0 to a1."""
    y, z = at(r, a0)
    path = bd.Edge.make_three_point_arc((x, y, z), (x, *at(r, (a0 + a1) / 2)), (x, *at(r, a1)))
    t = path % 0
    return bd.Solid.sweep(bd.Face(bd.Wire(bd.Edge.make_circle(dia / 2, bd.Plane(origin=(x, y, z), z_dir=tuple(t))))), bd.Wire([path]))


def feed_pipes():
    return parts_of(stage3_tanks, {"steering_feed_pipes"})


def pump(points, c=3.0):
    return (points, c, (0, *at(R_PIPES, A_PUMP)), (1, 0, 0))


SPEC = fit([
    ("chambers", "steering_chambers", "nozzle_alloy", [("part", "Chamber", bell, CONTOUR, 4, SEAT), ("part", "ExitBand", turned_there, [(219, 75), (228, 76), (228, 81), (219, 81)], 0.5)]),
    ("chambers", "steering_heads", "machined_steel", [("part", "Head", turned_there, [(-58, 0), (-58, 16), (-42, 28), (-10, 30), (-10, 38), (0, 38), (0, 0)])]),
    ("chambers", "steering_valves", "brass", [("part", "Valve", lambda: SEAT * bd.Pos(-30, 37, 0) * bd.Box(26, 26, 34))]),
    ("chambers", "swing_arms", "cast_alloy", [("fins", "Cheeks", [(1046, 640), (1140, 640), (1118, 744), (1100, 760), (1074, 758), (1056, 738)], 104, 1), ("cut_fins", "Gap", [(1000, 600), (1200, 600), (1200, 800), (1000, 800)], 84, 1), ("cut_part", "Body", core)]),
    ("chambers", "arm_trunnions", "polished_steel", [("pin_row", "Pins", (1083, 739, -47), (0, 0, 94), 2, (0, 0, 1), 20, 42)]),
    ("chambers", "arm_drives", "dark_steel", [("pipe", f"Drive{s}", [(1262, 716, 70 * s), (1130, 700, 70 * s)], 26) for s in (1, -1)] + [("cut_part", "Body", core)]),
    ("chambers", "drive_links", "machined_steel", [("pin_row", "Links", (1122, 704, -62), (0, 0, 124), 2, (0, 0, 1), 16, 38), ("cut_part", "Body", core)]),
    ("lines", "fuel_ring", "machined_steel", [("torus", "Ring", X_FUEL, R_FUEL, 9)]),
    ("lines", "oxidizer_ring", "polished_steel", [("torus", "Ring", X_OX, R_OX, 14)]),
    ("lines", "fuel_branches", "machined_steel", [("sweep", "Branch", line((X_FUEL, R_FUEL, 3), (X_FUEL, 692, 3), (1070, 742, 1)), 14, 16)]),
    ("lines", "oxidizer_branches", "polished_steel", [("sweep", "Branch", line((X_OX, R_OX, -3), (X_OX, 716, -3), (1076, 734, -1)), 16, 16)]),
    ("lines", "ring_risers", "polished_steel", [("sweep", "Fuel", line((1066, R_PIPES, A_FEED), (1000, R_PIPES, A_FEED), (1000, R_FUEL - 4, A_FEED)), 28, 34), ("sweep", "Oxidizer", line((1066, R_PIPES, A_FEED + 180), (1028, R_PIPES + 40, A_FEED + 180), (X_OX, R_OX, A_FEED + 180)), 28, 18), ("cut_part", "Pipes", feed_pipes)]),
    ("lines", "aft_fuel_line", "machined_steel", [("part", "Line", bend, 3040, R_PIPES, A_PUMP + 6, A_FEED + 360, 30), ("cut_part", "Pipes", feed_pipes)]),
    ("lines", "aft_oxidizer_line", "polished_steel", [("part", "Line", bend, 3040, R_PIPES, A_FEED + 180, A_PUMP - 6, 30), ("cut_part", "Pipes", feed_pipes)]),
    ("turbopump", "pump_pedestal", "cast_alloy", [("lathe", "Pedestal", *pump([(2880, 0), (2880, 44), (2996, 44), (2996, 60), (3010, 60), (3010, 0)])), ("cut_part", "Bulkhead", ahead)]),
    ("turbopump", "pump_casing", "cast_alloy", [("lathe", "Casing", *pump([(3010, 0), (3010, 60), (3070, 60), (3084, 42), (3124, 42), (3138, 58), (3196, 58), (3210, 40), (3210, 0)]))]),
    ("turbopump", "turbine", "hot_alloy", [("lathe", "Turbine", *pump([(3210, 0), (3210, 78), (3264, 78), (3280, 52), (3280, 0)]))]),
    ("turbopump", "gas_generator", "hot_alloy", [("lathe", "Generator", *pump([(3280, 0), (3280, 34), (3300, 34), (3300, 46), (3372, 46), (3392, 26), (3392, 0)]))]),
    ("turbopump", "generator_valves", "brass", [("lathe", "Valves", *pump([(3392, 0), (3392, 20), (3424, 20), (3424, 12), (3440, 12), (3440, 0)], 2))]),
    ("exhaust", "exhaust_duct", "hot_alloy", [("sweep", "Duct", line((3238, R_PIPES + 60, A_PUMP), (3238, EXHAUST[1], A_PUMP), (EXHAUST[0], EXHAUST[1], A_PUMP)), 40, 60)]),
    ("exhaust", "exhaust_ring", "hot_alloy", [("torus", "Ring", *EXHAUST, 15)]),
    ("exhaust", "exhaust_nozzles", "nozzle_alloy", [("lathe", "Nozzle", [(EXHAUST[0], 0), (EXHAUST[0], 15), (2786, 15), (2800, 9), (2852, 30), (2852, 26), (2800, 5), (2790, 0)], 0, (0, EXHAUST[1], 0), (1, 0, 0))]),
    ("exhaust", "exhaust_brackets", "anodised_alu", [("pins", "Stay", EXHAUST[0], EXHAUST[1], 919.9, 12, 1)]),
], {"steering_heads": ["steering_chambers"], "steering_valves": ["steering_heads"], "swing_arms": ["steering_heads", "arm_trunnions"], "arm_trunnions": ["steering_heads"], "drive_links": ["swing_arms", "arm_drives"], "arm_drives": ["swing_arms"],
    "fuel_branches": ["fuel_ring", "steering_heads", "arm_trunnions"], "oxidizer_branches": ["oxidizer_ring", "steering_heads", "arm_trunnions"], "ring_risers": ["fuel_ring", "oxidizer_ring"],
    "aft_fuel_line": ["pump_casing"], "aft_oxidizer_line": ["pump_casing"], "exhaust_duct": ["turbine", "exhaust_ring"], "exhaust_nozzles": ["exhaust_ring"], "exhaust_brackets": ["exhaust_ring"]}, TANKS)
FOUR = (4, 0)
REPEATS = {label: FOUR for label in ("steering_chambers", "steering_heads", "steering_valves", "swing_arms", "arm_trunnions", "arm_drives", "drive_links", "fuel_branches", "oxidizer_branches")}
REPEATS |= {"exhaust_nozzles": (6, 30), "exhaust_brackets": (6, 0)}
WHOLE = "all"
PREFIX = "3d36_"


@glb("../GLB/engine_3d36.glb", tolerance=0.2, angle=8)
@stl("../STL/engine_3d36.stl")
@step("../STEP/engine_3d36.step")
def engine_3d36():
    return component("steering_engine_3d36", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    engine_3d36()
