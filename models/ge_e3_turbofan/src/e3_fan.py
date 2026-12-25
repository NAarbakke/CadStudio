"""Fan, quarter-stage booster, fan frame, sumps, bearings and LP shaft of the E3. Axis +X, mm.

Airfoils and counts: CR-165148 Appendices B to F (32 shrouded fan blades, 60 stage 1 vanes, 56 booster blades, 64
swept inner vanes, 34 bypass vanes of five shapes). Rotor, frame and sump shapes: its Figures 2 to 5 and CR-168211
Figures 3 and 20 (about +-5 mm). Bearings: CR-167871 (boundary sizes and element counts).
"""
from math import hypot, pi, radians, tan

import build123d as bd

import e3_data as D
from e3_hpc import part
from e3_lpt import strut_blade
from lib.airfoils import (airfoil, arc_of, around, axial_pin, band, bands, between, bolt, compressor_section, compressor_stations, cut_row, dovetail, drill, fit_skew,
                          level, lookup, one, prism, ring, sector, set_rim, span, tooth, turned)

# ---- gas path (x, r) --------------------------------------------------------------------------------------------
HUB = [(-30.0, 341.0), (0.0, 360.0), (60.0, 398.0), (120.0, 436.0), (185.0, 480.0), (210.0, 492.0), (235.0, 501.0), (305.0, 517.0), (330.0, 521.0), (390.0, 531.0),
       (410.0, 533.0), (450.0, 525.0), (500.0, 498.0), (530.0, 480.0), (565.0, 448.0), (600.0, 418.0), (650.0, 370.0), (700.0, 315.0), (750.0, 272.0), (800.0, 240.0),
       (850.0, 215.0), (900.0, 198.0), (945.0, 188.0)]
FAN_CASE = [(-300.0, 1058.5), (0.0, 1058.0), (190.0, 1055.0), (320.0, 1041.0), (450.0, 1034.0), (700.0, 1033.0), (960.0, 1033.0)]
FAN_TIP = 1.5                                                # blade tip clearance as drawn
# splitter island over the booster: its inner wall, and the inner wall of the bypass duct over the core inlet
ISLAND_IN = [(212.0, 667.0), (250.0, 666.0), (305.0, 670.0), (330.0, 670.5), (450.0, 670.0), (600.0, 672.0), (700.0, 677.0), (842.0, 684.0)]
ISLAND_OUT = [(212.0, 667.0), (225.0, 674.0), (250.0, 681.0), (300.0, 690.0), (400.0, 697.0), (600.0, 697.0), (700.0, 693.0), (842.0, 685.0)]
CORE_TOP = [(558.0, 597.0), (585.0, 607.0), (650.0, 616.0), (780.0, 632.0), (950.0, 645.0)]        # bypass duct floor
CORE_IN = [(558.0, 597.0), (585.0, 572.0), (650.0, 530.0), (700.0, 500.0), (800.0, 440.0), (900.0, 395.0), (945.0, 377.0)]   # core duct roof


# ---- fan rotor ---------------------------------------------------------------------------------------------------

JOINT_F, JOINT_G = (90.0, 112.0, 150.0, 12.0, 32), (174.0, 190.0, 334.0, 9.0, 48)     # to the fan shaft; to the booster
FAN_X = (4.0, 166.0)                                         # disk rim
FAN_SLOT = (318.0, 352.0)                                    # slot bottom, post top
FAN_SKEW = 10.0                                              # dovetail slots staggered 10 degrees (CR-165148)
MIDSPAN = 0.55                                               # part-span shroud height, fraction of the blade


def fan_slot(clear=0.0):
    pitch = 2 * pi * 335 / 32
    return dovetail(FAN_SLOT[1], FAN_SLOT[0], 0.50 * pitch, 0.76 * pitch, clear)


def fan_blade():
    """Solid titanium blade with part-span shrouds, platform and axial dovetail."""
    n, rows = D.FAN
    st = compressor_stations(rows, -1, None, 330.0, 1064.0, 13, 0.008, D.FAN_Z)
    # one cone each: it runs inside the platform at the hub, and the case is straight over the blade
    blade = between(st, [(-10, 353.5), (187, 481.0)], [(0, 1058.0), (190, 1055.0)], -3.0, -FAN_TIP)
    # platform angle: only the airfoil points near the platform's own height count (the hub rises 120 mm over the chord)
    near = [([p for p in loop if abs(y - level(HUB, x + p[0])) < 12], (x, y), u) for loop, (x, y), u in compressor_stations(rows, -1, None, 330.0, 500.0, 30, 0.008, D.FAN_Z)]
    skew, shift, _ = fit_skew([s for s in near if s[0]], n, D.FAN_Z)
    x0, x1 = -14.0, 180.0
    platform = sector(band(HUB, x0, x1, 0, -5), n, skew, 0.6, D.FAN_Z, shift)
    root = prism([(z, 480.0 if y == FAN_SLOT[1] else y) for z, y in fan_slot()], FAN_X[0], FAN_X[1], -FAN_SKEW, D.FAN_Z)
    root = root & arc_of([(0, 300), (170, 300)] + span(HUB, 0, 170, -2.5)[::-1], 20)
    # shroud wings: plates across the passage, meeting their neighbours on an angled face
    r = level(HUB, 80) + MIDSPAN * (1054 - level(HUB, 80))
    v = [lookup(sorted(rows), r / 10, k) for k in range(1, 7)]
    lean = -v[3]
    wing = sector([(D.FAN_Z - 26, r - 5), (D.FAN_Z + 26, r - 3), (D.FAN_Z + 26, r + 3), (D.FAN_Z - 26, r + 5)], n, lean + 90 - 62, 0.25, D.FAN_Z, 0)
    return one(blade + platform + root + wing)


def fan_disk():
    """Ring disk with angled dovetail slots, the front seal arm and the rear flanges to the shaft and booster."""
    body = turned([(5, 222), (165, 222), (166, 300), (166, 315), (4, 315), (4, 300)],
                  [(8, 236), (6, 215), (14, 196), (30, 181), (52, 172), (90, 170), (90, 130), (100, 130), (100, 178), (56, 180), (36, 189), (24, 200), (17, 216), (20, 236)],
                  [(150, 296), (182, 296), (182, 350), (174, 350), (174, 314), (150, 314)],
                  radius=3.0, sharp=[(3, 183.5, 295, 353), (89, 101, 129, 179)])
    body = drill(drill(body, 90, 100, *JOINT_F[2:]), 174, 182, *JOINT_G[2:])
    rim = turned([(4, 315), (166, 315), (166, FAN_SLOT[1]), (4, FAN_SLOT[1])], radius=0)
    return set_rim(body, cut_row(rim, prism(fan_slot(0.2), 3, 167, -FAN_SKEW, D.FAN_Z), 32), 315.0)


def spinner():
    """Conical spinner, 32 degrees half angle, bolted ahead of the fan disk."""
    tip, base = -570.0, -18.0
    r1 = level(HUB, base)
    nose = [(tip, 0.0), (tip + 4, 9.0), (tip + 14, 18.5), (tip + 40, 36.5), (base - 120, r1 - 120 * tan(radians(32)) + 6), (base - 60, r1 - 34), (base, r1)]
    skin = [*nose, (base, r1 - 4), (base - 60, r1 - 38.5), (base - 120, r1 - 120 * tan(radians(32)) + 1), (tip + 44, 33.0), (tip + 24, 18.0), (tip + 16, 0.0)]
    seat = [(base - 6, 316), (4, 303), (4, 311), (base, 326), (base, r1 - 2), (base - 6, r1 - 6)]     # down to the disk face
    return turned(skin, seat, radius=0)


# ---- the booster stage -------------------------------------------------------------------------------------------

BOOST_X, BOOST_RIM, BOOST_GROOVE = 359.0, 519.0, (9.0, 14.0)


def stator_1():
    """Four of the 60 vanes behind the fan hub, between the splitter island and an inner shroud ring."""
    n, rows = D.STATOR1
    st = compressor_stations(rows, 1, None, 492, 676, 11, 0.01, D.STATOR1_Z)
    vane = between(st, HUB, ISLAND_IN, -1.5, 1.5)
    per = 4
    off = 180 * (per - 1) / n
    outer, inner = bands(st, n, per, D.STATOR1_Z, band(ISLAND_IN, 222, 312, 0, 4), span(HUB, 224, 310) + [(310, 500), (300, 498), (240, 487), (224, 486)])
    return one(outer + inner + [bd.Rot(360 / n * i - off, 0, 0) * vane for i in range(per)])


def stator_1_land():
    return turned([(240, 474), (300, 474), (300, 498), (240, 487)], radius=0)


def booster_blade():
    n, rows = D.BOOSTER
    st = compressor_stations(rows, -1, None, 512, 676, 11, 0.012, D.BOOSTER_Z)
    x0, x1 = 328.0, 392.0
    blade = between(st, HUB, ISLAND_IN, -1.5, -0.8)
    skew, shift, _ = fit_skew([s for s in st if s[1][1] < 540], n, BOOST_X)
    platform = sector(band(HUB, x0, x1, 0, -3), n, skew, 0.4, BOOST_X, shift)
    neck, tang = BOOST_GROOVE
    top = level(HUB, BOOST_X) - 1
    root = sector([(BOOST_X - neck, top), (BOOST_X - neck, 515), (BOOST_X - tang, 509), (BOOST_X - tang, 500), (BOOST_X + tang, 500), (BOOST_X + tang, 509),
                   (BOOST_X + neck, 515), (BOOST_X + neck, top)], n, skew, 0.4, BOOST_X, shift)
    return one(blade + platform + root)


def booster_spool():
    """Drum cone from the fan disk to the booster rim, with two seal teeth under stator 1."""
    neck, tang = (v + 0.25 for v in BOOST_GROOVE)
    groove = [(BOOST_X - neck, BOOST_RIM + 1), (BOOST_X - neck, 515), (BOOST_X - tang, 509), (BOOST_X - tang, 499.5), (BOOST_X + tang, 499.5), (BOOST_X + tang, 509),
              (BOOST_X + neck, 515), (BOOST_X + neck, BOOST_RIM + 1)]
    body = turned([(340, 484), (378, 484), (378, BOOST_RIM), (340, BOOST_RIM)], [(355, 432), (363, 432), (363, 490), (355, 490)], [(348, 422), (370, 422), (370, 436), (348, 436)],
                  [(182, 322), (190, 322), (190, 350), (218, 446), (300, 463), (342, 488), (342, 497), (296, 469.5), (211, 453), (182, 350)],
                  tooth(258, 460, 473.4, 3.5), tooth(280, 465, 473.4, 3.5), radius=1.5, minus=[groove],
                  sharp=[(339, 379, 498, 521), (181, 191, 320, 351), (250, 290, 455, 475)])
    return drill(body, 182, 190, *JOINT_G[2:])


# ---- fan frame ----------------------------------------------------------------------------------------------------

def swept_vane(a, b, sections):
    """Stations of the inner outlet guide vanes: sections normal to the swept span axis from hub point a to tip point b,
    each an (axis height, loop) with its chord across the span direction."""
    length = hypot(b[0] - a[0], b[1] - a[1])
    sx, sy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
    return [(loop, (a[0] + sx * h, a[1] + sy * h), (sy, -sx)) for h, loop in sections]


def inner_vane():
    """Swept outlet guide vane in the core inlet, behind the booster (64; swept 60 degrees)."""
    n, rows = D.INNER_OGV
    rows, sections = sorted(rows), []
    for i in range(12):
        h = -3.7 + 18.1 * i / 11
        c, b1, b2, xi, tc, xt = (lookup(rows, h, k) for k in range(1, 7))
        sections.append((10 * h, compressor_section(10 * c, xi, b1, b2, tc, xt / 100, 0.012)))
    vane = airfoil(swept_vane((478.0, 510.0), (582.0, 570.0), sections))
    return one(vane & arc_of(span(HUB, 380, 640) + span(ROOF, 380, 640)[::-1], 12))


ROOF = [(380.0, 640.0), (530.0, 618.0), (558.0, 597.0), (585.0, 572.0), (650.0, 530.0)]             # core duct roof, carried ahead of its lip


def bypass_vane(kind):
    """One of the five bypass vane shapes: trailing edges on one plane, exit angles turned to pass the pylon."""
    exits, _ = D.BYPASS_EXIT[kind]
    st = []
    rows = [(r, c, b1, b2, xi + (b2 - base) * 0.35, tc) for (r, c, xi, tc, b1), b2, base in zip(D.BYPASS_VANE, exits, D.BYPASS_EXIT["3"][0])]
    for i in range(11):
        r = 60.0 + (104.4 - 60.0) * i / 10
        c, b1, b2, xi, tc = (lookup(rows, r, k) for k in range(1, 6))
        loop = compressor_section(10 * c, xi, b1, b2, tc, 0.42, 0.012)
        st.append((loop, (948.0 - max(u for u, _ in loop), 10 * r), (1, 0)))
    return between(st, CORE_TOP, FAN_CASE)


def vane_row(kind):
    """The vanes of one shape, in their places round the duct (vane 1 at the top, numbered clockwise from ahead)."""
    _, places = D.BYPASS_EXIT[kind]
    return [360 / D.BYPASS_VANES * (k - 1) for k in places]


def fan_case():
    """Fan case: abradable-lined barrel over the blades, wound containment and a flange at each end."""
    line = span(FAN_CASE, -250, 950)
    body = turned(line + [(950, 1041), (320, 1050), (200, 1066), (-250, 1068)], [(-250, 1062), (-240, 1062), (-240, 1092), (-250, 1092)],
                  [(940, 1035), (950, 1035), (950, 1072), (940, 1072)], *[[(x, 1042), (x + 8, 1042), (x + 8, 1072), (x, 1072)] for x in (712, 742)], radius=1.0,
                  sharp=[(-251, 951, 1000, 1093)])
    return drill(body, -250, -240, 1082.0, 9.0, 60)                                     # joint to the inlet


def containment():
    """Dry-wound containment blanket over the fan blades between two rings."""
    return turned([(-215, 1068.2), (185, 1066.8), (200, 1066.6), (200, 1104), (185, 1112), (-200, 1112), (-215, 1104)], radius=0)


def splitter_island():
    """Splitter over the booster: divides the fan hub flow from the bypass. The bypass vanes run through its tail and
    carry it."""
    nose = [(212, 667), (225, 674), (250, 681), (300, 690), (400, 697), (600, 697), (700, 693), (842, 685), (842, 683.5), (700, 678), (600, 672), (450, 670), (330, 670.5),
            (314.5, 670.6), (314.5, 675), (219.5, 672.0), (219.5, 666.8)]
    body = turned(nose, radius=0)
    for kind in D.BYPASS_EXIT:
        vane = bypass_vane(kind) & arc_of([(600, 640), (960, 640), (960, 720), (600, 720)], 20)
        body = body - [bd.Rot(a, 0, 0) * vane for a in vane_row(kind)]
    return one(body)


STRUTS = 8


def frame_core():
    """Fan frame core: splitter lip, duct walls, eight struts across the core inlet and the wheel ribs between the walls."""
    roof = CORE_IN + [(945, 397), (937, 397), (937, 385), (900, 402), (800, 447), (700, 507.5), (650, 538), (590, 577), (573, 595), (590, 601), (650, 609.5), (780, 626),
                      (950, 639), (950, 645), (780, 632), (650, 616), (585, 607)]
    ribs = [[(653, 535), (659, 531), (659, 612), (653, 612)], [(792, 449), (798, 446), (798, 630), (792, 630)], [(937, 390), (943, 390), (943, 640), (937, 640)]]
    shell = turned(roof, radius=0)
    for r in ribs:
        shell = shell + turned(r, radius=0)
    for x, r, d, n in ((656, 575, 34, 24), (795, 545, 60, 24), (940, 520, 80, 24)):           # lightening holes
        shell = cut_row(shell, axial_pin(x - 8, x + 8, r, d), n, 180 / n)
    hub = turned(span(HUB, 412, 945) + [(945, 182), (900, 192), (850, 209), (800, 233.5), (750, 264), (700, 307), (650, 361), (600, 409), (565, 439), (530, 470.5), (500, 488.5),
                                        (450, 515), (412, 523)], [(668, 345), (675, 337), (675, 258), (668, 258)], radius=0)
    strut = strut_blade([(690, 948, 200), (655, 948, 440), (604, 948, 600)], 24.0)
    strut = one(strut & turned(span(HUB, 540, 944.9, -4) + span(ROOF_2, 540, 944.9, 4)[::-1], radius=0))
    return drill(one(shell + hub + around(strut, STRUTS, 180 / STRUTS)), 668, 675, 272.0, 8.0, 40)


ROOF_2 = [(540.0, 612.0)] + CORE_IN


# ---- sumps, bearings, shafts ---------------------------------------------------------------------------------------------

def bearing_races(name):
    """Inner and outer race of a main bearing with their grooves; the elements are separate."""
    x, bore, outside, width, n, dia, length = D.BEARINGS[name]
    r0, r1, rm = bore / 2, outside / 2, (bore + outside) / 4
    h = dia / 2
    ball = length is None
    lip = 0.45 * h if ball else 0.7 * h
    a, b = x - width / 2, x + width / 2
    inner = ring([(a, r0), (b, r0), (b, rm - lip), (a, rm - lip)])
    outer = ring([(a, rm + lip), (b, rm + lip), (b, r1), (a, r1)])
    if ball:
        groove = bd.Pos(x, 0, 0) * bd.Rot(0, 90, 0) * bd.Torus(rm, 1.02 * h)
    else:
        groove = ring([(x - length / 2 - 0.3, rm - h), (x + length / 2 + 0.3, rm - h), (x + length / 2 + 0.3, rm + h), (x - length / 2 - 0.3, rm + h)])
    return one(inner - groove), one(outer - groove)


def race(name, which):
    return bearing_races(name)[which]


def element(name):
    """A ball or roller in its running position."""
    x, bore, outside, _, _, dia, length = D.BEARINGS[name]
    rm = (bore + outside) / 4
    if length is None:
        return bd.Pos(x, rm, 0) * bd.Rot(0, 0, 90) * bd.Sphere(dia / 2 - 0.02)
    return bd.Pos(x, rm, 0) * bd.Rot(0, 90, 0) * bd.Cylinder(dia / 2 - 0.02, length)


def cage(name):
    x, bore, outside, width, n, dia, length = D.BEARINGS[name]
    rm, h = (bore + outside) / 4, dia / 2
    t = 0.16 * h
    w = min(width - 2, (length or dia) + 7)
    body = ring([(x - w / 2, rm - t), (x + w / 2, rm - t), (x + w / 2, rm + t), (x - w / 2, rm + t)])
    tool = bd.Pos(x, rm, 0) * bd.Rot(90, 0, 0) * bd.Cylinder(h + 0.35, 6 * t) if length is None else bd.Pos(x, rm, 0) * bd.Box(length + 0.6, 6 * t, dia + 0.6)
    return one(cut_row(body, tool, n))


def fan_shaft():
    """Fan shaft: flange to the disk, seats of bearings No. 1 and No. 2, cone and the spline sleeve over the LP shaft."""
    body = turned([(100, 122), (112, 122), (112, 175), (100, 175)], [(100, 122), (240, 122), (268, 107), (600, 70), (640, 56.2), (790, 56.2), (790, 67), (640, 67),
                                                                    (604, 81), (272, 117), (250, 137), (184, 137), (180, 142), (174, 142), (170, 131), (100, 131)], radius=1.5,
                  sharp=[(99, 113, 140, 176), (182, 252, 130, 143)])
    return drill(body, 100, 112, *JOINT_F[2:])


def lp_shaft():
    """LP shaft from the fan shaft sleeve to the turbine hub."""
    outer = [(645, 56), (1480, 56), (1560, 66.5), (2440, 66.5), (2452, 72), (2640, 72), (2640, 62), (2733, 62)]
    return turned(outer + [(2733, 52), (2600, 52), (1560, 56), (1480, 46), (645, 46)], radius=1.0)


def no1_housing():
    """Cone from the frame's hub rib round to the outer race of bearing No. 1."""
    body = turned([(188, 196.1), (244, 196.1), (244, 204), (275, 232), (343, 288), (540, 400), (653, 326), (661, 314), (661, 258), (668, 258), (668, 334), (542, 411), (338, 295),
                   (269, 239), (238, 212), (188, 212)], radius=2.0, sharp=[(660, 669, 257, 335), (187, 245, 195, 213)])
    return drill(body, 661, 668, *SUMP_BOLTS)


SUMP_BOLTS = (272.0, 8.0, 40)


def sump_wall():
    """Forward sump: the cone behind the hub rib that carries the outer races of bearings No. 2 and No. 3."""
    body = turned([(675, 258), (683, 251), (690, 226), (764, 203), (864, 164), (928, 134), (928, 121.8), (966, 121.8), (966, 130), (937, 130), (937, 141), (867, 172), (766, 211),
                   (697, 233), (689, 258), (682, 262.5), (682, 285), (675, 285)], [(757, 92.8), (785, 92.8), (785, 99), (770, 99), (770, 206), (763, 206), (763, 99), (757, 99)],
                  radius=1.0, sharp=[(674, 683, 257, 286), (927, 967, 121, 142), (756, 786, 92, 100)])
    return drill(body, 675, 682, *SUMP_BOLTS)


def sump_seal_cone():
    """Aft end of the forward sump, from the frame hub's trailing edge down to the compressor stub shaft."""
    return turned([(945, 182), (945, 188), (950, 188), (954, 178), (966, 147), (1006, 116), (1012, 116), (1012, 106), (1003, 106), (960, 139)], radius=0.5)


GROUP_F, GROUP_B, GROUP_S = "fan_module", "fan_frame", "sumps_and_shafts"
SPEC = [
    (GROUP_F, "spinner", "dark_steel", part(spinner)),
    (GROUP_F, "fan_disk", "machined_steel", part(fan_disk)),
    (GROUP_F, "fan_blade", "polished_steel", part(fan_blade)),
    (GROUP_F, "booster_spool", "machined_steel", part(booster_spool)),
    (GROUP_F, "booster_blade", "polished_steel", part(booster_blade)),
    (GROUP_F, "stator_1_segment", "machined_steel", part(stator_1)),
    (GROUP_F, "stator_1_seal_land", "tube_bundle", part(stator_1_land)),
    (GROUP_F, "fan_shaft_bolt", "fastener", part(bolt, *JOINT_F[:4])),
    (GROUP_F, "booster_bolt", "fastener", part(bolt, *JOINT_G[:4])),
    (GROUP_B, "fan_case", "composite", part(fan_case)),
    (GROUP_B, "containment_wrap", "tint_straw", part(containment)),
    (GROUP_B, "splitter_island", "composite", part(splitter_island)),
    (GROUP_B, "frame_core", "cast_alloy", part(frame_core)),
    (GROUP_B, "inner_vane", "machined_steel", part(inner_vane)),
    *((GROUP_B, f"bypass_vane_{k}", "composite", part(bypass_vane, k)) for k in D.BYPASS_EXIT),
    (GROUP_S, "fan_shaft", "dark_steel", part(fan_shaft)),
    (GROUP_S, "lp_shaft", "dark_steel", part(lp_shaft)),
    (GROUP_S, "no1_bearing_housing", "cast_alloy", part(no1_housing)),
    (GROUP_S, "forward_sump_wall", "cast_alloy", part(sump_wall)),
    (GROUP_S, "sump_seal_cone", "cast_alloy", part(sump_seal_cone)),
    (GROUP_S, "sump_bolt", "fastener", part(bolt, 661.0, 682.0, 272.0, 8.0)),
    *((GROUP_S, f"{name}_{label}", "polished_steel", part(race, name, i)) for name in D.BEARINGS for i, label in enumerate(("inner_race", "outer_race"))),
    *((GROUP_S, f"{name}_cage", "brass", part(cage, name)) for name in D.BEARINGS),
    *((GROUP_S, f"{name}_element", "polished_steel", part(element, name)) for name in D.BEARINGS),
]
REPEATS = {
    "fan_blade": (32, 0.0), "booster_blade": (56, 0.0), "stator_1_segment": (15, 0.0), "fan_shaft_bolt": (32, 0.0), "booster_bolt": (48, 0.0),
    "inner_vane": (64, 0.0), "sump_bolt": (40, 0.0), **{f"bypass_vane_{k}": vane_row(k) for k in D.BYPASS_EXIT},
    **{f"{name}_element": (v[4], 0.0) for name, v in D.BEARINGS.items()},
}
