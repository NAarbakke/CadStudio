# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""First stage of the Bulava, outside only: skin, coat, cable covers, screws and the tail. Units mm, missile frame.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_n_32_bulava")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from bulava_frame import whole
from stage1_external import stage1_external
from stage1_skin import stage1_skin
from tail_section import tail_section


@glb("../GLB/first_stage.glb", tolerance=0.8, angle=12)
@stl("../STL/first_stage.stl")
@step("../STEP/first_stage.step")
def first_stage():
    return whole("first_stage", stage1_skin().shape, stage1_external().shape, tail_section().shape)


if __name__ == "__main__":
    first_stage()
