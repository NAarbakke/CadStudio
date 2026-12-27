# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Front closure of the 3D30 motor with its igniter, arming unit and leads, as outside shapes only. Units mm, missile frame. The section of
19.12.2010 shows an igniter on the axis; its size and all details are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_n_32_bulava")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from bulava_frame import component
from solid_stage import S1, ignition_system

SPEC, REPEATS = ignition_system(S1)
WHOLE = "all"
PREFIX = "s1_"


@glb("../GLB/stage1_ignition.glb", tolerance=0.8, angle=12)
@stl("../STL/stage1_ignition.stl")
@step("../STEP/stage1_ignition.step")
def stage1_ignition():
    return component("ignition_system", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    stage1_ignition()
