# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Light nose of the DF-ZF, up to the edge of the paint. Units mm, vehicle frame."""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "df_zf_hgv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from df_zf_frame import NOSE_JOINT, component, glider, one, slab

def cap():
    return one(glider() & slab(-100, NOSE_JOINT))


def spec(finish):
    return [(None, "cap", finish, [("part", "Cap", cap)])]


SPEC, PARADE_SPEC = spec("df17_tip_grey"), spec("df17_white")          # light grey on the live rounds, white on parade
PREFIX = "nose_"


@glb("../GLB/nose_cap.glb", tolerance=0.3, angle=10)
@stl("../STL/nose_cap.stl")
@step("../STEP/nose_cap.step")
def nose_cap():
    return component("nose_cap", SPEC, PREFIX)


if __name__ == "__main__":
    nose_cap()
