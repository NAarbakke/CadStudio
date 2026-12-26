# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Forward section of Rockot's first stage, which the second stage's engines stand in. Units mm, vehicle frame.

The separation plane is taken at the skin line drawn at x = 11,720 (Figure 2-1 of the user's guide). The verniers of the second stage fire
through four hatches here (guide 2.1.2); two launch photographs put these 36 degrees off the body axes and about 1,100 behind that line, and the drawing
shows the plate that turns the exhaust outwards. Stringers, frames, locks and hatch rims are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "rockot_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from rockot_frame import PADS, R, R_FRM, R_STR, RI, S1_JOINT, SEPARATION, V, around, bars, clear_of, component, fit, frames, opening, patch, ring, screws, shoes, slab

HATCHES = [36.0, 126.0, 216.0, 306.0]           # view angles
HATCH = (12862.0, 190.0, 226.0)                 # station, length and width
HATCH_AT = [V(phi) % 360 for phi in HATCHES]
TROUGH = [(12700, 874), (12975, 1239.3), (12975, 1260), (12790, 1260), (12700, 1010)]
HOLLOW = [(12690, 877), (12690, 1300), (13000, 1300), (13000, 1289)]
CLEAR = [(phi, 7) for phi in HATCHES]
PADS_CLEAR = [(p, 6.5) for p in PADS]
SPEC = fit([
    ("shell", "skin", "band_ivory", [ring("Skin", SEPARATION, S1_JOINT, RI, R, 1), opening("Hatches", *HATCH, HATCHES, 20)]),
    ("shell", "separation_ring", "machined_steel", [ring("Ring", SEPARATION, SEPARATION + 50, 1226, RI, 1)]),
    ("shell", "aft_ring", "machined_steel", [ring("Ring", S1_JOINT - 45, S1_JOINT, R_FRM, RI, 2)]),
    ("shell", "stringers", "anodised_alu", [bars("Stringer", 12112, S1_JOINT - 45, R_STR, RI, 26)]),
    ("shell", "frames", "anodised_alu", frames("Frame", (12330, 12590), 22)),
    ("vernier_hatches", "hatch_rims", "machined_steel", [patch("Rims", HATCH[0], HATCH[1] + 90, HATCH[2] + 90, HATCHES, 4, 0, 40), opening("Openings", *HATCH, HATCHES, 20)]),
    ("vernier_hatches", "exhaust_deflectors", "hot_alloy", [("fins", "Trough", TROUGH, 220, 1), ("cut_fins", "Hollow", HOLLOW, 206, 1), ("cut_part", "Skin", slab, 12600, 13100, RI, 1300, 9)]),
    ("separation", "lock_covers", "machined_steel", [patch("Cover", SEPARATION, 76, 130, 180, 9, 0, 12)]),
    ("separation", "lock_bolts", "fastener", [("pin_row", "Bolts", (SEPARATION - 22, R + 9.5, -44), (0, 0, 44), 3, (0, 1, 0), 14, 5), ("pin_row", "BoltsAft", (SEPARATION + 22, R + 9.5, -44), (0, 0, 44), 3, (0, 1, 0), 14, 5)]),
    ("exterior", "guide_shoes", "dark_steel", [("part", "Shoes", shoes, (S1_JOINT - 345, S1_JOINT, 92.0))]),
    ("exterior", "front_screws", "fastener", [screws("Front", SEPARATION + 60)]),
    ("exterior", "aft_screws", "fastener", [screws("Aft", S1_JOINT - 20)]),
    ("exterior", "frame_rivets", "machined_steel", [screws("Row", 12590, R, 9)]),
], {"lock_bolts": ["lock_covers"]})
OUTSIDE = [(-22, 4), (-58.7, 4), (0, 11), (180, 11), (-90, 9), (-39, 6)]      # conduits, retro rockets, panel, cable box
REPEATS = {"stringers": clear_of(around(48, 3.75), CLEAR), "exhaust_deflectors": HATCH_AT, "lock_covers": (8, 0), "lock_bolts": (8, 0),
           "front_screws": clear_of(around(72, 2.5), OUTSIDE), "aft_screws": clear_of(around(72, 2.5), [*PADS_CLEAR, *OUTSIDE]), "frame_rivets": clear_of(around(72, 2.5), OUTSIDE)}
WHOLE = {"exhaust_deflectors"}
PREFIX = "s1_"


@glb("../GLB/stage1_forward.glb", tolerance=0.8, angle=12)
@stl("../STL/stage1_forward.stl")
@step("../STEP/stage1_forward.step")
def stage1_forward():
    return component("forward_section", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    stage1_forward()
