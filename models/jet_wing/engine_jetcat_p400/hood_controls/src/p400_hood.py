# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Hood of the JetCat P400 and what sits under it: fuel pump, valves, engine controller, connector, hoses. Engine frame, mm.

From JetCat's drawing: the hood's outline, its three screws, the two blue push-in fittings and the small connector window at 164 degrees.
Purple anodising from photographs of the 2015 wing. JetCat states that pump and electronics sit under the hood; how they are arranged there
is assumed. The small fitting is read here as the feed of the bearing lubrication.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "jet_wing")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from math import cos, radians, sin

import build123d as bd
from cad import glb, step, stl
from jet_wing_frame import around, component, offset_line, radial_screw, ring, spun
from lib.shapes import lathe
from p400_frame import FEED, FEED_PATH, HOOD, HOOD_SCREWS, IGNITER, LUBE, LUBE_PATH, WIRES, along

CARRIER = (94.0, 95.5)                          # plate that carries pump, valves and board
BIG, SMALL, R_FIT = 22.0, 56.7, 62.0            # angles and radius of the two fittings
WINDOW, PUMP = 163.6, 290.0
BOARD = (111.0, 217.0)
LEAD, START = 278.5, 272.0                      # where the igniter's lead and its fuel line leave the hood
FRONT = [(59.4, 63.4), (61.5, 65.3), (67.0, 68.6), (74.0, 71.4), (82.0, 73.3), (91.0, 74.0)]


def hood():
    inner = offset_line(FRONT, -1.2)
    inner[0], inner[-1] = (60.4, 62.6), (91.0, 72.8)
    x0, x1 = HOOD
    return spun([("line", (x0, 58.7), (x0, 62.6)), ("line", (x0, 62.6), FRONT[0]), ("curve", *FRONT), ("line", FRONT[-1], (x1 - 0.05, 74.0)), ("line", (x1 - 0.05, 74.0), (x1 - 0.05, 72.8)),
                 ("line", (x1 - 0.05, 72.8), inner[-1]), ("curve", *inner[::-1]), ("line", inner[0], (60.4, 58.7)), ("line", (60.4, 58.7), (x0, 58.7))])


def spot(angle, r, x):
    return along(angle, (x, r))[0]


def block(angle, x0, x1, r0, r1, width, fillet=1.0):
    """Machined block standing on the carrier at an angle about the axis."""
    body = bd.Pos((x0 + x1) / 2, (r0 + r1) / 2, 0) * bd.Box(x1 - x0, r1 - r0, width)
    return bd.Rot(angle, 0, 0) * bd.fillet(body.edges().filter_by(bd.Axis.X), fillet)


def sector(x0, x1, r0, r1, a0, a1):
    return bd.Rot(a0, 0, 0) * bd.revolve(bd.Face(bd.Wire.make_polygon([(x0, r0, 0), (x1, r0, 0), (x1, r1, 0), (x0, r1, 0)], close=True)), bd.Axis.X, a1 - a0)


def beside(angle, r, s, x):
    """Point s mm along the tangent from (r, angle), towards smaller angles, at station x."""
    c, d = cos(radians(angle)), sin(radians(angle))
    return x, r * c + s * d, r * d - s * c


def pump(parts):
    """Turned about the tangent at the pump's place."""
    axis = (0, sin(radians(PUMP)), -cos(radians(PUMP)))
    return [lathe(points, c, beside(PUMP, 58.5, 0, 85.0), axis) for points, c in parts]


def fitting(angle, d, x0, x1):
    """Push-in fitting: fluted blue knob on a steel spigot."""
    y, z = along(angle, (0, R_FIT))[0][1:]
    knob = lathe([(x0, 1.0), (x0, 0.36 * d), (x0 + 1.5, 0.5 * d), (x1 - 1.5, 0.5 * d), (x1, 0.36 * d), (x1, 1.0)], 0.3)
    knob = knob - [bd.Rot(a, 0, 0) * bd.Pos((x0 + x1) / 2 - 1.5, 0.56 * d, 0) * bd.Cylinder(0.12 * d, x1 - x0, rotation=(0, 90, 0)) for a in around(8)]
    return bd.Pos(0, y, z) * (knob - bd.Pos(50, 0, 0) * bd.Cylinder(0.2 * d + 0.02, 40, rotation=(0, 90, 0)))


def spigot(angle, d, x0, x1):
    y, z = along(angle, (0, R_FIT))[0][1:]
    return bd.Pos(0, y, z) * lathe([(x0, 0.11 * d), (x1, 0.11 * d), (x1, 0.2 * d), (x0, 0.2 * d)], 0.0)


def chips():
    """Parts on the controller board, on its front face (x = 88)."""
    out = []
    for a, r, dx, dr, w in ((141, 60, 1.6, 12, 12), (125, 58, 1.4, 6, 8), (156, 53, 1.2, 5, 5), (169, 62, 4.0, 8, 10), (183, 55, 1.6, 7, 9), (210, 56, 2.2, 9, 7), (117, 63, 3.0, 5, 5), (155, 64, 1.0, 4, 4)):
        out.append(bd.Rot(a, 0, 0) * bd.Pos(88.0 - dx / 2, r, 0) * bd.Box(dx, dr, w))
    return out


def capacitors():
    return [bd.Rot(a, 0, 0) * lathe([(76.5, 0), (76.5, 3.9), (88.0, 3.9), (88.0, 0)], 0.5, (0, 61.0, 0)) for a in (191, 200)]


def connector():
    """Eight-pin socket behind the window, facing outwards."""
    y0, y1 = 58.0, 71.5
    body = bd.Pos(99.6, (y0 + y1) / 2, 0) * bd.Box(8.1, y1 - y0, 14.0) - bd.Pos(99.6, y1, 0) * bd.fillet(bd.Box(6.0, 14.0, 11.0).edges().filter_by(bd.Axis.Y), 0.8)
    return bd.Rot(WINDOW, 0, 0) * body


def contacts():
    out = []
    for x in (98.3, 100.9):
        out += [bd.Rot(WINDOW, 0, 0) * bd.Pos(x, 66.75, (i - 1.5) * 2.54) * bd.Box(0.6, 4.5, 0.6) for i in range(4)]
    return out


def window():
    return bd.Rot(WINDOW, 0, 0) * bd.Pos(100.2, 74, 0) * bd.Box(12.4, 14, 11.8)


def screw():
    return radial_screw(112.0, 74.0, 7.0, 2.4, 3.0) + bd.Pos(112.0, 71.9, 0) * bd.Cylinder(1.47, 4.4, rotation=(90, 0, 0))


def standoffs():
    """Six pillars between the carrier and the compressor cover, four between the board and the carrier."""
    return ([bd.Rot(a, 0, 0) * bd.Pos(99.65, 57.0, 0) * bd.Cylinder(2.5, 8.3, rotation=(0, 90, 0)) for a in (35, 85, 135, 180, 225, 330)]
            + [bd.Rot(a, 0, 0) * bd.Pos(91.8, r, 0) * bd.Cylinder(1.8, 4.4, rotation=(0, 90, 0)) for a, r in ((114, 49), (114, 66.5), (214, 49), (214, 66.5))])


IN, OUT = beside(PUMP, 58.5, -25.0, 85.0), beside(PUMP, 58.5, 25.0, 85.0)
SUCTION = along(BIG, (64.05, R_FIT), (69.0, R_FIT)) + along(21, (72.0, 49.5)) + along(-2, (72.5, 47.5)) + along(-18, (72.5, 47.5)) + along(-32, (73.0, 48.5)) + [beside(PUMP, 58.5, -33.0, 85.0), IN]
PRESSURE = [OUT, beside(PUMP, 58.5, 31.0, 85.0)] + along(255, (88.0, 46.0)) + [p for a in range(268, 368, 12) for p in along(a, (88.0, 45.0))] + along(FEED, (88.0, 45.0), (88.0, 54.0))
IGNITER_LEAD = along(LEAD, (100.0, 69.0), (100.0, 80.0)) + along(281.5, (112.0, 85.0)) + along(IGNITER, (128.0, 97.0), (150.0, 98.0), (150.0, 91.0))
IGNITER_FUEL = along(START, (100.0, 69.0), (100.0, 79.6)) + along(276, (117.0, 79.6)) + along(IGNITER, (130.0, 79.6), (142.0, 79.6))

SPEC = [
    ("hood", "hood", "hood_purple", [("part", "Shell", hood), ("cut_part", "Window", window), ("cut_pins", "ScrewHoles", 112.0, 66.0, 76.0, 3.0, *HOOD_SCREWS),
                                     *[("cut_part", f"Spigot{a:.0f}", lambda a=a, d=d: bd.Rot(a, 0, 0) * bd.Pos(60, R_FIT, 0) * bd.Cylinder(d, 12, rotation=(0, 90, 0))) for a, d in ((BIG, 3.05), (SMALL, 1.85), (WIRES, 3.0))],
                                     ("cut_pins", "LeadHole", 100.0, 66.0, 78.0, 4.0, 1, LEAD), ("cut_pins", "FuelHole", 100.0, 66.0, 78.0, 4.0, 1, START)]),
    ("hood", "hood_screws", "fastener", [("part", "Screw", screw)]),
    ("fittings", "fuel_fitting", "fitting_blue", [("part", "Knob", fitting, BIG, 15.0, 45.0, 55.0)]),
    ("fittings", "fuel_spigot", "polished_steel", [("part", "Tube", spigot, BIG, 15.0, 43.2, 64.0)]),
    ("fittings", "lubrication_fitting", "fitting_blue", [("part", "Knob", fitting, SMALL, 9.0, 48.0, 56.0)]),
    ("fittings", "lubrication_spigot", "polished_steel", [("part", "Tube", spigot, SMALL, 9.0, 46.5, 68.0)]),
    ("fuel_control", "controls_carrier", "anodised_alu", [ring("Plate", *CARRIER, 48.0, 70.8, 0.2), ("cut_sweep", "FeedHole", FEED_PATH, 3.0, 6.0), ("cut_sweep", "OilHole", LUBE_PATH, 2.0, 5.0),
                                                          ("cut_pin_circle", "Lightening", (94.7, 0, 0), (1, 0, 0), 59.5, 9.0, 6.0, 1, 245.0), ("cut_pin_circle", "Lightening2", (94.7, 0, 0), (1, 0, 0), 59.5, 9.0, 6.0, 1, 203.0)]),
    ("fuel_control", "standoffs", "brass", [("part", "Pillars", standoffs)]),
    ("fuel_control", "pump_motor", "satin_black", [("part", "Can", pump, [([(-21.0, 0), (-21.0, 9.0), (6.0, 9.0), (6.0, 0)], 0.6)])]),
    ("fuel_control", "pump_head", "machined_steel", [("part", "Head", pump, [([(6.0, 0), (6.0, 9.0), (21.0, 9.0), (21.0, 0)], 0.4), ([(21.0, 0), (21.0, 2.6), (25.0, 2.2), (25.0, 0)], 0.0)])]),
    ("fuel_control", "pump_inlet", "brass", [("part", "Nipple", pump, [([(-25.0, 0), (-25.0, 2.0), (-21.0, 2.6), (-21.0, 0)], 0.0)])]),
    ("fuel_control", "fuel_valve", "anodised_alu", [("part", "Block", block, FEED, 84.0, 94.0, 54.0, 71.0, 13.0)]),
    ("fuel_control", "fuel_valve_coil", "satin_black", [("part", "Coil", lambda: bd.Rot(FEED, 0, 0) * lathe([(70.5, 0), (70.5, 5.2), (84.0, 5.2), (84.0, 0)], 0.5, (0, 60.5, 0)))]),
    ("fuel_control", "lubrication_valve", "anodised_alu", [("part", "Block", block, LUBE, 82.0, 94.0, 51.0, 67.0, 13.0)]),
    ("fuel_control", "lubrication_valve_coil", "satin_black", [("part", "Coil", lambda: bd.Rot(LUBE, 0, 0) * lathe([(73.0, 0), (73.0, 4.6), (82.0, 4.6), (82.0, 0)], 0.5, (0, 58.5, 0)))]),
    ("fuel_control", "suction_hose", "hose_amber", [("sweep", "Hose", SUCTION, 4.0, 5.0)]),
    ("fuel_control", "pressure_pipe", "copper", [("sweep", "Pipe", PRESSURE, 2.6, 4.0)]),
    ("controller", "controller_board", "board_green", [("part", "Board", sector, 88.0, 89.6, 46.0, 69.0, *BOARD)]),
    ("controller", "controller_chips", "chip_black", [("part", "Chips", chips)]),
    ("controller", "controller_capacitors", "polished_alloy", [("part", "Cans", capacitors)]),
    ("controller", "connector_socket", "nylon_black", [("part", "Socket", connector)]),
    ("controller", "connector_pins", "brass", [("part", "Pins", contacts)]),
    ("igniter_lines", "igniter_lead", "cable_red", [("sweep", "Lead", IGNITER_LEAD, 2.4, 5.0)]),
    ("igniter_lines", "igniter_fuel_line", "polished_steel", [("sweep", "Line", IGNITER_FUEL, 2.0, 5.0)]),
    ("igniter_lines", "grommets", "satin_black", [("part", "Rings", lambda: [bd.Rot(a, 0, 0) * lathe([(71.4, d / 2 + 0.05), (71.4, 3.0), (72.5, 3.0), (72.5, 1.98), (74.2, 1.98), (74.2, 3.0), (75.4, 3.0), (75.4, d / 2 + 0.05)],
                                                                                                      0.0, (100.0, 0, 0), (0, 1, 0)) for a, d in ((LEAD, 2.4), (START, 2.0))])]),
]
REPEATS = {"hood_screws": HOOD_SCREWS}
WHOLE = [label for _, label, _, _ in SPEC if label not in ("hood", "controls_carrier")]
PREFIX = "p400_"


@glb("../GLB/p400_hood.glb", tolerance=0.08, angle=10)
@stl("../STL/p400_hood.stl")
@step("../STEP/p400_hood.step")
def p400_hood():
    return component("hood_controls", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    p400_hood()
