# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Outside of the Sarmat's nose as launched in May 2026: solid bodies, nothing inside. Units mm, missile frame.

The outline is the one of nose_section/payload_fairing; it also fits the ministry's film of 12 May 2026. That film shows a smooth tip of pale metal, a copper
fairing made up of flat triangles in rows, and a pale band at its base. A raised cover sits on one side of the tip and
reaches about 200 degrees round it. What it is for is not published. Its outline and the two raised covers at the fairing's base were measured on a frame of the
film of 2022 whose camera is level with the nose; all three are in the film of 2026 too. That the cover is solid down to the tip, the rounding of its edges, the
number of triangles in a row, the width of the covers at the base, the locks and the screws are assumed.
"""
import sys
from math import cos, hypot, pi, sin
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_x_29_sarmat")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from sarmat_frame import FAIRING_END, R, V, around, clear_of, component, patch, screws, turned
from lib.rocket import smooth
from lib.shapes import build
from payload_fairing import BASE_BLOCKS, TOUCH, curve, radius

TIP_END, BAND = 1280.0, 4500.0                  # pale tip | copper triangles | pale band at the base
ROWS, COUNT = 8, 18                             # rows of triangles, and how many stand on each ring
SET_BACK = 8.0                                  # the triangles' corners lie this far inside the outline, so that the tip's edge shows
COVER = [(130.0, 630.0), (250, 780), (450, 935), (790, 1125), (1080, 1250)]     # outside of the raised cover on the tip
COVER_MIDDLE, HALF_COVER, COVER_ROUND = 7.0, 100.0, 30.0     # view angle of its middle and half its width, from four cameras; radius of its edges
COVERS = (70.0, 250.0)                          # view angles of the raised covers at the base


def tip():
    mid = (TOUCH[0] + TIP_END) / 2
    arc = bd.Edge.make_three_point_arc((*TOUCH, 0), (mid, radius(mid), 0), (TIP_END, radius(TIP_END), 0))
    ends = [(TIP_END, radius(TIP_END), 0), (TIP_END, 0, 0), (0, 0, 0)]
    return bd.revolve(bd.Face(bd.Wire([curve(0)[0], arc] + [bd.Edge.make_line(a, b) for a, b in zip(ends, ends[1:])])), bd.Axis.X)


def facets():
    """Solid between tip and band whose skin is made of flat triangles; every second ring is turned by half a step."""
    rings = []
    for i in range(ROWS + 1):
        x = TIP_END + (BAND - TIP_END) * i / ROWS
        r = radius(x) - SET_BACK
        rings.append([bd.Vector(x, r * cos(a), r * sin(a)) for a in (2 * pi * (j + i % 2 / 2) / COUNT for j in range(COUNT))])
    faces = [bd.Face(bd.Wire.make_polygon(ring, close=True)) for ring in (rings[0], rings[-1])]
    for i, (front, back) in enumerate(zip(rings, rings[1:])):
        for j in range(COUNT):
            k = (j + 1) % COUNT
            corners = [(front[j], front[k], back[j]), (back[j], back[k], front[k])] if i % 2 == 0 else [(back[j], back[k], front[j]), (front[j], front[k], back[k])]
            faces += [bd.Face(bd.Wire.make_polygon(c, close=True)) for c in corners]
    solid = bd.Solid(bd.Shell(faces))
    return solid if solid.volume > 0 else bd.Solid(solid.wrapped.Reversed())


def tip_cover():
    """Raised cover on one side of the tip: solid down to the tip's skin, blunt in front, with a lip at the back and rounded edges."""
    outside = bd.Edge.make_spline([(x, r, 0) for x, r in smooth(COVER, 3)])
    corners = [tuple(outside @ 1), (COVER[-1][0], 300, 0), (COVER[0][0], 300, 0), tuple(outside @ 0)]
    face = bd.Face(bd.Wire([outside] + [bd.Edge.make_line(a, b) for a, b in zip(corners, corners[1:])]))
    solid = bd.Rot(V(COVER_MIDDLE) - HALF_COVER, 0, 0) * bd.revolve(face, bd.Axis.X, 2 * HALF_COVER) - tip()
    skin = max((f for f in solid.faces() if f.area > 1e6), key=lambda f: hypot(*tuple(f.position_at(0.5, 0.5))[1:]))
    return bd.fillet(skin.edges(), COVER_ROUND)


def base_cover():
    """Raised cover on +Y with a sloped front and bevelled edges, cut to the triangles as they lie under it at COVERS (they repeat every 20 degrees)."""
    side = [(3700, 1440), (4745, 1440), (4745, 1585), (4000, 1585), (3700, 1496)]
    end = [(1440, -172), (1535, -172), (1585, -110), (1585, 110), (1535, 172), (1440, 172)]
    bar = bd.extrude(bd.Face(bd.Wire.make_polygon([(x, y, 0) for x, y in side], close=True)), amount=200, dir=(0, 0, 1), both=True)
    bar &= bd.extrude(bd.Face(bd.Wire.make_polygon([(3600, y, z) for y, z in end], close=True)), amount=1300, dir=(1, 0, 0))
    return bar - bd.Rot(-V(COVERS[0]), 0, 0) * facets()


BAND_RING = turned("Band", [(BAND, 0), (FAIRING_END, 0), (FAIRING_END, R), (BAND, R)], 6)
SPEC = [
    ("shell", "tip", "tip_metal", [("part", "Tip", tip)]),
    ("shell", "facets", "fairing_copper", [("part", "Triangles", facets)]),
    ("shell", "base_band", "tip_metal", [BAND_RING]),
    ("tip_cover", "tip_cover", "tip_metal", [("part", "Cover", tip_cover)]),
    ("details", "base_covers", "fairing_copper", [("part", "Cover", base_cover), ("cut_part", "FitTo_band", build, [BAND_RING])]),
    ("details", "base_locks", "dark_steel", [patch("Lock", FAIRING_END - 95, 56, 150, 180, 16, 0, 8)]),
    ("details", "base_screws", "fastener", [screws("Base", FAIRING_END - 190)]),
]
REPEATS = {"base_covers": [V(phi) for phi in COVERS], "base_locks": clear_of(BASE_BLOCKS, [(phi, 10) for phi in COVERS]), "base_screws": clear_of(around(72, 2.5), [(phi, 6.9) for phi in COVERS])}
PREFIX = "nose_"


@glb("../GLB/exterior_nose.glb", tolerance=0.8, angle=12)
@stl("../STL/exterior_nose.stl")
@step("../STEP/exterior_nose.step")
def exterior_nose():
    return component("nose", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    exterior_nose()
