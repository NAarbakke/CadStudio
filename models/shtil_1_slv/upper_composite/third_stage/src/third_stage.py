# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Third stage of the Shtil-1: body with its tanks, the main engine that drops off, the four-chamber steering engine and the outside equipment. Units mm,
vehicle frame.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "shtil_1_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from shtil_frame import whole
from engine_3d36 import engine_3d36
from engine_3d39 import engine_3d39
from stage3_external import stage3_external
from stage3_tanks import stage3_tanks


@glb("../GLB/third_stage.glb", tolerance=0.8, angle=12)
@stl("../STL/third_stage.stl")
@step("../STEP/third_stage.step")
def third_stage():
    return whole("third_stage", stage3_tanks().shape, engine_3d39().shape, engine_3d36().shape, stage3_external().shape)


if __name__ == "__main__":
    third_stage()
