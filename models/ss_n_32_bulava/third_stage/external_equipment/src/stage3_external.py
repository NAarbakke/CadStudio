# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Outside of the Bulava's third stage: coat, cable covers and screw rows. Units mm, missile frame.

The dark coat follows photographs of launches from submarines in service; TEST_SPEC has the checks of the flight tests, after launch
photographs and the drawing of 19.12.2010. Cable covers and screws are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_n_32_bulava")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from bulava_exterior import external_equipment
from bulava_frame import FRONT_END, SEP_23, component

SCREWS = (FRONT_END + 24, 3760, 4140, SEP_23 - 24)
SPEC, REPEATS = external_equipment(FRONT_END, SEP_23, SCREWS)
TEST_SPEC, TEST_REPEATS = external_equipment(FRONT_END, SEP_23, SCREWS, checks=True)
PREFIX = "s3_"


@glb("../GLB/stage3_external.glb", tolerance=0.8, angle=12)
@stl("../STL/stage3_external.stl")
@step("../STEP/stage3_external.step")
def stage3_external():
    return component("external_equipment", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    stage3_external()
