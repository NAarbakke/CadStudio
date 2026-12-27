"""The tank walls of the first and second stage: milled waffle, internal frames and weld zones. Units mm, vehicle frame.

Measured on photographs of a recovered piece of an RSM-54's first stage, the front 2.2 m of its fuel tank (profile/README.md): 60 lengthwise ribs, five
pockets of 109 mm between frames 545 mm apart, a plate ring with 80 holes for each frame and, 125 mm in front of a frame, a weld with a smooth
land, a ring rib on either side of it and twice as many lengthwise ribs. The other tanks of these two stages are given the same wall.
"""
from math import cos, pi, sin, sqrt

import build123d as bd

from shtil_frame import RI, at, steps

R_RIB, R_LAND = 924.0, 940.0                    # the ribs' tops; the smooth land along a weld
R_IN, R_LIP, R_HOLES = 872.0, 885.0, 903.0      # frames: inner edge, their thicker lip, circle of the holes
RIB, FILLET = 6.0, 10.0                         # width of all ribs; radius in the pockets' corners
BAY, POCKET = 545.0, 109.0                      # distance of frames and of ring ribs
FIRST = 3.0                                     # angle about X of the first rib, so pockets are centred on the body axes
RIBS, EXTRA = (60, FIRST), (60, 0.0)            # places of the lengthwise ribs and of those added at a weld
LAND, FRONT, BACK = 15.0, 112.0, 45.0           # half width of a weld's land; ring ribs in front of and behind the weld


def rings(x0, x1, frames, welds=()):
    """Stations of the ring ribs between x0 and x1, frames left out."""
    n0, n1 = int((frames[0] - x0 - 30) // POCKET), int((x1 - frames[-1] - 30) // POCKET)
    out = [frames[0] - POCKET * k for k in range(n0, 0, -1)]
    for a, b in zip(frames, frames[1:]):
        w = next((w for w in welds if a < w < b), None)
        out += steps(a, b, POCKET)[1:-1] if w is None else steps(a, w - FRONT, 103)[1:] + steps(w + BACK, b, 100)[:-1]
    return out + [frames[-1] + POCKET * k for k in range(1, n1 + 1)]


def bars(a, b, flared=(True, True)):
    """One piece of a lengthwise rib on +Y from a to b, with the pocket's round corners at its `flared` ends."""
    h, k = RIB / 2, FILLET * (1 - sqrt(0.5))
    def end(x, s, wide):
        """Points from the +s side to the -s side; s = 1 at the front end, -1 at the rear."""
        if not wide:
            return [("p", (x, h)), ("p", (x, -h))]
        f = FILLET
        return [("a", (x + s * f, h), (x + s * k, h + k), (x, h + f)), ("a", (x, -h - f), (x + s * k, -h - k), (x + s * f, -h))]
    front, rear = end(a, 1, flared[0]), end(b, -1, flared[1])
    rear = [(p[0], *[(x, -z) for x, z in p[1:]]) for p in rear]          # rear end from -s to +s
    edges, last, path = [], None, front + rear
    first = path[0][1]
    for p in path:
        if last is not None:
            edges.append(bd.Edge.make_line((last[0], R_RIB, last[1]), (p[1][0], R_RIB, p[1][1])))
        if p[0] == "a":
            edges.append(bd.Edge.make_three_point_arc(*[(x, R_RIB, z) for x, z in p[1:]]))
        last = p[-1]
    edges.append(bd.Edge.make_line((last[0], R_RIB, last[1]), (first[0], R_RIB, first[1])))
    wide = h + (FILLET if any(flared) else 0)
    return bd.extrude(bd.Face(bd.Wire(edges)), amount=sqrt(RI ** 2 - wide ** 2) - 0.02 - R_RIB, dir=(0, 1, 0))


def pieces(lo, hi, ends, welds):
    """The rib between two faces, in two pieces if a weld's land lies between them."""
    w = next((w for w in welds if lo < w < hi), None)
    return [bars(lo, hi, ends)] if w is None else [bars(lo, w - LAND, (ends[0], False)), bars(w + LAND, hi, (False, ends[1]))]


def rib(x0, x1, stops, welds=()):
    """Lengthwise rib on +Y from x0 to x1: one piece in each pocket between the ring ribs and frames at `stops`, none on a weld's land."""
    h = RIB / 2
    lows, highs = [x0, *(x + h for x in stops)], [*(x - h for x in stops), x1]
    return [p for i, (lo, hi) in enumerate(zip(lows, highs)) for p in pieces(lo, hi, (i > 0, i < len(stops)), welds)]


def extra(stops, welds):
    """The ribs added at each weld, midway between the others: from the ring rib in front of it to the first ring rib or frame at least 78 mm behind."""
    out = []
    for w in welds:
        zone = [x for x in stops if w - FRONT - 1 < x <= min(s for s in stops if s > w + 78)]
        out += [p for a, b in zip(zone, zone[1:]) for p in pieces(a + RIB / 2, b - RIB / 2, (True, True), welds)]
    return out


def turned_copies(make, angles, *args):
    """Copies of the pieces make(*args) at the given angles about X, as one part."""
    seed = make(*args)
    return [bd.Rot(a, 0, 0) * s for a in angles for s in seed]


def ring_ribs(name, xs):
    from shtil_frame import tubes
    return ("part", name, tubes, [(x - RIB / 2, x + RIB / 2, R_RIB, RI) for x in xs])


def lands(name, welds):
    """The smooth land along each weld with its two low ridges."""
    from lib.shapes import lathe
    def profile(w):
        edge = [(-LAND, RI), (-LAND, R_LAND), (-11, R_LAND), (-11, R_LAND - 4), (-7, R_LAND - 4), (-7, R_LAND)]
        return [(w + x, r) for x, r in edge] + [(w - x, r) for x, r in reversed(edge)]
    return ("part", name, lambda: [lathe(profile(w), 0) for w in welds])


def frames(xs):
    """Ops for the internal frames: a ring rib, on it a plate ring with a thicker lip and 80 holes."""
    out = []
    for i, x in enumerate(xs, 1):
        half = [(4, R_IN), (4, R_LIP), (2, R_LIP), (2, R_RIB), (RIB / 2, R_RIB), (RIB / 2, RI)]
        out.append(("lathe", f"Frame{i}", [(x - d, r) for d, r in half] + [(x + d, r) for d, r in reversed(half)], 0, (0, 0, 0), (1, 0, 0), True))
    return out + [("cut_axial_pins", f"Holes{i}", x, R_HOLES, 11, 20, 80) for i, x in enumerate(xs, 1)]


def pads(places, flat=934.0):
    """Round thickenings of the wall under its fittings [(x, angle about X, radius)], with a flat face at radius `flat`."""
    return [bd.Rot(a, 0, 0) * (bd.Pos(x, flat + 15, 0) * bd.Cylinder(r, 30, rotation=(90, 0, 0)) & bd.Pos(x, 0, 0) * bd.Cylinder(RI, 3 * r, rotation=(0, 90, 0))) for x, a, r in places]


def clear(places):
    """The room over those pads, to cut the ribs."""
    return [bd.Pos(x, *at(930, a)) * bd.Rot(a, 0, 0) * bd.Cylinder(r, 60, rotation=(90, 0, 0)) for x, a, r in places]


def beside(places):
    """Angles of the lengthwise ribs that pass over those pads."""
    around = [FIRST + 6 * i for i in range(60)]
    return sorted({a for _, p, r in places for a in around if 924 * abs(sin(pi / 180 * (a - p))) < r + RIB and cos(pi / 180 * (a - p)) > 0})
