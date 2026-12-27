# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Tanks of the Shtil-1's first stage: N2O4 in front, UDMH behind, one two-layer common bulkhead. Units mm, vehicle frame.

Stated (Russian Wikipedia on the R-29RM): waffle shells, a two-layer common bulkhead, no front bulkhead of its own (the second stage's aft bulkhead closes the
oxidizer tank, whose propellant surrounds that stage's nozzle) and an engine fixed to the aft bulkhead of the fuel tank. Stations are from the colour
cutaway, which also shows the tanks as they are here: empty, bare metal, a square waffle on the walls. The front 2.2 m of the fuel tank are known from
photographs of a recovered piece: the wall's pattern (src/waffle.py), the frames' and the weld's stations, the pads under two fittings and a plug. The rest
of the fuel tank repeats it; the oxidizer tank has the same pattern, counted from the common bulkhead, and its weld where a drawing has a line. Plate
thicknesses are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "shtil_1_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from shtil_frame import AFT_EDGE, COMMON_1, JOINT_12, R, RACEWAYS, RI, TAIL, Dome, around, clear_of, closed, component, fit, ring, screws, turned
from waffle import BAY, EXTRA, RIBS, beside, clear, extra, frames, lands, pads, rib, ring_ribs, rings, turned_copies

COMMON = Dome(COMMON_1[1], COMMON_1[0], RI)
T, GAP, T2 = 5.0, 14.0, 4.0                     # front plate, space between the plates, rear plate of the common bulkhead
DX2 = T + GAP                                   # rear plate behind the front one
CONE = ((AFT_EDGE, 940.0), (14300.0, 600.0))    # tank side of the aft bulkhead: at the wall and where its flat ring begins
T_AFT, R_OPEN = 12.0, 430.0                     # that ring's thickness and opening: the main nozzle passes through and closes the tank
R_SUMP = 110.0
STEERING_LINES = ((550.82, 254.198, 88.0), (513.95, 276.143, 74.0))     # radius, angle, hole: the steering engine's two lines through the aft bulkhead
X_STAY, Y_FOOT = 8870.0, (RI ** 2 - 35 ** 2) ** 0.5     # stays that hold the second stage's nozzle at its flange until the stages part
BULKHEAD_FRAME = 10940.0                        # the common bulkhead's ring, from which the frames are counted
FRAMES_OX, FRAMES_FUEL = [BULKHEAD_FRAME - BAY * i for i in range(6, 0, -1)], [BULKHEAD_FRAME + BAY * i for i in range(1, 6)]
WELDS_OX, WELDS_FUEL = [9617.0], [12450.0]
RINGS_OX, RINGS_FUEL = rings(7582, 10929, FRAMES_OX, WELDS_OX), rings(10997, 13806, FRAMES_FUEL, WELDS_FUEL)
STOPS_OX, STOPS_FUEL = sorted(RINGS_OX + FRAMES_OX), sorted(RINGS_FUEL + FRAMES_FUEL)
X_WALL = 12847.5                                # two fittings on the wall under the cable ducts, in the middle of a pocket
PLUG = (11720.0, 0.0)                           # plug beside the stencil "I54": station, angle about X
PADS = [(X_WALL, 60.0, 75.0), (X_WALL, 120.0, 95.0), (*PLUG, 60.0)]     # thickenings of the wall: station, angle, radius


def aft_x(r):
    """Station of the aft bulkhead's tank side at radius r."""
    (x0, r0), (x1, r1) = CONE
    return x0 + (r0 - r) * (x1 - x0) / (r0 - r1) if r >= r1 else x1


def behind():
    """Everything behind the tank side of the aft bulkhead, to cut parts that stand on it."""
    pts = [(CONE[1][0], 0), CONE[1], CONE[0], (15000, 940), (15000, 0)]
    return bd.revolve(bd.Face(bd.Wire.make_polygon([(x, r, 0) for x, r in pts], close=True)), bd.Axis.X)


def feet():
    """Room for the feet of the stays on the ring rib that they stand on."""
    return [bd.Rot(90 * i, 0, 0) * bd.Pos(X_STAY, Y_FOOT - 12, 0) * bd.Box(84, 60, 74) for i in range(4)]


def spacer_ribs():
    """Rings between the two plates of the common bulkhead."""
    from lib.shapes import contour
    return [contour(closed(COMMON.arc(r - 4, r + 4, T), COMMON.arc(r + 4, r - 4, DX2))) for r in range(180, 930, 124)]


BESIDE = beside(PADS)
SPEC = fit([
    ("shell", "forward_ring", "machined_steel", [turned("Ring", [(JOINT_12, 919), (JOINT_12, R), (7576, R), (7576, 938), (7520, 938), (7520, 919)])]),
    ("shell", "oxidizer_skin", "shtil_teal", [ring("Skin", 7576, COMMON_1[0], RI, R, 0)]),
    ("shell", "fuel_skin", "shtil_teal", [ring("Skin", COMMON_1[0], AFT_EDGE - 20, RI, R, 0), ("cut_pins", "PlugSeat", PLUG[0], 947, 960, 78, 1, PLUG[1]), ("cut_pins", "Plug", PLUG[0], 930, 960, 44, 1, PLUG[1])]),
    ("shell", "aft_ring", "machined_steel", [turned("Ring", [(AFT_EDGE - 20, 940), (AFT_EDGE - 20, R), (TAIL, R), (TAIL, 912.1), (AFT_EDGE + 11, 940)])]),
    ("shell", "common_front_plate", "tank_alloy", [COMMON.plate("Front", T), ("cut_lathe", "Sump", [(11400, 0), (11700, 0), (11700, R_SUMP), (11400, R_SUMP)], 0)]),
    ("shell", "common_rear_plate", "tank_alloy", [COMMON.plate("Rear", T2, dx=DX2), ("cut_lathe", "Sump", [(11400, 0), (11700, 0), (11700, R_SUMP), (11400, R_SUMP)], 0)]),
    ("shell", "common_spacers", "anodised_alu", [("part", "Rings", spacer_ribs)]),
    ("shell", "aft_bulkhead", "tank_alloy", [turned("Bulkhead", [CONE[0], CONE[1], (CONE[1][0], R_OPEN), (CONE[1][0] + T_AFT, R_OPEN), (CONE[1][0] + T_AFT, CONE[1][1] + 2), (CONE[0][0] + 11, CONE[0][1])]), *[("cut_axial_pins", f"Line{i}", CONE[1][0], r, dia, 60, 1, a) for i, (r, a, dia) in enumerate(STEERING_LINES)]]),
    ("structure", "oxidizer_ribs", "tank_alloy", [("part", "Rib", rib, 7582, COMMON_1[0] - 6, STOPS_OX, WELDS_OX)]),
    ("structure", "fuel_ribs", "tank_alloy", [("part", "Rib", rib, COMMON_1[0] + 75, AFT_EDGE - 24, STOPS_FUEL, WELDS_FUEL)]),
    ("structure", "fuel_ribs_at_pads", "tank_alloy", [("part", "Ribs", turned_copies, rib, BESIDE, COMMON_1[0] + 75, AFT_EDGE - 24, STOPS_FUEL, WELDS_FUEL), ("cut_part", "Pads", clear, PADS)]),
    ("structure", "oxidizer_weld_ribs", "tank_alloy", [("part", "Rib", extra, STOPS_OX, WELDS_OX)]),
    ("structure", "fuel_weld_ribs", "tank_alloy", [("part", "Rib", extra, STOPS_FUEL, WELDS_FUEL)]),
    ("structure", "oxidizer_ring_ribs", "tank_alloy", [ring_ribs("Rings", RINGS_OX), ("cut_part", "Feet", feet)]),
    ("structure", "fuel_ring_ribs", "tank_alloy", [ring_ribs("Rings", RINGS_FUEL), ("cut_part", "Pads", clear, PADS)]),
    ("structure", "oxidizer_frames", "tank_alloy", frames(FRAMES_OX)),
    ("structure", "fuel_frames", "tank_alloy", frames(FRAMES_FUEL)),
    ("structure", "oxidizer_weld_land", "tank_alloy", [lands("Land", WELDS_OX)]),
    ("structure", "fuel_weld_land", "tank_alloy", [lands("Land", WELDS_FUEL)]),
    ("structure", "fuel_pads", "tank_alloy", [("part", "Pads", pads, PADS), ("cut_pins", "Plug", PLUG[0], 900, 960, 44, 1, PLUG[1])]),
    ("structure", "nozzle_stays", "machined_steel", [("pins", "Stay", X_STAY, 530, 935, 34, 1), ("box", "Foot", (X_STAY, Y_FOOT - 12, 0), (80, 24, 70)), ("box", "Shoe", (X_STAY, 535, 0), (60, 14, 60))]),
    ("fasteners", "forward_screws", "fastener", [screws("Front", 7509)]),
    ("fasteners", "aft_screws", "fastener", [screws("Aft", AFT_EDGE)]),
], {})
REPEATS = {"oxidizer_ribs": RIBS, "fuel_ribs": [a for a in around(*RIBS) if a not in BESIDE], "oxidizer_weld_ribs": EXTRA, "fuel_weld_ribs": EXTRA, "nozzle_stays": (4, 0), "forward_screws": (72, 2.5), "aft_screws": clear_of(around(72, 2.5), [(p, 7.6) for p in RACEWAYS])}
WHOLE = {"nozzle_stays"}
PREFIX = "s1_"


@glb("../GLB/stage1_tanks.glb", tolerance=0.8, angle=12)
@stl("../STL/stage1_tanks.stl")
@step("../STEP/stage1_tanks.step")
def stage1_tanks():
    return component("propellant_tanks", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    stage1_tanks()
