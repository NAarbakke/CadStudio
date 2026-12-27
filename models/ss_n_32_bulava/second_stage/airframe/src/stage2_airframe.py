# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Skirts of the Bulava's second stage in front of and behind its wound motor case: skin, joint frames, stringers and joint bolts. Units mm,
missile frame. The joints are read from the section of 19.12.2010, everything inside the skin is assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_n_32_bulava")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from bulava_frame import component
from solid_stage import S2, airframe

SPEC, REPEATS = airframe(S2)
PREFIX = "s2_"


@glb("../GLB/stage2_airframe.glb", tolerance=0.8, angle=12)
@stl("../STL/stage2_airframe.stl")
@step("../STEP/stage2_airframe.step")
def stage2_airframe():
    return component("airframe", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    stage2_airframe()
