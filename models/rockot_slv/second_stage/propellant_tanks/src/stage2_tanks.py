# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Tanks of Rockot's second stage: N2O4 in front, UDMH behind, one common bulkhead. Units mm, vehicle frame.

Figure 2-1 of the user's guide shows the stringers, the frame at x = 11,000, the common bulkhead domed aft and the aft bulkhead: a cone that
runs in to a domed recess for the engine. Filled to the skins they hold about 10.8 t, which fits a stage of this class. Behind the separation plane
the wall steps in, because the first stage's forward section reaches over it. Thicknesses, frames and stringer count are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "rockot_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from math import sqrt

from cad import glb, step, stl
from rockot_frame import R, R_FILL, R_FRM, R_STR, RI, SEPARATION, Dome, around, bars, clear_of, component, frames, ring, screws, turned

T = 8.0
FRONT, COMMON = Dome(10060.0, 10639.0), Dome(11597.0, 11010.0)
START, STEP, R_LOW = 10600.0, SEPARATION - 30, 1224.0       # first station; the wall steps in from here to R_LOW
CONE = ((12085.0, R_LOW - 12), (12570.0, 535.0))            # tank side of the aft bulkhead's cone
RHO = (535.0 ** 2 + 492.0 ** 2) / (2 * 492.0)               # sphere of the engine recess, apex at x = 12,078
APEX = 12078.0
R_LINE = 60.0                                               # oxidizer line through the fuel tank


def bubble(rho, r0, r1):
    """Arc on the recess's sphere (or one concentric with it) from radius r0 to r1 of the outer sphere's directions."""
    def p(r):
        k = rho / RHO
        return APEX + RHO - k * sqrt(RHO ** 2 - r * r), k * r
    return ("arc", p(r0), p((r0 + r1) / 2), p(r1))


def closed(*parts):
    """Closed profile through arcs and points, joined by lines."""
    segs, ends = [], [(p, p) if p[0] != "arc" else (p[1], p[3]) for p in parts]
    for i, p in enumerate(parts):
        if p[0] == "arc":
            segs.append(p)
        a, b = ends[i][1], ends[(i + 1) % len(parts)][0]
        if max(abs(a[0] - b[0]), abs(a[1] - b[1])) > 1e-6:
            segs.append(("line", a, b))
    return segs


def cone_x(r):
    (x0, r0), (x1, r1) = CONE
    return x0 + (r0 - r) / (r0 - r1) * (x1 - x0)


SPEC = [
    ("shell", "oxidizer_skin", "band_ivory", [ring("Skin", START, 11010, RI, R, 1)]),
    ("shell", "fuel_skin", "band_ivory", [ring("Skin", 11010, STEP, RI, R, 1)]),
    ("shell", "step_ring", "machined_steel", [turned("Ring", [(STEP - 40, 1190), (STEP + 10, R_LOW - 12), (STEP + 10, R_LOW), (SEPARATION, R_LOW), (SEPARATION, R), (STEP, R), (STEP, RI), (STEP - 40, RI)])]),
    ("shell", "aft_wall", "machined_steel", [ring("Wall", STEP + 10, 12107, R_LOW - 12, R_LOW, 1)]),
    ("shell", "front_bulkhead", "tank_silver", [FRONT.plate("Front", T)]),
    ("shell", "common_bulkhead", "tank_silver", [COMMON.plate("Common", T)]),
    ("shell", "aft_bulkhead", "tank_silver", [turned("Cone", [CONE[0], CONE[1], (CONE[1][0] + 11, CONE[1][1]), (CONE[0][0] + 11, CONE[0][1])])]),
    ("shell", "engine_recess", "tank_silver", [("contour", "Recess", closed(bubble(RHO, 0, 535), bubble(RHO - T, 535, 0)))]),
    ("shell", "thrust_ring", "machined_steel", [turned("Ring", [(12581, 560), (12612, 560), (12612, 500), (12590, 500), (12572, 528), (12581, 535)], lambda corner: 3 if corner[0] == 12612 else 0)]),
    ("structure", "tank_frames", "anodised_alu", [ring("FrameA", 10650, 10690, R_FRM, RI, 2), ring("FrameB", 10966, 11006, R_FRM, RI, 2), *frames("Frame", (10830, 11290, 11480), 22), ring("FrameC", 11890, 11912, R_FRM, R_LOW - 12, 2)]),
    ("structure", "oxidizer_stringers", "anodised_alu", [bars("Stringer", 10690, 10966, R_STR, RI, 26)]),
    ("structure", "fuel_stringers", "anodised_alu", [bars("Stringer", 11060, STEP - 40, R_STR, RI, 26)]),
    ("structure", "oxidizer_line", "polished_steel", [ring("Line", 11604.4, APEX, R_LINE - 10, R_LINE), ring("UpperFlange", 11612, 11628, R_LINE, R_LINE + 26, 2), ring("LowerFlange", 12044, 12060, R_LINE, R_LINE + 26, 2)]),
    ("propellant", "oxidizer_volume", "oxidizer_red", [("contour", "Oxidizer", closed(FRONT.arc(0, R_FILL, T), COMMON.arc(R_FILL, 0)))]),
    ("propellant", "fuel_volume", "fuel_yellow", [("contour", "Fuel", closed(COMMON.arc(R_LINE + 28, R_FILL, T), (cone_x(R_FILL), R_FILL), CONE[1], bubble(RHO, 535, R_LINE + 28)))]),
    ("fasteners", "bulkhead_screws", "fastener", [screws("Front", START + 20), screws("FrontAft", START + 70), screws("Common", 10986)]),
    ("fasteners", "tank_aft_screws", "fastener", [screws("Aft", STEP - 20)]),
    ("fasteners", "recess_bolts", "fastener", [("hex_circle", "Bolts", (12617, 0, 0), (1, 0, 0), 545, 16, 10, 48)]),
]
EXTERNAL = [(-58.7, 4), (-82, 15)]
REPEATS = {"oxidizer_stringers": (48, 3.75), "fuel_stringers": (48, 3.75), "bulkhead_screws": clear_of(around(72, 2.5), EXTERNAL), "tank_aft_screws": clear_of(around(72, 2.5), EXTERNAL)}
WHOLE = {"oxidizer_line"}
PREFIX = "s2_"


@glb("../GLB/stage2_tanks.glb", tolerance=0.8, angle=12)
@stl("../STL/stage2_tanks.stl")
@step("../STEP/stage2_tanks.step")
def stage2_tanks():
    return component("propellant_tanks", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    stage2_tanks()
