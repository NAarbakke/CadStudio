# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Body of the Shtil-1's third stage with its tanks: N2O4 in front, UDMH behind, one common bulkhead. Units mm, vehicle frame.

One tank system feeds the main engine and the four steering chambers (Russian Wikipedia on the R-29RM). The colour cutaway gives the common
bulkhead and the aft bulkhead, a cone round the engine; a photograph from behind shows that cone's grid of ribs with round clear fields for the
payload seats. The cone of the body ends at the stated diameter of 1,850. The tanks are empty, with ribs on bare walls, as in the cutaway. Wall
thicknesses, the ribs' pitch and height and the three pipes through the tanks are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "shtil_1_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from shtil_frame import DECK, JOINT_23, KINK, Dome, around, at, bd, body, component, fit, ring, screws, steps, turned

T = 6.0
CONE = ((2515.0, 920.0), (3230.0, 110.0))       # tank side of the aft bulkhead
X_CONE = 8.0                                    # its thickness along X
FRONT, COMMON = Dome(1235.0, 1050.0, body(1050) - 5), Dome(2372.0, 1990.0, body(1990) - 5)
R_PIPES, D_FEED, D_HARNESS = 430.0, 64.0, 90.0  # pipes through both tanks, from the aft bay to the steering chambers and the compartment
A_FEED, A_HARNESS = 45.0, 135.0
X_FUEL, X_OX = 1012.0, 1030.0                  # ports in the front ring for the lines to the steering chambers
R_SEAT, SEAT_FIELD = 555.0, 340.0               # circle of the payload seats; radius of the field without ribs round each
RIB, H_RIB = 5.0, 14.0                          # width and height of the waffle's ribs
RINGS_OX, RINGS_FUEL = steps(1130, 1960, 118), steps(2060, 2480, 118)


def aft_face(r):
    """Station of the aft bulkhead's outer face at radius r."""
    (x0, r0), (x1, r1) = CONE
    return x0 + (r0 - r) * (x1 - x0) / (r0 - r1) + X_CONE


def ahead():
    """Everything in front of the aft bulkhead's outer face, to cut parts that stand on it."""
    return bd.revolve(bd.Face(bd.Wire.make_polygon([(2000, 0, 0), (aft_face(0), 0, 0), (aft_face(1000), 1000, 0), (2000, 1000, 0)], close=True)), bd.Axis.X)


def cone_plate():
    return ("lathe", "Cone", [CONE[0], CONE[1], (CONE[1][0] + X_CONE, CONE[1][1]), (CONE[0][0] + X_CONE, CONE[0][1])], 0)


def pipes(op="cut_axial_pins"):
    """The pipes as ops, to cut them out of whatever they pass through."""
    return [(op, "Feed", 2100, R_PIPES, D_FEED, 2400, 2, A_FEED), (op, "Harness", 2100, R_PIPES, D_HARNESS, 2400, 1, A_HARNESS)]


def skin_in(x, d):
    """Radius d under the inside of the skin."""
    return body(x) - 5 - d


def cone_rings():
    """Ring ribs of the aft bulkhead, standing on the radial ones."""
    from lib.shapes import lathe
    out = []
    for r in (260, 340, 500, 580, 660, 740, 820, 890):
        a, b = aft_face(r - 3) + 5, aft_face(r + 3) + 5
        out.append(lathe([(a, r - 3), (b, r + 3), (b + 4, r + 3), (a + 4, r - 3)], 0))
    return out


def seat_fields():
    return [bd.Pos(3000, *at(R_SEAT, a)) * bd.Cylinder(SEAT_FIELD, 1400, rotation=(0, 90, 0)) for a in (0, 180)]


def body_rings(xs):
    from lib.shapes import lathe
    h = RIB / 2
    return [lathe([(x - h, skin_in(x - h, H_RIB)), (x + h, skin_in(x + h, H_RIB)), (x + h, skin_in(x + h, 0.02)), (x - h, skin_in(x - h, 0.02))], 0) for x in xs]


def rib(x0, x1):
    """Outline of a lengthwise rib under the skin."""
    xs = [x0] + ([KINK] if x0 < KINK < x1 else []) + [x1]
    return [(x, skin_in(x, 0.02)) for x in xs] + [(x, skin_in(x, H_RIB)) for x in reversed(xs)]


def ribs(x0, x1, rings):
    """Ops for a lengthwise rib on +Y: one piece in each pocket between the ring ribs."""
    starts, ends = [x0, *(x + RIB / 2 for x in rings)], [*(x - RIB / 2 for x in rings), x1]
    return [("fins", f"Rib{i}", rib(a, b), RIB, 1) for i, (a, b) in enumerate(zip(starts, ends))]


def wall(x0, x1):
    xs = [x0] + ([KINK] if x0 < KINK < x1 else []) + [x1]
    return [(x, body(x) - 5) for x in xs] + [(x, body(x)) for x in reversed(xs)]


SPEC = fit([
    ("shell", "front_ring", "machined_steel", [turned("Ring", [(DECK, 615), (DECK, body(DECK)), (1040, body(1040)), (1040, 628), (1030, 615)]),
                                               ("cut_pins", "FuelPorts", X_FUEL, 600, 680, 14, 4, 3), ("cut_pins", "OxidizerPorts", X_OX, 600, 680, 16, 4, -3)]),
    ("shell", "oxidizer_skin", "shtil_teal", [turned("Skin", wall(1040, 1990))]),
    ("shell", "fuel_skin", "shtil_teal", [turned("Skin", wall(1990, 2515))]),
    ("shell", "aft_skirt", "shtil_teal", [ring("Skirt", 2515, 2870, 920, 925, 0)]),
    ("shell", "joint_ring", "machined_steel", [turned("Ring", [(2870, 900), (2870, 925), (2882, 950), (JOINT_23, 950), (JOINT_23, 900)])]),
    ("shell", "front_bulkhead", "tank_alloy", [FRONT.plate("Front", T), *pipes()]),
    ("shell", "common_bulkhead", "tank_alloy", [COMMON.plate("Common", T), *pipes()]),
    ("shell", "aft_bulkhead", "tank_alloy", [cone_plate(), *pipes()]),
    ("shell", "sump_plate", "machined_steel", [ring("Plate", CONE[1][0], CONE[1][0] + 14, 0, CONE[1][1], 1)]),
    ("structure", "oxidizer_ribs", "tank_alloy", ribs(1070, 1984, RINGS_OX)),
    ("structure", "fuel_ribs", "tank_alloy", ribs(2020, 2508, RINGS_FUEL)),
    ("structure", "ring_ribs", "tank_alloy", [("part", "Rings", body_rings, [*RINGS_OX, *RINGS_FUEL])]),
    ("structure", "skirt_frames", "anodised_alu", [ring(f"Frame{i}", x - 9, x + 9, 896, 920, 1) for i, x in enumerate((2640, 2760))]),
    ("structure", "aft_radial_ribs", "tank_alloy", [("fins", "Rib", [(aft_face(205), 205), (aft_face(905), 905), (aft_face(905) + 5, 905), (aft_face(205) + 5, 205)], 4, 1)]),
    ("structure", "aft_ring_ribs", "tank_alloy", [("part", "Rings", cone_rings), ("cut_part", "Seats", seat_fields)]),
    ("pipes", "oxidizer_line", "polished_steel", [ring("Line", 2374, CONE[1][0], 35, 45, 0), *[ring(f"Flange{i}", x - 8, x + 8, 45, 66, 2) for i, x in enumerate((2440, 3140))],
                                                  turned("Bellows", [(2700, 45), *[(2704 + 10 * i, 47 + 12 * (i % 2)) for i in range(17)], (2868, 45)])]),
    ("pipes", "steering_feed_pipes", "polished_steel", [("axial_pins", "Pipe", 2045, R_PIPES, D_FEED, 1970, 1), *[("axial_pins", f"Collar{i}", x, R_PIPES, D_FEED + 24, 18, 1) for i, x in enumerate((1120, 3012))]]),
    ("pipes", "harness_pipe", "polished_steel", [("axial_pins", "Pipe", 2045, R_PIPES, D_HARNESS, 1970, 1), ("cut_axial_pins", "Bore", 2045, R_PIPES, D_HARNESS - 8, 1980, 1)]),
    ("pipes", "harness_core", "vinyl_black", [("axial_pins", "Core", 2045, R_PIPES, D_HARNESS - 8, 1990, 1)]),
    ("fasteners", "front_screws", "fastener", [("pins", "Front", 1020, body(1020) - 3, body(1020) + 3, 11, 1)]),
    ("fasteners", "bulkhead_screws", "fastener", [("pins", "Common", 1990, body(1990) - 3, body(1990) + 3, 11, 1), screws("Aft", 2522, 925)]),
    ("fasteners", "skirt_rivets", "machined_steel", [screws("RowA", 2640, 925, 8), screws("RowB", 2760, 925, 8)]),
    ("fasteners", "sump_bolts", "fastener", [("hex_circle", "Bolts", (CONE[1][0] + 18, 0, 0), (1, 0, 0), 97, 13, 8, 16)]),
], {"oxidizer_line": ["common_bulkhead"], "front_screws": ["front_ring"], "bulkhead_screws": ["oxidizer_skin", "fuel_skin"]})
SEAT_HALF = 38.0                                # a seat's field covers this angle either side of its axis at the tank's axis
FREE = [a for a in around(48, 3.75) if min(abs((a - s + 180) % 360 - 180) for s in (0, 180)) > SEAT_HALF and min(abs(a - p) for p in (A_FEED, A_FEED + 180, A_HARNESS, 315)) > 7.4]     # 315: the steering engine's pump
REPEATS = {"oxidizer_ribs": (48, 3.75), "fuel_ribs": (48, 3.75), "aft_radial_ribs": FREE, "steering_feed_pipes": (2, A_FEED), "harness_pipe": (1, A_HARNESS), "harness_core": (1, A_HARNESS),
           "front_screws": [a for a in around(60, 3) if a % 90 > 17 and a % 90 < 73], "bulkhead_screws": [a + s for a in (0, 90, 180, 270) for s in (24, 27, 30, 60, 63, 66)], "skirt_rivets": [a + s for a in (0, 90, 180, 270) for s in (15, 19, 23, 61, 65, 69, 73)]}
WHOLE = {"oxidizer_line", "steering_feed_pipes", "harness_pipe", "harness_core", "sump_plate", "sump_bolts"}
PREFIX = "s3_"


@glb("../GLB/stage3_tanks.glb", tolerance=0.6, angle=11)
@stl("../STL/stage3_tanks.stl")
@step("../STEP/stage3_tanks.step")
def stage3_tanks():
    return component("propellant_tanks", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    stage3_tanks()
