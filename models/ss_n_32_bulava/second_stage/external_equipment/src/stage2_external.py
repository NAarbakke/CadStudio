# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Outside of the Bulava's second stage: coat, cable covers and screw rows. Units mm, missile frame.

The dark coat follows photographs of launches from submarines in service; TEST_SPEC has the checks of the flight tests, after launch
photographs and the drawing of 19.12.2010. Cable covers and screws are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_n_32_bulava")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from bulava_exterior import external_equipment
from bulava_frame import SEP_12, SEP_23, component

SCREWS = (SEP_23 + 24, 5440, 6910, SEP_12 - 24)
SPEC, REPEATS = external_equipment(SEP_23, SEP_12, SCREWS)
TEST_SPEC, TEST_REPEATS = external_equipment(SEP_23, SEP_12, SCREWS, checks=True)
PREFIX = "s2_"


@glb("../GLB/stage2_external.glb", tolerance=0.8, angle=12)
@stl("../STL/stage2_external.stl")
@step("../STEP/stage2_external.step")
def stage2_external():
    return component("external_equipment", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    stage2_external()
