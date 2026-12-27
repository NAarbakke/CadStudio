# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""First stage of the Shtil-1: tanks with the feed system, the RD-0243 engine as its main and steering blocks, tail section, separation system and the
outside equipment. Units mm, vehicle frame.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "shtil_1_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from shtil_frame import whole
from engine_rd0244 import engine_rd0244
from engine_rd0245 import engine_rd0245
from stage1_external import stage1_external
from stage1_feed import stage1_feed
from stage1_separation import stage1_separation
from stage1_tail import stage1_tail
from stage1_tanks import stage1_tanks


@glb("../GLB/first_stage.glb", tolerance=0.8, angle=12)
@stl("../STL/first_stage.stl")
@step("../STEP/first_stage.step")
def first_stage():
    return whole("first_stage", stage1_tanks().shape, stage1_feed().shape, engine_rd0244().shape, engine_rd0245().shape, stage1_tail().shape, stage1_separation().shape, stage1_external().shape)


if __name__ == "__main__":
    first_stage()
