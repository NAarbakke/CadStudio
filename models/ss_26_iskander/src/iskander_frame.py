"""Stations, outline and small shape helpers shared by all parts of the Iskander model. Units mm.

Axis = +X from the nose tip aft; angles run about X from +Y towards +Z. The cable strip and the connector stand on top (90 degrees), as on
the missile shown in 2014; the fins stand at 45, 135, 225 and 315. Every component is modelled where it stands on the missile. How the
stations were found: profile/README.md.
"""
import sys
from math import asin, cos, degrees, radians, sin
from pathlib import Path

import build123d as bd

ROOT = Path(__file__).resolve().parents[1]
sys.path += [p for p in map(str, ROOT.glob("**/src")) if p not in sys.path]   # every component can import any other

from lib.materials import FINISHES, finishes, groups, recipes
from lib.shapes import assemble

# Paint of this missile, measured against the white rings in the photographs of 2 March 2018 (kept here: no other model uses it)
FINISHES.setdefault("iskander_olive", {"name": "Dark olive missile paint", "baseColor": "#56563F", "roughness": 0.42, "metalness": 0.05})
FINISHES.setdefault("iskander_olive_dark", {"name": "Dark olive paint, fittings", "baseColor": "#4A4B3A", "roughness": 0.50, "metalness": 0.10})
FINISHES.setdefault("iskander_marking", {"name": "Black stencil paint", "baseColor": "#1F2020", "roughness": 0.60, "metalness": 0.0})

AXIS = (0, 0, 0), (1, 0, 0)
LENGTH, R = 7185.0, 460.0                       # nose tip to the last housing at the tail; body (both stated)
SKIN_END = 7035.0                               # the skin ends here, the housings reach 150 further

BLACK_RING, WHITE_RINGS = 498.0, (652.0, 3443.0)    # middles of the painted rings
NOSE_SEAM = 710.0
GROOVE = 2215.0                                 # double groove round the nose section
JOINT = (2961.0, 3017.0)                        # nose section | joint ring | instrument section
INSTRUMENT_END = 3860.0                         # instrument section | motor body, under the front band
WELD = 4970.0                                   # double line round the motor body
MOTOR_END = 6100.0                              # motor body | tail section, under the rear band
FRONT_BAND, REAR_BAND = (3790.0, 3862.0, 3945.0), (6065.0, 6135.0)  # front band: edge | step | edge
STRIP, SIDES, FINS, HOIST = 90.0, (0.0, 180.0), (45.0, 135.0, 225.0, 315.0), 270.0    # angles about X

# Outline of the missile loaded and launched in 2018: curved tip, then straight lines (x, r)
TIP = [(0, 0), (122, 37.8), (225, 70.6), (322, 98.1), (425, 123.9), (522, 145.4), (598, 159.6), (640, 166.0)]
LINES = [TIP[-1], (3016.0, 428.5), (3570.0, R), (SKIN_END, R)]
DEPTH = 14.0                                    # painted rings are set this deep into the body


def radius(x):
    """Radius of the skin; exact behind the curved tip."""
    pts = TIP if x < TIP[-1][0] else LINES
    for (x0, r0), (x1, r1) in zip(pts, pts[1:]):
        if x <= x1:
            return r0 + (r1 - r0) * (x - x0) / (x1 - x0)
    return R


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


def whole(label, *shapes):
    return bd.Compound(children=list(shapes), label=label)


# --- bodies under the outline ----------------------------------------------------------------------------------------

def nose_body():
    """Solid under the outline from the tip to the end of the straight lines."""
    ends = [LINES[0], *LINES[1:3], (LINES[2][0], 0), (0, 0)]
    curve = bd.Edge.make_spline([(x, r, 0) for x, r in TIP], tangents=[(1, 0.31, 0), (LINES[1][0] - LINES[0][0], LINES[1][1] - LINES[0][1], 0)])
    return bd.revolve(bd.Face(bd.Wire([curve] + [bd.Edge.make_line((*a, 0), (*b, 0)) for a, b in zip(ends, ends[1:])])), bd.Axis.X)


def outline(x0, x1, inset=0.0):
    """Closed profile under the straight part of the outline between two stations, from `inset` below the skin to the axis."""
    xs = [x0, *(x for x, _ in LINES if x0 < x < x1), x1]
    return [(x0, 0)] + [(x, radius(x) - inset) for x in xs] + [(x1, 0)]


def both(a0, a1):
    """An angle range counted from the horizontal towards the strip, on both sides of the missile."""
    return [(a0, a1), (180 - a1, 180 - a0)]


def set_ring(x, width):
    """Painted ring, DEPTH deep, whose outside is the skin itself."""
    x0, x1 = x - width / 2, x + width / 2
    if x0 >= TIP[-1][0]:
        return bd.revolve(bd.Face(bd.Wire.make_polygon([(a, b, 0) for a, b in ring_profile(x0, x1, -DEPTH, 0)], close=True)), bd.Axis.X)
    slab = bd.revolve(bd.Face(bd.Wire.make_polygon([(x0, radius(x0) - DEPTH, 0), (x1, radius(x1) - DEPTH, 0), (x1, 700, 0), (x0, 700, 0)], close=True)), bd.Axis.X)
    return slab & nose_body()


def ring_profile(x0, x1, h0, h1):
    """Closed profile between two heights over the skin (negative: under it); only behind the curved tip."""
    xs = [x0, *(x for x, _ in LINES if x0 < x < x1), x1]
    return [(x, radius(x) + h0) for x in xs] + [(x, radius(x) + h1) for x in reversed(xs)]


def groove(name, x, w=4.0, d=3.0):
    """Cut for a joint line round the body."""
    return ("cut_revolve", name, [(x - w / 2, radius(x) - d), (x + w / 2, radius(x) - d), (x + w / 2, radius(x) + 5), (x - w / 2, radius(x) + 5)])


# --- things on the skin ----------------------------------------------------------------------------------------------

def layer(x0, x1, h0, h1, a0, a1):
    """Piece of a layer on the skin between two stations, heights over the skin and angles about X."""
    face = bd.Face(bd.Wire.make_polygon([(x, r, 0) for x, r in ring_profile(x0, x1, h0, h1)], close=True))
    return bd.Rot(a0, 0, 0) * bd.revolve(face, bd.Axis.X, a1 - a0)


PAINT = 1.0                                     # thickness of stencil paint


def arcs(marks, w=7.0):
    """Painted lines round the body: [(station, middle angle, half its length in degrees)]."""
    return [layer(x - w / 2, x + w / 2, 0, PAINT, a - h, a + h) for x, a, h in marks]


def stencil(text, x, angle, size, around=True):
    """Stencilled text centred on a station and an angle; its line runs round the body, or along it from the tail to the nose."""
    face = bd.Text(text, font_size=size, font="Arial", font_style=bd.FontStyle.BOLD, align=(bd.Align.CENTER, bd.Align.CENTER))
    plane = bd.Plane(origin=(0, 0, 0), x_dir=(0, 0, 1) if around else (-1, 0, 0), z_dir=(0, 1, 0))      # +Y looks at the reader
    prism = bd.extrude(plane * face, amount=radius(x) + 40)
    half = degrees(asin(min(0.95, max(face.bounding_box().size.X, size) / 2 / radius(x)))) + 2 if around else degrees(size / radius(x))
    along = size if around else face.bounding_box().size.X / 2 + size
    made = bd.Pos(x, 0, 0) * prism & layer(x - along, x + along, 0, PAINT, -half, half)
    return [bd.Rot(angle, 0, 0) * s for s in made.solids()]


def disc(x, angle, dia, h0, h1, r=None):
    """Round plate standing on the body along the radius at `angle`."""
    r = radius(x) if r is None else r
    return bd.Rot(angle, 0, 0) * bd.Pos(x, r + (h0 + h1) / 2, 0) * bd.Cylinder(dia / 2, h1 - h0, rotation=(90, 0, 0))


def screw(x, dia=16.0, h=1.2):
    """Head of one countersunk screw with its slot on +Y, its underside on the skin; REPEATS stands the row."""
    half = degrees(dia / radius(x))
    head = disc(x, 0, dia, -5, 5) & layer(x - dia, x + dia, 0, h, -half, half)
    return head - bd.Pos(x, radius(x) + h, 0) * bd.Box(dia * 0.72, 1.4, dia * 0.14)


def around(n, first=0.0, clear=()):
    """n angles round the body without those within `half` of an angle: clear = [(angle, half)]."""
    return [a for a in (first + 360 / n * i for i in range(n)) if all(abs((a - b + 180) % 360 - 180) > h for b, h in clear)]


def block(x0, x1, r0, r1, half, chamfer=0.0):
    """Block on +Y, `half` wide either side, flat on top; `chamfer` breaks its outer edges. Its foot goes down to r0."""
    solid = bd.Pos((x0 + x1) / 2, (r0 + r1) / 2, 0) * bd.Box(x1 - x0, r1 - r0, 2 * half)
    return bd.chamfer([e for e in solid.edges() if abs(e.center().Y - r1) < 1e-6], chamfer) if chamfer else solid


def ring(name, x0, x1, r0, r1, c=1.5):
    return ("lathe", name, [(x0, r0), (x1, r0), (x1, r1), (x0, r1)], c, *AXIS, True)


def turned(name, points, c=0.0):
    return ("lathe", name, points, c, *AXIS, True)


def polar(r, angle):
    return r * cos(radians(angle)), r * sin(radians(angle))
