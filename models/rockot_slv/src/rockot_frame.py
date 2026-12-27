"""Stations, radii and small shape helpers shared by all parts of the Rockot model. Units mm.

Axis = +X from the nose tip aft. Body axes of the user's guide (Figure 2-1, section A-A): I = +Z, II = +Y, III = -Z, IV = -Y.
`V(phi)` turns an angle seen in the guide's side view (0 = towards the viewer, positive to the right with the nose up) into
an angle about X; the viewer stands on -Y. Every component is modelled in this frame, where it stands on the vehicle; only
the first-stage engine has a frame of its own. How the stations were found: profile/README.md.
"""
import sys
from copy import copy
from math import asin, cos, degrees, pi, radians, sin, sqrt
from pathlib import Path

import build123d as bd

ROOT = Path(__file__).resolve().parents[1]
sys.path += [p for p in map(str, ROOT.glob("**/src")) if p not in sys.path]   # every component can import any other

from lib.materials import finishes, groups, recipes
from lib.rocket import bare_inside, smooth
from lib.shapes import assemble, build

AXIS = (0, 0, 0), (1, 0, 0)
LENGTH, R, RI = 29150.0, 1250.0, 1238.0         # overall; skin outside and inside
R_STR, R_FRM = 1216.0, 1190.0                   # stringers reach in to R_STR, frames to R_FRM

FAIRING_END, DECK, EQ_END = 6735.0, 6747.0, 7281.0   # fairing | payload interface plane | equipment compartment
UPPER_JOINT = 9366.0                            # upper composite installation plane
S2_FRAME = (9890.0, 9931.0)                     # front frame of the second stage
SEPARATION = 11720.0                            # stages 1 and 2 part here
S1_JOINT = 13030.0                              # forward section | tanks of the first stage
TAIL, SKIRT = 27060.0, 28075.0                  # tail compartment, tail skirt
PADS = (108.0, 288.0)                           # view angles of the shoes that run on the container's two rails
WEDGE = (90.0, 180.0)                           # quarter left out of the cutaway: between the viewer and axis I


def V(phi):
    return 180.0 - phi


# --- assemblies ------------------------------------------------------------------------------------------------------

def component(label, spec, repeats=None, prefix=""):
    """One component from its part list [(sub-group or None, label, finish, ops)]. `prefix` goes before every part's name, so
    that parts called alike in several components have names of their own in the vehicle."""
    made = assemble(recipes(spec), label, groups(spec), finishes=finishes(spec), repeats=repeats)
    painted = {name for _, name, finish, _ in spec if finish == "band_ivory" and name.endswith("_skin")}
    for leaf in made.leaves:
        if leaf.label in painted:
            bare_inside(leaf)
    return rename(made, prefix)


def rename(node, prefix):
    for child in node.children:
        rename(child, prefix)
    if not node.children:
        node.label = prefix + node.label
    return node


def fit(spec, cuts, *others):
    """The part list with parts cut back to their neighbours: {label: [labels of the parts it gives way to]}. The neighbours
    may stand in `others`, the part lists of other components."""
    made = {label: ops for parts in (*others, spec) for _, label, _, ops in parts}
    return [(g, label, f, ops + [("cut_part", f"FitTo_{o}", build, made[o]) for o in cuts.get(label, ())]) for g, label, f, ops in spec]


def whole(label, *shapes):
    return bd.Compound(children=list(shapes), label=label)


def placed(shape, label, location, prefix=""):
    """A copy of an assembly at another place, with `prefix` before its parts' names. The parts share the original's geometry, so files store it once."""
    def again(node, name):
        if node.children:
            return bd.Compound(children=[again(c, c.label) for c in node.children], label=name)
        c = copy(node)
        c.locate(location * node.location)
        c.label = name
        return c
    return rename(again(shape, label), prefix)


def wedge():
    a0, a1 = WEDGE
    face = bd.Face(bd.Wire.make_polygon([(-50, 0, 0), (LENGTH + 50, 0, 0), (LENGTH + 50, 1500, 0), (-50, 1500, 0)], close=True))
    return bd.Rot(a0, 0, 0) * bd.revolve(face, bd.Axis.X, a1 - a0)


def cutaway(module, place=None):
    """(spec, repeats) of a component without the quarter in WEDGE; `place` is where a component with a frame of its own stands. Its WHOLE names the parts that stay uncut ("all" for
    every part); copies standing in the quarter go, except those of parts in WHOLE."""
    keep, spec, repeats = getattr(module, "WHOLE", ()), [], {}
    for group, label, finish, ops in module.SPEC:
        stays = keep == "all" or label in keep
        if label in module.REPEATS:
            places = module.REPEATS[label]
            angles = [places[1] + 360 / places[0] * i for i in range(places[0])] if isinstance(places, tuple) else places
            repeats[label] = angles if stays else [a for a in angles if not WEDGE[0] - 1 < a % 360 < WEDGE[1] + 1]
        elif not stays:
            ops = ops + [("cut_part", "CutawayWedge", wedge if place is None else lambda: place.inverse() * wedge())]
        spec.append((group, label, finish, ops))
    return spec, repeats


# --- turned parts ----------------------------------------------------------------------------------------------------

def ring(name, x0, x1, r0, r1, c=1.5):
    return ("lathe", name, [(x0, r0), (x1, r0), (x1, r1), (x0, r1)], c, *AXIS, True)


def turned(name, points, c=0.0, origin=(0, 0, 0), axis=(1, 0, 0)):
    return ("lathe", name, points, c, origin, axis, True)


def polyline(points):
    return [("line", p, q) for p, q in zip(points, points[1:] + points[:1])]


def steps(x0, x1, pitch):
    n = max(1, round((x1 - x0) / pitch))
    return [x0 + (x1 - x0) / n * i for i in range(n + 1)]


def bell(inner, t, at=bd.Pos(0, 0, 0)):
    """Nozzle wall of thickness t outside the (x, r) contour `inner`, moved to `at`. One smooth face each side: a stack of cones
    makes every later boolean slow."""
    curve = bd.Edge.make_spline([(x, r, 0) for x, r in smooth(inner, 4)])
    a, b = bd.Vector(*inner[0], 0), bd.Vector(*inner[-1], 0)
    up = bd.Vector(0, t, 0)
    face = bd.Face(bd.Wire([curve, bd.Edge.make_line(b, b + up), curve.moved(bd.Pos(0, t, 0)), bd.Edge.make_line(a + up, a)]))
    return at * bd.revolve(face, bd.Axis.X)


def wall(points, t):
    """Closed profile of a plate that lies between the curve `points` and the same curve moved aft by t."""
    return points + [(x + t, r) for x, r in reversed(points)]


class Dome:
    """Spherical bulkhead from its apex on the axis to its edge at radius r."""

    def __init__(self, apex, edge, r=RI):
        s = edge - apex
        self.apex, self.sign, self.rho, self.r = apex, (1 if s > 0 else -1), (r * r + s * s) / (2 * abs(s)), r

    def x(self, r, dx=0.0):
        return self.apex + dx + self.sign * (self.rho - sqrt(self.rho ** 2 - r * r))

    def radius_at(self, x, dx=0.0):
        d = self.rho - abs(x - self.apex - dx)
        return sqrt(self.rho ** 2 - d * d)

    def arc(self, r0, r1, dx=0.0):
        rm = (r0 + r1) / 2
        return ("arc", (self.x(r0, dx), r0), (self.x(rm, dx), rm), (self.x(r1, dx), r1))

    def ball(self):
        """The sphere that the front of the bulkhead is part of."""
        return bd.Pos(self.apex + self.sign * self.rho, 0, 0) * bd.Sphere(self.rho)

    def plate(self, name, t=8.0, r0=0.0):
        a, b = self.arc(r0, self.r), self.arc(self.r, r0, t)
        return ("contour", name, [a, ("line", a[3], b[1]), b, ("line", b[3], a[1])])


# --- things that follow the round skin -------------------------------------------------------------------------------

def slab(x0, x1, r0, r1, half):
    """Piece of a tube between two stations and radii, `half` degrees either side of +Y."""
    face = bd.Face(bd.Wire.make_polygon([(x0, r0, 0), (x1, r0, 0), (x1, r1, 0), (x0, r1, 0)], close=True))
    return bd.Rot(-half, 0, 0) * bd.revolve(face, bd.Axis.X, 2 * half)


def bars(name, x0, x1, r0, r1, width):
    """Lengthwise bar on +Y whose top and bottom follow the skin; REPEATS stands it round the body."""
    return ("part", name, slab, x0, x1, r0, r1, degrees(width / r1) / 2)


def frames(name, xs, w=20.0, r0=R_FRM, r1=R_STR):
    return [ring(f"{name}{i + 1}", x - w / 2, x + w / 2, r0, r1, 2) for i, x in enumerate(xs)]


def oblong(dx, w, c):
    """Outline of a patch dx long and w wide with corners cut by c; round ends when c reaches half the width."""
    a, b = dx / 2, w / 2
    if c >= b:
        end = [(sin(pi * i / 8) * b, -cos(pi * i / 8) * b) for i in range(9)]
        return [(a - b + u, s) for u, s in end] + [(-a + b - u, -s) for u, s in end]
    return [(-a + c, -b), (a - c, -b), (a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c)]


def plate(x, dx, w, phis, h, h0, c, r):
    """A plate h0..h above the radius r, dx long and w wide with its corners cut by c, at each view angle in phis."""
    if c:
        prism = bd.extrude(bd.Face(bd.Wire.make_polygon([(x + a, 0, b) for a, b in oblong(dx, w, c)], close=True)), amount=r + 200, dir=(0, 1, 0))
        seed = slab(x - dx / 2 - 5, x + dx / 2 + 5, r + h0, r + h, degrees(asin(w / 2 / r)) + 2) & prism
    else:
        seed = slab(x - dx / 2, x + dx / 2, r + h0, r + h, degrees(w / 2 / r))
    return [bd.Rot(V(phi), 0, 0) * seed for phi in phis]


def patch(name, x, dx, w, phi, h=3.0, h0=0.0, c=0.0, r=R):
    """Op for plates on the skin at view angle phi, or one at each angle of a list."""
    return ("part", name, plate, x, dx, w, phi if isinstance(phi, list) else [phi], h, h0, c, r)


def opening(name, x, dx, w, phi, c, r0=R - 60, r1=R + 60):
    """Op that cuts a window through everything between two radii."""
    return ("cut_part", name, plate, x, dx, w, phi if isinstance(phi, list) else [phi], r1 - R, r0 - R, c, R)


def shoe(x0, x1, tip, w=200.0):
    """Half of a guide shoe on +Y: a ramp from the skin at x0 up to `tip` above it at x1's end, where its mate stands."""
    flat = x1 - 70 if x1 > x0 else x1 + 70
    prof = bd.Face(bd.Wire.make_polygon([(x0, R - 20, 0), (flat, R + tip, 0), (x1, R + tip, 0), (x1, R - 20, 0)], close=True))
    body = bd.extrude(prof, amount=w / 2, dir=(0, 0, 1), both=True)
    return body - bd.Pos((x0 + x1) / 2, 0, 0) * bd.Cylinder(R, abs(x1 - x0) + 20, rotation=(0, 90, 0))


def shoes(*halves):
    """Both guide shoes, each made of (x0, x1, tip) halves."""
    seeds = [shoe(*h) for h in halves]
    return [bd.Rot(V(phi), 0, 0) * s for phi in PADS for s in seeds]


def conduit(x0, x1, r, phi):
    """Half-round cable cover lying on the skin."""
    tube = bd.Pos((x0 + x1) / 2, R, 0) * bd.Cylinder(r, x1 - x0, rotation=(0, 90, 0))
    return bd.Rot(V(phi), 0, 0) * (tube - bd.Pos((x0 + x1) / 2, 0, 0) * bd.Cylinder(R, x1 - x0 + 10, rotation=(0, 90, 0)))


def screws(name, x, r=R, dia=14.0):
    """One screw head on +Y; REPEATS stands the row round the body."""
    return ("pins", name, x, r, r + 0.2 * dia, dia, 1)


def clear_of(angles, gaps):
    """The angles about X that keep `half` degrees away from each view angle in gaps [(phi, half)]."""
    return [a for a in angles if all(abs((a - V(phi) + 180) % 360 - 180) > half for phi, half in gaps)]


def around(n, first=0.0):
    return [first + 360 / n * i for i in range(n)]


def at(r, angle):
    """(y, z) of a point at radius r and angle about X."""
    return r * cos(radians(angle)), r * sin(radians(angle))
