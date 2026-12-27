# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Shtil-1 with the quarter between axes IV and I left out, to show the inside. Units mm.

The components are those of shtil_1_slv.py. Shells and tanks are cut; engines, lines, boxes and the other parts a component names in WHOLE
stay whole.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "shtil_1_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from shtil_frame import component, cutaway, placed, whole
from vehicle_tree import PLACES, TREE, prefix


def build(label, node):
    """The assembly named `label`: a component's module, or a dictionary of further assemblies."""
    if isinstance(node, dict):
        return whole(label, *(build(name, child) for name, child in node.items()))
    place = PLACES.get(label)
    made = component(label, *cutaway(node, place), prefix(node))
    return made if place is None else placed(made, label, place)


@glb("../GLB/shtil_1_slv_cutaway.glb", tolerance=1.0, angle=14)
@stl("../STL/shtil_1_slv_cutaway.stl")
@step("../STEP/shtil_1_slv_cutaway.step")
def shtil_1_slv_cutaway():
    return build("shtil_1_slv_cutaway", TREE)


if __name__ == "__main__":
    shtil_1_slv_cutaway()
