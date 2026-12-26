# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Rockot with a quarter left out between the viewer of the guide's side view and axis I, to show the inside. Units mm.

The components are those of rockot_slv.py. Shells, tanks and propellant are cut; engines, bottles, boxes and the other parts a component
names in WHOLE stay whole.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "rockot_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from rockot_frame import component, cutaway, placed, whole
from vehicle_tree import HALVES, PLACES, TREE, prefix


def build(label, node, made):
    """The assembly named `label`: a component's module, or a dictionary of further assemblies."""
    if isinstance(node, dict):
        return whole(label, *(build(name, child, made) for name, child in node.items()))
    place = PLACES.get(label)
    key = label if label in HALVES else node.__name__        # the halves are cut differently, the engines not at all
    if key not in made:
        made[key] = component(label, *cutaway(node, place), prefix(label, node) if place is None else "")
    return made[key] if place is None else placed(made[key], label, place, prefix(label, node))


@glb("../GLB/rockot_slv_cutaway.glb", tolerance=1.0, angle=14)
@stl("../STL/rockot_slv_cutaway.stl")
@step("../STEP/rockot_slv_cutaway.step")
def rockot_slv_cutaway():
    return build("rockot_slv_cutaway", TREE, {})


if __name__ == "__main__":
    rockot_slv_cutaway()
