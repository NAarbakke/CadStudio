# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Nose section of the DF-ZF glide vehicle, outside only."""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "df_zf_hgv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from df_zf_frame import whole
from nose_cap import nose_cap


@glb("../GLB/nose_section.glb", tolerance=0.3, angle=10)
@stl("../STL/nose_section.stl")
@step("../STEP/nose_section.step")
def nose_section():
    return whole("nose_section", nose_cap().shape)


if __name__ == "__main__":
    nose_section()
