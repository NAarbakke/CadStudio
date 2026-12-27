# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Compressor of the JetCat P400: impeller, its nut and the front cover that closes the blade passages. Engine frame, mm.

Published: 75 mm at the inlet, 106 mm at the outlet, seven full and seven splitter blades, 98,000 rpm, pressure ratio 3.8. The
outlet width (7 mm), blade angles (60 degrees at the inlet tip, about 35 swept back at the outlet), hub line and thicknesses are
worked out from the stated flow or assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "jet_wing")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from jet_wing_frame import component, offset_line, spun, turned
from math import cos, hypot, pi, radians, sin
from p400_frame import FEED_PATH, HOOD_SCREWS, LUBE_PATH, R_OUT, TIP_GAP, X_HUB, X_IN, hub, quarter, shroud

BORE = 4.01
IN, OUT = 1.21, 0.37                            # wrap rate of the blades at inlet and outlet, radians per radian along the ellipse


def grid_solid(a, b):
    """Solid between two equal grids of points [row][column]: a smooth face through each and ruled faces round the rim."""
    from OCP.Geom import Geom_BSplineSurface
    from OCP.GeomAPI import GeomAPI_Interpolate
    from OCP.collections import Array2_gp_Pnt, HArray1_double, HArray1_gp_Pnt
    from OCP.gp import gp_Pnt
    from lib.airfoils import _face, ruled, sewn

    def params(rows):
        acc = [0.0] * len(rows[0])
        for row in rows:
            d = [0.0]
            for p, q in zip(row, row[1:]):
                d.append(d[-1] + sum((s - t) ** 2 for s, t in zip(p, q)) ** 0.5)
            acc = [s + t / d[-1] / len(rows) for s, t in zip(acc, d)]
        return [s / acc[-1] for s in acc]

    def spline(points, us):
        pts, par = HArray1_gp_Pnt(1, len(points)), HArray1_double(1, len(us))
        for i, (q, u) in enumerate(zip(points, us), 1):
            pts.SetValue(i, gp_Pnt(*q))
            par.SetValue(i, u)
        make = GeomAPI_Interpolate(pts, par, False, 1e-7)
        make.Perform()
        return make.Curve()

    us, vs = params(a), params([list(c) for c in zip(*a)])

    def surface(grid):
        curves = [spline(row, us) for row in grid]
        cols = [spline([(q.X(), q.Y(), q.Z()) for q in (c.Pole(i) for c in curves)], vs) for i in range(1, curves[0].NbPoles() + 1)]
        net = Array2_gp_Pnt(1, len(cols), 1, cols[0].NbPoles())
        for i, c in enumerate(cols, 1):
            for j in range(1, c.NbPoles() + 1):
                net.SetValue(i, j, c.Pole(j))
        return Geom_BSplineSurface(net, curves[0].Knots(), cols[0].Knots(), curves[0].Multiplicities(), cols[0].Multiplicities(),
                                   curves[0].Degree(), cols[0].Degree(), False, False)
    s, t = surface(a), surface(b)
    rim = [ruled(s.VIso(0.0), t.VIso(0.0)), ruled(s.VIso(1.0), t.VIso(1.0)), ruled(s.UIso(0.0), t.UIso(0.0)), ruled(s.UIso(1.0), t.UIso(1.0))]
    return sewn([_face(f) for f in (s, t, *rim)], 1e-4)


def blade(start=0.0, n=14, spans=5, sink=0.8):
    """One blade from the ellipse angle `start` to the outlet; its root runs `sink` into the hub. Both sides are the camber
    surface moved half the thickness along its normal."""
    def point(a, s):
        (xh, rh), (xs, rs) = hub(a), shroud(a)
        wide = hypot(xs - xh, rs - rh)
        s = s * (1 + sink / wide) - sink / wide
        t = -(IN * a + (OUT - IN) * a * a / pi)                          # the blades trail: the rotor turns towards +angle
        x, r = xh + (xs - xh) * s, min(rh + (rs - rh) * s, R_OUT - 0.15)
        return bd.Vector(x, r * cos(t), r * sin(t))
    rows = [[], []]
    for j in range(spans):
        s, pair = j / (spans - 1), ([], [])
        for i in range(n + 1):
            u = i / n
            a, e = start + (pi / 2 - start) * u, 1e-3
            along = point(min(a + e, pi / 2), s) - point(max(a - e, 0), s)
            across = point(a, min(s + e, 1)) - point(a, max(s - e, 0))
            normal = along.cross(across).normalized()
            half = (0.62 - 0.32 * s) * min(1.0, 0.4 + 6 * u, 0.5 + 5 * (1 - u))
            p = point(a, s)
            for side, k in zip(pair, (half, -half)):
                q = p + normal * k
                side.append((q.X, q.Y, q.Z))
        rows[0].append(pair[0])
        rows[1].append(pair[1])
    return grid_solid(*rows)


def impeller():
    line = quarter(hub)
    back = [(X_HUB + 1.5, R_OUT), (X_HUB + 2.1, 49), (117.6, 34), (121.5, 17), (124.0, 13.5), (124.0, BORE), (77.0, BORE), (77.0, 9.5), line[0]]
    body = spun([("curve", *line), *(("line", p, q) for p, q in zip([line[-1], *back], back))])
    out = body + [bd.Rot(360 / 7 * i, 0, 0) * blade() for i in range(7)]
    out = out + [bd.Rot(360 / 7 * (i + 0.5), 0, 0) * blade(start=radians(38), n=10) for i in range(7)]
    solids = out.solids()
    if len(solids) != 1:
        raise ValueError(f"the impeller came out as {len(solids)} pieces")
    return solids[0]


def cover():
    """Front cover: follows the blade tips, runs out as the front wall of the diffuser and turns aft into the case."""
    inner = quarter(shroud, 10, TIP_GAP)
    outer = offset_line(inner, 1.8)
    x, r = inner[-1][0], inner[0][1]                       # wall of the diffuser, bore at the inlet
    outer[0] = (X_IN, r + 1.8)
    return spun([("line", (79.0, r), inner[0]), ("curve", *inner), ("line", inner[-1], (x, 64.0)), ("arc", (x, 64.0), (108.2, 70.2), (113.5, 71.2)), ("line", (113.5, 71.2), (117.5, 71.2)),
                 ("line", (117.5, 71.2), (117.5, 72.6)), ("line", (117.5, 72.6), (112.6, 72.6)), ("arc", (112.6, 72.6), (106.4, 70.8), (x - 1.8, 65.0)),
                 ("line", (x - 1.8, 65.0), (x - 1.8, outer[-1][1])), ("curve", (x - 1.8, outer[-1][1]), *outer[-2::-1]), ("line", outer[0], (79.0, r + 1.8)), ("line", (79.0, r + 1.8), (79.0, r))])


SPEC = [
    (None, "impeller", "machined_steel", [("part", "Impeller", impeller)]),
    (None, "compressor_nut", "dark_steel", [turned("Nose", [(70.0, 0), (70.0, 4.5), (73.0, 6.8), (77.0, 7.6), (77.0, 0)], 0.3),
                                            ("cut_lathe", "Thread", [(71.5, 0), (71.5, 3.01), (78, 3.01), (78, 0)], 0.0),
                                            ("cut_hex_circle", "Flats", (70.0, 0, 0), (1, 0, 0), 0.0, 4.0, 3.0, 1)]),
    (None, "compressor_cover", "anodised_alu", [("part", "Cover", cover), ("cut_sweep", "FeedHole", FEED_PATH, 3.0, 6.0), ("cut_sweep", "OilHole", LUBE_PATH, 2.0, 5.0),
                                                  ("cut_pins", "HoodScrewHoles", 112.0, 66.0, 76.0, 3.0, *HOOD_SCREWS)]),
]
REPEATS = {}
WHOLE = ("impeller", "compressor_nut")
PREFIX = "p400_"


@glb("../GLB/p400_compressor.glb", tolerance=0.08, angle=10)
@stl("../STL/p400_compressor.stl")
@step("../STEP/p400_compressor.step")
def p400_compressor():
    return component("compressor", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    p400_compressor()
