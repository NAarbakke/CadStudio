# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Tanks of the Sarmat's second stage: UDMH in front, N2O4 behind, one common bulkhead, the engine sunk into the rear tank. Units mm, missile frame.

The front edge stands under the first support belt and the rear edge under the thick black band. Load-bearing tanks with common bulkheads and sunk engines
are what the sources tell of the maker's designs; the order of the propellants follows its published layout of 2005. The domes, the shape of the engine's
recess, the ribs and all thicknesses are assumed. Room for about 21 t (profile/README.md).
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_x_29_sarmat")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from sarmat_frame import BELTS, GREY_END, R, R_FILL, R_FRM, R_STR, RI, S2_AFT, Dome, bars, closed, component, frames, ring, screws, turned

T = 10.0
EDGE = BELTS[0]
FRONT, COMMON = Dome(5430.0, EDGE), Dome(7010.0, 6450.0)
R_POCKET = 780.0
POCKET = Dome(7690.0, 8130.0, R_POCKET)         # recess of the engine
CONE = ((8130.0, R_POCKET), (8730.0, RI))       # tank side of the rear bulkhead's cone
R_LINE = 66.0                                   # fuel line through the rear tank


def cone_x(r):
    """Station of the cone's tank side at radius r."""
    (x0, r0), (x1, r1) = CONE
    return x0 + (r - r0) / (r1 - r0) * (x1 - x0)


SPEC = [
    ("shell", "front_skirt", "body_white", [ring("Skin", GREY_END, EDGE, RI, R, 1)]),
    ("shell", "fuel_skin", "body_white", [ring("Skin", EDGE, 6450, RI, R, 1)]),
    ("shell", "oxidizer_skin", "body_white", [ring("Skin", 6450, S2_AFT, RI, R, 1)]),
    ("shell", "front_bulkhead", "tank_silver", [FRONT.plate("Front", T)]),
    ("shell", "common_bulkhead", "tank_silver", [COMMON.plate("Common", T)]),
    ("shell", "aft_bulkhead", "tank_silver", [turned("Cone", [*CONE, (CONE[1][0] + T, CONE[1][1]), (CONE[0][0] + T, CONE[0][1])])]),
    ("shell", "engine_recess", "tank_silver", [POCKET.plate("Recess", T)]),
    ("structure", "bulkhead_frames", "machined_steel", [ring("FrontA", GREY_END, GREY_END + 40, R_FRM, RI, 2), ring("Front", EDGE + 12, EDGE + 52, R_FRM, RI, 2), ring("Common", 6462, 6502, R_FRM, RI, 2)]),
    ("structure", "tank_frames", "anodised_alu", frames("Frame", (6760, 7060, 7360, 7660, 7960, 8260))),
    ("structure", "skirt_ribs", "anodised_alu", [bars("Rib", GREY_END + 40, EDGE - 40, R_STR, RI, 24)]),
    ("structure", "fuel_ribs", "anodised_alu", [bars("Rib", EDGE + 52, 6400, R_STR, RI, 24)]),
    ("structure", "oxidizer_ribs", "anodised_alu", [bars("Rib", 6502, 8660, R_STR, RI, 24)]),
    ("structure", "fuel_line", "polished_steel", [ring("Line", COMMON.x(R_LINE) + T + 0.1, POCKET.x(R_LINE) - 0.1, R_LINE - 10, R_LINE, 0), ring("UpperFlange", 7040, 7056, R_LINE, R_LINE + 26, 2), ring("LowerFlange", 7640, 7656, R_LINE, R_LINE + 26, 2)]),
    ("propellant", "fuel_volume", "fuel_yellow", [("contour", "Fuel", closed(FRONT.arc(0, R_FILL, T), COMMON.arc(R_FILL, 0)))]),
    ("propellant", "oxidizer_volume", "oxidizer_red", [("contour", "Oxidizer", closed(COMMON.arc(R_LINE + 28, R_FILL, T), (cone_x(R_FILL), R_FILL), POCKET.arc(R_POCKET, R_LINE + 28)))]),
    ("fasteners", "tank_screws", "fastener", [screws("Front", GREY_END + 20), screws("Belt", EDGE - 170), screws("Common", 6482)]),
]
REPEATS = {"skirt_ribs": (48, 3.75), "fuel_ribs": (48, 3.75), "oxidizer_ribs": (48, 3.75), "tank_screws": (72, 2.5)}
WHOLE = {"fuel_line"}
PREFIX = "s2_"


@glb("../GLB/stage2_tanks.glb", tolerance=0.8, angle=12)
@stl("../STL/stage2_tanks.stl")
@step("../STEP/stage2_tanks.step")
def stage2_tanks():
    return component("propellant_tanks", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    stage2_tanks()
