# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""The pilot's side of the jet wing: back shell, side plates, parachute container, belts, release handles, throttle. Wing frame, mm.

Photographs of the 2015 wing show pale side plates with screws under the wing's root, a black container in the front opening, belts with
steel buckles and a yellow loop. The rest is assumed. The belts are drawn as if closed round a pilot, but no pilot is modelled; the wing
rests on the back, the pilot flies head forward (towards -X).
"""
import sys
from math import cos, hypot, pi, sin
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "jet_wing")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import jet_wing_frame  # noqa: F401  (first: it puts every component's folder on the path)

import build123d as bd
import wing_shape as w
from cad import glb, step, stl
from jet_wing_frame import button_head, component
from lib.shapes import lathe, sweep

R, TOP, T, HALF_W = 300.0, 14.0, 5.0, 185.5     # back shell: radius, height of its crown, thickness, half width
SHELL = (-700.0, 190.0)
PLATE = (-640.0, -60.0)
BOLTS = (-590.0, -470.0, -350.0, -230.0, -110.0)
BOLT_Z = -53.4                                  # middle of the shell's edge


def shell():
    """Trough-shaped board of glass fibre that lies on the pilot's back."""
    def tube(r):
        return bd.Pos(sum(SHELL) / 2, 0, TOP - R) * bd.Cylinder(r, 1000, rotation=(0, 90, 0))
    plan = bd.Pos(sum(SHELL) / 2, 0, 0) * bd.fillet(bd.Box(SHELL[1] - SHELL[0], 2 * HALF_W, 240).edges().filter_by(bd.Axis.Z), 40.0)
    return w.one((tube(R) - tube(R - T)) & plan, "back shell") - [bd.Pos(x, y, BOLT_Z) * bd.Cylinder(2.55, 24, rotation=(90, 0, 0)) for x in BOLTS for y in (-HALF_W, HALF_W)]


def side_plate(s):
    """Pale plate beside the shell, up to the wing's underside; ahead of the opening's end it runs up beside the container."""
    x0, x1 = PLATE
    points = [(x0 + 60, -66.0), (x1 - 40, -66.0), (x1, -30.0), (x1, 60.0), (x0, 60.0), (x0, -10.0)]
    y = HALF_W if s > 0 else -HALF_W - 4.0
    body = bd.extrude(bd.Face(bd.Wire.make_polygon([(x, y, z) for x, z in points], close=True)), amount=4.0, dir=(0, 1, 0))
    opening = w.front_tool(-w.SKIN - 1.5)
    behind = w.outer_centre() - opening                     # the wing round the opening and behind it
    return w.one(body - behind, "side plate") - [bd.Pos(x, s * HALF_W, BOLT_Z) * bd.Cylinder(2.55, 40, rotation=(90, 0, 0)) for x in BOLTS]


def plate_screws():
    """Screws through plate and shell, with washers' nuts inside."""
    out = []
    for s in (-1, 1):
        for x in BOLTS:
            head = bd.Pos(x, s * (HALF_W + 4.0), BOLT_Z) * bd.Rot(-90 * s, 0, 0) * button_head(9.5, 3.2, 3.5)
            out.append(head + bd.Pos(x, s * HALF_W, BOLT_Z) * bd.Cylinder(2.5, 8.0, rotation=(90, 0, 0)))
    return out


def lugs():
    """Four blocks that hang the shell from the wing's centre box."""
    out = []
    for x in (-360.0, 90.0):
        for y in (-70.0, 70.0):
            block = bd.Pos(x, y, 20) * bd.Box(56, 34, 60)
            tube = bd.Pos(x, 0, TOP - R) * bd.Cylinder(R, 200, rotation=(0, 90, 0))
            out.append(w.one(block - w.outer_centre() - tube & bd.Pos(x, y, 5) * bd.Box(60, 40, 60), "lug"))
    return out


# --- parachute container ------------------------------------------------------------------------------------------------

def container():
    """Soft container in the front opening: main canopy behind, reserve in front, rounded all over."""
    out = []
    for x0, x1, z1, half in ((-634.0, -428.0, 196.0, 174.0), (-838.0, -638.0, 176.0, 166.0)):
        box = bd.Pos((x0 + x1) / 2, 0, (TOP + 0.02 + z1) / 2) * bd.Box(x1 - x0, 2 * half, z1 - TOP - 0.02)
        box = bd.fillet([e for e in box.edges().filter_by(bd.Axis.Z)], 60.0)
        out.append(bd.fillet(box.faces().sort_by(bd.Axis.Z)[-1].edges(), 34.0))
    return out


def flaps():
    """Closing flaps on top of both halves, each with its pin cover."""
    out = []
    for x, z in ((-529.0, 196.0), (-738.0, 176.0)):
        out.append(bd.Pos(x, 0, z + 1.5) * bd.fillet(bd.Box(118, 210, 3).edges().filter_by(bd.Axis.Z), 24.0))
        out.append(bd.Pos(x, 0, z + 4.5) * bd.fillet(bd.Box(60, 74, 3).edges().filter_by(bd.Axis.Z), 12.0))
    return out


# --- belts --------------------------------------------------------------------------------------------------------------

BELT = 3.0


def loop(points, width, at, axis):
    """Belt of `width` along a closed smooth line; `points` are (y, z) in a plane x = at, or (x, z) in a plane y = at."""
    if axis == "x":
        plane = bd.Plane(origin=(at - width / 2, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    else:
        plane = bd.Plane(origin=(0, at + width / 2, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    n, turn = len(points), sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(points, points[1:] + points[:1]))
    inner = []
    for i, (u, v) in enumerate(points):
        (a, b), (c, d) = points[i - 1], points[(i + 1) % n]
        k = BELT / hypot(c - a, d - b) * (1 if turn > 0 else -1)
        inner.append((u - (d - b) * k, v + (c - a) * k))

    def solid(line):
        return bd.extrude(plane * bd.Face(bd.Wire([bd.Edge.make_spline([bd.Vector(*p, 0) for p in line], periodic=True)])), amount=width)
    return w.one(solid(points) - solid(inner), "belt")


def ellipse(a, b, z, n=16, square=0.72):
    """Rounded body outline of half width a and half height b about height z."""
    out = []
    for i in range(n):
        t = 2 * pi * i / n
        c, s = cos(t), sin(t)
        out.append((a * abs(c) ** square * (1 if c >= 0 else -1), z + b * abs(s) ** square * (1 if s >= 0 else -1)))
    return out


def under(x0, x1):
    """The room below the shell."""
    return bd.Pos((x0 + x1) / 2, 0, TOP - R) * bd.Cylinder(R - T, x1 - x0, rotation=(0, 90, 0))


def body_belts():
    """Chest and waist belts: from the shell's underside round the pilot and back."""
    return [loop(ellipse(176, 150, -130.0), 48.0, x, "x") & under(-700, 200) for x in (-480.0, -60.0)]


def shoulder_belts():
    """Over both shoulders, from the shell's underside round its front edge and down to the chest belt."""
    out, trough = [], shell()
    for y in (-104.0, 104.0):
        points = [(-560.0, -40.0), (-640.0, -42.0), (-700.0, -62.0), (-742.0, -118.0), (-735.0, -200.0), (-660.0, -258.0), (-560.0, -274.0), (-460.0, -278.0), (-300.0, -278.0), (-190.0, -268.0),
                  (-160.0, -230.0), (-176.0, -120.0), (-220.0, -50.0), (-380.0, -21.0)]
        out.append(w.one(loop(points, 44.0, y, "y") - trough, "shoulder belt"))
    return out


def leg_loops():
    """One loop round each thigh, on a strap from the shell."""
    out = []
    for s in (-1, 1):
        ring = loop([(y + s * 92.0, z) for y, z in ellipse(78, 95, 0, square=0.9)], 44.0, 0.0, "x")
        strap = bd.Pos(158.6, s * 92, -20) * bd.Box(3, 44, 68) & under(100, 220)
        out.append(w.one(bd.Pos(120, 0, -140) * bd.Rot(0, 24, 0) * ring + strap, "leg loop"))
    return out


def buckles():
    """Steel buckles on the front of both body belts."""
    out = []
    for x, z in ((-480.0, -280.0), (-60.0, -280.0)):
        plate = bd.Pos(x, 0, z - 3.1) * bd.fillet(bd.Box(62, 54, 6.0).edges().filter_by(bd.Axis.Z), 6.0)
        out.append(plate - [bd.Pos(x, y, z - 3) * bd.Box(50, 7, 20) for y in (-15, 15)])
    return out


def release_handles():
    """Yellow loops that free the wing and open the main parachute, on the right and left shoulder belt."""
    out = []
    for y in (-104.0, 104.0):
        ring = bd.Pos(-585, y, -289) * bd.Rot(0, 8, 0) * bd.Torus(34, 5)
        out.append(ring)
    return out


def handle_cables():
    out = []
    for y in (-104.0, 104.0):
        s = 1 if y > 0 else -1
        out.append(sweep([(-585.0, y + s * 39.02, -289), (-585.0, y + s * 62, -289), (-700.0, y + s * 56, -250), (-764.0, y + s * 40, -150), (-764.0, y + s * 24, -30), (-764.0, y + s * 24, TOP)], 5.0, 18.0))
    return out


# --- throttle -----------------------------------------------------------------------------------------------------------

def throttle():
    """Hand-held throttle: grip with a thumb wheel and a stop button."""
    grip = lathe([(-55, 0), (-55, 15), (50, 17), (58, 12), (58, 0)], 4.0, (-40, 262, -232), (1, 0, 0))
    return grip + bd.Pos(12, 262, -248) * bd.Cylinder(9, 9, rotation=(90, 0, 0))


def throttle_button():
    return lathe([(0, 0), (0, 6), (3, 6), (3, 0)], 0.6, (18, 262, -232), (1, 0, 0))


def throttle_cable():
    z = w.z_at(120, 0, -1)
    return sweep([(120, 0, z - 0.2), (120, 0, z - 6), (150, 60, z - 8), (205, 150, z - 14), (205, 225, -60), (110, 262, -200), (60, 262, -232), (21.2, 262, -232)], 5.0, 20.0)


SPEC = [
    ("saddle", "back_shell", "glass_plate", [("part", "Shell", shell)]),
    ("saddle", "side_plate_right", "glass_plate", [("part", "Plate", side_plate, 1)]),
    ("saddle", "side_plate_left", "glass_plate", [("part", "Plate", side_plate, -1)]),
    ("saddle", "saddle_screws", "fastener", [("part", "Screws", plate_screws)]),
    ("saddle", "saddle_lugs", "machined_steel", [("part", "Lugs", lugs)]),
    ("parachutes", "parachute_container", "pack_cloth", [("part", "Halves", container)]),
    ("parachutes", "container_flaps", "webbing_black", [("part", "Flaps", flaps)]),
    ("belts", "body_belts", "webbing_black", [("part", "Belts", body_belts)]),
    ("belts", "shoulder_belts", "webbing_black", [("part", "Belts", shoulder_belts)]),
    ("belts", "leg_loops", "webbing_black", [("part", "Loops", leg_loops)]),
    ("belts", "buckles", "polished_steel", [("part", "Buckles", buckles)]),
    ("release", "release_handles", "trim_yellow", [("part", "Loops", release_handles)]),
    ("release", "handle_cables", "satin_black", [("part", "Cables", handle_cables)]),
    ("throttle", "throttle_grip", "nylon_black", [("part", "Grip", throttle)]),
    ("throttle", "throttle_button", "cable_red", [("part", "Button", throttle_button)]),
    ("throttle", "throttle_cable", "satin_black", [("part", "Cable", throttle_cable)]),
]
REPEATS = {}


@glb("../GLB/pilot_harness.glb", tolerance=0.3, angle=10)
@stl("../STL/pilot_harness.stl")
@step("../STEP/pilot_harness.step")
def pilot_harness():
    return component("harness", SPEC, REPEATS)


if __name__ == "__main__":
    pilot_harness()
