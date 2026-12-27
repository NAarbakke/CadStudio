# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Third stage of the Bulava, outside only: skin, paint, cable covers and screws. Units mm, missile frame.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_n_32_bulava")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from bulava_frame import whole
from stage3_external import stage3_external
from stage3_skin import stage3_skin


@glb("../GLB/third_stage.glb", tolerance=0.8, angle=12)
@stl("../STL/third_stage.stl")
@step("../STEP/third_stage.step")
def third_stage():
    return whole("third_stage", stage3_skin().shape, stage3_external().shape)


if __name__ == "__main__":
    third_stage()
