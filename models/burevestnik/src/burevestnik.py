# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""The red airframe in profile/promo_video.mp4 with its boosters: exterior display model, airframe 8 m long (given by the user).

Exterior shapes only; nothing inside is represented. It replaced an earlier model, 9.51 m long and
drawn from a paper's figures, which is in git at 3ce446b under this file name.
Coordinates: nose toward -X, +Z up, port side toward -Y. Units mm; `s` is the distance aft of the nose tip.

Measured in the video (profile/README.md has the method and the values), in body heights H and scaled to 8 m:
  - nose outline: tip 0.525 H below the top, top and belly curves (within about 0.02 H), bolted joint 2.0 H aft
  - flat, slightly crowned upper face meeting the sides in a crisp edge that softens into round shoulders by the joint
  - joint screws, the socket and stud either side of the joint, the open equipment bay with its primer frame (port),
    the screwed cover in the same place and the pale label above it (starboard), the small dark tip
  - H about 0.60 m and width about 0.84 m (+-10 %), wing half-span 2.1 to 2.5 m, thin wing level with the body's top
Assumed, because the tarp hides it: everything aft of s = 1.65 m except the wing's outer edge. Wing sweep (about
30 deg) and droop cannot be told apart in the one view of the wing; the values here also suit the in-flight clip.
The tail follows that clip (level top, rising belly, surfaces at the very end, one of them below) and the earlier model.
The intake, ailerons, wing fairing shape, rear joints and all fastener sizes are for appearance.

Boosters (asked for by the user). Outside shapes only: the cases are plain solids.
  - side pair: position, length and diameter read off the averaged in-flight clip, one pixel of which is 64 mm, so about
    +-60 mm; dark nose and pale case as seen there. Pylons, sleeves, raceways and nozzles are assumed.
  - launch booster behind the tail: not in the video. Its length follows the 12 m at launch and 9 m in flight that the press
    gives for the missile, scaled to this 8 m airframe; diameter, adapter and details are assumed. It falls away before
    the wings open, so `folded` is the launch arrangement; hide the group launch_booster to see the missile in flight.

Wing fold (asked for by the user; nothing of it shows in the video, all of it is assumed). Each wing turns about a pin
square to its own drooping plane, so it lies flat over the top of the body when it has swung back by FOLD degrees.
Gear sectors on the two root fittings mesh on the centreline, so the wings move together; one motor pinion drives the
port one. The sectors' end teeth meet stop blocks on the saddle at either end of the travel, where a lock pin drops into
each root fitting; rubber pads cushion the folded trailing edges.
States `flight` (as built) and `folded`, motion `fold_wings`, one control `wing_fold` in degrees. It is a working
arrangement, not a sized one: no load, motor or bearing has been calculated.
"""
import sys
from math import acos, atan, copysign, cos, degrees, hypot, pi, radians, sin, sqrt, tan
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # models/, for the shared lib/

import build123d as bd
from cad import glb, step, stl
from cad.build123d import configuration_sequence, gear_pair, mechanism_state, posed
from lib.materials import colour
from lib.shapes import labelled

LENGTH = 8000.0                        # given
H, W = 600.0, 840.0
TOP = H / 2
TIP_Z = TOP - .525 * H
JOINTS = (1200.0, 3300.0, 5550.0, 6900.0)   # the first is measured
TAPER, BODY_END = 5550.0, 7600.0
END_H, END_W = 330.0, 430.0
END_Z = TOP - END_H / 2                 # axis of the exhaust
BAY = (1370.0, 1610.0, TOP - .76 * H, TOP - .28 * H)  # s0, s1, z0, z1 of the frame and of the starboard cover
HALF_SPAN, WING_SWEEP, WING_DROOP = 2400.0, 31.0, 3.5
WING_ROOT_LE, WING_ROOT_CHORD, WING_TIP_CHORD = 3950.0, 460.0, 360.0   # chords at y = 150 and at the tip
WING_THICKNESS = .085

# Boosters: the side pair by the flight clip, the launch booster by the published lengths
SIDE_Y, SIDE_Z, SIDE_R = 465.0, -300.0, 130.0
SIDE = (1300.0, 1700.0, 5640.0, 5850.0)                            # nose tip, both ends of the case, nozzle exit
PYLONS = (2300.0, 4850.0)
LAUNCH_R, LAUNCH_END = 300.0, LENGTH * 12 / 9
ADAPTER = (BODY_END, BODY_END + 90, LENGTH)                        # collar round the exhaust, then a flare to LAUNCH_R
COLLAR_R = 163.0

# Wing fold. In a wing's own frame x is aft, y spanwise and w square to its plane, with the pivot at the origin.
MODULE, SECTOR_TEETH, PINION_TEETH, PRESSURE, BACKLASH = 6.0, 62, 14, radians(25), .3
SECTOR_R, PINION_R = MODULE * SECTOR_TEETH / 2, MODULE * PINION_TEETH / 2
GEAR_W = (-34.0, -23.0)                # the sectors lie under the wings
SLOT_W = (-37.0, 25.0)                 # the wings swing between the saddle and the lid
HUB_R, TE_OFFSET = 172.0, 170.0        # root disc; pivot to trailing edge, short of SECTOR_R so the folded wings clear
_D = radians(WING_DROOP)
PIVOT_Y = SECTOR_R * cos(_D) - sum(GEAR_W) / 2 * sin(_D)           # the pitch circles touch on the centreline
PIVOT_Z = TOP + 58 - (PIVOT_Y - 150) * tan(_D)
REACH = (HALF_SPAN - PIVOT_Y) / cos(_D)
LE_SLOPE = tan(radians(WING_SWEEP)) * cos(_D)
_TAPER = (WING_ROOT_CHORD - WING_TIP_CHORD) / (HALF_SPAN - 150) * cos(_D)
PIVOT_CHORD = WING_TIP_CHORD + _TAPER * REACH
TE_SWEEP = atan(LE_SLOPE - _TAPER)
FOLD = 90 - degrees(TE_SWEEP)          # turns the trailing edge parallel to the body
PIVOT_LE = PIVOT_CHORD - TE_OFFSET / cos(TE_SWEEP)                 # leading edge ahead of the pivot
PIVOT_S = WING_ROOT_LE + (PIVOT_Y - 150) * tan(radians(WING_SWEEP)) + PIVOT_LE
PINION_AT = 8 * 2 * pi / SECTOR_TEETH  # from the inboard direction toward the nose: 8 teeth, so it meets a tooth
LOCK_R, LOCK_AT, LOCK_LIFT = 125.0, radians(45), 40.0              # from the inboard direction toward the tail
LID = (PIVOT_S - 285, PIVOT_S + 390)


def X(s):
    return s - LENGTH / 2


def smooth(t):
    u = max(0.0, min(1.0, t))
    return u * u * (3 - 2 * u)


def ramp(s, length, p, q):
    """0 at the tip to 1 at `length`: the family of curves fitted to the nose outlines."""
    return (1 - (1 - min(s / length, 1.0)) ** p) ** q


# ----------------------------------------------------------------------------------- fuselage sections ---
def section(s):
    """(half width, top z, widest z, bottom z, upper exponent, lower exponent) of the body at s."""
    u = s / H
    half = W / 2 * ramp(u, 1.3, 2.0, .72)
    top = TIP_Z + .525 * H * ramp(u, 1.8, 1.8, .75)
    bottom = TIP_Z - .475 * H * ramp(u, 1.5, 2.0, .72)
    k = smooth((u - .85) / 1.1)                      # crisp edge ahead, round shoulder at the joint
    drop = min(.45 * (top - TIP_Z) + 2, H * (.010 + .022 * min(u, 1) + .150 * k))
    upper, lower = 2.0 + 1.4 * k, 1.75 + 1.35 * smooth(u / 1.6)
    if s > TAPER:                                    # the belly rises, the top stays level
        t = smooth((s - TAPER) / (BODY_END - TAPER))
        half, bottom = half - (W - END_W) / 2 * t, bottom + (H - END_H) * t
        lower -= .7 * t
    return half, top, top - drop, bottom, upper, lower


def ring(s, grow=0.0, x=None):
    """Closed section wire at s: an upper and a lower spline that meet at the widest points."""
    half, top, mid, bottom, eu, el = section(s)
    half, up, down, n = half + grow, top - mid + grow, mid - bottom + grow, 20
    x = X(s) if x is None else x

    def arc(e, height):
        pts = []
        for i in range(n + 1):
            t = pi * i / n
            c, q = cos(t), max(sin(t), 0.0)
            pts.append(bd.Vector(x, copysign(half * abs(c) ** (2 / e), c) if 0 < i < n else copysign(half, c),
                                 mid + (height * q ** (2 / e) if 0 < i < n else 0.0)))
        return pts

    # no end tangents: forcing them vertical makes the flat upper face bulge by tens of mm
    return bd.Wire([bd.Edge.make_spline(arc(eu, up)), bd.Edge.make_spline(arc(el, -down)[::-1])])


def shell(a, b, steps=1, grow=0.0, crowd=1.0):
    stations = [a + (b - a) * (i / steps) ** crowd for i in range(steps + 1)]
    return bd.Solid.make_loft([ring(s, grow) for s in stations], steps == 1)


def outward(s, y, z):
    """Unit normal of the skin at a point on it, from the section formula, taper along the body included."""
    def level(s, y, z):
        half, top, mid, bottom, eu, el = section(s)
        e, h = (eu, top - mid) if z > mid else (el, mid - bottom)
        return (abs(y / half) ** e + abs((z - mid) / h) ** e) ** (1 / e)
    return bd.Vector(level(s + 1, y, z) - level(s - 1, y, z), level(s, y + 1, z) - level(s, y - 1, z),
                     level(s, y, z + 1) - level(s, y, z - 1)).normalized()


def on_side(s, z, side):
    """Point of the skin at height z on one side (-1 port, +1 starboard) and its outward normal."""
    half, top, mid, bottom, eu, el = section(s)
    e, h = (eu, top - mid) if z > mid else (el, mid - bottom)
    d = min(abs(z - mid) / h, 1.0)
    y = half * (1 - d ** e) ** (1 / e)
    return bd.Vector(X(s), side * y, z), outward(s, side * y, z)


def around(s, count):
    """`count` points spaced evenly round the section at s, with their normals."""
    half, top, mid, bottom, eu, el = section(s)
    pts = []
    for i in range(1440):
        t = 2 * pi * i / 1440
        e, h = (eu, top - mid) if t < pi else (el, mid - bottom)
        pts.append((copysign(half * abs(cos(t)) ** (2 / e), cos(t)), mid + copysign(h * abs(sin(t)) ** (2 / e), sin(t))))
    legs = [hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(pts, pts[1:] + pts[:1])]
    step, travelled, out = sum(legs) / count, 0.0, []
    for i, leg in enumerate(legs):
        while len(out) < count and travelled + leg >= step * (len(out) + .5):
            out.append((bd.Vector(X(s), *pts[i]), outward(s, *pts[i])))
        travelled += leg
    return out


def stud(point, normal, radius, proud, deep=0.0):
    """Round head standing on the skin's tangent plane: the skin is convex there, so the two only touch."""
    return bd.Solid.make_cylinder(radius, deep + proud, bd.Plane(origin=point - normal * deep, z_dir=normal))


def block(s0, s1, y0, y1, z0, z1):
    return bd.Solid.make_box(s1 - s0, abs(y1 - y0), z1 - z0, bd.Plane(origin=(X(s0), min(y0, y1), z0)))


def solid(shape):
    """The largest solid of a boolean result, which can be a shape or a list of shapes."""
    found = [b for one in shape for b in one.solids()] if isinstance(shape, (list, tuple)) else shape.solids()
    return max(found, key=lambda b: b.volume)


def common(a, b):
    return solid(a.intersect(b))


def carve(shape, *tools):
    """Cut one tool at a time: a single cut with many tools returned wrong solids on the wings, without an error."""
    for tool in tools:
        shape = solid(shape.cut(tool))
    return shape


# ------------------------------------------------------------------------------------ lifting surfaces ---
def foil(le, chord, thickness, up):
    """Symmetric aerofoil wire: leading edge at `le`, chord along +X, thickness along the unit vector `up`."""
    def half(sign):
        pts = []
        for k in range(11):
            x = (1 - cos(pi * k / 10)) / 2
            y = 5 * thickness * (.2969 * sqrt(x) - .126 * x - .3516 * x * x + .2843 * x ** 3 - .1015 * x ** 4)
            pts.append(le + bd.Vector(x * chord, 0, 0) + up * (sign * chord * y))
        return pts
    upper, lower = half(1), half(-1)
    return bd.Wire([bd.Edge.make_spline(upper), bd.Edge.make_line(upper[-1], lower[-1]), bd.Edge.make_spline(lower[::-1])])


def surface(root, tip, root_chord, tip_chord, thickness):
    """Tapered surface with a short, thinner end that rounds off its tip."""
    root, tip = bd.Vector(*root), bd.Vector(*tip)
    along = tip - root
    up = bd.Vector(0, -along.Z, along.Y).normalized()
    end = root + along * (1 - 18 / along.length)
    return bd.Solid.make_loft([foil(root, root_chord, thickness, up), foil(end, tip_chord, thickness, up),
                               foil(tip + bd.Vector(.07 * tip_chord, 0, 0), .86 * tip_chord, .45 * thickness, up)], True)


def frame(side):
    """Placement of a wing's own frame."""
    return bd.Location((X(PIVOT_S), side * PIVOT_Y, PIVOT_Z), (-side * WING_DROOP, 0, 0))


def polar(side, r, angle, w=0.0):
    """Point of a wing's frame; the angle runs from the inboard direction toward the tail."""
    return bd.Vector(r * sin(angle), -side * r * cos(angle), w)


def disc(r, w0, w1, at=(0, 0)):
    return bd.Solid.make_cylinder(r, w1 - w0, bd.Plane((at[0], at[1], w0)))


def plate(points, w0, w1):
    """Flat plate from (x, y) corners."""
    return bd.Solid.extrude(bd.Face(bd.Wire.make_polygon([(x, y, w0) for x, y in points], close=True)), bd.Vector(0, 0, w1 - w0))


def chord_at(v):
    """(leading edge x, chord) at spanwise distance v from the pivot."""
    return LE_SLOPE * v - PIVOT_LE, PIVOT_CHORD - _TAPER * v


def tooth(teeth, q):
    """Half the angle a tooth takes up at radius q."""
    r = MODULE * teeth / 2
    a = acos(min(r * cos(PRESSURE) / q, 1.0))
    return (pi * MODULE / 2 - BACKLASH) / 2 / r + (tan(PRESSURE) - PRESSURE) - (tan(a) - a)


def sector_teeth(side):
    """Tooth angles of a root fitting: a tooth on one side faces a gap on the other."""
    return [(i + (.5 if side > 0 else 0)) * 2 * pi / SECTOR_TEETH for i in range(-10, 13)]


def stop_blocks(side):
    """Blocks on the saddle, in the wing's frame, that the sector's end teeth meet: wing open, wing folded."""
    low, high = SECTOR_R - 1.25 * MODULE + 1, SECTOR_R + MODULE
    teeth, edge = sector_teeth(side), tooth(SECTOR_TEETH, SECTOR_R - 1.25 * MODULE) + .25 / SECTOR_R
    blocks = []
    for face, turn in ((teeth[-1] + edge, 1), (teeth[0] - radians(FOLD) - edge, -1)):
        around = [face + turn * radians(8) * i / 4 for i in range(5)]
        corners = [polar(side, low, t) for t in around] + [polar(side, high, t) for t in around[::-1]]
        blocks.append(plate([(p.X, p.Y) for p in corners], SLOT_W[0], GEAR_W[1] - .5))
    return blocks


def gear(teeth, angles, point, w0, w1, plain=None):
    """Involute gear plate with teeth at `angles`; `plain` closes a sector with an arc of that radius."""
    r = MODULE * teeth / 2
    base, root, tip = r * cos(PRESSURE), r - 1.25 * MODULE, r + .9 * MODULE

    def half(q):
        return tooth(teeth, q)

    def arc(q, t0, t1):
        return bd.Edge.make_three_point_arc(point(q, t0), point(q, (t0 + t1) / 2), point(q, t1))

    low = max(root, base)
    rise = [low + (tip - low) * i / 4 for i in range(5)]
    edges, foot = [], half(low)
    for i, t in enumerate(angles):
        flank = [bd.Edge.make_spline([point(q, t + k * half(q)) for q in rise[::k * -1]]) for k in (-1, 1)]
        web = [bd.Edge.make_line(point(root, t + k * foot), point(low, t + k * foot)) for k in (-1, 1)] if low > root else [None, None]
        edges += [web[0], flank[0], arc(tip, t - half(tip), t + half(tip)), flank[1], web[1]]
        if i + 1 < len(angles):
            edges.append(arc(root, t + foot, angles[i + 1] - foot))
    a, b = angles[-1] + foot, angles[0] + 2 * pi - foot
    if plain:
        edges += [bd.Edge.make_line(point(root, a), point(plain, a)), arc(plain, a, b), bd.Edge.make_line(point(plain, b), point(root, b))]
    else:
        edges.append(arc(root, a, b))
    face = bd.Face(bd.Wire([e for e in edges if e]))
    return bd.Solid.extrude(face, bd.Vector(0, 0, w1 - w0))


def wings():
    """Parts of each wing that turn together, in its own frame, open: {side: {name: solids}}. Port is the mirror of starboard but for its teeth."""
    side = 1
    le, chord = chord_at(REACH)
    whole = surface((-PIVOT_LE, 0, 0), (le, side * REACH, 0), PIVOT_CHORD, WING_TIP_CHORD, WING_THICKNESS)
    joint = 110.0                                                 # just outside the fairing
    inner = bd.Solid.make_box(1200, joint, 200, bd.Plane((-600, min(0, side * joint), -100)))

    def zone(gap):
        rows = []
        for t in (.56, .93):
            x, c = chord_at(REACH * t)
            y = side * (REACH * t + (gap if t < .7 else -gap))
            rows.append(((x + .74 * c + gap, y), (x + c + 60, y)))
        (a, b), (d, c) = rows
        return plate((a, b, c, d), -200, 200)

    def tongue(gap):                                              # spar stub of the root fitting inside the panel
        return plate([(x + dx, side * v) for v, x, dx in ((100, 0, -45 - gap), (420 + gap, 186, -30 - gap), (420 + gap, 186, 30 + gap), (100, 0, 45 + gap))],
                     -9 - gap, 9 + gap)

    bolts = []
    for v in (215, 300, 385):
        for dx in (-19, 19):
            x = .58 * (v - 100) + dx
            le, c = chord_at(v)
            u = (x - le) / c
            t = 5 * WING_THICKNESS * c * (.2969 * sqrt(u) - .126 * u - .3516 * u * u + .2843 * u ** 3 - .1015 * u ** 4) + 1.2
            bolts.append(disc(7, -t, t, (x, side * v)))
    panel = carve(whole, inner, disc(HUB_R + .4, -60, 60), tongue(.3), zone(0), *bolts)
    root = common(whole, inner)
    for piece in (disc(HUB_R, GEAR_W[1], 22), tongue(0)):
        root = solid(root.fuse(piece))
    holes = [polar(side, LOCK_R, LOCK_AT + radians(f)) for f in (0, FOLD)]
    root = carve(root, disc(32, -60, 60), *(disc(13.3, -16, 60, (p.X, p.Y)) for p in holes), *bolts)
    bushing = disc(32, GEAR_W[0], 22).cut(disc(26.1, -60, 60))
    same = {"wing": [panel], "aileron": [common(whole, zone(4.0))], "root_fitting": [root], "root_bushing": [bushing], "root_bolts": bolts}
    both = {1: same, -1: {k: [b.mirror(bd.Plane.XZ) for b in v] for k, v in same.items()}}
    for side, parts in both.items():
        sector = gear(SECTOR_TEETH, sector_teeth(side), lambda r, t: polar(side, r, t, GEAR_W[0]), *GEAR_W, plain=HUB_R + 3)
        parts["root_fitting"] = [solid(parts["root_fitting"][0].fuse(carve(sector, disc(32, -60, 60))))]
    return both


def fairing():
    """(front, lid) of the low hump over the wing roots, before anything is cut from it."""
    rings = []
    for s, w, shoulder, h in ((3560, 50, 2, 5), (3690, 200, 32, 66), (3850, 270, 70, 110), (LID[0] + 20, 290, 86, 124), (PIVOT_S, 290, 86, 124),
                              (PIVOT_S + 220, 284, 86, 121), (LID[1], 240, 84, 104)):
        arch = [bd.Vector(X(s), w * cos(pi * k / 12) if 0 < k < 12 else copysign(w, 6 - k),
                          TOP + shoulder + (h - shoulder) * (sin(pi * k / 12) if 0 < k < 12 else 0)) for k in range(13)]
        a, b = bd.Vector(X(s), -w, TOP - 14), bd.Vector(X(s), w, TOP - 14)
        rings.append(bd.Wire([bd.Edge.make_spline(arch), bd.Edge.make_line(arch[-1], a), bd.Edge.make_line(a, b), bd.Edge.make_line(b, arch[0])]))
    hump = bd.Solid.make_loft(rings)
    return common(hump, block(3500, LID[0], -W, W, 0, 800)), common(hump, block(LID[0], LID[1] + 50, -W, W, 0, 800))


def saddle():
    """Plate on the body under the wing roots, its two upper faces parallel to the wings."""
    def level(y):
        return PIVOT_Z + SLOT_W[0] / cos(_D) - (y - PIVOT_Y) * tan(_D)
    w = 286.0
    face = bd.Face(bd.Wire.make_polygon([(X(LID[0]), y, z) for y, z in (
        (-w, TOP - 20), (-w, level(w) - 5), (5 - w, level(w - 5)), (0, level(0)), (w - 5, level(w - 5)), (w, level(w) - 5), (w, TOP - 20))], close=True))
    return bd.Solid.extrude(face, bd.Vector(LID[1] + 12 - LID[0], 0, 0))


def slots(side):
    """Room the turning parts need between saddle and lid, in the wing's frame."""
    low, high = SLOT_W
    r = PIVOT_LE + 5                                              # path of the leading edge's root corner
    ahead = [(-sqrt(r * r - v * v), side * v) for v in (-5, 20, 45, 70, 95, 120, 145)]
    inboard = (PIVOT_Y - 10.5) / cos(_D)                          # leaves the lid's centre rib
    return [disc(HUB_R + 4, low, high), plate([*ahead, (10, side * 145), (10, side * -5)], low, high),
            plate([(0, side * -inboard), (600, side * -inboard), (600, side * 145), (0, side * 145)], low, high),
            disc(SECTOR_R + .9 * MODULE + 4, low, GEAR_W[1] + 2.5)]


# ------------------------------------------------------------------------------------------------ intake ---
def scoop(rows, ruled=True):
    """Loft of U-shaped sections (s, half width, bottom z) with straight walls up to z = `lid`."""
    rings = []
    for s, w, z, lid in rows:
        knee = z + min(110.0, .75 * (lid - z))
        u = [bd.Vector(X(s), copysign(w * abs(cos(t)) ** .55, cos(t)) if 0 < i < 12 else copysign(w, cos(t)),
                       knee - (knee - z) * (sin(t) ** .55 if 0 < i < 12 else 0)) for i, t in enumerate(pi * i / 12 for i in range(13))]
        a, b = bd.Vector(X(s), -w, lid), bd.Vector(X(s), w, lid)
        rings.append(bd.Wire([bd.Edge.make_spline(u), bd.Edge.make_line(u[-1], a), bd.Edge.make_line(a, b), bd.Edge.make_line(b, u[0])]))
    return bd.Solid.make_loft(rings, ruled)


def turned(profile, z, s0=0.0, curve=1):
    """Solid of revolution about the line y = 0, z: (s, radius) pairs, the first `curve` of them on one spline."""
    pts = [bd.Vector(X(s0 + s), 0, z + r) for s, r in profile]
    pts += [bd.Vector(pts[-1].X, 0, z), bd.Vector(pts[0].X, 0, z)]
    keep = [p for i, p in enumerate(pts) if i == 0 or (p - pts[i - 1]).length > 1e-6]
    edges = [bd.Edge.make_line(p, q) for p, q in zip(keep[curve - 1:], keep[curve:] + keep[:1])]
    if curve > 1:
        edges.insert(0, bd.Edge.make_spline(keep[:curve]))
    return bd.Solid.revolve(bd.Face(bd.Wire(edges)), 360, bd.Axis((0, 0, z), (1, 0, 0)))


# ---------------------------------------------------------------------------------------------- boosters ---
def nozzle(s, end, z, throat, exit_):
    """(bell, dark disc deep in it): outside shape and mouth only."""
    bell = turned([(s, throat + 22), (s + 20, throat + 16), (end - 8, exit_ - 2), (end, exit_)], z)
    return bell.cut(turned([(s + 30, throat), (end + 1, exit_ - 7)], z)), turned([(s + 30, throat - .5), (s + 36, throat - .5)], z)


def studs_round(s, r, count, y=0.0, z=0.0, size=6.0):
    spots = [bd.Vector(0, cos(2 * pi * (i + .5) / count), sin(2 * pi * (i + .5) / count)) for i in range(count)]
    return [stud(bd.Vector(X(s), y, z) + n * r, n, size, 3) for n in spots]


def side_booster():
    """{name: (finish, solids)} of the starboard side booster and what holds it."""
    tip, front, end, exit_ = SIDE
    centre, across = bd.Vector(0, SIDE_Y, SIDE_Z), bd.Location((0, SIDE_Y, 0))

    def round_(profile, curve=1):
        return turned(profile, SIDE_Z, curve=curve).moved(across)
    steps = [(i / 10) ** 1.6 for i in range(11)]
    nose = [(tip + (front - 4 - tip) * t, max(SIDE_R * (1 - (1 - t) ** 2) ** .62, 3)) for t in steps]
    case = round_([(front, SIDE_R - 4), (front + 4, SIDE_R), (end - 4, SIDE_R), (end, SIDE_R - 4)])
    bell, bore = nozzle(end + 95, exit_, SIDE_Z, 48, 100)
    out = {"nose": ("gloss_red", [round_(nose + [(front, SIDE_R - 4)], len(nose))]), "case": ("booster_grey", [case]),
           "aft_closure": ("dark_steel", [round_([(end, SIDE_R - 4), (end + 4, SIDE_R), (end + 85, SIDE_R), (end + 95, SIDE_R - 10)])]),
           "nozzle": ("dark_steel", [solid(bell).moved(across)]), "nozzle_bore": ("intake_shadow", [bore.moved(across)])}
    pylons, sleeves, feet, screws = [], [], [], studs_round(front + 30, SIDE_R, 12, SIDE_Y, SIDE_Z) + studs_round(end - 30, SIDE_R, 12, SIDE_Y, SIDE_Z)
    for s in PYLONS:                                              # both on the straight part of the body
        skin = min((p for p, _ in around(s, 360)), key=lambda p: (p - centre - bd.Vector(p.X, 0, 0)).length)
        reach = centre + bd.Vector(skin.X, 0, 0) - skin
        n = reach.normalized()
        up = bd.Vector(0, -n.Z, n.Y)
        sleeve = round_([(s - 145, SIDE_R + 2), (s - 143, SIDE_R + 4), (s + 143, SIDE_R + 4), (s + 145, SIDE_R + 2)])
        sleeves.append(solid(sleeve.cut(case)))
        outline = [skin + bd.Vector(u, 0, 0) + up * t + n * 12 for u, t in (
            (-160, -30), (-145, -45), (145, -45), (160, -30), (160, 30), (145, 45), (-145, 45), (-160, 30))]
        feet.append(bd.Solid.extrude(bd.Face(bd.Wire.make_polygon(outline, close=True)), n * -40))
        lead = bd.Vector(-130, 0, 0)
        pylons.append(solid(bd.Solid.make_loft([foil(skin + lead + n * 12, 260, .2, up), foil(skin + lead + n * (reach.length - SIDE_R + 30), 260, .2, up)], True)
                            .cut(round_([(s - 200, SIDE_R + 4), (s + 200, SIDE_R + 4)]))))
        screws += [stud(skin + bd.Vector(u, 0, 0) + up * t + n * 12, n, 6, 4) for u in (-120, 0, 120) for t in (-35, 35)]
    out.update(sleeves=("dark_steel", sleeves), pylons=("booster_grey", pylons), feet=("booster_grey", feet), screws=("fastener", screws))
    race = bd.Solid.make_box(end - front - 160, 34, 22, bd.Plane(origin=bd.Vector(X(front + 80), 0, 0) + centre + n * (SIDE_R - 8) - up * 17, x_dir=(1, 0, 0), z_dir=n))
    out["raceway"] = ("booster_grey", [carve(race, case, *sleeves)])
    return out


def launch_booster():
    """{name: (finish, solids)} of the booster behind the tail."""
    collar, flare, front = ADAPTER
    joint, skirt, end = front + 260, LAUNCH_END - 400, LAUNCH_END - 220

    def cone(wall):
        rings = []
        for i in range(7):
            t = smooth(i / 6)
            rings.append(bd.Wire.make_circle(COLLAR_R + (LAUNCH_R - COLLAR_R) * t - wall,
                                             bd.Plane((X(flare + (front - flare) * i / 6), 0, END_Z * (1 - t)), z_dir=(1, 0, 0))))
        return bd.Solid.make_loft(rings)
    ring = turned([(collar, COLLAR_R), (flare, COLLAR_R)], END_Z).cut(turned([(collar - 1, COLLAR_R - 10), (flare + 1, COLLAR_R - 10)], END_Z))
    case = turned([(front, LAUNCH_R - 5), (front + 5, LAUNCH_R), (skirt - 5, LAUNCH_R), (skirt, LAUNCH_R - 5)], 0)

    def hoop(a, b, proud):
        return solid(turned([(a, LAUNCH_R + proud - 3), (a + 3, LAUNCH_R + proud), (b - 3, LAUNCH_R + proud), (b, LAUNCH_R + proud - 3)], 0)
                     .cut(turned([(a - 1, LAUNCH_R), (b + 1, LAUNCH_R)], 0)))
    hoops = [hoop(joint, joint + 50, 6), hoop(skirt - 190, skirt - 140, 6)]
    bell, bore = nozzle(end, LAUNCH_END, 0, 105, 215)
    races = []
    for side in (-1, 1):
        n = bd.Vector(0, side * cos(radians(35)), sin(radians(35)))
        races.append(carve(bd.Solid.make_box(skirt - joint - 380, 60, 34, bd.Plane(origin=bd.Vector(X(joint + 120), 0, 0) + n * (LAUNCH_R - 12) - bd.Vector(1, 0, 0).cross(n) * -30,
                                                                                 x_dir=(1, 0, 0), z_dir=n)), case))
    return {
        "adapter_collar": ("dark_steel", [solid(ring)]), "adapter": ("booster_grey", [solid(cone(0).cut(cone(10)))]),
        "collar_screws": ("fastener", studs_round(collar + 45, COLLAR_R, 16, 0, END_Z)),
        "release_band": ("machined_steel", [hoop(front - 6, front + 34, 9)]),
        "case": ("booster_grey", [case]), "joint_hoops": ("dark_steel", hoops),
        "hoop_screws": ("fastener", [b for s in (joint + 25, skirt - 165) for b in studs_round(s, LAUNCH_R + 6, 30)]),
        "raceways": ("booster_grey", races),
        "aft_skirt": ("dark_steel", [turned([(skirt, LAUNCH_R - 5), (skirt + 5, LAUNCH_R), (end - 8, LAUNCH_R), (end, LAUNCH_R - 8)], 0)]),
        "nozzle": ("dark_steel", [solid(bell)]), "nozzle_bore": ("intake_shadow", [bore])}


def spec():
    parts, made = [], {}

    def add(group, name, finish, *solids, clear=()):
        """List a part, first cutting it clear of the named parts it runs into."""
        if clear:
            solids = [carve(b, *(made[c] for c in clear)) for b in solids]
        made[name] = solids[0]
        parts.append((group, name, finish, list(solids)))

    # ---- details of the front
    for name, s in zip(("nose", "forward", "centre", "aft"), JOINTS):
        add("airframe", f"{name}_joint_screws", "fastener", *[
            stud(p, n, 6.5, 1.2) for p, n in around(s - 16, 44 if s < 6000 else 34)
            if not (name == "centre" and p.Z < -250 and abs(p.Y) < 240)])           # the intake covers these
        add("airframe", f"{name}_joint_seam", "seam_red", shell(s - 2.5, s + 2.5, 1, -1.5))
    level = TIP_Z + 3
    p, n = on_side(JOINTS[0] - 66, level, -1)
    add("details", "joint_socket", "machined_steel", stud(p + n * .2, n, 13, 2.5).cut(stud(p, n, 7, 4, 1)))
    p, n = on_side(JOINTS[0] + 54, level, -1)
    add("details", "joint_stud", "machined_steel", stud(p + n * .2, n, 10, 3), stud(p + n * 3.2, n, 5, 9))

    s0, s1, z0, z1 = BAY
    body = shell(s0 - 40, s1 + 40)
    rim = shell(s0 - 40, s1 + 40, 1, 3.0).cut(body)
    opening = (s0 + 30, s1 - 30, z0 + 32, z1 - 32)
    add("details", "bay_frame", "primer_pink",
        solid(common(rim, block(s0, s1, -W, 0, z0, z1)).cut(block(*opening[:2], -W, 0, *opening[2:]))))
    add("details", "bay_cover", "gloss_red", common(rim, block(s0, s1, 0, W, z0, z1)))
    for name, side in (("bay_frame", -1), ("bay_cover", 1)):
        spots = [(s0 + 14 + (s1 - s0 - 28) * i / 5, z) for i in range(6) for z in (z0 + 14, z1 - 14)]
        spots += [(s, z0 + 14 + (z1 - z0 - 28) * i / 6) for i in range(1, 6) for s in (s0 + 14, s1 - 14)]
        add("details", f"{name}_screws", "fastener", *[stud(p + n * 2, n, 4.5, 2.2) for p, n in (on_side(s, z, side) for s, z in spots)], clear=[name])
    floor = -300.0
    add("details", "bay_floor", "intake_shadow", block(*opening[:2], floor - 6, floor, *opening[2:]))
    add("details", "bay_connectors", "dark_steel", *[
        bd.Solid.make_cylinder(r, 34, bd.Plane(origin=(X(s), floor - 6, z), z_dir=(0, -1, 0)))
        for s, z, r in ((1445, 40, 24), (1535, 40, 24), (1445, -50, 30), (1535, -50, 18), (1500, -88, 14))])
    skin = shell(1395, 1470, 1, 2.0).cut(shell(1390, 1475))
    add("details", "label_plate", "marking_pale", common(skin, block(1400, 1465, 0, W, TOP - .18 * H, TOP - .07 * H)))

    # ---- fuselage
    add("airframe", "nose_tip", "satin_black", bd.Solid.make_loft([ring(4, -4, X(0)), ring(14)], True))
    cuts = {"forward_fuselage": block(*opening[:2], floor, -W, *opening[2:])}
    ends = [14.0, *JOINTS, BODY_END]
    for name, a, b, steps, crowd in zip(("nose_section", "forward_fuselage", "centre_fuselage", "aft_fuselage", "tail_section"),
                                        ends, ends[1:], (20, 1, 1, 7, 4), (1.35, 1, 1, 1, 1)):
        skin = shell(a + (0 if a < 20 else 2.5), b - (2.5 if b < BODY_END else 0), steps, 0.0, crowd)
        add("airframe", name, "gloss_red", solid(skin.cut(cuts[name])) if name in cuts else skin)

    # ---- wing
    front, lid = fairing()
    base, cut, lid_cut, sides = saddle(), [], [], (("port", -1), ("starboard", 1))
    port, pinion_at = frame(-1), polar(-1, SECTOR_R + PINION_R, -PINION_AT)
    drive_at = (pinion_at.X, pinion_at.Y)
    moving, turning = {}, wings()
    for name, side in sides:
        place = frame(side)
        moving[name] = {k: [b.moved(place) for b in v] for k, v in turning[side].items()}
        lock_at = polar(side, LOCK_R, LOCK_AT)
        lock_at = (lock_at.X, lock_at.Y)
        lid_cut += [b.moved(place) for b in (*slots(side), disc(26, 0, 90), disc(39, 43, 120), disc(14, 0, 90, lock_at), disc(22, 40, 120, lock_at))]
        cut.append(disc(26, -52, 0).moved(place))
        pin = disc(26, -52, 43).fuse(disc(38, 43, 53)).cut(bd.Solid.extrude(bd.Face(bd.Wire.make_polygon(
            [(16 * cos(pi * k / 3), 16 * sin(pi * k / 3), 46) for k in range(6)], close=True)), bd.Vector(0, 0, 20)))
        moving[name]["pins"] = [solid(pin).moved(place)]
        moving[name]["blocks"] = [b.moved(place) for b in stop_blocks(side)]
        moving[name]["washers"] = [disc(48, a, b).cut(disc(26, -90, 90)).moved(place) for a, b in ((SLOT_W[0], GEAR_W[0]), (22, SLOT_W[1]))]
        moving[name]["lock"] = [solid(disc(13, -14, 66, lock_at).fuse(disc(19, 66, 76, lock_at))).moved(place)]
        moving[name]["collar"] = [disc(22, 40, 64, lock_at).cut(disc(13.2, 0, 90, lock_at)).moved(place)]
    lid_cut += [disc(r, a, b, drive_at).moved(port) for r, a, b in ((52, SLOT_W[0], -19), (46, -19, 42))]
    lid_screws = [(X(PIVOT_S + dx), y) for dx, y in ((-240, -130), (-240, 0), (-240, 130), (-70, 0), (60, 0), (150, 0))]
    lid_cut += [bd.Solid.make_cylinder(8.5, 40, bd.Plane((x, y, TOP + 110))) for x, y in lid_screws]
    add("wing", "wing_saddle", "cast_alloy", carve(base, *cut), clear=["centre_fuselage"])
    add("wing", "wing_fairing", "gloss_red", front, clear=["centre_fuselage"])
    add("wing", "wing_fairing_lid", "gloss_red", carve(lid, *lid_cut), clear=["wing_saddle", "centre_fuselage"])
    add("wing", "lid_screws", "fastener", *[bd.Solid.make_cylinder(8, 6, bd.Plane((x, y, TOP + 110))) for x, y in lid_screws])
    for name, side in sides:
        got = moving[name]
        add("wing", f"{name}_pivot_pin", "machined_steel", *got["pins"])
        add("wing", f"{name}_thrust_washers", "brass", *got["washers"])
        add("wing", f"{name}_stop_blocks", "dark_steel", *got["blocks"])
        add("wing", f"{name}_lock_collar", "dark_steel", *got["collar"])
        add("wing", f"{name}_lock_pin", "machined_steel", *got["lock"])
        for part, finish in (("wing", "gloss_red"), ("aileron", "gloss_red"), ("root_fitting", "anodised_alu"), ("root_bushing", "brass"), ("root_bolts", "fastener")):
            add(f"wing/{name}_wing_panel", f"{name}_{part}", finish, *got[part])
        # rubber pads on the lid's centre rib cushion the folded trailing edge; the stop blocks take the load
        rib, stop = sorted((side * 9.5, side * (PIVOT_Y - TE_OFFSET * cos(_D) - .5)))
        add("wing", f"{name}_fold_pad", "hypalon_black", block(PIVOT_S + 210, PIVOT_S + 370, rib, stop, PIVOT_Z, PIVOT_Z + 20), clear=["wing_fairing_lid"])
    pinion_pitch = 2 * pi / PINION_TEETH

    def around_pinion(r, t):
        return pinion_at + polar(-1, r, t + pi - PINION_AT, GEAR_W[0])
    add("wing", "fold_pinion", "brass", solid(gear(PINION_TEETH, [(i + .5) * pinion_pitch for i in range(PINION_TEETH)], around_pinion, *GEAR_W)
                                              .cut(disc(9, -60, 60, drive_at))).moved(port))
    add("wing", "fold_motor", "electronics", solid(disc(36, -18, 36, drive_at).fuse(disc(9, -36, -18, drive_at), disc(44, 36, 42, drive_at))).moved(port))

    # ---- tail: trailing edges of the stabilizers close the 8 m
    for name, side in (("port", -1), ("starboard", 1)):
        add("tail", f"{name}_stabilizer", "gloss_red",
            surface((X(7190), side * 130, TOP - 52), (X(LENGTH - 248), side * 760, TOP - 75), 420, 260, .09), clear=["tail_section"])
    add("tail", "ventral_fin", "gloss_red", surface((X(6960), 0, 0), (X(7560), 0, -950), 470, 280, .09), clear=["tail_section"])

    # ---- intake and exhaust, outside shapes only
    outer = [(5150, 205, -418, -250), (5320, 225, -452, -250), (5750, 225, -450, -240), (6080, 200, -385, -200), (6420, 120, -225, -120)]
    duct = scoop([(5140, 189, -402, -316), (5340, 205, -436, -316)])
    add("intake", "intake_scoop", "gloss_red", solid(scoop(outer, False).cut(duct)),
        clear=["centre_fuselage", "centre_joint_seam", "aft_fuselage"])
    add("intake", "intake_mouth", "intake_shadow", scoop([(5326, 199, -430, -320), (5338, 200, -431, -320)]))
    half, top, mid, bottom, *_ = section(BODY_END)
    centre = (top + bottom) / 2
    add("tail", "exhaust_ring", "dark_steel",
        turned([(0, 150), (40, 150), (150, 132), (156, 126)], centre, BODY_END).cut(turned([(20, 112), (170, 118)], centre, BODY_END)))
    add("tail", "exhaust_bore", "intake_shadow", turned([(20.5, 111), (30, 111)], centre, BODY_END))

    # ---- boosters: the port one mirrors the starboard one
    starboard = side_booster()
    for name, side in (("port", -1), ("starboard", 1)):
        for part, (finish, solids) in starboard.items():
            add(f"side_boosters/{name}_booster", f"{name}_booster_{part}", finish, *[b if side > 0 else b.mirror(bd.Plane.XZ) for b in solids],
                clear=["forward_fuselage", "centre_fuselage"] if part == "feet" else ())
    for part, (finish, solids) in launch_booster().items():
        add("launch_booster", f"launch_{part}", finish, *solids)
    return parts


def joined(nodes):
    """Joints of the wing fold: each holder keeps still, each child turns or slides from where it is built."""
    base, lid = nodes["wing_saddle"], nodes["wing_fairing_lid"]
    for name, side in (("port", -1), ("starboard", 1)):
        up = bd.Vector(0, side * sin(_D), cos(_D))
        pivot = bd.Vector(X(PIVOT_S), side * PIVOT_Y, PIVOT_Z)
        turns = [(f"{name}_wing_fold", nodes[f"{name}_wing_panel"], pivot, up * -side, FOLD)]
        if side < 0:
            turns.append(("fold_pinion", nodes["fold_pinion"], frame(-1) * bd.Pos(*polar(-1, SECTOR_R + PINION_R, -PINION_AT)), up * -1, FOLD * SECTOR_TEETH / PINION_TEETH))
        for label, child, at, axis, stop in turns:
            at = at.position if isinstance(at, bd.Location) else at
            hinge = bd.RevoluteJoint(label, base, axis=bd.Axis(at, axis), angular_range=(0, stop))
            bd.RigidJoint(label, child, hinge.location)
            hinge.connect_to(child.joints[label], angle=0)
        at = (frame(side) * bd.Pos(*polar(side, LOCK_R, LOCK_AT))).position
        slide, child = f"{name}_lock", nodes[f"{name}_lock_pin"]
        bd.LinearJoint(slide, lid, axis=bd.Axis(at, up), linear_range=(0, LOCK_LIFT))
        bd.RigidJoint(slide, child, bd.Location(at))
        lid.joints[slide].connect_to(child.joints[slide], position=0)


@glb("../GLB/burevestnik.glb", tolerance=0.6, angle=6)
@stl("../STL/burevestnik.stl")
@step("../STEP/burevestnik.step")
def burevestnik():
    groups, nodes = {}, {}
    for group, name, finish, solids in spec():
        part = solids[0] if len(solids) == 1 else bd.Compound(children=solids)
        nodes[name] = labelled(part, name, colour(finish), finish)
        groups.setdefault(group, []).append(nodes[name])
    for path in [g for g in groups if "/" in g]:
        parent, name = path.split("/")
        nodes[name] = bd.Compound(children=groups.pop(path), label=name)
        groups.setdefault(parent, []).append(nodes[name])
    joined(nodes)
    whole = bd.Compound(children=[bd.Compound(children=c, label=g) for g, c in groups.items()], label="Burevestnik")
    boxes = {g.label: g.bounding_box() for g in whole.children}
    airframe = [b for g, b in boxes.items() if "booster" not in g]
    nose, tail = min(b.min.X for b in airframe), max(b.max.X for b in airframe)
    assert abs(tail - nose - LENGTH) < 2, f"airframe length {tail - nose:.1f}, not {LENGTH}"
    assert abs(boxes["launch_booster"].max.X - nose - LAUNCH_END) < 2, f"length at launch {boxes['launch_booster'].max.X - nose:.1f}"
    assert abs(boxes["wing"].size.Y - 2 * HALF_SPAN) < 5, f"span {boxes['wing'].size.Y:.1f}"

    gear_pair(whole, "wing_fold", port_wing_fold=1, starboard_wing_fold=1, fold_pinion=SECTOR_TEETH / PINION_TEETH)
    unlocked = {"port_lock": LOCK_LIFT, "starboard_lock": LOCK_LIFT}
    mechanism_state(whole, "flight", wing_fold=0)
    mechanism_state(whole, "folded", wing_fold=FOLD)
    return configuration_sequence(whole, "fold_wings", [
        (0, "flight"), (.5, unlocked), (3.5, {"wing_fold": FOLD, **unlocked}), (4, "folded"),
        (5.5, "folded"), (6, {"wing_fold": FOLD, **unlocked}), (9, unlocked), (9.5, "flight"), (10.5, "flight")])


@glb("../GLB/burevestnik_folded.glb", tolerance=0.6, angle=6)
@step("../STEP/burevestnik_folded.step")
def burevestnik_folded():
    return posed(burevestnik(), "folded")


if __name__ == "__main__":
    burevestnik()
    burevestnik_folded()
