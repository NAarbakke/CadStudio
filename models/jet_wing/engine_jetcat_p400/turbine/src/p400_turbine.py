# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Turbine of the JetCat P400: nozzle guide vanes with the turbine shroud, turbine wheel and its nut. Engine frame, mm.

Published: a one-piece wheel of a nickel alloy with 23 blades, 1.27 mm thick at the tip. Assumed: the diameters (89.6 mm over the blades,
which passes the stated 0.67 kg/s), 17 guide vanes, all angles and the disc's shape. The guide vanes turn the gas to 66 degrees, the
wheel turns it back to nearly axial. The wheel turns towards +angle.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "jet_wing")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from jet_wing_frame import aft_screws, around, component, ring, spun
from lib.airfoils import airfoil, turbine_stations
from lib.shapes import lathe
from p400_frame import BLADES, NGV_X, R_ROOT, R_SHROUD, R_TURBINE, ROTOR_X, VANES

# rows: r, axial width, tangential rise, inlet angle, outlet angle, thickness, trailing edge, nose radius
VANE = [(27.0, 12.0, 9.5, 0, 64, 2.6, 0.5, 0.8), (48.0, 12.0, 12.0, 0, 66, 3.0, 0.6, 0.9)]
BLADE = [(28.0, 13.0, -3.0, 42, -56, 3.0, 0.6, 0.7), (37.0, 12.0, -6.0, 30, -60, 2.2, 0.55, 0.5), (46.0, 11.0, -8.5, 8, -63, 1.27, 0.5, 0.35)]


def ngv():
    """Casting: inner ring with its web, vanes, and the outer ring that runs on as the turbine's shroud."""
    x0, x1 = NGV_X
    inner = lathe([(x0 - 2, 29.0), (x0, 29.0), (x0, 9.0), (x0 + 2.5, 9.0), (x0 + 2.5, 28.2), (x1, 28.2), (x1, R_ROOT), (x0 - 2, R_ROOT)], 0.0)
    outer = lathe([(x0 - 2, R_SHROUD), (278.5, R_SHROUD), (278.5, 47.5), (x0 - 2, 47.5)], 0.0)
    vane = airfoil(turbine_stations(VANE, (x0 + x1) / 2, R_ROOT - 0.6, R_SHROUD + 0.8, 3))
    body = bd.Part() + inner + outer
    for a in around(VANES):
        body = body + bd.Rot(a, 0, 0) * vane
    for a in around(6):
        body = body - bd.Rot(a, 0, 0) * bd.Pos(x0 + 1, 20.0, 0) * bd.Cylinder(1.3, 6, rotation=(0, 90, 0))
    if len(body.solids()) != 1:
        raise ValueError(f"the guide vane ring came out as {len(body.solids())} pieces")
    return body


def wheel():
    """Blades and disc in one piece; blade tips turned to the running clearance of 0.4 mm."""
    x0, x1 = ROTOR_X
    disc = spun([("line", (x0, 4.51), (x0, 11.0)), ("curve", (x0, 11.0), (x0 + 3.4, 15.0), (x0 + 4.4, 21.0), (x0 + 2.4, 26.0), (x0, 27.5)), ("line", (x0, 27.5), (x0, R_ROOT)),
                 ("line", (x0, R_ROOT), (x1, R_ROOT)), ("line", (x1, R_ROOT), (x1, 27.5)), ("curve", (x1, 27.5), (x1 - 2.4, 26.0), (x1 - 4.4, 21.0), (x1 - 2.6, 14.0), (280.0, 9.0)),
                 ("line", (280.0, 9.0), (280.0, 4.51)), ("line", (280.0, 4.51), (x0, 4.51))])
    blade = airfoil(turbine_stations(BLADE, (x0 + x1) / 2, R_ROOT - 0.8, R_TURBINE + 1.5, 4))
    blade = blade & ring_solid(250.0, 290.0, 10.0, R_TURBINE)
    body = disc
    for a in around(BLADES):
        body = body + bd.Rot(a, 0, 0) * blade
    if len(body.solids()) != 1:
        raise ValueError(f"the turbine wheel came out as {len(body.solids())} pieces")
    return body


def ring_solid(x0, x1, r0, r1):
    return lathe([(x0, r0), (x1, r0), (x1, r1), (x0, r1)], 0.0)


SPEC = [
    (None, "guide_vane_ring", "hot_alloy", [("part", "Casting", ngv)]),
    (None, "guide_vane_screws", "fastener", [("part", "Heads", aft_screws, NGV_X[0] + 2.5, 20.0, around(6), 4.4), ("axial_pins", "Shanks", 244.6, 20.0, 2.46, 6.2, 6, 0.0)]),
    (None, "turbine_wheel", "hot_alloy", [("part", "Wheel", wheel)]),
    (None, "turbine_nut", "dark_steel", [("hex_circle", "Nut", (283.0, 0, 0), (1, 0, 0), 0.0, 10.0, 6.0, 1), ("cut_lathe", "Bore", [(279, 0), (279, 3.51), (287, 3.51), (287, 0)], 0.0),
                                         ("cut_lathe", "Edge", [(284.8, 5.8), (286.1, 5.0), (286.1, 6.5), (284.8, 6.5)], 0.0)]),
]
REPEATS = {}
WHOLE = ("turbine_wheel", "turbine_nut", "guide_vane_screws")
PREFIX = "p400_"


@glb("../GLB/p400_turbine.glb", tolerance=0.06, angle=10)
@stl("../STL/p400_turbine.stl")
@step("../STEP/p400_turbine.step")
def p400_turbine():
    return component("turbine", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    p400_turbine()
