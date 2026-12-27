# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""RD-0245, the steering block of the Shtil-1's first-stage engine RD-0243 (3D37): four swinging chambers, one turbopump. Units mm, vehicle frame.

Stated: four chambers in the stabilisation planes, fixed to the fuel tank's lower bulkhead (Russian Wikipedia on the R-29RM; Astronautix). The colour cutaway gives the
chambers' exits, their radius and the turbopump's place in the fuel tank. Bearings, actuators, ring lines and all units are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "shtil_1_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from shtil_frame import LENGTH, bell, component, fit
from stage1_feed import A_STEER, R_STEER, X_STEER
from stage1_tanks import CONE, STEERING_LINES, T_AFT, behind

R_CH, HEAD, X_PIN = 750.0, 14250.0, 14300.0     # chambers: radius from the vehicle's axis, injector face, bearing axis
CONTOUR = [(HEAD, 46), (14322, 46), (14350, 34), (14372, 24), (14394, 34), (14450, 60), (14600, 91), (LENGTH, 110)]
R_RING, X_OX, X_FUEL = 560.0, 14350.0, 14404.0
Z = -R_STEER                                    # the turbopump's axis lies at y = 0, z = Z (axis III)


def pump(points, c=3.0):
    return (points, c, (0, 0, Z), (1, 0, 0))


def there(points, c=2.0):
    return (points, c, (0, R_CH, 0), (1, 0, 0))


def not_in_tank():
    """The tank and its aft bulkhead, to cut parts that stand on it from behind."""
    return bd.revolve(bd.Face(bd.Wire.make_polygon([(13000, 0, 0), (CONE[1][0] + T_AFT, 0, 0), (CONE[1][0] + T_AFT, CONE[1][1] + 2, 0), (CONE[0][0] + 11, CONE[0][1], 0), (13000, CONE[0][1], 0)], close=True)), bd.Axis.X)


SPEC = fit([
    ("chambers", "steering_chambers", "nozzle_alloy", [("part", "Chamber", lambda: bell(CONTOUR, 5, bd.Pos(0, R_CH, 0))), ("lathe", "ExitBand", *there([(LENGTH - 14, 113), (LENGTH - 14, 124), (LENGTH, 124), (LENGTH, 114)], 0))]),
    ("chambers", "steering_heads", "machined_steel", [("lathe", "Head", *there([(14204, 0), (14204, 30), (14216, 50), (14236, 54), (14236, 66), (HEAD, 66), (HEAD, 0)]))]),
    ("chambers", "bearing_collars", "machined_steel", [("lathe", "Collar", *there([(X_PIN - 26, 50), (X_PIN - 26, 64), (X_PIN + 26, 64), (X_PIN + 26, 48)]))]),
    ("chambers", "trunnions", "polished_steel", [("pins", "Inner", X_PIN, R_CH - 94, R_CH - 60, 30, 1), ("pins", "Outer", X_PIN, R_CH + 60, R_CH + 94, 30, 1)]),
    ("chambers", "inner_brackets", "cast_alloy", [("box", "Bracket", (14240, 652, 0), (180, 52, 70)), ("cut_part", "Tank", not_in_tank)]),
    ("chambers", "outer_brackets", "cast_alloy", [("box", "Bracket", (X_PIN, 872, 0), (60, 90, 70)), ("cut_lathe", "Frame", [(14200, 905), (14400, 905), (14400, 990), (14200, 990)], 0)]),
    ("actuators", "actuator_bodies", "dark_steel", [("pipe", "Body", [(14430, R_CH, 150), (14430, R_CH, 310)], 58)]),
    ("actuators", "actuator_rods", "polished_steel", [("pipe", "Rod", [(14430, R_CH, 58), (14430, R_CH, 150)], 24)]),
    ("actuators", "actuator_brackets", "cast_alloy", [("box", "Bracket", (14424, 816, 316), (36, 176, 34)), ("cut_lathe", "Frame", [(14300, 905), (14500, 905), (14500, 1100), (14300, 1100)], 0)]),
    ("ring_lines", "oxidizer_ring", "polished_steel", [("torus", "Ring", X_OX, R_RING, 22)]),
    ("ring_lines", "fuel_ring", "machined_steel", [("torus", "Ring", X_FUEL, R_RING, 18)]),
    ("ring_lines", "ring_clamps", "anodised_alu", [("box", "Clamp", (14373, R_RING, 0), (122, 60, 24)), ("cut_part", "Tank", not_in_tank)]),
    ("ring_lines", "oxidizer_hoses", "polished_alloy", [("sweep", "Hose", [(X_OX, R_RING - 6, 80), (X_OX, 760, 104), (14226, 760, 104), (14226, 752, 40)], 32, 32)]),
    ("ring_lines", "fuel_hoses", "polished_alloy", [("sweep", "Hose", [(X_FUEL, R_RING - 6, -80), (X_FUEL, 760, -104), (14226, 760, -104), (14226, 752, -40)], 28, 32)]),
    ("turbopump", "oxidizer_pump", "cast_alloy", [("lathe", "Pump", *pump([(X_STEER, 0), (X_STEER, 58), (13056, 58), (13070, 78), (13120, 78), (13134, 56), (13134, 0)]))]),
    ("turbopump", "fuel_pump", "cast_alloy", [("lathe", "Pump", *pump([(13134, 0), (13134, 56), (13146, 68), (13188, 68), (13200, 52), (13200, 0)]))]),
    ("turbopump", "turbine", "hot_alloy", [("lathe", "Turbine", *pump([(13200, 0), (13200, 52), (13212, 86), (13274, 86), (13288, 50), (13288, 0)]))]),
    ("turbopump", "gas_generator", "hot_alloy", [("lathe", "Generator", *pump([(13288, 0), (13288, 42), (13312, 42), (13312, 54), (13324, 54), (13324, 42), (13420, 42), (13446, 22), (13446, 0)]))]),
    ("turbopump", "fuel_intake", "tube_bundle", [("lathe", "Intake", [(50, 0), (50, 31), (100, 31), (116, 50), (140, 50), (140, 0)], 0, (13167, 0, Z), (0, 1, 0))]),
    ("turbopump", "pump_stays", "machined_steel", [("pipe", f"Stay{i}", [(13250, *a), (13600, *b), (CONE[0][0] + 320, *b)], 30) for i, (a, b) in enumerate((((60, Z), (230, -740)), ((-70, Z + 20), (-400, -640))))] + [("cut_part", "Bulkhead", behind)]),
    ("lines", "oxidizer_delivery", "polished_steel", [("sweep", "Line", [(13095, -60, Z), (13095, -150, Z - 60), (13300, -150, -530), (X_OX, -150, -530)], 52, 50)]),
    ("lines", "fuel_delivery", "machined_steel", [("sweep", "Line", [(13167, 0, Z - 50), (13167, 55, -511), (X_FUEL, 55, -511), (X_FUEL, 55, -566)], 38, 22)]),
    ("lines", "bulkhead_fittings", "machined_steel", [("axial_pins", f"Fitting{i}", CONE[1][0], r, dia, 52, 1, a) for i, (r, a, dia) in enumerate(STEERING_LINES)]),
    ("lines", "delivery_valves", "brass", [("lathe", "Oxidizer", [(13700, 0), (13700, 44), (13790, 44), (13790, 0)], 5, (0, -150, -530), (1, 0, 0)), ("lathe", "Fuel", [(13700, 0), (13700, 38), (13780, 38), (13780, 0)], 5, (0, 55, -511), (1, 0, 0))]),
], {"steering_heads": ["steering_chambers"], "bearing_collars": ["steering_chambers"], "trunnions": ["bearing_collars", "inner_brackets", "outer_brackets"], "actuator_rods": ["steering_chambers", "actuator_bodies"], "actuator_brackets": ["actuator_bodies"], "ring_clamps": ["oxidizer_ring", "fuel_ring"],
    "oxidizer_hoses": ["oxidizer_ring", "steering_heads"], "fuel_hoses": ["fuel_ring", "steering_heads"], "fuel_intake": ["fuel_pump"], "pump_stays": ["turbine"], "oxidizer_delivery": ["oxidizer_pump", "oxidizer_ring"], "fuel_delivery": ["fuel_pump", "fuel_ring"],
    "bulkhead_fittings": ["oxidizer_delivery", "fuel_delivery"], "delivery_valves": ["oxidizer_delivery", "fuel_delivery"]})
FOUR = (4, 0)
REPEATS = {label: FOUR for label in ("steering_chambers", "steering_heads", "bearing_collars", "trunnions", "inner_brackets", "outer_brackets", "actuator_bodies", "actuator_rods", "actuator_brackets", "oxidizer_hoses", "fuel_hoses")}
REPEATS["ring_clamps"] = (4, 45)
WHOLE = "all"
PREFIX = "rd0245_"


@glb("../GLB/engine_rd0245.glb", tolerance=0.3, angle=8)
@stl("../STL/engine_rd0245.stl")
@step("../STEP/engine_rd0245.step")
def engine_rd0245():
    return component("steering_engine_rd0245", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    engine_rd0245()
