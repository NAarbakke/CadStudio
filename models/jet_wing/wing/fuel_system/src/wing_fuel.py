# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Fuel system of the jet wing: two glass-fibre tanks and a collector on each side. Wing frame, mm.

Stated: about 30 litres of kerosene mixed with turbine oil, and separate glass-fibre tanks after fuel had attacked the foam core. The tanks'
shape and place are assumed: they fill the bays inboard of the engines, ahead of and behind the main spar. The four hold about 26 litres. Two
hoses a side leave the collector through the lower skin, one for each engine.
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
from lib.shapes import lathe, sweep
from wing_ports import PORTS, seat
from wing_structure import LINK_Y, PIPE_Y, SPARS, VENT_Y

WALL, Y0, Y1 = 1.5, 214.0, 434.0            # wall; ends of the tanks, clear of the pylon bolts
BAYS = {"forward": (0.175, 0.342), "aft": (0.380, 0.662)}      # shares of the chord
HOPPER = (0.092, 344.0, 436.0, 25.0)            # collector in the nose: share of the chord, ends, radius


def bay(name, inset):
    a, b = BAYS[name]
    pts = [(w.lead(y) + s * w.chord(y) + d * inset * 1.4, y) for y, s, d in ((Y0 + inset, a, 1), (Y0 + inset, b, -1), (Y1 - inset, b, -1), (Y1 - inset, a, 1))]
    return pts


def solid(name, inset):
    body = w.prism(bay(name, inset), -120, 260)
    return body & w.cavity(3.0 + inset)


def in_rib(y, inset=5.0):
    """Room round rib 2, which the tanks straddle."""
    return bd.Pos(-150, y, 60) * bd.Box(1400, 8.0 + 2 * inset, 400)


def tank(name):
    """Hollow tank in two chambers, joined by a neck through the rib's hole."""
    body = solid(name, 0.0) - in_rib(320.0) - (solid(name, WALL) - in_rib(320.0, 5.0 + WALL))
    s = 0.26 if name == "forward" else 0.52
    (x, z0), (_, z1) = w._line(320.0, s, -1), w._line(320.0, s, 1)
    neck = bd.Pos(x, 320, (z0 + z1) / 2) * bd.Rot(90, 0, 0)
    r = 0.62 * ((z1 - z0) / 2 - w.SKIN) - 1.0
    body = body - neck * bd.Cylinder(r - WALL, 18.0 + 2 * WALL + 2) + neck * (bd.Cylinder(r, 18.0 + 0.4) - bd.Cylinder(r - WALL, 40))
    if name == "aft":
        body = body - filler_hole(22.05)
        body = body - link(7.02) - vent(3.02)
    else:
        body = body - link(7.02) - feed(5.02)
    return body


def filler_hole(r):
    return seat("filler") * bd.Pos(0, 0, -12) * bd.Cylinder(r, 30)


def filler():
    """Neck with its flange on the skin, and a screwed cap with a finger bar."""
    return seat("filler") * bd.Pos(0, 0, 0.2) * lathe([(-20.0, 19.5), (-20.0, 22.0), (0.0, 22.0), (0.0, 33.0), (2.0, 33.0), (2.0, 19.5)], 0.0, (0, 0, 0), (0, 0, 1))


def cap():
    body = lathe([(-14.0, 0), (-14.0, 19.4), (2.0, 19.4), (2.0, 27.0), (6.0, 27.0), (6.0, 0)], lambda corner: 0.0 if corner[0] == 2.0 else 0.8, (0, 0, 0), (0, 0, 1), True)
    return seat("filler") * bd.Pos(0, 0, 0.2) * (body + bd.Pos(0, 0, 9) * bd.Rot(0, 0, 40) * bd.Box(44, 6, 6.5))


def point(y, s, dz=0.0):
    x, z = w._line(y, s, 0)
    return x, y, z + dz


def link(r):
    """Short pipe between the two tanks, through the main spar."""
    (x0, y, z0), (x1, _, z1) = point(LINK_Y, BAYS["forward"][1] - 0.006), point(LINK_Y, BAYS["aft"][0] + 0.006)
    _, _, z = point(LINK_Y, 0.36)
    return bd.Pos((x0 + x1) / 2, y, z) * bd.Cylinder(r, x1 - x0, rotation=(0, 90, 0))


def feed(r):
    """Pipe from the forward tank to the collector, through the front spar."""
    x0, _, _ = point(PIPE_Y, HOPPER[0])
    x1, _, z = point(PIPE_Y, 0.16)
    x2 = point(PIPE_Y, BAYS["forward"][0] + 0.008)[0]
    return bd.Pos((x0 + x2) / 2 + 9, PIPE_Y, z) * bd.Cylinder(r, x2 - x0 - 18, rotation=(0, 90, 0))


def vent(r):
    """From the aft tank level through the rear spar, down the mean line, and out below."""
    x, y = PORTS["vent_port"][1], VENT_Y
    xs, _, z = point(y, SPARS["rear_spar"][0])
    return sweep([(point(y, BAYS["aft"][1] - 0.006)[0], y, z), (xs + 16, y, z), (x, y, w._line(y, (x - w.lead(y)) / w.chord(y), 0)[1]), (x, y, w.z_at(x, y, -1) - 6)], 2 * r, 9.0)


def pipe(make, r):
    return make(r) - make(r - 1.0)


def vent_pipe():
    return vent(3.0)


def hopper():
    s, y0, y1, r = HOPPER
    a, b = bd.Vector(*point(y0, s)), bd.Vector(*point(y1, s))
    body = lathe([(0, 0), (0, r - 5), (4, r), ((b - a).length - 4, r), ((b - a).length, r - 5), ((b - a).length, 0)], 1.5, tuple(a), tuple(b - a))
    return body - feed(5.02)


def hoses():
    """From the collector's underside to the two bulkhead fittings in the lower skin."""
    out = []
    for name in ("fuel_port_inner", "fuel_port_outer"):
        _, x, y, _ = PORTS[name]
        out.append(bulkhead_line(x, y))
    return out


def bulkhead_line(x, y):
    y0 = min(max(y, HOPPER[1] + 14), HOPPER[2] - 14)
    a = point(y0, HOPPER[0])
    z = w.z_at(x, y, -1)
    return sweep([a, (a[0] + 34, y0, a[2]), (x, y, z + 24), (x, y, z + 7)], 6.0, 7.0) - hopper()


def bulkheads():
    out = []
    for name in ("fuel_port_inner", "fuel_port_outer"):
        _, x, y, r = PORTS[name]
        z = w.z_at(x, y, -1)
        out.append(lathe([(-16.0, 1.8), (-16.0, 3.4), (-6.0, 5.0), (-3.2, 5.0), (-3.2, 10.0), (-1.2, 10.0), (-1.2, r - 0.05), (5.0, r - 0.05), (7.0, 4.0), (7.0, 1.8)], 0.0, (x, y, z), (0, 0, 1)))
    return out


SIDE = [("fuel", "forward_tank", "glass_tank", [("part", "Tank", tank, "forward")]), ("fuel", "aft_tank", "glass_tank", [("part", "Tank", tank, "aft")]),
        ("fuel", "tank_link", "machined_steel", [("part", "Pipe", pipe, link, 7.0)]), ("fuel", "collector_feed", "machined_steel", [("part", "Pipe", pipe, feed, 5.0)]),
        ("fuel", "collector", "glass_tank", [("part", "Collector", hopper)]), ("fuel", "engine_feed_hoses", "hose_amber", [("part", "Hoses", hoses)]),
        ("fuel", "bulkhead_fittings", "brass", [("part", "Fittings", bulkheads)]), ("fuel", "tank_vent", "hose_white", [("part", "Vent", vent_pipe)]),
        ("fuel", "filler_neck", "machined_steel", [("part", "Neck", filler)]), ("fuel", "filler_cap", "cover_orange", [("part", "Cap", cap)])]
SPEC = [(f"{side}_{g}", label, f, ops) for side in ("right", "left") for g, label, f, ops in sided(SIDE, side)]
REPEATS = {}


@glb("../GLB/wing_fuel.glb", tolerance=0.3, angle=10)
@stl("../STL/wing_fuel.stl")
@step("../STEP/wing_fuel.step")
def wing_fuel():
    return component("fuel_system", SPEC, REPEATS)


if __name__ == "__main__":
    wing_fuel()
