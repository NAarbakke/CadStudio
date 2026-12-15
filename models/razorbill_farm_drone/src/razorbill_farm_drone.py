# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Razorbill farm drone: quadcopter, read from its SolidWorks export with display finishes added.

The geometry and assembly tree are source/razorbill_farm_drone.step, the SolidWorks 2026 export (AP203)
from SystemsAnalysisTool models/razorbill-farm-drone/; nothing is remodelled here. The script stands it
+Z up (the export is +Y up) on its own centre and gives each part a finish by its part number, since the STEP carries no
materials. The finishes (lib/materials.py) are an assumption for appearance only, not a bill of materials.
Units mm.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # models/, for the shared lib/

import build123d as bd
from cad import glb, step, stl

from lib.materials import colour, look

SOURCE = Path(__file__).resolve().parents[1] / "source" / "razorbill_farm_drone.step"
FINISHES = {
    "1110": "graphite", "1210": "graphite", "1220": "graphite",                       # tube and body plates
    "1140": "satin_black", "1160": "satin_black", "1260": "satin_black",              # props, mounts, battery
    "1270": "satin_black", "1290": "satin_black",                                     # GPS and receiver
    "1280": "electronics", "1281": "electronics", "1282": "electronics",              # flight controller and ESC
    "1150": "anodised_alu", "1283": "anodised_alu",                                   # motors and spacers
}


def placed(node, at, inherited="paint_grey"):
    """A placed copy of the tree, every leaf given the finish of its part number (or its parent's).

    A fresh tree: finishes set on the imported nodes themselves do not reach the exports.
    """
    finish = FINISHES.get((node.label or "")[:4], inherited)
    if node.children:
        return bd.Compound(children=[placed(child, at * node.location, finish) for child in node.children],
                           label=node.label)
    part = node.moved(at)
    part.label = node.label
    part.material = look(finish)
    part.color = colour(finish)
    return part


@glb("../GLB/razorbill_farm_drone.glb", tolerance=0.2, angle=14.3)
@stl("../STL/razorbill_farm_drone.stl")
@step("../STEP/razorbill_farm_drone.step")
def razorbill_farm_drone():
    tree = bd.import_step(SOURCE)     # keeps the product names; step.read gives occurrence ids
    centre = tree.bounding_box().center()
    upright = bd.Location((0, 0, 0), (90, 0, 0)) * bd.Location((-centre.X, -centre.Y, -centre.Z))
    return placed(tree, upright)


if __name__ == "__main__":
    razorbill_farm_drone()
