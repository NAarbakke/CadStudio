# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Rear launch band of the Iskander missile: a U-shaped ring with a plate and two clamp bolts over the cable strip, and a lock on each side. Units mm,
missile frame.

Clamp and studs were read from the close-up of 2016, locks, hinges and the end of the open channel were measured on the exhibition view of 2014. The plate on the
crane's side, the ribs and the depth of the channel are assumed. The band drops off when the missile leaves the launcher.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_26_iskander")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from bands import bolt, channel, fill, hinge, piece, ribs, seated
from iskander_frame import HOIST, REAR_BAND, SIDES, STRIP, both, component

X0, X1 = REAR_BAND
XM = (X0 + X1) / 2
FRONT_LIP, BACK_LIP = 499.0, 512.0
HINGE, WINDOW_END = 14.0, 31.9                   # angles from the horizontal: hinge towards the crane, end of the open channel towards the strip
PLATE = 13.2                                    # half the angle taken by the plate over the strip


def top_plate():
    plate = seated(bd.Pos(XM, 480, 0) * bd.Box(X1 - X0, 56, 206))
    plate = bd.chamfer([e for e in plate.edges() if abs(e.center().Y - 508) < 1e-6], 4)
    return plate - bd.Pos(XM, 508, 0) * bd.Cylinder(11, 24, rotation=(90, 0, 0))


def hoist_plate():
    """Flat plate over the channel on the side of the crane, on a foot that stands in the channel."""
    foot = bd.Pos(XM, 483, 0) * bd.Box(X1 - X0 - 16, 62, 150) - bd.Pos(XM, 0, 0) * bd.Cylinder(472, 90, rotation=(0, 90, 0))
    return foot + bd.Pos(XM, BACK_LIP + 5, 0) * bd.Box(X1 - X0 - 2, 10, 170)


def stud():
    """T-shaped stud on the plate."""
    return bd.Pos(XM, 536, 58) * bd.Cylinder(11, 56, rotation=(90, 0, 0)) + bd.Pos(XM, 568, 58) * bd.Box(26, 10, 56)


def clamps():
    """Cross barrel in the channel beside the plate, on both sides."""
    one = bd.Pos(XM, 494, 0) * bd.Cylinder(17, 52) + bd.Pos(XM, 478, 0) * bd.Box(X1 - X0 - 16, 11, 40)
    return [bd.Rot(d * 17.2, 0, 0) * one for d in (1, -1)]


def clamp_bolts():
    return [bd.Rot(d * 17.2, 0, 0) * (bd.Pos(XM, 527, 0) * bd.Cylinder(12, 32, rotation=(90, 0, 0)) + bd.Pos(XM, 549, 0) * bd.Cylinder(15, 14, rotation=(90, 0, 0))) for d in (1, -1)]


def locks():
    """Oblong plate over each side joint."""
    plate = bd.Pos(XM, 517, 0) * bd.Box(X1 - X0 + 2, 10, 114)
    plate = bd.fillet(plate.edges().filter_by(bd.Axis.Y), 22)
    foot = bd.Pos(XM, 494, 0) * bd.Box(X1 - X0 - 16, 40, 70) - bd.Pos(XM, 0, 0) * bd.Cylinder(472, 90, rotation=(0, 90, 0))
    return [bd.Rot(a, 0, 0) * (plate + foot) for a in SIDES]


def lock_bolts():
    return [bd.Rot(a, 0, 0) * s for a in SIDES for s in (bolt(XM, 522, 0, 26, 9), bolt(XM + 24, 522, 46, 9, 4), bolt(XM + 24, 522, -46, 9, 4), bolt(XM - 24, 522, 46, 9, 4), bolt(XM - 24, 522, -46, 9, 4))]


SPEC = [
    ("ring", "ring", "iskander_olive_dark", [("part", "Ring", piece, channel(X0, X1, FRONT_LIP, BACK_LIP), STRIP + PLATE, STRIP + 360 - PLATE)]),
    ("ring", "ribs", "iskander_olive_dark", [("part", "Ribs", ribs, X0, X1, [a for d in (28, 43, 58) for a in (-d, 180 + d)], 472.0, 493.0)]),
    ("ring", "closed_channel", "iskander_olive_dark", [("part", "Fill", fill, X0, X1, both(WINDOW_END, 69), 472.0, 493.0)]),
    ("locks", "hinges", "dark_steel", [("part", "Hinges", hinge, X0, X1, (-HINGE, 180 + HINGE))]),
    ("clamp", "top_plate", "iskander_olive_dark", [("part", "Plate", top_plate)]),
    ("clamp", "stud", "dark_steel", [("part", "Stud", stud)]),
    ("clamp", "clamps", "iskander_olive_dark", [("part", "Clamps", clamps)]),
    ("clamp", "clamp_bolts", "dark_steel", [("part", "Bolts", clamp_bolts)]),
    ("locks", "locks", "iskander_olive_dark", [("part", "Locks", locks)]),
    ("locks", "lock_bolts", "iskander_olive", [("part", "Bolts", lock_bolts)]),
    ("ring", "hoist_plate", "iskander_olive_dark", [("part", "Plate", hoist_plate)]),
]
REPEATS = {"top_plate": [STRIP], "stud": [STRIP], "clamps": [STRIP], "clamp_bolts": [STRIP], "hoist_plate": [HOIST]}
PREFIX = "rear_band_"


@glb("../GLB/rear_band.glb", tolerance=0.3, angle=10)
@stl("../STL/rear_band.stl")
@step("../STEP/rear_band.step")
def rear_band():
    return component("rear_band", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    rear_band()
