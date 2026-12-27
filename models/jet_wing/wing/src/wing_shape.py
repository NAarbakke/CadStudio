"""The wing's surface, and the tools that cut every inside part to it. Wing frame, mm.

Outline, twist and section are measured in photographs of the 2015 wing (profile/README.md): straight leading edge from (x 0, y 1007.5) to
(x -780, y 198), straight trailing edge at x = 460; NACA four-digit section, 10.9 % thick with 3.0 % camber; the root's leading edge 90 mm
above the tip's. Every section keeps its share of the chord, so each line of constant share is straight and the skins are ruled.
"""
from functools import lru_cache
from math import cos, hypot, pi, sqrt

import build123d as bd

HALF, Y_ROOT, Y_TIP = 1007.5, 198.0, 1003.5     # half span over the tip plates, side of the front cut-out, end of the skins
SWEEP, TE = 780.0 / 809.5, 460.0
Z_ROOT, Z_TE = 90.0, 19.0
THICK, CAMBER, PEAK = 0.109, 0.0301, 0.4
SKIN, AFT = 3.0, 0.93                           # sandwich skin; share of the chord where the two skins meet
CUT_X = -415.0                                  # rear end of the front cut-out
NOTCH = [(253.0, 159.0), (470.0, 253.7)]        # trailing-edge notch: inner corner and trailing edge, |y|


def lead(y):
    return -SWEEP * (HALF - max(abs(y), Y_ROOT))


def chord(y):
    return TE - lead(y)


def _camber(s):
    return CAMBER / PEAK ** 2 * (2 * PEAK * s - s * s) if s < PEAK else CAMBER / (1 - PEAK) ** 2 * (1 - 2 * PEAK + 2 * PEAK * s - s * s)


def _half(s):
    return 5 * THICK * (0.2969 * sqrt(s) - 0.1260 * s - 0.3516 * s * s + 0.2843 * s ** 3 - 0.1036 * s ** 4) + 0.0010 * s


def _line(y, s, side):
    """Point on the upper (1) or lower (-1) surface or the mean line (0) at share s of the chord."""
    c, z0 = chord(y), Z_ROOT * (HALF - max(abs(y), Y_ROOT)) / (HALF - Y_ROOT)
    return lead(y) + s * c, z0 * (1 - s) + Z_TE * s + (_camber(s) + side * _half(s)) * c


def _inside(y, s, side, t):
    """The same surface moved t inwards."""
    e = min(1e-3, s / 2)
    (x0, z0), (x1, z1) = _line(y, s - e, side), _line(y, s + e, side)
    n = hypot(x1 - x0, z1 - z0)
    x, z = _line(y, s, side)
    return x + side * (z1 - z0) / n * t, z - side * (x1 - x0) / n * t


def z_at(x, y, side):
    """Height of the outer surface over (x, y)."""
    return _line(y, (x - lead(y)) / chord(y), side)[1]


def shares(a, b, n):
    return [a + (b - a) * (1 - cos(pi * i / n)) / 2 for i in range(n + 1)]


def _wire(y, loop):
    """Closed wire in the plane y from pieces ("line" | "curve", [(x, z), ...])."""
    edges = []
    for kind, pts in loop:
        v = [bd.Vector(x, y, z) for x, z in pts]
        edges.append(bd.Edge.make_spline(v) if kind == "curve" else bd.Edge.make_line(v[0], v[-1]))
    return bd.Wire(edges)


def _between(loop, y0, y1):
    return bd.Solid.make_loft([_wire(y, loop(y)) for y in (y0, y1)], ruled=True)


def _outer_loop(drop=0.0):
    def loop(y):
        up, low = ([(x, z - drop) for x, z in (_line(y, s, side) for s in shares(0, 1, 26))] for side in (1, -1))
        return [("curve", up), ("line", [up[-1], low[-1]]), ("curve", low[::-1])]
    return loop


@lru_cache(maxsize=None)
def outer(drop=0.0, y0=Y_ROOT, y1=Y_TIP):
    """The right wing as a full body, moved down by `drop`."""
    return _between(_outer_loop(drop), y0, y1)


@lru_cache(maxsize=None)
def outer_centre(drop=0.0):
    """The centre section as a full body: the root section carried across, before the cut-outs."""
    return _between(_outer_loop(drop), -Y_ROOT, Y_ROOT)


def _skin_loop(side, t):
    def loop(y):
        s0 = t / chord(y)
        out = [_line(y, s, side) for s in shares(0, 1, 26)]
        inn = [_inside(y, s, side, t) for s in shares(s0 * 0.5, AFT, 24)]
        nose, tail = _line(y, s0, 0), _line(y, AFT, 0)
        inn[0] = nose
        return [("curve", out), ("line", [out[-1], _line(y, 1, 0)]), ("line", [_line(y, 1, 0), tail]), ("line", [tail, inn[-1]]), ("curve", inn[::-1]), ("line", [nose, _line(y, 0, 0)])]
    return loop


def skin(side, y0=Y_ROOT, y1=Y_TIP):
    """Upper (1) or lower (-1) skin; they meet on the mean line at both edges."""
    return _between(_skin_loop(side, SKIN), y0, y1)


@lru_cache(maxsize=None)
def cavity(gap=0.15, y0=Y_ROOT, y1=Y_TIP):
    """The space between the skins, `gap` smaller all round: the bond line of the ribs and spars."""
    def loop(y):
        t = SKIN + gap
        s0 = 1.6 * t / chord(y)
        up, low = ([_inside(y, s, side, t) for s in shares(s0, AFT - 0.004, 24)] for side in (1, -1))
        return [("curve", up), ("line", [up[-1], low[-1]]), ("curve", low[::-1]), ("line", [low[0], up[0]])]
    return _between(loop, y0, y1)


@lru_cache(maxsize=None)
def cavity_centre(gap=0.15):
    return cavity(gap, -Y_ROOT, Y_ROOT)


def slab(s, width, y0, y1, over=0.0, z0=-120.0, z1=260.0):
    """Upright plank `width` thick along the line of constant chord share s, run on straight by `over` past both ends."""
    a, b = (lead(y) + s * chord(y) for y in (y0, y1))
    k = (b - a) / (y1 - y0) * over
    return prism([(a - k - width / 2, y0 - over), (a - k + width / 2, y0 - over), (b + k + width / 2, y1 + over), (b + k - width / 2, y1 + over)], z0, z1)


def prism(points, z0, z1):
    face = bd.Face(bd.Wire.make_polygon([(x, y, z0) for x, y in points], close=True))
    return bd.extrude(face, amount=z1 - z0, dir=(0, 0, 1))


def front_tool(grow=0.0, z0=-150.0, z1=300.0):
    """Body that cuts the U-shaped front opening, `grow` smaller on every side when negative."""
    w, r, far = Y_ROOT + grow, 90.0 + grow, -1200.0 + grow
    x = CUT_X + grow
    wire = bd.Wire([bd.Edge.make_line((far, -w, z0), (x - r, -w, z0)), bd.Edge.make_three_point_arc((x - r, -w, z0), (x - r + r * sqrt(0.5), -w + r - r * sqrt(0.5), z0), (x, -w + r, z0)),
                    bd.Edge.make_line((x, -w + r, z0), (x, w - r, z0)), bd.Edge.make_three_point_arc((x, w - r, z0), (x - r + r * sqrt(0.5), w - r + r * sqrt(0.5), z0), (x - r, w, z0)),
                    bd.Edge.make_line((x - r, w, z0), (far, w, z0)), bd.Edge.make_line((far, w, z0), (far, -w, z0))])
    return bd.extrude(bd.Face(wire), amount=z1 - z0, dir=(0, 0, 1))


def notch_tool(grow=0.0):
    """Body that cuts the trailing-edge notch. It is narrower than the centre section at the front and wider at the trailing edge."""
    (x0, w0), (x1, w1) = NOTCH
    slope = (w1 - w0) / (x1 - x0)
    k = sqrt(1 + slope ** 2)
    a, b = w0 + grow * (k - slope), w1 + grow * k
    return prism([(x0 - grow, -a), (x1 + 40, -b - 40 * slope), (x1 + 40, b + 40 * slope), (x0 - grow, a)], -150, 300)


def one(shape, what):
    solids = [s for s in shape.solids() if s.volume > 1.0]
    if len(solids) != 1:
        raise ValueError(f"{what} came out as {len(solids)} pieces: {[round(s.volume) for s in solids]}")
    return solids[0]


def onto(tool, side, t, centre=False):
    """A sheet of thickness t lying on the outer surface inside the upright body `tool`."""
    body, moved = (outer_centre(), outer_centre(-side * t)) if centre else (outer(), outer(-side * t))
    return (tool & moved) - body
