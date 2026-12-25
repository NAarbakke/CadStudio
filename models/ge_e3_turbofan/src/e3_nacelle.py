"""Nacelle, thrust reverser, core cowl, pylon stub and accessories of the E3. Axis +X, +Y up, mm.

Contours: CR-168211 Figures 3, 70 and 71 (final flight nacelle, drooped inlet, about +-10 mm); largest diameter 2489
and nozzle diameter 1590 from Table I of CR-165562 (its earlier nacelle was 6033 mm long, this one is 6266).
The reverser follows the cascade and blocker-door layout of the same figures; accessory shapes are outlines.
"""
from math import cos, hypot, pi, radians, sin

import build123d as bd

from e3_hpc import part
from lib.airfoils import arc_of, bolt, drill, level, lookup, one, radial_pin, ring, shell_between, turned
from lib.shapes import lathe, sweep

NAC_MAX_R = 1244.5                                           # Table I: largest diameter 2489
X_CASE, X_FRAME, X_COWL, X_SLEEVE, X_EXIT = -250.0, -80.0, 950.0, 2200.0, 4640.0

# Inlet contours from the highlight aft, outside and inside, at the top and at the bottom of the drooped inlet. Points
# correspond one to one; between top and bottom they are blended with the cosine of the angle.
TOP_OUT = [(-1626, 1028), (-1618, 1056), (-1590, 1083), (-1530, 1112), (-1420, 1141), (-1250, 1173), (-1000, 1207), (-750, 1230), (-500, 1241.5), (-300, 1244.5),
           (X_FRAME, NAC_MAX_R)]
TOP_IN = [(-1626, 1028), (-1618, 1000), (-1590, 972), (-1530, 947), (-1420, 931), (-1250, 934), (-1000, 963), (-750, 1007), (-500, 1042), (-380, 1053), (X_CASE, 1058.5)]
BOT_OUT = [(-1457, 1116), (-1451, 1137), (-1430, 1157), (-1385, 1179), (-1300, 1201), (-1160, 1220), (-960, 1235), (-740, 1242), (-500, 1244), (-300, 1244.5),
           (X_FRAME, NAC_MAX_R)]
BOT_IN = [(-1457, 1116), (-1451, 1090), (-1430, 1066), (-1385, 1040), (-1300, 1013), (-1160, 991), (-960, 993), (-740, 1020), (-500, 1048), (-380, 1055), (X_CASE, 1058.5)]
LIP = 4                                                      # contour point where the lip skin ends

# Aft of the inlet the nacelle is round: outer skin and duct wall.
OUTER = [(X_FRAME, NAC_MAX_R), (300.0, NAC_MAX_R), (900.0, NAC_MAX_R), (1200.0, 1240.0), (1600.0, 1221.0), (2000.0, 1195.0), (2200.0, 1180.0), (2850.0, 1130.0),
         (3200.0, 1099.0), (3500.0, 1058.0), (3700.0, 1019.0), (3925.0, 968.0), (4300.0, 882.0), (4450.0, 848.0), (X_EXIT, 803.0)]
DUCT = [(X_COWL, 1033.0), (1100.0, 1045.0), (1250.0, 1065.0), (1600.0, 1095.0), (2000.0, 1105.0), (2200.0, 1104.5), (2850.0, 1093.0), (3200.0, 1066.0), (3500.0, 1032.0),
        (3700.0, 998.0), (3925.0, 950.0), (4300.0, 864.0), (4400.0, 836.0), (4500.0, 806.0), (4580.0, 795.0), (X_EXIT, 799.0)]
COWL = [(X_COWL, 645.0), (1100.0, 659.0), (1300.0, 674.0), (1700.0, 679.0), (2300.0, 680.0), (2850.0, 681.0), (3000.0, 677.0), (3119.0, 667.0)]
NAC_OUTER = [*TOP_OUT, *OUTER[1:]]                           # top meridian, for the pylon


def curve(line, x0, x1, n=24, dr=0.0):
    """n + 1 points of a contour between two stations, on a smooth interpolation of its table."""
    rows = [tuple(map(float, p)) for p in line]
    return [(x0 + (x1 - x0) * i / n, lookup(rows, x0 + (x1 - x0) * i / n, 1) + dr) for i in range(n + 1)]


def contour(angle, inside, first, last, n, skip=0.0):
    """n + 1 points (x, r) of the inlet contour at an angle from the top, between two of its table points, the first of them
    moved aft by `skip` mm."""
    b = (1 + cos(radians(angle))) / 2
    top, bottom = (TOP_IN, BOT_IN) if inside else (TOP_OUT, BOT_OUT)
    pts = [tuple(b * p + (1 - b) * q for p, q in zip(t, u)) for t, u in zip(top, bottom)]
    # both sides of the lip in one smooth run, by the distance along the contour from the highlight
    other = [tuple(b * p + (1 - b) * q for p, q in zip(t, u)) for t, u in zip(*((TOP_OUT, BOT_OUT) if inside else (TOP_IN, BOT_IN)))]
    run = other[:0:-1] + pts
    s = [0.0]
    for p, q in zip(run, run[1:]):
        s.append(s[-1] + hypot(q[0] - p[0], q[1] - p[1]))
    zero = len(other) - 1
    xs, rs = [(a, p[0]) for a, p in zip(s, run)], [(a, p[1]) for a, p in zip(s, run)]
    a0, a1 = s[zero + first] + skip, s[zero + last]
    out = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        out.append((lookup(xs, a, 1), lookup(rs, a, 1)))
    return out


def offset(points, d):
    """Points moved by d to the left of the direction of travel."""
    out = []
    for i, p in enumerate(points):
        a, b = points[max(i - 1, 0)], points[min(i + 1, len(points) - 1)]
        n = hypot(b[0] - a[0], b[1] - a[1])
        out.append((p[0] - d * (b[1] - a[1]) / n, p[1] + d * (b[0] - a[0]) / n))
    return out


def swung(rows, around_n=40):
    """Loops round the axis from rows(angle) = [(x, r)]: loop j joins the j-th points."""
    table = [rows(360 / around_n * k) for k in range(around_n)]
    return [[(table[k][j][0], table[k][j][1] * cos(2 * pi * k / around_n), table[k][j][1] * sin(2 * pi * k / around_n)) for k in range(around_n)]
            for j in range(len(table[0]))]


def lip():
    """Polished lip skin, 3 mm, from the outer barrel round the highlight to the inner barrel."""
    def rows(angle):
        return contour(angle, False, 0, LIP, 12)[::-1] + contour(angle, True, 0, LIP, 12)[1:]
    return shell_between(swung(rows), swung(lambda a: offset(rows(a), 3.0)))


def lip_bulkhead():
    """Bulkhead that closes the lip."""
    def ends(angle, dx):
        (x0, r0), (x1, r1) = contour(angle, False, 0, LIP, 4)[-1], contour(angle, True, 0, LIP, 4)[-1]
        x = max(x0, x1) + dx
        return [(x, r0 - 3.4 - (r0 - r1 - 16.8) * i / 2) for i in range(3)]
    return shell_between(swung(lambda a: ends(a, 2.0)), swung(lambda a: ends(a, 6.0)))


def outer_barrel():
    def rows(angle):
        return contour(angle, False, LIP, len(TOP_OUT) - 1, 14, 1.0)
    return shell_between(swung(rows), swung(lambda a: offset(rows(a), -3.0)))


def inner_barrel():
    """Acoustic inner barrel, 12 mm honeycomb sandwich, from the lip to the fan case."""
    def rows(angle):
        return contour(angle, True, LIP, len(TOP_IN) - 1, 14, 1.0)
    return shell_between(swung(lambda a: offset(rows(a), 12.0)), swung(rows))


def inlet_flange():
    body = turned([(X_CASE - 10, 1071), (X_CASE, 1071), (X_CASE, 1092), (X_CASE - 10, 1092)], radius=0)
    return drill(body, X_CASE - 10, X_CASE, *INLET_BOLTS)


INLET_BOLTS = (1082.0, 9.0, 60)


def smooth_ring(outer, inner):
    """Ring between two splined contours: no facets along the nacelle."""
    a, b = [bd.Vector(x, r) for x, r in outer], [bd.Vector(x, r) for x, r in inner]
    wire = bd.Wire([bd.Edge.make_spline(a), bd.Edge.make_line(a[-1], b[-1]), bd.Edge.make_spline(b[::-1]), bd.Edge.make_line(b[0], a[0])])
    return one(bd.revolve(bd.Face(wire), bd.Axis.X))


def frame_cowl():
    """Cowl over the fan frame with its three rings, and the access panel of Figure 20 of CR-165562 on the lower side."""
    skin = 14.0
    r1, r0 = NAC_MAX_R, NAC_MAX_R - skin
    body = turned([(X_FRAME, r1), (X_COWL, r1), (X_COWL, r0), (X_FRAME, r0)], *([(x, 1072.0), (x + w, 1072.0), (x + w, r0 + 2), (x, r0 + 2)] for x, w in
                                                                                ((712.0, 8.0), (742.0, 8.0), (940.0, 10.0))), radius=0)
    left, right, top, bottom = 365, 820, 96, 116

    def on_skin(x, angle):
        return (x, r1 * cos(radians(angle)), r1 * sin(radians(angle)))
    half = (left + right) / 2
    path = ([on_skin(half, top)] + [on_skin(right, a) for a in range(top, bottom + 1, 2)] + [on_skin(left, a) for a in range(bottom, top - 1, -2)]
            + [on_skin(half, top)])
    body = body - sweep(path, 14, 38)
    latch = bd.Rot(100, 0, 0)
    body = body - latch * radial_pin(half, r1 - 8, r1 + 5, 63)
    return one(body + latch * radial_pin(half, r1 - 9, r1 - 1, 42))


def reverser_sleeve():
    """Translating sleeve: outer skin, duct wall with a recess for the blocker doors, and two bulkheads. It slides aft
    off the cascades."""
    wall = 6.0
    body = smooth_ring(curve(OUTER, X_COWL + 1, X_SLEEVE), curve(OUTER, X_COWL + 1, X_SLEEVE, dr=-wall))
    inner = smooth_ring(curve(DUCT, X_COWL + 1, 1290, 8, wall), curve(DUCT, X_COWL + 1, 1290, 8))
    recess = smooth_ring(curve(DUCT, 1284, 1766, 10, 22), curve(DUCT, 1284, 1766, 10, 14))
    aft = smooth_ring(curve(DUCT, 1760, X_SLEEVE, 8, wall), curve(DUCT, 1760, X_SLEEVE, 8))
    plates = [ring([(x, level(DUCT, x) + a), (x + 6, level(DUCT, x + 6) + a), (x + 6, level(OUTER, x + 6) - 3), (x, level(OUTER, x) - 3)])
              for x, a in ((1284, 0.6), (1760, 0.6), (X_SLEEVE - 6, 3))]
    return one(body + inner + recess + aft + plates)


DOORS = 12


def blocker_door():
    """Stowed blocker door, flush with the duct wall, with its hinge and link lugs."""
    half = 180 / DOORS - 0.25
    plate = arc_of(curve(DUCT, 1293, 1757, 10, 11) + curve(DUCT, 1293, 1757, 10, 0.5)[::-1], half)
    r = lookup(DUCT, 1480, 1)
    lug = [bd.Pos(1480, r - 12, z) * bd.Box(34, 30, 5) for z in (-9, 9)]
    return one(plate + [part_ - bd.Pos(1480, r - 18, 0) * bd.Cylinder(5, 60) for part_ in lug])


def drag_link():
    """Link from a blocker door to the core cowl, which swings the door across the duct when the sleeve moves aft."""
    a, b = (1210.0, lookup(COWL, 1210, 1) + 19.0), (1480.0, lookup(DUCT, 1480, 1) - 18.0)
    length = hypot(b[0] - a[0], b[1] - a[1])
    ux, uy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
    rod = lathe([(12, 0), (12, 6), (60, 9), (length - 60, 9), (length - 12, 6), (length - 12, 0)], 0.5, (*a, 0), (ux, uy, 0))
    eyes = [bd.Pos(*p, 0) * (bd.Cylinder(14, 11) - bd.Cylinder(5, 20)) for p in (a, b)]
    r = lookup(COWL, 1210, 1)
    base = bd.Pos(1210, r + 10, 0) * bd.Box(40, 34, 30) - bd.Pos(1210, r + 24, 0) * bd.Box(60, 36, 12)
    base = (base - ring([(1150, 300), (1270, 300), *curve(COWL, 1150, 1270, 6)[::-1]])) - bd.Pos(*a, 0) * bd.Cylinder(5, 60)
    pins = [bd.Pos(*p, 0) * bd.Cylinder(5, 27) for p in (a, b)]
    return one(rod + eyes + base + pins)


CASCADES = 16


def cascade():
    """Cascade segment: a frame with turning vanes that throw the fan air forward when the sleeve is open."""
    r0, r1, half = 1112.0, 1152.0, 180 / CASCADES - 0.4
    frame = arc_of([(956, r0), (1262, r0), (1262, r1), (956, r1)], half) - arc_of([(968, r0 - 1), (1252, r0 - 1), (1252, r1 + 1), (968, r1 + 1)], half - 0.7)
    vanes = []
    for i in range(9):
        x = 988 + 30 * i
        arc = [(x + 24 * (1 - cos(t)) - 6, r0 + 40 * sin(t) / sin(1.35)) for t in (1.35 * k / 6 for k in range(7))]
        vanes.append(arc_of([(x0 + 1.6, r) for x0, r in arc[::-1]] + [(x0 - 1.6, r) for x0, r in arc], half - 0.6))
    ribs = [bd.Rot(a, 0, 0) * bd.Pos(1110, (r0 + r1) / 2 - 1, 0) * bd.Box(286, r1 - r0 - 6, 4) for a in (-half / 3, half / 3)]
    foot = arc_of([(951, r0 - 20), (957, r0 - 20), (957, r1 + 20), (951, r1 + 20)], half)
    return one(frame + vanes + ribs + foot)


def tailpipe():
    """Fixed aft nacelle and exhaust nozzle: skins apart ahead of x = 3500, one tapered wall behind, throat near the end."""
    body = smooth_ring(curve(OUTER, X_SLEEVE + 2, X_EXIT, 40), curve(DUCT, X_SLEEVE + 2, X_EXIT, 40))
    xs = [2216 + (3360 - 2216) * i / 16 for i in range(17)]
    void = smooth_ring([(x, lookup(OUTER, x, 1) - 6) for x in xs], [(x, lookup(DUCT, x, 1) + 6) for x in xs])
    return one(body - void)


def core_cowl():
    """Core cowl: the inner wall of the fan duct from the frame to the mixer."""
    xs0, xs1 = X_COWL + 0.5, 3119.0
    return smooth_ring(curve(COWL, xs0, xs1, 30), curve(COWL, xs0, xs1, 30, -5.0))


def bezier(p0, p1, p2, n):
    return [tuple((1 - t) ** 2 * a + 2 * (1 - t) * t * b + t * t * c for a, b, c in zip(p0, p1, p2)) for t in (i / n for i in range(n + 1))]


def pylon():
    """Pylon stub with a narrow leading fairing (silhouette of Figure 20 of CR-165562), cut to the nacelle."""
    outline = bezier((-1120, 1130), (-810, 1365), (300, 1560), 12) + [(3400, 1560), (4200, 870), (4200, 600), (-1120, 600)]
    side = bd.extrude(bd.make_face(bd.Polyline(*outline, close=True)), amount=140, both=True)
    plan = [(-1140, 6), (-900, 45), (-600, 84), (-200, 118), (220, 140), (2600, 140), (3500, 90), (4210, 24), (4210, -24), (3500, -90), (2600, -140), (220, -140),
            (-200, -118), (-600, -84), (-900, -45), (-1140, -6)]
    shape = bd.Rot(-90, 0, 0) * bd.extrude(bd.make_face(bd.Polyline(*[(x, -z) for x, z in plan], close=True)), amount=1700)
    top = contour(0, False, 0, len(TOP_OUT) - 1, 30) + curve(OUTER, X_FRAME, X_EXIT, 40)[1:]
    return one((side & shape) - ring([(x, r + 1.5) for x, r in top] + [(X_EXIT, 0), (top[0][0], 0)]))


# ---- accessories ------------------------------------------------------------------------------------------------

BOX = (1190.0, 1335.0, 480.0, 604.0)                         # gearbox case: x0, x1, r0, r1


def pad(angle, r):
    """Place a part built along +X with its axis on the engine axis at an accessory drive of the gearbox (below: 180)."""
    return bd.Rot(180 + angle, 0, 0) * bd.Pos(0, r, 0)


def gearbox():
    """Core-mounted accessory gearbox under the compressor: curved case with drive pads fore and aft."""
    x0, x1, r0, r1 = BOX
    body = arc_of([(x0, r0), (x1, r0), (x1, r1), (x0, r1)], 34, 180)
    body = bd.fillet(body.edges(), 9)
    for angle, r, dia, side in PADS:
        x = x0 if side < 0 else x1
        body = body + pad(angle, r) * bd.Pos(x + side * 5, 0, 0) * bd.Rot(0, 90, 0) * bd.Cylinder(dia / 2, 14)
    for a in (-22, 0, 22):                                   # stiffening ribs round the case
        body = body + bd.Rot(180 + a, 0, 0) * bd.Pos((x0 + x1) / 2, r1 - 2, 0) * bd.Box(x1 - x0 - 24, 12, 7)
    return one(body)


# drive pads: angle from the bottom, radius, diameter, side (-1 ahead, +1 behind)
PADS = [(-24, 552, 104, -1), (0, 556, 96, -1), (24, 552, 104, -1), (-23, 552, 112, 1), (0, 556, 98, 1), (23, 552, 112, 1)]


def accessory(k):
    """Accessory k on its pad: flange, body with ribs, end cap and connector."""
    angle, r, dia, side = PADS[k]
    length, body = ((150, 0.86), (120, 0.80), (165, 0.84), (290, 0.94), (210, 0.86), (250, 0.92))[k]
    x = (BOX[0] if side < 0 else BOX[1]) + side * 12
    q = dia / 2
    line = [(0, 0), (0, q), (9, q), (9, q * body), (length * 0.62, q * body), (length * 0.66, q * body * 0.93), (length * 0.93, q * body * 0.93), (length, q * body * 0.6), (length, 0)]
    shape = lathe(line, 1.5, (x, 0, 0), (side, 0, 0))
    for f in (0.2, 0.32, 0.44):
        shape = shape + lathe([(length * f, 0), (length * f, q * body + 4), (length * f + 4, q * body + 4), (length * f + 4, 0)], 0.4, (x, 0, 0), (side, 0, 0))
    port = bd.Pos(x + side * length * 0.8, 0, 0) * bd.Rot(-90, 0, 0) * bd.Pos(0, 0, -q * body - 8) * bd.Cylinder(9, 26)
    return pad(angle, r) * one(shape + port)


def drive_shaft():
    """Drive shaft housing from the frame's rear wall to the gearbox."""
    x0, x1 = 950.6, BOX[0]
    return pad(-12, 548) * lathe([(0, 0), (0, 34), (8, 34), (8, 21), (x1 - x0 - 8, 21), (x1 - x0 - 8, 30), (x1 - x0, 30), (x1 - x0, 0)], 1.0, (x0, 0, 0))


CONTROL = (1652.0, 1862.0, 449.0)                            # control unit: x0, x1, underside


def control_unit():
    """Engine control over the rear compressor casing: finned box with its connectors aft."""
    x0, x1, r = CONTROL
    xm = (x0 + x1) / 2
    box = bd.Pos(xm, r + 31, 0) * bd.Box(x1 - x0, 62, 200)
    box = bd.fillet(box.edges(), 6)
    fins = [bd.Pos(xm, r + 65, -80 + 20 * i) * bd.Box(x1 - x0 - 30, 9, 4) for i in range(9)]
    plugs = [bd.Pos(x1 + 9, r + 28, -66 + 44 * i) * bd.Rot(0, 90, 0) * bd.Cylinder(14, 22) for i in range(4)]
    return one(box + fins + plugs)


def control_mount():
    """Bracket that stands the control unit on the outer casing, between two bleed ports."""
    x0, _, r = CONTROL
    plate = bd.Pos(x0 + 45, r - 3, 0) * bd.Box(90, 6, 190)
    legs = [bd.Pos(x, (380 + r - 2) / 2, 0) * bd.Box(8, r - 2 - 380, 150) for x in (x0 + 6, x0 + 80)]
    web = bd.Pos(x0 + 43, (380 + r - 2) / 2, 0) * bd.Box(74, r - 2 - 380, 6)
    return one((plate + legs + web) - ring([(1600, 0), (1800, 0), (1800, 394.1), (1600, 394.1)]))


GROUP_N, GROUP_A = "nacelle", "accessories"
SPEC = [
    (GROUP_N, "inlet_lip", "polished_alloy", part(lip)),
    (GROUP_N, "inlet_lip_bulkhead", "machined_steel", part(lip_bulkhead)),
    (GROUP_N, "inlet_outer_barrel", "paint_grey", part(outer_barrel)),
    (GROUP_N, "inlet_inner_barrel", "composite", part(inner_barrel)),
    (GROUP_N, "inlet_flange", "machined_steel", part(inlet_flange)),
    (GROUP_N, "inlet_bolt", "fastener", part(bolt, X_CASE - 10, X_CASE + 10, *INLET_BOLTS[:2])),
    (GROUP_N, "fan_frame_cowl", "composite", part(frame_cowl)),
    (GROUP_N, "reverser_sleeve", "paint_grey", part(reverser_sleeve)),
    (GROUP_N, "reverser_cascade", "machined_steel", part(cascade)),
    (GROUP_N, "blocker_door", "composite", part(blocker_door)),
    (GROUP_N, "blocker_door_link", "polished_steel", part(drag_link)),
    (GROUP_N, "tailpipe", "nozzle_alloy", part(tailpipe)),
    (GROUP_N, "core_cowl", "paint_grey", part(core_cowl)),
    (GROUP_N, "pylon", "paint_grey", part(pylon)),
    (GROUP_A, "accessory_gearbox", "cast_alloy", part(gearbox)),
    *((GROUP_A, name, finish, part(accessory, k)) for k, (name, finish) in enumerate((
        ("lube_pump", "cast_alloy"), ("oil_filter", "polished_alloy"), ("starter", "machined_steel"), ("generator", "cast_alloy"), ("fuel_pump", "machined_steel"),
        ("hydraulic_pump", "cast_alloy")))),
    (GROUP_A, "drive_shaft_housing", "cast_alloy", part(drive_shaft)),
    (GROUP_A, "control_unit", "electronics", part(control_unit)),
    (GROUP_A, "control_unit_mount", "machined_steel", part(control_mount)),
]
REPEATS = {"inlet_bolt": (60, 0.0), "reverser_cascade": (CASCADES, 0.0), "blocker_door": (DOORS, 15.0), "blocker_door_link": (DOORS, 15.0)}
