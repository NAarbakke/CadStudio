# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Tail of the Bulava, outside only: glossy casing with its bulged ring and waist, end flange with bolts, and a plain plate that closes the
base. Units mm, missile frame.

Outline measured on the drawing of 19.12.2010 and compared with the photograph of the tail on its stand. The bulge comes out at 2,064 mm,
wider than the 2,000 mm of the START data. The base is a plain cover here: what the nozzle looks like behind it is not modelled.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_n_32_bulava")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
import build123d as bd
from bulava_frame import CASE_END, LENGTH, R, bolts, component, ring, screws

OUTLINE = [(CASE_END, 1000), (11240, 1019), (11285, 1031), (11335, 1032), (11385, 1018), (11437, 992), (11487, 958), (11538, 929), (11600, 909),
           (11690, 898), (11790, 898), (11850, 908), (11905, 932)]
WALL, FLANGE = 22.0, (11905.0, 12060.0, 980.0)


def casing():
    """Smooth shell through the measured outline."""
    outer = bd.Edge.make_spline([bd.Vector(x, r) for x, r in OUTLINE])
    inner = bd.Edge.make_spline([bd.Vector(x, r - WALL) for x, r in OUTLINE])
    ends = [bd.Edge.make_line(a @ t, b @ t) for a, b, t in ((outer, inner, 0), (outer, inner, 1))]
    return bd.revolve(bd.Face(bd.Wire([outer, inner, *ends])), bd.Axis.X)


x0, x1, r = FLANGE
SPEC = [
    ("casing", "tail_casing", "cowl_black", [("part", "Casing", casing)]),
    ("casing", "end_flange", "satin_black", [ring("Flange", x0, x1, 890, r, 8)]),
    ("casing", "joint_line", "dark_steel", [ring("Line", CASE_END - 4, CASE_END, 992, R - 3, 0)]),
    ("base", "base_cover", "dark_steel", [("lathe", "Cover", [(x1 - 30, 0), (x1 - 30, 890), (x1, 890), (x1, 790), (LENGTH, 790), (LENGTH, 0)], 4)]),
    ("base", "flange_bolts", "fastener", bolts("Flange", 935, x1, 1, 14)),
    ("base", "cover_bolts", "fastener", bolts("Cover", 840, x1, 1, 12)),
    ("casing", "flange_screws", "fastener", [screws("Row", x0 + 78, r)]),
]
REPEATS = {"flange_bolts": (36, 5), "cover_bolts": (24, 7.5), "flange_screws": (36, 5)}
PREFIX = "tail_"


@glb("../GLB/tail_section.glb", tolerance=0.8, angle=12)
@stl("../STL/tail_section.stl")
@step("../STEP/tail_section.step")
def tail_section():
    return component("tail_section", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    tail_section()
