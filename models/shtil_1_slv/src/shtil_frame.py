"""Stations, radii and small shape helpers shared by all parts of the Shtil-1 model. Units mm.

Axis = +X from the nose tip aft. Body axes: I = +Z, II = +Y, III = -Z, IV = -Y. `V(phi)` turns an angle seen in the side view (0 = towards the
viewer, positive to the right with the nose up) into an angle about X; the viewer stands on -Y. Every component is modelled in this frame, where
it stands on the vehicle; only the two satellites have a frame of their own. How the stations were found: profile/README.md.
"""
import sys
from copy import copy
from math import cos, degrees, pi, radians, sin, sqrt
from pathlib import Path

import build123d as bd

ROOT = Path(__file__).resolve().parents[1]
sys.path += [p for p in map(str, ROOT.glob("**/src")) if p not in sys.path]   # every component can import any other

from lib.materials import finishes, groups, recipes
from lib.rocket import bare_inside, smooth
from lib.shapes import assemble, build

AXIS = (0, 0, 0), (1, 0, 0)
LENGTH, R, RI = 14800.0, 950.0, 945.0           # nose tip to the exits of the steering chambers; skin outside and inside
R_LON, R_FRM = 938.0, 922.0                     # stringers and frames of the tail

NOSE_JOINT, DECK = 712.0, 996.0                 # nose cap | instrument compartment | third stage
KINK, JOINT_23 = 2467.0, 2906.0                 # third stage: end of its cone; joint with the second stage
COMMON_2 = (5076.0, 5622.0)                     # second stage's common bulkhead: edge and apex
JOINT_12 = 7500.0                               # joint of the first and second stage: 7,300 from the aft end, as stated for stage 1
COMMON_1 = (10935.0, 11552.0)                   # first stage's common bulkhead: edge and apex
AFT_EDGE, TAIL, BODY_END = 13830.0, 13880.0, 14457.0   # aft bulkhead's edge, tail section, end of the skin
SEATS = {"capsule": 180.0, "container": 0.0}    # angles about X of the two seats in use: axes IV and II
RACEWAYS = (60.0, 120.0)                        # view angles, 30 degrees either side of axis I
WEDGE = (90.0, 180.0)                           # quarter left out of the cutaway: between the viewer and axis I


def V(phi):
    return 180.0 - phi


def body(x):
    """Outside radius of the skin behind the instrument compartment."""
    if x >= JOINT_23:
        return R
    return min(925.0, 655.0 + (x - DECK) * (925.0 - 655.0) / (KINK - DECK))


# --- assemblies ------------------------------------------------------------------------------------------------------

def component(label, spec, repeats=None, prefix=""):
    """One component from its part list [(sub-group or None, label, finish, ops)]. `prefix` goes before every part's name, so
    that parts called alike in several components have names of their own in the vehicle."""
    made = assemble(recipes(spec), label, groups(spec), finishes=finishes(spec), repeats=repeats)
    painted = {name for _, name, finish, _ in spec if finish == "shtil_teal" and name.endswith(("_skin", "_skirt"))}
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


def parts_of(module, labels):
    """The named parts of a component where they stand, repeated ones at all their places."""
    out = []
    for _, label, _, ops in module.SPEC:
        if label in labels:
            places = module.REPEATS.get(label, [0])
            seed = build(ops)
            out += [bd.Rot(a, 0, 0) * seed for a in ([places[1] + 360 / places[0] * i for i in range(places[0])] if isinstance(places, tuple) else places)]
    return out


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
    face = bd.Face(bd.Wire.make_polygon([(-50, 0, 0), (LENGTH + 600, 0, 0), (LENGTH + 600, 1200, 0), (-50, 1200, 0)], close=True))
    return bd.Rot(a0, 0, 0) * bd.revolve(face, bd.Axis.X, a1 - a0)


def cutaway(module, place=None):
    """(spec, repeats) of a component without the quarter in WEDGE; `place` is where a component with a frame of its own stands. Its WHOLE names the
    parts that stay uncut ("all" for every part), its GONE those that lie in the quarter; copies standing in it go, except those of parts in WHOLE."""
    keep, spec, repeats = getattr(module, "WHOLE", ()), [], {}
    for group, label, finish, ops in module.SPEC:
        if label in getattr(module, "GONE", ()):
            continue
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


def steps(x0, x1, pitch):
    n = max(1, round((x1 - x0) / pitch))
    return [x0 + (x1 - x0) / n * i for i in range(n + 1)]


def offset(points, t):
    """The (x, r) curve moved by t to its outer side."""
    out = []
    for i, (x, r) in enumerate(points):
        (x0, r0), (x1, r1) = points[max(0, i - 1)], points[min(len(points) - 1, i + 1)]
        n = sqrt((x1 - x0) ** 2 + (r1 - r0) ** 2)
        out.append((x - (r1 - r0) / n * t, r + (x1 - x0) / n * t))
    return out


def bell(inner, t, at=bd.Pos(0, 0, 0)):
    """Nozzle wall of thickness t outside the (x, r) contour `inner`, moved to `at`. One smooth face each side."""
    curve = bd.Edge.make_spline([(x, r, 0) for x, r in smooth(inner, 4)])
    a, b = bd.Vector(*inner[0], 0), bd.Vector(*inner[-1], 0)
    up = bd.Vector(0, t, 0)
    face = bd.Face(bd.Wire([curve, bd.Edge.make_line(b, b + up), curve.moved(bd.Pos(0, t, 0)), bd.Edge.make_line(a + up, a)]))
    return at * bd.revolve(face, bd.Axis.X)



def manifold(inner, t, x, tube):
    """Ring line of radius `tube` lying on the outside of the wall that bell(inner, t) makes, at station x. The kernel
    splits such a ring but may keep the half inside the wall: the outer piece is taken, and its volume compared with an integral."""
    pts = [(a, r + t) for a, r in smooth(inner, 4)]
    curve = bd.Edge.make_spline([(a, r, 0) for a, r in pts])

    def wall(at_x):
        low, high = 0.0, 1.0
        for _ in range(40):
            mid = (low + high) / 2
            low, high = (mid, high) if (curve @ mid).X < at_x else (low, mid)
        return (curve @ low).Y

    centre, n, expected = wall(x) + 0.6 * tube, 200, 0.0
    for i in range(n):
        u = (2 * (i + 0.5) / n - 1) * tube
        half = sqrt(tube ** 2 - u ** 2)
        expected += pi * max(0.0, (centre + half) ** 2 - max(centre - half, wall(x + u)) ** 2) * 2 * tube / n
    (a, ra), (b, rb) = pts[0], pts[-1]
    core = bd.revolve(bd.Face(bd.Wire([curve, *bd.Polyline((b, rb, 0), (b, 0, 0), (a, 0, 0), (a, ra, 0)).edges()])), bd.Axis.X)
    ring = bd.Pos(x, 0, 0) * bd.Rot(0, 90, 0) * bd.Torus(centre, tube)
    out = max((ring - core).solids(), key=lambda s: s.volume)
    assert abs(out.volume / expected - 1) < 0.005, (out.volume, expected)
    return out


def closed(*parts):
    """Closed profile through arcs and points, joined by lines."""
    segs, ends = [], [(p, p) if p[0] != "arc" else (p[1], p[3]) for p in parts]
    for i, p in enumerate(parts):
        if p[0] == "arc":
            segs.append(p)
        a, b = ends[i][1], ends[(i + 1) % len(parts)][0]
        if max(abs(a[0] - b[0]), abs(a[1] - b[1])) > 1e-6:
            segs.append(("line", a, b))
    return segs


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

    def plate(self, name, t=6.0, r0=0.0, dx=0.0, r1=None):
        """The bulkhead's plate, t thick, from dx behind the dome."""
        a, b = self.arc(r0, r1 or self.r, dx), self.arc(r1 or self.r, r0, dx + t)
        return ("contour", name, [a, ("line", a[3], b[1]), b, ("line", b[3], a[1])])


def tubes(rows):
    """Plain rings [(x0, x1, r0, r1)] as one part."""
    from lib.shapes import tube
    return [tube(*row) for row in rows]


def frames(name, xs, w=20.0, r0=R_FRM, r1=R_LON):
    return [ring(f"{name}{i + 1}", x - w / 2, x + w / 2, r0, r1, 1) for i, x in enumerate(xs)]


# --- things that follow the skin -------------------------------------------------------------------------------------

def slab(x0, x1, r0, r1, half):
    """Piece of a tube between two stations and radii, `half` degrees either side of +Y."""
    face = bd.Face(bd.Wire.make_polygon([(x0, r0, 0), (x1, r0, 0), (x1, r1, 0), (x0, r1, 0)], close=True))
    return bd.Rot(-half, 0, 0) * bd.revolve(face, bd.Axis.X, 2 * half)


def bars(name, x0, x1, r0=R_LON, r1=RI, width=5.0):
    """Lengthwise rib on +Y whose top and bottom follow the skin; REPEATS stands it round the body."""
    return ("part", name, slab, x0, x1, r0, r1, degrees(width / r1) / 2)


def layer(x0, x1, h0, h1, half):
    """Layer from h0 to h1 above the skin, `half` degrees either side of +Y; it follows the third stage's cone."""
    xs = [x0] + [k for k in (KINK, JOINT_23) if x0 < k < x1] + [x1]
    at = [(x, body(x - 0.01 if x == JOINT_23 and x != x0 else x)) for x in xs]
    face = bd.Face(bd.Wire.make_polygon([(x, r + h0, 0) for x, r in at] + [(x, r + h1, 0) for x, r in reversed(at)], close=True))
    return bd.Rot(-half, 0, 0) * bd.revolve(face, bd.Axis.X, 2 * half)


def sheet(outline, phis, h=5.0, h0=0.0):
    """Plate h0..h above the skin with the outline [(x, sideways)] as seen from outside, at each view angle in phis."""
    x0, x1 = min(p[0] for p in outline), max(p[0] for p in outline)
    side = max(abs(p[1]) for p in outline)
    prism = bd.extrude(bd.Face(bd.Wire.make_polygon([(x, 0, w) for x, w in outline], close=True)), amount=1200, dir=(0, 1, 0))
    seed = layer(x0, x1, h0, h, degrees(side / (0.9 * body(x0))) + 3) & prism
    return [bd.Rot(V(phi), 0, 0) * seed for phi in phis]


def raceway(x0, x1, w=170.0, h=38.0, slope=70.0):
    """Cable duct on +Y along the body: w wide, h high with a narrower top, its ends sloping down to the skin."""
    out = []
    for lift, half, ramp in ((0, w / 2, 0), (h - 9, w / 2 - 13, slope)):
        r0, r1 = R + lift, R + (h - 9 if not lift else h)
        k = slope * (h - 9) / h
        pts = [(x0, r0), (x0 + k, r1), (x1 - k, r1), (x1, r0)] if not lift else [(x0 + k + 8, r0), (x0 + slope + 14, r1), (x1 - slope - 14, r1), (x1 - k - 8, r0)]
        half = degrees(half / R)
        out.append(bd.Rot(-half, 0, 0) * bd.revolve(bd.Face(bd.Wire.make_polygon([(x, r, 0) for x, r in pts], close=True)), bd.Axis.X, 2 * half))
    return out[0] + out[1]


def duct_strips(x0, x1):
    """The strips of skin under the cable ducts, to keep flat marks out of them."""
    return [bd.Rot(V(p), 0, 0) * slab(x0, x1, R, R + 60, 7.0) for p in RACEWAYS]


def oblong(x, dx, w, c):
    """Outline of a patch at x, dx long and w wide, with corners cut by c; round ends when c reaches half the width."""
    a, b = dx / 2, w / 2
    if c >= b:
        end = [(sin(pi * i / 12) * b, -cos(pi * i / 12) * b) for i in range(13)]
        pts = [(a - b + u, s) for u, s in end] + [(-a + b - u, -s) for u, s in end]
        pts = [p for i, p in enumerate(pts) if i == 0 or max(abs(p[0] - pts[i - 1][0]), abs(p[1] - pts[i - 1][1])) > 1e-6]
        pts = pts[:-1] if max(abs(pts[0][0] - pts[-1][0]), abs(pts[0][1] - pts[-1][1])) < 1e-6 else pts
    elif c:
        pts = [(-a + c, -b), (a - c, -b), (a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c)]
    else:
        pts = [(-a, -b), (a, -b), (a, b), (-a, b)]
    return [(x + u, s) for u, s in pts]


def patch(name, x, dx, w, phi, h=5.0, h0=0.0, c=0.0):
    """Op for plates on the skin at view angle phi, or one at each angle of a list."""
    return ("part", name, sheet, oblong(x, dx, w, c), phi if isinstance(phi, list) else [phi], h, h0)


def opening(name, x, dx, w, phi, c, below=60.0, above=60.0):
    """Op that cuts a window through everything from `below` under the skin to `above` over it."""
    return ("cut_part", name, sheet, oblong(x, dx, w, c), phi if isinstance(phi, list) else [phi], above, -below)


def letters(text, x0, pitch, size, phi, h=4.0, font="Arial"):
    """Upright capitals one under the other with the nose up, the first at station x0, on the skin."""
    out = []
    for i, letter in enumerate(text):
        x = x0 + pitch * i
        face = bd.Text(letter, font_size=size, font=font, font_style=bd.FontStyle.BOLD, align=(bd.Align.CENTER, bd.Align.CENTER))
        prism = bd.extrude(bd.Plane(origin=(x, 0, 0), x_dir=(0, 0, -1), z_dir=(0, 1, 0)) * face, amount=1200)
        skin = layer(x - size, x + size, 0, h, degrees(size / body(x)))
        out += [bd.Rot(V(phi), 0, 0) * s for s in (skin & prism).solids()]
    return out


def stencil(text, x, width, height, phi, h=2.0, font="Arial"):
    """A line of capitals round the body that reads with the nose up, its middle at station x: `width` and `height` of the whole line are as given."""
    face = bd.Text(text, font_size=100, font=font, font_style=bd.FontStyle.BOLD, align=(bd.Align.CENTER, bd.Align.CENTER))
    size = face.bounding_box().size
    fitted = bd.Matrix([[width / size.X, 0, 0, 0], [0, height / size.Y, 0, 0], [0, 0, 1, 0]])      # about the middle of the line; bd.scale() works about each letter's own
    flat = [f.transform_geometry(fitted) for f in face.faces()]
    prisms = [bd.extrude(bd.Plane(origin=(x, 0, 0), x_dir=(0, 0, -1), z_dir=(0, 1, 0)) * f, amount=1200) for f in flat]
    skin = layer(x - height, x + height, 0, h, degrees(width / 2 / body(x)) + 2)
    return [bd.Rot(V(phi), 0, 0) * s for p in prisms for s in (skin & p).solids()]


def outlined(points, x, phi, h=2.0, holes=()):
    """Painted figure on the skin: a closed outline [(along the body, sideways)] round station x, less the outlines in `holes`."""
    def prism(pts):
        return bd.extrude(bd.Face(bd.Wire.make_polygon([(x + a, 0, -b) for a, b in pts], close=True)), amount=1200, dir=(0, 1, 0))
    reach, side = max(abs(a) for a, _ in points), max(abs(b) for _, b in points)
    body_ = layer(x - reach - 2, x + reach + 2, 0, h, degrees(side / body(x)) + 1) & prism(points)
    for hole in holes:
        body_ = body_ - prism(hole)
    return [bd.Rot(V(phi), 0, 0) * s for s in body_.solids()]


def under_skin(x0, x1):
    """Op that cuts studs back to the inside of the skin between two stations."""
    return ("cut_lathe", "UnderSkin", [(x0, RI), (x1, RI), (x1, RI + 20), (x0, RI + 20)], 0)


def screws(name, x, r=R, dia=11.0):
    """One screw head on +Y; REPEATS stands the row round the body."""
    return ("pins", name, x, r, r + 0.25 * dia, dia, 1)


def disc_screws(x, phi, radius, n, dia, h0):
    """Screw heads on a circle on a round cover on the cylindrical skin, standing h0 above it."""
    out = []
    for i in range(n):
        t = 2 * pi * i / n
        a = V(phi) + degrees(radius * sin(t) / R)
        out.append(bd.Rot(a, 0, 0) * bd.Pos(x + radius * cos(t), R + h0 + 0.2 * dia, 0) * bd.Cylinder(dia / 2, 0.4 * dia, rotation=(90, 0, 0)))
    return out


def clear_of(angles, gaps):
    """The angles about X that keep `half` degrees away from each view angle in gaps [(phi, half)]."""
    return [a for a in angles if all(abs((a - V(phi) + 180) % 360 - 180) > half for phi, half in gaps)]


def around(n, first=0.0):
    return [first + 360 / n * i for i in range(n)]


def at(r, angle):
    """(y, z) of a point at radius r and angle about X."""
    return r * cos(radians(angle)), r * sin(radians(angle))


def line(*points):
    """Points (x, r, angle about X) as (x, y, z)."""
    return [(x, *at(r, a)) for x, r, a in points]
