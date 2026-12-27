# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Second stage of the Shtil-1: tanks with the feed system, the swinging 3D38 engine in its recess, roll control, separation system and the outside
equipment. Units mm, vehicle frame.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "shtil_1_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from shtil_frame import whole
from engine_3d38 import engine_3d38
from roll_control import roll_control
from stage2_external import stage2_external
from stage2_feed import stage2_feed
from stage2_separation import stage2_separation
from stage2_tanks import stage2_tanks


@glb("../GLB/second_stage.glb", tolerance=0.8, angle=12)
@stl("../STL/second_stage.stl")
@step("../STEP/second_stage.step")
def second_stage():
    return whole("second_stage", stage2_tanks().shape, stage2_feed().shape, engine_3d38().shape, roll_control().shape, stage2_separation().shape, stage2_external().shape)


if __name__ == "__main__":
    second_stage()
