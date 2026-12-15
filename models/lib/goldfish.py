"""Goldfish X12 Explorer and the uncrewed X-12 Autonomous: shared builder.

Ported from SystemsAnalysisTool models/assemblies/goldfish-x12/build.py (Blender). Length overall 12.45 m,
beam 3.6 m, draft and bridge clearance follow the builder's published figures
(goldfishboat.com/boats/x12-explorer); every other shape is estimated from photographs. The uncrewed
fit-out (sensor mast, sensors and launchers) is notional, not a Goldfish product, and sized to the boat
rather than to any real equipment. Finishes (lib/materials.py) are assumed.

This is the triple-outboard boat of that project; models/x-12_autonomous/ holds separate work on a
twin-engine configurator build.

Authored in metres, +X to the bow, +Y up, +Z to starboard, waterline at y = 0 (lib/metres.py turns it
into the project's millimetres, +Z up).
"""
from math import atan2, cos, degrees, hypot, pi, sin, sqrt

import build123d as bd

from lib.metres import (S, V, assembly, box, cyl, loft, moved, plate, prism, rect, rod, rounded, skin, span,
                        tube, turned)

# The autonomous variant leaves out the whole hardtop and everything mounted on it, the seats and the deck rails.
CREWED_ONLY = {"hardtop", "roof_equipment", "rails", "seats"}

# ---------------------------------------------------------------- lines
BOW, X0, TZ, TR = 5.75, 0.0, 1.5, 0.30          # collar centreline: tip, start of the bow curve, half-beam, radius
TRANSOM, CONE = -5.2, -5.95
HB, HBOW = 1.36, 5.56                            # hull half-beam at the sheer and its stem
SOLE, ROOF = 0.0, 1.50
STEPS = [0.9, -0.6, -2.1, -3.6]


def clamp(t):
    return max(0.0, min(1.0, t))


def smooth(t):
    u = clamp(t)
    return u * u * (3 - 2 * u)


def linspace(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)]


def tube_y(x):
    return .42 + .025 * x + .006 * max(0, x - 2) ** 2


def tube_z(x):
    return TZ * sqrt(max(0, 1 - clamp((x - X0) / (BOW - X0)) ** 1.8))


def tube_r(x):
    r = TR * (1 - .1 * clamp((x - 3.5) / (BOW - 3.5)))
    return r * (.55 + .45 * smooth((x - CONE) / .8)) if x < CONE + .8 else r


def deck_y(x):
    return .56 + .025 * x


def deck_w(x):
    return max(.05, tube_z(x) - .24)


# ---------------------------------------------------------------- collar
def collar_path():
    star = [(x, tube_y(x), TZ) for x in (CONE, -5.6, -5.2, -4.2, -2.8, -1.4)]
    for k in range(25):
        x = X0 + (BOW - X0) * sin(k / 24 * pi / 2)
        star.append((x, tube_y(x), tube_z(x)))
    return star + [(x, y, -z) for x, y, z in reversed(star[:-1])]


def collar_point(x, side):
    """Collar centre, outboard horizontal normal (x, z) and radius at x on one side."""
    dz = (tube_z(x + 1e-3) - tube_z(x - 1e-3)) / 2e-3
    length = hypot(dz, 1)
    return (x, tube_y(x), side * tube_z(x)), (-dz / length, side / length), tube_r(x)


def collar():
    path = collar_path()
    radii = [tube_r(p[0]) for p in path]
    path = [(CONE - .05, path[0][1], path[0][2])] + path + [(CONE - .05, path[-1][1], path[-1][2])]
    radii = [radii[0] * .7] + radii + [radii[-1] * .7]
    body = skin(path, radii)

    strake = []
    for i in range(1, len(path) - 1):
        if path[i][0] < TRANSOM + .1:
            continue
        tx, tz = path[i + 1][0] - path[i - 1][0], path[i + 1][2] - path[i - 1][2]
        length = hypot(tx, tz)
        nx, nz = -tz / length, tx / length
        strake.append((path[i][0] + nx * radii[i] * .97, path[i][1] - radii[i] * .2, path[i][2] + nz * radii[i] * .97))

    patches, handles = [], []
    for side in (1, -1):
        for a, b in [(-5.0, -3.65), (-3.5, -2.0), (-1.85, -.3), (-.15, 1.45), (1.6, 3.0), (3.15, 4.3), (4.45, 5.2)]:
            rings = []
            for x in linspace(a, b, max(4, int((b - a) / .3))):
                p, n, r = collar_point(x, side)
                arc = [-.7 + 1.6 * k / 8 for k in range(9)]
                rings.append([(p[0] + n[0] * sin(t) * (r + d), p[1] + cos(t) * (r + d), p[2] + n[1] * sin(t) * (r + d))
                              for d, angles in ((.006, arc), (-.03, arc[::-1])) for t in angles])
            patches.append(loft(rings))
        for x in (-4.3, -2.2, 2.4, 4.0):
            p, n, r = collar_point(x, side)
            tx, tz = n[1] * side, -n[0] * side
            top = (p[0] + n[0] * .05, p[1] + r, p[2] + n[1] * .05)

            def at(s, lift):
                return (top[0] + tx * s, top[1] + lift, top[2] + tz * s)

            handles.append(tube([at(-.13, 0), at(-.1, .045), at(.1, .045), at(.13, 0)], .014, .03))
            handles += [cyl(at(s, -.025), at(s, .008), .034) for s in (-.13, .13)]
    return [
        ("hull_and_decks", "grab_handles", "satin_black", handles),
        ("hull_and_decks", "tube_wear_patches", "grip_pad_grey", patches),
        ("hull_and_decks", "rubbing_strake", "satin_black", [skin(strake, [.032] * len(strake))]),
        ("hull_and_decks", "tube_collar", "hypalon_black", [body]),
    ]


# ---------------------------------------------------------------- hull, cockpit and decks
def station(x):
    """Half section of the hull from keel to sheer: two lifting strakes, a chine flat, then the topside."""
    f = clamp((x - .5) / (HBOW - .5))
    b = HB * sqrt(max(1e-6, 1 - clamp((x - X0) / (HBOW - X0)) ** 1.8))
    k = b / HB
    lift = next((.05 * (1 - (s - x) / 1.6) for s in STEPS if s - 1.6 <= x < s), 0.0)
    yk = -.45 + 1.02 * f ** 2.4
    ys = max(tube_y(x) - .06, yk + .002)
    bc = b * .9
    ych = min(yk + bc * (.42 + .9 * f * f), ys - .1 * sqrt(k))

    def line(z):
        return yk + (ych - yk) * z / bc

    cw, sw = .09 * k, .05 * min(1, b / .6)
    pts = [(0, yk + lift)]
    for fr in (.36, .68):
        z = fr * bc
        pts += [(z, line(z) + lift), (z + sw, line(z) + lift), (z + sw, line(z + sw) + lift)]
    pts += [(bc - cw, line(bc - cw) + lift), (bc, line(bc - cw) - .012 * k + lift)]
    pts += [(bc + (b - bc) * .6, ych + (ys - ych) * .45), (b, ys)]
    return pts


FLOOR, KNEE, KNEE_Y = .72, 1.15, .32


def tub_section(x):
    """(half-breadth, height) of the cockpit liner: up and out over the deep V, then upright to the deck."""
    top = deck_y(x) - .01
    return [(FLOOR, SOLE - .04), (FLOOR, SOLE), (KNEE, KNEE_Y), (KNEE, top), (KNEE + .03, top), (KNEE + .03, KNEE_Y - .03)]


def hull():
    xs = [TRANSOM + (HBOW - .02 - TRANSOM) * (1 - (1 - i / 40) ** 1.6) for i in range(41)]
    xs = sorted([x for x in xs if all(abs(x - s) > .08 for s in STEPS)] + STEPS + [s - 2e-3 for s in STEPS])
    rings = []
    for x in xs:
        half = station(x)
        rings.append([(x, y, -z) for z, y in reversed(half[1:])] + [(x, y, z) for z, y in half])
    body = loft(rings)
    # the cockpit opening, along the outside of the liners
    profile = [(FLOOR, SOLE - .04), (KNEE + .03, KNEE_Y - .03), (KNEE + .03, 1.3)]
    section = profile + [(-z, y) for z, y in reversed(profile)]
    void = prism([(-2.81, y, z) for z, y in section], (4.46, 0, 0))
    return body - void


def cockpit():
    tub = [span(-2.78, 1.62, SOLE - .04, SOLE, -FLOOR, FLOOR)]
    liners = [loft([[(x, y, s * z) for z, y in tub_section(x)] for x in (-2.81, 1.65)]) for s in (-1, 1)]
    ends = []
    for x in (-2.795, 1.635):
        sec = tub_section(x)
        half = [sec[0], sec[5], sec[4]]
        outline = half + [(-z, y) for z, y in reversed(half)]
        ends.append(plate(outline, [], .03, lambda u, v, w: (x + w, v, u)))
    return [
        ("hull_and_decks", "cockpit_sole", "grip_foam_black", tub + [span(-2.775, -2.505, SOLE + .27, SOLE + .275, -.43, .43)]),
        ("hull_and_decks", "cockpit_liners", "gelcoat_white", liners + ends + [span(-2.78, -2.5, SOLE, SOLE + .27, -.45, .45, .012)]),
    ]


def slab(a, b, inset, top, thick):
    xs = linspace(a, b, max(2, int((b - a) / .3) + 1))
    return loft([[(x, deck_y(x) + top, -deck_w(x) + inset), (x, deck_y(x) + top, deck_w(x) - inset),
                  (x, deck_y(x) + top - thick, deck_w(x) - inset), (x, deck_y(x) + top - thick, -deck_w(x) + inset)] for x in xs])


def seams(a, b, inset):
    """Caulked plank seams along a teak deck, each cut off where the deck narrows past it."""
    out = []
    for k in range(-17, 18):
        z = k * .075
        inside = [x for x in linspace(a, b, 120) if deck_w(x) - inset - .02 > abs(z)]
        if len(inside) < 2:
            continue
        x0, x1 = inside[0], inside[-1]
        out.append(prism([(x0, deck_y(x0) - .003, z - .003), (x1, deck_y(x1) - .003, z - .003),
                          (x1, deck_y(x1) + .0008, z - .003), (x0, deck_y(x0) + .0008, z - .003)], (0, 0, .006)))
    return out


def deck(label, x0, x1, cleat_xs, autonomous):
    cleats = []
    for x in cleat_xs:
        for s in (-1, 1):
            z = s * (deck_w(x) - .16)
            cleats += [box((x, deck_y(x) + .012, z), (.2, .024, .05), .008), box((x, deck_y(x) + .03, z), (.26, .016, .028), .006)]
    out = [("hull_and_decks", f"{label}_cleats", "polished_alloy", cleats)]
    if not autonomous:
        out.append(("hull_and_decks", f"{label}_seams", "satin_black", seams(x0 + .07, x1 - .07, .07)))
    out.append(("hull_and_decks", f"{label}_covering", "deck_non_skid" if autonomous else "teak", [slab(x0 + .07, x1 - .07, .07, 0, .02)]))
    out.append(("hull_and_decks", label, "gelcoat_white", [slab(x0, x1, 0, -.006, .05)]))
    return out


def on_deck(xc, lift):
    return lambda u, v, w: (xc + u, deck_y(xc + u) + lift + w, v)


def hatches(autonomous):
    covering = "deck_non_skid" if autonomous else "teak"
    handles = [box((-3.27, deck_y(-3.27) + .03, s * .5), (.1, .012, .05), .004) for s in (-1, 1)]
    handles.append(box((-4.7, deck_y(-4.7) + .03, 0), (.06, .014, .12), .004))
    return [
        ("hull_and_decks", "engine_hatch_pulls", "polished_alloy", handles),
        ("hull_and_decks", "engine_hatch", covering, [plate(rect(-.75, .75, -.85, .85, .08), [], .024, on_deck(-4.0, .012), .003)]),
        ("hull_and_decks", "foredeck_hatch_lens", "smoked_glass", [plate(rect(-.28, .28, -.28, .28, .04), [], .01, on_deck(3.3, .016))]),
        ("hull_and_decks", "foredeck_hatch_frame", "satin_black",
         [plate(rect(-.33, .33, -.33, .33, .06), [rect(-.27, .27, -.27, .27, .04)], .03, on_deck(3.3, .012), .004)]),
    ]


def rails():
    bow, aft = [], []
    for s in (-1, 1):
        def z(x):
            return s * (deck_w(x) - .13)

        def top(x):
            return deck_y(x) + .3

        xs = [2.0, 2.05, 2.8, 3.6, 4.3, 4.75, 4.85]
        bow.append(tube([(xs[0], deck_y(xs[0]), z(xs[0]))] + [(x, top(x), z(x)) for x in xs[1:-1]]
                        + [(xs[-1], deck_y(xs[-1]), z(xs[-1]))], .016, .08))
        bow += [cyl((x, deck_y(x), z(x)), (x, top(x), z(x)), .012) for x in (2.9, 3.8)]
        bow += [cyl((x, deck_y(x), z(x)), (x, deck_y(x) + .012, z(x)), .03) for x in (2.0, 2.9, 3.8, 4.85)]
        aft.append(tube([(-3.2, deck_y(-3.2), s), (-3.2, deck_y(-3.2) + .45, s), (-4.85, deck_y(-4.85) + .45, s),
                         (-4.85, deck_y(-4.85), s)], .018, .12))
        aft.append(cyl((-3.2, deck_y(-3.2) + .22, s), (-4.85, deck_y(-4.85) + .22, s), .012))
        aft += [cyl((x, deck_y(x), s), (x, deck_y(x) + .012, s), .032) for x in (-3.2, -4.85)]
    return [("rails", "bow_rails", "satin_black", bow), ("rails", "aft_rails", "satin_black", aft)]


# ---------------------------------------------------------------- Explorer top
# side profile corners (x, y) and the tumblehome of its walls
FRONT_FOOT, ROOF_FRONT, ROOF_REAR, REAR_FOOT = (1.55, .60), (.37, ROOF), (-2.35, ROOF), (-2.90, .49)
WALL_T = .045


def wall_z(y):
    return 1.20 - (y - .5) * .2


def on_screen(u, v, w):  # windscreen plane: v runs up the slope, w is outward
    return (1.55 - .795 * v + .606 * w, .60 + .606 * v + .795 * w, u)


def on_rear(u, v, w):    # rear frame plane: v runs up the slope, w is aft
    return (-2.90 + .478 * v - .878 * w, .49 + .878 * v + .478 * w, u)


SCREEN_V, REAR_V = hypot(1.18, .9), hypot(.55, 1.01)


def screen_hw(v):
    return 1.2025 - .18 * v / SCREEN_V


def lettering(body, size, x, v, side):
    """Raised lettering on the hardtop wall, reading left to right from outside."""
    normal = bd.Vector(0, -side, .2).normalized()         # out of the leaning wall
    plane = bd.Plane(origin=V((x, v, side * (wall_z(v) + WALL_T / 2 - .002))), x_dir=(side, 0, 0), z_dir=normal)
    text = bd.Text(body, font_size=size * S, font="Arial", font_style=bd.FontStyle.BOLD,
                   align=(bd.Align.MIN, bd.Align.MIN), mode=bd.Mode.PRIVATE)
    return list(bd.extrude(plane * text, amount=.006 * S).solids())


def side_frame(side, name):
    def place(u, v, w):
        return (u, v, side * (wall_z(v) + w))

    outline = rounded([FRONT_FOOT, ROOF_FRONT, ROOF_REAR, REAR_FOOT], .07)
    window = rounded([(1.25, .71), (.36, 1.40), (-1.80, 1.40), (-1.98, .63)], .22, 5)
    gasket = rod([place(u, v, WALL_T / 2) for u, v in window + [window[0]]], .014)
    grille = [plate(rect(-2.61, -2.29, .61 + .045 * k, .63 + .045 * k), [], .012,
                    lambda u, v, w: place(u, v, WALL_T / 2 + .004 + w)) for k in range(4)]
    x0 = -2.62 if side > 0 else -2.1
    words = lettering("X12", .2, x0, .93, side) + lettering("EXPLORER", .06, x0, .84, side)
    return [
        ("hardtop", f"window_gasket_{name}", "satin_black", gasket),
        ("hardtop", f"lettering_{name}", "satin_black", words),
        ("hardtop", f"vent_grille_{name}", "satin_black", grille),
        ("hardtop", f"hardtop_side_{name}", "gelcoat_white", [plate(outline, [window], WALL_T, place, .014)]),
    ]


def hardtop():
    out = side_frame(1, "starboard") + side_frame(-1, "port")
    hw = screen_hw

    def pane(s):
        return rounded([(s * .03, .09), (s * (hw(.09) - .09), .09), (s * (hw(1.40) - .09), 1.40), (s * .03, 1.40)], .05)

    wipers = []
    for s in (-1, 1):
        wipers += rod([on_screen(s * .55, .08, .04), on_screen(s * .5, .3, .035), on_screen(s * .36, .66, .035)], .008)
        wipers += rod([on_screen(s * .44, .40, .03), on_screen(s * .28, .92, .03)], .011)
    frame = plate([(-hw(0), 0), (hw(0), 0), (hw(SCREEN_V), SCREEN_V), (-hw(SCREEN_V), SCREEN_V)],
                  [pane(1), pane(-1)], WALL_T, on_screen, .008)
    glass = plate([(-hw(.05) + .05, .05), (hw(.05) - .05, .05), (hw(1.44) - .05, 1.44), (-hw(1.44) + .05, 1.44)],
                  [], .012, on_screen)
    rear = plate(rounded([(-1.2225, 0), (-.86, 0), (-.80, REAR_V - .12), (.80, REAR_V - .12), (.86, 0), (1.2225, 0),
                          (1.0225, REAR_V), (-1.0225, REAR_V)], .05), [], WALL_T, on_rear, .008)
    louvres = [plate(rect(s * 1.02 - .1, s * 1.02 + .1, .089 + .05 * i, .111 + .05 * i), [], .012,
                     lambda u, v, w: on_rear(u, v, .028 + w)) for s in (-1, 1) for i in range(5)]
    roof_top = ROOF + .06
    roof = plate(rect(-2.42, .46, -1.05, 1.05, .14), [], .06, lambda u, v, w: (u, ROOF + .03 + w, v), .015)
    skylights = [plate(rect(-.45, .25, .1, .85, .06), [], .008, lambda u, v, w: (u, roof_top + .002 + w, s * v))
                 for s in (-1, 1)]
    out += [
        ("hardtop", "wipers", "satin_black", wipers),
        ("hardtop", "windscreen", "smoked_glass", [glass]),
        ("hardtop", "windscreen_frame", "gelcoat_white", [frame]),
        ("hardtop", "rear_louvres", "satin_black", louvres),
        ("hardtop", "hardtop_rear_frame", "gelcoat_white", [rear]),
        ("hardtop", "skylights", "smoked_glass", skylights),
        ("hardtop", "roof", "gelcoat_white", [roof]),
    ]

    handrails = []
    for s in (-1, 1):
        handrails.append(tube([(1.288, .80, s * 1.19), (1.33, .85, s * 1.20), (.40, 1.64, s * 1.05),
                               (-2.25, 1.64, s * 1.03), (-2.30, roof_top, s * 1.03)], .016, .06))
        handrails += [cyl((x, roof_top, s * 1.03), (x, 1.64, s * 1.03), .012) for x in (-.4, -1.35)]
    handrails.append(cyl((-2.25, 1.64, -1.03), (-2.25, 1.64, 1.03), .016))
    dome_shape = turned([(0, .262), (.03, .27), (.11, .262), (.15, .235), (.172, .17), (.18, .02)], (-.95, roof_top, 0))
    cells = [plate(rect(-2.3, -1.45, -.75, .75, .03), [], .014, lambda u, v, w: (u, roof_top + .009 + w, v), .003)]
    busbars = [span(-2.28, -1.47, roof_top + .014, roof_top + .018, z - .003, z + .003) for z in (-.375, 0, .375)]
    housings, lenses = [], []
    for s in (-1, 1):
        housings.append(box((.36, roof_top + .045, s * .5), (.06, .05, .5), .008))
        lenses.append(box((.392, roof_top + .045, s * .5), (.008, .034, .46)))
        housings += [box((.36, roof_top + .01, s * (.5 + d)), (.03, .024, .03)) for d in (-.18, .18)]
    base = (-2.05, roof_top, -.8)
    tip = (base[0] - 1.5 * sin(.42), base[1] + 1.5 * cos(.42), base[2])
    out += [
        ("rails", "roof_rails", "satin_black", handrails),
        ("roof_equipment", "radar_dome", "satin_black", [dome_shape]),
        ("roof_equipment", "solar_busbars", "polished_alloy", busbars),
        ("roof_equipment", "solar_panel", "solar_cell", cells),
        ("roof_equipment", "light_bar_lenses", "lens_white", lenses),
        ("roof_equipment", "light_bar_housings", "satin_black", housings),
        ("roof_equipment", "vhf_antenna_mount", "satin_black", [cyl(base, (base[0] - .033, base[1] + .075, base[2]), .02)]),
        ("roof_equipment", "vhf_antenna", "gelcoat_white", [cyl(base, tip, .011, .004)]),
    ]
    return out


# ---------------------------------------------------------------- helm and seats
def helm():
    # Each pod stands on the sole inboard and stops above the sloping liner outboard.
    pod = rounded([(1.62, SOLE), (1.62, .60), (1.50, .66), (1.14, .70), (1.03, .46), (1.16, .34), (1.16, SOLE)], .03)
    wing = rounded([(1.62, .36), (1.62, .60), (1.50, .66), (1.14, .70), (1.03, .46), (1.16, .36)], .03)
    console = [plate(pod, [], .42, lambda u, v, w: (u, v, s * (.51 + w)), .015) for s in (1, -1)]
    console += [plate(wing, [], .46, lambda u, v, w: (u, v, s * (.94 + w)), .015) for s in (1, -1)]
    console.append(plate(rounded([(1.62, .50), (1.62, .60), (1.50, .66), (1.14, .70), (1.10, .60)], .02), [], .62,
                         lambda u, v, w: (u, v, w), .01))
    up, outward = (.417, .909), (-.909, .417)  # along the dash face, and out of it toward the crew

    def on_dash(zc, lift):
        return lambda u, v, w: (1.085 + up[0] * v + outward[0] * (w + lift), .58 + up[1] * v + outward[1] * (w + lift), zc + u)

    screens, bezels = [], []
    for zc in (.74, -.74):
        bezels.append(plate(rect(-.29, .29, -.115, .115, .02), [], .026, on_dash(zc, .018), .004))
        screens.append(plate(rect(-.27, .27, -.098, .098, .01), [], .004, on_dash(zc, .032)))

    hub = V((.93, .40, .74))
    axis = V((-.9, .43, 0)).normalized()
    e1 = V((0, 0, 1)).normalized()
    e2 = axis.cross(e1)
    rim = bd.Solid.make_torus(.17 * S, .015 * S, bd.Plane(origin=hub, z_dir=axis))
    spokes = [bd.Solid.make_cylinder(.009 * S, .165 * S, bd.Plane(origin=hub, z_dir=e1 * cos(a) + e2 * sin(a)))
              for a in (pi / 2, pi * 7 / 6, pi * 11 / 6)]
    boss = bd.Solid.make_cylinder(.04 * S, .05 * S, bd.Plane(origin=hub - axis * .02 * S, z_dir=axis))
    column = bd.Solid.make_cylinder(.02 * S, .15 * S, bd.Plane(origin=hub - axis * .16 * S, z_dir=axis))

    grips, levers = [], []
    for dz in (-.03, .03):
        a, b = (1.03, .53, .385 + dz), (.94, .66, .385 + dz)
        levers.append(cyl(a, b, .008))
        grips.append(turned([(-.02, .006), (-.012, .016), (0, .02), (.012, .016), (.02, .006)], b, (1, 0, 0)))
    return [
        ("helm", "chartplotter_screens", "display_glass", screens),
        ("helm", "chartplotter_bezels", "satin_black", bezels),
        ("helm", "throttle_grips", "satin_black", grips),
        ("helm", "throttle_levers", "polished_alloy", levers),
        ("helm", "throttle_base", "satin_black", [box((1.05, .50, .385), (.1, .09, .1), .01)]),
        ("helm", "steering_wheel_rim", "satin_black", [rim, boss]),
        ("helm", "steering_wheel_spokes", "polished_alloy", spokes + [column]),
        ("helm", "helm_console", "cowl_black", console),
        ("helm", "door_handle", "polished_alloy", [cyl((1.575, .26, .2), (1.575, .34, .2), .008)]),
        ("helm", "cabin_door", "smoked_glass", [plate(rect(-.28, .28, SOLE + .02, .5, .05), [], .03,
                                                      lambda u, v, w: (1.60 + w, v, u), .004)]),
    ]


def seat(x, z, name):
    """Bucket seat: a shell lofted along its spine, on a suspension pedestal."""
    spine = [(.24, 0, .21, .015), (.12, .015, .23, .04), (-.08, -.005, .23, .07), (-.21, .03, .23, .09), (-.27, .16, .23, .10),
             (-.31, .38, .235, .10), (-.345, .58, .24, .09), (-.37, .72, .17, .05), (-.385, .84, .15, .04), (-.39, .91, .12, .02)]
    rings = []
    for i, (sx, sy, w, b) in enumerate(spine):
        ax, ay = spine[max(i - 1, 0)][:2]
        bx, by = spine[min(i + 1, len(spine) - 1)][:2]
        tx, ty = bx - ax, by - ay
        length = hypot(tx, ty)
        nx, ny = ty / length, -tx / length
        inner, lip = max(w - .11, w * .3), max(w - .05, w * .6)
        section = [(-w, -.05), (w, -.05), (w, b), (lip, b), (inner, 0), (-inner, 0), (-lip, b), (-w, b)]
        rings.append([(x + sx + nx * n, .40 + sy + ny * n, z + s) for s, n in section])
    pedestal = [box((x - .04, .325, z), (.36, .04, .34), .01), cyl((x - .04, SOLE, z), (x - .04, .16, z), .075),
                cyl((x - .04, SOLE, z), (x - .04, SOLE + .015, z), .1),
                tube([(x + .1, .325, z - .15), (x + .34, .16, z - .15), (x + .34, .16, z + .15), (x + .1, .325, z + .15)], .012, .04)]
    return [
        ("seats", f"{name}_shell", "vinyl_black", [loft(rings)]),
        ("seats", f"{name}_strut", "polished_alloy", [cyl((x - .04, .16, z), (x - .04, .31, z), .05)]),
        ("seats", f"{name}_pedestal", "dark_steel", pedestal),
    ]


def seats():
    out = []
    for row, x in enumerate((.30, -.65, -1.60)):
        for z, side in ((.62, "starboard"), (-.62, "port")):
            name = ("helm_seat" if side == "starboard" else "navigator_seat") if row == 0 else f"passenger_seat_{row + 1}_{side}"
            out += seat(x, z, name)
    return out


# ---------------------------------------------------------------- propulsion and ground tackle
def superring(x, y, z, a, lo, hi, n=24, e=7):
    """Boxy cross-section of the cowl in the plane at x: half-width a, from height lo to hi."""
    mid, h = y + (lo + hi) / 2, (hi - lo) / 2
    out = []
    for k in range(n):
        t = 2 * pi * k / n
        c, s = cos(t), sin(t)
        out.append((x, mid + h * abs(s) ** (2 / e) * (1 if s >= 0 else -1), z + a * abs(c) ** (2 / e) * (1 if c >= 0 else -1)))
    return out


def outboard(x, y, z, name, autonomous):
    """V8 outboard hung on the bracket face at x with its clamp top at y; the cowl is lofted fore and aft."""
    # distance aft of the mount face, half-width, bottom and top of the section
    stations = [(-.02, .15, .08, .74), (0, .19, .05, .8), (.04, .215, .03, .86), (.16, .25, .02, .93), (.36, .272, .02, .98),
                (.6, .275, .02, 1.0), (.78, .265, .025, .99), (.88, .24, .045, .955), (.91, .2, .07, .92), (.93, .15, .1, .88)]
    cowl = loft([superring(x - d, y, z, a, lo, hi) for d, a, lo, hi in stations])
    inner = loft([superring(x - d, y, z, a - .006, lo + .006, hi - .006) for d, a, lo, hi in stations])
    shell = cowl - inner
    zones = [span(x - .36, x - .16, y + .25, y + 1.2, z - .5, z + .5),                  # band up the front of each flank
             span(x - .86, x - .34, y + .78, y + .86, z - .5, z + .5)]                  # back along the shoulder
    stripes = [s for zone in zones for s in (shell & zone).solids()]
    band = loft([superring(x - d, y, z, a + .006, 0, .09) for d, a, *_ in stations[1:-1]])

    leg = [(.05, -.42, .30, .17), (-.15, -.40, .24, .12), (-.45, -.40, .20, .075), (-.76, -.40, .19, .06), (-.98, -.40, .16, .04)]
    midsection = loft([[(x + xc + a * cos(2 * pi * k / 12), y + yy, z + b * sin(2 * pi * k / 12)) for k in range(12)]
                       for yy, xc, a, b in leg])
    cavitation = box((x - .47, y - .76, z), (.62, .022, .3), .008)
    nose = [(.1, 0), (.13, .05), (.2, .078), (.36, .086), (.52, .078), (.62, .06)]
    gearcase = turned(nose, (x, y - .97, z), (-1, 0, 0), curve=(0, 5))
    skeg = plate([(-.5, -.03), (-.2, -.03), (-.42, -.27), (-.52, -.27)], [], .016, lambda u, v, w: (x + u, y - .97 + v, z + w))
    hub = turned([(.62, .052), (.80, .03)], (x, y - .97, z), (-1, 0, 0))
    screw = []
    for i in range(4):
        angle = i * pi / 2
        ca, sa = cos(angle), sin(angle)
        rings = []
        for r, chord, pitch in ((.04, .09, 1.0), (.12, .15, .75), (.19, .12, .55)):
            c, s = cos(pitch), sin(pitch)
            flat = [(x - .71 + du * s + dn * c, r, du * c - dn * s)
                    for du, dn in ((-chord / 2, -.005), (chord / 2, -.005), (chord / 2, .005), (-chord / 2, .005))]
            rings.append([(px, y - .97 + py * ca - pz * sa, z + py * sa + pz * ca) for px, py, pz in flat])
        screw.append(loft(rings))
    bracket_clamp = box((x - .05, y - .13, z), (.14, .4, .34), .012)

    cowl_finish, stripe_finish = ("cowl_black", "stripe_graphite") if autonomous else ("cowl_white", "stripe_red")
    group = f"outboard_{name}"
    return [
        (group, f"{name}_cowl_graphic", stripe_finish, stripes),
        (group, f"{name}_lower_cowl", "satin_black", [band]),
        (group, f"{name}_cowl", cowl_finish, [cowl]),
        (group, f"{name}_propeller", "polished_alloy", [hub] + screw),
        (group, f"{name}_leg", "satin_black", [midsection, cavitation, gearcase, skeg, bracket_clamp]),
    ]


def propulsion(autonomous):
    top = .22
    pads = [box((-5.36, top + .008, z), (.2, .016, .5), .004) for z in (-.72, 0, .72)]
    tie = [cyl((-5.62, top + .04, -.86), (-5.62, top + .04, .86), .026)]
    links = [cyl((-5.62, top + .04, z), (-5.49, top + .04, z), .034) for z in (-.68, 0, .68)]
    out = [
        ("propulsion", "swim_step_pads", "grip_foam_black", pads),
        ("propulsion", "tie_bar", "cowl_black" if autonomous else "cowl_white", tie),
        ("propulsion", "tie_bar_links", "polished_alloy", links),
        ("propulsion", "engine_bracket", "gelcoat_white", [span(-5.5, TRANSOM, -.02, top, -.95, .95, .03)]),
    ]
    for z, name in ((.68, "starboard"), (0, "centre"), (-.68, "port")):
        out += outboard(-5.5, top, z, name, autonomous)
    return out


def anchor():
    ny = tube_y(BOW) + tube_r(BOW)
    roller = [span(5.3, 6.02, ny - .02, ny + .012, -.07, .07, .004)]
    roller += [span(5.72, 6.04, ny, ny + .07, s * .07 - .004, s * .07 + .004) for s in (-1, 1)]
    fluke = plate([(0, 0), (.12, .13), (.02, .26), (-.1, .13)], [], .012,
                  lambda u, v, w: (6.07 + w * .5 + .12 * (v / .26), ny + .09 - v, u), .003)
    return [
        ("hull_and_decks", "anchor_roller_pin", "satin_black", [cyl((5.98, ny + .035, -.072), (5.98, ny + .035, .072), .028)]),
        ("hull_and_decks", "bow_anchor", "polished_alloy", roller + [span(5.42, 6.0, ny + .05, ny + .08, -.014, .014, .005), fluke]),
    ]


# ---------------------------------------------------------------- autonomous mission fit
def chamfered(xc, y, hx, hz, c):
    """Rectangle with chamfered corners, horizontal at height y."""
    return [(xc + hx, y, -hz + c), (xc + hx, y, hz - c), (xc + hx - c, y, hz), (xc - hx + c, y, hz),
            (xc - hx, y, hz - c), (xc - hx, y, -hz + c), (xc - hx + c, y, -hz), (xc + hx - c, y, -hz)]


def dome(c, r, h):
    profile = [(h * cos(t), r * sin(t)) for t in linspace(.04, pi / 2, 10)]
    return turned(profile[::-1], c, curve=(0, 9))


def diagonal(solids, origin, cx, cz):
    """Solids authored at the origin looking along +X, stood at `origin` looking out on the (cx, cz) diagonal."""
    return [s.rotate(bd.Axis.Z, degrees(atan2(-cz, cx))).moved(bd.Location(V(origin))) for s in solids]


def mission_fit():
    MX = -.72                                   # mast centreline, aft of the helm console
    BAY_TOP, MAST_TOP, HOUSING_TOP = .62, 1.9, 2.72
    out = []

    louvres, joints = [], []
    for side in (-1, 1):
        louvres += [box((x, .36, side * .625), (.32, .018, .016)) for x in linspace(-1.55, -.05, 6)]
        joints += [box((-.8, y, side * .622), (2.0, .006, .01)) for y in (.08, .56)]
    joints.append(span(.34, .37, .12, .5, -.4, .4, .004))
    out += [
        ("sensor_mast", "bay_louvres", "satin_black", louvres),
        ("sensor_mast", "bay_access_panels", "intake_shadow", joints),
        ("sensor_mast", "mission_electronics_bay", "haze_grey", [span(-1.95, .35, SOLE, BAY_TOP, -.62, .62, .03)]),
    ]
    mast = [loft([chamfered(MX + .02, BAY_TOP, .6, .5, .12), chamfered(MX, MAST_TOP, .38, .3, .08)]),
            loft([chamfered(MX, MAST_TOP - .02, .40, .32, .09), chamfered(MX, MAST_TOP + .02, .46, .38, .1),
                  chamfered(MX, HOUSING_TOP - .02, .46, .38, .1), chamfered(MX, HOUSING_TOP, .43, .35, .09)])]
    yard = [cyl((-1.05, HOUSING_TOP, z), (-1.05, 2.8, z), .03) for z in (-.25, .25)]
    yard.append(cyl((-1.05, 2.8, -.85), (-1.05, 2.8, .85), .035))
    yard += [span(-1.11, -.99, 2.765, 2.835, z - .03, z + .03, .006) for z in (-.85, .85)]

    arrays, slats = [], []
    for sx in (-1, 1):   # fore and aft faces
        fx = MX + sx * .46
        arrays.append(span(fx - sx * .005, fx + sx * .025, 2.02, 2.58, -.25, .25, .006))
        slats += [span(fx + sx * .02, fx + sx * .029, 2.04 + .09 * i, 2.048 + .09 * i, -.23, .23) for i in range(7)]
    for sz in (-1, 1):   # side faces
        fz = sz * .38
        arrays.append(span(MX - .32, MX + .32, 2.02, 2.58, fz - sz * .005, fz + sz * .025, .006))
        slats += [span(MX - .3, MX + .3, 2.04 + .09 * i, 2.048 + .09 * i, fz + sz * .02, fz + sz * .029) for i in range(7)]
    out += [
        ("sensors", "radar_array_slats", "satin_black", slats),
        ("sensors", "surveillance_radar_arrays", "intake_shadow", arrays),
        ("sensors", "nav_radar_antenna", "radome", [span(MX - .07, MX + .07, 3.09, 3.3, -.65, .65, .025)]),
        ("sensors", "nav_radar_shaft", "satin_black", [cyl((MX, 3.03, 0), (MX, 3.1, 0), .05)]),
        ("sensors", "nav_radar_pedestal", "haze_grey",
         [cyl((MX, HOUSING_TOP, 0), (MX, 2.95, 0), .12), span(MX - .17, MX + .17, 2.94, 3.04, -.13, .13, .012)]),
        ("sensors", "mast_lidar_window", "sensor_window", [cyl((-.36, 2.83, 0), (-.36, 2.92, 0), .071)]),
        ("sensors", "mast_lidar", "haze_grey", [cyl((-.36, HOUSING_TOP, 0), (-.36, 2.8, 0), .03),
                                               cyl((-.36, 2.8, 0), (-.36, 2.95, 0), .068)]),
    ]

    lidar, lidar_glass, cameras, lenses = [], [], [], []
    for cx in (-1, 1):
        for cz in (-1, 1):
            low, high = (MX + cx * .41, 1.97, cz * .33), (MX + cx * .41, 2.38, cz * .33)
            lidar += diagonal([box((.03, 0, 0), (.11, .08, .14), .008)], low, cx, cz)
            lidar_glass += diagonal([box((.087, 0, 0), (.012, .05, .1))], low, cx, cz)
            cameras += diagonal([box((.04, 0, 0), (.12, .09, .11), .008), box((.105, .05, 0), (.04, .012, .12))], high, cx, cz)
            lenses += diagonal([cyl((.095, 0, 0), (.114, 0, 0), .03)], high, cx, cz)
    out += [
        ("sensors", "lidar_windows", "sensor_window", lidar_glass),
        ("sensors", "lidar_units", "haze_grey", lidar),
        ("sensors", "camera_lenses", "sensor_window", lenses),
        ("sensors", "panoramic_cameras", "haze_grey", cameras),
    ]

    # Mast front face at the gimbal bracket, from the loft above.
    fy = 1.58
    fx = MX + .02 + .6 + (fy - BAY_TOP) / (MAST_TOP - BAY_TOP) * (-.02 + .38 - .6)
    ball = bd.Solid.make_sphere(.15 * S, bd.Plane(origin=V((0, fy - .29, 0))))
    out += [
        ("sensors", "gimbal_windows", "sensor_window",
         [cyl((.11, fy - .29, -.05), (.158, fy - .29, -.05), .06), cyl((.11, fy - .29, .07), (.154, fy - .29, .07), .036)]),
        ("sensors", "gimbal_neck", "satin_black", [cyl((0, fy - .1, 0), (0, fy - .15, 0), .07)]),
        ("sensors", "eo_ir_gimbal", "haze_grey",
         [span(fx - .04, .02, fy, fy + .08, -.07, .07, .01), cyl((0, fy, 0), (0, fy - .1, 0), .1), ball]),
        ("sensors", "satcom_radome", "radome", [dome((-1.62, BAY_TOP + .05, 0), .21, .27)]),
        ("sensors", "satcom_base", "haze_grey", [cyl((-1.62, BAY_TOP, 0), (-1.62, BAY_TOP + .05, 0), .22)]),
    ]

    whips, collars = [], []
    for z in (-.85, .85):
        whips.append(cyl((-1.05, 2.83, z), (-1.05, 4.05, z), .013, .005))
        collars.append(cyl((-1.05, 2.82, z), (-1.05, 2.9, z), .022))
    collars += [cyl((-1.05, 2.82, z), (-1.05, 3.2, z), .024, .02) for z in (-.72, .72)]
    out += [
        ("sensors", "antenna_collars", "satin_black", collars),
        ("sensors", "whip_antennas", "gelcoat_white", whips),
        ("sensors", "gnss_antennas", "gelcoat_white", [dome((-1.05, 2.83, z), .07, .045) for z in (-.5, .5)]),
        ("sensor_mast", "antenna_yardarm", "haze_grey", yard),
        ("sensor_mast", "sensor_mast", "haze_grey", mast),
    ]

    bx = 4.25
    by = deck_y(bx) + .006
    pod = loft([[(x, by + y, z * w) for y, z in ((0, -1), (0, 1), (.16, 1), (.2, .6), (.2, -.6), (.16, -1))]
                for x, w in ((bx - .32, .14), (bx + .1, .18), (bx + .3, .14))])
    windows = [box((bx + .3, by + .1, 0), (.014, .07, .18))]
    windows += [cyl((bx + .14, by + .12, s * .15), (bx + .14, by + .12, s * .185), .028) for s in (-1, 1)]
    out += [("sensors", "bow_pod_windows", "sensor_window", windows), ("sensors", "bow_sensor_pod", "haze_grey", [pod])]

    xs = linspace(-4.75, -3.25, 4)
    launcher_deck = loft([[(x, deck_y(x) + .03, -1.0), (x, deck_y(x) + .03, 1.0), (x, deck_y(x) + .13, 1.0),
                           (x, deck_y(x) + .13, -1.0)] for x in xs])
    strips = [box((x, deck_y(x) + .133, 0), (.04, .012, 1.9)) for x in (-4.4, -3.6)]
    for sz, name in ((1, "starboard"), (-1, "port")):
        ox, oz = -4.0, sz * .55
        base = max(deck_y(x) for x in xs) + .13
        height, elevation, train = .72, 20, -sz * 15

        def trained(s):
            return moved(s, (0, 0, 0), (0, 1, 0), train).moved(bd.Location(V((ox, base, oz))))

        def raised(s):
            return trained(moved(s.moved(bd.Location(V((0, height, 0)))), (0, height, 0), (0, 0, 1), elevation))

        mount = [cyl((0, 0, 0), (0, .07, 0), .3), box((0, .27, 0), (.3, .4, .3), .02)]
        mount += [box((0, .6, s * .22), (.2, .4, .05), .01) for s in (-1, 1)]
        tubes = [cyl((-.7, y, z), (.9, y, z), .07) for y in (-.08, .08) for z in (-.08, .08)]
        tubes += [span(x - .03, x + .03, -.17, .17, -.17, .17, .01) for x in (-.68, .1, .86)]
        caps = [cyl((.89, y, z), (.915, y, z), .062) for y in (-.08, .08) for z in (-.08, .08)]
        trunnion = cyl((0, 0, -.25), (0, 0, .25), .04)
        sight = box((0, 0, sz * .33), (.2, .12, .08), .01)
        lens = cyl((.09, 0, sz * .33), (.118, 0, sz * .33), .035)
        group = f"air_defence_{name}"
        out += [
            (group, f"{name}_canister_caps", "satin_black", [raised(s) for s in caps]),
            (group, f"{name}_canisters", "canister_olive", [raised(s) for s in tubes]),
            (group, f"{name}_trunnion", "satin_black", [raised(trunnion)]),
            (group, f"{name}_sight_lens", "sensor_window", [raised(lens)]),
            (group, f"{name}_sight", "haze_grey", [raised(sight)]),
            (group, f"{name}_mount", "haze_grey", [trained(s) for s in mount]),
        ]
    out += [("air_defence", "launcher_deck_strips", "satin_black", strips),
            ("air_defence", "launcher_deck", "haze_grey", [launcher_deck])]
    return out


def spec(autonomous=False):
    """[(sub-assembly, label, finish, [solids])], fittings before the bodies they sit on (the trim order)."""
    parts = collar() + rails() + hardtop()
    if not autonomous:
        parts += seats()
    parts += helm()
    if autonomous:
        parts += mission_fit()
    parts += anchor()
    parts += deck("foredeck", 1.62, 5.3, [4.7], autonomous) + deck("aft_deck", TRANSOM, -2.78, [-4.95, -3.1], autonomous)
    parts += hatches(autonomous) + cockpit() + propulsion(autonomous)
    parts.append(("hull_and_decks", "hull", "gelcoat_white", [hull()]))
    if autonomous:
        parts = [p for p in parts if p[0] not in CREWED_ONLY]
    return parts


def build(autonomous=False):
    return assembly(spec(autonomous), "X-12 Autonomous" if autonomous else "Goldfish X12 Explorer")
