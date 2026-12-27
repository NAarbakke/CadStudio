# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Flat cable strip along the top of the Iskander's body, between the two launch bands. Units mm, missile frame.

Width, bevelled sides and the higher piece before the rear band were read from the close-up of 2016; the length of the pieces and the clips
along the edges are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_26_iskander")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from iskander_frame import FRONT_BAND, R, REAR_BAND, STRIP, component

WIDTH, BEVEL, H, H_END = 130.0, 16.0, 13.0, 19.0
START, STEP_AT, END = FRONT_BAND[2] + 3, 5905.0, REAR_BAND[0] - 3


def strip(x0, x1, h):
    """Length of the strip on +Y: bevelled sides, underside on the skin."""
    w, t = WIDTH / 2, R + h
    side = [(R - 10, -w), (R + 1, -w), (t, BEVEL - w), (t, w - BEVEL), (R + 1, w), (R - 10, w)]
    bar = bd.extrude(bd.Face(bd.Wire.make_polygon([(x0, y, z) for y, z in side], close=True)), amount=x1 - x0, dir=(1, 0, 0))
    return bar - bd.Pos((x0 + x1) / 2, 0, 0) * bd.Cylinder(R, x1 - x0 + 10, rotation=(0, 90, 0))


def run():
    xs = [START + (STEP_AT - START) / 3 * i for i in range(4)]
    return [strip(a + (1.5 if i else 0), b - 1.5, H) for i, (a, b) in enumerate(zip(xs, xs[1:]))]


def clips():
    """Small flat clips over both edges of the strip."""
    out = []
    for i in range(12):
        x = START + 90 + 160 * i
        for s in (1, -1):
            clip = bd.Pos(x, R + 2, s * (WIDTH / 2 + 8)) * bd.Box(22, 12, 15.9)
            out.append(clip - bd.Pos(x, 0, 0) * bd.Cylinder(R, 60, rotation=(0, 90, 0)))
    return out


SPEC = [
    ("strip", "covers", "iskander_olive", [("part", "Run", run)]),
    ("strip", "end_cover", "iskander_olive", [("part", "End", strip, STEP_AT, END, H_END)]),
    ("strip", "clips", "iskander_olive_dark", [("part", "Clips", clips)]),
]
REPEATS = {label: [STRIP] for _, label, _, _ in SPEC}
PREFIX = "strip_"


@glb("../GLB/cable_strip.glb", tolerance=0.3, angle=10)
@stl("../STL/cable_strip.stl")
@step("../STEP/cable_strip.step")
def cable_strip():
    return component("cable_strip", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    cable_strip()
