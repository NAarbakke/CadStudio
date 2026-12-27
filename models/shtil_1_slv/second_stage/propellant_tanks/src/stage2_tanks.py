# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Tanks of the Shtil-1's second stage: UDMH in front, N2O4 behind, one common bulkhead. Units mm, vehicle frame.

The front bulkhead is a deep conical niche that takes the third stage's engine and the payload; the aft bulkhead is shared with the first stage's oxidizer tank
and carries a round recess for the engine, whose units stand inside that tank (Russian Wikipedia on the R-29RM; colour cutaway). The waffle
pattern of the shells is stated and drawn, the tanks are empty and bare as there. Its pitch, the frames and the weld zones are taken from a recovered piece of the
first stage (src/waffle.py) and counted from the common bulkhead; the welds' stations and the plates' thicknesses are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "shtil_1_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from shtil_frame import COMMON_2, JOINT_12, JOINT_23, R, RACEWAYS, RI, Dome, around, clear_of, closed, component, fit, ring, screws, turned
from waffle import BAY, EXTRA, RIBS, extra, frames, lands, rib, ring_ribs, rings

T = 6.0
NICHE = ((3180.0, 925.0), (4560.0, 560.0))      # tank side of the niche's cone: its edge at the wall and the start of its round end
NICHE_X = 6.0                                   # thickness along X: the plate lies in front of the tank side
NOSE = Dome(4838.0, 4560.0, 560.0)              # round end of the niche, tank side
COMMON = Dome(COMMON_2[1], COMMON_2[0], RI)
RIM, X_RIM, X_DOME = 565.0, 7828.0, 7500.0      # engine recess: radius, open end, start of its round end
RECESS = Dome(7092.0, X_DOME, RIM)              # tank side of the round end; the plate lies behind it
AFT_EDGE = (7470.0, 940.0)                      # where the ring-shaped aft bulkhead meets the wall
R_SUMP = 70.0
FRAMES_FUEL, FRAMES_OX = [COMMON_2[0] - BAY * i for i in (3, 2, 1)], [COMMON_2[0] + BAY * i for i in (1, 2, 3, 4)]
WELDS_FUEL, WELDS_OX = [FRAMES_FUEL[2] - 125], [FRAMES_OX[2] - 125]
RINGS_FUEL, RINGS_OX = rings(3210, 5070, FRAMES_FUEL, WELDS_FUEL), rings(5116, 7420, FRAMES_OX, WELDS_OX)
STOPS_FUEL, STOPS_OX = sorted(RINGS_FUEL + FRAMES_FUEL), sorted(RINGS_OX + FRAMES_OX)


def behind():
    """Everything behind the front face of the aft bulkhead's cone, to cut parts that stand on it."""
    face = bd.Face(bd.Wire.make_polygon([(X_RIM, RIM, 0), (*AFT_EDGE, 0), (8200, AFT_EDGE[1], 0), (8200, RIM, 0)], close=True))
    return bd.revolve(face, bd.Axis.X)


def aft_x(r):
    """Station of the aft bulkhead's front face between the recess's rim and the wall."""
    return X_RIM + (AFT_EDGE[0] - X_RIM) * (r - RIM) / (AFT_EDGE[1] - RIM)


SPEC = fit([
    ("shell", "forward_ring", "machined_steel", [ring("Ring", JOINT_23, 2934, 900, R, 2)]),
    ("shell", "forward_skirt", "shtil_teal", [ring("Skirt", 2934, 3180, RI, R, 0)]),
    ("shell", "fuel_skin", "shtil_teal", [ring("Skin", 3180, COMMON_2[0], RI, R, 0)]),
    ("shell", "oxidizer_skin", "shtil_teal", [ring("Skin", COMMON_2[0], 7424, RI, R, 0)]),
    ("shell", "aft_ring", "machined_steel", [turned("Ring", [(7424, 938), (7424, R), (JOINT_12, R), (JOINT_12, 917), (7478, 940), (7470, 940), (7470, 938)])]),
    ("shell", "niche_ring", "machined_steel", [turned("Ring", [(3156, 922), (3156, RI), (3204, RI), (3204, 938), (3180 + 14, 925), (3180, 925), (3174, 922)])]),
    ("shell", "niche_cone", "tank_alloy", [turned("Cone", [(NICHE[0][0] - NICHE_X, NICHE[0][1]), NICHE[0], NICHE[1], (NICHE[1][0] - NICHE_X, NICHE[1][1])])]),
    ("shell", "niche_end", "tank_alloy", [("contour", "End", closed(NOSE.arc(0, 560), NOSE.arc(560, 0, -NICHE_X)))]),
    ("shell", "common_bulkhead", "tank_alloy", [COMMON.plate("Common", T), ("cut_lathe", "Sump", [(5400, 0), (5800, 0), (5800, R_SUMP), (5400, R_SUMP)], 0)]),
    ("shell", "aft_bulkhead", "tank_alloy", [turned("Cone", [(X_RIM, RIM), AFT_EDGE, (AFT_EDGE[0] + 8, AFT_EDGE[1]), (X_RIM + 8, RIM)])]),
    ("shell", "engine_recess", "tank_alloy", [("contour", "Recess", closed(RECESS.arc(0, RIM), (X_RIM, RIM), (X_RIM, RIM - 8), (X_DOME + 8, RIM - 8), RECESS.arc(RIM - 8, 0, 8)))]),
    ("shell", "engine_load_frame", "machined_steel", [turned("Frame", [(X_RIM - 60, 545), (X_RIM - 60, 557), (X_RIM, 557), (X_RIM, 610), (X_RIM + 34, 610), (X_RIM + 34, 500), (X_RIM + 14, 500), (X_RIM + 14, 545)])]),
    ("structure", "fuel_ribs", "tank_alloy", [("part", "Rib", rib, 3210, 5070, STOPS_FUEL, WELDS_FUEL)]),
    ("structure", "oxidizer_ribs", "tank_alloy", [("part", "Rib", rib, 5125, 7420, STOPS_OX, WELDS_OX)]),
    ("structure", "fuel_weld_ribs", "tank_alloy", [("part", "Rib", extra, STOPS_FUEL, WELDS_FUEL)]),
    ("structure", "oxidizer_weld_ribs", "tank_alloy", [("part", "Rib", extra, STOPS_OX, WELDS_OX)]),
    ("structure", "fuel_ring_ribs", "tank_alloy", [ring_ribs("Rings", RINGS_FUEL)]),
    ("structure", "oxidizer_ring_ribs", "tank_alloy", [ring_ribs("Rings", RINGS_OX)]),
    ("structure", "fuel_frames", "tank_alloy", frames(FRAMES_FUEL)),
    ("structure", "oxidizer_frames", "tank_alloy", frames(FRAMES_OX)),
    ("structure", "fuel_weld_land", "tank_alloy", [lands("Land", WELDS_FUEL)]),
    ("structure", "oxidizer_weld_land", "tank_alloy", [lands("Land", WELDS_OX)]),
    ("structure", "skirt_frame", "anodised_alu", [ring("Frame", 3040, 3060, 905, RI, 1)]),
    ("structure", "recess_ribs", "tank_alloy", [("tiles", "Rib", closed(RECESS.arc(120, 530, 8.02), RECESS.arc(530, 120, 20)), [(7000, -2.5), (7400, -2.5), (7400, 2.5), (7000, 2.5)], 1)]),
    ("fasteners", "forward_screws", "fastener", [screws("Front", 2920)]),
    ("fasteners", "niche_screws", "fastener", [screws("Niche", 3180)]),
    ("fasteners", "aft_screws", "fastener", [screws("Aft", 7446)]),
    ("fasteners", "load_frame_bolts", "fastener", [("hex_circle", "Bolts", (X_RIM + 39, 0, 0), (1, 0, 0), 590, 16, 10, 36)]),
], {"niche_cone": ["niche_ring"], "engine_load_frame": ["aft_bulkhead", "engine_recess"]})
REPEATS = {"fuel_ribs": RIBS, "oxidizer_ribs": RIBS, "fuel_weld_ribs": EXTRA, "oxidizer_weld_ribs": EXTRA, "recess_ribs": (24, 0), "forward_screws": (72, 2.5), "niche_screws": clear_of(around(72, 2.5), [(p, 7.6) for p in RACEWAYS]), "aft_screws": (72, 2.5)}
WHOLE = set()
PREFIX = "s2_"


@glb("../GLB/stage2_tanks.glb", tolerance=0.8, angle=12)
@stl("../STL/stage2_tanks.stl")
@step("../STEP/stage2_tanks.step")
def stage2_tanks():
    return component("propellant_tanks", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    stage2_tanks()
