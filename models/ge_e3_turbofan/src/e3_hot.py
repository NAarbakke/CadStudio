"""Diffuser, double-annular combustor and two-stage high pressure turbine of the E3. Axis +X, mm.

Combustor: 30 dual-tip fuel nozzles feed 60 swirl cups in two domes split by a centrebody; shingled liners
(CR-168211 Figure 28, CR-168301). Turbine: 46 + 76 and 48 + 70 airfoils (CR-167955); the plotted sections, gas path
and the disk, seal and joint shapes of CR-168211 Figures 32 to 39 are read to about +-2 mm. Cooling passages and film
holes inside the airfoils are not modelled.
"""
from math import cos, radians, sin

import build123d as bd

import e3_data as D
from e3_hpc import HUB, JOINT_B, OUT, middle_of, part
from lib.airfoils import (arc_of, around, axial_pin, band, bands, between, bolt, compressor_stations, cut_row, drill, firtree, fit_skew, joined,
                          level, one, prism, radial_pin, sector, set_rim, slotted, span, tooth, turbine_stations, turned)
from lib.shapes import lathe, sweep

HO = [(D.HPT_X + z, r) for z, r in D.HPT_OUTER]
HH = [(D.HPT_X + z, r) for z, r in D.HPT_HUB]
CUPS = 30                                                    # in each dome
CUP_OUT, CUP_IN = (1953.0, 344.0), (1963.0, 267.0)           # (dome plate x, cup centre radius)
STEM_X, PORT = 1925.0, 7.0                                   # fuel nozzle stems; their two inlets stand at +-PORT


# ---- diffuser and casings --------------------------------------------------------------------------------------

def discharge_vanes():
    """Ten of the 140 outlet guide vanes (stator 10) between their bands."""
    n, rows = D.HPC_STATOR[10]
    st = compressor_stations(rows, 1, middle_of("s10"), 271, 296, 11)
    vane = between(st, HUB, OUT, -1, 1)
    per = 10
    off = 180 * (per - 1) / n
    walls = bands(st, n, per, middle_of("s10")(284.0), band(OUT, 1820.5, 1846, 0, 5), band(HUB, 1820.5, 1846, 0, -5))
    return one(walls[0] + walls[1] + [bd.Rot(360 / n * i - off, 0, 0) * vane for i in range(per)])


def split_diffuser():
    """Diffuser casting: outer and inner wall, flow splitter and 30 struts, with its cone to the outer flange and the
    carrier of the discharge seal."""
    outer = [(1846.3, 293.5), (1865, 297), (1880, 302), (1905, 316), (1905, 320), (1878, 306), (1862, 301.5), (1846.3, 299)]
    inner = [(1846.3, 268.5), (1866, 267), (1912, 256.5), (1928, 246.5), (1958, 227), (1985, 212), (1985, 195), (1993, 195), (1993, 217), (1960.5, 231),
             (1930.5, 250), (1914, 261), (1866, 272), (1846.3, 273.5)]
    cone = [(1800, 361), (1806, 361), (1846.5, 335), (1846.5, 298.5), (1852.5, 298.5), (1852.5, 339), (1806, 369.5), (1806, 395), (1800, 395)]
    arm = [(1819, 306), (1825, 306), (1825, 316.5), (1848, 316.5), (1848, 321.5), (1825, 321.5), (1825, 336), (1819, 336)]
    seal = [(1874, 269), (1880, 267), (1880, 250), (1892, 250), (1892, 245), (1863, 245), (1863, 250), (1874, 250)]
    splitter = [(1862, 285), (1866, 287.4), (1910, 298), (1914, 296.5), (1914.5, 287), (1910, 284.6), (1866, 282.6)]
    body = turned(outer, cone, arm, radius=0.8, sharp=[(1799, 1826, 300, 400), (1860, 1906, 295, 321)])
    body2 = turned(inner, seal, radius=0.8, sharp=[(1845, 1916, 255, 280)])
    strut = [(1868, 270.0), (1902, 262.6), (1902, 315.6), (1868, 298.8)]
    ribs = around(bd.Pos(0, 0, -2.6) * bd.extrude(bd.make_face(bd.Polyline(*strut, close=True)), amount=5.2), CUPS, 180 / CUPS)
    out = one(body + body2 + turned(splitter, radius=0) + ribs)
    return drill(drill(drill(out, 1800, 1806, 383.0, 7.0, 60), 1819, 1825, 330.0, 6.0, 40), 1985, 1993, 204.0, 6.0, 48)


def seal_land():
    return turned([(1863, 240.6), (1892, 240.6), (1892, 245), (1863, 245)], radius=0)


def outer_case():
    """Outer combustor casing: 30 bossed ports for the fuel nozzles and two for the igniters."""
    body = turned([(1806, 371), (1873, 371), (1889, 391), (1965, 391), (2140, 397), (2150, 397), (2150, 430), (2142, 430), (2142, 403), (1966, 397),
                   (1886, 397), (1870, 377), (1814, 377), (1814, 395), (1806, 395)], radius=1.5,
                  sharp=[(1805, 1815, 370, 396), (1880, 2005, 388, 400), (2141, 2151, 396, 431)])
    skin = turned([(1886, 393), (2010, 395.0), (2010, 440), (1886, 440)], radius=0)
    boss = one(radial_pin(STEM_X, 380, 416, 48) & skin)
    body = one(body + around(boss, CUPS))
    body = cut_row(body, radial_pin(STEM_X, 380, 420, 31), CUPS)
    body = body - around(radial_pin(1990, 380, 410, 20), 2, IGNITERS)
    return drill(drill(body, 1806, 1814, 383.0, 7.0, 60), 2142, 2150, 419.0, 8.0, 72)


IGNITERS = 54.0                                              # angle of the first igniter; the second is opposite


def inner_case():
    """Inner combustor casing from the diffuser flange to the seat of the stage 1 nozzle."""
    line = [(2001, 219), (2040, 217), (2070, 227), (2100, 247), (2130, 275), (2158, 291), (2171, 291), (2171, 311), (2165, 311), (2165, 297), (2156, 296.5),
            (2126, 279.5), (2097, 251.5), (2068, 231.5), (2040, 222), (2001, 224), (1993, 219), (1993, 195), (2001, 195)]
    return drill(turned(line, radius=1.2, sharp=[(1992, 2002, 194, 226), (2164, 2172, 290, 312)]), 1993, 2001, 204.0, 6.0, 48)


def cooling_nozzle():
    """Ring that brings compressor discharge air to the inducer disk and carries its seal land."""
    body = turned([(2001, 195), (2008, 195), (2008, 199), (2085, 203), (2110, 232), (2112, 251), (2142, 251), (2142, 245.6), (2116, 245.6), (2114, 231),
                   (2090, 198.5), (2010, 193.8), (2001, 191)][::-1], [(2001, 191), (2008, 191), (2008, 214), (2001, 214)], radius=0.8,
                  sharp=[(2000, 2009, 190, 215)])
    slot = bd.Pos(2100, 217, 0) * bd.Rot(0, 0, 49) * bd.Rot(40, 0, 0) * bd.Rot(90, 0, 0) * bd.Cylinder(4, 40)
    return cut_row(drill(body, 2001, 2008, 204.0, 6.0, 48), slot, 40)


# ---- combustor ------------------------------------------------------------------------------------------------

def dome():
    """Double-annular dome: two dome plates with their cowls, joined by the hollow centrebody."""
    (xo, _), (xi, _) = CUP_OUT, CUP_IN
    plates = [[(xo, 308), (xo + 4, 308), (xo + 4, 376), (xo, 376)], [(xi, 238), (xi + 4, 238), (xi + 4, 302), (xi, 302)]]
    cowls = [[(xo, 376), (xo, 373.6), (1939, 370.6), (1933, 363.4), (1934.4, 362), (1940, 368), (xo + 1, 371), (xo + 4, 376)],
             [(xo, 316.4), (1940, 318.4), (1933, 323.9), (1934.4, 325.4), (1941, 320.6), (xo + 1, 318.8), (xo + 1, 316.4)],
             [(xi, 238), (1948, 240.6), (1940, 248), (1941.5, 249.5), (1949, 243), (xi + 1, 240.6), (xi + 4, 238)],
             [(xi, 296), (1949, 294), (1941, 287), (1942.5, 285.5), (1950, 291.6), (xi + 1, 293.6), (xi + 1, 296)]]
    centre = [(xo, 312), (2046, 307.6), (2052, 305), (2046, 302.4), (xi + 2, 298), (xi, 298), (xo, 308)]
    hollow = [(xi + 8, 308.8), (2036, 306.0), (2036, 304.0), (xi + 8, 300.4)]
    body = turned(*plates, *cowls, centre, radius=0.6, sharp=[(xo - 1, xi + 5, 236, 378)])
    body = body - turned(hollow, radius=0)
    body = cut_row(body, axial_pin(xo - 2, xo + 6, CUP_OUT[1], 37.0), CUPS)
    return one(cut_row(body, axial_pin(xi - 2, xi + 6, CUP_IN[1], 31.0), CUPS))


def swirl_cup(which):
    """Counter-rotating swirl cup: ferrule round the nozzle tip, twelve swirl vanes, venturi and flare."""
    (x, r), k = (CUP_OUT, 1.0) if which == "outer" else (CUP_IN, 0.835)
    x += 4.0

    def about(points):
        return lathe([(a, q * k) for a, q in points], 0.3, (x, r, 0))
    ferrule = about([(-20, 8.4), (-8, 8.4), (-4, 9.2), (-4, 10.6), (-20, 10.6)])
    shell = about([(-20, 16), (-6, 16), (4, 11.4), (9, 11.8), (34, 23.0), (36, 23.4), (35, 25.0), (31, 24.2), (9, 14.2), (6, 17.9), (-20, 17.9)])
    seat = about([(0.0, 17), (2.4, 17), (2.4, 21.5), (0.0, 21.5)])
    vane = bd.Pos(x - 14, r, 0) * bd.Pos(0, 13.3 * k, 0) * bd.Rot(0, 45, 0) * bd.Box(11, 6.4 * k, 1.2)
    vanes = [bd.Pos(0, r, 0) * bd.Rot(30 * i, 0, 0) * bd.Pos(0, -r, 0) * vane for i in range(12)]
    clip = about([(-20, 9.5), (-6, 9.5), (-6, 17), (-20, 17)])
    return one(ferrule + shell + seat + [one(v & clip) for v in vanes])


def liner(shell, rows, out, holes):
    """Double-wall liner: an outer shell and rows of shingles hung inside it, with dilution holes through both."""
    s = -1 if out else 1                                     # the flame side
    polygons = [band(shell, shell[0][0], shell[-1][0], 0, -1.6 * s)]
    for a, b in rows:
        polygons += [band(shell, a, b, s * 3.0, s * 4.6), band(shell, a, a + 2.0, s * 4.6, -0.5 * s)]
    body = turned(*polygons, radius=0)
    for x, dia, angle in holes:
        r = level(shell, x)
        body = cut_row(body, radial_pin(x, r - 14, r + 14, dia), CUPS, angle)
    return one(body)


OUTER_SHELL = [(1957.2, 377.6), (1990, 379.6), (2060, 379.4), (2110, 378.4), (2135, 376.0)]
INNER_SHELL = [(1967.2, 236.4), (2005, 235.4), (2055, 241.5), (2095, 271.0), (2130, 309.0), (2136, 314.0)]


def outer_liner():
    return liner(OUTER_SHELL, [(1960, 2015), (2017, 2073), (2075, 2131)], True, [(2004, 13.0, 0), (2060, 15.0, 180 / CUPS)])


def inner_liner():
    return liner(INNER_SHELL, [(1970, 2021), (2023, 2075), (2077, 2128)], False, [(2012, 11.0, 0), (2062, 13.0, 180 / CUPS)])


def fuel_nozzle():
    """Dual-tip fuel nozzle: mounting flange with three bolts, one stem, a pilot and a main tip."""
    x, (xo, ro), (xi, ri) = STEM_X, CUP_OUT, CUP_IN
    body = radial_pin(x, ri - 7, 416, 13.5) + radial_pin(x, 416, 422, 48) + radial_pin(x, 422, 442, 24)
    for r, x1 in ((ro, xo - 1.0), (ri, xi - 4.0)):
        k = 1.0 if r == ro else 0.835
        body = body + lathe([(x, 0), (x, 6.6), (x1 - 6, 7.6 * k), (x1, 5.2 * k), (x1, 0)], 0.5, (0, r, 0))
    for i in range(3):
        a = radians(90 + 120 * i)
        px, pz = x + 18.5 * cos(a), 18.5 * sin(a)
        body = body + bd.Pos(px, 422, pz) * bd.Rot(-90, 0, 0) * bd.extrude(bd.RegularPolygon(4.4, 6, major_radius=False), amount=5.5)
    return one(body + [radial_pin(x + s * PORT, 440, 450, 9) for s in (-1, 1)])


MANIFOLDS = ((2040.0, 430.0), (2040.0, 506.0))               # (x, r) of the pilot and main fuel rings


def manifold(i):
    x, r = MANIFOLDS[i]
    body = turned([(x - 7, r - 3), (x - 3, r - 7), (x + 3, r - 7), (x + 7, r - 3), (x + 7, r + 3), (x + 3, r + 7), (x - 3, r + 7), (x - 7, r + 3)], radius=0)
    return one(body + around(radial_pin(x, r + 5, r + 13, 11), CUPS))


def pigtail(i):
    """Fuel tube from a nozzle inlet to its manifold ring."""
    x0 = STEM_X + (PORT if i == 0 else -PORT)
    (x1, r1), top = MANIFOLDS[i], 470.0 if i == 0 else 540.0
    tube = sweep([(x0, 450, 0), (x0, top, 0), (x1, top, 0), (x1, r1 + 13, 0)], 7.0, 14.0)
    return one(tube + radial_pin(x0, 450, 458, 12.5) + radial_pin(x1, r1 + 13, r1 + 21, 12.5))


def igniter():
    r = level(OUTER_SHELL, 1990)
    body = radial_pin(1990, r + 2.2, 460, 11) + radial_pin(1990, 398.6, 404, 30) + radial_pin(1990, 404, 414, 18)
    return one(body + bd.Pos(1990, 456, 0) * bd.Rot(-90, 0, 0) * bd.extrude(bd.RegularPolygon(9, 6, major_radius=False), amount=12))


# ---- turbine airfoils, shared with the low pressure turbine ---------------------------------------------------------

def turbine_blade(rows, n, x, hub, outer, plat, thick, root, half, clear, wings=0.0, shroud=None, stations=9):
    """Rotor blade: airfoil, platform `plat` (x0, x1) of `thick`, shank and fir tree root (a (z, y) outline), and
    either a plain tip `clear` inside the outer line or a tip shroud from the (x, r) polygons in `shroud`."""
    x0, x1 = plat
    lo = min(level(hub, x0), level(hub, x1)) - thick - 1
    hi = max(level(outer, x0), level(outer, x1)) + 2
    st = turbine_stations(rows, x, lo, hi, stations)
    low = [s for s in st if s[1][1] < max(level(hub, x0), level(hub, x1)) + 6]
    skew, shift, margin = fit_skew(low, n, x, 0)
    if margin < 0.4:
        skew, shift, _ = fit_skew(low, n, x, 40)
    body = between(st, hub, outer, -thick / 2, 1.0 if shroud else -clear)
    body = body + sector(band(hub, x0, x1, 0, -thick), n, skew, 0.25, x, shift)
    top = max(y for _, y in root)
    stem = prism([(z, max(level(hub, x0), level(hub, x1)) if y == top else y) for z, y in root], x - half, x + half, 0, x)
    bottom = min(y for _, y in root) - 2
    stem = stem & arc_of([(x - half - 1, bottom), (x + half + 1, bottom)] + span(hub, x - half - 1, x + half + 1, -thick / 2)[::-1], 30)
    body = body + stem
    if wings:                                                # angel wings that overlap the nozzle bands fore and aft
        for a, b in ((x0 - wings, x0 + 2), (x1 - 2, x1 + wings)):
            r = level(hub, min(max((a + b) / 2, x0), x1)) - thick
            body = body + sector([(a, r - 9), (b, r - 9), (b, r - 7), (a, r - 7)], n, skew, 0.25, x, shift)
        body = body + sector([(x0 + 0.5, level(hub, x0) - thick - 10), (x0 + 2.5, level(hub, x0) - thick - 10), (x0 + 2.5, level(hub, x0) - 1),
                              (x0 + 0.5, level(hub, x0) - 1)], n, skew, 0.25, x, shift)
        body = body + sector([(x1 - 2.5, level(hub, x1) - thick - 10), (x1 - 0.5, level(hub, x1) - thick - 10), (x1 - 0.5, level(hub, x1) - 1),
                              (x1 - 2.5, level(hub, x1) - 1)], n, skew, 0.25, x, shift)
    if shroud:
        high = [s for s in st if s[1][1] > min(level(outer, x0), level(outer, x1)) - 6]
        skew, shift, margin = fit_skew(high, n, x, 50)
        for polygon in shroud:
            body = body + sector(polygon, n, skew, 0.25, x, shift)
    return one(body)


def nozzle_segment(rows, n, per, x, hub, outer, widths, extra_out=(), extra_in=(), stations=9):
    """`per` vanes between an outer and an inner band; extra polygons (hooks, flanges, seal boxes) are turned with them."""
    (a0, a1, ta), (b0, b1, tb) = widths
    r = [level(hub, b0), level(hub, b1), level(outer, a0), level(outer, a1)]
    st = turbine_stations(rows, x, min(r[:2]) - 3, max(r[2:]) + 3, stations)
    vane = between(st, hub, outer, -tb / 2, ta / 2)
    off = 180 * (per - 1) / n
    outer_ring, inner_ring = bands(st, n, per, x, joined(band(outer, a0, a1, 0, ta), *extra_out), joined(band(hub, b0, b1, 0, -tb), *extra_in))
    return one(outer_ring + inner_ring + [bd.Rot(360 / n * i - off, 0, 0) * vane for i in range(per)])


# ---- high pressure turbine ----------------------------------------------------------------------------------------

DISK_1, DISK_2 = 2200.5, 2318.5
TREE_1, TREE_2 = firtree(299.0, 282.0, 14.0), firtree(281.0, 257.0, 15.0)
JOINT_C = (2112.0, 2143.0, 158.0, 9.0, 40)                   # HP shaft, inducer disk, disk 1
JOINT_D = (2247.0, 2273.0, 212.5, 8.0, 48)                   # disk 1, interstage seal, disk 2
JOINT_E = (2379.0, 2396.5, 170.0, 9.0, 40)                   # disk 2, aft shaft


def grown(outline, c, top):
    """A slot for the outline: `c` wider all round, open above `top`."""
    zs = max(z for z, _ in outline)
    low = min(y for _, y in outline)
    out = []
    for z, y in outline:
        out.append((z + c * (1 if z > 0 else -1), y - c * (1.0 if y - low < 1e-6 or abs(abs(z) - zs) < 1e-6 else 0.4)))
    out[0], out[-1] = (out[0][0], top + 1), (out[-1][0], top + 1)
    return out


def bladed_disk(polygons, rim, tree, n, radius=2.0, sharp=()):
    """Turned disk with an extruded slotted rim: rim = (x0, x1, r0, r1)."""
    x0, x1, r0, r1 = rim
    slot = grown(tree, 0.12, r1)
    body = turned(*polygons, radius=radius, sharp=[(x0 - 1, x1 + 1, r0 - 1, r1 + 1), *sharp])
    ring = slotted(x0, x1, r0, r1, slot, n)
    return set_rim(body, ring, r0)


def hpt_disk_1():
    body = bladed_disk([[(2146, 84), (2255, 84), (2255, 108), (2213, 170), (2211, 182), (2211, 262), (2218, 270), (2218, 279), (2183, 279), (2183, 270),
                         (2190, 262), (2190, 182), (2188, 170), (2146, 108)],
                        [(2135, 150), (2143, 150), (2143, 180), (2191, 180), (2191, 187), (2135, 187)],
                        [(2210, 186), (2247, 196), (2255.5, 196), (2255.5, 221), (2247, 221), (2247, 203), (2210, 193)]],
                       (2183, 2218, 279, 299.0), TREE_1, 76, sharp=[(2134, 2144, 149, 188), (2246, 2257, 195, 222)])
    return drill(drill(body, 2135, 2143, *JOINT_C[2:]), 2247, 2255.5, *JOINT_D[2:])


def hpt_disk_2():
    body = bladed_disk([[(2261, 84), (2378, 84), (2378, 106), (2332, 165), (2329.5, 178), (2329.5, 240), (2341, 249), (2341, 254), (2296, 254), (2296, 249),
                         (2307.5, 240), (2307.5, 178), (2305, 165), (2261, 106)],
                        [(2308, 193), (2273, 203), (2273, 221), (2264.5, 221), (2264.5, 196), (2273, 196), (2308, 186)],
                        [(2329, 178.5), (2379, 181), (2379, 159), (2387.5, 159), (2387.5, 188), (2329, 185.5)]],
                       (2296, 2341, 254, 281.0), TREE_2, 70, sharp=[(2263, 2274, 195, 222), (2378, 2389, 158, 189)])
    return drill(drill(body, 2264.5, 2273, *JOINT_D[2:]), 2379, 2387.5, *JOINT_E[2:])


def interstage_seal():
    """Seal disk between the stages: bore bulb, thin web, rim with four teeth under the stage 2 nozzle."""
    body = turned([(2244, 140), (2276, 140), (2276, 154), (2264.5, 168), (2264.5, 258), (2277, 268), (2277, 273), (2243, 273), (2243, 268), (2255.5, 258),
                   (2255.5, 168), (2244, 154)], *(tooth(x, 273, 280, 2.6) for x in (2246, 2255, 2265, 2274)), radius=1.5,
                  sharp=[(2242, 2278, 267, 281), (2255, 2265, 190, 220)])
    return drill(body, 2255.5, 2264.5, *JOINT_D[2:])


def inducer_disk():
    """Forward disk that pumps cooling air to the stage 1 blades, with its seal teeth."""
    body = turned([(2111, 82), (2145, 82), (2145, 122), (2135, 134), (2135, 187), (2136, 226), (2142, 234), (2142, 238), (2116, 238), (2116, 234), (2121, 226),
                   (2121, 134), (2111, 122)], *(tooth(x, 238, 245, 2.6) for x in (2120, 2129, 2138)), radius=1.5,
                  sharp=[(2115, 2143, 233, 246), (2120, 2136, 145, 190)])
    return drill(body, 2121, 2135, *JOINT_C[2:])


def hp_shaft():
    """Tube between the compressor and the turbine."""
    body = turned([(1891.6, 165), (1900, 165), (2096, 165), (2104, 169), (2112, 169), (2112, 148), (2121, 148), (2121, 178), (2112, 178), (2112, 176), (2102, 176), (2092, 171),
                   (1904, 171), (1900, 175), (1900, 207), (1891.6, 207)], radius=1.0, sharp=[(1891, 1901, 160, 208), (2111, 2122, 147, 179)])
    return drill(drill(body, 1891.6, 1900, *JOINT_B[2:]), 2112, 2121, *JOINT_C[2:])


def shaft_shroud():
    """Windage tube round the HP shaft bolts."""
    return turned([(1915, 183), (2085, 183), (2085, 187), (1915, 187)], [(2081, 171.4), (2085, 171.8), (2085, 184), (2081, 184)], radius=0)


def aft_shaft():
    """Aft seal disk with the rear stub shaft: its tube is the inner race seat of the intershaft bearing No. 4."""
    body = turned([(2383 + 4.5, 84), (2396.5, 84), (2396.5, 118), (2444, 93), (2546, 93), (2546, 80.5), (2438, 80.5), (2400, 84)],
                  [(2387.5, 84), (2396.5, 84), (2396.5, 220), (2402, 223), (2402, 226), (2381, 226), (2381, 223), (2387.5, 220)],
                  *(tooth(x, 226, 232, 2.4) for x in (2384, 2391.5, 2399)), radius=1.5,
                  minus=[[(2508.5, 87.05), (2547, 87.05), (2547, 100), (2508.5, 100)]], sharp=[(2380, 2403, 221, 233), (2387, 2397, 160, 192)])
    return drill(body, 2387.5, 2396.5, *JOINT_E[2:])


def hpt_blade(k):
    if k == 1:
        n, rows = 76, D.HPT["r1"][3]
        return turbine_blade(rows, n, DISK_1, HH, HO, (2184.0, 2217.0), 4.0, TREE_1, 17.5, 0.5, wings=4.0)
    n, rows = 70, D.HPT["r2"][3]
    return turbine_blade(rows, n, DISK_2, HH, HO, (2300.0, 2337.0), 4.0, TREE_2, 22.0, 0.5, wings=4.0)


def hpt_nozzle(k):
    """Two-vane segment of the stage 1 or 2 nozzle."""
    _, n, x, rows = D.HPT[f"s{k}"]
    if k == 1:
        return nozzle_segment(rows, n, 2, x, HH, HO, ((2137.2, 2180.5, 4.5), (2137.2, 2180.5, 4.5)),
                              [[(2172, 368), (2177, 368), (2177, 394), (2172, 394)]], [[(2160, 321), (2165, 321), (2165, 299), (2160, 299)]])
    return nozzle_segment(rows, n, 2, x, HH, HO, ((2231, 2292, 4.5), (2231, 2292, 4.5)),
                          [[(2236, 370), (2240, 371), (2240, 392), (2236, 392)], [(2284, 382), (2288, 382), (2288, 392), (2284, 392)]],
                          [[(2250, 316), (2270, 312), (2270, 292), (2279, 289), (2279, 285), (2241, 285), (2241, 289), (2250, 292)]])


def interstage_land():
    return turned([(2241, 280.6), (2279, 280.6), (2279, 285), (2241, 285)], radius=0)


def shroud_block(k):
    """Shroud segment over the blade tips, hung on the casing by two hooks."""
    m, n = (2200.5, 32) if k == 1 else (2318.5, 32)
    r = max(level(HO, m - 17), level(HO, m + 17))
    plate = band(HO, m - 17, m + 17, 0, r + 4.5 - level(HO, m))
    polygons = [plate]
    for s in (-1, 1):
        polygons.append([(m + s * a, b) for a, b in ((14.5, r + 3), (11.5, r + 3), (11.5, r + 10.5), (6.5, r + 10.5), (6.5, r + 14), (14.5, r + 14))])
    return one(arc_of(joined(*polygons), 180 / n - 0.05))


def hpt_case():
    """Turbine casing: hooks for the shrouds, stops for the nozzle flanges, clearance-control flanges outside."""
    polygons = [[(2150, 397), (2338, 397), (2338, 403), (2150, 403)], [(2150, 397), (2158, 397), (2158, 430), (2150, 430)],
                [(2329, 402), (2338, 402), (2338, 428), (2329, 428)], [(2177, 379), (2180.6, 379), (2180.6, 398), (2177, 398)],
                [(2240, 380), (2244, 380), (2244, 398), (2240, 398)], [(2288, 387), (2292, 387), (2292, 398), (2288, 398)]]
    for m in (2200.5, 2318.5):
        r = max(level(HO, m - 17), level(HO, m + 17))
        polygons += [[(m + s * a, b) for a, b in ((2.0, 398), (2.0, r + 6.3), (10.8, r + 6.3), (10.8, r + 10.0), (5.8, r + 10.0), (5.8, 398))] for s in (-1, 1)]
        polygons += [[(m + d - 2, 402), (m + d + 2, 402), (m + d + 2, 412), (m + d - 2, 412)] for d in (-7 if m < 2300 else -9, )]
    body = turned(*polygons, radius=0.6, sharp=[(2149, 2159, 396, 431), (2328, 2339, 401, 429)])
    return drill(drill(body, 2150, 2158, 419.0, 8.0, 72), 2329, 2338, 419.0, 7.0, 72)


def spray_ring(x, r, half=8.0, tall=6.0):
    """Active clearance control manifold: a box-section ring with impingement holes over the casing flange."""
    body = turned([(x - half, r), (x + half, r), (x + half, r + 2 * tall), (x - half, r + 2 * tall)], radius=2.0, sharp=[(x - half - 1, x + half + 1, r - 1, r + 1)])
    return one(cut_row(body, radial_pin(x, r - 2, r + tall, 2.4), 72))


GROUP_C, GROUP_T = "combustor", "hp_turbine"
SPEC = [
    (GROUP_C, "discharge_vane_segment", "hot_alloy", part(discharge_vanes)),
    (GROUP_C, "split_diffuser", "cast_alloy", part(split_diffuser)),
    (GROUP_C, "discharge_seal_land", "tube_bundle", part(seal_land)),
    (GROUP_C, "combustor_outer_case", "cast_alloy", part(outer_case)),
    (GROUP_C, "combustor_inner_case", "cast_alloy", part(inner_case)),
    (GROUP_C, "cooling_air_nozzle", "hot_alloy", part(cooling_nozzle)),
    (GROUP_C, "combustor_dome", "tint_bronze", part(dome)),
    (GROUP_C, "swirl_cup_outer", "tint_straw", part(swirl_cup, "outer")),
    (GROUP_C, "swirl_cup_inner", "tint_straw", part(swirl_cup, "inner")),
    (GROUP_C, "combustor_outer_liner", "tint_bronze", part(outer_liner)),
    (GROUP_C, "combustor_inner_liner", "tint_bronze", part(inner_liner)),
    (GROUP_C, "fuel_nozzle", "polished_steel", part(fuel_nozzle)),
    (GROUP_C, "fuel_manifold_pilot", "polished_alloy", part(manifold, 0)),
    (GROUP_C, "fuel_manifold_main", "polished_alloy", part(manifold, 1)),
    (GROUP_C, "fuel_pigtail_pilot", "polished_alloy", part(pigtail, 0)),
    (GROUP_C, "fuel_pigtail_main", "polished_alloy", part(pigtail, 1)),
    (GROUP_C, "igniter", "dark_steel", part(igniter)),
    (GROUP_C, "combustor_bolt_front", "fastener", part(bolt, 1792.0, 1814.0, 383.0, 7.0)),
    (GROUP_C, "diffuser_bolt", "fastener", part(bolt, 1811.0, 1825.0, 330.0, 6.0)),
    (GROUP_C, "inner_case_bolt", "fastener", part(bolt, 1985.0, 2008.0, 204.0, 6.0)),
    (GROUP_T, "hp_shaft", "dark_steel", part(hp_shaft)),
    (GROUP_T, "hp_shaft_shroud", "nozzle_alloy", part(shaft_shroud)),
    (GROUP_T, "hpt_inducer_disk", "hot_alloy", part(inducer_disk)),
    (GROUP_T, "hpt_disk_1", "hot_alloy", part(hpt_disk_1)),
    (GROUP_T, "hpt_interstage_seal", "hot_alloy", part(interstage_seal)),
    (GROUP_T, "hpt_disk_2", "hot_alloy", part(hpt_disk_2)),
    (GROUP_T, "hpt_aft_shaft", "dark_steel", part(aft_shaft)),
    (GROUP_T, "hpt_blade_1", "tint_straw", part(hpt_blade, 1)),
    (GROUP_T, "hpt_blade_2", "tint_straw", part(hpt_blade, 2)),
    (GROUP_T, "hpt_nozzle_1", "tint_bronze", part(hpt_nozzle, 1)),
    (GROUP_T, "hpt_nozzle_2", "tint_bronze", part(hpt_nozzle, 2)),
    (GROUP_T, "hpt_interstage_land", "tube_bundle", part(interstage_land)),
    (GROUP_T, "hpt_shroud_1", "hot_alloy", part(shroud_block, 1)),
    (GROUP_T, "hpt_shroud_2", "hot_alloy", part(shroud_block, 2)),
    (GROUP_T, "hpt_case", "cast_alloy", part(hpt_case)),
    (GROUP_T, "hpt_bolt_shaft", "fastener", part(bolt, *JOINT_C[:4])),
    (GROUP_T, "hpt_bolt_seal", "fastener", part(bolt, *JOINT_D[:4])),
    (GROUP_T, "hpt_bolt_aft", "fastener", part(bolt, *JOINT_E[:4])),
    (GROUP_T, "hpt_case_bolt", "fastener", part(bolt, 2142.0, 2158.0, 419.0, 8.0)),
    (GROUP_T, "hpt_cooling_ring_1", "polished_alloy", part(spray_ring, 2193.5, 413.0)),
    (GROUP_T, "hpt_cooling_ring_2", "polished_alloy", part(spray_ring, 2309.5, 413.0)),
]
REPEATS = {
    "discharge_vane_segment": (14, 0.0), "swirl_cup_outer": (CUPS, 0.0), "swirl_cup_inner": (CUPS, 0.0), "fuel_nozzle": (CUPS, 0.0),
    "fuel_pigtail_pilot": (CUPS, 0.0), "fuel_pigtail_main": (CUPS, 0.0), "igniter": (2, IGNITERS), "combustor_bolt_front": (60, 0.0),
    "diffuser_bolt": (40, 0.0), "inner_case_bolt": (48, 0.0), "hpt_blade_1": (76, 0.0), "hpt_blade_2": (70, 0.0), "hpt_nozzle_1": (23, 0.0),
    "hpt_nozzle_2": (24, 0.0), "hpt_shroud_1": (32, 0.0), "hpt_shroud_2": (32, 0.0), "hpt_bolt_shaft": (40, 0.0), "hpt_bolt_seal": (48, 0.0),
    "hpt_bolt_aft": (40, 0.0), "hpt_case_bolt": (72, 0.0),
}
