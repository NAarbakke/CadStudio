# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Spars, ribs and closing walls of the jet wing. Wing frame, mm.

All assumed: the builders state a carbon and glass-fibre wing on a carbon frame, but no drawing of it is published. Three swept spars, seven ribs
a side with two of them over the engine pylons, and a centre box behind the opening for the parachute. The yellow wall of that opening is
visible in the photographs.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "jet_wing")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import jet_wing_frame  # noqa: F401  (first: it puts every component's folder on the path)

import build123d as bd
import wing_shape as w
from cad import glb, step, stl
from jet_wing_frame import component, sided
from wing_ports import PORTS

SPARS = {"front_spar": (0.16, 10.0), "main_spar": (0.36, 18.0), "rear_spar": (0.68, 10.0)}      # share of the chord, thickness
RIBS = (207.0, 320.0, 456.0, 548.0, 680.0, 820.0, 998.0)
CENTRE_RIBS = (-188.0, -70.0, 70.0, 188.0)
RIB_T, WALL = 8.0, 4.0
HOLES = (0.09, 0.26, 0.52, 0.80)                # shares of the chord with a hole in every rib
PIPE_Y, LINK_Y, CABLE_Y = 400.0, 290.0, 502.0   # stations where a fuel pipe, the tanks' link and the engine cables pass the spars
VENT_Y = PORTS["vent_port"][2]                    # and the tanks' vent, through the rear spar


def across(y, s, r, length=60.0):
    """Cylinder through a spar at station y, square to the wing's span."""
    x, z = w._line(y, s, 0)
    return bd.Pos(x, y, z) * bd.Cylinder(r, length, rotation=(0, 90, 0))


def spar(name):
    s, t = SPARS[name]
    body = w.slab(s, t, w.Y_ROOT, w.Y_TIP) & w.cavity()
    if name == "front_spar":
        body = body - across(PIPE_Y, s, 5.2)
    if name == "main_spar":
        body = body - across(LINK_Y, s, 7.2)
    if name == "rear_spar":
        body = body - across(VENT_Y, s, 3.2)
    return w.one(body - across(CABLE_Y, s, 13.0), name)


def centre_spar(name):
    s, t = SPARS[name]
    return w.one(w.slab(s, t, -w.Y_ROOT, w.Y_ROOT) & w.cavity_centre(), name)


def holes(y, shares):
    out = []
    for s in shares:
        (x, z0), (_, z1) = w._line(y, s, -1), w._line(y, s, 1)
        out.append(bd.Pos(x, y, (z0 + z1) / 2) * bd.Cylinder(0.62 * ((z1 - z0) / 2 - w.SKIN), 40, rotation=(90, 0, 0)))
    return out


def rib(y):
    """Rib in up to four pieces between the spars."""
    body = bd.Pos(-150, y, 60) * bd.Box(1400, RIB_T, 400) & w.cavity()
    for s, t in SPARS.values():
        body = body - w.slab(s, t + 0.2, w.Y_ROOT, w.Y_TIP, 5.0)
    for hole in holes(y, HOLES):
        body = body - hole
    return body - w.notch_tool(WALL + 0.1) if y < 260 else body


def centre_rib(y):
    body = bd.Pos(-150, y, 60) * bd.Box(1400, RIB_T, 400) & w.cavity_centre()
    for name in ("main_spar", "rear_spar"):
        s, t = SPARS[name]
        body = body - w.slab(s, t + 0.2, -w.Y_ROOT, w.Y_ROOT, 5.0)
    for hole in holes(y, (0.52,)):
        body = body - hole
    return body - w.front_tool(0.1) - w.notch_tool(WALL + 0.1)


def opening_wall():
    return w.one(w.outer_centre() & (w.front_tool(-0.02) - w.front_tool(-WALL, -160.0, 310.0)), "opening wall")


def notch_wall(centre):
    """Web that closes the trailing-edge notch, in the centre section or in the wing beside it."""
    return (w.notch_tool(WALL) - w.notch_tool(0.0)) & (w.cavity_centre() if centre else w.cavity())


WING = [("wing_frame", name, "carbon_black", [("part", "Spar", spar, name)]) for name in SPARS]
WING += [("wing_frame", f"rib_{i}", "rib_board", [("part", "Rib", rib, y)]) for i, y in enumerate(RIBS, 1)]
WING += [("wing_frame", "notch_wall", "carbon_black", [("part", "Wall", notch_wall, False)])]
SPEC = [(f"{side}_{g}", label, f, ops) for side in ("right", "left") for g, label, f, ops in sided(WING, side)]
SPEC += [("centre_box", f"centre_{name}", "carbon_black", [("part", "Spar", centre_spar, name)]) for name in ("main_spar", "rear_spar")]
SPEC += [("centre_box", f"centre_rib_{i}", "rib_board", [("part", "Rib", centre_rib, y)]) for i, y in enumerate(CENTRE_RIBS, 1)]
SPEC += [("centre_box", "centre_notch_wall", "carbon_black", [("part", "Wall", notch_wall, True)]),
         ("centre_box", "parachute_opening_wall", "trim_yellow", [("part", "Wall", opening_wall)])]
REPEATS = {}


@glb("../GLB/wing_structure.glb", tolerance=0.3, angle=10)
@stl("../STL/wing_structure.stl")
@step("../STEP/wing_structure.step")
def wing_structure():
    return component("structure", SPEC, REPEATS)


if __name__ == "__main__":
    wing_structure()
