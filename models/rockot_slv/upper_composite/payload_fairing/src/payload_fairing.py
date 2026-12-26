# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Rockot payload fairing: two half shells, the lock release in the nose and the covers on the outside. Units mm, vehicle frame.

6,735 long, 2,620 across axes I-III and 2,500 across II-IV as the user's guide states. The half shell is a component of its own
(half_shell/). One pyrodriver in the nose releases all locks (guide 2.1.4); its shape is assumed. The dark access
window and the pale vent cover are placed after launch photographs.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "rockot_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from rockot_frame import FAIRING_END, R, V, component, placed, plate, whole

from fairing_half_shell import SPLIT, WALL, chain, fairing_half_shell, polygon

HALVES = {"half_shell_I": bd.Pos(0, 0, SPLIT), "half_shell_III": bd.Pos(0, 0, -SPLIT) * bd.Rot(180, 0, 0)}


def bracket():
    """Cross plate that carries the release in the nose, cut to the space inside the blankets."""
    arc, pts = chain(WALL)
    inside = polygon([(arc[0][0], 0)] + pts + [(FAIRING_END, R - WALL), (FAIRING_END, 0)])
    strip = bd.extrude(inside, amount=SPLIT / 2 - 2, dir=(0, 0, 1), both=True)
    slab = bd.Pos(300, 0, 0) * bd.Box(16, 700, SPLIT)
    return (slab & strip) + (slab & bd.Rot(180, 0, 0) * strip)


def cover(x, dx, w, phi, h, h0, c):
    """Plate on one half's cylinder, whose axis stands off the vehicle's."""
    side = SPLIT if 0 < V(phi) % 360 < 180 else -SPLIT
    return bd.Pos(0, 0, side) * plate(x, dx, w, [phi], h, h0, c, R)[0]


SPEC = [
    ("lock_release", "release_bracket", "machined_steel", [("part", "Bracket", bracket)]),
    ("lock_release", "pyrodriver", "brass", [("lathe", "Body", [(308, 0), (440, 0), (440, 34), (424, 42), (324, 42), (308, 34)], 4)]),
    ("covers", "access_window_frame", "anodised_alu", [("part", "Frame", cover, 5900, 430, 290, -146, 4, 0, 30), ("cut_part", "Opening", cover, 5900, 390, 250, -146, 9, -9, 20)]),
    ("covers", "access_window", "tile_black", [("part", "Window", cover, 5900, 390, 250, -146, 3, 0, 20)]),
    ("covers", "vent_covers", "gelcoat_white", [("part", f"Vent{i}", cover, 5930, 170, 170, phi, 5, 0, 40) for i, phi in enumerate((-15, 165))]),
    ("covers", "umbilical_cover", "satin_black", [("part", "Umbilical", cover, 6400, 210, 160, 148, 4, 0, 14)]),
]
REPEATS = {}
WHOLE = {"release_bracket", "pyrodriver"}


@glb("../GLB/payload_fairing.glb", tolerance=0.8, angle=12)
@stl("../STL/payload_fairing.stl")
@step("../STEP/payload_fairing.step")
def payload_fairing():
    shell = fairing_half_shell().shape
    fairing = whole("payload_fairing", *(placed(shell, name, at, name.removeprefix("half_shell_") + "_") for name, at in HALVES.items()), *component("fittings", SPEC).children)
    size = fairing.bounding_box().size
    assert abs(size.X - FAIRING_END) < 1 and abs(size.Z - 2620) < 12 and abs(size.Y - 2500) < 12, size
    return fairing


if __name__ == "__main__":
    payload_fairing()
