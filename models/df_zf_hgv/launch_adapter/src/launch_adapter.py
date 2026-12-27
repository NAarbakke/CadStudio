# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Flared adapter between the DF-ZF and its round booster, parade version only. Units mm, vehicle frame.

It belongs to the missile, not to the glide vehicle, and stays behind with the booster. The outline follows three photographs, the
round covers the 2025 view from the front through its solved camera. The plain ring that ends it here stands for the start of the booster.
"""
import sys
from functools import cache
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "df_zf_hgv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from df_zf_frame import END, R, SEAM, SPREAD, angle, belly, component, edge, low_edge, mirrored, one, polar, sewn, sheet, top

STATIONS = [END + (SEAM - END) * u for u in (0, 0.08, 0.17, 0.27, 0.38, 0.5, 0.62, 0.73, 0.82, 0.9, 0.96, 1.0)]
A_EDGE, A_LOW = angle(*edge(END)), angle(*low_edge(END))                # where the two edges run out on the round end
RING = 60.0                                                             # start of the booster, as a plain ring
COVERS = [(4635.0, 0.451, 108.0), (4650.0, 0.740, 108.0)]                # station, place across the top (0 ridge, 1 edge), diameter
DEPTH, GAP = 12.0, 1.5


def share(x):
    """How far the outline has gone from the vehicle's section to the circle: straight, then rounded off."""
    u = (x - END) / (SEAM - END)
    return u / 0.9 if u < 0.8 else 1 - (1 - u) ** 2 / 0.36


def toward(x, a, angle_at_ring):
    """Point `a` of the vehicle's last section, moved towards its place on the circle."""
    (y, z), k = polar(R, angle_at_ring), share(x)
    return bd.Vector(x, a.Y + (y - a.Y) * k, a.Z + (z - a.Z) * k)


def upper(x, t):
    return toward(x, top(END, t), 90 - (90 - A_EDGE) * t)


def lower(x, t):
    return toward(x, belly(END, t), -90 + (90 + A_LOW) * t)


def wall(x, s, side):
    """Side wall from the upper edge (s = 0) to the lower edge (s = 1): flat at the vehicle, round at the ring."""
    a, b = top(END, 1), belly(END, 1)
    p = toward(x, a + (b - a) * s, A_EDGE + (A_LOW - A_EDGE) * s)
    return bd.Vector(p.X, side * p.Y, p.Z)


@cache
def skin():
    """The flare as one solid without its covers."""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeFace
    across, down = [(t + 1) / 2 for t in SPREAD], [0.0, 0.25, 0.5, 0.75, 1.0]
    vs = [(x - END) / (SEAM - END) for x in STATIONS]
    sheets = [sheet([[f(x, t) for t in SPREAD] for x in STATIONS], across, vs) for f in (upper, lower)]
    sheets += [sheet([[wall(x, s, side) for s in down] for x in STATIONS], down, vs) for side in (1, -1)]
    ends = [bd.Wire([bd.Edge(BRepBuilderAPI_MakeEdge(q.VIso(v)).Edge()) for q in sheets]) for v in (0.0, 1.0)]
    return sewn([*(BRepBuilderAPI_MakeFace(q, 1e-6).Face() for q in sheets), *(BRepBuilderAPI_MakeFace(w.wrapped, True).Face() for w in ends)], 1e-3)


def bore(x, t, dia, depth):
    """Round cutter standing on the skin along its normal."""
    d = 2.0
    n = (upper(x, t + d / 500) - upper(x, t - d / 500)).cross(upper(x + d, t) - upper(x - d, t)).normalized()
    n = n if n.Z > 0 else -n
    return bd.Plane(origin=upper(x, t), z_dir=n) * bd.Pos(0, 0, (60 - depth) / 2) * bd.Cylinder(dia / 2, 60 + depth)


def flare():
    solid = skin()
    for pocket in mirrored([bore(x, t, dia + 2 * GAP, DEPTH) for x, t, dia in COVERS]):
        solid = solid - pocket
    return one(solid)


def covers():
    return mirrored([one(bore(x, t, dia, DEPTH) & skin()) for x, t, dia in COVERS])


def ring():
    ring = bd.Pos(SEAM + RING / 2, 0, 0) * bd.Cylinder(R, RING, rotation=(0, 90, 0))
    return bd.chamfer(ring.edges(), 2.0)


SPEC = [
    (None, "flare", "df17_green", [("part", "Flare", flare)]),
    (None, "covers", "df17_green", [("part", "Covers", covers)]),
    (None, "booster_ring", "df17_green", [("part", "Ring", ring)]),
]
PREFIX = "adapter_"


@glb("../GLB/launch_adapter.glb", tolerance=0.3, angle=10)
@stl("../STL/launch_adapter.stl")
@step("../STEP/launch_adapter.step")
def launch_adapter():
    return component("launch_adapter", SPEC, PREFIX)


if __name__ == "__main__":
    launch_adapter()
