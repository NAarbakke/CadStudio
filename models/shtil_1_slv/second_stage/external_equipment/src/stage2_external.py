# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""What sits on the outside of the Shtil-1's second stage: two cable ducts, a manhole cover, marks, plugs and lettering. Units mm, vehicle frame.

The ducts either side of axis I, their wider sections, the bolted cover on the oxidizer tank, the weld lines and the short dark marks are measured on
drawings and photographs (profile/README.md); TUBSAT stands on the body in the assembly-hall photograph (figures/habr_11.png). Clamps, plugs and
fill covers are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "shtil_1_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from shtil_frame import R, RACEWAYS, V, bd, component, disc_screws, duct_strips, fit, letters, patch, raceway, ring, slab, steps

X0, X1 = 3020.0, 7440.0
WIDE = ((3020.0, 3300.0), (5040.0, 5210.0), (7200.0, 7440.0))   # wider sections over the joints and the common bulkhead
MANHOLE = (5860.0, -31.0, 250.0)
MARKS = [45.0, 135.0, 225.0, 315.0]
FILLS = [(3560.0, 200.0), (4780.0, 205.0), (5300.0, 200.0), (7000.0, 205.0)]


def widened():
    parts = [raceway(a, b, 226, 44, 40) for a, b in WIDE]
    return parts


def clamps():
    """Straps over the duct between its wider sections."""
    xs = [*steps(3440, 4920, 296), *steps(5330, 7090, 293)]
    return [slab(x - 14, x + 14, R, R + 42, 6.3) for x in xs]


def strap_screws():
    xs = [*steps(3440, 4920, 296), *steps(5330, 7090, 293)]
    return [bd.Rot(s * 5.85, 0, 0) * bd.Pos(x, R + 44, 0) * bd.Cylinder(5, 4, rotation=(90, 0, 0)) for x in xs for s in (1, -1)]


SPEC = fit([
    ("cable_ducts", "duct_covers", "haze_grey", [("part", "Duct", raceway, X0 + 30, X1 - 30)]),
    ("cable_ducts", "duct_junctions", "shtil_teal_dark", [("part", "Junctions", widened)]),
    ("cable_ducts", "duct_clamps", "machined_steel", [("part", "Clamps", clamps)]),
    ("cable_ducts", "clamp_screws", "fastener", [("part", "Screws", strap_screws)]),
    ("covers", "manhole_cover", "shtil_teal_dark", [patch("Cover", MANHOLE[0], 2 * MANHOLE[2], 2 * MANHOLE[2], MANHOLE[1], 9, 0, MANHOLE[2])]),
    ("covers", "manhole_screws", "fastener", [("part", "Screws", disc_screws, MANHOLE[0], MANHOLE[1], MANHOLE[2] - 22, 32, 12, 9)]),
    ("covers", "fill_covers", "stripe_red", [("part", f"Cover{i}", lambda x=x, p=p: [bd.Rot(V(p), 0, 0) * bd.Pos(x, R + 5, 0) * bd.Cylinder(46, 14, rotation=(90, 0, 0))]) for i, (x, p) in enumerate(FILLS)] + [("cut_lathe", "Skin", [(3000, 0), (3000, R), (7500, R), (7500, 0)], 0)]),
    ("covers", "fill_rims", "machined_steel", [("part", f"Rim{i}", lambda x=x, p=p: [bd.Rot(V(p), 0, 0) * bd.Pos(x, R + 1, 0) * bd.Cylinder(66, 10, rotation=(90, 0, 0))]) for i, (x, p) in enumerate(FILLS)] + [("cut_lathe", "Skin", [(3000, 0), (3000, R), (7500, R), (7500, 0)], 0)]),
    ("covers", "sensor_plugs", "brass", [patch("Plugs", 3340, 44, 44, [20, 160, 250, 340], 9, 0, 22)]),
    ("marks", "weld_lines", "shtil_teal_dark", [ring(f"Weld{i}", x - 5, x + 5, R, R + 3, 0) for i, x in enumerate((3196, 5076, 5166, 7418))] + [("cut_part", "Ducts", duct_strips, 3000, 7450)]),
    ("marks", "hoisting_marks", "satin_black", [patch("A", 4606, 290, 20, MARKS), patch("B", 4893, 290, 20, MARKS), patch("C", 7290, 220, 20, MARKS)]),
    ("marks", "lettering", "marking_white", [("part", "Name", letters, "TUBSAT", 3560, 495, 560, 13.5, 4.0, "Times New Roman")]),
    ("marks", "axis_numerals", "marking_white", [("part", f"N{n}", letters, n, 6700, 100, 130, p) for n, p in (("I", 90), ("II", 180), ("III", 270), ("IV", 356))]),
], {"duct_covers": ["duct_junctions"], "duct_clamps": ["duct_covers"], "fill_rims": ["fill_covers"], "lettering": ["weld_lines"]})
REPEATS = {label: [V(p) for p in RACEWAYS] for label in ("duct_covers", "duct_junctions", "duct_clamps", "clamp_screws")}
WHOLE = set()
GONE = {"lettering"}
PREFIX = "s2_"


@glb("../GLB/stage2_external.glb", tolerance=0.5, angle=10)
@stl("../STL/stage2_external.stl")
@step("../STEP/stage2_external.step")
def stage2_external():
    return component("external_equipment", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    stage2_external()
