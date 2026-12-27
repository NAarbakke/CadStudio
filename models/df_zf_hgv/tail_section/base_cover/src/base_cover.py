# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Plain plate that closes the base of the DF-ZF at the joint with the booster's adapter. Units mm, vehicle frame.

No picture shows the base: the plate is a stand-in. It stops short of the skin, which leaves the fine line seen at the joint.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "df_zf_hgv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from df_zf_frame import BODY_END, END, belly, closed_body, component, edge, keel, ridge, top

INSET = 4.0


def cover():
    """The section at the joint, made smaller by INSET at the edges, the ridge and the keel."""
    (y, _), high, low = edge(END), ridge(END), keel(END)
    middle, wide, tall = (high + low) / 2, 1 - INSET / y, 1 - 2 * INSET / (high - low)
    inwards = lambda line: lambda x, t: bd.Vector(x, line(END, t).Y * wide, middle + (line(END, t).Z - middle) * tall)
    return closed_body(inwards(top), inwards(belly), [BODY_END, END])


SPEC = [(None, "cover", "df17_green", [("part", "Cover", cover)])]
PREFIX = "base_"


@glb("../GLB/base_cover.glb", tolerance=0.3, angle=10)
@stl("../STL/base_cover.stl")
@step("../STEP/base_cover.step")
def base_cover():
    return component("base_cover", SPEC, PREFIX)


if __name__ == "__main__":
    base_cover()
