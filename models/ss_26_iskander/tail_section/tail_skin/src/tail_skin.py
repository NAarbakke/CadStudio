# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Skin of the Iskander's tail, outside only: a solid drum with a rounded rear edge, a flat rear face and a plain cover over the opening. Units
mm, missile frame.

Outline, joint line, round screws and fin plates were read from the close-up of 2016 and the view from behind. On that view the opening is
closed by a cover; the model keeps it closed, and nothing is modelled behind it.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_26_iskander")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from iskander_frame import FINS, MOTOR_END, R, SKIN_END, arcs, around, component, groove, layer, ring, screw, turned

FACE, OPENING, FLOOR = 7020.0, 284.0, 6972.0    # rear face, radius of the opening and where its cover lies
PIVOT = 6779.0                                  # the fins turn about this station
LINE = 6801.0


def drum():
    pts = [(MOTOR_END, 0), (MOTOR_END, R), (SKIN_END, R), (SKIN_END, 436), (FACE, 436), (FACE, OPENING), (FLOOR, OPENING), (FLOOR, 0)]
    solid = bd.revolve(bd.Face(bd.Wire.make_polygon([(x, r, 0) for x, r in pts], close=True)), bd.Axis.X)
    rim = [e for e in solid.edges().filter_by(bd.GeomType.CIRCLE) if abs(e.center().X - SKIN_END) < 1e-6 and abs(e.radius - R) < 1e-6]
    return bd.fillet(rim, 20)


def fin_plate(dia=92.0, w=5.0):
    """Thin round frame on the skin where the shaft of a fin comes out."""
    half = 8.0
    rim = bd.Pos(PIVOT, R, 0) * (bd.Cylinder(dia / 2, 30, rotation=(90, 0, 0)) - bd.Cylinder(dia / 2 - w, 30, rotation=(90, 0, 0)))
    return rim & layer(PIVOT - dia, PIVOT + dia, 0, 1.2, -half, half)


SPEC = [
    ("body", "tail_body", "iskander_olive", [("part", "Drum", drum), groove("Seam", 6176.0)]),
    ("body", "opening_cover", "iskander_olive_dark", [turned("Cover", [(FLOOR, 0), (FLOOR, 262), (FLOOR + 14, 262), (FLOOR + 14, 236), (FLOOR + 6, 214), (FLOOR + 6, 0)])]),
    ("details", "fin_plates", "iskander_olive", [("part", "Plate", fin_plate)]),
    ("details", "round_screws", "iskander_olive", [("part", "Screw", screw, 6156.0, 30, 1.0)]),
    ("details", "edge_line", "seam_grey", [ring("Line", SKIN_END - 6, SKIN_END, 432, 436, 0)]),
    ("details", "stencil_lines", "iskander_marking", [("part", "Lines", arcs, [(LINE, 17.5, 19), (LINE, 90, 37), (LINE, 162.5, 19)])]),
]
REPEATS = {"fin_plates": list(FINS), "round_screws": around(12, 15)}
PREFIX = "tail_"


@glb("../GLB/tail_skin.glb", tolerance=0.3, angle=10)
@stl("../STL/tail_skin.stl")
@step("../STEP/tail_skin.step")
def tail_skin():
    return component("tail_skin", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    tail_skin()
