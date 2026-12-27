"""Stations, radii and small shape helpers shared by all parts of the Bulava model. Units mm.

Axis = +X from the nose tip aft; angles run about X from +Y towards +Z. Every component is modelled where it stands in the missile. The
four orange stripes of the nose stand at 0, 90, 180 and 270 degrees, the borders of the paint fields between them. How the stations
were found: profile/README.md.
"""
import sys
from math import cos, degrees, radians, sin, sqrt, tan
from pathlib import Path

import build123d as bd

ROOT = Path(__file__).resolve().parents[1]
sys.path += [p for p in map(str, ROOT.glob("**/src")) if p not in sys.path]   # every component can import any other

from lib.materials import finishes, groups, recipes
from lib.shapes import assemble, build, flange_bolts

AXIS = (0, 0, 0), (1, 0, 0)
LENGTH, R = 12100.0, 1000.0                     # with the front section; outside of the coat (START data)
R_SKIN, R_IN, R_STR, R_FRM = 992.0, 980.0, 962.0, 925.0   # skin under the coat, its inside; stringers and frames reach in to these

BAND = 1890.0                                   # black band of the nose begins
ORANGE = 2526.0                                 # orange ring
FAIRING_END = 2811.0                            # end of the fairing and of the orange ring; the paint fields begin
FRONT_END = 3306.0                              # front section | third stage
SEP_23, SEP_12 = 5070.0, 8307.0                 # the stages part here
CASE_END = 11195.0                              # first stage: skirt | tail section
ROWS = (FAIRING_END, 4858.0, 6570.0, SEP_12)    # borders of the three rows of paint fields
GAP = 4.0                                       # the coat stops this far from a joint
LIGHT_RINGS = (3160.0, 7520.0)                  # paint in service: middle of the two lighter rings (photograph, +/-100)
LIGHT_WIDTH = 160.0                             # assumed
WEDGE = (90.0, 180.0)                           # quarter left out of the cutaway
RACEWAYS = (45.0, 225.0)                        # cable covers, on borders of the paint fields

# Nose outline: round tip, cone and one arc that ends parallel to the axis, each tangent to the next; fitted to the section of 19.12.2010
CONE, OGIVE, NOSE_END = radians(29.5), 3900.0, 2640.0
OGIVE_X = NOSE_END - OGIVE * sin(CONE)          # where the cone runs into the arc
APEX = OGIVE_X - (R - OGIVE * (1 - cos(CONE))) / tan(CONE)
TIP = -APEX * sin(CONE) / (1 - sin(CONE))       # radius of the tip
CAP = 300.0                                     # nose cap | shell


# --- assemblies ------------------------------------------------------------------------------------------------------

def component(label, spec, repeats=None, prefix=""):
    """One component from its part list [(sub-group or None, label, finish, ops)]; `prefix` goes before every part's name."""
    return rename(assemble(recipes(spec), label, groups(spec), finishes=finishes(spec), repeats=repeats), prefix)


def rename(node, prefix):
    for child in node.children:
        rename(child, prefix)
    if not node.children:
        node.label = prefix + node.label
    return node


def fit(spec, cuts, *others):
    """The part list with parts cut back to their neighbours: {label: [labels of the parts it gives way to]}. The neighbours may stand
    in `others`, the part lists of other components, and are taken as they stand at angle 0 of their row."""
    made = {label: ops for parts in (*others, spec) for _, label, _, ops in parts}
    return [(g, label, f, ops + [("cut_part", f"FitTo_{o}", build, made[o]) for o in cuts.get(label, ())]) for g, label, f, ops in spec]


def whole(label, *shapes):
    return bd.Compound(children=list(shapes), label=label)


def wedge():
    a0, a1 = WEDGE
    face = bd.Face(bd.Wire.make_polygon([(-50, 0, 0), (LENGTH + 50, 0, 0), (LENGTH + 50, 1500, 0), (-50, 1500, 0)], close=True))
    return bd.Rot(a0, 0, 0) * bd.revolve(face, bd.Axis.X, a1 - a0)


def cutaway(module):
    """(spec, repeats) of a component without the quarter in WEDGE. Its WHOLE names the parts that stay uncut ("all" for every part);
    copies that stand in the quarter go, except those of parts in WHOLE."""
    keep, spec, repeats = getattr(module, "WHOLE", ()), [], {}
    for group, label, finish, ops in module.SPEC:
        stays = keep == "all" or label in keep
        if label in module.REPEATS:
            places = module.REPEATS[label]
            angles = [places[1] + 360 / places[0] * i for i in range(places[0])] if isinstance(places, tuple) else places
            if label in getattr(module, "CUT_ROWS", ()):   # large repeated pieces are cut one by one instead of left out
                ops = [("part", "Row", lambda ops=ops, angles=angles: [bd.Rot(a, 0, 0) * build(ops) for a in angles]), ("cut_part", "CutawayWedge", wedge)]
            else:
                repeats[label] = angles if stays else [a for a in angles if not WEDGE[0] - 1 < a % 360 < WEDGE[1] + 1]
        elif not stays:
            ops = ops + [("cut_part", "CutawayWedge", wedge)]
        spec.append((group, label, finish, ops))
    return spec, repeats


# --- turned parts ----------------------------------------------------------------------------------------------------

def ring(name, x0, x1, r0, r1, c=1.5):
    return ("lathe", name, [(x0, r0), (x1, r0), (x1, r1), (x0, r1)], c, *AXIS, True)


def turned(name, points, c=0.0):
    return ("lathe", name, points, c, *AXIS, True)


def frames(name, xs, w=20.0, r0=R_FRM, r1=R_IN):
    return [ring(f"{name}{i + 1}", x - w / 2, x + w / 2, r0, r1, 2) for i, x in enumerate(xs)]


def bolts(name, r, x, side, size=14):
    """Nut and stud end on the face at x; REPEATS stands the circle."""
    return flange_bolts(name, *AXIS, r, size, 1, [(x, side)])


def screws(name, x, r=R, dia=14.0):
    return ("pins", name, x, r, r + 0.2 * dia, dia, 1)


def sector(x0, x1, r0, r1, half):
    """Piece of a tube, `half` degrees either side of +Y."""
    face = bd.Face(bd.Wire.make_polygon([(x0, r0, 0), (x1, r0, 0), (x1, r1, 0), (x0, r1, 0)], close=True))
    return bd.Rot(-half, 0, 0) * bd.revolve(face, bd.Axis.X, 2 * half)


def turned_piece(points, half, at=0.0):
    """A closed (x, r) outline turned through `half` degrees either side of the angle `at`."""
    face = bd.Face(bd.Wire.make_polygon([(x, r, 0) for x, r in points], close=True))
    return bd.Rot(at - half, 0, 0) * bd.revolve(face, bd.Axis.X, 2 * half)


def bars(name, x0, x1, r0, r1, width):
    """Lengthwise bar on +Y whose top and bottom follow the skin."""
    return ("part", name, sector, x0, x1, r0, r1, degrees(width / r1) / 2)


def rod(name, p, q, points, c=1.5):
    """Turned part on the line from p to q, both (x, r) at angle 0: `points` are (distance from p, radius); a negative distance counts from q."""
    (x0, r0), (x1, r1) = p, q
    length = sqrt((x1 - x0) ** 2 + (r1 - r0) ** 2)
    pts = [(length + a if a < 0 else a, r) for a, r in points]
    return ("lathe", name, pts, c, (x0, r0, 0), ((x1 - x0) / length, (r1 - r0) / length, 0))


def around(n, first=0.0):
    return [first + 360 / n * i for i in range(n)]


def clear_of(angles, gaps):
    """The angles that keep `half` degrees away from each angle in gaps [(angle, half)]."""
    return [a for a in angles if all(abs((a - g + 180) % 360 - 180) > half for g, half in gaps)]


OFF_RACEWAY = [(a, 3.5) for a in RACEWAYS]
JOINT = {"r": 943.0, "n": 36, "first": 5.0}     # bolt circles on the joint frames


# --- outlines made of lines and arcs ----------------------------------------------------------------------------------

def back(segs):
    return [(s[0], *s[:0:-1]) for s in reversed(segs)]


def closed(outer, inner):
    """Closed outline from two open ones that run the same way."""
    return outer + [("line", outer[-1][-1], inner[-1][-1])] + back(inner) + [("line", inner[0][1], outer[0][1])]


def nose_r(x, depth=0.0):
    """Radius of the outside of the nose at x, or of the surface `depth` inside it."""
    tip = TIP * (1 - sin(CONE)) + depth * sin(CONE)
    if x < tip:
        return sqrt(max(0.0, (TIP - depth) ** 2 - (TIP - x) ** 2))
    if x < OGIVE_X + depth * sin(CONE):
        return (x - APEX) * tan(CONE) - depth / cos(CONE)
    if x < NOSE_END:
        return R - OGIVE + sqrt((OGIVE - depth) ** 2 - (x - NOSE_END) ** 2)
    return R - depth


def nose_side(x0, x1, depth):
    """Outline of the nose between two stations aft of the round tip, `depth` inside it."""
    def at(x):
        return x, nose_r(x, depth)
    turn, segs = OGIVE_X + depth * sin(CONE), []
    if x0 < turn:
        segs.append(("line", at(x0), at(min(turn, x1))))
    a, b = max(x0, turn), min(x1, NOSE_END)
    if a < b:
        segs.append(("arc", at(a), at((a + b) / 2), at(b)))
    if x1 > NOSE_END:
        segs.append(("line", at(max(x0, NOSE_END)), at(x1)))
    return segs


def nose_layer(x0, x1, outer, inner):
    """Closed outline of a layer of the nose between two depths."""
    return closed(nose_side(x0, x1, outer), nose_side(x0, x1, inner))


def tip_layer(x1, outer, inner):
    """Closed outline of the round tip of the nose from the axis back to x1, between two depths."""
    def side(depth):
        top, meet = (depth, 0.0), TIP * (1 - sin(CONE)) + depth * sin(CONE)
        a = radians(90) - CONE                  # the arc turns from the axis to where the cone begins
        mid = (TIP - (TIP - depth) * cos(a / 2), (TIP - depth) * sin(a / 2))
        return [("arc", top, mid, (meet, nose_r(meet, depth)))] + nose_side(meet, x1, depth)
    return closed(side(outer), side(inner))


def outline_face(segs):
    def v(p):
        return bd.Vector(p[0], p[1], 0)
    return bd.Face(bd.Wire([bd.Edge.make_line(v(s[1]), v(s[2])) if s[0] == "line" else bd.Edge.make_three_point_arc(*map(v, s[1:])) for s in segs]))


def nose_piece(x0, x1, outer, inner, half, at=0.0):
    """Part of such a layer, `half` degrees either side of the angle `at`."""
    return bd.Rot(at - half, 0, 0) * bd.revolve(outline_face(nose_layer(x0, x1, outer, inner)), bd.Axis.X, 2 * half)
