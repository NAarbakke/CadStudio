# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Front skirt of Rockot's second stage, between the upper composite and the tanks. Units mm, vehicle frame.

Figure 2-1 of the user's guide draws its two frame lines at x = 9,890 and 9,931 and the stringers of the tanks behind it. Number of
stringers, frames and fasteners assumed; the skin line at x = 10,600 is where the front bulkhead of the tanks meets the skin.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "rockot_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from rockot_frame import PADS, R, R_STR, RI, S2_FRAME, UPPER_JOINT, around, bars, clear_of, component, fit, frames, patch, ring, screws
from stage2_external import SPEC as OUTSIDE

END = 10600.0
FRONT = UPPER_JOINT + 50
PADS_CLEAR = [(p, 6.5) for p in PADS]
COVER_CLEAR = [(-82, 15), (-58.7, 4)]           # red cover and conduit (external_equipment)
SPEC = fit([
    ("shell", "skirt_skin", "band_ivory", [ring("Skin", UPPER_JOINT, END, RI, R, 1)]),
    ("shell", "front_ring", "machined_steel", [ring("FrontRing", UPPER_JOINT, FRONT, 1196, RI, 2)]),
    ("shell", "main_frame", "machined_steel", [ring("Web", S2_FRAME[0], S2_FRAME[1], 1150, RI, 2)]),
    ("shell", "frames", "anodised_alu", frames("Frame", (9650, 10160, 10400), 22)),
    ("shell", "front_stringers", "anodised_alu", [bars("Stringer", FRONT, S2_FRAME[0], R_STR, RI, 26)]),
    ("shell", "aft_stringers", "anodised_alu", [bars("Stringer", S2_FRAME[1], END, R_STR, RI, 26)]),
    ("joint", "lock_strikers", "brass", [("box", "Striker", (UPPER_JOINT + 40, 1169.0, 0), (80, 53, 56)), ("axial_pins", "Nut", UPPER_JOINT + 90, 1169.4, 30, 20, 1)]),
    ("joint", "spring_seats", "dark_steel", [("box", "Seat", (UPPER_JOINT + 12, 1161.2, 0), (24, 68, 76))]),
    ("exterior", "frame_line", "polished_alloy", [ring("Line", S2_FRAME[0], S2_FRAME[1], R, R + 1.5, 0)]),
    ("exterior", "service_doors", "band_ivory", [patch(f"Door{i}", 10250, 420, 360, phi, 3, 0, 40) for i, phi in enumerate((8, 188))]),
    ("exterior", "front_screws", "fastener", [screws("Front", UPPER_JOINT + 20)]),
    ("exterior", "aft_screws", "fastener", [screws("Aft", END - 20)]),
    ("exterior", "frame_rivets", "machined_steel", [screws(f"Row{i}", x, R, 9) for i, x in enumerate((9650, 10400))]),
], {"frame_line": ["red_cover", "cable_conduit"]}, OUTSIDE)
REPEATS = {"front_stringers": (48, 3.75), "aft_stringers": (48, 3.75), "lock_strikers": (8, 22.5), "spring_seats": (4, 45),
           "front_screws": clear_of(around(72, 2.5), PADS_CLEAR), "aft_screws": clear_of(around(72, 2.5), COVER_CLEAR), "frame_rivets": clear_of(around(72, 2.5), [*PADS_CLEAR, *COVER_CLEAR, (8, 10), (188, 10)])}
WHOLE = {"lock_strikers", "spring_seats"}
PREFIX = "s2_"


@glb("../GLB/stage2_airframe.glb", tolerance=0.8, angle=12)
@stl("../STL/stage2_airframe.stl")
@step("../STEP/stage2_airframe.step")
def stage2_airframe():
    return component("airframe", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    stage2_airframe()
