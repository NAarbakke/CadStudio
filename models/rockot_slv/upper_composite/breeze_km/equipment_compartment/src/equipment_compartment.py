# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Sealed equipment compartment of the Breeze-KM. Units mm, vehicle frame.

The user's guide (2.1.3) describes it: widened and flattened against the first Breeze, stiffened by inner walls, payload adapter on
top, fairing on its rim. Figure 2-2 gives its deck, height and the hinge fittings at axes I and III. Photographs show black panels, metal
connector plates, round red covers and the hinges in pairs. The guide does not draw the units inside; their count, shapes and places are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "rockot_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from rockot_frame import DECK, EQ_END, FAIRING_END, around, clear_of, component, fit, patch, ring, screws

FLOOR, R_WALL, R_CORE, R_DECK = EQ_END - 21, 1242.0, 330.0, 1262.0
UNDER = DECK + 29                               # underside of the deck
BOX_IN = 600.0                                  # radius of the units' inner faces


def stadium(x0, x1, r, gap=60.0):
    """Disc of the fairing's cross-section: two half circles moved `gap` apart from the split plane."""
    d = bd.Pos((x0 + x1) / 2, 0, 0)
    disc = d * bd.Cylinder(r, x1 - x0, rotation=(0, 90, 0))
    return disc.moved(bd.Pos(0, 0, gap)) + [disc.moved(bd.Pos(0, 0, -gap)), d * bd.Box(x1 - x0, 2 * r, 2 * gap)]


def drum(r):
    """The space inside radius r, for parts that must follow the round wall."""
    return bd.Pos((UNDER + FLOOR) / 2, 0, 0) * bd.Cylinder(r, 600, rotation=(0, 90, 0))


def unit(angle, h, w, d, finish_rows):
    """An instrument box standing on the floor at `angle`: h high, w wide, d deep, with a lid, two connectors and a base flange."""
    y, x = BOX_IN + d / 2, FLOOR - h / 2
    body = bd.Pos(x, y, 0) * bd.Box(h, d, w)
    body = bd.fillet(body.edges().filter_by(bd.Axis.X), 14)
    lid = bd.Pos(FLOOR - h - 4, y, 0) * bd.Box(8, d - 30, w - 30)
    foot = bd.Pos(FLOOR - 5, y, 0) * bd.Box(10, d, w + 50)
    plugs = [bd.Pos(FLOOR - h - 16, y + d * 0.2, (k - (finish_rows - 1) / 2) * 62) * bd.Cylinder(19, 24, rotation=(0, 90, 0)) for k in range(finish_rows)]
    return bd.Rot(angle, 0, 0) * (body + [lid, foot, *plugs])


UNITS = {   # label: (angle, height, width, depth, connectors, finish)
    "flight_computer": (0, 330, 380, 430, 4, "electronics"), "inertial_platform": (45, 300, 300, 300, 2, "anodised_alu"),
    "battery_1": (90, 280, 420, 470, 2, "paint_olive"), "telemetry_unit": (135, 240, 330, 400, 4, "electronics"),
    "power_distribution": (180, 300, 400, 420, 5, "medium_grey"), "transponder": (225, 220, 300, 340, 3, "electronics"),
    "battery_2": (270, 280, 420, 470, 2, "paint_olive"), "engine_controller": (315, 260, 360, 420, 4, "electronics")}
HINGES = [75.0, 105.0, 255.0, 285.0]            # 15 degrees either side of axes I and III
GAPS = [(phi, 9) for phi in (75, 105, -75, -105)]
PANELS = [22.5 * i for i in range(16) if 22.5 * i not in (90.0, 270.0)]
LUG = [(6790, 1250), (7300, 1250), (7300, 1262), (7090, 1340), (6980, 1340), (6790, 1280)]
SPEC = fit([
    ("structure", "fairing_seat", "machined_steel", [("part", "Seat", stadium, FAIRING_END, DECK, 1250.0), ("cut_part", "Bore", stadium, FAIRING_END - 1, DECK + 1, 1205.0)]),
    ("structure", "payload_deck", "anodised_alu", [ring("Deck", DECK, UNDER, 0, R_DECK, 3)]),
    ("structure", "pressure_wall", "machined_steel", [ring("Wall", UNDER, FLOOR, R_WALL - 10, R_WALL, 1)]),
    ("structure", "floor", "machined_steel", [ring("Floor", FLOOR, EQ_END, 0, 1250, 2)]),
    ("structure", "stiffening_walls", "anodised_alu", [("fins", "Web", [(UNDER, R_CORE), (FLOOR, R_CORE), (FLOOR, R_WALL - 10.1), (UNDER, R_WALL - 10.1)], 8, 1),
                                                       ("cut_pin_row", "Holes", ((UNDER + FLOOR) / 2, 480, 0), (0, 200, 0), 4, (0, 0, 1), 130, 40)]),
    ("structure", "central_tunnel", "anodised_alu", [ring("Tunnel", UNDER, FLOOR, R_CORE - 10, R_CORE, 1), ("cut_pins", "Ports", 7190, 300, 350, 26, 8)]),
    *[("equipment", label, finish, [("part", "Unit", unit, *size)]) for label, (*size, finish) in UNITS.items()],
    ("equipment", "harness_ring", "vinyl_black", [("torus", "Ring", 7190, R_CORE - 28, 18)]),
    ("equipment", "harness_branches", "vinyl_black", [("pins", "Branch", 7190, R_CORE - 40, BOX_IN, 26, 1)]),
    ("equipment", "deck_receptacles", "brass", [("axial_pins", "Shell", DECK - 14, 1120, 44, 28, 1), ("axial_pins", "Flange", DECK - 3, 1120, 70, 6, 1)]),
    ("exterior", "side_panels", "tile_black", [patch("Panel", (UNDER + EQ_END - 21) / 2, FLOOR - UNDER - 20, 470, 180, 8, 0, 30, R_WALL)]),
    ("exterior", "panel_screws", "fastener", [screws(f"Head{i}", UNDER + 50 + 134 * i, R_WALL + 8, 12) for i in range(4)]),
    ("exterior", "connector_plates", "anodised_alu", [patch("Plate", 7020, 260, 190, 180, 6, 0, 16)]),
    ("exterior", "connector_shells", "brass", [("pin_row", "Shell", (6960, 1266, 0), (120, 0, 0), 2, (0, 1, 0), 56, 20)]),
    ("exterior", "red_covers", "stripe_red", [("pins", "Cover", 7010, 1235, 1262, 190, 1), ("cut_part", "Panel", drum, 1250)]),
    ("exterior", "cover_rings", "satin_black", [("pins", "Ring", 7010, 1235, 1256, 230, 1), ("cut_pins", "Bore", 7010, 1230, 1270, 190, 1), ("cut_part", "Panel", drum, 1250)]),
    ("fairing_hinges", "hinge_brackets", "cast_alloy", [("fins", "Lugs", LUG, 70, 1), ("cut_fins", "Slot", [(6780, 1262), (7310, 1262), (7310, 1400), (6780, 1400)], 34, 1)]),
    ("fairing_hinges", "hinge_pins", "polished_steel", [("pin_row", "Pin", (7028, 1318, 0), (0, 0, 1), 1, (0, 0, 1), 26, 96)]),
    ("fairing_hinges", "hinge_arms", "dark_steel", [("fins", "Arm", [(6560, 1308.3), (6752, 1308.3), (6900, 1300), (7060, 1290), (7060, 1346), (6900, 1352), (6640, 1340), (6560, 1322)], 32, 1),
                                                     ("cut_pin_row", "Eye", (7028, 1318, 0), (0, 0, 1), 1, (0, 0, 1), 26, 96)]),
    ("fairing_hinges", "hinge_stops", "stripe_red", [("fins", "Stop", [(7318, 1250), (7660, 1250), (7660, 1262), (7560, 1300), (7318, 1318)], 24, 1)]),
    ("fasteners", "floor_screws", "fastener", [screws("Floor", EQ_END - 10, 1250, 10)]),
], {"hinge_brackets": ["hinge_pins"], "harness_branches": ["harness_ring"]})
REPEATS = {"stiffening_walls": (8, 22.5), "harness_branches": (8, 0), "deck_receptacles": [30, 150, 210, 330], "side_panels": PANELS, "panel_screws": [p + s for p in PANELS for s in (-9.9, 9.9)],
           "connector_plates": [45, 157.5, 225, 337.5], "connector_shells": [45, 157.5, 225, 337.5], "red_covers": [22.5, 202.5], "cover_rings": [22.5, 202.5],
           "hinge_brackets": HINGES, "hinge_pins": HINGES, "hinge_arms": HINGES, "hinge_stops": HINGES,
           "floor_screws": clear_of(around(72, 2.5), GAPS)}
WHOLE = {*UNITS, "harness_ring", "harness_branches", "central_tunnel", "stiffening_walls"}


@glb("../GLB/equipment_compartment.glb", tolerance=0.6, angle=12)
@stl("../STL/equipment_compartment.stl")
@step("../STEP/equipment_compartment.step")
def equipment_compartment():
    return component("equipment_compartment", SPEC, REPEATS)


if __name__ == "__main__":
    equipment_compartment()
