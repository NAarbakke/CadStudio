# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Shtil-1 on its launch adapter, as it stands in the submarine's launch tube: 15,300 long. Units mm. The vehicle is that of shtil_1_slv.py; the adapter stays
behind on the launch table.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "shtil_1_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from shtil_frame import whole
from launch_adapter import launch_adapter
from shtil_1_slv import shtil_1_slv


@glb("../GLB/shtil_1_slv_loaded.glb", tolerance=1.0, angle=14)
@stl("../STL/shtil_1_slv_loaded.stl")
@step("../STEP/shtil_1_slv_loaded.step")
def shtil_1_slv_loaded():
    return whole("shtil_1_slv_loaded", shtil_1_slv().shape, launch_adapter().shape)


if __name__ == "__main__":
    shtil_1_slv_loaded()
