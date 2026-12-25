"""Five-stage low pressure turbine, turbine rear frame, lobed mixer and exhaust plug of the E3. Axis +X, mm.

Airfoils, counts and gas path: CR-167956 (Figures 6 to 18, Table II). Disks with scalloped spacer arms, seals,
casing and clearance-control tubes are read from its Figure 6 and CR-168211 Figure 54; the frame, the 18-lobe
scalloped mixer and the plug from CR-168211 Figures 59 to 70 (about +-3 mm, the mixer +-10 mm).
"""
from math import cos, hypot, pi, sin

import build123d as bd

import e3_data as D
from e3_hot import bladed_disk, nozzle_segment, turbine_blade
from e3_hpc import part
from lib.airfoils import (around, axial_pin, band, bolt, drill, firtree, joined, level, lookup, one, radial_pin, shell_between, span, tooth, turned)

LO, LH = D.LPT_OUTER, D.LPT_HUB
# rotor stages: disk centre, rim half width, slot bottom and post top, web foot, bore bulb (r0, r1, half width), arm radius
STAGE = {1: (2491.0, 13.0, 306.0, 322.0, (234, 252, 7.0)), 2: (2590.9, 13.0, 327.0, 342.0, (236, 252, 10.0)),
         3: (2692.8, 14.0, 346.0, 361.0, (261, 278, 11.0)), 4: (2799.3, 14.0, 352.0, 367.0, (257, 275, 12.0)), 5: (2906.2, 17.0, 341.0, 356.0, (255, 275, 12.5))}
JOINTS = {1: (2541.0, 289.0), 2: (2642.0, 310.0), 3: (2746.0, 328.0), 4: (2852.0, 325.0)}   # spacer flanges behind stages 1 to 4
FLANGE = 5.0                                                 # thickness of one spacer flange


def tree(i):
    _, _, r0, r1, _ = STAGE[i]
    return firtree(r1, r0, 0.62 * 2 * pi * r0 / D.LPT[f"r{i}"][1])


def lpt_disk(i):
    """Disk with fir-tree slots, bore bulb and the spacer arms to its neighbours; the seal teeth stand on the arms."""
    x, half, r0, r1, (b0, b1, bulb) = STAGE[i]
    rim = r0 - 5
    polygons = [[(x - bulb, b0), (x + bulb, b0), (x + bulb, b1), (x + 2.6, b1 + bulb), (x + 2.2, rim - 17), (x + half, rim - 7), (x + half, rim), (x - half, rim),
                 (x - half, rim - 7), (x - 2.2, rim - 17), (x - 2.6, b1 + bulb), (x - bulb, b1)]]
    sharp = []
    if i in JOINTS:                                          # rear arm and its flange
        xf, rf = JOINTS[i]
        polygons += [[(x + 6, rim - 9), (x + half, rim - 7), (xf - FLANGE, rf + 12), (xf, rf + 12), (xf, rf - 10), (xf - FLANGE, rf - 10), (xf - FLANGE, rf + 7),
                      (x + half - 2, rim - 13)]]
        sharp.append((xf - FLANGE - 1, xf + 1, rf - 11, rf + 13))
        for k in (0, 1):                                     # two seal teeth under the next nozzle
            xt = (x + half + xf) / 2 + 4 + 11 * k
            base = rim - 7 + (rf + 12 - rim + 7) * (xt - x - half) / (xf - FLANGE - x - half)
            polygons.append(tooth(xt, base, base + 9, 2.4))
    if i - 1 in JOINTS:                                      # front arm
        xf, rf = JOINTS[i - 1]
        gap = CONE if i - 1 == 3 else 0.0
        polygons += [[(x - 6, rim - 9), (x - half, rim - 7), (xf + gap + FLANGE, rf + 12), (xf + gap, rf + 12), (xf + gap, rf - 10), (xf + gap + FLANGE, rf - 10),
                      (xf + gap + FLANGE, rf + 7), (x - half + 2, rim - 13)]]
        sharp.append((xf + gap - 1, xf + gap + FLANGE + 1, rf - 11, rf + 13))
    body = bladed_disk(polygons, (x - half, x + half, rim, r1), tree(i), D.LPT[f"r{i}"][1], radius=1.5, sharp=sharp)
    for k in (i, i - 1):
        if k in JOINTS:
            xf, rf = JOINTS[k]
            xf += CONE if k == 3 and k == i - 1 else 0.0
            body = drill(body, xf - FLANGE if k == i else xf, xf if k == i else xf + FLANGE, rf, 6.0, 48)
    return body


CONE = 5.0                                                   # the drive cone's flange, clamped in joint 3


def drive_cone():
    """Cone that carries the rotor from joint 3 to the LP shaft hub, and the housing of bearing No. 4."""
    x, r = JOINTS[3]
    body = turned([(x, r - 10), (x + CONE, r - 10), (x + CONE, r + 12), (x, r + 12)], [(x, r - 10), (x + CONE, r - 10), (2700, 240), (2676, 200), (2650, 172), (2650, 150),
                   (2642, 150), (2642, 174), (2670, 205), (2693, 243)], [(2642, 72), (2650, 72), (2650, 160), (2642, 160)],
                  [(2552, 72), (2650, 72), (2650, 80), (2552, 80)], [(2598, 78), (2606, 78), (2604, 98), (2548, 110), (2548, 124), (2505, 124), (2505, 110), (2542, 110),
                                                                     (2598, 96)],
                  [(2648, 62.1), (2724, 62.1), (2724, 75.9), (2648, 75.9)], radius=1.2, sharp=[(x - 1, x + CONE + 1, r - 11, r + 13)])
    return drill(body, x, x + CONE, r, 6.0, 48)


def lpt_blade(i):
    """Blade with a fir-tree root and an interlocking tip shroud that carries two seal teeth."""
    _, n, x, rows = D.LPT[f"r{i}"]
    xc, half, *_ = STAGE[i]
    x0, x1 = xc - half - 1.0, xc + half + 1.0
    if i < 5:
        x0, x1 = xc - 16.5, xc + 16.5
    top = [band(LO, xc - 14, xc + 14, 0, 2.2)]
    top += [[(xt - 1.3, level(LO, xt) + 1), (xt + 1.3, level(LO, xt) + 1), (xt + 0.4, level(LO, xt) + 8), (xt - 0.4, level(LO, xt) + 8)] for xt in (xc - 8, xc + 7)]
    return turbine_blade(rows, n, xc, LH, LO, (x0, x1), 2.6, tree(i), half - 0.3, 0.0, wings=0.0, shroud=[joined(*top)])


GROOVE = 9.0                                                 # radial depth of the shroud seal cavity


def lpt_nozzle(i):
    """Nozzle segment of six vanes (stage 1: four) with casing hooks and an inner seal box."""
    _, n, x, rows = D.LPT[f"s{i}"]
    before = 2413.0 if i == 1 else STAGE[i - 1][0] + 19.0
    after = STAGE[i][0] - 19.0
    r0, r1 = level(LO, before + 3), level(LO, after - 5)
    hooks = [[(before, r0 + 2), (before + 4, r0 + 2), (before + 4, r0 + 13), (before, r0 + 13)],
             [(after - 4, r1 + 1), (after, r1 + 1), (after, r1 + 14), (after - 4, r1 + 14)]]
    inner = []
    if i > 1:                                                # seal box down to the teeth on the spacer arms
        a, b = STAGE[i - 1][0], STAGE[i][0]
        land = seal_radius(i)
        m = (a + b) / 2 + 3
        inner = [[(m - 9, level(LH, m) - 1), (m + 9, level(LH, m) - 1), (m + 9, land + 7), (m + 13, land + 4), (m + 13, land + 3), (m - 13, land + 3), (m - 13, land + 4),
                  (m - 9, land + 7)]]
        hub0, hub1 = a + 19.5, b - 19.5
    else:
        hub0, hub1 = 2413.0, STAGE[1][0] - 18.5
        inner = [[(2440, 325), (2447, 326), (2447, 298), (2440, 298)]]
    per = 4 if i == 1 else 6
    return nozzle_segment(rows, n, per, x, LH, LO, ((before, after, 3.0), (hub0, hub1, 3.0)), hooks, inner)


def seal_radius(i):
    """Land radius over the two teeth between stages i-1 and i."""
    x, half, r0, _, _ = STAGE[i - 1]
    xf, rf = JOINTS[i - 1]
    rim = r0 - 5
    tops = [rim - 7 + (rf + 12 - rim + 7) * ((x + half + xf) / 2 + 4 + 11 * k - x - half) / (xf - FLANGE - x - half) + 9 for k in (0, 1)]
    return max(tops) + 0.6


def seal_land(i):
    m = (STAGE[i - 1][0] + STAGE[i][0]) / 2 + 3
    r = seal_radius(i)
    return turned([(m - 13, r), (m + 13, r), (m + 13, r + 3), (m - 13, r + 3)], radius=0)


def shroud_land(i):
    """Honeycomb ring over the shroud teeth of a rotor, backed by its carrier."""
    x = STAGE[i][0]
    line = band(LO, x - 15, x + 15, 8.6, 13.5)
    return turned(line, radius=0)


CASE_LINE = [(2338.0, 397.0), (2362.0, 400.0), (2400.0, 418.0), (2440.0, 440.0), (2475.0, 461.0), (2520.0, 482.0), (2580.0, 509.0), (2640.0, 540.0), (2700.0, 566.0),
             (2760.0, 592.0), (2800.0, 602.0), (2850.0, 611.0), (2925.0, 615.0), (2946.0, 615.0)]


def lpt_case():
    """Casing with a rail inside for each nozzle hook and shroud seal, a flange at each end and the tube rails outside."""
    polygons = [band(CASE_LINE, 2338, 2946, 0, 5), [(2338, 397), (2347, 397), (2347, 428), (2338, 428)], [(2937, 614), (2946, 614), (2946, 642), (2937, 642)]]
    for i in range(1, 6):
        before = 2413.0 if i == 1 else STAGE[i - 1][0] + 19.0
        x = STAGE[i][0]
        for a, b, lo in ((before + 4.2, before + 8.2, level(LO, before + 6) + 6), (x - 18.8, x - 15.2, level(LO, x - 17) + 6)):
            polygons.append([(a, lo), (b, lo), (b, level(CASE_LINE, b) + 2), (a, level(CASE_LINE, a) + 2)])
        polygons.append(band(LO, x - 16, x + 15, 13.7, 16.7))   # backs the shroud seal
    body = turned(*polygons, radius=0.5, sharp=[(2337, 2348, 396, 429), (2936, 2947, 613, 643)])
    return drill(drill(body, 2338, 2347, 419.0, 7.0, 72), 2937, 2946, 632.0, 7.0, 90)


def cooling_tube(i):
    """One ring of the clearance-control tubes round the casing."""
    x = 2380.0 + 46.0 * i
    r = level(CASE_LINE, x) + 5 + 14
    body = turned([(x - 5, r - 2), (x - 2, r - 5), (x + 2, r - 5), (x + 5, r - 2), (x + 5, r + 2), (x + 2, r + 5), (x - 2, r + 5), (x - 5, r + 2)], radius=0)
    return body


TUBES = 12


def tube_header():
    """Axial supply duct that feeds the tube rings: one on each side of the casing."""
    tubes = [(2380.0 + 46.0 * i, level(CASE_LINE, 2380.0 + 46.0 * i) + 5 + 14) for i in range(TUBES)]
    pts = [(x, r + 17) for x, r in tubes]
    path = [(pts[0][0] - 18, pts[0][1] - 6), *pts, (pts[-1][0] + 20, pts[-1][1] + 1)]
    plate = bd.make_face(bd.Polyline(*[(x, r + 8.9) for x, r in path], *[(x, r - 8.9) for x, r in reversed(path)], close=True))
    return one(bd.Pos(0, 0, -17) * bd.extrude(plate, amount=34) + [radial_pin(x, r + 5.05, r + 17, 8) for x, r in tubes])


# ---- transition duct, rear frame, exhaust -----------------------------------------------------------------------------

def transition_duct():
    """Outer wall of the duct from the HP turbine exit to the stage 1 nozzle."""
    return turned(band(LO, 2341, 2412.6, 0, 3), [(2400, 400), (2403, 401), (2403, 418), (2400, 416.5)], radius=0)


def transition_hub():
    """Inner wall of the transition duct, with the land of the aft balance seal and the seat of the stage 1 nozzle."""
    return turned(band(LH, 2345, 2412.6, 0, -3), [(2404, 319), (2408, 320), (2408, 262), (2402, 240), (2402, 232.6), (2380, 232.6), (2380, 237), (2397, 237), (2404, 263)],
                  [(2406, 297), (2440, 299), (2440, 316), (2436, 316), (2436, 303), (2406, 301)], radius=0)


SHELL = [(2946.0, 594.0), (2965.0, 599.0), (3000.0, 611.0), (3050.0, 625.0), (3100.0, 636.0), (3130.0, 640.0)]        # frame outer flowpath
CORE = [(2930.0, 366.0), (2960.0, 374.0), (3000.0, 387.0), (3060.0, 402.0), (3130.0, 414.0), (3190.0, 421.0)]          # frame inner flowpath


def rear_frame():
    """Turbine rear frame: casing ring, hub box and twelve airfoil struts leaned to the tangent, with the cone to the No. 5 bearing."""
    case = turned(band(SHELL, 2946, 3130, 0, 5), [(2946, 594), (2955, 594), (2955, 642), (2946, 642)], [(3121, 636), (3130, 636), (3130, 664), (3121, 664)],
                  band(SHELL, 2985, 2991, 0, 20), band(SHELL, 3080, 3086, 0, 20), radius=0.8, sharp=[(2945, 2956, 593, 643), (3120, 3131, 640, 665)])
    hub = turned(band(CORE, 2946, 3190, 0, -4), [(2968, 378), (2974, 380), (2974, 300), (2968, 300)], [(3098, 408), (3104, 409), (3104, 330), (3098, 330)],
                 [(2976, 294), (2931, 236), (2850, 188), (2735, 128), (2735, 105.65), (2676, 105.65), (2676, 116), (2726, 116), (2726, 134),
                                                                      (2845, 196), (2925, 243), (2968, 301)], [(3180, 416), (3190, 418), (3190, 396), (3180, 396)],
                 radius=0.8, sharp=[(2945, 3191, 380, 425)])
    strut = strut_blade([(2946, 3185, 395), (2955, 3120, 520), (2965, 3078, 632)], 15.0)
    trim = turned(span(CORE, 2930, 3189, -2) + span(SHELL, 2930, 3130, 2.5)[::-1], radius=0)
    body = one(case + hub + around(one(strut & trim), 12))
    return drill(drill(drill(body, 2946, 2955, 632.0, 7.0, 90), 3121, 3130, 655.0, 6.0, 72), 3180, 3190, 402.0, 6.0, 36)


def strut_blade(chords, thick):
    """Symmetrical strut airfoil through [(leading edge x, trailing edge x, r)]."""
    from lib.airfoils import airfoil, centroid, thickness
    stations = []
    for x0, x1, r in chords:
        c = x1 - x0
        half = thickness(thick / c, 0.35, 3.0 / c, 6.0, 14)
        loop = [(s * c, t * c) for s, t in half[::-1]] + [(s * c, -t * c) for s, t in half[1:]]
        cx, _ = centroid(loop)
        stations.append(([(u - cx, w) for u, w in loop], (x0 + cx, r), (1, 0)))
    return airfoil(stations, nose=0)


LOBES = 18


MIXER_LINE = [(3139.0, 643.5, 643.5), (3150.0, 645.5, 642.5), (3190.0, 667.0, 635.0), (3230.0, 689.0, 619.0), (3300.0, 720.0, 589.0), (3370.0, 742.0, 558.0),
              (3440.0, 761.0, 530.0), (3510.0, 779.0, 511.0)]            # x, crest and valley radius; starts inside the flange bolts


def mixer():
    """Scalloped 18-lobe mixer: core gas leaves through the crests, fan air through the valleys. The lobes have
    near-radial side walls, cut back to x = 3375 between crest and valley so the streams meet gradually."""
    crest, valley = ([(x, r[i]) for x, *r in MIXER_LINE] for i in (0, 1))
    around_lobe, along = 28, 9

    def point(i, j, wall):
        def flat(s, x):
            """Contour in the plane at x: s runs 0..2 from one valley to the next."""
            t = s if s <= 1 else 2 - s                        # 0 in the valley, 1 on the crest
            a, b = lookup(crest, x, 1), lookup(valley, x, 1)
            lift = min(1.0, (a - b) / 160)                    # side walls steepen as the lobes grow
            turn = t + 0.86 * lift * sin(2 * pi * t) / (2 * pi)
            angle = (pi / LOBES) * (turn if s <= 1 else 2 - turn)
            r = (a + b) / 2 - (a - b) / 2 * cos(pi * t)
            return r * cos(angle), r * sin(angle)
        s = 2 * i / around_lobe
        end = 3375 + (80 if s < 0.5 or s > 1.5 else 129) * (1 + cos(2 * pi * s)) / 2
        x = 3139 + (end - 3139) * j / (along - 1)
        y, z = flat(s, x)
        if wall:
            (y0, z0), (y1, z1) = flat((s - 0.01) % 2, x), flat((s + 0.01) % 2, x)
            if s < 0.01:
                y0, z0 = y1, -z1
            n = hypot(y1 - y0, z1 - z0)
            y, z = y - wall * (z1 - z0) / n, z + wall * (y1 - y0) / n
        return x, y, z

    def loops(wall):
        out = []
        for j in range(along):
            loop = []
            for k in range(LOBES):
                a = 2 * pi / LOBES * k
                for i in range(around_lobe):
                    x, y, z = point(i, j, wall)
                    loop.append((x, y * cos(a) - z * sin(a), y * sin(a) + z * cos(a)))
            out.append(loop)
        return out
    return shell_between(loops(0.0), loops(3.0))


def mixer_flange():
    """Ring the lobes are welded to (left as a joint: the kernel stalls on uniting the two)."""
    return drill(turned([(3130, 640), (3139, 640), (3139, 664), (3130, 664)], radius=0), 3130, 3139, 655.0, 6.0, 72)


def plug():
    """Hollow exhaust plug bolted to the frame hub, its skin turned from a spline: no facets."""
    skin = [(3190, 421), (3250, 430), (3330, 427), (3420, 408), (3500, 380), (3600, 336), (3700, 284), (3800, 224), (3900, 160), (4000, 104), (4085, 72)]

    def curve(x0, x1, wall, n=24):
        return bd.Edge.make_spline([bd.Vector(x, lookup(skin, x, 1) - wall) for x in (x0 + (x1 - x0) * i / n for i in range(n + 1))])
    outer, inner = curve(3190, 4085, 0.0), curve(4060, 3198, 3.0)
    ends = [outer @ 1, (4085, 60), (4060, 62), inner @ 0], [inner @ 1, (3198, 396), (3190, 396), outer @ 0]
    wire = bd.Wire([outer, *bd.Polyline(*ends[0]).edges(), inner, *bd.Polyline(*ends[1]).edges()])
    # drill() would compare volumes, and on this spline body their error exceeds the 36 small holes
    return one(bd.revolve(bd.Face(wire), bd.Axis.X) - around(axial_pin(3189.5, 3198.5, 402.0, 6.4), 36))


def vent_tube():
    """Centre vent tube of the sumps, running out through the plug."""
    return turned([(2733, 36), (4680, 36), (4680, 40), (2738, 40), (2738, 60), (2733, 60)], [(4060, 39), (4090, 39), (4090, 59.8), (4060, 59.8)], radius=0)


GROUP_L, GROUP_X = "lp_turbine", "rear_frame_and_exhaust"
SPEC = [
    *((GROUP_L, f"lpt_disk_{i}", "hot_alloy", part(lpt_disk, i)) for i in range(1, 6)),
    (GROUP_L, "lpt_drive_cone", "dark_steel", part(drive_cone)),
    *((GROUP_L, f"lpt_blade_{i}", "hot_alloy", part(lpt_blade, i)) for i in range(1, 6)),
    *((GROUP_L, f"lpt_nozzle_{i}", "nozzle_alloy", part(lpt_nozzle, i)) for i in range(1, 6)),
    *((GROUP_L, f"lpt_seal_land_{i}", "tube_bundle", part(seal_land, i)) for i in range(2, 6)),
    *((GROUP_L, f"lpt_shroud_land_{i}", "tube_bundle", part(shroud_land, i)) for i in range(1, 6)),
    (GROUP_L, "lpt_case", "cast_alloy", part(lpt_case)),
    (GROUP_L, "lpt_transition_duct", "hot_alloy", part(transition_duct)),
    (GROUP_L, "lpt_transition_hub", "hot_alloy", part(transition_hub)),
    *((GROUP_L, f"lpt_cooling_tube_{i + 1}", "polished_alloy", part(cooling_tube, i)) for i in range(TUBES)),
    (GROUP_L, "lpt_cooling_header", "polished_alloy", part(tube_header)),
    *((GROUP_L, f"lpt_bolt_{i}", "fastener", part(bolt, x - FLANGE, x + FLANGE + (CONE if i == 3 else 0.0), r, 6.0)) for i, (x, r) in JOINTS.items()),
    (GROUP_L, "lpt_case_bolt_front", "fastener", part(bolt, 2329.0, 2347.0, 419.0, 7.0)),
    (GROUP_L, "lpt_case_bolt_rear", "fastener", part(bolt, 2937.0, 2955.0, 632.0, 7.0)),
    (GROUP_X, "turbine_rear_frame", "cast_alloy", part(rear_frame)),
    (GROUP_X, "mixer", "nozzle_alloy", part(mixer)),
    (GROUP_X, "mixer_flange", "nozzle_alloy", part(mixer_flange)),
    (GROUP_X, "exhaust_plug", "hot_alloy", part(plug)),
    (GROUP_X, "centre_vent_tube", "polished_alloy", part(vent_tube)),
    (GROUP_X, "plug_bolt", "fastener", part(bolt, 3180.0, 3198.0, 402.0, 6.0)),
    (GROUP_X, "mixer_bolt", "fastener", part(bolt, 3121.0, 3139.0, 655.0, 6.0)),
]
REPEATS = {
    **{f"lpt_blade_{i}": (D.LPT[f"r{i}"][1], 0.0) for i in range(1, 6)},
    **{f"lpt_nozzle_{i}": (D.LPT[f"s{i}"][1] // (4 if i == 1 else 6), 0.0) for i in range(1, 6)},
    **{f"lpt_bolt_{i}": (48, 0.0) for i in JOINTS},
    "lpt_cooling_header": (2, 90.0), "lpt_case_bolt_front": (72, 0.0), "lpt_case_bolt_rear": (90, 0.0), "plug_bolt": (36, 0.0), "mixer_bolt": (72, 0.0),
}
