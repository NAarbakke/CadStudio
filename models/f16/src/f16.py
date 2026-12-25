# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""F-16C in flight: exterior display model, 15.06 m long, gear up, missiles on the wing tips.

Outside shapes only, plus what shows through the canopy, the intake and the nozzle. No structure or systems.
Coordinates: nose toward -X, +Z up, port side toward -Y, the engine axis at z = 0. Units mm; `s` is the distance aft of
the pitot tip. Body lines are in f16_lines.py.

Published (US Air Force fact sheet; geometry table of the F-16A/B flight manual as repeated in open literature):
  - length 49 ft 5 in, span 32 ft 8 in over the missiles, wing 300 sq ft / aspect ratio 3 / taper 0.2275 / 40 deg / 64A204
  - stabilators 5.58 m across, 40 deg, taper 0.39, 10 deg anhedral, biconvex 6 to 3.5 %
  - fin 54.75 sq ft, aspect ratio 1.294, taper 0.437, 47.5 deg, biconvex 5.3 to 3 %
  - ventral fins 8.03 sq ft each, 30 deg, taper 0.76, canted 15 deg
Read off the US Air Force three-view (public domain), 40 mm to its unit:
  https://commons.wikimedia.org/wiki/File:General_Dynamics_F-16_Fighting_Falcon_3-view_line_drawing.svg
  - body outlines, strakes, canopy, intake lip, dorsal fillet, hinge lines, nozzle, where everything sits
Assumed: cross-sections between the outlines (the drawing's front view gives only their envelope), the intake duct's bend,
nozzle flap count, cockpit furniture, pilot, panel lines, missiles (Sidewinder-sized, generic) and the grey paint split.
"""
import sys
from math import cos, pi, radians, sin, tan
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # models/, for the shared lib/
sys.path.insert(0, str(Path(__file__).resolve().parent))

import build123d as bd
from cad import glb, step, stl
import f16_lines as L
from f16_lines import LENGTH, U, YR
from lib.materials import colour
from lib.shapes import labelled

DARK, MID, LIGHT = "gunship_grey", "medium_grey", "ghost_grey"
GAP = 6.0                                        # half the slot round a control surface
SPAN = 9960.0                                    # 32 ft 8 in, over the missile fins

# control surfaces, as straight hinge lines (s at the wing root, s at the tip)
FLAP_HINGE = (L.wing_le(YR) + .17 * L.wing_chord(YR), L.wing_le(L.WING_SEMI) + .23 * L.WING_TIP)
FLAPERON_HINGE = (L.wing_le(YR) + .80 * L.wing_chord(YR), L.wing_le(L.WING_SEMI) + .78 * L.WING_TIP)
FLAPERON_IN, FLAPERON_OUT = 1040.0, 3460.0

STAB_ROOT_Y, STAB_TIP_Y, STAB_LE, STAB_CHORDS, ANHEDRAL = 1046.0, 2790.0, 12188.0, (2407.0, 939.0), 10.0
FIN_Z0, FIN_Z1, FIN_LE, FIN_CHORDS, FIN_SWEEP = 608.0, 3173.0, 11055.0, (2760.0, 1206.0), 47.5
FIN_TOP, RUDDER_Z0 = 3078.0, 1140.0              # the cap starts here; the fin-base fairing ends here
VENTRAL_LE, VENTRAL_CHORDS, VENTRAL_SPAN, VENTRAL_CANT, VENTRAL_Y = 10776.0, (1440.0, 1094.0), 593.0, 15.0, 476.0
NOZZLE = [(14030, 526), (14130, 515), (14260, 493), (14400, 462), (14530, 421), (14640, 376)]
FLAPS = 15


def X(s):
    return s - LENGTH / 2


def V(s, y, z):
    return bd.Vector(X(s), y, z)


def drawn(su, y):
    """Point of the side view, from the drawing's own units."""
    return su * U, (300 - y) * U


# ---------------------------------------------------------------------------------------------------- helpers ---
def spline(points):
    """Interpolating spline with evenly spaced parameters, so that the sections of a loft share their knots."""
    return bd.Edge.make_spline(points, parameters=[i / (len(points) - 1) for i in range(len(points))])


def line(a, b):
    return bd.Edge.make_line(a, b)


def polygon(points):
    return bd.Face(bd.Wire.make_polygon(points, close=True))


def solid(shape):
    """The largest solid of a boolean result, which can be a shape or a list of shapes."""
    found = [b for one in shape for b in one.solids()] if isinstance(shape, (list, tuple)) else shape.solids()
    return max(found, key=lambda b: b.volume)


def common(a, b):
    return solid(a.intersect(b))


def carve(shape, *tools):
    for tool in tools:
        shape = solid(shape.cut(tool))
    return shape


def mirrored(shape):
    return shape.mirror(bd.Plane.XZ)


def prism(points, y0, y1):
    """Side-view polygon [(s, z)] carried across from y0 to y1."""
    return bd.Solid.extrude(polygon([V(s, y0, z) for s, z in points]), bd.Vector(0, y1 - y0, 0))


def slab(points, z0, z1):
    """Plan-view polygon [(s, y)] carried up from z0 to z1."""
    return bd.Solid.extrude(polygon([V(s, y, z0) for s, y in points]), bd.Vector(0, 0, z1 - z0))


def turned(profile, angle=360.0, start=0.0, y=0.0, z=0.0):
    """Closed (s, r) polygon revolved about the line y, z parallel to X."""
    face = polygon([V(s, y, z + r) for s, r in profile])
    axis = bd.Axis((0, y, z), (1, 0, 0))
    body = bd.Solid.revolve(face, angle, axis)
    return body.rotate(axis, start) if start else body


def wall(profile, thick):
    """Closed polygon of a wall `thick` inside a (s, r) line."""
    return [*profile, *((s, r - thick) for s, r in profile[::-1])]


def blob(s, y, z, a, b, c):
    """Ellipsoid with half axes a, b, c, as a revolved half ellipse scaled across."""
    arch = spline([bd.Vector(-a * cos(pi * i / 16), 0, a * sin(pi * i / 16)) for i in range(17)])
    ball = bd.Solid.revolve(bd.Face(bd.Wire([arch, line(arch @ 1, arch @ 0)])), 360, bd.Axis.X)
    return solid(bd.scale(ball, by=(1, b / a, c / a))).moved(bd.Location(V(s, y, z)))


# -------------------------------------------------------------------------------------------------- body skins ---
def rows(a, b, step=260.0, extra=()):
    n = max(1, round((b - a) / step))
    return sorted({a + (b - a) * i / n for i in range(n + 1)} | {x for x in extra if a + 20 < x < b - 20})


def nose_part(a, b, step):
    """Loft of whole sections, for the part ahead of the strakes."""
    def ring(s):
        return bd.Wire([spline([V(s, y, z) for y, z in L.section(s, top)]) for top in (True, False)])
    return bd.Solid.make_loft([ring(s) for s in rows(a, b, step)])


def skin(a, b, top, step=260.0, extra=(), nacelle=None):
    """Upper or lower half of the body from a to b, closed by a flat floor at the height of its edges."""
    def ring(s):
        s = min(max(s, a + .01), b - .01)            # the sheet's edge steps at some of the joints
        points = [V(s, y, z) for y, z in L.section(s, top, nacelle)]
        mid = (L.edge(s)[1] + L.edge(s)[2]) / 2 + (.6 if top else -.6)       # upper and lower halves do not touch
        out = points[-1].Y
        right, left = V(s, out, mid), V(s, -out, mid)
        return bd.Wire([spline(points), line(points[-1], right), line(right, left), line(left, points[0])])
    return bd.Solid.make_loft([ring(s) for s in rows(a, b, step, extra)])


# ----------------------------------------------------------------------------------------------------- intake ---
def cowl_top(y):
    """Upper face of the intake: it follows the belly, a boundary-layer gap below it."""
    return -372 + 120 * (y / 720) ** 2


def cowl_ring(s, inset=0.0, n=17):
    """[(y, z)] of the intake's section, upper line then lower line, `inset` inside its outer face."""
    mid, half, tall = L.nacelle_mid(s), L.nacelle_w(s) - inset, L.nacelle_mid(s) - L.nacelle_bottom(s) - inset

    def low(y):
        return mid - L.lobe(y, half, tall, L.nacelle_n(s))
    a, b = 0.0, half
    for _ in range(50):
        m = (a + b) / 2
        a, b = (m, b) if low(m) < cowl_top(m) - inset else (a, m)
    ys = [-a * cos(pi * i / (2 * n - 2)) for i in range(2 * n - 1)]
    return [(y, cowl_top(y) - inset) for y in ys], [(y, low(y)) for y in ys]


def rings(sections):
    """Wires of [(s, upper points, lower points)]."""
    return [bd.Wire([spline([V(s, y, z) for y, z in side]) for side in pair]) for s, *pair in sections]


def tube_loft(sections):
    return bd.Solid.make_loft(rings(sections))


def sleeve(outer, inner):
    """Thin-walled tube between two sets of sections, sewn from its faces: cutting one loft from its near twin took 16 s."""
    outer, inner = rings(outer), rings(inner)
    sides = [f for w in (outer, inner) for f in bd.Solid.make_loft(w).faces() if f.geom_type != bd.GeomType.PLANE]
    ends = [bd.Face(a, [b]) for a, b in ((outer[0], inner[0]), (outer[-1], inner[-1]))]
    body = bd.Solid(bd.Shell([*sides, *ends]))
    body.fix()
    return body


def duct(grow=0.0, first=0.0):
    """Sections of the intake's inside, from s = `first`: the lip's flare, then a bend up to the round engine face."""
    out = [(s * U, *cowl_ring(s * U, inset - grow)) for s, inset in ((117, 20), (128, 20), (131, 34), (135, 52), (142, 64), (150, 70))]
    r, zc, last = 440.0 + grow, -190.0, out[-1]
    for s, w in ((158, .3), (168, .72), (178, .96), (184, 1.0)):
        pair = []
        for side, sign in ((1, 1), (2, -1)):
            pts, m = last[side], len(last[side]) - 1
            ball = [(-r * cos(pi * i / m), zc + sign * r * sin(pi * i / m)) for i in range(m + 1)]
            pair.append([(p[0] * (1 - w) + q[0] * w, p[1] * (1 - w) + q[1] * w) for p, q in zip(pts, ball)])
        out.append((s * U, *pair))
    return [ring for ring in out if ring[0] >= first]


# ---------------------------------------------------------------------------------------------- lifting surfaces ---
def wing_piece(y0, y1, front, back, top):
    """Upper or lower half of the wing between two stations and two chordwise lines s = f(y), split along the mean line."""
    def ring(y):
        le, c = L.wing_le(y), L.wing_chord(y)
        a, b = max((front(y) - le) / c, 0.0), min((back(y) - le) / c, 1.0)
        xs = [a + (b - a) * (i / 12) ** (2 if a == 0 else 1) for i in range(13)]
        pick = 0 if top else 1
        skin_ = [V(le + x * c, y, L.WING_Z + c * L.foil(x)[pick]) for x in xs]
        mean = [V(le + x * c, y, L.WING_Z + c * L.camber(x)) for x in xs]
        ends = [] if a == 0 else [line(mean[0], skin_[0])]
        return bd.Wire([spline(skin_), line(skin_[-1], mean[-1]), spline(mean[::-1]), *ends])
    return bd.Solid.make_loft([ring(y0), ring(y1)], True)


def straight(ends, shift=0.0):
    """Hinge line through (s at the root, s at the tip)."""
    return lambda y: ends[0] + (ends[1] - ends[0]) * (y - YR) / (L.WING_SEMI - YR) + shift


def arc_section(place, chord, ratio, a=0.0, b=1.0):
    """Wire of a biconvex section between chord fractions a and b; place(x, side) puts a point."""
    xs = [a + (b - a) * i / 10 for i in range(11)]
    half = [max(2 * ratio * x * (1 - x) * chord, 1.5) for x in xs]
    up = [place(x * chord, h) for x, h in zip(xs, half)]
    low = [place(x * chord, -h) for x, h in zip(xs, half)]
    return bd.Wire([spline(up), line(up[-1], low[-1]), spline(low[::-1]), line(low[0], up[0])])


def stabilator():
    fall = tan(radians(ANHEDRAL))

    def ring(y, chord, ratio):
        le, z = STAB_LE + (y - STAB_ROOT_Y) * L.TAN40, -10 - (y - STAB_ROOT_Y) * fall
        return arc_section(lambda x, h: V(le + x, y, z + h), chord, ratio)
    return bd.Solid.make_loft([ring(STAB_ROOT_Y, STAB_CHORDS[0], .06), ring(STAB_TIP_Y, STAB_CHORDS[1], .035)], True)


def fin_at(z):
    """(leading edge, chord, thickness ratio) of the fin."""
    t = (z - FIN_Z0) / (FIN_Z1 - FIN_Z0)
    return FIN_LE + (z - FIN_Z0) * tan(radians(FIN_SWEEP)), FIN_CHORDS[0] + (FIN_CHORDS[1] - FIN_CHORDS[0]) * t, .053 - .023 * t


def rudder_hinge(z):
    (s0, z0), (s1, z1) = drawn(328.8, 283), drawn(365.5, 225)
    return s0 + (s1 - s0) * (z - z0) / (z1 - z0)


def fin_piece(z0, z1, front, back):
    def ring(z):
        le, c, ratio = fin_at(z)
        a, b = max((front(z) - le) / c, 0.0), min((back(z) - le) / c, 1.0)
        return arc_section(lambda x, h: V(le + x, h, z), c, ratio, a, b)
    return bd.Solid.make_loft([ring(z0), ring(z1)], True)


def ventral():
    """Starboard ventral fin, carried 160 mm into the body before it is cut clear."""
    d = bd.Vector(0, sin(radians(VENTRAL_CANT)), -cos(radians(VENTRAL_CANT)))
    n = bd.Vector(0, cos(radians(VENTRAL_CANT)), sin(radians(VENTRAL_CANT)))
    root = bd.Vector(0, VENTRAL_Y, L.lower(VENTRAL_LE + 700, VENTRAL_Y))

    def ring(v):
        t = v / VENTRAL_SPAN
        le, c, h = VENTRAL_LE + v * tan(radians(32.5)), VENTRAL_CHORDS[0] + (VENTRAL_CHORDS[1] - VENTRAL_CHORDS[0]) * t, 24 - 10 * t
        at = root + d * v
        pts = [(0, 2), (.14 * c, h), (.80 * c, h), (c, 4), (c, -4), (.80 * c, -h), (.14 * c, -h), (0, -2)]
        return bd.Wire.make_polygon([bd.Vector(X(le + x), 0, 0) + at + n * w for x, w in pts], close=True)
    return bd.Solid.make_loft([ring(-160.0), ring(VENTRAL_SPAN)], True)


# ------------------------------------------------------------------------------------------------------ canopy ---
CANOPY_ROWS = [84.0, 85, 86.5, 89, 92.3, 96.3, 100.3, 105, 110, 116, 122, 128, 134, 140, 146, 152, 158, 163, 167.5]
GLASS_LINE = [(78, 289.4), (86, 288.6), (95, 287.8), (110, 286.4), (127.6, 284.3), (134, 282.9), (150, 280.0), (162, 277.7), (172, 275.8)]


def canopy(inset=0.0):
    """The canopy as a solid body, `inset` inside its outer face, its foot sunk into the deck."""
    rings = []
    for su in CANOPY_ROWS:
        s = su * U
        w, top = L.canopy_w(s) - inset, L.canopy_top(s) - inset
        foot = min(L.upper(s, w), top) - 90
        wide = foot + .42 * (top - foot)
        arch = [V(s, w * cos(pi * i / 20), wide + (top - wide) * sin(pi * i / 20) ** (2 / 2.25)) for i in range(21)]
        a, b = V(s, -.94 * w, foot), V(s, .94 * w, foot)
        rings.append(bd.Wire([spline(arch), line(arch[-1], a), line(a, b), line(b, arch[0])]))
    return bd.Solid.make_loft(rings)


def cockpit_well(inset, floor):
    """Opening in the deck, straight down to `floor`."""
    side = [(su * U, L.canopy_w(su * U) - 46 - inset) for su in (92, 96, 100, 105, 112, 120, 128, 133, 138)]
    side = [(side[0][0] + inset, side[0][1]), *side[1:-1], (side[-1][0] - inset, side[-1][1])]
    return slab([*side, *((s, -y) for s, y in side[::-1])], floor, 1400)


# ------------------------------------------------------------------------------------------------- panel lines ---
def ribbon(points, normals, width=9.0, lift=1.5, thick=1.6):
    """Flat strip laid along points of a surface: a panel line drawn on the skin."""
    rings = []
    for i, (p, n) in enumerate(zip(points, normals)):
        t = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
        n = (n - t * n.dot(t)).normalized()
        b = t.cross(n) * (width / 2)
        lo, hi = p + n * lift, p + n * (lift + thick)
        rings.append(bd.Wire.make_polygon([lo - b, lo + b, hi + b, hi - b], close=True))
    return bd.Solid.make_loft(rings, True)


def on_body(path, top, nacelle=None, step=70.0):
    """Panel line on the body through [(s, y)] corners."""
    f = L.upper if top else (lambda s, y: L.lower(s, y, nacelle))
    points, normals = [], []
    for (s0, y0), (s1, y1) in zip(path, path[1:]):
        n = max(2, round(((s1 - s0) ** 2 + (y1 - y0) ** 2) ** .5 / step))
        for i in range(n + (1 if (s1, y1) == path[-1] else 0)):
            s, y = s0 + (s1 - s0) * i / n, y0 + (y1 - y0) * i / n
            sign = 1 if top else -1
            points.append(V(s, y, f(s, y)))
            normals.append(bd.Vector((f(s - 2, y) - f(s + 2, y)) / 4, (f(s, y - 2) - f(s, y + 2)) / 4, 1) * sign)
    return ribbon(points, normals)


def on_wing(path, top):
    """Panel line on the starboard wing through [(chord fraction, y)] corners."""
    pick, sign, points = (0, 1, []) if top else (1, -1, [])
    for (x0, y0), (x1, y1) in zip(path, path[1:]):
        for i in range(9):
            x, y = x0 + (x1 - x0) * i / 8, y0 + (y1 - y0) * i / 8
            if not points or i:
                points.append(V(L.wing_le(y) + x * L.wing_chord(y), y, L.WING_Z + L.wing_chord(y) * L.foil(x)[pick]))
    return ribbon(points, [bd.Vector(0, 0, sign)] * len(points))


def loop(s0, s1, y0, y1):
    return [(s0, y0), (s1, y0), (s1, y1), (s0, y1), (s0, y0)]


# ------------------------------------------------------------------------------------------------------ missile ---
def missile(y, z):
    """Sidewinder-sized missile with its nose at s = 8560: {name: solids}."""
    s0, r, turn = 8560.0, 63.5, bd.Axis(V(0, y, z), (1, 0, 0))
    ogive = [(s0 + 40 + 260 * i / 6, 30 + (r - 30) * sin(pi / 2 * i / 6)) for i in range(7)]
    body = turned([(s0 + 40, 0), *ogive, (s0 + 2870, r), (s0 + 2870, 0)], y=y, z=z)
    dome = turned([(s0 + 30 * (1 - cos(pi / 2 * i / 6)) + 10, 30 * sin(pi / 2 * i / 6)) for i in range(7)] + [(s0 + 40, 0)], y=y, z=z)

    def fins(points):
        plate = prism([(s0 + s, z + q) for s, q in points], y - 4, y + 4)
        return [plate.rotate(turn, 45 + 90 * i) for i in range(4)]
    return {"body": [body], "seeker": [dome], "canards": fins([(420, r + .5), (620, 205), (690, 205), (690, r + .5)]),
            "fins": fins([(2380, r + .5), (2560, 303), (2850, 303), (2850, r + .5)])}


# ------------------------------------------------------------------------------------------------- parts list ---
def spec():
    parts, made = [], {}

    def add(group, name, finish, *solids, clear=()):
        """List a part, first cutting it clear of the named parts it runs into."""
        solids = [carve(b, *(made[c] for c in clear)) for b in solids] if clear else list(solids)
        made[name] = solids[0]
        parts.append((group, name, finish, solids))

    def both(group, name, finish, *solids, clear=()):
        """The same for a starboard part and its mirror image."""
        solids = [carve(b, *(made[c] for c in clear)) for b in solids] if clear else list(solids)
        add(group, f"starboard_{name}", finish, *solids)
        add(group, f"port_{name}", finish, *(mirrored(b) for b in solids))

    # ---- body
    seam = 2.0
    wing_front, tail_front = 187 * U, L.WING_END
    add("airframe", "pitot_probe", "satin_black", turned([(0, 0), (0, 5), (60, 9), (470, 10), (500, 17), (L.NOSE - 1, 40), (L.NOSE - 1, 0)], z=-160))
    add("airframe", "radome", "radome_grey", nose_part(L.NOSE, L.RADOME_END - seam, 150))
    add("airframe", "nose_section", MID, nose_part(L.RADOME_END + seam, L.STRAKE - .5, 190))
    front = [92.6 * U, 94.6 * U, 97 * U]
    floor = 0.0                                                                  # above the upper skin's own underside:
    well = cockpit_well(0, floor)                                                # a cut through both goes wrong in the kernel
    whole = {True: skin(L.STRAKE, wing_front - seam, True, 230, front), False: skin(L.STRAKE, L.COWL_END - seam, False, 230, front, False)}
    air = tube_loft(duct(4.0))                                                   # the duct and its lining
    add("airframe", "forward_upper_skin", DARK, carve(whole[True], well, air))
    add("airframe", "forward_lower_skin", LIGHT, whole[False])
    add("airframe", "centre_upper_skin", DARK, skin(wing_front + seam, tail_front - seam, True))
    add("airframe", "centre_lower_skin", LIGHT, carve(skin(L.COWL_END, tail_front - seam, False, 230), air))
    add("airframe", "aft_upper_skin", DARK, skin(tail_front, L.TAIL_END, True))
    add("airframe", "aft_lower_skin", LIGHT, skin(tail_front, L.TAIL_END, False))

    # ---- intake
    lip = [drawn(su, y) for su, y in ((112, 330), (112, 298), (121.7, 298), (121.7, 308.6), (123.8, 309.4), (126.2, 311.2), (127.6, 313.6),
                                      (128.2, 317), (128.7, 320.2), (129.8, 321.4), (132, 322.4), (132, 330))]
    cowl = tube_loft([(s * U, *cowl_ring(s * U)) for s in (118, 128, 138, 150)])
    cowl = carve(cowl, prism(lip, -900, 900), air)
    add("intake", "intake_cowl", MID, cowl)
    lining = common(sleeve(duct(3.0), duct(-3.0)), prism([(134 * U, -1500), (134 * U, 800), (190 * U, 800), (190 * U, -1500)], -1500, 1500))
    add("intake", "intake_duct", "paint_grey", lining)
    add("intake", "engine_face", "intake_shadow", turned([(183 * U, 0), (183 * U, 424), (184 * U - 1, 424), (184 * U - 1, 0)], z=-190))
    add("intake", "engine_spinner", "dark_steel", turned([(182 * U - 160, 0), (182 * U - 80, 60), (183 * U, 120), (183 * U, 0)], z=-190))
    add("intake", "boundary_layer_diverter", LIGHT, slab([(129 * U, 0), (L.COWL_END - 1, 640), (L.COWL_END - 1, -640)], -385, -150),
        clear=["forward_lower_skin", "intake_cowl"])

    # ---- cockpit
    tub = common(whole[True], carve(well, cockpit_well(8, floor + 8)))           # hollow first: cutting the inside out of a
    seat = V(4700, 0, 300)                                                       # piece of the skin silently does nothing
    assert not tub.is_inside(seat) and tub.is_inside(V(4700, 0, floor + 4)), "the cockpit tub is not a hollow box"
    assert not made["forward_upper_skin"].is_inside(seat), "the cockpit is not open"
    add("cockpit", "cockpit_tub", "cockpit_grey", tub)
    below = prism([*(drawn(*p) for p in GLASS_LINE), drawn(172, 312), drawn(78, 312)], -700, 700)
    above = prism([*(drawn(*p) for p in GLASS_LINE), drawn(172, 262), drawn(78, 262)], -700, 700)
    bow = prism([drawn(*p) for p in ((129.6, 291), (137.6, 270), (141.4, 270), (133.4, 291))], -700, 700)
    ahead = prism([drawn(*p) for p in ((129.6, 291), (137.6, 270), (70, 270), (70, 291))], -700, 700)
    behind = prism([drawn(*p) for p in ((133.4, 291), (141.4, 270), (180, 270), (180, 291))], -700, 700)
    shell = solid(canopy().cut(canopy(14)))
    deck = carve(skin(L.STRAKE, 180 * U, True, 230, front), well)                # the same surface, ended just aft of the
    shell = carve(shell, deck, made["nose_section"])                             # canopy: the whole skin does not cut its foot
    assert 5e7 < shell.volume < 6e7, "the canopy's foot is still in the deck"
    add("cockpit", "canopy_glass", "canopy_glass", common(common(shell, above), ahead))
    add("cockpit", "aft_canopy_glass", "canopy_glass", common(common(shell, above), behind))
    add("cockpit", "canopy_bow", DARK, common(shell, bow))
    rail = common(shell, below).cut(bow)
    add("cockpit", "canopy_frame", DARK, *(b for b in (rail.solids() if not isinstance(rail, list) else [q for r in rail for q in r.solids()]) if b.volume > 2e4))

    add("cockpit", "glareshield", "satin_black", bd.Solid.make_loft([
        bd.Wire.make_polygon([V(s, -w, z), V(s, w, z), V(s, w * .7, z + h), V(s, -w * .7, z + h)], close=True)
        for s, w, z, h in ((3900, 190, 478, 22), (4060, 270, 480, 70), (4250, 295, 480, 98))], True))
    add("cockpit", "instrument_panel", "cockpit_grey", prism([(4180, 60), (4180, 478), (4240, 478), (4240, 60)], -270, 270))
    add("cockpit", "displays", "display_glass", *(prism([(4241, a), (4241, a + 170), (4246, a + 170), (4246, a)], y - 78, y + 78)
                                                 for a in (290,) for y in (-160, 160)), prism([(4241, 250), (4241, 460), (4246, 460), (4246, 250)], -60, 60))
    add("cockpit", "head_up_display", "smoked_glass", prism([(4150, 582), (4245, 830), (4251, 830), (4156, 582)], -95, 95))
    lean = tan(radians(30))
    add("cockpit", "ejection_seat", "satin_black",
        prism([(4560, 66), (4980, 30), (4980 + 650 * lean, 680), (4980 + 650 * lean + 90, 640), (5030, 10), (4560, 10)], -210, 210),
        prism([(5180, 684), (5250, 850), (5400, 850), (5440, 700)], -110, 110))
    torso = [(5010 + v * lean, v, w, d) for v, w, d in ((10, 175, 120), (200, 190, 125), (380, 225, 125), (500, 215, 105), (570, 90, 70))]
    suit = bd.Solid.make_loft([bd.Wire([spline([V(s - d * 1.05 + d * cos(a), w * sin(a), v + 40) for a in (2 * pi * i / 16 for i in range(9))]),
                                        spline([V(s - d * 1.05 + d * cos(a), w * sin(a), v + 40) for a in (pi + 2 * pi * i / 16 for i in range(9))])])
                               for s, v, w, d in torso])
    add("cockpit", "pilot_torso", "paint_olive", suit, clear=["ejection_seat"])
    legs = [bd.Solid.make_cylinder(78, 560, bd.Plane(origin=V(4860, y, 95), z_dir=(-1, 0, .06))) for y in (-105, 105)]
    add("cockpit", "pilot_legs", "paint_olive", *(carve(b, suit, made["ejection_seat"]) for b in legs))
    helmet = blob(5120, 0, 800, 150, 125, 145)
    helmet = carve(helmet, suit, made["ejection_seat"], parts[-3][3][1])
    visor = common(blob(5117, 0, 803, 158, 133, 150), prism([(4930, 770), (4930, 900), (5085, 900), (5055, 760)], -200, 200))
    add("cockpit", "pilot_visor", "smoked_glass", carve(visor, helmet))
    add("cockpit", "pilot_helmet", "paint_grey", helmet)

    # ---- wings
    root, tip = YR + 1.5, L.WING_SEMI
    le, te = (lambda y: L.wing_le(y)), (lambda y: L.wing_le(y) + L.wing_chord(y))
    split = FLAPERON_OUT + GAP
    clip = prism([(L.WING_END + 8, -400), (L.WING_END + 8, 400), (12000, 400), (12000, -400)], 1000, 5000)
    for name, top, paint in (("upper", True, DARK), ("lower", False, LIGHT)):
        both("wing", f"flap_{name}", paint, wing_piece(root + GAP, tip - 4, le, straight(FLAP_HINGE, -GAP), top))
        both("wing", f"wing_{name}_skin", paint, wing_piece(root, split, straight(FLAP_HINGE, GAP), straight(FLAPERON_HINGE, -GAP), top),
             wing_piece(split + .2, tip, straight(FLAP_HINGE, GAP), te, top))
        both("wing", f"flaperon_{name}", paint, common(wing_piece(FLAPERON_IN, FLAPERON_OUT - GAP, straight(FLAPERON_HINGE, GAP), te, top), clip))
    z = L.WING_Z
    both("wing", "launcher", MID, prism([(8812, z - 12), (8900, z + 30), (9080, z + 46), (11300, z + 46), (11432, z + 30), (11432, z - 40),
                                         (9020, z - 48), (8880, z - 38)], tip + 1, tip + 104))
    y = SPAN / 2 - 303 * cos(pi / 4) - 3
    both("wing", "launcher_lugs", "dark_steel", *(prism([(s, z - 14), (s, z + 14), (s + 90, z + 14), (s + 90, z - 14)], tip + 104, y - 63.5) for s in (9500, 10750)))
    shot = missile(y, z)
    both("stores", "missile_body", "paint_grey", *shot["body"])
    both("stores", "missile_seeker", "smoked_glass", *shot["seeker"])
    both("stores", "missile_canards", "dark_steel", *shot["canards"])
    both("stores", "missile_fins", "paint_grey", *shot["fins"])

    # ---- tail
    body = ["centre_upper_skin", "aft_upper_skin"]
    add("tail", "fin", MID, fin_piece(FIN_Z0, FIN_TOP, lambda q: fin_at(q)[0], lambda q: rudder_hinge(q) - GAP), clear=["aft_upper_skin"])
    add("tail", "rudder", MID, fin_piece(RUDDER_Z0 + GAP, FIN_TOP - GAP, lambda q: rudder_hinge(q) + GAP, lambda q: sum(fin_at(q)[:2])))
    cap = []
    for s, w, z0, z1 in ((13850, 6, 3084, 3128), (13980, 32, 3083, 3168), (14300, 46, 3083, 3176), (14600, 58, 3060, 3178), (14850, 66, 3025, 3178), (15000, 60, 3030, 3172), (15059, 30, 3060, 3145)):
        m = (z0 + z1) / 2
        cap.append(bd.Wire([spline([V(s, w * cos(a), m + (z1 - z0) / 2 * sin(a)) for a in (k * pi / 8 + b for k in range(9))]) for b in (0, pi)]))
    add("tail", "fin_cap", LIGHT, bd.Solid.make_loft(cap), clear=["rudder", "fin"])
    dorsal = [(s, 14 + 58 * t, z, 10 + 34 * t) for t, (s, z) in ((k / 4, drawn(241.8 + 59.5 * k / 4, 283.4 - 14.6 * k / 4)) for k in range(5))]
    dorsal = bd.Solid.make_loft([bd.Wire.make_polygon([V(s, -b, 540), V(s, b, 540), V(s, t, z), V(s, -t, z)], close=True) for s, b, z, t in dorsal], True)
    add("tail", "dorsal_fillet", DARK, dorsal, clear=[*body, "fin"])
    # half width, bottom and top of the fairing: it grows out of the fin and leaves the body where the nozzle begins to taper
    base = [(11950, 34, 600, 820), (12250, 84, 600, 910), (12700, 96, 596, 1010), (13250, 100, 592, 1110), (13420, 100, 624, 1126),
            (13900, 97, 640, 1130), (14150, 84, 690, 1118), (14230, 50, 760, 1080)]
    base = [bd.Wire([spline([V(s, w * abs(cos(a)) ** .6 * (1 if cos(a) > 0 else -1), (z0 + z1) / 2 + (z1 - z0) / 2 * abs(sin(a)) ** .6 * (1 if sin(a) > 0 else -1))
                             for a in (k * pi / 10 + b for k in range(11))]) for b in (0, pi)]) for s, w, z0, z1 in base]
    add("tail", "fin_base_fairing", MID, bd.Solid.make_loft(base), clear=["aft_upper_skin", "fin"])
    both("tail", "stabilator", MID, stabilator())
    both("tail", "ventral_fin", LIGHT, ventral(), clear=["aft_lower_skin", "centre_lower_skin"])
    for name, k in (("upper", 1), ("lower", -1)):
        both("tail", f"speed_brake_{name}", DARK if k > 0 else LIGHT,
             prism([(L.TAIL_END + 12, 97 * k), (14470, 16 * k), (14470, 2 * k), (L.TAIL_END + 12, 2 * k)], 646, 1020))

    # ---- engine
    fairing = [(L.TAIL_END, 615), (13560, 604), (13740, 582), (13900, 554), (13984, 537)]
    add("engine", "engine_fairing", "dark_steel", turned(wall(fairing, 26)))
    add("engine", "nozzle_ring", "nozzle_alloy", turned(wall([(13988, 538), (14024, 531)], 34)))
    pitch = 360 / FLAPS
    add("engine", "nozzle_flaps", "nozzle_alloy", *(turned(wall(NOZZLE, 11), pitch - 2.4, pitch * i) for i in range(FLAPS)))
    add("engine", "nozzle_seals", "dark_steel", turned(wall([(s, r - 13) for s, r in NOZZLE[:-1]] + [(14618, 372)], 8)))
    add("engine", "nozzle_liner", "hot_alloy", turned(wall([(13420, 452), (13960, 450), (14210, 372), (14330, 322), (14480, 334), (14606, 352)], 10)))
    add("engine", "flame_holder", "dark_steel", *(turned([(13500, r), (13540, r + 22), (13540, r - 22)]) for r in (130, 260, 380)))
    add("engine", "turbine_shadow", "intake_shadow", turned([(L.TAIL_END + 1, 0), (L.TAIL_END + 1, 440), (13412, 440), (13412, 0)]))

    # ---- fittings
    add("details", "gun_fairing", DARK, carve(blob(146 * U, -606, 185, 470, 66, 90), whole[True]))
    add("details", "gun_muzzle", "satin_black", bd.Solid.make_cylinder(34, 260, bd.Plane(origin=V(135.6 * U, -628, 188), z_dir=(1, 0, 0))),
        clear=["gun_fairing"])
    add("details", "spine_scoop", DARK, blob(227 * U, 0, 690, 330, 130, 95), clear=["centre_upper_skin"])
    s, q = drawn(248.6, 281.5)
    add("details", "spine_antenna", "satin_black", prism([(s, q - 40), (s + 165, q + 245), (s + 260, q + 245), (s + 215, q - 40)], -7, 7), clear=["centre_upper_skin", "dorsal_fillet"])
    blades = [prism([(s, L.upper(s, y) - 30), (s + 24, L.upper(s, y) + 105), (s + 70, L.upper(s, y) + 105), (s + 95, L.upper(s, y) - 30)], y - 3, y + 3)
              for s, y in ((3080, -120), (3130, -42), (3130, 42), (3080, 120))]
    add("details", "identification_antennas", "satin_black", *blades, clear=["nose_section"])
    probe = turned([(1750, 0), (1950, 9), (2240, 13), (2240, 0)], y=L.tube_w(2080) + 24, z=L.chine(2080))
    both("details", "air_data_probe", "machined_steel", probe, clear=["radome"])
    add("details", "belly_antenna", "satin_black", prism([(7300, -840), (7390, -985), (7470, -985), (7500, -840)], -6, 6), clear=["centre_lower_skin"])
    s = 140 * U
    side = next(y / 2 for y in range(1500, 1000, -1) if L.under(s, y / 2) < -505)
    for name, sign, lens in (("port", -1, "lens_red"), ("starboard", 1, "lens_green")):
        add("details", f"{name}_intake_light", lens, blob(s, sign * (side + 20), -505, 95, 16, 24))      # rests on the cowl
        add("details", f"{name}_wing_light", lens, blob(9150, sign * (tip + 52), L.WING_Z + 44, 70, 20, 14), clear=[f"{name}_launcher"])
    add("details", "tail_light", "lens_white", blob(14238, 0, 920, 24, 26, 60), clear=["fin_base_fairing"])

    # ---- panel lines
    def across(s, a, top, nacelle=None):
        return on_body([(s, -a), (s, a)], top, nacelle, 45)

    def rim(s):                                                     # as far out as the skin is still clear of the wing
        return L.edge(s)[0] - 16
    upper = [across(s * U, rim(s * U), True) for s in (170, 212, 236)] + [across(s * U, rim(s * U), True) for s in (283, 306, 322)]
    for y in (-200, 200):
        upper += [on_body([(172 * U, y), (186 * U, y)], True), on_body([(188 * U, y), (L.WING_END - 30, y)], True), on_body([(L.WING_END + 30, y), (334 * U, y)], True)]
    for y in (-760, 760):
        upper += [on_body([(189 * U, y), (L.WING_END - 30, y)], True), on_body([(L.WING_END + 30, y), (334 * U, y)], True)]
    upper += [on_body(loop(191 * U, 201 * U, -120, 120), True)]                                              # refuelling door
    add("panel_lines", "upper_panel_lines", "seam_grey", *upper)
    lower = [on_body([(s * U, -L.nacelle_w(s * U) + 120), (s * U, L.nacelle_w(s * U) - 120)], False, True, 45) for s in (178, 215, 283, 318)]
    lower += [on_body(loop(154 * U, 175 * U, -260, 260), False, True), on_body([(154 * U, 0), (175 * U, 0)], False, True)]   # nose gear doors
    for y in (-1, 1):
        lower += [on_body(loop(219 * U, 251 * U, 40 * y, 470 * y), False, True)]                                             # main gear doors
    add("panel_lines", "lower_panel_lines", "seam_grey", *lower)
    for name, top in (("upper", True), ("lower", False)):
        marks = [on_wing([(.30, YR + 40), (.33, L.WING_SEMI - 20)], top), on_wing([(.62, YR + 40), (.60, L.WING_SEMI - 20)], top)]
        marks += [on_wing([(.22, y), (.77, y)], top) for y in (2150, 2900)] + [on_wing([(.26, 3940), (.95, 3940)], top)]
        both("panel_lines", f"wing_{name}_panel_lines", "seam_grey", *marks)
    return parts


@glb("../GLB/f16.glb", tolerance=1.5, angle=10)
@stl("../STL/f16.stl")
@step("../STEP/f16.step")
def f16():
    groups = {}
    for group, name, finish, solids in spec():
        part = solids[0] if len(solids) == 1 else bd.Compound(children=solids)
        groups.setdefault(group, []).append(labelled(part, name, colour(finish), finish))
    whole = bd.Compound(children=[bd.Compound(children=c, label=g) for g, c in groups.items()], label="F-16C")
    size = whole.bounding_box().size
    assert abs(size.X - LENGTH) < 5, f"length {size.X:.1f}, not {LENGTH}"
    assert abs(size.Y - SPAN) < 15, f"span {size.Y:.1f}, not {SPAN}"
    return whole


if __name__ == "__main__":
    f16()
