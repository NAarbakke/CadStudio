# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Front launch band of the Iskander missile: a U-shaped ring with side locks, two lugs for the crane, sloped cheeks, the connector with its red cover
and two feet. Units mm, missile frame.

Locks, hinges, lugs and the end of the open channel were measured on the exhibition view of 2014, where the bands are mounted the other way up; connector, cover and
feet were read from the loading pictures of 2 March 2018. Ribs and the depth of the channel are assumed. The band drops off when the missile leaves the launcher.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_26_iskander")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from bands import channel, fill, hinge, piece, ribs, seated
from iskander_frame import FRONT_BAND, HOIST, STRIP, R, both, component

X0, X1, X2 = FRONT_BAND
FRONT_LIP, BACK_LIP = 514.0, 506.0
LOCK, LOCK_ANGLE, SHOULDER = 67.0, 8.6, 14.2    # half the width of a side lock, half its angle, end of its slope towards the crane
HINGE, LUG, WINDOW_END = 16.0, 42.3, 31.6       # angles from the horizontal: hinge and lug towards the crane, end of the open channel towards the strip


def ring_pieces():
    outline = channel(X0, X1, FRONT_LIP, BACK_LIP)
    return [piece(outline, LOCK_ANGLE, 180 - LOCK_ANGLE), piece(outline, 180 + LOCK_ANGLE, 360 - LOCK_ANGLE)]


def cheeks():
    """Sloped pieces behind the ring: from the locks round to the feet, and from the locks to the lugs."""
    outline = [(X1, R), (X1, 500), (X1 + 16, 500), (X2, 468), (X2, R)]
    return [piece(outline, a, b) for a, b in both(LOCK_ANGLE, 62) + both(-32.5, -SHOULDER)]


def lock_boxes():
    """Box over each side joint, in two halves with a slit between them; the rear one slopes down towards the crane."""
    front = bd.Pos((X0 + X1) / 2 + 1, 490, 0) * bd.Box(X1 - X0 + 2, 100, 2 * LOCK)
    side = [(400, LOCK - 5), (534, LOCK - 5), (534, -LOCK + 9), (478, -LOCK - 44), (400, -LOCK - 44)]
    back = bd.extrude(bd.Face(bd.Wire.make_polygon([(X1 + 5, y, z) for y, z in side], close=True)), amount=X2 - X1 - 4, dir=(1, 0, 0))
    pair = [seated(bd.chamfer([e for e in s.edges() if abs(e.center().Y - y) < 1e-6], c)) for s, y, c in ((front, 540, 4), (back, 534, 6))]
    return [s for shape in pair for s in (shape, shape.mirror(bd.Plane.XZ))]


def lock_bolts():
    """Bolt ends that stick out of the front half of each lock, above and below."""
    x = (X0 + X1) / 2
    ends = [bd.Pos(x, 512, d * (LOCK + 5)) * bd.Cylinder(9, 10) for d in (1, -1)]
    return [s for e in ends for s in (e, e.mirror(bd.Plane.XZ))]


def lugs():
    """Block with a bored boss on both sides, towards the crane: where its beam takes hold."""
    x = (X1 + X2) / 2 + 2
    foot = bd.Pos(x, 480, 0) * bd.Box(X2 - X1 - 6, 60, 144)
    foot = seated(bd.chamfer([e for e in foot.edges() if abs(e.center().Y - 510) < 1e-6], 4))
    one = foot + bd.Pos(x, 517, 0) * bd.Cylinder(28, 16, rotation=(90, 0, 0)) - bd.Pos(x, 517, 0) * bd.Cylinder(18, 50, rotation=(90, 0, 0))
    return [bd.Rot(a, 0, 0) * one for a in (-LUG, 180 + LUG)]


def connector():
    """Socket block behind the ring with open slots towards the front."""
    body = seated(bd.Pos((X1 + X2) / 2, 500, 0) * bd.Box(X2 - X1, 96, 188))
    slots = [bd.Pos(X1, 528, z) * bd.Box(16, 26, 30) for z in (-66, -22, 22, 66)]
    return body - slots


def red_cover():
    """Transport cover over the connector, a flat red tray."""
    x0, x1 = X0 + 16, X2 + 6
    tray = bd.Pos((x0 + x1) / 2, 556, 0) * bd.Box(x1 - x0, 16, 198)
    return bd.chamfer(tray.edges().filter_by(bd.Axis.Y), 6) - bd.Pos((x0 + x1) / 2, 562, 0) * bd.Box(x1 - x0 - 12, 8, 186)


def feet():
    """Two L-shaped feet on which the band stands on the launcher."""
    out = []
    for s in (1, -1):
        post = bd.Pos(X1 + 24, 500, s * 196) * bd.Box(44, 180, 24)
        sole = bd.Pos(X1 + 24, 584, s * 174) * bd.Box(44, 12, 68)
        out.append(seated(post + sole))
    return out


def foot_tips():
    return [bd.Pos(X1 + 24, 584, s * 211) * bd.Box(44, 12, 6) for s in (1, -1)]


SPEC = [
    ("ring", "ring", "iskander_olive_dark", [("part", "Ring", ring_pieces)]),
    ("ring", "closed_channel", "iskander_olive_dark", [("part", "Fill", fill, X0, X1, [(WINDOW_END, 180 - WINDOW_END)])]),
    ("ring", "ribs", "iskander_olive_dark", [("part", "Ribs", ribs, X0, X1, [HOIST] + [a for d in (28, 43, 58, 73) for a in (-d, 180 + d)])]),
    ("ring", "cheeks", "iskander_olive_dark", [("part", "Cheeks", cheeks)]),
    ("locks", "lock_boxes", "iskander_olive_dark", [("part", "Boxes", lock_boxes)]),
    ("locks", "lock_bolts", "fastener", [("part", "Bolts", lock_bolts)]),
    ("locks", "hinges", "dark_steel", [("part", "Hinges", hinge, X0, X1, (-HINGE, 180 + HINGE))]),
    ("hoist", "lugs", "iskander_olive_dark", [("part", "Lugs", lugs)]),
    ("connector", "connector", "iskander_olive_dark", [("part", "Connector", connector)]),
    ("connector", "red_cover", "stripe_signal", [("part", "Cover", red_cover)]),
    ("connector", "feet", "iskander_olive_dark", [("part", "Feet", feet)]),
    ("connector", "foot_tips", "fuel_yellow", [("part", "Tips", foot_tips)]),
]
REPEATS = {"connector": [STRIP], "red_cover": [STRIP], "feet": [STRIP], "foot_tips": [STRIP]}
PREFIX = "front_band_"


@glb("../GLB/front_band.glb", tolerance=0.3, angle=10)
@stl("../STL/front_band.stl")
@step("../STEP/front_band.step")
def front_band():
    return component("front_band", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    front_band()
