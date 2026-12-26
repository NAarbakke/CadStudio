# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Second stage of Rockot: airframe, tanks, the fixed RD-0235 with the four-chamber RD-0236 beside it, and the outside equipment. Units mm,
vehicle frame.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "rockot_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from rockot_frame import whole
from engine_rd0235 import engine_rd0235
from engine_rd0236 import engine_rd0236
from stage2_airframe import stage2_airframe
from stage2_external import stage2_external
from stage2_tanks import stage2_tanks


@glb("../GLB/second_stage.glb", tolerance=0.8, angle=12)
@stl("../STL/second_stage.stl")
@step("../STEP/second_stage.step")
def second_stage():
    return whole("second_stage", stage2_airframe().shape, stage2_tanks().shape, engine_rd0235().shape, engine_rd0236().shape, stage2_external().shape)


if __name__ == "__main__":
    second_stage()
