# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""One-piece fairing of the Sarmat with the hood on its nose and the motor that pulls it off. Units mm, missile frame.

The outline is a circle's arc between a round tip and the cylinder, read from the design bureau's picture of 2016. The launch films of 2022 show
the hood: a cowl over about 200 degrees of the tip whose lip stands off the fairing and opens aft, in the place where the picture of 2016 has a
bent exhaust pipe. The state animation shows the fairing pulled forward in one piece by a motor in its nose. So the pipe is modelled under the
hood; the motor is a plain outside shape. Wall layers, ribs, frames and fasteners are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_x_29_sarmat")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from math import sqrt

import build123d as bd
from cad import glb, step, stl
from sarmat_frame import A_HOOD, FAIRING_END, R, V, around, component, discs, fit, patch, ring, screws, slab, steps, turned
from lib.rocket import smooth

X_CYL, RHO = 3100.0, 4550.0                     # the arc touches the cylinder at X_CYL
R_TIP = 617.0                                   # the tip's sphere, touching x = 0 and the arc
COAT, SHELL = 8.0, 24.0                         # depths below the outside: coating, load-bearing shell
RIB, FRAME = 58.0, 86.0
TOUCH = (R_TIP + (R_TIP - X_CYL) * R_TIP / (RHO - R_TIP), (RHO - R) * R_TIP / (RHO - R_TIP))   # where sphere and arc meet


def radius(x, t=0.0):
    """Radius of the outside moved inwards by t."""
    if x >= X_CYL:
        return R - t
    if x >= TOUCH[0]:
        return sqrt((RHO - t) ** 2 - (X_CYL - x) ** 2) - (RHO - R)
    return sqrt(max(0.0, (R_TIP - t) ** 2 - (R_TIP - x) ** 2))


def curve(t):
    """Edges of the outside moved inwards by t, from the axis to the fairing's end, in the XY plane."""
    k = (RHO - t) / RHO
    joint = (X_CYL + (TOUCH[0] - X_CYL) * k, R - RHO + (TOUCH[1] + RHO - R) * k)
    mid, y = X_CYL - 1500.0, joint[1] / 2
    return [bd.Edge.make_three_point_arc((t, 0, 0), (R_TIP - sqrt((R_TIP - t) ** 2 - y * y), y, 0), (*joint, 0)), bd.Edge.make_three_point_arc((*joint, 0), (mid, radius(mid, t), 0), (X_CYL, R - t, 0)), bd.Edge.make_line((X_CYL, R - t, 0), (FAIRING_END, R - t, 0))]


def layer(t0, t1):
    """Face between two depths, in the XY plane."""
    return bd.Face(bd.Wire(curve(t0) + curve(t1) + [bd.Edge.make_line((t0, 0, 0), (t1, 0, 0)), bd.Edge.make_line((FAIRING_END, R - t0, 0), (FAIRING_END, R - t1, 0))]))


def skin(t0, t1):
    return bd.revolve(layer(t0, t1), bd.Axis.X)


def between(x0, x1):
    return bd.Face(bd.Wire.make_polygon([(x0, 1, 0), (x1, 1, 0), (x1, R + 10, 0), (x0, R + 10, 0)], close=True))


def nose_frames():
    return [bd.revolve(layer(SHELL, FRAME) & between(x - 12, x + 12), bd.Axis.X) for x in FRAMES]


def rib():
    """Lengthwise rib on +Y, from the first frame to the base ring, left out where the frames cross it."""
    cells = [(a + 12, b - 12) for a, b in zip(FRAMES, FRAMES[1:])] + [(FRAMES[-1] + 12, FAIRING_END - 60)]
    return [bd.extrude(layer(SHELL, RIB) & between(*c), amount=6, dir=(0, 0, 1), both=True) for c in cells]


FRAMES = [560.0, 1000.0, 1450.0, 1900.0, 2400.0, 2900.0, 3400.0, 3900.0, 4350.0]
LIP = 1300.0
HOOD = [(16.0, 140.0), (60, 330), (160, 560), (320, 780), (560, 985), (860, 1160), (LIP, 1335)]     # outside of the hood, read from cameras A and B
HALF_HOOD = 98.0
T_HOOD = 12.0


def hood_face(t0, t1):
    c = bd.Edge.make_spline([(x, r, 0) for x, r in smooth(HOOD, 3)])
    a, b = c.moved(bd.Pos(0, -t0, 0)), c.moved(bd.Pos(0, -t1, 0))
    return bd.Face(bd.Wire([a, bd.Edge.make_line(a @ 1, b @ 1), b, bd.Edge.make_line(b @ 0, a @ 0)]))


def hood_shell():
    return bd.Rot(V(A_HOOD) - HALF_HOOD, 0, 0) * bd.revolve(hood_face(0, T_HOOD), bd.Axis.X, 2 * HALF_HOOD)


def hood_lip():
    r = HOOD[-1][1]
    face = bd.Face(bd.Wire.make_polygon([(LIP - 30, r - T_HOOD - 26, 0), (LIP, r - T_HOOD - 26, 0), (LIP, r - T_HOOD, 0), (LIP - 30, r - T_HOOD, 0)], close=True))
    return bd.Rot(V(A_HOOD) - HALF_HOOD, 0, 0) * bd.revolve(face, bd.Axis.X, 2 * HALF_HOOD)


def hood_webs():
    """Radial plates between fairing and hood: one closes each side, the others carry the hood."""
    inside = [(x, r - T_HOOD, 0) for x, r in smooth(HOOD, 5) if x <= LIP - 40]
    face = bd.Face(bd.Wire.make_polygon(inside + [(LIP - 40, 300, 0), (inside[0][0], 60, 0)], close=True))
    web = bd.extrude(face, amount=4, dir=(0, 0, 1), both=True) - bd.revolve(bd.Face(bd.Wire(curve(0) + [bd.Edge.make_line((0, 0, 0), (FAIRING_END, 0, 0)), bd.Edge.make_line((FAIRING_END, 0, 0), (FAIRING_END, R, 0))])), bd.Axis.X)
    return [bd.Rot(V(A_HOOD) + a, 0, 0) * web for a in (-HALF_HOOD + 0.4, -60, -24, 24, 60, HALF_HOOD - 0.4)]


def turned_to_hood(make, *args):
    return bd.Rot(V(A_HOOD), 0, 0) * make(*args)


def exhaust(dia):
    """The bent pipe on +Y: forward from the motor, out through the shell and aft under the hood."""
    from lib.shapes import sweep
    return sweep([(640, 0, 0), (330, 0, 0), (330, 690, 0), (700, 953, 0)], dia, 130)


def nozzle():
    from lib.shapes import lathe
    return lathe([(0, 0), (0, 62), (16, 74), (150, 88), (150, 78), (30, 60), (30, 0)], 0, (700, 953, 0), (0.8151, 0.5794, 0))


DOTS = [(3750.0, 28.0), (3750.0, -174.0)]
BASE_BLOCKS = around(12, 15)
SPEC = fit([
    ("shell", "fairing_coating", "fairing_bronze", [("part", "Coating", skin, 0.0, COAT)]),
    ("shell", "fairing_shell", "anodised_alu", [("part", "Shell", skin, COAT, SHELL)]),
    ("shell", "fairing_frames", "machined_steel", [("part", "Frames", nose_frames)]),
    ("shell", "fairing_ribs", "anodised_alu", [("part", "Rib", rib)]),
    ("shell", "fairing_base_ring", "machined_steel", [ring("Ring", FAIRING_END - 60, FAIRING_END, R - 90, R - SHELL, 3)]),
    ("hood", "hood_shell", "fairing_bronze", [("part", "Hood", hood_shell)]),
    ("hood", "hood_lip", "dark_steel", [("part", "Lip", hood_lip)]),
    ("hood", "hood_webs", "dark_steel", [("part", "Webs", hood_webs)]),
    ("pull_off_motor", "pull_motor_case", "section_grey", [turned("Case", [(640, 0), (640, 90), (690, 210), (760, 235), (1330, 235), (1400, 190), (1440, 0)], 10)]),
    ("pull_off_motor", "pull_motor_bands", "machined_steel", [ring(f"Band{i}", x - 15, x + 15, 235, 247, 2) for i, x in enumerate((830, 1260))]),
    ("pull_off_motor", "pull_motor_struts", "machined_steel", [("pins", "Struts", 1000.0, 234, radius(1000.0, SHELL) + 12, 22, 6, 30)]),
    ("pull_off_motor", "pull_motor_pipe", "hot_alloy", [("part", "Pipe", turned_to_hood, exhaust, 124)]),
    ("pull_off_motor", "pull_motor_nozzle", "hot_alloy", [("part", "Nozzle", turned_to_hood, nozzle)]),
    ("exterior", "sensor_dots", "marking_white", [("part", "Dots", discs, DOTS, 130, 5)]),
    ("exterior", "base_line", "marking_white", [("part", "Dashes", slab, FAIRING_END - 52, FAIRING_END - 8, R, R + 2, 12.5)]),
    ("exterior", "base_locks", "dark_steel", [patch("Lock", FAIRING_END - 95, 56, 150, 180, 16, 0, 8)]),
    ("exterior", "base_screws", "fastener", [screws("Base", FAIRING_END - 150)]),
], {"hood_webs": ["pull_motor_pipe", "pull_motor_nozzle"], "fairing_coating": ["pull_motor_pipe"], "fairing_shell": ["pull_motor_pipe"], "pull_motor_struts": ["pull_motor_case", "fairing_frames", "fairing_shell"]})
REPEATS = {"fairing_ribs": (24, 7.5), "base_line": (12, 0), "base_locks": BASE_BLOCKS, "base_screws": (72, 2.5)}
WHOLE = {"pull_motor_case", "pull_motor_bands", "pull_motor_struts", "pull_motor_pipe", "pull_motor_nozzle", "hood_shell", "hood_lip", "hood_webs", "sensor_dots"}
PREFIX = ""


@glb("../GLB/payload_fairing.glb", tolerance=0.8, angle=12)
@stl("../STL/payload_fairing.stl")
@step("../STEP/payload_fairing.step")
def payload_fairing():
    return component("payload_fairing", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    payload_fairing()
