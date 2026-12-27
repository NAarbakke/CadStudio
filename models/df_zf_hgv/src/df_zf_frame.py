"""Stations, sections and small shape helpers shared by all parts of the DF-ZF model. Units mm.

X runs aft from the nose tip, Y to starboard, Z up; Z = 0 is the axis of the round booster behind. Every component is modelled where it
stands. How the numbers were found, and how good they are: profile/README.md.
"""
import sys
from functools import cache
from math import atan2, cos, degrees, radians, sin
from pathlib import Path

import build123d as bd

ROOT = Path(__file__).resolve().parents[1]
sys.path += [p for p in map(str, ROOT.glob("**/src")) if p not in sys.path]   # every component can import any other

from lib.airfoils import lookup, ruled, sewn
from lib.materials import FINISHES, finishes, groups, recipes
from lib.shapes import assemble

# Paint of this vehicle, measured against the white paint in the same photographs (kept here: no other model uses it)
FINISHES.setdefault("df17_green", {"name": "Dark blue-green missile paint", "baseColor": "#4A6162", "roughness": 0.38, "metalness": 0.05})
FINISHES.setdefault("df17_white", {"name": "White missile paint", "baseColor": "#E4E6E4", "roughness": 0.40, "metalness": 0.0})
FINISHES.setdefault("df17_tip_grey", {"name": "Light grey nose", "baseColor": "#BFC4C6", "roughness": 0.42, "metalness": 0.10})

NOSE_JOINT, END = 1148.0, 4545.0                # edge of the light nose; joint with the adapter behind
COVER_T = 6.0                                   # plain plate that closes the base
BODY_END = END - COVER_T
SEAM, R = 5330.0, 475.5                         # the adapter meets the round booster here

# Fitted curves: x | ridge | half width at the upper edge, its height | keel | height of the lower edge; the side wall between the edges opens from x = 2900 aft
CURVES = [(0, -86, 28, -107, -145, -119), (200, -57, 69, -112, -151, -124), (700, 19, 169, -127, -165, -139), (1150, 94, 256, -150, -180, -162),
          (1500, 137, 312, -159, -195, -171), (2200, 186, 412, -178, -231, -190), (2900, 229, 504, -199, -267, -211), (3150, 244, 519, -176, -276, -213),
          (3500, 274, 496, -145, -283, -220), (3900, 298, 471, -120, -287, -233), (4250, 294, 471, -94, -279, -242), (4545, 287, 475, -78, -269, -252)]
ARCH = [(0, 2.70, 1.90), (1150, 2.70, 1.90), (4545, 1.91, 1.98)]       # x | the two powers of the arched top
BELLY = 1.73, 1.10                              # the same for the underside
STATIONS = [0, 100, 200, 330, 480, 640, 800, 960, 1130, 1300, 1480, 1660, 1840, 2020, 2200, 2380, 2560, 2730, 2880, 3000, 3080, 3160, 3260, 3380, 3500, 3640,
            3780, 3920, 4070, 4220, 4370, 4460, END]


# --- the shape ---------------------------------------------------------------------------------------------------------

def ridge(x): return lookup(CURVES, x, 1)


def edge(x): return lookup(CURVES, x, 2), lookup(CURVES, x, 3)


def keel(x): return lookup(CURVES, x, 4)


def low_edge(x): return lookup(CURVES, x, 2), lookup(CURVES, x, 5)


def top(x, t):
    """Point of the arched top, t = -1..1 from the port edge to the starboard edge."""
    (y, z), p, q = edge(x), lookup(ARCH, x, 1), lookup(ARCH, x, 2)
    return bd.Vector(x, t * y, z + (ridge(x) - z) * max(0.0, 1 - abs(t) ** p) ** q)


def belly(x, t):
    y, z = low_edge(x)
    return bd.Vector(x, t * y, z - (z - keel(x)) * max(0.0, 1 - abs(t) ** BELLY[0]) ** BELLY[1])


def normal(x, t, d=2.0):
    """Outward normal of the top."""
    n = (top(x, t + d / 500) - top(x, t - d / 500)).cross(top(x + d, t) - top(x - d, t)).normalized()
    return n if n.Z > 0 else -n


# --- surfaces ----------------------------------------------------------------------------------------------------------

def _spline(points, params):
    from OCP.GeomAPI import GeomAPI_Interpolate
    from OCP.collections import HArray1_double, HArray1_gp_Pnt
    from OCP.gp import gp_Pnt
    pts, us = HArray1_gp_Pnt(1, len(points)), HArray1_double(1, len(params))
    for i, (q, u) in enumerate(zip(points, params), 1):
        pts.SetValue(i, gp_Pnt(*q))
        us.SetValue(i, u)
    fit = GeomAPI_Interpolate(pts, us, False, 1e-7)
    fit.Perform()
    return fit.Curve()


def sheet(rows, us, vs):
    """Smooth surface through rows of points; sheets with the same `vs` share their side edges exactly."""
    from OCP.Geom import Geom_BSplineSurface
    from OCP.collections import Array2_gp_Pnt
    curves = [_spline([tuple(p) for p in row], us) for row in rows]
    columns = [_spline([(q.X(), q.Y(), q.Z()) for q in (c.Pole(i) for c in curves)], vs) for i in range(1, curves[0].NbPoles() + 1)]
    net = Array2_gp_Pnt(1, len(columns), 1, columns[0].NbPoles())
    for i, c in enumerate(columns, 1):
        for j in range(1, c.NbPoles() + 1):
            net.SetValue(i, j, c.Pole(j))
    a, b = curves[0], columns[0]
    return Geom_BSplineSurface(net, a.Knots(), b.Knots(), a.Multiplicities(), b.Multiplicities(), a.Degree(), b.Degree(), False, False)


SPREAD = [sin(radians(90 * i / 12)) for i in range(-12, 13)]            # closer together towards the edges


def closed_body(upper, lower, stations):
    """Solid between two sheets of points upper(x, t) and lower(x, t), with flat side walls and flat ends."""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeFace
    us, vs = [(t + 1) / 2 for t in SPREAD], [(x - stations[0]) / (stations[-1] - stations[0]) for x in stations]
    a, b = (sheet([[f(x, t) for t in SPREAD] for x in stations], us, vs) for f in (upper, lower))
    sides = [a, b, ruled(a.UIso(0.0), b.UIso(0.0)), ruled(a.UIso(1.0), b.UIso(1.0))]
    ends = []
    for v in (0.0, 1.0):
        lines = [bd.Edge(BRepBuilderAPI_MakeEdge(s.VIso(v)).Edge()) for s in (a, b)]
        lines += [bd.Edge.make_line(lines[0] @ k, lines[1] @ k) for k in (0, 1)]
        ends.append(BRepBuilderAPI_MakeFace(bd.Wire(lines).wrapped, True).Face())
    return sewn([*(BRepBuilderAPI_MakeFace(s, 1e-6).Face() for s in sides), *ends], 1e-3)


NOSE_R, NOSE_Z = 30.0, -115.5                   # rounding of the tip and the height of its middle


@cache
def glider():
    """The whole outer shape as one solid, with its rounded tip."""
    body = closed_body(top, belly, STATIONS)
    a = radians(35)                             # a ball that runs out into a cone wider than the vehicle
    p = NOSE_R * (1 - sin(a)), NOSE_R * cos(a)
    far = p[0] + 2000 / sin(a) * cos(a), p[1] + 2000
    curve = [bd.Edge.make_three_point_arc((0, 0), (NOSE_R * (1 - cos(radians(27))), NOSE_R * sin(radians(27))), p), bd.Edge.make_line(p, far),
             bd.Edge.make_line(far, (6000, far[1])), bd.Edge.make_line((6000, far[1]), (6000, 0)), bd.Edge.make_line((6000, 0), (0, 0))]
    return one(body & bd.Pos(0, 0, NOSE_Z) * bd.revolve(bd.Face(bd.Wire(curve)), bd.Axis.X))


def one(shape):
    solids = shape.solids()
    if len(solids) != 1:
        raise ValueError(f"expected one solid, got {len(solids)}")
    return solids[0]


def slab(x0, x1, size=3000.0):
    return bd.Pos((x0 + x1) / 2, 0, 0) * bd.Box(x1 - x0, size, size)


def on_top(x, y):
    """Plane on the top at a station and a distance from the middle, its Z outwards and its X aft."""
    t = y / edge(x)[0]
    p, n = top(x, t), normal(x, t)
    ahead = bd.Vector(1, 0, 0)
    return bd.Plane(origin=p, x_dir=ahead - n * ahead.dot(n), z_dir=n)


def raised(prism, n, thick=1.0):
    """Paint on the skin: what `prism` leaves of the body moved outwards along n, less the body itself."""
    return [s for s in ((prism & bd.Pos(*(n * thick)) * glider()) - glider()).solids() if s.volume > 1]


def mirrored(shapes):
    return [*shapes, *(s.mirror(bd.Plane.XZ) for s in shapes)]


def polar(r, angle):
    return r * cos(radians(angle)), r * sin(radians(angle))


def angle(y, z):
    return degrees(atan2(z, y))


# --- assemblies --------------------------------------------------------------------------------------------------------

def component(label, spec, prefix=""):
    """One component from its part list [(sub-group or None, label, finish, ops)]; `prefix` goes before every part's name."""
    return rename(assemble(recipes(spec), label, groups(spec), finishes=finishes(spec)), prefix)


def rename(node, prefix):
    for child in node.children:
        rename(child, prefix)
    if not node.children:
        node.label = prefix + node.label
    return node


def whole(label, *shapes):
    return bd.Compound(children=list(shapes), label=label)
