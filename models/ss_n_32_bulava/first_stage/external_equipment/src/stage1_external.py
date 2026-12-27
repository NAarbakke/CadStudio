# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Outside of the Bulava's first stage: dark coat, cable covers and screw rows. Units mm, missile frame. The stage is dark in both
paints: in service, and in the drawing of 19.12.2010 and most photographs of the flight tests. Cable covers and screws are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_n_32_bulava")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from bulava_exterior import external_equipment
from bulava_frame import CASE_END, SEP_12, component

SPEC, REPEATS = external_equipment(SEP_12, CASE_END, (SEP_12 + 24, 8740, CASE_END - 24))
PREFIX = "s1_"


@glb("../GLB/stage1_external.glb", tolerance=0.8, angle=12)
@stl("../STL/stage1_external.stl")
@step("../STEP/stage1_external.step")
def stage1_external():
    return component("external_equipment", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    stage1_external()
