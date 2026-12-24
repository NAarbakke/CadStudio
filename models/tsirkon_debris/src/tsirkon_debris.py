# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Tsirkon rear (control) section, as the wreck photographed in Kyiv (profile/pravda_debris.jpg) and as new. Units mm.

`tsirkon_debris` is the wreck; `tsirkon_rear_section` is the same part undamaged, with its four fins deployed.
Both are exterior likenesses, not working mechanisms. +X runs aft from the forward rim, Z is up, and the
well that faces the camera in the photograph faces -Y.

What it is: a round core that tapers aft, with four box-shaped lands standing on it at 45°, 135°, 225° and 315°.
The wells between the lands are where the four folding fins lay. The lands keep the full Ø670; the core falls
from Ø670 at the forward rim to Ø569, so each well starts at nothing and deepens aft.
  - A land has parallel walls. The hinge-side wall is straight; the far wall steps in between x = 340 and 720,
    following the swept edge of the folded fin. Bright cladding plates cover that far wall.
  - Its top is two flat facets meeting in a crease, not a curve. Where the round skin meets the first facet
    (x = 302) it leaves the pointed "crescent" of the photograph.
  - Strip plates with slotted screws cover the facets. In them sits the fin-shaft fitting, a disc with a square
    socket, over an open notch that a row of hinge barrels closes at the wall.
  - The aft end is an open, sooted mouth with a stepped ring and four trapezoidal tabs.
The four fins are one shape. On the wreck two are left: one still on its shaft on the far lower land, folded most of
the way back, and one lying loose under the section. The other sockets are empty.

Where the numbers come from (profile/README.md): the camera of the photograph was solved from traced edges with
Ø670 as the scale, and every position below was read through it (edges fit to 1-2.5 px, about 2-5 mm). Patent
RU2568974C1 Fig. 1 gives the same core/skin ratio (0.82; 0.85 here) and the four-fold symmetry; its Figs. 3-4 show the hinged
flap over the shaft notch. Luftlage figs. 1 and 3 give the land outline and the fin planform.
The fin's size is checked four ways: Luftlage's flat-on view (span 272), the patent's tip radius (281 showing), the
far fin in the photograph (240-285), and the width of the well it folds into (at most about 275).
Assumed: everything the photograph hides (bore depth, closed forward end, three of the four stations, which repeat
the visible one), plate and wall thicknesses, notch depth, screw sizes, fin thickness and hub, the loose fin's height above ground.
As new, the polished steel is read off the photograph's bare plates and the green liner follows Luftlage; the dark
bore and the closed cover over the shaft notch are assumed.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # models/, for the shared lib/

import build123d as bd
from cad import glb, step, stl
from cad.build123d import paint
from lib.materials import colour
from lib.shapes import labelled

R = 335.0                          # given: Ø670
X_END, X_LIP = 942.0, 954.5        # aft face of the lands, aft lip of the ring
X_RIM = 41.0                       # end of the forward rim; the wells start here
X_FLOOR, R_CORE = 426.5, 284.5     # the core stops tapering here
R_BORE, X_BORE = 244.0, 300.0      # mouth radius (measured), depth (assumed)
STATIONS = {1: 45.0, 2: -45.0, 3: -135.0, 4: 135.0}   # land -> angle; 1 is the land on top in the photograph

# land: w across it (+ away from the hinge side), n along its radius
W_HINGE = -90.0
KEYS = (302.0, 340.0, 388.0, 422.0, 702.0, 720.0, X_END)
LEAN = 0.2                         # the far wall leans out towards its foot
X_CRESCENT, X_STRIPS = 302.0, 388.0
STRIP_T = 3.0
SEAMS = (X_STRIPS, 436.0, 494.0, 555.0, 597.0, 628.0, 699.0, 768.0, 807.0, X_END)
WALL_SEAMS = (392.0, 630.0, 792.0, X_END)   # plates on the hinge-side wall; the middle one sits below the flap
RAIL_SEAMS = (335.0, 390.0, 619.0, 715.0, 815.0, X_END)
DISC = (700.0, -27.0)              # fin-shaft fitting (x, w)
X_LINER, R_LINER = 481.0, 287.0
HOLE = (744.0, 10.0)               # in the well: x, distance from its middle

# fin: root and tip from the leading to the trailing edge (x), heights of root and tip above the facet at the fitting
FIN_ROOT, FIN_TIP, FIN_H = (310.0, 935.0), (805.0, 935.0), (5.0, 270.0)
FIN_T = (24.0, 16.0)               # thickness at root and tip; the photograph shows about 15-24
FOLD_PIN = (43.0, 30.0)            # fold axis: beside the shaft towards the hinge side, and below the facet
FAR_FIN = (87.0, 10.4)             # wreck, land 3: folded this far back, and turned about the shaft
LOOSE_FIN = ((730.2, 16.4, -379.4), (0.9797, -0.0839, 0.1820), (-0.0819, -0.9965, -0.0186))   # origin, aft, spanwise


def lerp(x, xs, ys):
    for x0, x1, y0, y1 in zip(xs, xs[1:], ys, ys[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (max(x, x0) - x0) / (x1 - x0)
    return ys[-1]


def core_radius(x):
    return lerp(x, (X_RIM, X_FLOOR), (R, R_CORE))


def far_edge(x):
    return lerp(x, (340.0, 720.0), (177.0, 90.0))


def key_points(x):
    """Top of a land at a key station, hinge side to far side: edge, crease, middle of the second facet, edge."""
    crease = math.radians(lerp(x, (422.0, 702.0), (12.5, 4.0)))
    far = math.asin(far_edge(x) / R)
    mid = (crease + far) / 2
    chord = math.cos((far - crease) / 2)         # 1 keeps the middle on the round skin, `chord` makes the facet flat
    rm = R * lerp(x, (X_STRIPS, 702.0), (1.0, chord))
    return [(W_HINGE, math.sqrt(R * R - W_HINGE ** 2)), (R * math.sin(crease), R * math.cos(crease)),
            (rm * math.sin(mid), rm * math.cos(mid)), (R * math.sin(far), R * math.cos(far))]


def top_points(x):
    for a, b in zip(KEYS, KEYS[1:]):
        if x <= b:
            t = (x - a) / (b - a)
            return [(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) for p, q in zip(key_points(a), key_points(b))]
    return key_points(KEYS[-1])


def on_top(x, w):
    """Point (w, n) of the land's top above w, and the tilt of the facet there in degrees."""
    pts = top_points(x)
    for (w0, n0), (w1, n1) in zip(pts, pts[1:]):
        if w <= w1 or (w1, n1) == pts[-1]:
            return n0 + (n1 - n0) * (w - w0) / (w1 - w0), math.degrees(math.atan2(n1 - n0, w1 - w0))


# --- small tools; station frame: x aft, y = w, z = n (radial) -----------------------------------------------------

def station(angle):
    a = math.radians(angle)
    return bd.Plane(origin=(0, 0, 0), x_dir=(1, 0, 0), z_dir=(0, -math.cos(a), math.sin(a))).location


def section(x, points):
    return bd.Face(bd.Wire(bd.Polyline(*[(x, w, n) for w, n in points], close=True).edges()))


def skin(x0, x1, points_at, stops=KEYS):
    """Ruled solid through the sections points_at(x), with a section at every stop between x0 and x1."""
    xs = [x0, *[s for s in stops if x0 + 1e-6 < s < x1 - 1e-6], x1]
    solids = [bd.loft([section(a, points_at(a)), section(b, points_at(b))], ruled=True) for a, b in zip(xs, xs[1:])]
    return solids[0] if len(solids) == 1 else solids[0].fuse(*solids[1:])


def turned(points):
    """Solid of revolution about X from (x, r) points."""
    face = bd.Face(bd.Wire(bd.Polyline(*[(x, 0, r) for x, r in points], close=True).edges()))
    return bd.revolve(face, bd.Axis.X, 360)


def tube(x0, x1, r0, r1):
    return turned([(x0, r0), (x1, r0), (x1, r1), (x0, r1)])


def block(x0, x1, y0, y1, z0, z1):
    return bd.Box(x1 - x0, y1 - y0, z1 - z0).moved(bd.Location(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)))


def post(r, z0, z1, x=0.0, y=0.0):
    return bd.Cylinder(r, z1 - z0).moved(bd.Location((x, y, (z0 + z1) / 2)))


def outline(points, z0, z1):
    face = bd.Face(bd.Wire(bd.Polyline(*[(x, y, z0) for x, y in points], close=True).edges()))
    return bd.extrude(face, amount=z1 - z0, dir=(0, 0, 1))


def facet_frame():
    """Frame on the first facet at the fitting: u = x - 700, v across, h out of the facet."""
    n, tilt = on_top(*DISC)
    return bd.Location((DISC[0], DISC[1], n)) * bd.Location((0, 0, 0), (tilt, 0, 0))


def screw(dia, slot):
    head = post(dia / 2, 0.35, 1.4)
    return head - block(-dia, dia, -0.9, 0.9, 0.55, 2).rotate(bd.Axis.Z, slot)


# --- body ----------------------------------------------------------------------------------------------------------

def far_wall(x, out=0.0):
    """(w, n) at the top of the far wall and a function giving w lower down."""
    top = far_edge(x) + out
    n = math.sqrt(R * R - far_edge(x) ** 2)
    return top, n, lambda z: top + LEAN * (n - z)


def bulk(x, drop=0.0, out=0.0):
    """Full section of a land down into the core; `out` grows both walls (to trim the parts beside it)."""
    pts = [(w, n - drop) for w, n in top_points(max(x, KEYS[0]))]
    top, _, at = far_wall(x, out)
    pts[0], pts[-1] = (W_HINGE - out, pts[0][1]), (top, pts[-1][1])
    return [(W_HINGE - out, 180.0), *pts, (at(180.0), 180.0)]


def front_land(out=0.0):
    """The part of a land under the round skin, with the first facet cut flat from the crescent on."""
    def tall(x):
        _, _, at = far_wall(x, out)
        return [(W_HINGE - out, 180.0), (W_HINGE - out, 345.0), (at(345.0), 345.0), (at(180.0), 180.0)]
    land = skin(X_RIM - 6, X_STRIPS, tall, stops=(340.0,)) & tube(X_RIM - 6, X_STRIPS, 150.0, R)
    (w0, n0), (w1, n1) = top_points(X_CRESCENT)[:2]
    slope = (n1 - n0) / (w1 - w0)
    chip = section(X_CRESCENT, [(w0 - 5, n0 - 5 * slope), (w1, n1), (w1, n1 + 30), (w0 - 5, n0 + 30)])
    return land - bd.extrude(chip, amount=X_STRIPS - X_CRESCENT + 1, dir=(1, 0, 0))


def fitting_pocket():
    """Round pocket under the disc and the notch from it to the wall, whose lip stays lower for the hinge barrels."""
    return post(38, -58.5, 20) + post(41.6, -7.6, 20) + block(-36, 36, -57, 0, -58.5, 20) + block(-36, 36, -80, -50, -11, 20)


def body():
    core = turned([(0, 0), (0, 331), (4, R), (33, R), (35, 332.5), (39, 332.5), (X_RIM, R), (X_FLOOR, R_CORE), (936, R_CORE), (936, 0)])
    land = front_land().fuse(skin(X_STRIPS, X_END, lambda x: bulk(x, STRIP_T)))
    shape = core.fuse(*[land.moved(station(a)) for a in STATIONS.values()])
    shape -= tube(936, 960, 0, R_CORE)
    shape -= turned([(X_BORE - 70, 0), (X_BORE - 70, 150), (X_BORE, R_BORE), (940, R_BORE), (940, 0)])
    for a in STATIONS.values():
        shape -= post(7, 230, 300, *HOLE).moved(station(a - 45))
        shape -= fitting_pocket().moved(station(a) * facet_frame())   # after the union: it reaches into the core
    return shape


def paint_body(shape, tones):
    """Tones for the inside, the hinge-side walls and aft faces, the rim, the far walls and the floor of the wells.
    None keeps the body's finish."""
    inside, dark_wall, rim, wall, floor = groups = [[] for _ in tones]
    for f in shape.faces():
        c = f.center()
        r, n = math.hypot(c.Y, c.Z), f.normal_at()
        radial = (n.Y * c.Y + n.Z * c.Z) / max(r, 1e-6)
        if radial < -0.3 or (c.X > 200 and r < 100):
            inside.append(f)                            # inside the mouth and the pockets
        elif c.X > X_END - 7 and n.X > 0.9:
            dark_wall.append(f)                         # aft faces of the lands
        elif abs(radial) < 0.6 and abs(n.X) < 0.4 and r > R_CORE - 5:
            a = math.atan2(c.Z, -c.Y)                   # walls: on the wreck the far one is bright, the hinge side sooted
            (wall if n.Y * math.sin(a) + n.Z * math.cos(a) > 0 else dark_wall).append(f)
        elif c.X < 40:
            rim.append(f)                               # forward rim
        elif radial > 0.6 and r < R - 6:
            floor.append(f)                             # floor of the wells
    for tone, faces in zip(tones, groups):
        if tone and faces:                              # a painted face has a colour only, not the body's metal finish
            paint(shape, faces, tone)


def aft_ring():
    ring = turned([(936, R_BORE), (936, R_CORE), (941, R_CORE), (942, 271), (946, 271), (946.5, 267), (949, 267),
                   (949.5, 270), (953, 270), (X_LIP, 268.5), (X_LIP, R_BORE)])
    tab = outline([(945, -44), (956, -44), (972, -26), (989, -24), (989, 24), (972, 26), (956, 44), (945, 44)], 200, 300)
    tab &= tube(940, 995, 258, 265)
    return ring.fuse(*[tab.moved(station(a - 45)) for a in STATIONS.values()])


# --- parts of one land ---------------------------------------------------------------------------------------------

def strips():
    """Strip plates over both facets; round the fitting they leave room for two small darker plates."""
    def band(x):
        top = top_points(x)
        return top + [(w, n - STRIP_T) for w, n in reversed(top)]
    out = []
    keep_out = (post(42, -9, 9) + block(-71.5, 68.5, -90, 21.5, -9, 9)).moved(facet_frame())
    for x0, x1 in zip(SEAMS, SEAMS[1:]):
        plate = skin(x0 + 0.6, x1 - (0 if x1 == X_END else 0.6), band)
        if x1 == X_END:       # the aft plate is two, parted along the crease
            w = top_points(x1)[1][0]
            out += [plate & block(x0, x1 + 1, -200, w - 0.4, 250, 400), plate & block(x0, x1 + 1, w + 0.4, 200, 250, 400)]
        else:
            out.append(plate - keep_out if x1 > 600 and x0 < 769 else plate)
    return out


def side_plates():
    trim = post(42, -9, 9) + block(-36.5, 36.5, -90, 0, -9, 9)
    plates = (block(-71, -36.5, -62.8, 21, -2.4, -0.9) + block(36.5, 68, -62.8, 21, -2.4, -0.9)) - trim
    return bd.Compound([s for s in plates.solids()]).moved(facet_frame())


def fitting(torn):
    """The disc with its square socket on a round housing; on the wreck it is turned and a torn tongue shows inside."""
    f = post(35, -58, -7) + post(41, -7, 1.2)
    f = bd.chamfer(f.edges().filter_by(bd.GeomType.CIRCLE).sort_by(bd.Axis.Z)[-1:], 0.8)
    if not torn:
        return (f - block(-19, 19, -19, 19, -50, 9)).moved(facet_frame())
    f -= block(-19, 19, -19, 19, -50, 9).rotate(bd.Axis.Z, 38)
    f += block(-19.5, 2, -5, 5, -50, -12).rotate(bd.Axis.Z, 38)
    return f.moved(facet_frame())


def notch_cover():
    """The flap closed over the notch once the fin is up (patent Fig. 4)."""
    return (block(-35.6, 35.6, -56, 0, -2.4, -0.9) - post(41.9, -9, 9)).moved(facet_frame())


def flap_hinge():
    """Barrels of the notch's flap along the wall's edge, and what is left of its leaf on either side."""
    barrels = [bd.Cylinder(4.6, b - a, rotation=(0, 90, 0)).moved(bd.Location(((a + b) / 2, -61, -6.2)))
               for a, b in ((-34, -13), (-12, 11), (12, 34))]
    leaves = [block(-64, -37, -67.2, -65.0, -12, -3), block(37, 88, -67.2, -65.0, -13, -4)]
    return bd.Compound(barrels + leaves).moved(facet_frame())


def screw_places():
    """(x, w, diameter) on the strips, by the rows seen in the photograph."""
    places = []
    for x0, x1 in zip(SEAMS[:-2], SEAMS[1:-1]):
        x = x0 + 0.36 * (x1 - x0)
        pts = top_points(x)
        crease, far = pts[1][0], pts[3][0]
        rows = [-79.0, -29.0] if not 600 < x < 768 else []
        for w in (*rows, crease - 9, crease + 13, far - 11):
            places.append((x, w, 18.0 if x0 == 768.0 and w == crease - 9 else 13.0))
    return places + [(x, w, 13.0) for x in (821.0, 909.0) for w in (-78.0, 13.0)]


def strip_screws():
    out = []
    for i, (x, w, dia) in enumerate(screw_places()):
        n, tilt = on_top(x, w)
        out.append(screw(dia, 20 + 47 * i % 180).moved(bd.Location((x, w, n)) * bd.Location((0, 0, 0), (tilt, 0, 0))))
    small = [(-55, -50), (-53, -2), (51, -50), (48, 0)]
    out += [screw(11, 30 + 50 * i).moved(facet_frame() * bd.Location((u, v, -0.9))) for i, (u, v) in enumerate(small)]
    on_disc = [(33 * math.cos(math.radians(a)), 33 * math.sin(math.radians(a))) for a in (62, 100, 152, 242, 280, 332)]
    out += [screw(8, 15 + 70 * i).moved(facet_frame() * bd.Location((u, v, 1.2))) for i, (u, v) in enumerate(on_disc)]
    return bd.Compound(out)


def rail():
    """Bright cladding plates on the far wall."""
    def plate(x):
        top, n, at = far_wall(x)
        out = 2.5
        foot = n
        while math.hypot(at(foot) + out, foot) > max(core_radius(x), R_LINER if x > X_LINER - 5 else 0) + 1.5:
            foot -= 0.25
        low = foot + 0.5
        return [(top + 0.05, n), (top + out, math.sqrt(R * R - (top + out) ** 2)), (at(low) + out, low), (at(low) + 0.05, low)]
    stops = (340.0, X_FLOOR, X_LINER - 5, X_LINER, 560.0, 640.0, 720.0)
    return [skin(a + 0.4, b - 0.4, plate, stops) for a, b in zip(RAIL_SEAMS, RAIL_SEAMS[1:])]


def wall_plates(edge=0.6):
    """Screwed plates on the hinge-side wall, `edge` below the top of the land."""
    w0, w1, n_top = W_HINGE - 0.05, W_HINGE - 2.0, key_points(X_END)[0][1]
    def plate(lower):
        def at(x):
            foot = math.sqrt((max(core_radius(x), R_LINER if x > X_LINER - 5 else 0) + 1.5) ** 2 - W_HINGE ** 2)
            return [(w0, n_top - lower), (w1, n_top - lower), (w1, foot), (w0, foot)]
        return at
    stops = (X_FLOOR, X_LINER - 5, X_LINER)
    lowers = (edge, 15.4 + edge, edge)
    plates = [skin(a + 0.5, b - 0.5, plate(low), stops) for a, b, low in zip(WALL_SEAMS, WALL_SEAMS[1:], lowers)]
    heads = [screw(9, 25 + 60 * i).moved(bd.Location((x, w1, n)) * bd.Location((0, 0, 0), (90, 0, 0)))
             for i, (x, n) in enumerate([(410, 312), (612, 312), (612, 292), (810, 312), (810, 292), (925, 312), (925, 292)])]
    return plates, bd.Compound(heads)


def aft_fittings():
    """On the aft face of the land: a two-pronged bracket and two round bosses."""
    prongs = []
    for s in (-1, 1):
        prong = outline([(X_END, s * 6), (X_END + 34, s * 8), (X_END + 36, s * 10), (X_END + 34, s * 13), (X_END, s * 16)], 316, 329)
        prongs.append(prong.moved(bd.Location((0, -5, 0))))
    bracket = block(X_END, X_END + 7, -21, 11, 314, 330).fuse(*prongs)
    bosses = []
    for w, n in ((64.0, 291.0), (-52.0, 299.0)):
        b = bd.Cylinder(13, 16, rotation=(0, 90, 0)).moved(bd.Location((X_END + 8, w, n)))
        b = bd.chamfer(b.edges().filter_by(bd.GeomType.CIRCLE).sort_by(bd.Axis.X)[-1:], 2)
        bosses.append(b - bd.Cylinder(6.5, 10, rotation=(0, 90, 0)).moved(bd.Location((X_END + 15, w, n))))
    return bracket, bd.Compound(bosses)


# --- wells ---------------------------------------------------------------------------------------------------------

def beside(angle):
    """The two lands that bound the well at `angle`, slightly grown."""
    grown = skin(X_LINER - 5, X_END, lambda x: bulk(x, out=3.2))
    return [grown.moved(station(angle + 45)), grown.moved(station(angle - 45))]


def well_patch(angle, r0, r1, x0, x1, shape=None):
    ring = tube(x0, x1, r0, r1)
    half = block(x0 - 1, x1 + 1, -230, 230, 150, 320) if shape is None else shape
    return (ring & half.moved(station(angle))).cut(*beside(angle))


def liner(angle):
    boss = post(38, 270, 300, *HOLE).moved(station(angle))
    return well_patch(angle, R_CORE, R_LINER, X_LINER, 935.5) - boss


def hole_boss(angle):
    b = post(37.5, 270, 289.5, *HOLE) - post(24, 288.3, 300, *HOLE) - post(7, 200, 300, *HOLE)
    return b.moved(station(angle)) - tube(400, 940, 0, R_CORE)


def crust(angle):
    """The thicker scorched layer on the visible well: its lower edge runs slantwise, with bare spots and a square scar."""
    edge = [(484, 17), (543, -5), (609, -32), (700, -56), (722, -44), (735, -36), (801, -78), (877, -73), (932, -67)]
    layer = well_patch(angle, R_LINER, R_LINER + 1.6, X_LINER + 3, 932, outline([*edge, (932, 230), (484, 230)], 150, 320))
    cuts = [post(46, 270, 300, *HOLE), block(670, 742, 50, 92, 270, 320)]
    for x, w, a, b in ((803.0, 6.0, 30.0, 22.0), (896.0, -22.0, 31.0, 27.0)):
        cuts.append(bd.extrude(bd.Face(bd.Wire(bd.Edge.make_ellipse(a, b, bd.Plane((x, w, 270))))), amount=40, dir=(0, 0, 1)))
    return layer.cut(*[c.moved(station(angle)) for c in cuts])


# --- fins ----------------------------------------------------------------------------------------------------------

def fin(foot=None):
    """The bright rounded leading edge and the plate behind it, upright on the fitting (its frame: aft, across, up).
    foot="shank" stands it in the socket on a flared hub."""
    x0 = DISC[0]
    lean = math.hypot(FIN_TIP[0] - FIN_ROOT[0], FIN_H[1] - FIN_H[0]) / (FIN_H[1] - FIN_H[0])

    def slab(le, te, h, t):
        a, b = lean * t / 2, t / 2           # round across the edge, so a long half ellipse along x
        nose = bd.Edge.make_ellipse(a, b, bd.Plane((le - x0 + a, 0, h)), start_angle=90, end_angle=270)
        ends = [(le - x0 + a, -b, h), (te - x0, -b, h), (te - x0, b, h), (le - x0 + a, b, h)]
        return bd.Face(bd.Wire([nose, *(bd.Edge.make_line(p, q) for p, q in zip(ends, ends[1:]))]))

    panel = bd.loft([slab(*FIN_ROOT, FIN_H[0], FIN_T[0]), slab(*FIN_TIP, FIN_H[1], FIN_T[1])], ruled=True)
    assert panel.is_valid
    size = panel.bounding_box().size
    assert abs(size.X - (FIN_ROOT[1] - FIN_ROOT[0])) < 0.5 and abs(size.Z - (FIN_H[1] - FIN_H[0])) < 0.01, size
    strip = 45.0                             # width of the bright edge along x
    p, q = (FIN_ROOT[0] - x0 + strip, FIN_H[0]), (FIN_TIP[0] - x0 + strip, FIN_H[1])
    slope = (q[0] - p[0]) / (q[1] - p[1])
    p, q = (p[0] - 10 * slope, p[1] - 10), (q[0] + 10 * slope, q[1] + 10)
    front = bd.Face(bd.Wire(bd.Polyline((p[0] - 700, -30, p[1]), (p[0], -30, p[1]), (q[0], -30, q[1]), (q[0] - 700, -30, q[1]),
                                        close=True).edges()))
    front = bd.extrude(front, amount=60, dir=(0, 1, 0))
    edge, plate = panel & front, panel - front
    if foot == "shank":
        flare = bd.Face(bd.Wire(bd.Polyline((-46, -18.7, 3), (-46, 18.7, 3), (-46, 18.7, 9), (-46, 10.6, 62), (-46, -10.6, 62),
                                            (-46, -18.7, 9), close=True).edges()))
        plate = plate.fuse(bd.extrude(flare, amount=92, dir=(1, 0, 0)), block(-18.7, 18.7, -18.7, 18.7, -49.5, 6))
    return edge, plate


def folded_fin():
    """The far fin of the wreck, turned back about the fold axis and about the shaft."""
    (across, down), (fold, turn) = FOLD_PIN, FAR_FIN
    back = bd.Location((0, -across, -down)) * bd.Location((0, 0, 0), (fold, 0, 0)) * bd.Location((0, across, down))
    edge, plate = (p.moved(back) for p in fin())
    arm = bd.Face(bd.Wire(bd.Polyline((-18, -80, 8), (-18, -14, 3), (-18, 12, 3), (-18, -8, 22), (-18, -80, 22), close=True).edges()))
    plate = plate.fuse(bd.extrude(arm, amount=36, dir=(1, 0, 0)))
    place = facet_frame() * bd.Location((0, 0, 0), (0, 0, turn))
    return edge.moved(place), plate.moved(place)


# --- assembly ------------------------------------------------------------------------------------------------------

# finish and tone of every kind of part: the wreck as photographed, and clean metal with Luftlage's green liner
WRECK = {
    "body": ("hot_alloy", "#8D877A"), "inside": ("#1C1B1A", "#4A4742", "#57534C", "#A29C8F", "#7D786E"),
    "aft_ring": ("dark_steel", "#45433F"),
    "strip": ("tube_bundle", ("#A79F8C", "#B5A88B", "#B8A47E", "#AE9D80", "#A5937A", "#B09A74", "#B9A67C", "#BBAA80", "#B7AA8C", "#C9C7C0")),
    "rail": ("nozzle_alloy", ("#A9A08A", "#C6BFAE", "#CFC8B8", "#C5BBA4", "#D3D0C7")), "wall": ("nozzle_alloy", "#B9B3A6"),
    "side_plates": ("tint_bronze", "#77716A"), "fin_fitting": ("tube_bundle", "#A39B8B"), "flap_hinge": ("tint_straw", "#A8946E"),
    "screws": ("hot_alloy", "#8A8478"), "wall_screws": ("hot_alloy", "#8A8478"),
    "aft_bracket": ("cast_alloy", "#8E8B84"), "aft_bosses": ("dark_steel", "#3E3C39"),
    "liner": ("graphite", "#4B504B"), "hole_boss": ("graphite", "#5B5E59"),
    "fin_edge": ("nozzle_alloy", "#B5A78C"), "fin_plate": ("dark_steel", "#4F4E4B"),
}
NEW = {      # all bare metal is polished steel, as on the photograph's clean plates; the tones only set neighbours apart
    "body": ("polished_steel", "#CDCFD1"), "inside": ("#55585C", None, None, None, None),   # None: the body's own steel
    "aft_ring": ("polished_steel", "#C6C8CB"),
    "strip": ("polished_steel", ("#D3D4D5", "#CCCDCF") * 5), "rail": ("polished_steel", ("#D6D8DA",) * 5), "wall": ("polished_steel", "#D0D2D4"),
    "side_plates": ("polished_steel", "#C9CBCD"), "fin_fitting": ("polished_steel", "#D6D8DA"), "flap_hinge": ("polished_steel", "#D0D2D4"),
    "screws": ("fastener", "#A9ACB0"), "wall_screws": ("fastener", "#A9ACB0"),
    "aft_bracket": ("polished_steel", "#CDCFD1"), "aft_bosses": ("dark_steel", "#5C6068"),
    "liner": ("paint_olive", "#5E8A6A"), "hole_boss": ("paint_olive", "#6A9576"),
    "fin_edge": ("polished_steel", "#D8DADC"), "fin_plate": ("polished_steel", "#D2D4D6"),
}


def build(new=False):
    groups, looks = {}, NEW if new else WRECK

    def add(group, label, shape, kind, tone=None):
        finish, own = looks[kind]
        groups.setdefault(group, []).append(part := labelled(shape, label, tone or own, finish))
        return part

    shell = add("structure", "body", body(), "body")
    paint_body(shell, looks["inside"])
    add("structure", "aft_ring", aft_ring(), "aft_ring")

    plates, clads, (bracket, bosses) = strips(), rail(), aft_fittings()
    walls, wall_screws = wall_plates()
    sooted, _ = wall_plates(0.7)             # its own shapes: a GLB gives plates of one shape one colour
    shared = [("side_plates", side_plates()), ("fin_fitting", fitting(torn=not new)), ("flap_hinge", flap_hinge()),
              ("screws", strip_screws()), ("wall_screws", wall_screws), ("aft_bracket", bracket), ("aft_bosses", bosses)]
    edge, plate = fin("shank" if new else None)
    for k, angle in STATIONS.items():
        at, group = station(angle), f"land_{k}"
        for i, (strip, tone) in enumerate(zip(plates, looks["strip"][1]), 1):
            add(group, f"strip_{k}_{i}", strip.moved(at), "strip", tone)
        for i, (clad, tone) in enumerate(zip(clads, looks["rail"][1]), 1):
            add(group, f"rail_{k}_{i}", clad.moved(at), "rail", tone)
        for i, wall in enumerate(sooted if k == 1 and not new else walls, 1):   # on the wreck the wall of land 1 is sooted
            add(group, f"wall_{k}_{i}", wall.moved(at), "wall", "#5E5951" if not new and (k == 1 or i == 2) else None)
        for kind, shape in shared:
            add(group, f"{kind}_{k}", shape.moved(at), kind)
        well = angle - 45
        add(f"well_{k}", f"liner_{k}", liner(well), "liner")
        add(f"well_{k}", f"hole_boss_{k}", hole_boss(well), "hole_boss")
        if new:
            add(group, f"notch_cover_{k}", notch_cover().moved(at), "side_plates")
            add("fins", f"fin_edge_{k}", edge.moved(at * facet_frame()), "fin_edge")
            add("fins", f"fin_plate_{k}", plate.moved(at * facet_frame()), "fin_plate")
    if not new:
        scorch = add("well_1", "crust_1", crust(0.0), "liner", "#686B66")
        assert scorch.volume > 0
        origin, aft, out = LOOSE_FIN
        loose = bd.Plane(origin=origin, x_dir=aft, z_dir=out).location
        for k, (a, b) in ((2, (edge.moved(loose), plate.moved(loose))), (3, (p.moved(station(STATIONS[3])) for p in folded_fin()))):
            add("fins", f"fin_edge_{k}", a, "fin_edge")
            add("fins", f"fin_plate_{k}", b, "fin_plate")
    return bd.Compound(children=[bd.Compound(children=c, label=g) for g, c in groups.items()],
                       label="Tsirkon rear section" if new else "Tsirkon rear section debris")


@glb("../GLB/tsirkon_debris.glb", tolerance=0.5, angle=8.6)
@stl("../STL/tsirkon_debris.stl")
@step("../STEP/tsirkon_debris.step")
def tsirkon_debris():
    return build()


@glb("../GLB/tsirkon_rear_section.glb", tolerance=0.3, angle=6)
@stl("../STL/tsirkon_rear_section.stl")
@step("../STEP/tsirkon_rear_section.step")
def tsirkon_rear_section():
    return build(new=True)


if __name__ == "__main__":
    tsirkon_debris()
    tsirkon_rear_section()
