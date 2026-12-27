# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Grey section behind the fairing of the Sarmat: instruments and the small propulsion unit that carries the payload. Units mm, missile frame.

Photographs give its length, the white dashed line at its front, two white dots on each side and the round cover. That the payload travels on a unit with engines
of its own is stated and shown in the state animation. Everything inside is a placeholder: plain boxes, plain round tanks and four small nozzles.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_x_29_sarmat")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from sarmat_frame import FAIRING_END, GREY_END, R, R_FRM, R_STR, RI, bars, clear_of, around, component, discs, fit, patch, ring, screws, slab, turned

DECK = FAIRING_END + 24.0                       # aft face of the deck
SHELF = 5290.0                                  # front face of the shelf the units stand on
R_CORE = 420.0


def unit(angle, h, w, d, plugs):
    """A plain box standing on the shelf at `angle`: h high, w wide, d deep, with a lid, a foot and connectors."""
    y, x = 1330 - d / 2, SHELF - h / 2
    body = bd.Pos(x, y, 0) * bd.Box(h, d, w)
    body = bd.fillet(body.edges().filter_by(bd.Axis.X), 14)
    parts = [bd.Pos(SHELF - h - 4, y, 0) * bd.Box(8, d - 30, w - 30), bd.Pos(SHELF - 5, y, 0) * bd.Box(10, d, w + 50)]
    parts += [bd.Pos(SHELF - h - 16, y + d * 0.2, (k - (plugs - 1) / 2) * 62) * bd.Cylinder(19, 24, rotation=(0, 90, 0)) for k in range(plugs)]
    return bd.Rot(angle, 0, 0) * (body + parts)


UNITS = {   # label: (angle, height, width, depth, connectors, finish)
    "unit_1": (22.5, 330, 380, 430, 4, "electronics"), "unit_2": (67.5, 300, 420, 400, 2, "paint_olive"), "unit_3": (112.5, 260, 340, 420, 3, "medium_grey"),
    "unit_4": (157.5, 340, 360, 400, 4, "electronics"), "unit_5": (202.5, 300, 420, 400, 2, "paint_olive"), "unit_6": (247.5, 240, 330, 430, 3, "electronics"),
    "unit_7": (292.5, 310, 380, 400, 4, "medium_grey"), "unit_8": (337.5, 270, 360, 420, 2, "electronics")}
NOZZLE = [(5380, 0), (5380, 60), (5450, 60), (5480, 34), (5500, 34), (5625, 92), (5625, 84), (5500, 24), (5500, 0)]
SPEC = fit([
    ("structure", "grey_skin", "section_grey", [ring("Skin", FAIRING_END, GREY_END, RI, R, 1)]),
    ("structure", "grey_front_frame", "machined_steel", [ring("Front", FAIRING_END, DECK, 1400, RI, 2)]),
    ("structure", "grey_aft_frame", "machined_steel", [ring("Aft", GREY_END - 40, GREY_END, R_FRM, RI, 2)]),
    ("structure", "instrument_deck", "anodised_alu", [ring("Deck", FAIRING_END, DECK, 0, 1400, 0), ("cut_axial_pins", "Holes", DECK - 12, 800, 260, 60, 8, 22.5)]),
    ("structure", "instrument_shelf", "anodised_alu", [ring("Shelf", SHELF, SHELF + 24, R_CORE, 1440, 2), ring("Seat", SHELF - 16, SHELF, 1440, RI, 0), ring("Seat2", SHELF, SHELF + 24, 1439, RI, 0)]),
    ("structure", "instrument_core", "anodised_alu", [ring("Core", DECK, SHELF + 24, R_CORE - 12, R_CORE, 1), ("cut_pins", "Ports", 5060, 380, 440, 130, 8)]),
    ("structure", "grey_ribs", "anodised_alu", [bars("RibA", DECK, SHELF - 16, R_STR, RI, 24), bars("RibB", SHELF + 24, GREY_END - 40, R_STR, RI, 24)]),
    *[("units", label, finish, [("part", "Unit", unit, *size)]) for label, (*size, finish) in UNITS.items()],
    ("units", "unit_harness", "vinyl_black", [("torus", "Ring", 5120, R_CORE + 40, 18)]),
    ("units", "unit_harness_branches", "vinyl_black", [("pins", "Branch", 5120, R_CORE + 40, 912, 24, 1)]),
    ("propulsion", "bus_tanks", "tank_silver", [("lathe", "Tank", [(5095 - 195, 0), (5095 - 195, 30), (4915, 78), (4950, 130), (5010, 172), (5095, 190), (5180, 172), (5240, 130), (5275, 78), (5290, 30), (5290, 0)], 20, (0, 195, 0), (1, 0, 0))]),
    ("propulsion", "bus_nozzles", "nozzle_alloy", [("lathe", "Nozzle", NOZZLE, 0, (0, 1220, 0), (1, 0, 0))]),
    ("propulsion", "bus_nozzle_mounts", "machined_steel", [("lathe", "Mount", [(SHELF + 24, 0), (SHELF + 24, 90), (SHELF + 40, 90), (5360, 60), (5380, 60), (5380, 0)], 2, (0, 1220, 0), (1, 0, 0))]),
    ("exterior", "round_cover", "gunship_grey", [("part", "Cover", discs, [(5130.0, 10.0), (5130.0, -100.0)], 600, 5)]),
    ("exterior", "round_cover_screws", "fastener", [("part", "Heads", lambda: cover_screws(10.0) + cover_screws(-100.0))]),
    ("exterior", "front_dots", "marking_white", [("part", "Dots", discs, [(5010.0, p) for p in (125, 144, -125, -144)], 90, 4)]),
    ("exterior", "label_plate", "marking_white", [patch("Plate", 5560, 70, 330, [-12, 178], 3, 0, 10)]),
    ("exterior", "grey_front_screws", "fastener", [screws("Front", FAIRING_END + 12)]),
    ("exterior", "grey_aft_screws", "fastener", [screws("Aft", GREY_END - 20)]),
], {"unit_harness_branches": ["unit_harness"], "round_cover_screws": ["round_cover"]})


def cover_screws(phi):
    from math import cos, degrees, pi, sin
    from sarmat_frame import V
    from lib.shapes import pins
    out = []
    for i in range(16):
        a, b = 275 * cos(2 * pi * i / 16), 275 * sin(2 * pi * i / 16)
        out += [bd.Rot(V(phi) + degrees(b / R), 0, 0) * s for s in pins(5130 + a, R + 3, R + 8, 16, 1)]
    return out


EIGHT = (8, 22.5)
REPEATS = {"grey_ribs": (48, 3.75), "unit_harness_branches": EIGHT, "bus_tanks": (4, 45), "bus_nozzles": (4, 45), "bus_nozzle_mounts": (4, 45), "grey_front_screws": (72, 2.5), "grey_aft_screws": (72, 2.5)}
WHOLE = {*UNITS, "unit_harness", "unit_harness_branches", "bus_tanks", "bus_nozzles", "bus_nozzle_mounts", "instrument_core"}
PREFIX = ""


@glb("../GLB/instrument_section.glb", tolerance=0.6, angle=12)
@stl("../STL/instrument_section.stl")
@step("../STEP/instrument_section.step")
def instrument_section():
    return component("instrument_section", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    instrument_section()
