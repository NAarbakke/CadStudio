# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Tail of the DF-ZF glide vehicle, outside only: fins and a plain cover on the base."""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "df_zf_hgv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from df_zf_frame import whole
from base_cover import base_cover
from fins import fins


@glb("../GLB/tail_section.glb", tolerance=0.3, angle=10)
@stl("../STL/tail_section.stl")
@step("../STEP/tail_section.step")
def tail_section():
    return whole("tail_section", fins().shape, base_cover().shape)


if __name__ == "__main__":
    tail_section()
