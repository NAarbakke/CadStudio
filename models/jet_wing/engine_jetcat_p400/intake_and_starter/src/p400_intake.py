# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Intake lip, starter motor and the three-legged spider that carries it, JetCat P400. Engine frame, mm.

From JetCat's drawing: nose cap, legs at 0, 120 and 240 degrees, finned motor, collar, and the hood's front at x = 59. The lip's curve, the
inside of the motor and the clutch are assumed: a brushless motor whose rubber-lined cup grips the compressor nut while starting.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "jet_wing")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from math import cos, pi, sin

import build123d as bd
from cad import glb, step, stl
from jet_wing_frame import around, component, offset_line, outline, ring, spun, turned
from lib.shapes import lathe, sweep
from p400_frame import R_TIP, TIP_GAP, WIRES, along

LIP_R, LIP_X = 54.0, 59.1                       # where the bell turns flat, station of its front face


def lip():
    """Bell mouth: a quarter ellipse from the flat front ring to the compressor cover."""
    r0 = R_TIP + TIP_GAP
    inner = [(79.0 - (79.0 - LIP_X) * sin(pi / 2 * i / 10), LIP_R - (LIP_R - r0) * cos(pi / 2 * i / 10)) for i in range(10, -1, -1)]
    outer = offset_line(inner, 1.2)
    outer[0], outer[-1] = (LIP_X + 1.2, LIP_R), (79.0, r0 + 1.2)
    return spun([("curve", *inner), ("line", inner[-1], outer[-1]), ("curve", *outer[::-1]), ("line", outer[0], (LIP_X + 1.2, 58.5)),
                 ("line", (LIP_X + 1.2, 58.5), (LIP_X, 58.5)), ("line", (LIP_X, 58.5), inner[0])])


def spider():
    """Nose cap with three legs: a radial web under a band that widens from the cap to the foot on the hood."""
    body = lathe([(0, 0), (0, 5.7), (4.6, 21.6), (6.0, 22.5), (13.5, 22.5), (13.5, 0)], 1.0)
    edge = [(20.0, 22.5), (30.0, 25.5), (40.0, 34.5), (50.0, 48.0), (59.0, 60.0)]
    inner = offset_line(edge, -2.6)
    inner[0], inner[-1] = (20.0, 19.9), (59.0, 55.7)
    web = bd.Face(outline([("line", (12.0, 18.2), (57.0, 18.2)), ("line", (57.0, 18.2), (59.0, 22.0)), ("line", (59.0, 22.0), (59.0, 58.0)), ("line", (59.0, 58.0), (50.0, 47.0)),
                           ("curve", (50.0, 47.0), (40.0, 33.5), (30.0, 24.5), (20.0, 21.5)), ("line", (20.0, 21.5), (12.0, 21.5)), ("line", (12.0, 21.5), (12.0, 18.2))]))
    band = bd.Face(outline([("line", (12.0, 22.5), (20.0, 22.5)), ("curve", *edge), ("line", edge[-1], inner[-1]), ("curve", *inner[::-1]), ("line", inner[0], (12.0, 19.9)), ("line", (12.0, 19.9), (12.0, 22.5))]))
    plan = bd.extrude(bd.Plane.XZ * bd.make_face(bd.Polyline((11.0, -8.0), (24.0, -8.0), (60.0, -14.0), (60.0, 14.0), (24.0, 8.0), (11.0, 8.0), close=True)), amount=-80)
    leg = bd.extrude(web, amount=1.6, both=True) + (bd.extrude(band, amount=16.0, both=True) & plan)
    for a in around(3):
        body = body + bd.Rot(a, 0, 0) * leg
    body = body - lathe([(11.0, 0), (11.0, 17.6), (60.0, 17.6), (60.0, 0)], 0.0)          # room for the motor
    if len(body.solids()) != 1:
        raise ValueError(f"the spider came out as {len(body.solids())} pieces")
    return body


def wires():
    """The three motor leads, from the collar behind one leg into the hood."""
    return [sweep([(x, *p) for x, *p in along(WIRES + d, (51.0, 15.1), (53.5, 22.0), (55.5, 48.0), (55.0, 61.8), (66.0, 61.8))], 1.7, 3.0) for d in (-1.8, 0.0, 1.8)]


SPEC = [
    ("intake", "intake_lip", "polished_alloy", [("part", "Bell", lip)]),
    ("intake", "starter_spider", "nylon_black", [("part", "Spider", spider)]),
    ("starter", "motor_case", "satin_black", [ring("Case", 14.6, 47.0, 14.5, 15.8, 0.3), ("fins", "Fins", [(16.0, 15.6), (45.6, 15.6), (45.6, 17.0), (16.0, 17.0)], 1.3, 30, 0.0),
                                              ("lathe", "FrontWall", [(14.6, 3.0), (16.2, 3.0), (16.2, 14.6), (14.6, 14.6)], 0.0)]),
    ("starter", "motor_pilot", "machined_steel", [turned("Pilot", [(11.0, 0), (11.0, 6.0), (13.5, 6.0), (13.5, 14.0), (14.6, 14.0), (14.6, 0)], 0.0)]),
    ("starter", "motor_collar", "machined_steel", [turned("Collar", [(45.0, 3.2), (45.0, 14.4), (47.0, 14.4), (47.0, 14.6), (55.0, 14.6), (55.0, 9.0), (49.0, 9.0), (49.0, 3.2)], 0.0)]),
    ("starter", "motor_stator", "dark_steel", [ring("Core", 21.0, 41.0, 8.3, 14.45, 0.2), ("cut_axial_pins", "Slots", 31.0, 11.2, 3.6, 30.0, 9, 20.0)]),
    ("starter", "motor_windings", "copper", [("axial_pins", "Slots", 31.0, 11.2, 3.5, 24.0, 9, 20.0), ring("FrontTurns", 17.4, 20.98, 8.7, 13.9, 1.0), ring("RearTurns", 41.02, 44.6, 8.7, 13.9, 1.0)]),
    ("starter", "motor_rotor", "machined_steel", [turned("Rotor", [(16.4, 0), (16.4, 2.0), (21.5, 2.0), (21.5, 7.8), (40.5, 7.8), (40.5, 2.5), (60.0, 2.5), (60.0, 0)], 0.2)]),
    ("starter", "clutch_cup", "anodised_alu", [turned("Cup", [(57.0, 2.5), (57.0, 6.0), (60.0, 9.6), (69.4, 9.6), (69.4, 7.8), (61.5, 7.8), (61.5, 2.5)], 0.3)]),
    ("starter", "clutch_ring", "satin_black", [ring("Liner", 64.0, 69.2, 6.4, 7.8, 0.3)]),
    ("starter", "motor_wires", "satin_black", [("part", "Leads", wires)]),
]
REPEATS = {}
WHOLE = ("motor_wires", "motor_rotor", "motor_windings")
PREFIX = "p400_"


@glb("../GLB/p400_intake.glb", tolerance=0.08, angle=10)
@stl("../STL/p400_intake.stl")
@step("../STEP/p400_intake.step")
def p400_intake():
    return component("intake_and_starter", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    p400_intake()
