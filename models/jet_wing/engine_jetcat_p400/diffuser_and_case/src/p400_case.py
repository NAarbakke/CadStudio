# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Diffuser body, shaft tunnel and pressure case of the JetCat P400. Engine frame, mm.

The case's outside, its groove for the mounting clamp and the five screws come from JetCat's drawing. The diffuser is assumed: 17 wedge
vanes between the impeller and the turn, then 35 cambered vanes that take the swirl out ahead of the combustor.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "jet_wing")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from math import cos, radians, sin

import build123d as bd
from cad import glb, step, stl
from jet_wing_frame import aft_screws, around, component, radial_screw, ring, spun
from lib.shapes import tip_radius
from p400_frame import CASE_SCREWS, FEED_PATH, FLANGE_SCREWS, IGNITER, LUBE, LUBE_PATH, R_CASE

SCREW_X, FLANGE_R = 120.5, 53.5
WEDGE_FIRST = 17.2                              # keeps the lubrication line between two wedge vanes
OUTER = [(113.2, 54.0), (113.2, 63.5), (115.5, 65.6), (119.0, 66.2), (136.0, 66.2), (136.0, 63.8), (121.0, 63.8), (118.2, 60.0), (119.6, 49.0), (122.0, 34.0),
         (128.0, 22.0), (136.0, 22.0), (136.0, 13.0), (126.5, 13.0), (126.5, 7.6), (125.2, 7.6), (125.2, 13.9), (122.4, 17.5), (118.5, 34.0), (116.0, 49.0), (115.4, 53.5)]


def case():
    def lines(*pts):
        return [("line", p, q) for p, q in zip(pts, pts[1:])]
    out = [(115.0, 74.0), (140.3, 74.0), (154.6, 75.0), (155.8, 75.0), (155.8, 73.0), (185.9, 73.0), (185.9, 75.0), (187.6, 75.2), (200.9, 74.0), (240.4, 74.0)]
    back = [(259.3, 70.0), (274.4, 63.6), (275.4, 62.6), (275.4, 47.6), (273.9, 47.6), (273.9, 62.4), (258.6, 68.8)]
    inside = [(240.4, 72.8), (188.5, 72.8), (186.8, 71.8), (154.9, 71.8), (153.2, 72.8), (115.0, 72.8), (115.0, 74.0)]
    body = spun(lines(*out) + [("arc", out[-1], (250.3, 72.95), back[0])] + lines(*back) + [("arc", back[-1], (250.0, 71.75), inside[0])] + lines(*inside))
    for a in around(*CASE_SCREWS):
        body = body - bd.Rot(a, 0, 0) * bd.Pos(SCREW_X, 73, 0) * bd.Cylinder(2.0, 10, rotation=(90, 0, 0))
    body = body - bd.Rot(IGNITER, 0, 0) * bd.Pos(150, 73, 0) * bd.Cylinder(3.5, 10, rotation=(90, 0, 0))
    for a in around(*FLANGE_SCREWS):
        body = body - bd.Rot(a, 0, 0) * bd.Pos(274.6, FLANGE_R, 0) * bd.Cylinder(1.5, 6, rotation=(0, 90, 0))
    return body


def wedge_vanes(n=17):
    """Radial diffuser vanes: straight wedges that lean 62 degrees from the radius in the direction the rotor turns."""
    d, m = (cos(radians(62)), sin(radians(62))), (-sin(radians(62)), cos(radians(62)))

    def p(length, half):
        return (105.75, 57.0 + length * d[0] + half * m[0], length * d[1] + half * m[1])
    vane = bd.extrude(bd.Face(bd.Wire.make_polygon([p(0, 0.25), p(11.6, 1.2), p(11.6, -1.2), p(0, -0.25)], close=True)), amount=7.7, dir=(1, 0, 0))
    return [bd.Rot(a, 0, 0) * vane for a in around(n, WEDGE_FIRST)]


def bosses():
    """Pads in the turn that take the five case screws."""
    return [bd.Rot(a, 0, 0) * bd.Pos(SCREW_X, 69.2, 0) * bd.Cylinder(2.9, 6.6, rotation=(90, 0, 0)) for a in around(*CASE_SCREWS)]


def case_screw():
    return radial_screw(SCREW_X, R_CASE, 7.7, 2.3, 3.0) + bd.Pos(SCREW_X, 71.0, 0) * bd.Cylinder(2.0, 6.0, rotation=(90, 0, 0))


SPEC = [
    ("diffuser", "diffuser_body", "machined_steel", [
        ("lathe", "Body", OUTER, 0.0), ("part", "WedgeVanes", wedge_vanes),
        ("blades", "SwirlVanes", 128.0, [(65.8, 15.0, 1.1, 18, 26), (tip_radius(72.6, 15.0, 1.1, 18), 15.0, 1.0, 18, 26)], 35, CASE_SCREWS[1] + 36 / 7),
        ("part", "Bosses", bosses), ("cut_pins", "ScrewHoles", SCREW_X, 67.9, 74.0, 4.0, *CASE_SCREWS),
        ("cut_axial_pins", "TunnelScrewHoles", 134.0, 19.5, 2.5, 6.0, 6, 30.0), ("cut_sweep", "OilHole", LUBE_PATH, 2.0, 5.0)]),
    ("diffuser", "shaft_tunnel", "machined_steel", [
        ("lathe", "Tunnel", [(134.5, 11.0), (134.5, 12.95), (136.0, 12.95), (136.0, 22.0), (138.5, 22.0), (138.5, 17.0), (242.5, 17.0), (242.5, 23.0), (245.0, 23.0), (245.0, 14.5),
                             (140.0, 14.5), (138.0, 11.0)], 0.0),
        ("cut_axial_pins", "FrontHoles", 137.2, 19.5, 2.6, 6.0, 6, 30.0), ("cut_axial_pins", "RearHoles", 243.7, 20.0, 2.6, 6.0, 6, 0.0),
        ("cut_pins", "AirHolesFront", 150.0, 10.0, 20.0, 2.5, 6, 0.0), ("cut_pins", "AirHolesRear", 206.0, 10.0, 20.0, 2.5, 6, 30.0)]),
    ("diffuser", "tunnel_screws", "fastener", [("part", "Heads", aft_screws, 138.5, 19.5, around(6, 30.0), 4.4), ("axial_pins", "Shanks", 134.9, 19.5, 2.46, 7.4, 6, 30.0)]),
    ("diffuser", "lubrication_line", "polished_steel", [("sweep", "Line", LUBE_PATH, 2.0, 5.0)]),
    ("case", "pressure_case", "anodised_alu", [("part", "Case", case)]),
    ("case", "case_screws", "fastener", [("part", "Screw", case_screw)]),
    ("case", "flange_gasket", "copper", [ring("Gasket", 275.4, 277.0, 47.6, 58.5, 0.2), ("cut_axial_pins", "Holes", 276.2, FLANGE_R, 3.0, 6.0, *FLANGE_SCREWS)]),
]
REPEATS = {"case_screws": CASE_SCREWS}
WHOLE = ("tunnel_screws", "case_screws", "lubrication_line")
PREFIX = "p400_"


@glb("../GLB/p400_case.glb", tolerance=0.08, angle=10)
@stl("../STL/p400_case.stl")
@step("../STEP/p400_case.step")
def p400_case():
    return component("diffuser_and_case", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    p400_case()
