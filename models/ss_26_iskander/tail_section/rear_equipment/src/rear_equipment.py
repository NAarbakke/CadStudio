# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""What stands on the rear face of the Iskander missile, outside only: six round covered tubes, a small round cover, a long cover, a connector, and
at each fin a housing with the vane that shows behind the opening. Units mm, missile frame.

Places and sizes were measured on the view from straight behind, shapes were read from the close-up of 2016. The round tubes are reported to hold decoys; here they
are closed stubs with a lid. The vanes are plain plates. How the housings and vanes work inside is not modelled.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_26_iskander")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from iskander_frame import FINS, LENGTH, component, polar
from tail_skin import FACE, FLOOR

SEEN = lambda a: a + 180.0                      # angle on the photograph, where the missile hangs with the strip down, to the angle here
TUBES = [(107.8, 365.0), (86.8, 363.0), (15.2, 374.0), (-4.8, 374.0), (-70.7, 376.0), (198.9, 363.0)]
SMALL, LONG, PLUG = (64.6, 376.0), 171.0, (-88.0, 385.0)
LIP = (268.0, 281.0)                            # lip round the opening, in four pieces between the housings
XH = 7097.0                                     # middle of the round end of a housing


def on_face(shape, angle, r):
    """A part drawn about X at the axis, moved to (r, angle) on the rear face with its +Y pointing outwards."""
    return bd.Rot(SEEN(angle), 0, 0) * bd.Pos(0, r, 0) * shape


def drum(x0, x1, dia):
    return bd.Pos((x0 + x1) / 2, 0, 0) * bd.Cylinder(dia / 2, x1 - x0, rotation=(0, 90, 0))


def bases():
    return [on_face(bd.chamfer((bd.Pos(FACE + 4, 0, 0) * bd.Box(8, 118, 114)).edges().filter_by(bd.Axis.X), 30), a, r) for a, r in TUBES]


def tubes():
    tube = drum(FACE + 8, FACE + 66, 102) - drum(FACE + 58, FACE + 70, 92)
    return [on_face(bd.fillet([e for e in tube.edges() if abs(e.center().X - FACE - 66) < 1e-6], 1.8), a, r) for a, r in TUBES]


def lids():
    return [on_face(drum(FACE + 58, FACE + 60, 91), a, r) for a, r in TUBES]


def clips():
    """Bright clip on the outer edge of each base."""
    return [on_face(bd.Pos(FACE + 15, 54, 0) * bd.Box(14, 3, 16) + bd.Pos(FACE + 9.5, 54.5, 0) * bd.Box(3, 4, 16), a, r - 1) for a, r in TUBES]


def small_cover():
    plate = bd.chamfer((bd.Pos(FACE + 3, 0, 0) * bd.Box(6, 84, 84)).edges().filter_by(bd.Axis.X), 10)
    return on_face(plate + drum(FACE + 5, FACE + 18, 67) + drum(FACE + 17, FACE + 21, 52), *SMALL)


def long_cover():
    plate = bd.fillet((bd.Pos(FACE + 5, 366, 0) * bd.Box(10, 84, 176)).edges().filter_by(bd.Axis.X), 18)
    return bd.Rot(SEEN(LONG), 0, 0) * (plate + bd.Pos(0, 372, 50) * drum(FACE + 9, FACE + 26, 26) + bd.Pos(0, 372, 50) * drum(FACE + 25, FACE + 30, 18))


def long_cover_screws():
    return [bd.Rot(SEEN(LONG), 0, 0) * bd.Pos(0, 366 + y, z) * drum(FACE + 10, FACE + 14, 9) for y in (-34, 34) for z in (-72, -24, 24, 72)]


def plug():
    plate = bd.chamfer((bd.Pos(FACE + 5, 0, 0) * bd.Box(10, 62, 58)).edges().filter_by(bd.Axis.X), 6)
    return on_face(plate + drum(FACE + 9, FACE + 40, 38) + drum(FACE + 24, FACE + 32, 44), *PLUG)


def tongue(r0, r1, half, x_mid):
    """Plate square to the radius at +Y: straight from the rear face, round at its end."""
    flat = bd.Pos((FACE + x_mid) / 2, (r0 + r1) / 2, 0) * bd.Box(x_mid - FACE, r1 - r0, 2 * half)
    return flat + bd.Pos(x_mid, (r0 + r1) / 2, 0) * bd.Cylinder(half, r1 - r0, rotation=(90, 0, 0))


def housing():
    outer = tongue(292, 344, 70, LENGTH - 70)
    return bd.fillet([e for e in outer.edges() if abs(e.center().Y - 344) < 1e-6 and e.center().X > FACE + 1], 9)


def housing_plate():
    head = bd.Pos(XH, 278, 0) * bd.Cylinder(LENGTH - XH - 2, 28, rotation=(90, 0, 0))
    return tongue(264, 292, 60, XH) + (head & bd.Pos(FACE + 200, 278, 0) * bd.Box(400, 60, 400))


def cap():
    x = LENGTH - 72
    return bd.Pos(x, 344 + 5, 0) * bd.Cylinder(42, 10, rotation=(90, 0, 0)) + bd.Pos(x, 344 + 11, 0) * bd.Cylinder(30, 3, rotation=(90, 0, 0))


def cap_screws():
    x = LENGTH - 72
    return [bd.Pos(x + y, 344 + 12, z) * bd.Cylinder(3.6, 4, rotation=(90, 0, 0)) for y, z in (polar(36, 30 + 60 * i) for i in range(6))]


def bracket():
    """Plate on the rear face outside the housing, with a cable box and two plugs."""
    plate = bd.Pos(FACE + 4, 389, 0) * bd.Box(8, 72, 74)
    box = bd.Pos(FACE + 32, 372, 6) * bd.Box(50, 24, 24)
    return plate + box + bd.Pos(0, 390, -20) * drum(FACE + 7, FACE + 44, 24) + bd.Pos(FACE + 40, 372, 30) * bd.Cylinder(8, 30)


def bracket_screws():
    return [bd.Pos(0, 389 + y, z) * drum(FACE + 8, FACE + 12, 8) for y in (-29, 29) for z in (-30, 30)]


def tag():
    return bd.Pos(LENGTH - 16, 344 + 2, 0) * bd.Box(12, 4, 34)


def vane():
    """Flat vane, pointed towards the axis, on the inner side of a housing."""
    pts = [(7052, 262), (7052, 166), (7100, 118), (7150, 166), (7150, 262)]
    plate = bd.extrude(bd.Face(bd.Wire.make_polygon([(x, y, -7) for x, y in pts], close=True)), amount=14, dir=(0, 0, 1))
    plate = bd.chamfer([e for e in plate.edges() if abs(abs(e.center().Z) - 7) < 1e-6 and e.center().Y < 260], 4.5)
    return plate + bd.Pos(7101, 257, 0) * bd.Cylinder(26, 14, rotation=(90, 0, 0))


def lip():
    return [bd.Rot(90 * i, 0, 0) * (bd.Rot(-24, 0, 0) * bd.revolve(bd.Face(bd.Wire.make_polygon([(FLOOR, LIP[0], 0), (FACE + 62, LIP[0], 0), (FACE + 62, LIP[1], 0), (FLOOR, LIP[1], 0)], close=True)), bd.Axis.X, 48)) for i in range(4)]


SPEC = [
    ("round_tubes", "tube_bases", "iskander_olive_dark", [("part", "Bases", bases)]),
    ("round_tubes", "tubes", "iskander_olive", [("part", "Tubes", tubes)]),
    ("round_tubes", "tube_lids", "iskander_olive_dark", [("part", "Lids", lids)]),
    ("round_tubes", "tube_clips", "tip_metal", [("part", "Clips", clips)]),
    ("covers", "small_cover", "iskander_olive_dark", [("part", "Cover", small_cover)]),
    ("covers", "long_cover", "iskander_olive_dark", [("part", "Cover", long_cover)]),
    ("covers", "long_cover_screws", "fastener", [("part", "Screws", long_cover_screws)]),
    ("covers", "connector", "iskander_olive_dark", [("part", "Plug", plug)]),
    ("housings", "housings", "iskander_olive", [("part", "Housing", housing)]),
    ("housings", "housing_plates", "iskander_olive_dark", [("part", "Plate", housing_plate)]),
    ("housings", "caps", "iskander_olive_dark", [("part", "Cap", cap)]),
    ("housings", "cap_screws", "fastener", [("part", "Screws", cap_screws)]),
    ("housings", "brackets", "iskander_olive_dark", [("part", "Bracket", bracket)]),
    ("housings", "bracket_screws", "fastener", [("part", "Screws", bracket_screws)]),
    ("housings", "tags", "tip_metal", [("part", "Tag", tag)]),
    ("opening", "vanes", "iskander_olive", [("part", "Vane", vane)]),
    ("opening", "lip", "iskander_olive_dark", [("part", "Lip", lip)]),
]
REPEATS = {label: list(FINS) for label in ("housings", "housing_plates", "caps", "cap_screws", "brackets", "bracket_screws", "tags", "vanes")}
PREFIX = "rear_"


@glb("../GLB/rear_equipment.glb", tolerance=0.3, angle=10)
@stl("../STL/rear_equipment.stl")
@step("../STEP/rear_equipment.step")
def rear_equipment():
    return component("rear_equipment", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    rear_equipment()
