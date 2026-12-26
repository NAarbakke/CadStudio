# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""One half of the Rockot payload fairing, in its own frame. Units mm.

X runs along the half's own axis from the nose tip aft, +Z points away from the split plane, which lies at z = -60: the user's
guide (Figure 4-3) draws the cross-section as two half circles of R1250 whose centres stand 60 mm either side of that plane.
Cones, lengths and the inside width of 2,520 are stated there. The guide names carbon-fibre skins on an aluminium honeycomb
core, mechanical locks along the split line and spring pushers; their sizes and number are assumed here.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "rockot_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from math import atan, cos, degrees, radians, sin, tan

import build123d as bd
from cad import glb, step, stl
from rockot_frame import FAIRING_END, component, fit, screws, steps

SPLIT = 60.0                                    # distance of the half's axis from the split plane
KNOTS = [(470.0, 307.0), (1730.0, 816.0), (3024.0, 1250.0), (FAIRING_END, 1250.0)]
SLOPES = [radians(30)] + [atan((q[1] - p[1]) / (q[0] - p[0])) for p, q in zip(KNOTS, KNOTS[1:])]
APEX = 470 - 307 / tan(SLOPES[0])               # where the 30 degree cone would end; the nose sphere touches it and x = 0
NOSE = -APEX * sin(SLOPES[0]) / (1 - sin(SLOPES[0]))
SKIN, CORE, INNER, WALL = 4.0, 36.0, 40.0, 50.0  # depths below the outside: outer skin, core, inner skin, blanket
CLOSEOUT, BASE = 25.0, 75.0                     # solid edge along the split plane and at the base


def chain(t):
    """(nose arc, polyline) of the outside moved inwards by t."""
    n = [(-sin(a), cos(a)) for a in SLOPES]
    r = NOSE - t
    tangent = (NOSE + r * n[0][0], r * n[0][1])
    half_turn = radians(60) / 2                 # the arc turns from the axis to the normal of the 30 degree cone
    arc = ((t, 0.0), (NOSE - r * cos(half_turn), r * sin(half_turn)), tangent)
    pts = [tangent]
    for i, (x, y) in enumerate(KNOTS[:-1]):
        a, b = n[i], n[i + 1]
        k = t / (1 + a[0] * b[0] + a[1] * b[1])
        pts.append((x - k * (a[0] + b[0]), y - k * (a[1] + b[1])))
    return arc, pts


def layer(t0, t1, x_end=FAIRING_END):
    """Face between two depths, in the XY plane."""
    (a0, p0), (a1, p1) = chain(t0), chain(t1)
    line = p0 + [(x_end, 1250 - t0), (x_end, 1250 - t1)] + p1[::-1]

    def v(p):
        return bd.Vector(p[0], p[1], 0)
    edges = [bd.Edge.make_three_point_arc(*map(v, a0))] + [bd.Edge.make_line(v(p), v(q)) for p, q in zip(line, line[1:])]
    edges += [bd.Edge.make_three_point_arc(*map(v, a1[::-1])), bd.Edge.make_line(v(a1[0]), v(a0[0]))]
    return bd.Face(bd.Wire(edges))


def polygon(points):
    return bd.Face(bd.Wire.make_polygon([(x, r, 0) for x, r in points], close=True))


def flats(face, w0, w1):
    """The straight strips between the half circle and the split plane, from w0 to w1 off that plane."""
    return [bd.Pos(0, 0, w1 - SPLIT) * bd.extrude(bd.Rot(a, 0, 0) * face, amount=w1 - w0, dir=(0, 0, -1)) for a in (0, 180)]


def half(face, w0=0.0):
    return bd.revolve(face, bd.Axis.X, 180) + flats(face, w0, SPLIT)


def sandwich(t0, t1, w0=0.0, x_end=FAIRING_END):
    return half(layer(t0, t1, x_end), w0)


def edge_member():
    a, b = flats(layer(SKIN, CORE, FAIRING_END - BASE), 0, CLOSEOUT)
    return a + b


def ring_half(x0, x1, r0, r1):
    return half(polygon([(x0, r0), (x1, r0), (x1, r1), (x0, r1)]))


def outside(x):
    """(radius, slope) of the outside at station x."""
    for (x0, r0), (x1, r1), a in zip(KNOTS, KNOTS[1:], SLOPES[1:]):
        if x <= x1:
            return r0 + (x - x0) / (x1 - x0) * (r1 - r0), a


def joint_strip(x):
    """Metal strip over a cone joint, 40 wide, on the cone in front of it."""
    r0, r1 = outside(x - 40)[0], outside(x)[0]
    return half(polygon([(x - 40, r0), (x, r1), (x - 1.5, r1), (x - 40, r0 + 2)]))


def on_edge(stations, dx, w0, w1, t0, t1):
    """Blocks along both split edges, dx long, from w0 to w1 off the split plane and between depths t0 and t1."""
    out = []
    for x in stations:
        r, a = outside(x)
        for s in (1, -1):
            c = bd.Pos(x + sin(a) * (t0 + t1) / 2, s * (r - cos(a) * (t0 + t1) / 2), (w0 + w1) / 2 - SPLIT)
            out.append(c * bd.Rot(0, 0, s * degrees(a)) * bd.Box(dx, t1 - t0, w1 - w0))
    return out


def pusher():
    y = 1250 - WALL
    return [bd.Pos(6560, y - 38, 20) * bd.Cylinder(30, 160), bd.Pos(6560, y - 38, 60) * bd.Cylinder(38, 24), bd.Pos(6560, y - 13, 20) * bd.Box(90, 26, 50)]


LOCKS = [700.0, 1100.0, 1500.0, 1960.0, 2380.0, 2800.0] + steps(3260, 6400, 460)
RIM = [3 + 5.8 * i for i in range(31)]
SPEC = fit([
    ("sandwich_shell", "outer_skin", "paint_grey", [("part", "OuterSkin", sandwich, 0.0, SKIN)]),
    ("sandwich_shell", "honeycomb_core", "anodised_alu", [("part", "Core", sandwich, SKIN, CORE, CLOSEOUT, FAIRING_END - BASE)]),
    ("sandwich_shell", "inner_skin", "case_black", [("part", "InnerSkin", sandwich, CORE, INNER)]),
    ("sandwich_shell", "split_edge_member", "machined_steel", [("part", "EdgeMember", edge_member)]),
    ("sandwich_shell", "base_frame", "machined_steel", [("part", "BaseFrame", ring_half, FAIRING_END - BASE, FAIRING_END, 1250 - CORE, 1250 - SKIN)]),
    ("sandwich_shell", "cone_joint_strips", "anodised_alu", [("part", f"Strip{i}", joint_strip, x) for i, x in enumerate((1730.0, 3024.0))]),
    (None, "thermal_blanket", "polished_alloy", [("part", "Blanket", sandwich, INNER, WALL, 0.0, FAIRING_END - 100)]),
    ("split_line_locks", "lock_housings", "dark_steel", [("part", "Housings", on_edge, LOCKS, 110, 0, 46, WALL, WALL + 12)]),
    ("split_line_locks", "lock_hooks", "fastener", [("part", "Hooks", on_edge, LOCKS, 40, 0, 34, WALL + 12, WALL + 20)]),
    ("split_line_locks", "lock_covers", "satin_black", [("part", "Covers", on_edge, LOCKS, 70, 8, 38, -1.5, 0)]),
    (None, "spring_pusher", "polished_steel", [("part", "Pusher", pusher)]),
    ("fasteners", "cone_joint_screws", "fastener", [screws("ConeJoint", 3050)]),
    ("fasteners", "base_screws_1", "fastener", [screws("Base1", FAIRING_END - 55)]),
    ("fasteners", "base_screws_2", "fastener", [screws("Base2", FAIRING_END - 20)]),
    ("fasteners", "split_edge_screws", "fastener", [("pin_row", f"Edge{s}", (3110, s * 1251.4, -7), (92, 0, 0), 39, (0, 1, 0), 12, 2.8) for s in (1, -1)]),
], {"thermal_blanket": ["spring_pusher"]})
REPEATS = {"cone_joint_screws": RIM, "base_screws_1": RIM, "base_screws_2": RIM}


@glb("../GLB/fairing_half_shell.glb", tolerance=0.8, angle=12)
@stl("../STL/fairing_half_shell.stl")
@step("../STEP/fairing_half_shell.step")
def fairing_half_shell():
    return component("fairing_half_shell", SPEC, REPEATS)


if __name__ == "__main__":
    fairing_half_shell()
