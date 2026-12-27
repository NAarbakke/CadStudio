# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Main body of the DF-ZF from the nose to the base cover, a solid under the skin. Units mm, vehicle frame."""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "df_zf_hgv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from df_zf_frame import BODY_END, NOSE_JOINT, component, glider, mirrored, one, slab
from side_covers import COVERS, DEPTH, GAP, bore

def body():
    """The outer shape between nose and base with a pocket for every round cover."""
    solid = glider() & slab(NOSE_JOINT, BODY_END)
    for pocket in mirrored([bore(x, y, dia + 2 * GAP, DEPTH) for _, x, y, dia in COVERS]):
        solid = solid - pocket
    return one(solid)


SPEC = [(None, "main_body", "df17_green", [("part", "Body", body)])]
PREFIX = "body_"


@glb("../GLB/main_body.glb", tolerance=0.3, angle=10)
@stl("../STL/main_body.stl")
@step("../STEP/main_body.step")
def main_body():
    return component("main_body", SPEC, PREFIX)


if __name__ == "__main__":
    main_body()
