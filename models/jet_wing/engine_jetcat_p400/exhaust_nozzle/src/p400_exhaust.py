# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Exhaust nozzle of the JetCat P400: flange, outer cone, tail cone on five struts, temperature probe. Engine frame, mm.

From JetCat's drawing: the flange with three button screws, the 92 mm cylinder, the outer cone and the five narrow slots, 19 mm long.
Read here as the slots where the tabs of the tail cone's struts are welded in. The tail cone's shape and the probe's place are assumed; the
photographs show a thin tube that leaves the nozzle and bends aft.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "jet_wing")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from jet_wing_frame import aft_screws, around, component, fit, sheet, spun
from p400_frame import EXIT, FLANGE, FLANGE_SCREWS, SLOTS, along

X0, X1, R = FLANGE
T, PROBE, PROBE_X = 0.8, 111.0, 291.0           # sheet thickness; angle and station of the temperature probe


def cone():
    """Outer wall and flange in one welded piece."""
    out = [(X1, 46.0), (325.0, 46.0), (333.0, 45.3), EXIT]
    inside = [(EXIT[0], EXIT[1] - T), (333.0, 45.3 - T), (325.0, 46.0 - T), (278.5, 46.0 - T)]
    flange = [(278.5, 47.55), (X0, 47.55), (X0, R - 0.6), (X0 + 0.6, R), (X1 - 0.6, R), (X1, R - 0.6)]
    loop = out + inside + flange
    return spun([("line", p, q) for p, q in zip(loop, loop[1:] + loop[:1])])


def struts():
    """Five sheet struts between the tail cone and the wall, each with a tab that fills its slot."""
    x = 305.5
    leg = bd.extrude(bd.Plane.XY * bd.make_face(bd.Polyline((x - 13, 28.4), (300.0, 26.8), (307.0, 24.5), (x + 9.5, 21.4), (x + 9.5, 45.2), (x + 9.5, 46.0), (x - 9.5, 46.0), (x - 9.5, 45.2), close=True)), amount=0.4, both=True)
    return [bd.Rot(a, 0, 0) * leg for a in around(*SLOTS)]


TAIL = [(289.6, 28.6), (300.0, 26.4), (315.0, 21.0), (332.0, 12.6), (346.0, 5.0)]

SPEC = fit([
    (None, "nozzle_cone", "nozzle_alloy", [("part", "Wall", cone), ("cut_axial_pins", "ScrewHoles", 281.0, 53.5, 3.0, 12.0, *FLANGE_SCREWS),
                                           ("cut_pins", "ProbeHole", PROBE_X, 40.0, 50.0, 2.02, 1, PROBE)]),
    (None, "tail_cone", "nozzle_alloy", [("part", "Shell", sheet, TAIL, T), ("lathe", "Tip", [(345.4, 0), (345.4, 5.2), (346.2, 5.4), (351.5, 1.6), (352.6, 0)], 0.0)]),
    (None, "tail_cone_struts", "nozzle_alloy", [("part", "Struts", struts)]),
    (None, "flange_screws", "fastener", [("part", "Heads", aft_screws, X1, 53.5, around(*FLANGE_SCREWS), 7.0), ("axial_pins", "Shanks", 279.4, 53.5, 2.96, 10.4, *FLANGE_SCREWS)]),
    (None, "temperature_probe", "polished_steel", [("sweep", "Sheath", along(PROBE, (PROBE_X, 34.0), (PROBE_X, 57.0), (PROBE_X + 48, 59.0), (PROBE_X + 85, 70.0)), 1.6, 6.0),
                                                   ("pins", "Gland", PROBE_X, 46.05, 50.0, 5.0, 1, PROBE)]),
], {"tail_cone_struts": ["tail_cone"], "nozzle_cone": ["tail_cone_struts"]})
REPEATS = {}
WHOLE = ("flange_screws", "temperature_probe", "tail_cone_struts")
PREFIX = "p400_"


@glb("../GLB/p400_exhaust.glb", tolerance=0.08, angle=10)
@stl("../STL/p400_exhaust.stl")
@step("../STEP/p400_exhaust.step")
def p400_exhaust():
    return component("exhaust_nozzle", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    p400_exhaust()
