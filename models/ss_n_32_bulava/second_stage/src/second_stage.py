# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Second stage of the Bulava, outside only: skin, paint, cable covers and screws. Units mm, missile frame.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_n_32_bulava")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from bulava_frame import whole
from stage2_external import stage2_external
from stage2_skin import stage2_skin


@glb("../GLB/second_stage.glb", tolerance=0.8, angle=12)
@stl("../STL/second_stage.stl")
@step("../STEP/second_stage.step")
def second_stage():
    return whole("second_stage", stage2_skin().shape, stage2_external().shape)


if __name__ == "__main__":
    second_stage()
