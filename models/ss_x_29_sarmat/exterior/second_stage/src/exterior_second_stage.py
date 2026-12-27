# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Outside of the Sarmat's second stage: a solid body, nothing inside. Units mm, missile frame.

As launched in May 2026: the ministry's film shows two dark seams, where the missile of 2022 has black bands, two small ports with a light centre and a thin dark
stroke behind them. The three small ports on each side come from the pictures of 2022; in 2026 they are painted over. The joint with the first stage is
taken to lie just behind the rear seam. Rims, screws and the lengths of the raceway covers are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_x_29_sarmat")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from sarmat_frame import GREY_END, R, RACEWAYS, SEPARATION, V, around, component, discs, plate, port_rims, port_screws, raceway_flanges, raceway_nose, raceway_run, raceway_screws, screws, sector, turned
from stage2_aft import SMALL

ROUND = [(6400.0, 150.0), (6830.0, 150.0)]      # round ports
DOT = [(6270.0, -155.0)]
X0, X1 = GREY_END + 20, SEPARATION - 10         # raceway
NOSE = 110.0                                    # length of its sloped front end
IN = -14.0                                      # painted and set-in parts go this deep into the body
SEAMS = [(8720.0, 8780.0), (9792.0, 9828.0)]
ARCS = [(-65, 65), (79, 281)]                   # view angles the seams cover: they stop at the raceways


def seams(h):
    return [sector(x0, x1, R + IN, R + h, 180 - b, 180 - a) for x0, x1 in SEAMS for a, b in ARCS]


def stroke(h):
    return plate(7370, 950, 34, [142], h, IN, 0, R)


SPEC = [
    ("body", "body", "upper_grey", [turned("Body", [(GREY_END, 0), (SEPARATION, 0), (SEPARATION, R), (GREY_END, R)], 3), ("cut_part", "Seams", seams, 20), ("cut_part", "Stroke", stroke, 20),
                                    ("cut_part", "RoundPorts", discs, ROUND, 84, 20, IN), ("cut_part", "SmallPorts", discs, SMALL + DOT, 96, 20, IN)]),
    ("marks", "seams", "satin_black", [("part", "Seams", seams, -5)]),
    ("marks", "stroke", "satin_black", [("part", "Stroke", stroke, -3)]),
    ("ports", "round_port_centres", "marking_white", [("part", "Centres", discs, ROUND, 84, 1, IN)]),
    ("ports", "round_port_rings", "lid_grey", [("part", "Rings", port_rims, ROUND, 84, 7, 46)]),
    ("ports", "round_port_screws", "fastener", [("part", "Heads", port_screws, ROUND, 134)]),
    ("ports", "small_ports", "lid_grey", [("part", "Ports", discs, SMALL + DOT, 96, -4, IN)]),
    ("ports", "small_port_rims", "upper_grey", [("part", "Rims", port_rims, SMALL + DOT, 96, 6, 13)]),
    ("raceways", "raceway_covers", "upper_grey", [("part", "Covers", raceway_run, X0 + NOSE, X1)]),
    ("raceways", "raceway_noses", "upper_grey", [("part", "Nose", raceway_nose, X0, X0 + NOSE - 3)]),
    ("raceways", "raceway_flanges", "lid_grey", [("part", "Flanges", raceway_flanges, X0, X1)]),
    ("raceways", "raceway_screws", "fastener", [("part", "Heads", raceway_screws, X0, X1)]),
    ("fasteners", "aft_screws", "fastener", [screws("Aft", SEPARATION - 22)]),
]
PAIR = [V(phi) for phi in RACEWAYS]
JOINT = [a for a in around(72, 2.5) if any(lo + 1 < (180 - a - lo) % 360 + lo < hi - 1 for lo, hi in ARCS)]     # clear of the raceways
REPEATS = {"raceway_covers": PAIR, "raceway_noses": PAIR, "raceway_flanges": PAIR, "raceway_screws": PAIR, "aft_screws": JOINT}
PREFIX = "s2_"


@glb("../GLB/exterior_second_stage.glb", tolerance=0.8, angle=12)
@stl("../STL/exterior_second_stage.stl")
@step("../STEP/exterior_second_stage.step")
def exterior_second_stage():
    return component("second_stage", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    exterior_second_stage()
