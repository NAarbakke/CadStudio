# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Goldfish X12 Explorer RIB as built in configurator build hBEbPBX10: twin Mercury V10 400 Verado.

Sources (models/x-12_autonomous/profile/, see its README):
  - goldfishboat.com/boats/x12-explorer, Technical Specifications: LOA 12.45 m (outboard), beam 3.6 m inflated /
    2.75 m deflated, draft to props 0.90 m, bridge clearance 2.3 m, four-stepped deep-V GRP/CRP hull.
  - build.goldfishboat.com build hBEbPBX10 (configurator): twin Mercury V10 400 Verado with front tie-bar and
    HD lower units, standard open top (no side or rear enclosure), 6 suspension seats with space behind, black
    tubes, white hull and hardtop, black deck, black engines (read from its 3D view).
  - side-x12e.png (the site's straight-on side elevation): every station below was measured from it at
    8.3 mm per pixel (12.45 m over its 1500 px), about +-25 mm: keel and forefoot line, tube centre height and
    diameter (0.32 m at the bow to 0.60 m aft), transom 11.33 m aft of the bow tip, tube cones 0.62 m past
    the transom, hardtop outline (windscreen base, roof, aft face) and the side opening.
  - Photographs and renders on the X12 page: plan shape of the collar, hardtop layout (raked windscreen, open
    sides, open back between two aft legs, roof rails), twin consoles with a passage to the cabin between them,
    suspension seats, grey grip pads and handles on the tubes, rubbing strake, aft deck hatch, foredeck hatch.

Coordinates in mm: X forward from the transom, Y to port, Z up from the keel at the transom.
Assumed (not in the sources): hull deadrise (22 deg at the transom, rising to the bow), chine and chine-flat
widths, step positions and their 18 mm depth, a flat deck across each station, cockpit well depth, hardtop wall
thickness (40 mm) and tumblehome, all interior dimensions (consoles, displays, wheel, seats), the outboards (an
appearance model of a Verado 400 V10 with a 25 in shaft: cowl, chaps, midsection, gearcase, 4-blade 16 in
propeller; sizes estimated, not from Mercury drawings), engine spacing (800 mm) and mounting height, the fittings
(cleats, handles, strakes, lights, roof rail) and every finish (lib/materials.py). Parts that rest on curved
surfaces (handles, pads, cleats, lights) are cut by what they sit on, so they meet it without overlapping.
"""
import sys
from math import cos, pi, radians, sin, tan
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # models/, for the shared lib/

import build123d as bd
from cad import glb, step, stl

from lib.materials import colour, look
from lib.shapes import blades, interp

# ----------------------------------------------------------------------------------------------- lines ---
# Collar (tube) centreline height and radius along X, measured from the side elevation (mm).
TUBE_Z = [(-620, 400), (-500, 385), (-330, 372), (-150, 368), (500, 400), (3000, 530), (5500, 640),
          (7500, 735), (8800, 820), (9900, 920), (10600, 1000), (11000, 1050), (11170, 1070)]
TUBE_R = [(-620, 175), (-500, 240), (-330, 285), (-150, 302), (500, 302), (3000, 282), (5500, 252),
          (7500, 226), (8800, 201), (9900, 183), (10600, 171), (11000, 164), (11170, 161)]
TUBE_Y0, TUBE_BOW = 1500.0, 11170.0       # tube centre half-breadth aft (3.6 m beam = 2 x (1500 + 300))
HULL_Y0, HULL_BOW = 1375.0, 11100.0       # hull sheer half-breadth aft (2.75 m deflated beam)
PARALLEL_TO = 5000.0                      # collar and sheer run parallel aft of here (photos), then round in
# keel line: level aft, forefoot rising to the stem (side elevation)
KEEL = [(0, 0), (9900, 0), (10080, 90), (10210, 180), (10330, 290), (10460, 460), (10580, 570),
        (10800, 720), (10960, 850), (11050, 1000)]
DEADRISE = [(0, 22), (1500, 22.5), (3000, 23), (4500, 24), (6000, 26), (7500, 29), (8500, 32), (9400, 36),
            (10000, 41), (10500, 47), (10850, 55), (11050, 62)]          # assumed
HULL_STATIONS = [0, 750, 1500, 2250, 3000, 3750, 4500, 5250, 6000, 6750, 7500, 8000, 8500, 9000, 9400, 9700,
                 10000, 10250, 10500, 10700, 10850, 10960, 11050]
STEPS = [1700, 3100, 4500, 5900]          # four steps (spec); positions and 18 mm depth assumed
STEP_H = 18.0
WELL = (2100, 6810, 950, 600)             # cockpit well: X from, X to, half-width, floor height (assumed)
PAD_T = 12.0                              # grip-foam deck thickness
FLOOR = WELL[3] + PAD_T                   # top of the cockpit floor


def plan(x, y0, bow):
    """Half-breadth of a line that runs parallel at y0 aft of PARALLEL_TO and rounds in to zero at `bow`."""
    if x <= PARALLEL_TO:
        return y0
    t = min(1.0, (x - PARALLEL_TO) / (bow - PARALLEL_TO))
    return y0 * max(0.0, 1 - t ** 2.2) ** 0.6


def tube_r(x):
    return interp(TUBE_R, x)


def tube_z(x):
    return interp(TUBE_Z, x)


def sheer_z(x):
    """Deck edge height: flush with the tube top aft (engines clamp there), lower inside the collar forward."""
    k = 1.0 if x <= 1500 else 0.4 if x >= 6000 else 1.0 - 0.6 * (x - 1500) / 4500
    return tube_z(x) + k * tube_r(x)


def section_dims(x):
    """(sheer half-breadth, sheer z, keel z, chine half-breadth, chine z, chine-flat width) at station x."""
    ys, zs, zk = max(plan(x, HULL_Y0, HULL_BOW), 60.0), sheer_z(x), interp(KEEL, x)
    beta = radians(interp(DEADRISE, x))
    yc = 0.84 * ys
    zc = zk + yc * tan(beta)
    if zc > zk + 0.72 * (zs - zk):            # bow: keep the chine below the sheer
        zc = zk + 0.72 * (zs - zk)
        yc = (zc - zk) / tan(beta)
    return ys, zs, zk, yc, zc, min(60.0, 0.5 * (ys - yc))


def hull_section(x):
    """Closed section at station x: keel, chine, chine flat, sheer each side, flat deck across."""
    ys, zs, zk, yc, zc, cw = section_dims(x)
    half = [(yc, zc), (yc + cw, zc - cw * tan(radians(4))), (ys, zs)]
    pts = [(x, -y, z) for y, z in reversed(half)] + [(x, 0, zk)] + [(x, y, z) for y, z in half]
    return bd.Wire.make_polygon(pts, close=True)


def hull_loft():
    return bd.Solid.make_loft([hull_section(x) for x in HULL_STATIONS])


def stepped(hull):
    """Cut each step: the bottom aft of a step is lifted STEP_H, fading back to the original over the run aft.

    The lifted bottom is the hull turned about a transverse axis at the start of the run; what the turned hull
    leaves of the original below the chines is the wedge removed, so the step face stands at the run's end.
    """
    out, edges = hull, [0.0] + STEPS
    for x0, x1 in zip(edges, edges[1:]):
        turned = hull.rotate(bd.Axis((x0, 0, 0), (0, 1, 0)), -STEP_H / (x1 - x0) * 180 / pi)
        top = section_dims(x0)[4] - 5
        slab = bd.Pos((x0 + x1) / 2 + 0.5, 0, (top - 100) / 2) * bd.Box(x1 - x0 - 1, 4000, top + 100)
        out = out - ((hull - turned) & slab)
    return out


def well_cutter():
    x0, x1, hw, floor = WELL
    face = bd.Plane.XY.offset(floor) * bd.RectangleRounded(x1 - x0, 2 * hw, 150)
    return bd.Pos((x0 + x1) / 2, 0, 0) * bd.extrude(face, amount=2500, dir=(0, 0, 1))


# -------------------------------------------------------------------------------------------- collar ---
TUBE_XS = [-620, -560, -500, -420, -330, -240, -150, 0, 500, 1500, 3000, 4200, 5000, 5800, 6600, 7400,
           8200, 8800, 9400, 9900, 10300, 10600, 10850, 11000, 11100, 11170]


def tube_centre(x):
    return bd.Vector(x, plan(x, TUBE_Y0, TUBE_BOW), tube_z(x))


def tube_frame(x):
    """Plane on the port tube's centreline at x: z along the tube, x 'up' (local y points inboard)."""
    if x >= TUBE_BOW - 1:
        t = bd.Vector(0, -1, 0)                 # the two halves meet square on the centreline
    else:
        t = (tube_centre(min(x + 15, TUBE_BOW)) - tube_centre(max(x - 15, TUBE_XS[0]))).normalized()
    up = bd.Vector(0, 0, 1)
    return bd.Plane(origin=tube_centre(x), x_dir=(up - t * up.dot(t)).normalized(), z_dir=t)


def tube_half():
    return bd.Solid.make_loft([bd.Wire(bd.Edge.make_circle(tube_r(x), tube_frame(x))) for x in TUBE_XS])


def mirrored(shape):
    return shape + shape.mirror(bd.Plane.XZ)


def band(xs, a0, a1, r_in, r_out):
    """Annular-sector band on the port tube through stations xs; angles from 'up' toward inboard (degrees)."""
    secs = []
    for x in xs:
        pl, r = tube_frame(x), tube_r(x)

        def p(rr, a):
            return pl.from_local_coords((rr * cos(radians(a)), rr * sin(radians(a)), 0))
        am = (a0 + a1) / 2
        secs.append(bd.Wire([
            bd.Edge.make_three_point_arc(p(r + r_in, a0), p(r + r_in, am), p(r + r_in, a1)),
            bd.Edge.make_line(p(r + r_in, a1), p(r + r_out, a1)),
            bd.Edge.make_three_point_arc(p(r + r_out, a1), p(r + r_out, am), p(r + r_out, a0)),
            bd.Edge.make_line(p(r + r_out, a0), p(r + r_in, a0))]))
    return bd.Solid.make_loft(secs)


def tube_top(x):
    return tube_centre(x) + bd.Vector(0, 0, tube_r(x))


def handle(x):
    """Grab handle on the port tube top at x: a patch and an arched loop along the tube."""
    top = tube_top(x)
    patch = bd.Pos(top.X, top.Y, top.Z) * bd.fillet(bd.Box(240, 80, 40).edges().filter_by(bd.Axis.Z), 30)
    loop = bd.Pos(top.X, top.Y, top.Z + 16) * bd.Rot(90, 0, 0) * bd.Torus(70, 12)
    loop = loop & bd.Pos(top.X, top.Y, top.Z + 16 + 50) * bd.Box(200, 60, 100)
    return patch + loop


def end_cap():
    """Cap on the port tube's aft cone, square to the tube at its end."""
    pl = tube_frame(TUBE_XS[0])
    cap = pl.location * (bd.Pos(0, 0, -16) * bd.Cylinder(150, 32))
    dome = pl.location * (bd.Pos(0, 0, -32) * bd.Sphere(60))
    return cap + (dome & (pl.location * bd.Pos(0, 0, -100) * bd.Box(400, 400, 136)))


# ------------------------------------------------------------------------------------------ hardtop ---
# Hardtop side outline (X, Z) from the side elevation: windscreen base, raked windscreen, roof, sloped aft face;
# carried below the deck and trimmed by the hull.
TOP_OUTLINE = [(2160, 600), (6850, 600), (6850, 1000), (5690, 1780), (5600, 1830), (5450, 1870),
               (5200, 1900), (4520, 1930), (3600, 1915), (3030, 1895), (2930, 1875), (2860, 1830)]
TOP_W0, TOP_W1 = 1090.0, 1000.0           # half-width at z=500 and z=2100 (tumblehome; assumed)
TOP_WALL = 40.0
SCREEN = ((6850, 1000), (5690, 1780))     # windscreen line (outer)
SIDE_OPENING = [(5560, 1680), (3560, 1680), (3560, 960), (5850, 960), (5690, 1150)]
AFT_HEADER = 1690                         # aft opening top


def xz_face(points):
    return bd.Face(bd.Wire.make_polygon([(x, 0, z) for x, z in points], close=True))


def through_y(face, half):
    return bd.extrude(face, amount=half, dir=(0, 1, 0), both=True)


def top_half_width(z):
    return TOP_W0 + (TOP_W1 - TOP_W0) * (z - 500) / 1600


def trapezoid(w0, w1):
    yz = [(-w0, 500), (w0, 500), (w1, 2100), (-w1, 2100)]
    face = bd.Face(bd.Wire.make_polygon([(0, y, z) for y, z in yz], close=True))
    return bd.extrude(face, amount=6000, dir=(1, 0, 0), both=True)


def screen_point(s, n=0.0):
    (x0, z0), (x1, z1) = SCREEN
    dx, dz = x1 - x0, z1 - z0
    length = (dx * dx + dz * dz) ** 0.5
    nx, nz = dz / length, -dx / length               # outward normal (forward, up)
    nx, nz = (-nx, -nz) if nz < 0 else (nx, nz)
    return x0 + s * dx + n * nx, z0 + s * dz + n * nz


def hardtop_shell(hull):
    env = through_y(xz_face(TOP_OUTLINE), 1200) & trapezoid(TOP_W0, TOP_W1)
    roof_edges = env.edges().filter_by(lambda e: e.center().Z > 1700 and abs(e.center().Y) > 800)
    env = bd.fillet(roof_edges, 60)
    shell = bd.offset(env, amount=-TOP_WALL, openings=env.faces().sort_by(bd.Axis.Z)[0])
    # aft opening between the two aft legs
    shell = shell - bd.Pos(2400, 0, (600 + AFT_HEADER) / 2) * bd.Box(1100, 2 * (TOP_W0 - 160), AFT_HEADER - 600)
    # windscreen opening
    a, b = screen_point(0.07, 150), screen_point(0.93, 150)
    c, d = screen_point(0.93, -150), screen_point(0.07, -150)
    shell = shell - through_y(xz_face([a, b, c, d]), TOP_W0 - 120)
    # open sides
    side = bd.fillet(xz_face(SIDE_OPENING).vertices(), 90)
    shell = shell - through_y(side, 1300)
    return shell - hull


def windscreen():
    t = TOP_WALL * 0.3
    a, b = screen_point(0.07, -TOP_WALL / 2 + t / 2), screen_point(0.93, -TOP_WALL / 2 + t / 2)
    c, d = screen_point(0.93, -TOP_WALL / 2 - t / 2), screen_point(0.07, -TOP_WALL / 2 - t / 2)
    return through_y(xz_face([a, b, c, d]), TOP_W0 - 120)


def roof_rail(shell):
    """Tubular rail along each roof edge, down the windscreen pillars, with crossbars and stanchions."""
    y = 930
    pts = [(6560, 1268), (5930, 1700), (5460, 1965), (2950, 1965)]
    rail = None
    for s in (1, -1):
        from lib.shapes import sweep
        side = sweep([(x, s * y, z) for x, z in pts], 32, 260)
        rail = side if rail is None else rail + side
        for x, z0, z1 in ((6400, 1260, 1376), (5900, 1600, 1720), (5000, 1880, 1965), (4000, 1880, 1965),
                          (3000, 1860, 1965)):
            rail = rail + bd.Pos(x, s * y, (z0 + z1) / 2) * bd.Cylinder(12, z1 - z0)
    for x in (2950, 5460):
        rail = rail + bd.Pos(x, 0, 1965) * bd.Rot(90, 0, 0) * bd.Cylinder(16, 2 * y)
    return rail - shell


# --------------------------------------------------------------------------------------------- helm ---
def console(y0, y1):
    """Console pod from the cockpit floor up under the windscreen; aft face sloped for a display."""
    prof = [(6000, FLOOR), (6650, FLOOR), (6650, 1040), (6500, 1150), (6260, 1150), (6000, 850)]
    face = bd.Face(bd.Wire.make_polygon([(x, y0, z) for x, z in prof], close=True))
    pod = bd.extrude(face, amount=y1 - y0, dir=(0, 1, 0))
    return bd.fillet(pod.edges().filter_by(bd.Axis.Y).filter_by(lambda e: e.center().Z > 1000), 25)


DASH = ((6260, 1150), (6000, 850))        # sloped aft face of the consoles


def dash_plane(y, s=0.5):
    (x0, z0), (x1, z1) = DASH
    d = bd.Vector(x1 - x0, 0, z1 - z0).normalized()
    n = bd.Vector(-d.Z, 0, d.X)
    n = n if n.X < 0 else -n                       # aft and up
    return bd.Plane(origin=(x0 + s * (x1 - x0), y, z0 + s * (z1 - z0)), x_dir=d, z_dir=n)


def display(y):
    pl = dash_plane(y, 0.48)
    return pl.location * bd.Pos(0, 0, 9) * bd.fillet(bd.Box(300, 440, 18).edges().filter_by(bd.Axis.Z), 12)


def wheel(y):
    pl = dash_plane(y, 0.55)
    shaft = pl.location * bd.Pos(0, 0, 60) * bd.Cylinder(22, 120)
    hub = pl.location * bd.Pos(0, 0, 135) * bd.Cylinder(45, 40)
    rim = pl.location * bd.Pos(0, 0, 150) * bd.Torus(180, 15)
    spokes = [pl.location * bd.Pos(0, 0, 150) * bd.Rot(0, 0, a) * bd.Pos(90, 0, 0) * bd.Rot(0, 90, 0)
              * bd.Cylinder(9, 170) for a in (90, 210, 330)]
    out = shaft + hub + rim
    for sp in spokes:
        out = out + sp
    return out


def throttle(y_face):
    """DTS binnacle on the inboard face of the starboard console with two levers."""
    body = bd.Pos(6150, y_face + 60, 980) * bd.fillet(bd.Box(170, 120, 150).edges(), 20)
    out = body
    for dy in (-25, 25):
        lever = bd.Pos(6060, y_face + 60 + dy, 1090) * bd.Rot(0, -35, 0) * bd.Cylinder(8, 170)
        knob = bd.Pos(6010, y_face + 60 + dy, 1160) * bd.Sphere(22)
        out = out + lever + knob
    return out


def cabin_door():
    return bd.Pos(WELL[1] - 10, 0, (FLOOR + 940) / 2) * bd.Box(20, 520, 940 - FLOOR)


# ------------------------------------------------------------------------------------------ seating ---
SEAT_ROWS = (5450, 4700, 3950)             # 6 seats "space behind": three rows of two
SEAT_Y = 480


def seat(x, y):
    """Suspension (jockey) seat: shell with bolsters, backrest and grab bar, on a pedestal."""
    pan = bd.Pos(x + 30, y, 910) * bd.fillet(bd.Box(440, 470, 100).edges(), 30)
    bolsters = [bd.Pos(x + 10, y + s * 205, 985) * bd.fillet(bd.Box(320, 60, 70).edges(), 25) for s in (1, -1)]
    back = bd.Pos(x - 210, y, 1135) * bd.Rot(0, -8, 0) * bd.fillet(bd.Box(100, 470, 450).edges(), 30)
    bar = bd.Pos(x - 270, y, 1385) * bd.Rot(90, 0, 0) * bd.Cylinder(14, 420)
    posts = [bd.Pos(x - 262, y + s * 200, 1330) * bd.Cylinder(12, 120) for s in (1, -1)]
    out = pan + back + bar
    for b in bolsters + posts:
        out = out + b
    return out


def pedestal(x, y):
    base = bd.Pos(x, y, FLOOR + 8) * bd.fillet(bd.Box(360, 360, 16).edges().filter_by(bd.Axis.Z), 40)
    column = bd.Pos(x, y, (FLOOR + 16 + 860) / 2) * bd.Cylinder(60, 860 - FLOOR - 16)
    damper = bd.Pos(x - 95, y, (FLOOR + 16 + 840) / 2) * bd.Cylinder(22, 840 - FLOOR - 16)
    return base + column + damper


# --------------------------------------------------------------------------------------- outboards ---
ENGINE_Y = 400.0                          # half the engine spacing (assumed)
PLATE_Z = 65.0                            # anti-ventilation plate underside (assumed)
CLAMP_TOP = 700.0                         # 25 in shaft: plate to clamp top 635 mm
AXIS_Z = -150.0                           # propeller shaft height


def rounded_rect(z, xf, xr, w, r):
    return (bd.Plane((0.5 * (xf + xr), 0, z)) * bd.RectangleRounded(xf - xr, w, r)).faces()[0].outer_wire()


def ellipse(z, xc, a, b):
    return bd.Wire(bd.Edge.make_ellipse(a, b, bd.Plane((xc, 0, z))))


COWL = [(900, -200, -980, 540, 150), (1060, -165, -1050, 640, 180), (1300, -150, -1080, 660, 200),
        (1500, -185, -1070, 630, 200), (1650, -280, -1020, 520, 180), (1700, -380, -960, 360, 140)]
CHAPS = [(680, -240, -720, 300, 100), (790, -215, -860, 430, 130), COWL[0]]


def outboard():
    """One Verado-style outboard at Y=0, transom at X=0: {part: shape}."""
    cowl = bd.Solid.make_loft([rounded_rect(*s) for s in COWL])
    lo, hi = 1060, 1080
    big = 4000
    parts = {
        "cowl_top": cowl & bd.Pos(0, 0, hi + big / 2) * bd.Box(big, big, big),
        "cowl_band": cowl & bd.Pos(0, 0, (lo + hi) / 2) * bd.Box(big, big, hi - lo),
        "cowl_base": cowl & bd.Pos(0, 0, lo - big / 2) * bd.Box(big, big, big),
        "chaps": bd.Solid.make_loft([rounded_rect(*s) for s in CHAPS]),
        "midsection": bd.Solid.make_loft([ellipse(PLATE_Z + 20, -440, 230, 80), ellipse(400, -450, 245, 95),
                                          ellipse(680, -480, 238, 148)]),
    }
    outline = bd.Face(bd.Wire.make_polygon([(-200, 220, 0), (-720, 160, 0), (-720, -160, 0), (-200, -220, 0)],
                                           close=True))
    outline = bd.fillet(outline.vertices(), 60)
    parts["cavitation_plate"] = bd.Pos(0, 0, PLATE_Z) * bd.extrude(outline, amount=20)
    strut = bd.Solid.make_loft([ellipse(PLATE_Z, -430, 220, 45), ellipse(AXIS_Z, -420, 230, 40)])
    nose = bd.Spline((-150, 0, 0), (-180, 0, 52), (-240, 0, 78), (-320, 0, 86), tangents=[(0, 0, 1), (-1, 0, 0)])
    prof = bd.Wire([nose, bd.Edge.make_line((-320, 0, 86), (-640, 0, 86)), bd.Edge.make_line((-640, 0, 86), (-700, 0, 66)),
                    bd.Edge.make_line((-700, 0, 66), (-700, 0, 0)), bd.Edge.make_line((-700, 0, 0), (-150, 0, 0))])
    torpedo = bd.Pos(0, 0, AXIS_Z) * bd.revolve(bd.Face(prof), bd.Axis.X, 360)
    skeg = bd.extrude(xz_face([(-470, AXIS_Z), (-700, AXIS_Z), (-690, -420), (-610, -420)]), amount=11, dir=(0, 1, 0),
                      both=True)
    parts["gearcase"] = strut + torpedo + skeg
    hub_prof = [(-700, 0), (-700, 62), (-770, 58), (-835, 48), (-865, 26), (-875, 0)]
    hub = bd.Pos(0, 0, AXIS_Z) * bd.revolve(xz_face(hub_prof), bd.Axis.X, 360)
    blade_sections = [(50, 150, 12, 48, 6), (110, 205, 9, 56, 5), (165, 185, 6, 63, 4), (200, 90, 3, 68, 3)]
    parts["propeller"] = hub + bd.Pos(0, 0, AXIS_Z) * blades(-765, blade_sections, 4)
    bracket = (bd.Pos(-12.5, 0, (330 + CLAMP_TOP) / 2) * bd.Box(25, 440, CLAMP_TOP - 330)
               + bd.Pos(-132.5, 200, 540) * bd.Box(215, 30, 320) + bd.Pos(-132.5, -200, 540) * bd.Box(215, 30, 320)
               + bd.Pos(-180, 0, 650) * bd.Rot(90, 0, 0) * bd.Cylinder(45, 400))
    parts["clamp_bracket"] = bracket
    bolts = None
    for y in (150, -150):
        for z in (420, 640):
            head = bd.Pos(-32, y, z) * bd.Rot(0, 90, 0) * bd.extrude(bd.RegularPolygon(12, 6, major_radius=False),
                                                                     amount=14, both=True)
            bolts = head if bolts is None else bolts + head
    parts["transom_bolts"] = bolts
    parts["steering_arm"] = bd.Pos(-157.5, 0, 820) * bd.Box(95, 40, 30)
    return parts


ENGINE_FINISH = {"cowl_top": "cowl_black", "cowl_band": "polished_alloy", "cowl_base": "satin_black",
                 "chaps": "satin_black", "midsection": "satin_black", "cavitation_plate": "satin_black",
                 "gearcase": "satin_black", "propeller": "machined_steel", "clamp_bracket": "dark_steel",
                 "transom_bolts": "fastener", "steering_arm": "machined_steel"}


def tie_bar():
    rod = bd.Pos(-110, 0, 820) * bd.Rot(90, 0, 0) * bd.Cylinder(16, 2 * ENGINE_Y + 60)
    ends = [bd.Pos(-110, s * ENGINE_Y, 820) * bd.Sphere(26) for s in (1, -1)]
    return rod + ends[0] + ends[1]


# ------------------------------------------------------------------------------------------ fittings ---
def cleat(x, y, z):
    base = bd.Pos(x, y, z + 6) * bd.fillet(bd.Box(150, 44, 24).edges().filter_by(bd.Axis.Z), 18)
    posts = [bd.Pos(x + s * 40, y, z + 30) * bd.Box(26, 30, 40) for s in (1, -1)]
    horn = bd.Pos(x, y, z + 60) * bd.fillet(bd.Box(250, 30, 24).edges(), 11)
    return base + posts[0] + posts[1] + horn


def nav_light(x, z, side):
    y = side * (top_half_width(z) - 8)
    return bd.Pos(x, y, z) * bd.fillet(bd.Box(110, 50, 50).edges(), 10)


# ------------------------------------------------------------------------------------------ assembly ---
def part(shape, label, finish):
    shape.label = label
    shape.material = look(finish)
    shape.color = colour(finish)
    return shape


def group(label, children):
    return bd.Compound(children=children, label=label)


def pad_outline(x0, x1, inset, step_x=250):
    xs = list(range(int(x0), int(x1), step_x)) + [x1]
    port = [(x, max(40.0, plan(x, HULL_Y0, HULL_BOW) - inset)) for x in xs]
    pts = [(x, y, 0) for x, y in port] + [(x, -y, 0) for x, y in reversed(port)]
    return bd.Face(bd.Wire.make_polygon(pts, close=True))


def rect_face(x0, x1, hw, r=40):
    return bd.Pos((x0 + x1) / 2, 0, 0) * bd.RectangleRounded(x1 - x0, 2 * hw, r).faces()[0]


def layer(hull, face, t):
    """Material t thick on the hull's upward faces inside an XY outline."""
    return (bd.Pos(0, 0, t) * hull - hull) & bd.extrude(face, amount=2500, dir=(0, 0, 1))


AFT_HATCH = (300, 1800, 700)
SKYLIGHT = (7600, 8300, 320)


def build():
    hull = stepped(hull_loft()) - well_cutter()
    collar = mirrored(tube_half()) - hull
    shell = hardtop_shell(hull)

    deck_face = pad_outline(80, 10750, 160)
    deck_face = deck_face - rect_face(*AFT_HATCH) - rect_face(*SKYLIGHT)
    deck = layer(hull, deck_face, PAD_T) - shell
    aft_hatch = layer(hull, rect_face(AFT_HATCH[0] + 12, AFT_HATCH[1] - 12, AFT_HATCH[2] - 12), PAD_T + 6)
    skylight = layer(hull, rect_face(SKYLIGHT[0] + 10, SKYLIGHT[1] - 10, SKYLIGHT[2] - 10, 60), 22)

    pads = None
    for x0, x1 in ((150, 1850), (1950, 3650), (3750, 5450), (5550, 7250)):
        p = band([x0, (x0 + x1) / 2, x1], -38, 38, -15, 9)
        pads = p if pads is None else pads + p
    pads = mirrored(pads) - collar
    strakes = mirrored(band(TUBE_XS[2:], -100, -82, -15, 26) + band(TUBE_XS[2:], -138, -130, -15, 14)) - collar
    handles = None
    for x in (1900, 3700, 5500, 7400, 8800, 9900):
        h = handle(x)
        handles = h if handles is None else handles + h
    handles = mirrored(handles) - collar
    caps = mirrored(end_cap())

    rail = roof_rail(shell)
    glass = windscreen()
    roof_hatch = (bd.Pos(4000, 0, 1950) * bd.fillet(bd.Box(640, 700, 120).edges().filter_by(bd.Axis.Z), 50)) - shell
    roof_hatch = roof_hatch & bd.Pos(4000, 0, 1950) * bd.Box(700, 800, 2 * (1950 - 1870))
    lights = [part(nav_light(6200, 1250, 1) - shell, "nav_light_port", "lens_red"),
              part(nav_light(6200, 1250, -1) - shell, "nav_light_starboard", "lens_green")]
    mast = (bd.Pos(3000, 0, 1990) * bd.Cylinder(12, 220) + bd.Pos(3000, 0, 2110) * bd.Sphere(35)) - shell
    lights.append(part(mast, "all_round_light", "lens_white"))

    helm = [part(console(300, 900), "console_port", "gelcoat_white"),
            part(console(-900, -300), "console_starboard", "gelcoat_white"),
            part(display(600), "display_port", "display_glass"),
            part(display(-600), "display_starboard", "display_glass"),
            part(wheel(-600), "steering_wheel", "vinyl_black"),
            part(throttle(-300), "throttle_binnacle", "satin_black"),
            part(cabin_door(), "cabin_door", "smoked_glass")]

    seating = []
    for r, x in enumerate(SEAT_ROWS, 1):
        for side, y in (("port", SEAT_Y), ("starboard", -SEAT_Y)):
            seating.append(part(seat(x, y), f"seat_{r}_{side}", "vinyl_black"))
            seating.append(part(pedestal(x, y), f"seat_pedestal_{r}_{side}", "anodised_alu"))

    engines = []
    for side, s in (("port", 1), ("starboard", -1)):
        ob = outboard()
        engines.append(group(f"outboard_{side}", [part(bd.Pos(0, s * ENGINE_Y, 0) * shape, f"{name}_{side}",
                                                       ENGINE_FINISH[name]) for name, shape in ob.items()]))
    engines.append(part(tie_bar(), "front_tie_bar", "machined_steel"))

    decked = hull + deck
    cleats = None
    for x, y in ((300, 1150), (300, -1150), (10000, 300), (10000, -300)):
        c = cleat(x, y, sheer_z(x) + PAD_T - 14)
        cleats = c if cleats is None else cleats + c
    cleats = cleats - decked

    return bd.Compound(children=[
        group("hull", [part(hull, "hull_shell", "gelcoat_white")]),
        group("deck", [part(deck, "deck_grip_foam", "grip_foam_black"),
                       part(aft_hatch, "aft_deck_hatch", "grip_foam_black"),
                       part(skylight, "foredeck_skylight", "smoked_glass"),
                       part(cleats, "mooring_cleats", "anodised_alu")]),
        group("collar", [part(collar, "tube_collar", "hypalon_black"),
                         part(pads, "tube_grip_pads", "grip_pad_grey"),
                         part(strakes, "rubbing_strakes", "hypalon_black"),
                         part(handles, "tube_handles", "hypalon_black"),
                         part(caps, "tube_end_caps", "satin_black")]),
        group("hardtop", [part(shell, "hardtop_shell", "gelcoat_white"),
                          part(glass, "windscreen", "smoked_glass"),
                          part(rail, "roof_rail", "anodised_alu"),
                          part(roof_hatch, "roof_hatch", "smoked_glass"), *lights]),
        group("helm", helm),
        group("seating", seating),
        group("drivetrain", engines),
    ], label="Goldfish X12 Explorer")


@glb("../GLB/goldfish_x12.glb", tolerance=1.0, angle=14.3)
@stl("../STL/goldfish_x12.stl")
@step("../STEP/goldfish_x12.step")
def goldfish_x12():
    return build()


if __name__ == "__main__":
    goldfish_x12()
