"""Stations, radii and small shape helpers shared by all parts of the Sarmat model. Units mm.

Axis = +X from the nose tip aft; the nozzle exits stand at the stated length. `V(phi)` turns an angle seen by camera A of the launch film
of 2022 (0 = towards the viewer, positive to the right with the nose up) into an angle about X; that viewer stands on -Y. Raceways, slots and most ports are
alike on both sides of the plane through phi = 0 and 180; single ports and the break in the bands are not. Camera B looks at phi = 150, camera C at phi = -90. Every component is modelled in this frame, where it stands on the missile; only the first-stage
engine has a frame of its own. How the stations were found: profile/README.md.
"""
import sys
from copy import copy
from math import asin, cos, degrees, pi, radians, sin, sqrt
from pathlib import Path

import build123d as bd

ROOT = Path(__file__).resolve().parents[1]
sys.path += [p for p in map(str, ROOT.glob("**/src")) if p not in sys.path]   # every component can import any other

from lib.materials import finishes, groups, recipes
from lib.rocket import smooth
from lib.shapes import assemble, build

AXIS = (0, 0, 0), (1, 0, 0)
LENGTH, R, RI = 35300.0, 1500.0, 1488.0         # nose tip to nozzle exits; skin outside and inside
R_STR, R_FRM, R_FILL = 1462.0, 1430.0, 1426.0   # ribs reach in to R_STR, frames to R_FRM; propellant volume

FAIRING_END, GREY_END = 4750.0, 5650.0          # fairing | grey instrument section | second stage
BELTS = (5990.0, 10480.0, 21940.0)              # support belts, each over a bulkhead's edge
S2_AFT = 8750.0                                 # second stage: tanks | aft skirt, under the thick black band
SEPARATION = 9870.0                             # stages 1 and 2 part here, just behind the thin black band
S1_FRONT, S1_COMMON, S1_AFT = 10480.0, 21940.0, 30110.0     # edges of the first stage's three bulkheads
BODY_END, RING_END = 32350.0, 33150.0           # white skin | silver ring | engines
RACEWAYS = (-72.0, 72.0)                        # view angles of the two raceways
RACEWAY_HALF = 95.0                             # half their width
A_HOOD = 0.0                                    # view angle of the hood's middle in the unused draft fairing; exterior_nose.py has its own, measured in 2026
ENGINES = (0.0, 90.0, 180.0, 270.0)             # angles about X of the four engines
WEDGE = (97.0, 173.0)                           # quarter left out of the cutaway: 7 to 83 degrees to the right of camera A's view


def V(phi):
    return (180.0 - phi) % 360


# --- assemblies ------------------------------------------------------------------------------------------------------

def component(label, spec, repeats=None, prefix=""):
    """One component from its part list [(sub-group or None, label, finish, ops)]. `prefix` goes before every part's name, so
    that parts called alike in several components have names of their own in the missile."""
    return rename(assemble(recipes(spec), label, groups(spec), finishes=finishes(spec), repeats=repeats), prefix)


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


def sector(x0, x1, r0, r1, a0, a1):
    """Piece of a tube between two stations, radii and angles about X."""
    face = bd.Face(bd.Wire.make_polygon([(x0, r0, 0), (x1, r0, 0), (x1, r1, 0), (x0, r1, 0)], close=True))
    return bd.Rot(a0, 0, 0) * bd.revolve(face, bd.Axis.X, a1 - a0)


def cutaway(module):
    """(spec, repeats) of a component without the quarter in WEDGE. Its WHOLE names the parts that stay uncut ("all" for every part);
    copies standing in the quarter go, except those of parts in WHOLE."""
    keep, spec, repeats = getattr(module, "WHOLE", ()), [], {}
    for group, label, finish, ops in module.SPEC:
        stays = keep == "all" or label in keep
        if label in module.REPEATS:
            places = module.REPEATS[label]
            angles = [places[1] + 360 / places[0] * i for i in range(places[0])] if isinstance(places, tuple) else places
            repeats[label] = angles if stays else [a for a in angles if not WEDGE[0] - 1 < a % 360 < WEDGE[1] + 1]
        elif not stays:
            ops = ops + [("cut_part", "CutawayWedge", sector, -50, LENGTH + 900, 0, 2200, *WEDGE)]
        spec.append((group, label, finish, ops))
    return spec, repeats


# --- turned parts ----------------------------------------------------------------------------------------------------

def ring(name, x0, x1, r0, r1, c=1.5):
    return ("lathe", name, [(x0, r0), (x1, r0), (x1, r1), (x0, r1)], c, *AXIS, True)


def turned(name, points, c=0.0, origin=(0, 0, 0), axis=(1, 0, 0)):
    return ("lathe", name, points, c, origin, axis, True)


def steps(x0, x1, pitch):
    n = max(1, round((x1 - x0) / pitch))
    return [x0 + (x1 - x0) / n * i for i in range(n + 1)]


def closed(*parts):
    """Closed profile for a "contour" op through points and ("arc", p, mid, q), joined by lines."""
    segs, ends = [], [(p, p) if p[0] != "arc" else (p[1], p[3]) for p in parts]
    for i, p in enumerate(parts):
        if p[0] == "arc":
            segs.append(p)
        a, b = ends[i][1], ends[(i + 1) % len(parts)][0]
        if max(abs(a[0] - b[0]), abs(a[1] - b[1])) > 1e-6:
            segs.append(("line", a, b))
    return segs


def bell(inner, t):
    """Nozzle wall of thickness t outside the (x, r) contour `inner`. One smooth face each side: a stack of cones makes every later boolean slow."""
    curve = bd.Edge.make_spline([(x, r, 0) for x, r in smooth(inner, 4)])
    a, b, up = bd.Vector(*inner[0], 0), bd.Vector(*inner[-1], 0), bd.Vector(0, t, 0)
    return bd.revolve(bd.Face(bd.Wire([curve, bd.Edge.make_line(b, b + up), curve.moved(bd.Pos(0, t, 0)), bd.Edge.make_line(a + up, a)])), bd.Axis.X)


class Dome:
    """Spherical bulkhead from its apex on the axis to its edge at radius r."""

    def __init__(self, apex, edge, r=RI):
        s = edge - apex
        self.apex, self.sign, self.rho, self.r = apex, (1 if s > 0 else -1), (r * r + s * s) / (2 * abs(s)), r

    def x(self, r, dx=0.0):
        return self.apex + dx + self.sign * (self.rho - sqrt(self.rho ** 2 - r * r))

    def arc(self, r0, r1, dx=0.0):
        rm = (r0 + r1) / 2
        return ("arc", (self.x(r0, dx), r0), (self.x(rm, dx), rm), (self.x(r1, dx), r1))

    def plate(self, name, t=8.0, r0=0.0):
        return ("contour", name, closed(self.arc(r0, self.r), self.arc(self.r, r0, t)))


# --- things that follow the round skin -------------------------------------------------------------------------------

def slab(x0, x1, r0, r1, half):
    """Piece of a tube, `half` degrees either side of +Y."""
    return sector(x0, x1, r0, r1, -half, half)


def bars(name, x0, x1, r0, r1, width):
    """Lengthwise bar on +Y whose top and bottom follow the skin; REPEATS stands it round the body."""
    return ("part", name, slab, x0, x1, r0, r1, degrees(width / r1) / 2)


def frames(name, xs, w=24.0, r0=R_FRM, r1=R_STR):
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


def discs(marks, d, h, h0=0.0, r=R):
    """Round plates of diameter d on the skin at [(station, view angle)]."""
    return [p for x, phi in marks for p in plate(x, d, d, [phi], h, h0, d / 2, r)]


def raceway(x0, x1, h0=0.0, h1=46.0, half=RACEWAY_HALF, bevel=26.0):
    """Cover of a raceway on the skin at +Y with bevelled sides."""
    t = [(R + h0 - 20, -half), (R + h0 - 20, half), (R + h1 - bevel, half), (R + h1, half - bevel), (R + h1, bevel - half), (R + h1 - bevel, -half)]
    bar = bd.extrude(bd.Face(bd.Wire.make_polygon([(x0, y, z) for y, z in t], close=True)), amount=x1 - x0, dir=(1, 0, 0))
    return bar - bd.Pos((x0 + x1) / 2, 0, 0) * bd.Cylinder(R + h0, x1 - x0 + 10, rotation=(0, 90, 0))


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


# --- outside only (exterior/) ----------------------------------------------------------------------------------------

def port_rims(marks, d, h=7.0, w=22.0):
    """Raised rims round the round ports at [(station, view angle)], w wide outside the diameter d."""
    return [a - b for a, b in zip(discs(marks, d + 2 * w, h), discs(marks, d, h + 20, -20))]


def port_screws(marks, d, n=8, dia=12.0, h=11.0, h0=7.0):
    """n screw heads on the rim of each port; d is the diameter of their circle."""
    from lib.shapes import pins
    out = []
    for x, phi in marks:
        for i in range(n):
            a = 2 * pi * (i + 0.5) / n
            out += [bd.Rot(V(phi) + degrees(d / 2 * sin(a) / R), 0, 0) * s for s in pins(x + d / 2 * cos(a), R + h0, R + h, dia, 1)]
    return out


def raceway_run(x0, x1, pitch=1200.0, gap=6.0):
    """Covers of one raceway between two stations, in lengths of about `pitch` with a gap between them."""
    xs = steps(x0, x1, pitch)
    return [raceway(a + gap / 2, b - gap / 2) for a, b in zip(xs, xs[1:])]


def raceway_flanges(x0, x1, w=46.0, h=7.0):
    """The two strips that hold a raceway on the skin, one along each side."""
    off = degrees((RACEWAY_HALF + w / 2) / R)
    return [bd.Rot(s * off, 0, 0) * slab(x0, x1, R, R + h, degrees(w / R) / 2 - 0.02) for s in (1, -1)]


def raceway_screws(x0, x1, pitch=300.0, w=46.0, h=7.0, dia=14.0):
    from lib.shapes import pins
    off = degrees((RACEWAY_HALF + w / 2) / R)
    return [bd.Rot(s * off, 0, 0) * p for x in steps(x0 + 60, x1 - 60, pitch) for s in (1, -1) for p in pins(x, R + h, R + h + 4, dia, 1)]


def raceway_nose(x0, x1, foot=8.0):
    """Sloped end of a raceway: full height at x1, `foot` high at x0."""
    bar = raceway(x0, x1)
    wedge = bd.extrude(bd.Face(bd.Wire.make_polygon([(x0 - 1, R + foot, -200), (x1 - 20, R + 47, -200), (x1 - 20, R + 90, -200), (x0 - 1, R + 90, -200)], close=True)), amount=400, dir=(0, 0, 1))
    return bar - wedge
