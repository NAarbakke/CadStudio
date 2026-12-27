# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Aft skirt of the Sarmat's second stage, from the tanks to the plane where the stages part. Units mm, missile frame.

Photographs show the two black bands round it and their breaks, the upright black strip beside each raceway and three small ports. That the stages are parted by a
pyrotechnic frame is stated for the maker's designs; where the joint lies is not. Here it is just behind the thin black band. Frames and ribs are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_x_29_sarmat")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from sarmat_frame import R, R_FRM, R_STR, RI, S2_AFT, SEPARATION, V, bars, clear_of, around, component, discs, fit, patch, ring, screws, sector

VERNIER_FRAME = (8930.0, 9070.0)
THICK, THIN = (8665.0, 8845.0), (9745.0, 9865.0)
ARCS = [(-60, 60), (84, 128), (138, 222), (-128, -84)]      # view angles the bands cover, between the raceways and the breaks


def bands():
    return [sector(x0, x1, R, R + 1.5, 180 - b, 180 - a) for x0, x1 in (THICK, THIN) for a, b in ARCS]


SMALL = [(x, s * 52.0) for x in (7650.0, 8450.0, 9300.0) for s in (1, -1)]
SPEC = fit([
    ("structure", "aft_skin", "body_white", [ring("Skin", S2_AFT, SEPARATION, RI, R, 1)]),
    ("structure", "aft_frames", "machined_steel", [ring("Front", S2_AFT, S2_AFT + 40, R_FRM, RI, 2), ring("Vernier", *VERNIER_FRAME, R_FRM, RI, 2), ring("Middle", 9440, 9470, R_FRM, RI, 2), ring("Aft", SEPARATION - 50, SEPARATION, R_FRM, RI, 2)]),
    ("structure", "aft_ribs", "anodised_alu", [bars(f"Rib{i}", a, b, R_STR, RI, 24) for i, (a, b) in enumerate(((S2_AFT + 40, VERNIER_FRAME[0]), (VERNIER_FRAME[1], 9440), (9470, SEPARATION - 50)))]),
    ("structure", "separation_charge", "copper", [ring("Charge", SEPARATION - 34, SEPARATION - 6, R_FRM - 14, R_FRM, 2)]),
    ("structure", "separation_clips", "machined_steel", [("pin_circle", "Clips", (SEPARATION - 58, 0, 0), (1, 0, 0), R_FRM + 12, 18, 16, 1)]),
    ("exterior", "black_bands", "satin_black", [("part", "Bands", bands)]),
    ("exterior", "black_strips", "satin_black", [patch("Strips", 8440, 450, 130, [-59, 59], 1.5)]),
    ("exterior", "small_ports", "dark_steel", [("part", "Ports", discs, SMALL, 110, 5)]),
    ("fasteners", "aft_screws", "fastener", [screws("Front", S2_AFT + 20, R + 1.5), screws("Aft", SEPARATION - 20, R + 1.5)]),
], {})
GAPS = [(p, 5.5) for p in (-72, 72)] + [(133, 8), (-133, 8), (60, 14), (-60, 14)]
REPEATS = {"aft_ribs": (48, 3.75), "separation_clips": (48, 0), "aft_screws": clear_of(around(72, 2.5), GAPS)}
WHOLE = set()
PREFIX = "s2_"


@glb("../GLB/stage2_aft.glb", tolerance=0.8, angle=12)
@stl("../STL/stage2_aft.stl")
@step("../STEP/stage2_aft.step")
def stage2_aft():
    return component("aft_section", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    stage2_aft()
