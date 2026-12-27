# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Skin of the Bulava's second stage between its joints, with the line of the front joint. Units mm, missile frame.

Exterior model: a plain shell. The joints are read from the drawing of 19.12.2010, the thickness is assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_n_32_bulava")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from bulava_exterior import outer_skin
from bulava_frame import SEP_12, SEP_23, component

SPEC, REPEATS = outer_skin(SEP_23, SEP_12), {}
PREFIX = "s2_"


@glb("../GLB/stage2_skin.glb", tolerance=0.8, angle=12)
@stl("../STL/stage2_skin.stl")
@step("../STEP/stage2_skin.step")
def stage2_skin():
    return component("outer_skin", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    stage2_skin()
