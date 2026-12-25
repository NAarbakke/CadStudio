"""Outside lines of the F-16C as plain functions: no CAD kernel, so they can be checked or plotted on their own.

The tables below are read off the US Air Force three-view drawing (public domain; address in f16.py), in the drawing's own
units: stations `su` aft of the pitot tip and heights `y` down the page. U = 40 mm per unit makes the drawing 15.06 m long,
and the wing chord, both sweep angles and the height then agree with the published figures. The drawing shows
the spans 5-7 % too narrow, so spans and surface sizes come from the published figures instead (f16.py).

Out of here everything is in mm: `s` aft of the pitot tip, `y` to starboard, `z` up from the engine axis.

A body section is a blend of up to three shapes, each a height as a function of y:
  - the tube: nose, cockpit and spine, a superellipse with separate top and bottom
  - the sheet: strake, wing-root shelf and tail shelf, with a hollow fillet up to the tube
  - the nacelle under them, from the back of the intake cowl to the engine
"""
from math import cos, log, pi

U = 40.0
LENGTH = 15060.0                                  # pitot tip to fin tip: 49 ft 5 in

# published wing: 300 sq ft, aspect ratio 3, taper 0.2275, 40 deg leading edge, straight trailing edge, NACA 64A204
WING_SEMI, WING_ROOT, WING_TIP, TAN40 = 4572.0, 4966.0, 1130.0, 0.83910
WING_APEX, WING_Z = 6300.0, 20.0                  # leading edge produced to the centreline; height of the chord plane
YR = 1332.0                                       # wing root: the outer edge of the body's sheet
SHELF = 1024.0                                    # outer edge of the tail shelf

NOSE, RADOME_END, STRAKE, COWL_END = 22.8 * U, 67.8 * U, 91.5 * U, 150 * U
WING_END, TAIL_END = 10480.0, 335 * U             # the sheet steps in from YR to SHELF; the shelf's bulkhead


def curve(rows, column=1, scale=1.0, offset=0.0):
    """Monotone cubic through (su, value, ...) rows, as a function of s in mm."""
    xs = [r[0] * U for r in rows]
    ys = [r[column] * scale + offset for r in rows]
    h = [b - a for a, b in zip(xs, xs[1:])]
    d = [(b - a) / k for a, b, k in zip(ys, ys[1:], h)]
    m = [d[0]]
    for i in range(1, len(d)):
        a, b = d[i - 1], d[i]
        w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
        m.append(0.0 if a * b <= 0 else (w1 + w2) / (w1 / a + w2 / b))
    m.append(d[-1])

    def at(s):
        if s <= xs[0]:
            return ys[0]
        if s >= xs[-1]:
            return ys[-1]
        i = next(k for k in range(len(h)) if s <= xs[k + 1])
        t = (s - xs[i]) / h[i]
        return ((1 + 2 * t) * (1 - t) ** 2 * ys[i] + t * (1 - t) ** 2 * h[i] * m[i]
                + t * t * (3 - 2 * t) * ys[i + 1] + t * t * (t - 1) * h[i] * m[i + 1])
    return at


def height(rows, column=1):
    """The same for a height read off the drawing (300 is the engine axis)."""
    return curve(rows, column, -U, 300 * U)


# su, half width, top, bottom. Under the canopy the top is the deck the canopy stands on.
TUBE = [(22.8, 1.1, 302.9, 305.1), (25.5, 2.3, 301.7, 305.6), (28.3, 3.4, 300.6, 306.0), (32.3, 4.9, 298.9, 306.5),
        (36.3, 6.2, 297.5, 306.9), (44.3, 8.2, 295.2, 307.5), (52.3, 9.8, 293.3, 308.1), (60.3, 11.0, 291.6, 308.4),
        (68.3, 12.1, 290.1, 308.6), (76.3, 13.0, 288.8, 308.6), (84.3, 13.6, 287.9, 308.4), (100, 14.2, 286.9, 308.0),
        (115, 14.6, 285.6, 307.7), (130, 14.9, 283.9, 307.4), (150, 15.2, 281.3, 307.0), (166.7, 15.0, 279.3, 306.6),
        (176.3, 14.7, 280.6, 306.5), (192.3, 14.5, 282.4, 306.5), (210, 14.8, 283.1, 306.5), (240, 15.3, 283.2, 307.0),
        (280, 15.6, 283.3, 308.5), (306, 15.6, 283.7, 311.0), (335, 15.4, 284.6, 315.4)]
CHINE = [(22.8, 304.0), (44, 302.6), (68, 302.1), (92, 301.8), (120, 300.9), (150, 300.2), (185, 299.5), (262, 299.5),
         (335, 300.0)]
STRAKE_EDGE = [(91.5, 13.95), (92.6, 15.0), (94.6, 16.2), (98, 16.9), (104.7, 17.3), (112.7, 18.0), (120.7, 19.0),
               (128.7, 20.3), (136.7, 21.8), (144.7, 23.5), (152.7, 25.6), (160.7, 28.0), (168.7, 30.4), (176.7, 32.3),
               (185.4, 33.3), (262, 33.3)]
# su, half width, height of the widest line, bottom, exponent
NACELLE = [(120, 18.0, 304.5, 321.5, 2.5), (140, 18.0, 304.5, 321.7, 2.5), (170, 17.9, 304.4, 321.7, 2.5),
           (200, 17.5, 304.0, 321.5, 2.45), (240, 16.9, 303.2, 320.5, 2.35), (270, 16.4, 302.4, 319.9, 2.25),
           (306, 15.9, 301.0, 317.9, 2.1), (335, 15.4, 300.0, 315.4, 2.0)]
# hollow fillets between sheet and tube: height over and under the sheet at the centreline
FILLET = [(91.5, 0, 0), (100, 5, 3), (120, 14, 8), (140, 21, 10), (165, 23, 12), (185, 20, 13), (215, 17, 12), (262, 13, 10),
          (300, 7, 6), (335, 5, 5)]
CANOPY = [(84.0, 0.6, 287.7), (86, 3.6, 286.2), (88.3, 5.4, 284.2), (92.3, 7.4, 281.8), (96.3, 8.6, 279.7), (100.3, 9.4, 277.7),
          (104.3, 9.9, 275.9), (108.3, 10.2, 274.5), (112.3, 10.35, 273.5), (116.3, 10.4, 272.9), (120.3, 10.4, 272.6),
          (126.3, 10.3, 272.5), (132.3, 10.0, 272.7), (136.3, 9.7, 273.0), (140.3, 9.3, 273.4), (148.3, 8.0, 274.6),
          (156.3, 6.0, 276.2), (164.3, 3.4, 278.1), (167.5, 1.6, 279.2)]

tube_w, tube_top, tube_bottom = curve(TUBE, 1, U), height(TUBE, 2), height(TUBE, 3)
chine = height(CHINE)
strake_edge = curve(STRAKE_EDGE, 1, U)
nacelle_w, nacelle_mid, nacelle_bottom, nacelle_n = curve(NACELLE, 1, U), height(NACELLE, 2), height(NACELLE, 3), curve(NACELLE, 4)
fillet_over, fillet_under = curve(FILLET, 1, U), curve(FILLET, 2, U)
canopy_w, canopy_top = curve(CANOPY, 1, U), height(CANOPY, 2)
upper_n = curve([(22.8, 2.0), (60, 2.05), (90, 2.2), (150, 2.3), (200, 2.2), (335, 2.0)])
lower_n = curve([(22.8, 2.0), (60, 2.2), (90, 2.5), (150, 2.5), (335, 2.0)])
nacelle_blend = curve([(150, 12), (165, 90), (185, 190), (300, 170), (335, 40)])


# ------------------------------------------------------------------------------------------------ aerofoil ---
_64A006 = [(0, 0), (.5, .485), (.75, .585), (1.25, .739), (2.5, 1.016), (5, 1.399), (7.5, 1.684), (10, 1.919), (15, 2.283),
           (20, 2.557), (25, 2.757), (30, 2.896), (35, 2.977), (40, 2.999), (45, 2.945), (50, 2.825), (55, 2.653), (60, 2.438),
           (65, 2.188), (70, 1.907), (75, 1.602), (80, 1.285), (85, .967), (90, .649), (95, .331), (100, .06)]
_half = curve([((x / 100) ** .5 / U, y) for x, y in _64A006], 1, .04 / 6)     # over sqrt(x), where the nose is smooth


def camber(x):
    """Mean line for a lift coefficient of 0.2 (a = 1), in chords."""
    return 0.0 if x <= 0 or x >= 1 else -.2 / (4 * pi) * ((1 - x) * log(1 - x) + x * log(x))


def foil(x):
    """(upper, lower) of the wing section in chords; the thickness is NACA 64A006's, scaled to 4 %."""
    h = _half(max(x, 0.0) ** .5)
    return camber(x) + h, camber(x) - h


def wing_le(y):
    return WING_APEX + y * TAN40


def wing_chord(y):
    return WING_ROOT - y * TAN40


# ---------------------------------------------------------------------------------------------- body section ---
def smax(a, b, k):
    d = max(k - abs(a - b), 0.0)
    return max(a, b) + d * d / (4 * k)


def smin(a, b, k):
    return -smax(-a, -b, k)


def lobe(y, half, tall, n, steep=40.0):
    """Superellipse height, carried on along its tangent from where that gets as steep as `steep`: the curve's own
    vertical end would squeeze the fillet it is blended into down to a crease."""
    q = (steep * half / tall) ** (n / (n - 1))
    t, last = abs(y) / half, (q / (1 + q)) ** (1 / n)
    return tall * (1 - min(t, last) ** n) ** (1 / n) - steep * half * max(t - last, 0.0)


def side(s):
    """Steepest slope of the body's sides where they flow into the strakes: upright at their tip, sloping behind it."""
    return 12.0 - 9.5 * min(max((s - STRAKE) / 1500, 0.0), 1.0)


def edge(s):
    """(half width, top, bottom) of the section's outer edge."""
    mid = chine(s)
    if s < STRAKE:
        return tube_w(s), mid, mid
    if s > WING_END:                                  # tail shelf
        t = (s - WING_END) / (TAIL_END - WING_END)
        return SHELF, mid + 88 + 12 * t, mid - 88 - 12 * t
    lead, x = 3.0 + 6.0 * min((s - STRAKE) / 2400, 1.0), (s - wing_le(YR)) / wing_chord(YR)
    if x <= 0:
        return strake_edge(s), mid + lead, mid - lead
    up, low = foil(x)
    return strake_edge(s), WING_Z + smax(up * wing_chord(YR), lead, 12), WING_Z + smin(low * wing_chord(YR), -lead, 12)


def upper(s, y):
    mid, top = chine(s), tube_top(s)
    z = mid + lobe(y, tube_w(s), top - mid, upper_n(s), side(s))
    if s < STRAKE:
        return z
    out, high, _ = edge(s)
    rise = fillet_over(s) * max(1 - abs(y) / out, 0.0) ** 2.25
    k = 30 + 220 * min((s - STRAKE) / 1200, 1.0)      # the blend ends below the crown, which stays as drawn
    return smax(z, smin(high + rise, max(top - k, high), 60), k) if abs(y) < out else high


def lower(s, y, nacelle=None):
    mid, bottom = chine(s), tube_bottom(s)
    z = mid - lobe(y, tube_w(s), mid - bottom, lower_n(s), side(s))
    if s >= STRAKE:
        out, _, low = edge(s)
        drop = fillet_under(s) * max(1 - abs(y) / out, 0.0) ** 2
        k = 30 + 90 * min((s - STRAKE) / 1200, 1.0)
        z = smin(z, smax(low - drop, min(bottom + k, low), 60), k) if abs(y) < out else low
    if nacelle if nacelle is not None else s >= COWL_END:
        z = smin(z, under(s, y, 4.0), nacelle_blend(s))
        if s >= STRAKE and abs(y) >= edge(s)[0]:
            z = edge(s)[2]
    return z


def under(s, y, steep=40.0):
    """Underside of the nacelle on its own."""
    mid = nacelle_mid(s)
    return mid - lobe(y, nacelle_w(s), mid - nacelle_bottom(s), nacelle_n(s), steep)


def spread(rails, counts):
    """Values between rails, crowded toward each of them."""
    out = [rails[0]]
    for a, b, n in zip(rails, rails[1:], counts):
        out += [a + (b - a) * (1 - cos(pi * i / n)) / 2 for i in range(1, n + 1)]
    return out


def section(s, top=True, nacelle=None):
    """[(y, z)] of one side of the skin at s, from edge to edge."""
    out, high, low = edge(s)
    if s < STRAKE:
        rails, counts = (0.0, out), (16,)
    else:
        inner = tube_w(s) if top or not (nacelle if nacelle is not None else s >= COWL_END) else nacelle_w(s)
        rails, counts = (0.0, min(inner, out - 14), out), (13, 13)
    half = [(y, upper(s, y) if top else lower(s, y, nacelle)) for y in spread(rails, counts)]
    half[-1] = (out, high if top else low)
    return [(-y, z) for y, z in half[:0:-1]] + half
