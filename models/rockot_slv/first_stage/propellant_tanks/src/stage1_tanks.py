# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Tanks of Rockot's first stage: N2O4 in front, UDMH behind, one common bulkhead. Units mm, vehicle frame.

Figure 2-1 of the user's guide shows the front bulkhead sunk into a cone for the second stage's nozzle, the common and the aft bulkhead domed aft,
the stringers and three frames. The tanks are empty, with bare metal inside; filled to the skins they would hold about 72 t, some 10 % less than the
real stage needs (profile/README.md). Plate thicknesses, the spacing of the other frames and the number of stringers are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "rockot_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from rockot_frame import PADS, R, R_FRM, R_STR, RI, S1_JOINT, TAIL, Dome, around, bars, clear_of, component, frames, ring, screws, shoes, steps, turned, wall

T = 10.0
COMMON, AFT = Dome(20287.0, 19736.0), Dome(27299.0, 26627.0)
FRONT = [(13110.0, RI), (13064.0, 1224.0), (13040.0, 1190.0), (13034.0, 1150.0), (13038.0, 1100.0), (13052.0, 1064.0), (13792.0, 540.0), (13792.0, 0.0)]
FRAMES_OX, FRAMES_FUEL = steps(13700, 19300, 620), steps(20420, 26000, 620)
SPEC = [
    ("shell", "oxidizer_skin", "band_ivory", [ring("Skin", S1_JOINT, COMMON.x(RI), RI, R, 1)]),
    ("shell", "fuel_skin", "band_ivory", [ring("Skin", COMMON.x(RI), 26640, RI, R, 1)]),
    ("shell", "aft_skin", "band_ivory", [ring("Skin", 26640, TAIL, RI, R, 1)]),
    ("shell", "front_bulkhead", "tank_alloy", [turned("Front", wall(FRONT, T))]),
    ("shell", "common_bulkhead", "tank_alloy", [COMMON.plate("Common", T)]),
    ("shell", "aft_bulkhead", "tank_alloy", [AFT.plate("Aft", T)]),
    ("structure", "bulkhead_rings", "machined_steel", [ring("Front", 13125, 13165, R_FRM, RI, 2), ring("Common", 19686, 19730, R_FRM, RI, 2), ring("Aft", 26580, 26622, R_FRM, RI, 2), ring("Tail", TAIL - 40, TAIL, R_FRM, RI, 2)]),
    ("structure", "oxidizer_frames", "tank_alloy", frames("Frame", FRAMES_OX, 24)),
    ("structure", "fuel_frames", "tank_alloy", frames("Frame", FRAMES_FUEL, 24)),
    ("structure", "oxidizer_stringers", "tank_alloy", [bars("Stringer", 13165, 19686, R_STR, RI, 26)]),
    ("structure", "fuel_stringers", "tank_alloy", [bars("Stringer", 19776, 26580, R_STR, RI, 26)]),
    ("structure", "aft_stringers", "tank_alloy", [bars("Stringer", 26680, TAIL - 40, R_STR, RI, 26)]),
    ("exterior", "tank_guide_shoes", "dark_steel", [("part", "Shoes", shoes, (S1_JOINT + 345, S1_JOINT, 92.0))]),
    ("exterior", "tank_front_screws", "fastener", [screws("Front", S1_JOINT + 20)]),
    ("exterior", "joint_screws", "fastener", [screws("Common", 19708), screws("Aft", 26601), screws("Tail", TAIL - 20)]),
]
# the room in front of each bulkhead, which the feed system behind it stays out of
SPACE = [(None, "oxidizer_space", None, [("part", "Ball", COMMON.ball)]), (None, "fuel_space", None, [("part", "Ball", AFT.ball)])]
CONDUIT = [(-22, 4), (0, 11), (180, 11)]
REPEATS = {"oxidizer_stringers": (48, 3.75), "fuel_stringers": (48, 3.75), "aft_stringers": (48, 3.75), "tank_front_screws": clear_of(around(72, 2.5), [*CONDUIT, *((p, 6.5) for p in PADS)]), "joint_screws": clear_of(around(72, 2.5), CONDUIT[:1])}
WHOLE = set()
PREFIX = "s1_"


@glb("../GLB/stage1_tanks.glb", tolerance=0.8, angle=12)
@stl("../STL/stage1_tanks.stl")
@step("../STEP/stage1_tanks.step")
def stage1_tanks():
    return component("propellant_tanks", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    stage1_tanks()
