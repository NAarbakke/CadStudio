"""High pressure compressor of the E3: ten stages, 23:1. Axis +X, mm; blades stand on +Y and turn toward +Z.

Airfoils, counts and gas path are the tables of CR-165558 (e3_data.py). Disks, spacers, seals, joints and vane gear
are read from the rotor and stator cross-sections of CR-168211 and CR-165558 (about +-2 mm); the blade roots, bolt
sizes and wall details that no drawing dimensions are proportioned to them.
"""
from math import cos, pi, radians

import build123d as bd

import e3_data as D
from lib.airfoils import (arc_of, around, band, bands, between, bolt, compressor_stations, cut_row, disk, dovetail, drill, fit_skew, joined, level,
                          lookup, one, prism, radial_pin, sector, set_rim, span, tooth, turned)

OUT = [(945.0, 373.5), (965.0, 369.0)] + D.hpc_wall(0)      # casing line, carried forward to the frame
HUB = [(965.0, 183.0)] + D.hpc_wall(2)
TIP = 0.6                                                    # blade tip clearance as drawn
CASE = 9.0                                                   # casing wall


def middle_of(row):
    """Axial middle of a row's sections against radius, from the leading and trailing edge stations of Table XXI."""
    le, te = D.HPC_EDGES[row]
    pts = sorted((5 * (a[0] + b[0]), D.HPC_X + 5 * (a[1] + b[1])) for a, b in zip(le, te))
    return lambda r: lookup(pts, r, 1)


def edges(row, i):
    """Axial positions of a row's leading and trailing edge at the casing (i = 0) or hub (i = 2)."""
    le, te = D.HPC_EDGES[row]
    return D.HPC_X + 10 * le[i][1], D.HPC_X + 10 * te[i][1]


# ---- rotor -------------------------------------------------------------------------------------------------
# stages 1 to 5, axial dovetails: disk centre, rim half width, slot bottom, post top, platform thickness
AXIAL = {1: (1109.0, 47.0, 154.0, 171.0, 5.0), 2: (1245.0, 25.0, 200.0, 215.0, 4.0), 3: (1345.5, 19.0, 228.0, 242.0, 3.5),
         4: (1427.0, 15.5, 246.0, 256.5, 3.0), 5: (1497.0, 12.5, 252.5, 263.0, 2.5)}
# stages 6 to 10, circumferential dovetails: disk centre, rim half width, neck and tang half widths of the groove
ROUND = {6: (1566.5, 12.5, 4.6, 7.2), 7: (1625.7, 12.3, 4.5, 7.0), 8: (1694.0, 11.6, 4.3, 6.7), 9: (1750.8, 10.7, 4.0, 6.2), 10: (1804.3, 9.6, 3.6, 5.6)}
RIM = 268.6                                                  # rim top of stages 6 to 10


def slot_outline(i, clear=0.0):
    n, (_, _, bottom, post, _) = D.HPC_ROTOR[i][0], AXIAL[i]
    pitch = 2 * pi * (bottom + post) / 2 / n
    return dovetail(post, bottom, 0.40 * pitch, 0.64 * pitch, clear)


def rotor_stations(i, n=11):
    count, rows = D.HPC_ROTOR[i]
    x0, x1 = edges(f"r{i}", 2)
    lo, hi = min(level(HUB, x0), level(HUB, x1)) - 5, level(OUT, edges(f"r{i}", 0)[0] - 8) + 2
    return count, compressor_stations(rows, -1, middle_of(f"r{i}"), lo, hi, n)


def joint(i):
    """(skew, shift) of the platform joints of a row; the dovetail slots of stages 1 to 5 share the skew."""
    count, st = rotor_stations(i)
    x0, x1 = edges(f"r{i}", 2)
    skew, shift, _ = fit_skew([s for s in st if s[1][1] < max(level(HUB, x0), level(HUB, x1)) + 3], count, (x0 + x1) / 2)
    return skew, shift


def rotor_blade(i):
    """One blade: airfoil, platform and dovetail root."""
    count, st = rotor_stations(i)
    x0, x1 = edges(f"r{i}", 2)
    x0, x1, xm = x0 - 1, x1 + 1, (x0 + x1) / 2
    skew, shift = joint(i)
    airfoil = between(st, HUB, OUT, -1.2, -TIP)
    if i in AXIAL:
        xc, half, bottom, post, t = AXIAL[i]
        top = max(level(HUB, x0), level(HUB, x1))
        root = prism([(z, top if y == post else y) for z, y in slot_outline(i)], xc - half, xc + half, skew, xc)
        root = root & arc_of([(xc - half - 1, bottom - 5), (xc + half + 1, bottom - 5)] + span(HUB, xc - half - 1, xc + half + 1, -t / 2)[::-1], 25)
    else:
        xc, half, neck, tang = ROUND[i]
        t = 2.0
        root = sector([(xc - neck, level(HUB, xc) - 1), (xc - neck, 265.2), (xc - tang, 262.4), (xc - tang, 259.0), (xc - tang + 1.5, 257.4),
                       (xc + tang - 1.5, 257.4), (xc + tang, 259.0), (xc + tang, 262.4), (xc + neck, 265.2), (xc + neck, level(HUB, xc) - 1)], count, skew, 0.3, xm, shift)
    return one(airfoil + sector(band(HUB, x0, x1, 0, -t), count, skew, 0.3, xm, shift) + root)


def teeth(xs, base, tip):
    return [tooth(x, base(x), tip, 2.6) for x in xs]


# seal lands under the stators: (x of the two or three teeth, land radius); tooth tips run 0.6 mm inside them
LANDS = {1: ((1177, 1188, 1199), 178.0), 2: ((1289, 1298, 1307), 220.0), 3: ((1383, 1390, 1397), 241.0), 4: ((1457, 1464, 1471), 251.0),
         5: ((1523, 1530), 258.6), 6: ((1592, 1599), 263.4), 7: ((1656, 1663), 263.4), 8: ((1720, 1727), 263.4), 9: ((1775, 1781), 263.4)}
JOINT_A = (1482.5, 1511.0, 225.0, 8.0, 36)                   # front spool, disk 5, rear spool: x0, x1, r, bolt, count
JOINT_B = (1853.0, 1900.0, 193.0, 9.5, 36)                   # rear spool, discharge seal disk, HP shaft


def rim_box(i):
    xc, half, bottom, post, _ = AXIAL[i]
    return (xc - half - 1, xc + half + 1, bottom - 4, post + 1)


def slotted_rim(i):
    """The rim of an axial-dovetail stage from just under its slots, cut on its own: far quicker than in the spool."""
    xc, half, bottom, post, _ = AXIAL[i]
    rim = turned([(xc - half, bottom - 3), (xc + half, bottom - 3), (xc + half, post), (xc - half, post)], radius=0)
    return cut_row(rim, prism(slot_outline(i, 0.15), xc - half - 1, xc + half + 1, joint(i)[0], xc), D.HPC_ROTOR[i][0])


def with_rims(body, *stages):
    """body, turned up to 3 mm under the slots of the given stages, with their slotted rims set on it."""
    for i in stages:
        body = set_rim(body, slotted_rim(i), AXIAL[i][2] - 3)
    return body


def spool_front():
    """Stages 1 to 4 in one piece with the stub shaft to the No. 3 bearing: ring, spacers with seal teeth, disks."""
    def s12(x):
        return 146 + (x - 1154) * 39 / 76

    def s23(x):
        return 194 + (x - 1270) * 23 / 56

    def s34(x):
        return 222.5 + (x - 1363) * 15.5 / 49
    d2, d3, d4 = (AXIAL[i] for i in (2, 3, 4))
    body = turned(
        [(872, 70), (996, 70), (1068, 116), (1068, 130), (1040, 119), (990, 81.3), (872, 81.3)],
        [(1036, 112), (1044, 116), (1044, 136), (1029, 136), (1029, 131), (1036, 131)],
        [(1062, 125), (1071, 116), (1138, 116), (1156, 130), (1156, 151), (1062, 151)],
        [(1150, 138), (1226, 178), (1226, s12(1226)), (1150, s12(1150))], *teeth(LANDS[1][0], s12, LANDS[1][1] - 0.6),
        disk(d2[0], 107, 135, 17, 4, 187, d2[2] - 3, d2[1]),
        [(1265, 184), (1328, 210), (1328, s23(1328)), (1265, s23(1265))], *teeth(LANDS[2][0], s23, LANDS[2][1] - 0.6),
        disk(d3[0], 107, 130, 13, 2.5, 217, d3[2] - 3, d3[1]),
        [(1362, 216), (1413, 231.5), (1413, s34(1413)), (1362, s34(1362))], *teeth(LANDS[3][0], s34, LANDS[3][1] - 0.6),
        disk(d4[0], 107, 128, 11, 2.5, 235, d4[2] - 3, d4[1]),
        [(1440, 234), (1482.5, 234), (1482.5, 215), (1491.5, 215), (1491.5, 235), (1483, 239.9), (1440, 240)], *teeth(LANDS[4][0], lambda x: 240, LANDS[4][1] - 0.6),
        radius=2.0, sharp=[rim_box(i) for i in (1, 2, 3, 4)] + [(1480, 1493, 212, 243)] + [(xs[0] - 3, xs[-1] + 3, land - 16, land) for xs, land in
                                                                                   (LANDS[k] for k in (1, 2, 3, 4))])
    return with_rims(drill(body, 1482.5, 1491.5, *JOINT_A[2:]), 1, 2, 3, 4)


def disk_5():
    xc, half, bottom, _, _ = AXIAL[5]
    body = turned(disk(xc, 91, 135, 17, 5.5, 242, bottom - 3, half), radius=2.0, sharp=[rim_box(5), (1488, 1506, 212, 243)])
    return with_rims(drill(body, 1491.5, 1502.5, *JOINT_A[2:]), 5)


def spool_rear():
    """Stages 6 to 10: welded drum with circumferential blade grooves, seal teeth and a flange at each end."""
    solids, grooves = [], []
    for xc, half, neck, tang in ROUND.values():
        solids.append(disk(xc, 91, 135, 15, 3, 249, RIM, half))
        grooves.append([(xc - neck - 0.2, RIM + 1), (xc - neck - 0.2, 265.4), (xc - tang - 0.2, 262.6), (xc - tang - 0.2, 256.8),
                        (xc + tang + 0.2, 256.8), (xc + tang + 0.2, 262.6), (xc + neck + 0.2, 265.4), (xc + neck + 0.2, RIM + 1)])
    body = turned(
        [(1502.5, 215), (1511, 215), (1511, 233), (1517, 240), (1556, 247), (1556, 253), (1512, 248), (1510.5, 240.5), (1502.5, 235)], *solids,
        [(1560, 251.5), (1810, 251.5), (1810, 256.5), (1560, 256.5)],
        [(1811, 247), (1853, 201), (1853, 183), (1862, 183), (1862, 207), (1856, 208), (1816, 254)],
        *teeth(LANDS[5][0], lambda x: 248 + (x - 1512) * 5 / 44, LANDS[5][1] - 0.6),
        *(t for k in (6, 7, 8, 9) for t in teeth(LANDS[k][0], lambda x: 256.5, LANDS[k][1] - 0.6)),
        radius=1.5, minus=grooves, sharp=[(1500, 1513, 212, 243.5), (1850, 1863, 180, 209)] + [(xs[0] - 3, xs[-1] + 3, 250, 264) for xs, _ in
                                                                              (LANDS[k] for k in (5, 6, 7, 8, 9))])
    return drill(drill(body, 1502.5, 1511, *JOINT_A[2:]), 1853, 1862, *JOINT_B[2:])


def discharge_seal():
    """Compressor discharge seal disk with three teeth."""
    body = turned(disk(1877, 84, 118, 17, 5, 176, 207, 14.5), [(1872, 205), (1882, 205), (1882, 224), (1889, 230), (1866, 230), (1872, 224)],
                  *(tooth(x, 230, 240) for x in (1868.5, 1877.5, 1886.5)), radius=1.5,
                  sharp=[(1861, 1893, 180, 208.5), (1860, 1895, 228, 241)])
    return drill(body, 1862.4, 1891.6, *JOINT_B[2:])


def bore_tube():
    """Air duct through the disk bores, carried by disk 5 and the stub shaft."""
    return turned([(890, 62), (1440, 62), (1482, 80), (1482, 90.6), (1514, 90.6), (1514, 86.5), (1486, 86.5), (1486, 77), (1444, 58), (890, 58)][::-1],
                  [(890, 60), (900, 60), (900, 69.6), (890, 69.6)], radius=1.0)


# ---- stators -----------------------------------------------------------------------------------------------
# variable rows: spindle axis, spindle and button diameters, lever height, unison ring x, inner ring depth below the hub
VARIABLE = {"igv": (1002.0, 13.0, 46.0, 409.0, 1054.0, 32.0), "s1": (1183.0, 11.0, 34.0, 389.0, 1133.0, 20.0), "s2": (1297.0, 9.0, 24.0, 378.0, 1247.0, 14.0),
            "s3": (1386.0, 8.0, 19.5, 371.0, 1343.0, 9.0), "s4": (1462.0, 7.5, 17.5, 368.0, 1419.0, 8.0), "s5": (1527.0, 7.0, 14.6, 376.0, 1485.0, 6.0),
            "s6": (1594.0, 6.0, 13.2, 432.0, 1638.0, 5.0)}
FIXED = {7: 8, 8: 8, 9: 2}                                   # fixed rows: vanes per segment
FRONT, SPLIT, REAR = 945.0, 1612.0, 1800.0                   # casing joints


def table(row):
    return D.IGV if row == "igv" else D.HPC_STATOR[int(row[1:])]


def phase(n):
    """Angle of the first vane of a row of n: puts the casing's split line, at 90 and 270 degrees, midway between two vanes."""
    return 180 / n if n % 4 == 0 else 0.0


def variable_vane(row):
    """Airfoil with an inner and outer button and trunnions; the spindle runs out to the lever."""
    n, rows = table(row)
    x, dia, button, lever, _, _ = VARIABLE[row]
    r_out, r_in = level(OUT, x), level(HUB, x)
    st = compressor_stations(rows, 1, middle_of(row), r_in - 6, r_out + 8, 13)
    vane = between(st, HUB, OUT, 0.5, -0.5)
    inner = min(button, 0.86 * 2 * pi * (r_in - 3) / n)
    d_in = min(dia, 0.55 * inner)
    outside = arc_of(span(OUT, x - button, x + button, -1.0) + [(x + button, r_out + 40), (x - button, r_out + 40)], 20)
    inside = arc_of([(x - button, r_in - 40), (x + button, r_in - 40)] + span(HUB, x - button, x + button, 1.0)[::-1], 25)
    head = (radial_pin(x, r_out - 8, r_out + 3.0, button) & outside) + radial_pin(x, r_out, lever + 5.5, dia)
    foot = (radial_pin(x, r_in - 2.4, r_in + 8, inner) & inside) + radial_pin(x, r_in - shroud_depth(row), r_in - 1, d_in)
    return one(vane + (between(st, HUB, OUT, -1.0, 1.0) & (radial_pin(x, r_in - 2.4, (r_in + r_out) / 2, inner * 0.96) + radial_pin(x, (r_in + r_out) / 2 - 1, r_out + 9, button * 0.96))) + head + foot)


def shroud_depth(row):
    return VARIABLE[row][5] * 0.6


def bushing(row):
    """Flanged bush in the casing: the spindle's bearing and the seat of its lever."""
    x, dia, button, lever, _, _ = VARIABLE[row]
    r = level(OUT, x) + CASE
    outside = arc_of(span(OUT, x - 20, x + 20, CASE) + [(x + 20, lever + 5), (x - 20, lever + 5)], 12)
    collar = min(dia + 7.0, 0.86 * 2 * pi * r / table(row)[0])
    body = radial_pin(x, r - CASE + 3.3, r + 3, dia + 2.6) + (radial_pin(x, r - 6, r + 5, collar) & outside)
    body = body + radial_pin(x, r + 3, lever - 1.6, min(dia + 4.0, collar))      # its flat foot stays above the sloping casing
    return one(body - radial_pin(x, r - 20, lever + 5, dia + 0.3))


def lever_arm(row):
    """Lever from the spindle to the unison ring, with its lock nut and ring pin."""
    x, dia, _, r, ring, _ = VARIABLE[row]
    def plate(sketch, a, b):
        return bd.Pos(0, a, 0) * bd.Rot(-90, 0, 0) * bd.extrude(sketch, amount=b - a)
    w, tip = 0.8 * dia, 0.42 * dia
    s = 1 if ring > x else -1
    outline = bd.Polyline((x, -w), (ring, -tip), (ring + s * tip * 0.8, 0), (ring, tip), (x, w), (x - s * w, 0), close=True)
    arm = plate(bd.make_face(outline), r - 1.4, r + 1.6)
    nut = plate(bd.Pos(x, 0) * bd.RegularPolygon(0.78 * dia, 6, major_radius=False), r + 1.6, r + 1.6 + 0.55 * dia)
    body = arm + nut + radial_pin(ring, r - 10, r + 3.4, 0.5 * dia)
    return one(body - radial_pin(x, r - 5, r + 5.7, dia + 0.05))


def unison_ring(row):
    """Ring that turns every lever of a row together."""
    _, dia, _, r, x, _ = VARIABLE[row]
    n = table(row)[0]
    top = r - 2.4
    body = turned([(x - 7, top - 17), (x + 7, top - 17), (x + 7, top - 13), (x + 3, top - 13), (x + 3, top - 5), (x + 7, top - 5), (x + 7, top), (x - 7, top),
                   (x - 7, top - 5), (x - 3, top - 5), (x - 3, top - 13), (x - 7, top - 13)], radius=0.8, sharp=[(x - 8, x + 8, top - 6, top + 1)])
    return one(cut_row(body, radial_pin(x, r - 10.5, r + 2, 0.5 * dia + 0.2), n, phase(n)))


def vane_hole(row, wide=0.3):
    """Tool for one vane's place in the casing: the bush hole and the counterbore for the button."""
    x, dia, button, _, _, _ = VARIABLE[row]
    r = level(OUT, x)
    return radial_pin(x, r - 5, r + CASE + 6, dia + 2.6 + 0.1) + radial_pin(x, r - 12, r + 3.2, button + wide)


def half_case(polygons, holes, reliefs, flange, radius=1.5, sharp=()):
    """The upper half of a casing split along the horizontal joint, with its split flanges."""
    body = turned(*polygons, radius=radius, sharp=sharp)
    x0, x1, line, height = flange
    ears = arc_of(span(line, x0, x1, 1.0) + span(line, x0, x1, CASE + height)[::-1], 2.6, 90) + arc_of(
        span(line, x0, x1, 1.0) + span(line, x0, x1, CASE + height)[::-1], 2.6, -90)
    for tool, n in reliefs:                                 # room for the spindle bushes beside the joint
        ears = ears - [bd.Rot(side * (90 - 180 / n), 0, 0) * tool for side in (-1, 1)]
    body = body + ears
    body = one(body & bd.Pos(1300, 600.1, 0) * bd.Box(3000, 1200, 2400))
    for tool, n in holes:
        body = body - [t for i, t in enumerate(around(tool, n, phase(n))) if cos(radians(phase(n) + 360 / n * i)) > 0]
    return one(body)


def front_case():
    """Half of the front casing, IGV to stage 6, with a bushed hole for every vane. All vane counts are even, so the
    lower half is the same part turned over."""
    skin = band(OUT, FRONT, SPLIT, 0, CASE)
    r0, r1 = level(OUT, FRONT), level(OUT, SPLIT)
    polygons = [skin, [(FRONT, r0 + 1), (FRONT + 8, r0 + 1), (FRONT + 8, 397), (FRONT, 397)],
                [(SPLIT - 9, r1 + 1), (SPLIT, r1 + 1), (SPLIT, 400), (SPLIT - 9, 400)]]
    holes = [(vane_hole(row), table(row)[0]) for row in VARIABLE]
    reliefs = [(radial_pin(VARIABLE[row][0], level(OUT, VARIABLE[row][0]) + 2, 420, VARIABLE[row][1] + 8.0), table(row)[0]) for row in VARIABLE]
    return half_case(polygons, holes, reliefs, (FRONT + 8, SPLIT - 9, OUT, 13.0), sharp=[(FRONT - 1, SPLIT + 1, 200, 372)])


def shroud(row):
    """Inner ring of a variable row: carries the vane trunnions; the honeycomb seal land is let into its bore."""
    n = table(row)[0]
    x0, x1 = edges(row, 2)
    x, dia, button, _, _, depth = VARIABLE[row]
    r = level(HUB, x)
    inner = min(button, 0.86 * 2 * pi * (r - 3) / n)
    body = turned(shroud_polygon(row), radius=0.8, sharp=[(x0 - 20, x1 + 20, 150, 300)])
    tool = radial_pin(x, r - depth * 0.6 - 0.5, r + 3, min(dia, 0.55 * inner) + 0.2) + radial_pin(x, r - 2.6, r + 5, inner + 0.3)
    return one(cut_row(body, tool, n, phase(n)))


def shroud_polygon(row):
    x0, x1 = edges(row, 2)
    if row == "igv":
        return span(HUB, 968, 1058) + [(1058, 160), (1050, 160), (1050, 142), (1024, 142), (1024, 150), (968, 150)]
    k = int(row[1:])
    foot = LANDS[k][1] + (4.0 if k < 5 else 3.0)
    return span(HUB, x0 - 2, x1 + 2) + [(x1 + 2, foot), (x0 - 2, foot)]


def land(k):
    """Honeycomb seal land under stator k (0: under the inlet guide vanes)."""
    if k == 0:
        return turned([(1027, 136.6), (1047, 136.6), (1047, 142), (1027, 142)], radius=0)
    xs, r = LANDS[k]
    top = r + (4.0 if k < 5 else 3.0)
    return turned([(xs[0] - 5, r), (xs[-1] + 5, r), (xs[-1] + 5, top), (xs[0] - 5, top)], radius=0)


def fixed_feet(k, clear=0.0):
    """(x, r) polygons of the outer band of a fixed row: a T foot that slides into the casing groove."""
    x0, x1 = edges(f"s{k}", 0)
    x0, x1 = min(x0, edges(f"s{k}", 2)[0]) - 2, max(x1, edges(f"s{k}", 2)[1]) + 2
    return [band(OUT, x0 - clear, x1 + clear, -0.0 if not clear else -3, 5), band(OUT, x0 - 2.5 - clear, x1 + 2.5 + clear, 4 - clear, 7 + clear)]


def fixed_segment(k):
    """Vane segment of stators 7 to 9: outer band, vanes and inner shroud."""
    n, rows = D.HPC_STATOR[k]
    per = FIXED[k]
    x0, x1 = edges(f"s{k}", 2)
    st = compressor_stations(rows, 1, middle_of(f"s{k}"), level(HUB, x0) - 3, level(OUT, x0) + 3, 13)
    vane = between(st, HUB, OUT, -1.0, 1.0)
    off = 180 * (per - 1) / n
    foot = LANDS[k][1] + 3.0
    outer, inner = bands(st, n, per, (x0 + x1) / 2, joined(*fixed_feet(k)), span(HUB, x0 - 2, x1 + 2) + [(x1 + 2, foot), (x0 - 2, foot)])
    return one(outer + inner + [bd.Rot(360 / n * i - off, 0, 0) * vane for i in range(per)])


def rear_inner_case():
    """Casing over stages 7 to 10: grooves for the vane segments, casing lands over the blades between them."""
    r0 = level(OUT, SPLIT)
    grooves = [p for k in FIXED for p in fixed_feet(k, 0.2)]
    body = turned(band(OUT, SPLIT, 1819, 0, 14), [(SPLIT, r0 + 2), (SPLIT + 9, r0 + 2), (SPLIT + 9, 346), (SPLIT, 346)],
                  [(1811, 305), (1819, 305), (1819, 336), (1811, 336)], radius=0.8, minus=grooves, sharp=[(SPLIT - 1, 1820, 300, 347)])
    return drill(drill(body, SPLIT, SPLIT + 9, 338.0, 7.0, 40), 1811, 1819, 330.0, 6.0, 40)


def rear_outer_case():
    """Outer casing of the rear stages: the wall of the bleed manifold, with eight bleed ports."""
    body = turned([(SPLIT, 383), (1622, 383), (1622, 388), (1740, 388), (1777, 369.5), (1800, 369.5), (1800, 395), (1792, 395), (1792, 375.5), (1779, 375.5), (1741, 394),
                   (1621, 394), (1621, 400), (SPLIT, 400)], radius=1.0, sharp=[(SPLIT - 1, 1623, 380, 401), (1791, 1801, 370, 396)])
    pad = one((radial_pin(1690, 380, 412, 62) + radial_pin(1690, 404, 412, 84)) - bd.Pos(1690, 0, 0) * bd.Rot(0, 90, 0) * bd.Cylinder(391, 200))
    body = body + around(pad, 8, 22.5)
    body = cut_row(body, radial_pin(1690, 370, 420, 48), 8, 22.5)
    return drill(drill(body, SPLIT, SPLIT + 9, 392.0, 6.0, 60), 1792, 1800, 383.0, 7.0, 60)


GROUP_R, GROUP_S, GROUP_V = "hp_compressor_rotor", "hp_compressor_stator", "variable_vane_gear"


def part(fn, *args):
    return [("part", fn.__name__, fn, *args)]


SPEC = [
    (GROUP_R, "hpc_spool_1_4", "nozzle_alloy", part(spool_front)),
    (GROUP_R, "hpc_disk_5", "nozzle_alloy", part(disk_5)),
    (GROUP_R, "hpc_spool_6_10", "nozzle_alloy", part(spool_rear)),
    (GROUP_R, "hpc_discharge_seal", "hot_alloy", part(discharge_seal)),
    (GROUP_R, "hpc_bore_tube", "polished_alloy", part(bore_tube)),
    *((GROUP_R, f"hpc_blade_{i}", "polished_steel", part(rotor_blade, i)) for i in range(1, 11)),
    (GROUP_R, "hpc_bolt_a", "fastener", part(bolt, *JOINT_A[:4])),
    (GROUP_R, "hpc_bolt_b", "fastener", part(bolt, *JOINT_B[:4])),
    (GROUP_S, "hpc_front_case_half", "cast_alloy", part(front_case)),
    (GROUP_S, "hpc_rear_inner_case", "hot_alloy", part(rear_inner_case)),
    (GROUP_S, "hpc_rear_outer_case", "cast_alloy", part(rear_outer_case)),
    *((GROUP_S, f"hpc_vane_{row}", "machined_steel", part(variable_vane, row)) for row in VARIABLE),
    *((GROUP_S, f"hpc_shroud_{row}", "cast_alloy", part(shroud, row)) for row in VARIABLE),
    *((GROUP_S, f"hpc_vane_segment_s{k}", "hot_alloy", part(fixed_segment, k)) for k in FIXED),
    *((GROUP_S, f"hpc_seal_land_{k}", "tube_bundle", part(land, k)) for k in range(10)),
    *((GROUP_V, f"vane_bushing_{row}", "dark_steel", part(bushing, row)) for row in VARIABLE),
    *((GROUP_V, f"vane_lever_{row}", "polished_steel", part(lever_arm, row)) for row in VARIABLE),
    *((GROUP_V, f"unison_ring_{row}", "machined_steel", part(unison_ring, row)) for row in VARIABLE),
]
REPEATS = {
    **{f"hpc_blade_{i}": (D.HPC_ROTOR[i][0], 0.0) for i in range(1, 11)},
    "hpc_front_case_half": (2, 0.0), "hpc_bolt_a": (JOINT_A[4], 0.0), "hpc_bolt_b": (JOINT_B[4], 0.0),
    **{f"{name}_{row}": (table(row)[0], phase(table(row)[0])) for row in VARIABLE for name in ("hpc_vane", "vane_bushing", "vane_lever")},
    **{f"hpc_vane_segment_s{k}": (D.HPC_STATOR[k][0] // per, 0.0) for k, per in FIXED.items()},
}
