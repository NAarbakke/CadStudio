# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Ring between the nose fairing and the third stage, outside only: skin, joint line, coat, cable covers and screws. Units
mm, missile frame. TEST_SPEC has the checks of the flight tests. Its joints are read from the drawing of 19.12.2010; cable covers and screws are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_n_32_bulava")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from bulava_exterior import external_equipment, outer_skin
from bulava_frame import FAIRING_END, FRONT_END, component

SCREWS = (FAIRING_END + 24, FRONT_END - 24)
SPEC, REPEATS = external_equipment(FAIRING_END, FRONT_END, SCREWS)
TEST_SPEC, TEST_REPEATS = external_equipment(FAIRING_END, FRONT_END, SCREWS, checks=True)
SPEC, TEST_SPEC = (outer_skin(FAIRING_END, FRONT_END) + spec for spec in (SPEC, TEST_SPEC))
PREFIX = "front_"


@glb("../GLB/front_external.glb", tolerance=0.8, angle=12)
@stl("../STL/front_external.stl")
@step("../STEP/front_external.step")
def front_external():
    return component("external_equipment", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    front_external()
