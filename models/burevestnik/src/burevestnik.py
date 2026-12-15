# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Burevestnik: exterior display model.

Ported from SystemsAnalysisTool models/assemblies/burevestnik/build.py (Blender). Fuselage 9.51 x 0.846 x
0.561 m, wingspan 5.60 m, wing mean chord 0.595 m and wing leading edge 4.40 m from the nose are the
video-photogrammetry estimates of a reference paper. Everything else is drawn by eye from its figures 2
and 3. Exterior shapes only: the section breaks are presentation choices, not a real assembly. Finishes
(lib/materials.py) are assumed. Coordinates: nose toward -X, +Z up, wings along Y. Units mm.
"""
import sys
from math import cos, pi, sin, sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # models/, for the shared lib/

from cad import glb, step, stl

from lib.metres import assembly, box, cyl, foil_loft, loft, plate, rect, smooth_loft, span, turned

SOURCE_LENGTH, W, H = 9.51, .846, .561
TOP = H / 2                       # the fuselage top is flat; sections hang below it


def X(from_nose):
    return from_nose - SOURCE_LENGTH / 2


def clamp(t):
    return max(0.0, min(1.0, t))


def smooth(t):
    u = clamp(t)
    return u * u * (3 - 2 * u)


def superring(x, w, h, top=TOP, e=5.0, n=32, grow=0.0):
    """Squared-off fuselage section at x: full width w, height h, hanging from `top`."""
    out = []
    for k in range(n):
        t = 2 * pi * k / n
        c, s = cos(t), sin(t)
        y = (h / 2 + grow) * abs(s) ** (2 / e) * (1 if s >= 0 else -1)
        z = (w / 2 + grow) * abs(c) ** (2 / e) * (1 if c >= 0 else -1)
        out.append((x, top - h / 2 + y, z))
    return out


def section(xn):
    """Width, height and top of the fuselage at a distance from the nose."""
    if xn < 1.15:                                 # chisel nose: the top falls to a low, blunt tip
        t = clamp(xn / 1.15)
        r = sin(t * pi / 2)
        return .05 + (W - .05) * r ** .75, .04 + (H - .04) * r ** .85, TOP - .2 * (1 - t) ** 1.6
    if xn < 6.6:
        return W, H, TOP
    t = smooth((xn - 6.6) / (9.05 - 6.6))          # aft taper: the belly rises, the top stays level
    return W - (W - .46) * t, H - (H - .33) * t, TOP


def scoop_ring(x, w, h, top, n=16):
    """Intake section: rounded below `top`, with straight walls running up into the belly so the two meet cleanly."""
    lower = [(x, top - h / 2 - h / 2 * sin(t) ** .5, w / 2 * (abs(cos(t)) ** .5) * (1 if cos(t) >= 0 else -1))
             for t in (pi * k / n for k in range(n + 1))]
    return lower + [(x, top + .05, -w / 2), (x, top + .05, w / 2)]


def fuselage(a, b, steps):
    xs = [a + (b - a) * i / steps for i in range(steps + 1)]
    rings = [superring(X(x), *section(x)) for x in xs]
    return smooth_loft(rings, ruled=steps <= 2)


def seam(xn):
    w, h, top = section(xn)
    return smooth_loft([superring(X(xn + d), w, h, top, grow=.003) for d in (-.006, .006)], ruled=True)


def hatch(xn, length, height, side, y=0.0):
    """Raised access panel on a flat flank."""
    return plate(rect(-length / 2, length / 2, -height / 2, height / 2, .02), [], .012,
                 lambda u, v, w: (X(xn) + u, TOP - H / 2 + y + v, side * (W / 2 + .001 + w)))


def airfoil(chord, thickness=.1, n=10):
    """Closed symmetric section as (distance aft of the leading edge, half-thickness offset)."""
    upper = []
    for k in range(n + 1):
        x = (1 - cos(pi * k / n)) / 2
        upper.append((x * chord, 5 * thickness * chord * (.2969 * sqrt(x) - .126 * x - .3516 * x * x
                                                         + .2843 * x ** 3 - .1036 * x ** 4)))
    return upper + [(x, -t) for x, t in reversed(upper[1:-1])]


def surface(root, tip, root_chord, tip_chord, thickness=.1):
    """Tapered lifting surface lofted between a root and tip leading-edge point; chord runs along +X."""
    d = [b - a for a, b in zip(root, tip)]
    length = sqrt(sum(c * c for c in d))
    span_ = [c / length for c in d]
    normal = (0, -span_[2], span_[1])                       # X cross spanwise
    size = sqrt(normal[1] ** 2 + normal[2] ** 2)
    normal = (0, normal[1] / size, normal[2] / size)
    rings = []
    for t, chord in ((0, root_chord), (1, tip_chord)):
        le = [a + c * t for a, c in zip(root, d)]
        rings.append([(le[0] + x, le[1] + normal[1] * off, le[2] + normal[2] * off) for x, off in airfoil(chord, thickness)])
    return foil_loft(rings)


def booster(side):
    """(body, dark fittings) of one solid booster."""
    z, y, r = side * (W / 2 + .2 + .012), -.2 + (TOP - H / 2), .2
    origin = (X(0), y, z)
    nose = [(0, .012), (.05, .07), (.16, .13), (.3, .175), (.46, r)]
    body = turned([(1.43 + a, q) for a, q in nose] + [(6.55, r), (6.57, r - .012)], origin, (1, 0, 0), curve=(0, len(nose) - 1))
    dark = [turned([(6.57, .13), (6.62, .11), (6.76, .16)], origin, (1, 0, 0))]
    dark += [turned([(a - .03, r - .02), (a - .03, r + .006), (a + .03, r + .006), (a + .03, r - .02)], origin, (1, 0, 0))
             for a in (2.3, 4.0, 5.9)]
    dark += [box((X(a), y + .1, side * (W / 2 + .03)), (.12, .1, .07), .008) for a in (2.3, 5.9)]
    return body, dark


def spec():
    parts = []
    seams = {"nose": [seam(1.1)], "forward": [seam(2.4)], "centre": [seam(3.66), seam(5.2), seam(6.54)],
             "aft": [seam(7.4)], "tail": [seam(8.26)]}
    for name, solids in seams.items():
        parts.append(("airframe", f"{name}_seams", "seam_red", solids))

    # ---- wing: top-mounted, moderately swept
    le, sweep_x, root_z, tip_z, wing_y = X(4.40), .9, .3, 2.8, TOP + .055
    levels = [(-.3, .05, .0), (-.1, .46, .07), (.3, .62, .1), (.9, .62, .1), (1.25, .4, .06), (1.45, .05, .005)]
    fairing = smooth_loft([[(le + a, TOP - .06 + (h + .06) * max(0, sin(pi * k / 12)), w / 2 * cos(pi * k / 12)) for k in range(13)]
                           + [(le + a, TOP - .06, -w / 2 + w * k / 6) for k in range(1, 6)] for a, w, h in levels])
    parts.append(("wings", "wing_fairing", "airframe_red", [fairing]))
    for side, name in ((1, "right"), (-1, "left")):
        parts.append(("wings", f"{name}_wing_tip_marking", "marking_pale", [
            surface((le + sweep_x * .96, wing_y, side * (tip_z - .1)), (le + sweep_x, wing_y, side * (tip_z + .004)), .455, .44, .105)]))
        parts.append(("wings", f"{name}_wing", "airframe_red", [
            surface((le, wing_y, side * root_z), (le + sweep_x, wing_y, side * tip_z), .75, .44)]))

    # ---- fuselage, after the seams and hatches so they stand in it
    for side, name in ((1, "right"), (-1, "left")):
        parts.append(("airframe", f"{name}_access_panels", "airframe_red", [
            hatch(2.95, .5, .2, side, .04), hatch(5.8, .36, .16, side, -.06)]))
    for name, a, b, steps in (("nose_section", 0, 1.15, 10), ("forward_fuselage", 1.15, 3.6, 2),
                              ("centre_fuselage", 3.6, 6.6, 2), ("aft_fuselage", 6.6, 8.2, 6), ("tail_cone", 8.2, 9.05, 4)):
        parts.append(("airframe", name, "airframe_red", [fuselage(a, b, steps)]))

    # ---- tail
    for side, name in ((1, "right"), (-1, "left")):
        parts.append(("tail", f"{name}_stabilizer", "airframe_red", [
            surface((X(8.5), TOP - .03, side * .15), (X(9.06), TOP - .03, side * 1.0), .55, .3, .09)]))
    parts.append(("tail", "ventral_fin", "airframe_red", [
        surface((X(8.3), -H / 2 + .22, 0), (X(8.95), -H / 2 - .95, 0), .55, .32, .09)]))

    # ---- propulsion
    # ---- propulsion
    belly = TOP - H
    scoop = [(6.15, .44, .02), (6.25, .5, .15), (6.9, .5, .16), (7.25, .44, .1), (7.5, .3, .02)]
    parts.append(("propulsion", "intake_mouth", "intake_shadow", [
        span(X(6.13), X(6.2), belly - .1, belly + .0, -.21, .21)]))
    # in two pieces, split where the belly starts to rise: one long trimmed face would not mesh
    for piece, rows in (("air_intake", scoop[:2] + [(6.6, .5, .155)]), ("air_intake_tail", [(6.6, .5, .155)] + scoop[2:])):
        parts.append(("propulsion", piece, "airframe_red", [loft([scoop_ring(X(a), w, d, belly + .02) for a, w, d in rows])]))
    w, h, top = section(9.05)
    cy = top - h / 2
    parts.append(("propulsion", "exhaust_bore", "intake_shadow", [cyl((X(9.07), cy, 0), (X(9.215), cy, 0), .125)]))
    parts.append(("propulsion", "exhaust_nozzle", "dark_steel", [
        turned([(9.03, .15), (9.06, .165), (9.2, .15), (9.21, .13)], (X(0), cy, 0), (1, 0, 0))]))
    for side, name in ((1, "right"), (-1, "left")):
        body, dark = booster(side)
        parts.append(("propulsion", f"{name}_booster_fittings", "dark_steel", dark))
        parts.append(("propulsion", f"{name}_booster", "booster_grey", [body]))
    return parts


@glb("../GLB/burevestnik.glb", tolerance=1.0, angle=8.6)
@stl("../STL/burevestnik.stl")
@step("../STEP/burevestnik.step")
def burevestnik():
    return assembly(spec(), "Burevestnik")


if __name__ == "__main__":
    burevestnik()
