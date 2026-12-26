# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Load-bearing interstage round the Breeze-KM. Units mm, vehicle frame.

It carries the equipment compartment, the fairing and the payload; the Breeze-KM hangs inside and runs out on rollers along rails (Figure 2-2 of
the user's guide draws the rollers, the rails and the shoe halves). Black outside in all launch photographs, with a pair of pale
covers near its aft edge. The number of stringers, frames, locks and pushers is assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "rockot_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from rockot_frame import EQ_END, PADS, R, RI, UPPER_JOINT, around, bars, clear_of, component, frames, patch, ring, screws, shoes

R_STRINGER, R_FRAME, R_RAIL = 1222.0, 1205.0, 1196.0    # inner radii; the rollers run on the rails' inner faces
RAIL = (EQ_END + 60, 8850.0)
FRAMES = (7640.0, 8020.0, 8400.0, 8780.0, 9120.0)
PADS_CLEAR = [(p, 6.5) for p in PADS]
SPEC = [
    ("shell", "skin", "case_black", [ring("Skin", EQ_END, UPPER_JOINT, RI, R, 1)]),
    ("shell", "front_ring", "machined_steel", [ring("FrontRing", EQ_END, EQ_END + 40, R_FRAME, RI, 2)]),
    ("shell", "aft_ring", "machined_steel", [ring("AftRing", UPPER_JOINT - 50, UPPER_JOINT, R_RAIL, RI, 2)]),
    ("shell", "stringers", "anodised_alu", [bars("Stringer", EQ_END + 40, UPPER_JOINT - 50, R_STRINGER, RI, 26)]),
    ("shell", "frames", "anodised_alu", frames("Frame", FRAMES, 24, R_FRAME, R_STRINGER)),
    ("separation", "guide_rails", "polished_steel", [bars("Rail", *RAIL, R_RAIL, R_FRAME, 70)]),
    ("separation", "pyro_locks", "brass", [("box", "Body", (UPPER_JOINT - 60, R_RAIL - 28.4, 0), (120, 56, 60)), ("axial_pins", "Bolt", UPPER_JOINT - 140, R_RAIL - 28, 32, 44, 1)]),
    ("separation", "spring_pushers", "polished_steel", [("axial_pins", "Barrel", UPPER_JOINT - 110, 1152, 60, 220, 1), ("box", "Foot", (UPPER_JOINT - 25, 1175.3, 0), (50, 40, 80))]),
    ("exterior", "guide_shoes", "dark_steel", [("part", "Shoes", shoes, (9023.0, UPPER_JOINT, 92.0))]),
    ("exterior", "service_covers", "conduit_tan", [patch(f"Cover{i}", 8965, 230, 130, phi, 4, 0, 12) for i, phi in enumerate((-33, -18))]),
    ("exterior", "access_doors", "satin_black", [patch(f"Door{i}", 8250, 420, 380, phi, 3, 0, 40) for i, phi in enumerate((38, 218))]),
    ("exterior", "front_screws", "fastener", [screws("Front", EQ_END + 20)]),
    ("exterior", "aft_screws", "fastener", [screws("Aft", UPPER_JOINT - 20)]),
    ("exterior", "frame_rivets", "dark_steel", [screws(f"Row{i}", x, R, 9) for i, x in enumerate(FRAMES[:-1])]),
]
REPEATS = {"stringers": (48, 3.75), "guide_rails": (4, 0), "pyro_locks": (8, 22.5), "spring_pushers": (4, 45),
           "front_screws": around(72, 2.5), "aft_screws": clear_of(around(72, 2.5), PADS_CLEAR), "frame_rivets": clear_of(around(72, 2.5), [(38, 10), (218, 10), *PADS_CLEAR])}
WHOLE = {"pyro_locks", "spring_pushers", "guide_rails"}
PREFIX = "interstage_"


@glb("../GLB/interstage.glb", tolerance=0.8, angle=12)
@stl("../STL/interstage.stl")
@step("../STEP/interstage.step")
def interstage():
    return component("interstage", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    interstage()
