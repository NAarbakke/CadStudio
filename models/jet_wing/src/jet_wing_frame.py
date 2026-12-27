"""Frames, finishes and small shape helpers shared by all parts of the jet wing. Units mm.

Wing frame: +X aft, +Y to the pilot's right, +Z up (out of the upper surface); x = 0, z = 0 is the leading edge at the wing tip.
Engine frame: axis = +X, x = 0 at the front tip of the starter, x = 376 at the nozzle exit; angles about X run from +Y towards +Z.
Every component is modelled where it stands. How the numbers were found: profile/README.md.
"""
import sys
from copy import copy
from math import hypot
from pathlib import Path

import build123d as bd

ROOT = Path(__file__).resolve().parents[1]
sys.path += [p for p in map(str, ROOT.glob("**/src")) if p not in sys.path]   # every component can import any other

import lib.materials
from lib.shapes import assemble, build

AXIS = (0, 0, 0), (1, 0, 0)

# Finishes of this model only. They are kept here, not in lib/materials.py, so that other models need no rebuild; component() adds them.
FINISHES = {
    "hood_purple": {"name": "Purple anodised hood", "baseColor": "#7B3FA0", "roughness": 0.38, "metalness": 0.35},
    "carbon_black": {"name": "Carbon laminate, satin", "baseColor": "#34363A", "roughness": 0.48, "metalness": 0.10},
    "wing_black": {"name": "Black wing paint", "baseColor": "#2B2D33", "roughness": 0.36, "metalness": 0.10},
    "trim_yellow": {"name": "Yellow edge trim", "baseColor": "#E3B31F", "roughness": 0.50, "metalness": 0.0},
    "nylon_black": {"name": "Black moulded nylon", "baseColor": "#3A3C40", "roughness": 0.60, "metalness": 0.0},
    "fitting_blue": {"name": "Blue push-in fitting", "baseColor": "#2F6FC4", "roughness": 0.45, "metalness": 0.05},
    "hose_amber": {"name": "Amber fuel hose", "baseColor": "#C98A2B", "roughness": 0.30, "metalness": 0.0},
    "hose_white": {"name": "White PTFE hose", "baseColor": "#E6E6E0", "roughness": 0.40, "metalness": 0.0},
    "cable_red": {"name": "Red cable", "baseColor": "#B8322A", "roughness": 0.55, "metalness": 0.0},
    "ceramic_ball": {"name": "Silicon nitride", "baseColor": "#55585C", "roughness": 0.15, "metalness": 0.10},
    "board_green": {"name": "Circuit board", "baseColor": "#2E7D4F", "roughness": 0.55, "metalness": 0.05},
    "chip_black": {"name": "Electronic parts", "baseColor": "#3B3D42", "roughness": 0.50, "metalness": 0.05},
    "glass_tank": {"name": "Glass-fibre tank", "baseColor": "#D9D3B4", "roughness": 0.50, "metalness": 0.0},
    "glass_plate": {"name": "Pale glass-fibre plate", "baseColor": "#DAD9CD", "roughness": 0.55, "metalness": 0.0},
    "webbing_black": {"name": "Black webbing", "baseColor": "#3B3C3F", "roughness": 0.85, "metalness": 0.0},
    "pack_cloth": {"name": "Parachute container cloth", "baseColor": "#36373B", "roughness": 0.90, "metalness": 0.0},
    "shield_steel": {"name": "Heat shield, stainless sheet", "baseColor": "#9C948A", "roughness": 0.32, "metalness": 0.55},
    "alu_tape": {"name": "Aluminium tape", "baseColor": "#C6C8CA", "roughness": 0.30, "metalness": 0.55},
    "rib_board": {"name": "Sandwich rib and spar board", "baseColor": "#B79B6B", "roughness": 0.70, "metalness": 0.0},
}


# --- assemblies ------------------------------------------------------------------------------------------------------

def component(label, spec, repeats=None, prefix=""):
    """One component from its part list [(sub-group or None, label, finish, ops)]."""
    materials = sys.modules["lib.materials"]            # the copy that assemble() uses: the server may have loaded it again
    materials.FINISHES.update(FINISHES)
    return rename(assemble(materials.recipes(spec), label, materials.groups(spec), finishes=materials.finishes(spec), repeats=repeats), prefix)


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
    """A copy of an assembly at another place, with `prefix` before its parts' names. The parts share the original's geometry, so
    files store it once."""
    def again(node, name):
        if node.children:
            return bd.Compound(children=[again(c, c.label) for c in node.children], label=name)
        c = copy(node)
        c.locate(location * node.location)
        c.label = name
        return c
    return rename(again(shape, label), prefix)


def sided(spec, side):
    """The part list of the pilot's right wing (side "right"), or its mirror image."""
    if side == "right":
        return [(g, f"{side}_{label}", f, ops) for g, label, f, ops in spec]
    return [(g, f"{side}_{label}", f, [("part", "Mirrored", mirrored, ops)]) for g, label, f, ops in spec]


def mirrored(ops):
    return build(ops).mirror(bd.Plane.XZ)


def wedge(a0, a1, x0=-10.0, x1=500.0, r=130.0):
    """The sector between two angles about the engine axis, for cutaways."""
    face = bd.Face(bd.Wire.make_polygon([(x0, 0, 0), (x1, 0, 0), (x1, r, 0), (x0, r, 0)], close=True))
    return bd.Rot(a0, 0, 0) * bd.revolve(face, bd.Axis.X, a1 - a0)


def cutaway(module, sector=(0.0, 90.0)):
    """(spec, repeats) of an engine component without one sector. Its WHOLE names the parts that stay uncut ("all" for every part)."""
    keep, spec, repeats = getattr(module, "WHOLE", ()), [], {}
    for group, label, finish, ops in module.SPEC:
        stays = keep == "all" or label in keep
        if label in module.REPEATS:
            places = module.REPEATS[label]
            angles = [places[1] + 360 / places[0] * i for i in range(places[0])] if isinstance(places, tuple) else places
            repeats[label] = angles if stays else [a for a in angles if not sector[0] - 4 < a % 360 < sector[1] + 4]
        elif not stays:
            ops = ops + [("cut_part", "CutawayWedge", wedge, *sector)]
        spec.append((group, label, finish, ops))
    return spec, repeats


# --- turned parts ----------------------------------------------------------------------------------------------------

def ring(name, x0, x1, r0, r1, c=0.4):
    return ("lathe", name, [(x0, r0), (x1, r0), (x1, r1), (x0, r1)], c, *AXIS, True)


def turned(name, points, c=0.0, origin=(0, 0, 0), axis=(1, 0, 0), rounded=False):
    return ("lathe", name, points, c, origin, axis, not rounded)


def outline(segs):
    """Closed wire in the XY plane from [("line", p, q) | ("arc", p, mid, q) | ("curve", p0, p1, ...)]."""
    edges = []
    for kind, *pts in segs:
        v = [bd.Vector(p[0], p[1], 0) for p in pts]
        edges.append(bd.Edge.make_line(*v) if kind == "line" else bd.Edge.make_three_point_arc(*v) if kind == "arc" else bd.Edge.make_spline(v))
    return bd.Wire(edges)


def spun(segs):
    """Solid of revolution about X of a closed profile given like outline()."""
    return bd.revolve(bd.Face(outline(segs)), bd.Axis.X)


def offset_line(points, t):
    """The (x, r) line moved by t to its left (outwards for a line that runs aft)."""
    out = []
    for i, (x, r) in enumerate(points):
        a, b = points[max(i - 1, 0)], points[min(i + 1, len(points) - 1)]
        n = hypot(b[0] - a[0], b[1] - a[1])
        out.append((x - (b[1] - a[1]) / n * t, r + (b[0] - a[0]) / n * t))
    return out


def sheet(points, t, smooth=True):
    """Turned sheet-metal wall between the (x, r) line and the same line moved by t."""
    other = offset_line(points, t)
    if smooth:
        return spun([("curve", *points), ("line", points[-1], other[-1]), ("curve", *other[::-1]), ("line", other[0], points[0])])
    loop = points + other[::-1]
    return spun([("line", p, q) for p, q in zip(loop, loop[1:] + loop[:1])])


# --- screws, holes, pipes --------------------------------------------------------------------------------------------

def button_head(d, h, socket):
    """Button-head screw standing on z = 0, `d` over the head, with a hexagon socket."""
    head = bd.revolve(bd.Face(bd.Wire([bd.Edge.make_line((0, 0, 0), (d / 2, 0, 0)), bd.Edge.make_line((d / 2, 0, 0), (d / 2, 0, 0.2 * h)),
                                       bd.Edge.make_three_point_arc((d / 2, 0, 0.2 * h), (0.38 * d, 0, 0.72 * h), (0.2 * d, 0, h)),
                                       bd.Edge.make_line((0.2 * d, 0, h), (0, 0, h)), bd.Edge.make_line((0, 0, h), (0, 0, 0))])), bd.Axis.Z)
    return head - bd.Pos(0, 0, 0.45 * h) * bd.extrude(bd.RegularPolygon(socket / 2, 6, major_radius=False), amount=h)


def radial_screw(x, r, d, h=None, socket=None):
    """Button head on +Y at radius r, seated 0.4 mm deep in a flat of its own size; REPEATS stands the row round the axis."""
    h = h or 0.45 * d
    return bd.Pos(x, r, 0) * bd.Rot(-90, 0, 0) * button_head(d, h, socket or 0.42 * d)


def aft_screws(x, r, angles, d, side=1):
    """Button heads on a face normal to X at station x, heads aft (side 1) or forward (-1)."""
    head = button_head(d, 0.5 * d, 0.42 * d)
    return [bd.Rot(a, 0, 0) * bd.Pos(x, r, 0) * bd.Rot(0, 90 * side, 0) * head for a in angles]


def drilled(make, args, rows):
    """A part with rows of radial holes [(x, r inside, r outside, diameter, n, first angle)]. Each row is checked: the kernel can
    drop tools of a many-tool cut without an error."""
    body = make(*args)
    for x, r0, r1, d, n, first in rows:
        tool = bd.Pos(x, (r0 + r1) / 2, 0) * bd.Cylinder(d / 2, r1 - r0, rotation=(90, 0, 0))
        one = body.volume - (body - bd.Rot(first, 0, 0) * tool).volume
        out = body - [bd.Rot(first + 360 / n * i, 0, 0) * tool for i in range(n)]
        if abs(body.volume - out.volume - n * one) > 0.05 * n * one:
            raise ValueError(f"hole row at x {x}: {body.volume - out.volume:.1f} mm3 removed, expected {n * one:.1f}")
        body = out
    return body


def around(n, first=0.0):
    return [first + 360 / n * i for i in range(n)]
