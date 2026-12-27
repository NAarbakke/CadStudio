# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""The four swept fins of the Iskander missile. Units mm, missile frame.

The planform was measured on two photographs with solved cameras (2014 and 2018); fork, side plates and their screws were read from the close-up
of 2016. Thickness and bevels are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_26_iskander")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from iskander_frame import FINS, R, component
from tail_skin import PIVOT

GAP, TIP_R, THICK = 7.0, 746.0, 14.0
PLANFORM = [(6323.0, R + GAP), (6842.0, TIP_R), (7067.0, TIP_R), (7019.0, R + GAP)]    # leading edge at the root, at the tip; trailing edge at the tip, at the root
BEVELS, EDGE = (42.0, 8.0, 26.0, 0.0), 1.2       # width of the bevel along front edge, tip, rear edge and root; half the thickness left at the edge


def inset(points, by):
    """The outline with each side moved inwards by its own distance."""
    lines = []
    for (p, q), d in zip(zip(points, points[1:] + points[:1]), by):
        a, b = bd.Vector(*p), bd.Vector(*q)
        t = (b - a).normalized()
        n = bd.Vector(t.Y, -t.X)                 # the outline runs with the inside on its right
        lines.append((a + n * d, t))
    out = []
    for i, (a, t) in enumerate(lines):
        c, u = lines[i - 1]
        s = ((c.X - a.X) * u.Y - (c.Y - a.Y) * u.X) / (t.X * u.Y - t.Y * u.X)
        out.append((a.X + t.X * s, a.Y + t.Y * s))
    return out


def fin():
    """Flat plate with bevelled edges on both sides."""
    flat = inset(PLANFORM, BEVELS)
    wire = lambda pts, z: bd.Wire.make_polygon([(x, y, z) for x, y in pts], close=True)
    core = bd.extrude(bd.Face(wire(PLANFORM, -EDGE)), amount=2 * EDGE, dir=(0, 0, 1))
    side = bd.Solid.make_loft([wire(PLANFORM, EDGE), wire(flat, THICK / 2)], ruled=True)
    return core + side + side.mirror(bd.Plane.XY)


def fork():
    """Foot of the fin: a block on the skin with the fin's plate between its cheeks."""
    foot = bd.Pos(PIVOT, R + 18, 0) * bd.Box(64, 60, 34)
    foot = bd.chamfer([e for e in foot.edges().filter_by(bd.Axis.X) if e.center().Y > R + 40], 7)
    return foot - bd.Pos(PIVOT, 0, 0) * bd.Cylinder(R, 200, rotation=(0, 90, 0)) - bd.Pos(PIVOT, R + GAP + 100, 0) * bd.Box(200, 200, THICK)


def plates():
    """Screwed plate on both sides of the fin over the fork."""
    out = []
    for s in (1, -1):
        p = bd.Pos(PIVOT, R + 48 + 41, s * (THICK / 2 + 2)) * bd.Box(92, 80, 4)
        out.append(bd.chamfer(p.edges().filter_by(bd.Axis.Z), 6))
    return out


def screws():
    return [bd.Pos(PIVOT + dx, R + 89 + dy, s * (THICK / 2 + 5.25)) * bd.Cylinder(5, 2.5) for s in (1, -1) for dx in (-36, 36) for dy in (-30, 30)]


SPEC = [
    (None, "fin", "iskander_olive", [("part", "Fin", fin)]),
    (None, "fork", "iskander_olive_dark", [("part", "Fork", fork)]),
    (None, "side_plates", "iskander_olive", [("part", "Plates", plates)]),
    (None, "plate_screws", "iskander_olive_dark", [("part", "Screws", screws)]),
]
REPEATS = {label: list(FINS) for _, label, _, _ in SPEC}
PREFIX = "fins_"


@glb("../GLB/fins.glb", tolerance=0.3, angle=10)
@stl("../STL/fins.stl")
@step("../STEP/fins.step")
def fins():
    return component("fins", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    fins()
