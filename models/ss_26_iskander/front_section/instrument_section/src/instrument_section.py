# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Joint ring and instrument section behind the nose of the Iskander missile, outside only: solid bodies under the measured outline. Units
mm, missile frame.

Joint and white ring were read from the missile of 2 March 2018. The covers behind the joint show on the missile exhibited in 2014, their number
is assumed, and so are the screws. What the section holds is not modelled.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_26_iskander")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from iskander_frame import INSTRUMENT_END, JOINT, WHITE_RINGS, around, both, component, groove, layer, outline, radius, set_ring

COVER_X, COVERS = 3057.0, [0.0, 54.0, 126.0, 180.0, 234.0, 306.0]     # two of them are seen, at 0 and 54


def oval_cover(length=142.0, width=48.0):
    """Flat cover with round ends, lying round the body, with its two screws."""
    r = radius(COVER_X)
    prism = bd.extrude(bd.Plane(origin=(COVER_X, 0, 0), x_dir=(0, 0, 1), z_dir=(0, 1, 0)) * bd.SlotOverall(length, width), amount=r + 40)
    plate = prism & layer(COVER_X - width, COVER_X + width, 0, 1.5, -14, 14)
    return plate - [bd.Pos(COVER_X, r, z) * bd.Cylinder(3.5, 40, rotation=(90, 0, 0)) for z in (-length / 2 + 14, length / 2 - 14)]


def ring_screw(x=JOINT[1] - 14, dia=12.0):
    """Screw head in the joint ring, which lies 2 mm under the skin."""
    r = radius(x) - 2.0
    head = bd.Pos(x, r, 0) * bd.Cylinder(dia / 2, 4, rotation=(90, 0, 0))
    under = bd.revolve(bd.Face(bd.Wire.make_polygon([(a, b, 0) for a, b in outline(x - 20, x + 20, 2.0)], close=True)), bd.Axis.X)
    return head - under - bd.Pos(x, r + 2, 0) * bd.Box(10, 1.4, 2)


SPEC = [
    ("body", "joint_ring", "iskander_olive", [("revolve", "Ring", outline(*JOINT, 2.0))]),
    ("body", "section_body", "iskander_olive", [("revolve", "Body", outline(JOINT[1], INSTRUMENT_END)), ("cut_part", "Paint", set_ring, WHITE_RINGS[1], 60), groove("Seam", 3700.0)]),
    ("rings", "white_ring", "marking_white", [("part", "Ring", set_ring, WHITE_RINGS[1], 60)]),
    ("details", "covers", "iskander_olive", [("part", "Cover", oval_cover)]),
    ("details", "label", "marking_white", [("part", "Label", lambda: [layer(JOINT[0] + 14, JOINT[0] + 32, -2.0, -1.2, a, b) for a, b in both(3.3, 11.3)])]),
    ("details", "joint_screws", "iskander_olive", [("part", "Screw", ring_screw)]),
]
REPEATS = {"covers": COVERS, "joint_screws": around(36, 5)}
PREFIX = "instrument_"


@glb("../GLB/instrument_section.glb", tolerance=0.3, angle=10)
@stl("../STL/instrument_section.stl")
@step("../STEP/instrument_section.step")
def instrument_section():
    return component("instrument_section", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    instrument_section()
