# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""What sits on the outside of the Shtil-1's first stage: two cable ducts, a manhole cover, marks and fill covers. Units mm, vehicle frame.

Ducts, cover, the front dark marks, the white panel and its number are measured on drawings and photographs (profile/README.md). From station 10,885 to 13,120 the
marks, the bead over the common bulkhead, the weld line, the plug and the spacing of the ducts' clamps are measured on photographs of a recovered piece of an
RSM-54's first stage; its serial number is left out. The remaining fill covers are assumed.
"""
import sys
from math import cos, degrees, pi, sin
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "shtil_1_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from shtil_frame import R, RACEWAYS, V, bd, component, disc_screws, duct_strips, fit, layer, outlined, patch, raceway, ring, slab, stencil, steps, turned
from stage1_tanks import PLUG

X0, X1 = 7600.0, 14060.0
WIDE = ((7600.0, 7900.0), (10800.0, 11070.0), (13740.0, 14060.0))    # wider sections over the joints and the common bulkhead
SPANS = [*steps(8060, 10640, 370), 11114.0, 11472.0, 11864.0, 12283.0, 12638.0, 13054.0, 13450.0]    # clamps: those behind the bulkhead as on the piece
MANHOLE = (11500.0, 0.0, 185.0)
MARKS = [45.0, 135.0, 225.0, 315.0]
FILLS = [(8020.0, 200.0), (10560.0, 206.0), (13600.0, 206.0)]
BEAD, BAND = 10970.0, (10920.0, 11155.0)       # bead round the body; bars on either side of the place for the handling band
CUT = 10885.0                                   # the ring charge that cuts the shell off the common bulkhead
SLOTS = [("cut_lathe", f"Slot{x:.0f}", [(x - dx, 940), (x - dx, R + h), (x + dx, R + h), (x + dx, 940)], 0) for x, dx, h in ((CUT, 24, 16), (BEAD, 12, 7))]    # where the ducts pass over both
SKIN = ("cut_lathe", "Skin", [(7000, 0), (7000, R), (15000, R), (15000, 0)], 0)


def discs(r0, dia, h):
    return [bd.Rot(V(p), 0, 0) * bd.Pos(x, R + h / 2 + r0, 0) * bd.Cylinder(dia / 2, h, rotation=(90, 0, 0)) for x, p in FILLS]


def number(text, x, size, phi, h=4.0):
    """Figures that read with the vehicle lying down, nose to the left."""
    face = bd.Text(text, size, font="Times New Roman", font_style=bd.FontStyle.BOLD, align=(bd.Align.CENTER, bd.Align.CENTER))
    prism = bd.extrude(bd.Plane(origin=(x, 0, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0)) * face, amount=1200)
    return [bd.Rot(V(phi), 0, 0) * s for s in (layer(x - size, x + size, 0, h, degrees(size / R)) & prism).solids()]


def plug():
    """Plug in its seat in the skin: a square socket and two notches."""
    body = bd.Pos(PLUG[0], 939.5, 0) * bd.Cylinder(22, 19, rotation=(90, 0, 0)) - bd.Pos(PLUG[0], 946, 0) * bd.Box(14, 12, 14)
    for s in (1, -1):
        body -= bd.Pos(PLUG[0] + 21 * s, 948, 0) * bd.Box(9, 8, 6)
    return bd.Rot(PLUG[1], 0, 0) * body


def circle(r, n=28):
    return [(r * cos(2 * pi * i / n), r * sin(2 * pi * i / n)) for i in range(n)]


def square(a, dx=0.0):
    return [(-a + dx, -a), (a + dx, -a), (a + dx, a), (-a + dx, a)]


def emblem():
    """Rhombus with a circle and a figure one in it, 158 wide and 48 high."""
    x, half, h = 11310.0, 79.0, 24.0
    rhombus = lambda k: [(-h + k * 1.05, 0), (0, half - k * 3.4), (h - k * 1.05, 0), (0, -half + k * 3.4)]
    frame = bd.Compound(children=outlined(rhombus(0), x, 180, holes=[rhombus(4.5)]))
    disc = bd.Rot(V(180), 0, 0) * bd.Pos(x, R, 0) * bd.Cylinder(19, 40, rotation=(90, 0, 0))
    return [s for f in frame.solids() for s in (f - disc).solids()] + outlined(circle(19), x, 180, holes=[circle(15)]) + stencil("1", x, 7, 18, 180)


def stamps():
    """The inspectors' two stamps, 60 square."""
    a, b, x = 180 - 5.0, 180 + 5.0, 11523.0
    return [*outlined(square(30), x, a, holes=[square(26)]), *stencil("БТК-33", x, 40, 11, a),
            *outlined(square(30), x, b, holes=[square(26)]), *outlined(circle(23), x, b, holes=[circle(20.5)]), *stencil("2649", x - 8, 28, 9, b), *stencil("33", x + 9, 14, 9, b)]


SPEC = fit([
    ("cable_ducts", "duct_covers", "haze_grey", [("part", "Duct", raceway, X0 + 30, X1 - 30), *SLOTS]),
    ("cable_ducts", "duct_junctions", "shtil_teal_dark", [("part", "Junctions", lambda: [raceway(a, b, 226, 44, 40) for a, b in WIDE]), *SLOTS]),
    ("cable_ducts", "duct_clamps", "machined_steel", [("part", "Clamps", lambda: [slab(x - 14, x + 14, R, R + 42, 6.3) for x in SPANS])]),
    ("cable_ducts", "clamp_screws", "fastener", [("part", "Screws", lambda: [bd.Rot(s * 5.85, 0, 0) * bd.Pos(x, R + 44, 0) * bd.Cylinder(5, 4, rotation=(90, 0, 0)) for x in SPANS for s in (1, -1)])]),
    ("covers", "manhole_cover", "shtil_teal_dark", [patch("Cover", MANHOLE[0], 2 * MANHOLE[2], 2 * MANHOLE[2], MANHOLE[1], 9, 0, MANHOLE[2])]),
    ("covers", "manhole_screws", "fastener", [("part", "Screws", disc_screws, MANHOLE[0], MANHOLE[1], MANHOLE[2] - 20, 24, 12, 9)]),
    ("covers", "fill_covers", "stripe_red", [("part", "Covers", discs, -4, 96, 18), SKIN]),
    ("covers", "fill_rims", "machined_steel", [("part", "Rims", discs, -4, 136, 11), SKIN]),
    ("marks", "weld_lines", "shtil_teal_dark", [ring(f"Weld{i}", x - 5, x + 5, R, R + 3, 0) for i, x in enumerate((9617, 12450, 13800))] + [("cut_part", "Ducts", duct_strips, 7590, 14070), ("cut_part", "Charges", lambda: [bd.Rot(p, 0, 0) * slab(9600, 9640, R - 1, R + 30, 2.2) for p in (0, 90, 180, 270)])]),
    ("marks", "hoisting_marks", "satin_black", [patch("A", 8700, 290, 20, MARKS), patch("B", 8980, 220, 20, MARKS), *[patch(f"Band{x:.0f}", x, 25, 272, [225, 315]) for x in BAND], *[patch(f"Plain{x:.0f}", x, 25, 272, [44, 136]) for x in (10997, 11084)]]),
    ("marks", "white_panel", "marking_white", [patch("Panel", 8250, 280, 280, 36)]),
    ("marks", "white_number", "marking_white", [("part", "Eleven", number, "11", 8790, 340, 36)]),
    ("marks", "bulkhead_bead", "shtil_teal", [turned("Bead", [(BEAD - 10, R), (BEAD - 7, R + 4), (BEAD - 3, R + 6), (BEAD + 3, R + 6), (BEAD + 7, R + 4), (BEAD + 10, R)])]),
    ("marks", "band_stencils", "marking_white", [("part", f"{word}{p}", stencil, word, x, w, 25, p) for p in (225, 315) for word, x, w in (("МЕСТО УСТАНОВКИ", 11013, 256), ("БАНДАЖА", 11047, 132))]),
    ("marks", "carrier_stencil", "marking_white", [("part", "Emblem", emblem), ("part", "Carrier", stencil, "НОСИТЕЛЬ РСМ-54", 11380, 397, 42, 180), ("part", "Stamps", stamps), ("part", "I54", stencil, "И54", 11656, 57, 32, 180)]),
    ("marks", "axis_line", "marking_white", [patch("Line", 11046, 128, 10, 270, 2), patch("LineFront", 10937, 42, 10, 270, 2)]),
    ("covers", "i54_plug", "machined_steel", [("part", "Plug", plug)]),
], {"duct_covers": ["duct_junctions"], "duct_clamps": ["duct_covers"], "fill_rims": ["fill_covers"]})
REPEATS = {label: [V(p) for p in RACEWAYS] for label in ("duct_covers", "duct_junctions", "duct_clamps", "clamp_screws")}
WHOLE = set()
GONE = {"white_panel", "white_number"}
PREFIX = "s1_"


@glb("../GLB/stage1_external.glb", tolerance=0.5, angle=10)
@stl("../STL/stage1_external.stl")
@step("../STEP/stage1_external.step")
def stage1_external():
    return component("external_equipment", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    stage1_external()
