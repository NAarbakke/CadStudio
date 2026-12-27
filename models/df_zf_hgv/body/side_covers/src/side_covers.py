# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Flush round covers on both sides of the DF-ZF. Units mm, vehicle frame.

Places and sizes were read from the side and front views of the 2025 parade; the starboard side is mirrored to port. Depth and gap are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "df_zf_hgv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from df_zf_frame import component, glider, mirrored, on_top, one

# name, station, distance from the middle, diameter
COVERS = [("large", 3680.0, 266.0, 180.0), ("upper", 3700.0, 172.0, 100.0), ("lower", 3728.0, 378.0, 100.0), ("front", 1322.0, 148.0, 50.0), ("plug", 3282.0, 362.0, 26.0)]
DEPTH, GAP = 12.0, 1.5


def bore(x, y, dia, depth):
    """Round cutter standing on the skin along its normal, from `depth` below it to well above."""
    return on_top(x, y) * bd.Pos(0, 0, (60 - depth) / 2) * bd.Cylinder(dia / 2, 60 + depth)


def covers(name):
    _, x, y, dia = next(c for c in COVERS if c[0] == name)
    return mirrored([one(bore(x, y, dia, DEPTH) & glider())])


SPEC = [(None, f"{name}_covers", "df17_green", [("part", "Covers", covers, name)]) for name, *_ in COVERS]
PREFIX = "side_"


@glb("../GLB/side_covers.glb", tolerance=0.3, angle=10)
@stl("../STL/side_covers.stl")
@step("../STEP/side_covers.step")
def side_covers():
    return component("side_covers", SPEC, PREFIX)


if __name__ == "__main__":
    side_covers()
