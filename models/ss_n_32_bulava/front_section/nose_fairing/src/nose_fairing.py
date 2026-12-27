# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Nose fairing of the Bulava, outside only: cap, shell and paint. Units mm, missile frame.

SPEC has the black coat of the missiles in service, TEST_SPEC the paint of the flight tests: orange stripes on white, black panels between
them, orange ring.

The outline is fitted to the drawing of 19.12.2010 (within 14 mm), the paint follows launch photographs. Where the cap ends, the shell's
thickness and the screws are assumed.
"""
import sys
from math import cos, sin
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_n_32_bulava")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from bulava_frame import BAND, CAP, CONE, FAIRING_END, ORANGE, component, nose_layer, nose_piece, nose_r, rod, screws, tip_layer

X = CAP + 24                                    # cap screws, square to the cone
COAT, WALL = 6.0, 20.0                          # depths under the outside: back of the paint, back of the shell


def field(x0, x1):
    """Piece of the coat between two borders of the stripes, an eighth of a turn wide."""
    return ("part", "Field", nose_piece, x0, x1, 0.0, COAT, 22.5)


def structure(cap_finish):
    return [
        ("structure", "nose_cap", cap_finish, [("contour", "Cap", tip_layer(CAP, 0.0, WALL))]),
        ("structure", "fairing_shell", "composite", [("contour", "Shell", nose_layer(CAP, FAIRING_END, COAT, WALL))]),
    ]


TEST_PAINT = [
    ("paint", "white_fields", "gelcoat_white", [field(CAP + 3, BAND)]),
    ("paint", "black_panels", "case_black", [field(BAND, ORANGE)]),
    ("paint", "orange_stripes", "stripe_signal", [field(CAP + 3, ORANGE)]),
    ("paint", "orange_ring", "stripe_signal", [("contour", "Ring", nose_layer(ORANGE, FAIRING_END, 0.0, COAT))]),
]
FASTENERS = [
    ("fasteners", "cap_screws", "fastener", [rod("Head", (X, nose_r(X)), (X - 10 * sin(CONE), nose_r(X) + 10 * cos(CONE)), [(0, 0), (0, 4.5), (1.8, 4.5), (1.8, 0)], 0)]),
    ("fasteners", "aft_screws", "fastener", [screws("Aft", FAIRING_END - 24)]),
]
REPEATS = {"cap_screws": (16, 11.25), "aft_screws": (48, 3.75)}
SPEC = structure("tile_black") + [("paint", "dark_coat", "tile_black", [("contour", "Coat", nose_layer(CAP + 3, FAIRING_END, 0.0, COAT))])] + FASTENERS
TEST_SPEC = structure("cast_alloy") + TEST_PAINT + FASTENERS
TEST_REPEATS = REPEATS | {"white_fields": (4, 45), "black_panels": (4, 45), "orange_stripes": (4, 0)}
PREFIX = "nose_"


@glb("../GLB/nose_fairing.glb", tolerance=0.8, angle=12)
@stl("../STL/nose_fairing.stl")
@step("../STEP/nose_fairing.step")
def nose_fairing():
    return component("nose_fairing", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    nose_fairing()
