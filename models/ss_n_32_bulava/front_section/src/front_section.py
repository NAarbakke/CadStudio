# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Front section of the Bulava, outside only: nose fairing and the ring behind it. Units mm, missile frame.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_n_32_bulava")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from bulava_frame import whole
from front_external import front_external
from nose_fairing import nose_fairing


@glb("../GLB/front_section.glb", tolerance=0.8, angle=12)
@stl("../STL/front_section.stl")
@step("../STEP/front_section.step")
def front_section():
    return whole("front_section", nose_fairing().shape, front_external().shape)


if __name__ == "__main__":
    front_section()
