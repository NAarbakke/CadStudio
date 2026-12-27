# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Skins of the jet wing, with the lettering on the upper side. Wing frame, mm.

The outside is measured in photographs of the 2015 wing. Sandwich skins 3 mm thick are assumed; upper and lower skin meet on the mean line. The
place name on the right wing follows the flight photographs; the sponsor's emblem beside it is left out.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "jet_wing")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import jet_wing_frame  # noqa: F401  (first: it puts every component's folder on the path)

import build123d as bd
import wing_shape as w
from cad import glb, step, stl
from jet_wing_frame import component, sided
from wing_ports import port_tools

PAINT = 0.2


def wing_skin(side):
    body = w.skin(side) - w.notch_tool()
    for tool in port_tools(side):
        body = body - tool
    return w.one(body, "wing skin")


def centre_skin(side):
    """The opening is cut 0.02 wider than the skin: with its sides in the skin's end faces the kernel cuts nothing and says nothing."""
    return w.one(w.skin(side, -w.Y_ROOT, w.Y_ROOT) - w.front_tool(0.02) - w.notch_tool(), "centre skin")


def lettering():
    """White place name that reads from root to tip, tops towards the leading edge."""
    text = bd.Pos(215, 610, 0) * bd.Rot(0, 0, 90) * bd.Text("DUBAI", 205, font="Arial", font_style=bd.FontStyle.BOLDITALIC)
    return w.onto(bd.extrude(text, amount=300, dir=(0, 0, 1)), 1, PAINT)



WING = [("wing_skins", "upper_skin", "wing_black", [("part", "Skin", wing_skin, 1)]), ("wing_skins", "lower_skin", "wing_black", [("part", "Skin", wing_skin, -1)])]
SPEC = [(f"{side}_{g}", label, f, ops) for side in ("right", "left") for g, label, f, ops in sided(WING, side)]
SPEC += [("centre_skins", "centre_upper_skin", "wing_black", [("part", "Skin", centre_skin, 1)]), ("centre_skins", "centre_lower_skin", "wing_black", [("part", "Skin", centre_skin, -1)]),
         ("markings", "lettering_right_wing", "marking_white", [("part", "Text", lettering)])]
REPEATS = {}


@glb("../GLB/wing_skins.glb", tolerance=0.3, angle=10)
@stl("../STL/wing_skins.stl")
@step("../STEP/wing_skins.step")
def wing_skins():
    return component("skins", SPEC, REPEATS)


if __name__ == "__main__":
    wing_skins()
