# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Middle of the DF-ZF glide vehicle, outside only: body, round covers and paint of the live round."""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "df_zf_hgv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from df_zf_frame import whole
from main_body import main_body
from markings import markings
from side_covers import side_covers


@glb("../GLB/body.glb", tolerance=0.3, angle=10)
@stl("../STL/body.stl")
@step("../STEP/body.step")
def body():
    return whole("body", main_body().shape, side_covers().shape, markings().shape)


if __name__ == "__main__":
    body()
