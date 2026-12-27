# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""White paint on the DF-ZF. Units mm, vehicle frame.

SPEC is the live round shown by Chinese state television: three small white squares on a side. Two stand where the parade vehicle has its small
round covers, the third further aft; only one side is visible, the other is assumed to match. PARADE_SPEC is the large lettering of the parades.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "df_zf_hgv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from df_zf_frame import component, mirrored, on_top, raised

SQUARE = 100.0
SQUARES = [(3700.0, 172.0), (3728.0, 378.0), (4330.0, 392.0)]           # station, distance from the middle
TEXT_MID, TEXT_SIZE, CLIMB = (2665.0, 262.0), (1075.0, 270.0), 0.065    # middle of the lettering; length and height on the skin; the line rises aft


def squares():
    out = []
    for x, y in SQUARES:
        plane = on_top(x, y)
        out += raised(plane * bd.Box(SQUARE, SQUARE, 60), plane.z_dir)
    return mirrored(out)


def letters(side):
    """Lettering on one side (1 starboard, -1 port), projected on the skin; on both sides it reads from left to right."""
    at = on_top(*TEXT_MID)
    n = bd.Vector(0, side * at.z_dir.Y, at.z_dir.Z).normalized()
    line = bd.Vector(-side, 0, -side * CLIMB)
    plane = bd.Plane(origin=(at.origin.X, side * at.origin.Y, at.origin.Z), x_dir=line - n * line.dot(n), z_dir=n)
    face = bd.Text("DF-17", font_size=300, font="Arial", font_style=bd.FontStyle.BOLD, align=(bd.Align.CENTER, bd.Align.CENTER))
    size = face.bounding_box().size
    face = bd.scale(face, by=(TEXT_SIZE[0] / size.X, TEXT_SIZE[1] / size.Y, 1))
    return raised(plane * bd.Pos(0, 0, -100) * bd.extrude(face, amount=220, dir=(0, 0, 1)), n)


SPEC = [(None, "squares", "df17_white", [("part", "Squares", squares)])]
PARADE_SPEC = [(None, "lettering_starboard", "df17_white", [("part", "Letters", letters, 1)]), (None, "lettering_port", "df17_white", [("part", "Letters", letters, -1)])]
PREFIX = "paint_"


@glb("../GLB/markings.glb", tolerance=0.3, angle=10)
@stl("../STL/markings.stl")
@step("../STEP/markings.step")
def markings():
    return component("markings", SPEC, PREFIX)


if __name__ == "__main__":
    markings()
