# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Outside of the grey section behind the Sarmat's fairing: a solid body, nothing inside. Units mm, missile frame.

Films of 2022 and 2026 give its length, the lighter grey, two white dots on each side with a short stroke in front of one of them, and the round cover. The two screw rows and
the screws of the cover are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_x_29_sarmat")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from sarmat_frame import FAIRING_END, GREY_END, R, around, component, discs, plate, screws, turned
from instrument_section import cover_screws

IN = -14.0                                      # painted and set-in parts go this deep into the body
DOTS = [(5010.0, p) for p in (125, 144, -125, -144)]
STROKE = 4880, 110, 26, [146, -146]
COVERS = [(5130.0, 10.0), (5130.0, -100.0)]
SPEC = [
    ("body", "body", "ring_grey", [turned("Body", [(FAIRING_END, 0), (GREY_END, 0), (GREY_END, R), (FAIRING_END, R)], 3), ("cut_part", "CoverSeats", discs, COVERS, 600, 20, IN), ("cut_part", "DotSeats", discs, DOTS, 90, 20, IN), ("cut_part", "StrokeSeats", plate, *STROKE, 20, IN, 0, R)]),
    ("details", "round_covers", "launch_grey", [("part", "Cover", discs, COVERS, 600, 5, IN)]),
    ("details", "cover_screws", "fastener", [("part", "Heads", lambda: [s for _, phi in COVERS for s in cover_screws(phi)]), ("cut_part", "Seat", discs, COVERS, 600, 5, IN)]),
    ("details", "white_dots", "marking_white", [("part", "Dots", discs, DOTS, 90, 3, IN)]),
    ("details", "white_strokes", "marking_white", [("part", "Strokes", plate, *STROKE, 3, IN, 0, R)]),
    ("details", "front_screws", "fastener", [screws("Front", FAIRING_END + 22)]),
    ("details", "aft_screws", "fastener", [screws("Aft", GREY_END - 22)]),
]
REPEATS = {"front_screws": around(72, 2.5), "aft_screws": around(72, 2.5)}
PREFIX = "grey_"


@glb("../GLB/exterior_grey_section.glb", tolerance=0.8, angle=12)
@stl("../STL/exterior_grey_section.stl")
@step("../STEP/exterior_grey_section.step")
def exterior_grey_section():
    return component("grey_section", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    exterior_grey_section()
