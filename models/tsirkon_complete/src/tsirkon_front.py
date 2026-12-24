# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""3M22 Tsirkon, everything ahead of the rear section: `tsirkon_front_section` (nose, band, second-stage casing) and
`tsirkon_launch_cap` (the cover over the nose that is dropped after launch). Exterior display models. Units mm.

+X runs aft, Z is up and x = 0 is the joint with the rear section, so both stand in the frame of tsirkon_rear_section
(models/tsirkon_debris) and fit without being moved. tsirkon_complete.py puts the whole missile together.

Front section, front to back: a dark tip, a white glass-fibre nose cone, a grey cone-shaped band and the wound casing. The
nose has four flush plugs where the cap's holding pins sat. The casing has fine rings round it from the winding, 24 studs with round
heads along its aft edge, and four small bright fittings near each end.
Launch cap: a domed end, a ring that rests on the launch container, a body with the openings of the turning system (round ports,
corner-cut slots, sloped troughs), four screwed hatches, a cone-shaped skirt, and a cable box beside one trough.

Where the numbers come from (profile/README.md): the nose and cap outlines are traced in Luftlage fig. 4 (5.52 mm/px, the
nose curve fits to 0.3 mm rms), stations in fig. 3, screw counts through the solved camera of fig. 1, the cap's openings in
patent RU2776123 Fig. 1 and fig. 4. The cable box, the casing's fittings and the cap's turn about the axis follow the photographs.
Luftlage's casing (2680) is longer than that of HUR's model (2460); the launch photograph fits both.
Assumed: wall thicknesses, how deep the openings are, screw sizes, the plugs' size, the plain covers that close the casing.
Everything is hollow. Seeker, warhead, motor and the cap's thrusters are not modelled, and nothing here is a working design.
"""
import math
import sys
from pathlib import Path

MODELS = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(MODELS), str(MODELS / "tsirkon_debris/src"), str(MODELS / "tsirkon_booster/src")]

import build123d as bd
from cad import glb, step, stl
from lib.shapes import labelled
from tsirkon_booster import screw_head
from tsirkon_debris import R, block, post, station, turned

X_CASE = -2680.0                       # casing / band joint
X_TIP = X_CASE - 2153.0                # nose tip
S_TIP, S_NOSE, S_BAND = 76.0, 1644.0, 2153.0      # distance aft of the tip: end of the dark tip, of the nose cone, of the band
S_LIP = S_BAND - 36.0                  # the band's aft edge strip
R_NOSE = 290.3
TIP_CURVE = [(0, 0), (2, 9.4), (8, 18.3), (20, 28.4), (40, 40.2), (S_TIP, 56.9)]
NOSE_CURVE = [(S_TIP, 56.9), (120, 74.9), (200, 103.4), (320, 137.6), (480, 170.6), (700, 202.2), (950, 230.3), (1250, 258.2),
              (1500, 278.9), (S_NOSE, R_NOSE)]
SLOPE_TIP, SLOPE_NOSE = 0.4325, 0.0782            # dr/dx at the two joints
S_PLUG, PLUG_ANGLES = 890.0, (42.0, 138.0, 222.0, 318.0)   # behind the cap's hatches

PITCH = 21.3                           # winding rings, as drawn in Luftlage fig. 3
STUDS, X_STUD = 24, -48.0

X_CAP = X_TIP - 33.0                   # top of the cap's dome; below, the cap's own x runs from here
DOME = [(0, 0), (4, 80), (13, 133), (35, 204), (68, 268), (113, 317), (157, 341), (196, 346), (207, 346)]
BODY = [(278, 333), (388, 333), (389, 330.5), (533, 330), (753, 328.3), (974, 327), (1010, 326), (1049.2, 322.8)]
SKIRT = [(1050.4, 322.6), (1390, 283)]
PORTS, TROUGHS = (0.0, 180.0), (90.0, 270.0)      # round ports in line with two of the rear section's wells
SLOTS = (40.0, 140.0, 220.0, 320.0)
BOX_ANGLE, BOX_W, BOX_X = 102.0, 92.5, (1051.0, 1485.0)

WHITE, GREY, LIP, WOUND, CAP, STEEL = "#D9DADE", "#98989B", "#A9A9AC", "#6C6456", "#8A8D81", "#C9CBCD"


def between(x, points):
    for (x0, r0), (x1, r1) in zip(points, points[1:]):
        if x <= x1:
            return r0 + (r1 - r0) * (x - x0) / (x1 - x0)
    return points[-1][1]


def shell(outer, wall, slopes=None, shift=0.0):
    """Turned shell under an (x, r) outline: a spline when its end slopes are given, else straight pieces. `wall` is radial."""
    pts = [(x + shift, 0, r) for x, r in outer]
    if slopes:
        top = [bd.Spline(*pts, tangents=[(a, 0, b) for a, b in slopes])]
    else:
        top = list(bd.Polyline(*pts).edges())
    inner = [(x, 0, max(r - wall, 0)) for x, _, r in pts]
    inner = [p for i, p in enumerate(inner) if p[2] > 0 or i == len(inner) - 1 or inner[i + 1][2] > 0]
    if pts[0][2] == 0:                                    # closed on the axis: the inside starts one wall further aft
        inner = [(pts[0][0] + wall, 0, 0)] + [p for p in inner if p[0] > pts[0][0] + wall and p[2] > 0]
    rest = bd.Polyline(pts[-1], *reversed(inner), pts[0]).edges()
    return bd.revolve(bd.Face(bd.Wire([*top, *rest])), bd.Axis.X, 360)


def layer(outer, low, high, shift=0.0):
    """The skin between `low` and `high` above an outline."""
    return turned([(x + shift, r + low) for x, r in outer] + [(x + shift, r + high) for x, r in reversed(outer)])


def row(shape, x, r, angles, slope=0.0, lift=0.0):
    """Copies of a part that stands on z = 0, set round a skin of radius r that widens aft by `slope`."""
    tilt = bd.Location((0, 0, 0), (0, -math.degrees(math.atan(slope)), 0))
    return bd.Compound([shape.moved(station(a) * bd.Location((x, 0, r + lift)) * tilt) for a in angles])


def every(n, start=0.0, skip=None):
    turns = [start + 360 * i / n for i in range(n)]
    return [a for a in turns if skip is None or abs((a - skip[0] + 180) % 360 - 180) > skip[1]]


def rounded(x0, x1, w, z0, z1, radius):
    box = block(x0, x1, -w, w, z0, z1)
    return bd.fillet(box.edges().filter_by(bd.Axis.Z), radius)


# --- nose ----------------------------------------------------------------------------------------------------------

def nose_tip():
    pts = [(x + X_TIP, 0, r) for x, r in TIP_CURVE]
    base = pts[-1]
    top = bd.Spline(*pts, tangents=[(0, 0, 1), (1, 0, SLOPE_TIP)])
    rest = bd.Polyline(base, (base[0], 0, 38), (base[0] + 30, 0, 38), (base[0] + 30, 0, 0), pts[0]).edges()
    return bd.revolve(bd.Face(bd.Wire([top, *rest])), bd.Axis.X, 360)


def nose_cone():
    curve = [(x + (0.8 if x == S_TIP else 0), r + (0.35 if x == S_TIP else 0)) for x, r in NOSE_CURVE]
    cone = shell(curve, 10, [(1, SLOPE_TIP), (1, SLOPE_NOSE)], X_TIP)
    holes = [post(23.4, 180, 260, x=X_TIP + S_PLUG).moved(station(a)) for a in PLUG_ANGLES]
    return cone.cut(*holes)


def nose_plug():
    """Bush and spring-loaded cover left in the nose (patent Fig. 8): a flat face a little proud of the skin."""
    r = between(S_PLUG, NOSE_CURVE)
    bush = post(23, r - 8, r + 1.6)
    return bd.chamfer(bush.edges().filter_by(bd.GeomType.CIRCLE).sort_by(bd.Axis.Z)[-1:], 1.2) - post(13.2, r, r + 5), post(12.8, r, r + 1.2)


def band():
    cone = [(S_NOSE + 0.8, R_NOSE + 0.07), (S_LIP - 0.4, between(S_LIP, [(S_NOSE, R_NOSE), (S_BAND, R)]))]
    return shell(cone, 9, shift=X_TIP)


def band_lip():
    r = between(S_LIP, [(S_NOSE, R_NOSE), (S_BAND, R)])
    return shell([(S_LIP + 0.4, r), (S_BAND - 1.0, R - 0.1)], 9, shift=X_TIP)


# --- casing --------------------------------------------------------------------------------------------------------

def casing():
    x0, x1 = X_CASE + 26, -76.0
    n = round((x1 - x0) / PITCH)
    pitch = (x1 - x0) / n
    out = [(X_CASE, R - 1), (X_CASE + 1, R)]
    for i in range(n + 1):
        x = x0 + i * pitch
        out += [(x - 2.2, R), (x, R - 0.7), (x + 2.2, R)]
    tube = turned([*out, (-1.5, R), (-0.5, R - 1), (-0.5, 324), (X_CASE, 324)])
    seat = block(X_STUD, 1, -5.4, 5.4, 326, 345).fuse(post(12.6, 326, 345, x=X_STUD))
    return tube.cut(*[seat.moved(station(a)) for a in every(STUDS, 7.5)])


def stud():
    """A stud lying in the casing's edge, its round head forward."""
    rod = bd.Cylinder(4.5, 39.2, rotation=(0, 90, 0)).moved(bd.Location((X_STUD + 28.4, 0, 331)))
    head = post(11, 326.1, 337.5, x=X_STUD)
    return bd.chamfer(head.edges().filter_by(bd.GeomType.CIRCLE).sort_by(bd.Axis.Z)[-1:], 1.5).fuse(rod)


def casing_cover(x, side):
    """Plain dished cover that closes an end of the casing."""
    dish = [(x + side * 60 * (1 - (r / 323.6) ** 2), r) for r in range(0, 321, 40)] + [(x, 323.6)]
    return turned([*dish, *[(a - side * 8, r) for a, r in reversed(dish)]])


def fitting():
    return bd.chamfer(block(-18, 18, -9, 9, 0, 5).edges().group_by(bd.Axis.Z)[-1], 1.5) - post(4, 3, 9)


# --- launch cap, in its own x --------------------------------------------------------------------------------------

def dome_cover(gap):
    return rounded(98 - gap, 160 + gap, 39 + gap, 260, 380, 14)


def cap_dome():
    skin = shell(DOME, 9, [(0, 1), (1, 0)])
    covers = [dome_cover(0.0).moved(station(a)) for a in every(4)]
    return skin.cut(*[dome_cover(1.0).moved(station(a)) for a in every(4)]), [skin & c for c in covers]


def dome_at(x):
    """Radius and slope of the dome's curve at x."""
    curve = bd.Spline(*[(a, 0, r) for a, r in DOME], tangents=[(0, 0, 1), (1, 0, 0)])
    low, high = 0.0, 1.0
    for _ in range(40):
        mid = (low + high) / 2
        low, high = (mid, high) if (curve @ mid).X < x else (low, mid)
    way = curve % low
    return (curve @ low).Z, way.Z / way.X


def cap_ring():
    return turned([(207.4, 336), (207.4, 353.5), (209, 355), (238.5, 355), (240, 353.5), (240, 336)])


def seal_band():
    return turned([(240.4, 326), (240.4, 334), (249, 334), (251, 340), (272, 340), (277.4, 336), (277.4, 326)])


def port_cut():
    return post(56, 326, 345, x=370).fuse(post(40, 250, 345, x=370))


def port_cup():
    return post(39.7, 262, 325.5, x=370) - post(34, 268, 340, x=370)


def corner_slot(grow, side):
    """The slot beside a round port: square corners but for a large one, forward and away from the port."""
    x0, x1, w = 325 - grow, 393 + grow, 61.5 + grow
    box = block(x0, x1, -w, w, 240, 345)
    edge = [e for e in box.edges().filter_by(bd.Axis.Z) if e.center().X < 350 and e.center().Y * side > 0]
    return bd.fillet(edge, 42 + grow)


def tray(cut, floor, *bosses):
    """Dark lining behind an opening: walls and a floor, with round ends of what lies in it."""
    x0, y0, x1, y1 = (lambda b: (b.min.X, b.min.Y, b.max.X, b.max.Y))(cut.bounding_box())
    keep = turned([(x0 - 9, 0), *[(x, between(x, BODY) - 5) for x in (x0 - 9, x1 + 9)], (x1 + 9, 0)])
    outer = cut & block(x0, x1, y0, y1, floor, 345)
    inner = block(x0 + 4, x1 - 4, y0 + 4, y1 - 4, floor + 5, 345)
    return ((outer - inner) + [b for b in bosses]) & keep


def trough_axis():
    """Sloped cut that leaves the skin at x = 646: the frame's z runs aft and outward along it."""
    lean = math.degrees(math.atan2(62, 276))
    return bd.Location((370, 0, 330 - 62 + 48.5)) * bd.Location((0, 0, 0), (0, 90 - lean, 0))


def trough(radius, wall=0.0):
    at = trough_axis()
    bar = bd.Cylinder(radius, 420).moved(bd.Location((0, 0, 210))).moved(at)
    face = block(370 - wall, 900, -90, 90, 200, 400)         # square to the missile at its forward end
    back = bd.Cylinder(radius, 60).moved(at)
    return (bar + back) & face


def cap_body():
    skin = shell(BODY, 9)
    slot = block(466.3, 509.8, -66, 66, 250, 345)
    cuts = [c.moved(station(a)) for c in (port_cut(), slot) for a in PORTS]
    cuts += [corner_slot(0, 1 if a in (40.0, 220.0) else -1).moved(station(a)) for a in SLOTS]
    cuts += [trough(52.4, 4.4).moved(station(a)) for a in TROUGHS]
    return skin.cut(*cuts)


def trough_liner():
    keep = turned([(300, 0), *[(x, between(x, BODY) - 0.6) for x in (300, 389, 533, 753, 900)], (900, 0)])
    lining = (trough(52, 4) - trough(48.5)) & keep
    stub = post(20, 0, 26).moved(bd.Location((370, 0, 292)) * bd.Location((0, 0, 0), (0, 90, 0)))
    return lining.fuse(stub)


HATCH = (803.0, 1044.0, 72.0)


def hatch():
    x0, x1, w = HATCH
    outer = [(x, between(x, BODY)) for x in (780, 974, 1010, 1048)]
    return layer(outer, 0.05, 2.4) & rounded(x0, x1, w, 280, 360, 36)


def hatch_screws():
    x0, x1, w = HATCH
    places = [(x, s * (w - 13)) for x in (x0 + 45, (x0 + x1) / 2, x1 - 45) for s in (-1, 1)]
    places += [(x, s * 28) for x in (x0 + 13, x1 - 13) for s in (-1, 1)]
    out = []
    for i, (x, v) in enumerate(places):
        r = between(x - 5, BODY) + 2.5                   # clear of the plate where the skin starts to slope
        out.append(screw_head(10, i).moved(bd.Location((0, 0, 0), (-math.degrees(math.asin(v / r)), 0, 0)) * bd.Location((x, 0, r))))
    return bd.Compound(out)


def cap_skirt():
    pocket = rounded(1058, 1074, 11, 315.5, 345, 4)
    return shell(SKIRT, 8).cut(*[pocket.moved(station(a)) for a in every(16, skip=(BOX_ANGLE, 20))])


def cable_box():
    """Hood over the cables: flush with the body at its top, and standing clear of the skirt as that narrows."""
    x0, x1 = BOX_X
    solid = block(x0, x1, -BOX_W, BOX_W, 200, 345) & turned([(x0, 0), (x0, 323.5), (x0 + 4, 326), (x1, 326), (x1, 0)])
    under = turned([(1040, 0), (1040, between(1050.4, SKIRT) + 0.15 + 10.4 * 0.1166), (1390.5, 283.2), (1390.5, 281), (1500, 281), (1500, 0)])
    room = block(x0 + 40, x1 + 1, -BOX_W + 5, BOX_W - 5, 200, 345) & turned([(x0, 0), (x0, 321), (x1 + 1, 321), (x1 + 1, 0)])
    return bd.chamfer((solid - under - room).edges().filter_by(bd.Axis.X).filter_by(lambda e: e.center().Z > 305 and abs(e.center().Y) > BOX_W - 1), 2)


def cable():
    line = bd.Spline((1440, 58, 303), (1500, 62, 301), (1580, 72, 298), (1680, 74, 303), (1770, 66, 311))
    start = bd.Plane(line @ 0, z_dir=line % 0)
    rope = bd.sweep(start * bd.Circle(5), path=line)
    end = bd.Plane(line @ 1, z_dir=line % 1).location
    return rope, bd.chamfer(bd.Cylinder(9, 44).edges().filter_by(bd.GeomType.CIRCLE), 1.5).moved(end * bd.Location((0, 0, 22.1)))


# --- assembly ------------------------------------------------------------------------------------------------------

def tree(name, parts, shift=0.0):
    """Compound of named sub-assemblies from (sub-assembly, label, shape, finish, tone)."""
    groups = {}
    for group, label, shape, finish, tone in parts:
        shape = shape if isinstance(shape, bd.Shape) else bd.Compound([s for part in shape for s in part.solids()])
        groups.setdefault(group, []).append(labelled(shape.moved(bd.Location((shift, 0, 0))), label, tone, finish))
    return bd.Compound(children=[bd.Compound(children=c, label=g) for g, c in groups.items()], label=name)


def front_section():
    slope = (R - R_NOSE) / (S_BAND - S_NOSE)
    bush, cover = nose_plug()
    at_plug = [station(a) * bd.Location((X_TIP + S_PLUG, 0, 0)) for a in PLUG_ANGLES]
    wells = (0, 90, 180, 270)
    parts = [("nose", "nose_tip", nose_tip(), "graphite", "#3A3D41"),
             ("nose", "nose_cone", nose_cone(), "radome", WHITE),
             ("nose", "nose_plugs", [bush.moved(p) for p in at_plug], "machined_steel", STEEL),
             ("nose", "nose_plug_covers", [cover.moved(p) for p in at_plug], "cast_alloy", "#B2B5B8"),
             ("nose", "band", band(), "paint_grey", GREY),
             ("nose", "band_lip", band_lip(), "paint_grey", LIP),
             ("nose", "nose_screws", row(screw_head(10), X_TIP + S_NOSE + 16, R_NOSE + 16 * slope, every(32), slope), "fastener", "#85878B"),
             ("nose", "band_screws", row(screw_head(11), X_CASE - 18, R - 18 * slope, every(24), slope), "fastener", "#85878B"),
             ("second_stage", "casing", casing(), "composite", WOUND),
             ("second_stage", "casing_studs", [stud().moved(station(a)) for a in every(STUDS, 7.5)], "machined_steel", "#D4D6D8"),
             ("second_stage", "casing_fittings", [row(fitting(), x, R, wells, lift=0.15) for x in (X_CASE + 87, -87)], "machined_steel", STEEL),
             ("second_stage", "casing_forward_cover", casing_cover(X_CASE + 90, -1), "cast_alloy", "#A9ACAF"),
             ("second_stage", "casing_aft_cover", casing_cover(-90, 1), "cast_alloy", "#A9ACAF")]
    whole = tree("Tsirkon nose and second stage", parts)
    size = whole.bounding_box().size
    assert abs(size.X - 4832.5) < 1 and abs(size.Y - 680.3) < 2, size
    return whole


def launch_cap():
    dome, covers = cap_dome()
    r_dome, lean = dome_at(154)
    slot = block(466.5, 509.6, -65.8, 65.8, 250, 345)
    ends = [bd.Cylinder(15, 30, rotation=(90, 0, 0)).moved(bd.Location((488, w, 303))) for w in (-46, 46)]
    parts = [("dome", "dome", dome, "paint_olive", CAP), ("dome", "lifting_covers", covers, "paint_olive", "#81847A"),
             ("dome", "dome_screws", row(screw_head(10), 154, r_dome, every(12, 15), lean, 0.2), "fastener", "#6F7270"),
             ("dome", "ring", cap_ring(), "cast_alloy", "#A5A89C"),
             ("dome", "ring_screws", row(screw_head(12), 224, 355, every(4, 45)), "fastener", "#6F7270"),
             ("dome", "seal_band", seal_band(), "brass", "#B9A05F"),
             ("body", "cap_body", cap_body(), "paint_olive", CAP)]
    for i, a in enumerate(PORTS, 1):
        parts += [("body", f"round_port_{i}", port_cup().moved(station(a)), "graphite", "#2E3033"),
                  ("body", f"port_slot_{i}", tray(slot, 280, *ends).moved(station(a)), "graphite", "#4A4D4C")]
    for i, a in enumerate(SLOTS, 1):
        side = 1 if a in (40.0, 220.0) else -1
        nub = bd.Cylinder(20, 40, rotation=(90, 0, 0)).moved(bd.Location((362, -side * 37, 296)))
        parts.append(("body", f"corner_slot_{i}", tray(corner_slot(-0.2, side), 270, nub).moved(station(a)), "graphite", "#55584F"))
    for i, a in enumerate(TROUGHS, 1):
        parts.append(("body", f"trough_{i}", trough_liner().moved(station(a)), "cast_alloy", "#C8CAC4"))
    for i, a in enumerate(PLUG_ANGLES, 1):
        parts += [("hatches", f"hatch_{i}", hatch().moved(station(a)), "paint_olive", "#83867B"),
                  ("hatches", f"hatch_screws_{i}", hatch_screws().moved(station(a)), "fastener", "#6F7270")]
    pockets = every(16, skip=(BOX_ANGLE, 20))
    rope, plug = cable()
    parts += [("skirt", "cap_skirt", cap_skirt(), "paint_olive", "#86897D"),
              ("skirt", "skirt_screws", [post(5, 315.6, 319).moved(station(a) * bd.Location((1066, 0, 0))) for a in pockets], "fastener", "#6F7270"),
              ("skirt", "cable_box", cable_box().moved(station(BOX_ANGLE)), "paint_olive", "#8F9287"),
              ("skirt", "cable", rope.moved(station(BOX_ANGLE)), "satin_black", "#3A3C3F"),
              ("skirt", "cable_plug", plug.moved(station(BOX_ANGLE)), "dark_steel", "#5C6068")]
    whole = tree("Tsirkon launch cap", parts, X_CAP)
    size = whole.bounding_box().size
    assert 1770 < size.X < 1830 and abs(size.Y - 710) < 3, size
    return whole


@glb("../GLB/tsirkon_front_section.glb", tolerance=0.3, angle=6)
@stl("../STL/tsirkon_front_section.stl")
@step("../STEP/tsirkon_front_section.step")
def tsirkon_front_section():
    return front_section()


@glb("../GLB/tsirkon_launch_cap.glb", tolerance=0.3, angle=6)
@stl("../STL/tsirkon_launch_cap.stl")
@step("../STEP/tsirkon_launch_cap.step")
def tsirkon_launch_cap():
    return launch_cap()


if __name__ == "__main__":
    tsirkon_front_section()
    tsirkon_launch_cap()
