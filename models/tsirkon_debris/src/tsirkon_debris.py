# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Tsirkon rear (control) section debris, Ukrainska Pravda photograph; a solid steel model.

Ø670 mm x 1250 mm (dimensions given by the user), solid: no interior, wall or torn edges.
Axis = +X from the forward end, Z up. Units mm.

The default model is a static relief. Two long, pointed creases frame each curved strip of
exposed metal and continue past a dark, bowed patch. Their contours are artistic estimates
from the local photo and Luftlage views. The relief is solid and has no working hardware.

The separate tsirkon_debris_fins illustration uses the original flat pockets and hardware.
Going round the body in that illustration, each station has:
  - a land covered by heat-tinted strip panels with slotted screws, set in a shallow recess whose forward end is
    rounded (the crescent at the forward end of the panel band in the photo), with the round fin-shaft fitting
    and its square socket;
  - a ledge with the fold hinge: body-side knuckles on a leaf screwed to the well wall, and the hinge pin;
  - the fin well: a slot cut 65 mm into the solid with a flat (chordal) floor, so the folded fin lies inside the
    Ø670 outline. A dark heat-shield liner plate lines the floor (the scorched area in the photo, with its hole);
  - a light rail along the far edge of the well, with a tapered forward end.
A screwed joint ring at the forward end (36 screws) and a dark aft ring with four lugs close the wells.
The illustration has `fin_1..4` on revolute joints `fold_1..4` (0 stowed, 116° deployed, motion `deploy`).

Sources (models/tsirkon_debris/profile/README.md): the photograph (layout, panel and screw pattern, fitting,
hinge, liner, rail, rings); Luftlage's reconstruction (models/tsirkon/profile/article/fig01, fig03: rear section
about 1.2 m long, four folding fins, a long recess for each); patent RU2568974C1 Fig. 1 to 5 (fins fold sideways
about an axis parallel to the body axis into chordal wells in the body wall).
Assumed (one oblique photograph gives no scale for details): all detail sizes and angular widths, slot depth
and floor, hinge position, screw sizes and counts, ring and lug sizes, chamfers and finishes. The fin in
`tsirkon_debris_fins` (Luftlage-like planform, 700 mm root, 200 mm tip, 250 mm span, 16 mm thick) only shows
that a folded fin fits each well; the fins themselves are not in the debris.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # models/, for the shared lib/

import build123d as bd
from cad import glb, model, step, stl
from cad.build123d import configuration_sequence, mechanism_state, paint
from lib.materials import colour
from lib.shapes import labelled

R = 335.0                 # Ø670, given
LENGTH = 1250.0           # given
STATIONS = 4
THETA0 = 165.5            # start of station 1 (local angle); puts its land on top once the axis is turned to +X

# layout of one 90° station, degrees from its start in the fold direction
LAND = (1.5, 27.5)        # strip-panel recess; the 10 mm ledge up to the well edge (29.3°) carries the hinge
LAND_MID = 14.5
SLOT_MID = 54.0           # the well's floor faces this radius
RAIL = (76.0, 88.5)

# fin well, in its own frame: n along the SLOT_MID radius, t across it, z along the axis
SLOT_FLOOR = 270.0        # floor plane 270 from the axis: 65 deep in the middle, 34 at the walls
SLOT_HALF = 140.0         # walls at t = ±140 (49.4° of the circumference)
SLOT_Z = (70.0, 1190.0)   # between the forward joint ring and the aft ring
SLOT_FILLET = 12.0        # cutter radius: floor edges and planform corners

LAND_Z = (324.0, 1190.0)  # recess from its rounded nose (radius 76 about z = 400) to the aft ring
LAND_NOSE = (400.0, 76.0)
RECESS, STRIP_T = 8.0, 5.0  # recess depth; strips sit 3 below the skin
STRIP_Z = [324.0, 470.0, 541.5, 613.0, 684.5, 756.0, 827.5, 899.0, 1190.0]  # seven strips, then the big aft panel
FITTING = (17.0, 780.0)   # angle in the station, z
HINGE = (297.0, -125.0)   # fold axis (n, t)
KNUCKLES = [(470.0, 530.0), (790.0, 850.0), (1110.0, 1170.0)]  # body-side knuckles; the fin's fill the gaps
LINER = (273.0, 126.0, 430.0, 1175.0)  # top n, half width, z0, z1
RING_Z, RING_DEPTH = 1190.0, 30.0
JOINT_SCREW_Z, GROOVE_Z = 32.0, (66.0, 68.0)

FIN_ROOT = (470.0, 1170.0)
FIN_SPAN, FIN_TIP_LE, FIN_T = 250.0, 970.0, 16.0
FIN_DROP = 3.2            # stowed fin slopes down from the hinge so its tip rests 2 mm above the liner
FIN_DEPLOYED = 116.0      # fold angle that stands the fin on the radius through the hinge


def station_angle(k, a):
    return THETA0 + 90.0 * k + a


def slot_angle(k):
    return station_angle(k, SLOT_MID)


def zbox(x0, x1, y0, y1, z0, z1):
    return bd.Box(x1 - x0, y1 - y0, z1 - z0, align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN)).moved(
        bd.Location((x0, y0, z0)))


def slab(z0, z1):
    return zbox(-1000, 1000, -1000, 1000, z0, z1)


def sector(r0, r1, z0, z1, a0, a1):
    """Annular sector: radii r0..r1, heights z0..z1, angles a0..a1 (degrees)."""
    rect = bd.Polyline((r0, 0, z0), (r1, 0, z0), (r1, 0, z1), (r0, 0, z1), close=True)
    return bd.revolve(bd.Face(bd.Wire(rect.edges())), bd.Axis.Z, a1 - a0).rotate(bd.Axis.Z, a0)


def annulus(r0, r1, z0, z1):
    rect = bd.Polyline((r0, 0, z0), (r1, 0, z0), (r1, 0, z1), (r0, 0, z1), close=True)
    return bd.revolve(bd.Face(bd.Wire(rect.edges())), bd.Axis.Z, 360)


def radial_cylinder(radius, x0, x1):
    """Cylinder along +X from x0 to x1 (a radial axis once placed with at())."""
    return bd.Cylinder(radius, x1 - x0, rotation=(0, 90, 0),
                       align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).moved(bd.Location((x0, 0, 0)))


def at(shape, angle, z=0.0, x=0.0, y=0.0):
    """Put a shape built about the +X radius at (x, y, z) in the frame turned `angle` about the axis."""
    return shape.moved(bd.Location((x, y, z))).rotate(bd.Axis.Z, angle)


def screw_head(dia, height):
    """Slotted pan head standing on +X from x = 0."""
    head = bd.Cylinder(dia / 2, height, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    head = bd.fillet(head.edges().filter_by(bd.GeomType.CIRCLE).sort_by(bd.Axis.Z)[-1:], height * 0.6)
    head -= bd.Box(dia + 2, dia * 0.16, height * 0.45, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MAX)).moved(
        bd.Location((0, 0, height + 0.01)))
    return head.rotate(bd.Axis.Y, 90)


def screws(head, places):
    """Copies of a head at [(frame angle, x, y, z)], each slot turned a different way."""
    return bd.Compound([head.moved(bd.Rot(0, 0, a) * bd.Pos(x, y, z) * bd.Rot((37 * i) % 180, 0, 0))
                        for i, (a, x, y, z) in enumerate(places)])


# --- static display relief ----------------------------------------------------------------------------------------

# Local to the sculpture. The broad middle follows the round skin. Only the two
# creases at its edges run all the way forward, narrowing to a point as they go.
PATINA_START = 522.0
RELIEF_EDGE = 24.8
PATINA_ARC = (-19.0, 18.0)
PATINA_R = R - 14


def arc_point(radius, degrees, z):
    a = math.radians(degrees)
    return radius * math.cos(a), radius * math.sin(a), z


def relief_profile(z, crown, angles, drops):
    """Section for a sculpted hollow with a round crown between two sloping facets."""
    left, right = angles
    a = arc_point(crown, left, z)
    b = arc_point(crown, right, z)
    edge = bd.ThreePointArc(a, (crown, 0, z), b)
    outline = bd.Polyline(b, arc_point(R - drops[1], RELIEF_EDGE, z),
                          arc_point(R + 60, RELIEF_EDGE, z), arc_point(R + 60, -RELIEF_EDGE, z),
                          arc_point(R - drops[0], -RELIEF_EDGE, z), a)
    return bd.Face(bd.Wire([*edge.edges(), *outline.edges()]))


def debris_relief():
    # The first arc sits just outside the skin. This lets the two shaded
    # creases emerge independently, without a transverse step at the front.
    tip = relief_profile(SLOT_Z[0], R + 1.0, (-24.4, 24.4), (-0.5, -0.5))
    fan = relief_profile(355, R + 0.5, (-20.0, 19.0), (27, 33))
    shoulder = relief_profile(PATINA_START, PATINA_R, PATINA_ARC, (32, 39))
    end = relief_profile(RING_Z, PATINA_R, PATINA_ARC, (35, 44))
    return bd.loft([tip, fan, shoulder, end], ruled=True)


def patina():
    """Bowed relief with a dark blind dimple, kept solid behind the mark."""
    left, right = PATINA_ARC
    patch = sector(PATINA_R, PATINA_R + 2.5, PATINA_START, RING_Z, left, right)
    mark = at(radial_cylinder(9, PATINA_R + 0.5, R + 5), 5.5, 843)
    return patch - mark


def debris_trim(k, outer):
    """A diagonal flash of bare metal along the outside of the lower crease."""
    start = SLOT_MID + RELIEF_EDGE + 0.3
    sweep = RAIL[1] - start
    band = sector(R - 4, outer, 230, RING_Z, 0, sweep)
    # Trim in the tangent view. The very same outline is used in the body.
    outline = bd.Polyline((0, -5, 230), (0, 80, 740), (0, 80, LENGTH), (0, -5, LENGTH), close=True)
    mask = bd.extrude(bd.Face(bd.Wire(outline.edges())), amount=R + 20, dir=(1, 0, 0))
    return (band & mask).rotate(bd.Axis.Z, station_angle(k, start))


def tarnish(panels):
    """Slightly different warm and cool tints on adjacent strips."""
    tones = ("#bdb29c", "#cfc1a1", "#b9ae9a", "#a59b8c", "#bfb198", "#b4ab9d", "#c4b9a3", "#cfc5ac")
    for face in panels.faces().filter_by(bd.GeomType.CYLINDER):
        point = face.center()
        if abs(math.hypot(point.Y, point.Z) - (R - RECESS + STRIP_T)) < 0.01:
            band = sum(point.X > stop for stop in STRIP_Z[1:-1])
            paint(panels, face, tones[band])


# --- body and its cutters ----------------------------------------------------------------------------------------

def slot_tool(k):
    """The fin well: flat floor SLOT_FLOOR from the axis, walls at t = ±SLOT_HALF, cutter-radius corners."""
    tool = zbox(SLOT_FLOOR, R + 30, -SLOT_HALF, SLOT_HALF, *SLOT_Z)
    tool = bd.fillet(tool.edges().filter_by(lambda e: e.center().X < R + 29), SLOT_FILLET)
    return tool.rotate(bd.Axis.Z, slot_angle(k))


def land_shape(k, r0, r1):
    """The strip-panel recess between radii r0, r1: angular band with a round nose at its forward end."""
    a0, a1 = station_angle(k, LAND[0]), station_angle(k, LAND[1])
    z_nose, r_nose = LAND_NOSE
    main = sector(r0, r1, z_nose, LAND_Z[1], a0, a1)
    nose = sector(r0, r1, z_nose - r_nose - 1, z_nose, a0, a1) & at(
        radial_cylinder(r_nose, R - 100, R + 100), station_angle(k, LAND_MID), z_nose)
    return main + nose


def rail_tool(k, r1):
    return sector(R - 10, r1, 90.0, SLOT_Z[1], station_angle(k, RAIL[0]), station_angle(k, RAIL[1]))


def fitting_pocket(k):
    return at(radial_cylinder(50, R - 40, R + 40), station_angle(k, FITTING[0]), FITTING[1])


def body(relief=None):
    b = bd.Cylinder(R, LENGTH, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    b = bd.chamfer(b.edges().filter_by(bd.GeomType.CIRCLE).sort_by(bd.Axis.Z)[:1], 3.0)
    b -= annulus(R - RING_DEPTH, R + 5, RING_Z, LENGTH + 5)       # rebate for the aft ring
    b -= annulus(R - 1.5, R + 5, *GROOVE_Z)                        # joint line behind the screw row
    for k in range(STATIONS):
        b -= relief.rotate(bd.Axis.Z, slot_angle(k)) if relief is not None else slot_tool(k)
        b -= land_shape(k, R - RECESS, R + 10)
        b -= debris_trim(k, R + 10) if relief is not None else rail_tool(k, R + 10)
        b -= fitting_pocket(k)
    box = b.bounding_box()
    assert abs(box.size.Z - LENGTH) < 0.01 and abs(box.size.X - 2 * R) < 0.5 and abs(box.size.Y - 2 * R) < 0.5, box.size
    return b


def aft_ring():
    ring = annulus(R - RING_DEPTH, R, RING_Z, LENGTH)
    outer = ring.edges().filter_by(bd.GeomType.CIRCLE).filter_by(lambda e: abs(e.radius - R) < 1e-6).sort_by(bd.Axis.Z)
    ring = bd.chamfer(outer[-1:], 4.0)
    outer = ring.edges().filter_by(bd.GeomType.CIRCLE).filter_by(lambda e: abs(e.radius - R) < 1e-6).sort_by(bd.Axis.Z)
    return bd.chamfer(outer[:1], 1.0)


def aft_lugs():
    lug = zbox(R - 6, R + 18, -18, 18, 1200.0, 1240.0)
    lug = bd.chamfer(lug.edges().filter_by(lambda e: e.center().X > R + 17.9), 3.0)
    lug -= bd.Cylinder(5, 40, rotation=(90, 0, 0)).moved(bd.Location((R + 9, 0, 1220.0)))
    lug -= bd.Cylinder(R, LENGTH, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    return bd.Compound([lug.rotate(bd.Axis.Z, station_angle(k, LAND_MID)) for k in range(STATIONS)])


def joint_screws():
    head = screw_head(12, 3)
    return screws(head, [(5 + 10 * j, R, 0, JOINT_SCREW_Z) for j in range(36)])


# --- station parts -----------------------------------------------------------------------------------------------

def strips(k, exposed_crescent=False):
    layer = land_shape(k, R - RECESS, R - RECESS + STRIP_T)
    clear = fitting_pocket(k)
    out = []
    for i, (z0, z1) in enumerate(zip(STRIP_Z, STRIP_Z[1:])):
        last = i == len(STRIP_Z) - 2
        start = LAND_NOSE[0] - 12 if exposed_crescent and i == 0 else (z0 if i == 0 else z0 + 0.75)
        band = layer & slab(start, z1 if last else z1 - 0.75)
        if last:  # the big aft panel is two panels, split along the land
            mid = station_angle(k, LAND_MID)
            halves = [sector(R - 20, R + 10, z0, z1, station_angle(k, 0), mid - 0.25),
                      sector(R - 20, R + 10, z0, z1, mid + 0.25, station_angle(k, 30))]
            out += [band & h for h in halves]
        else:
            out.append(band)
    return bd.Compound([s - clear if s.bounding_box().max.Z > FITTING[1] - 60 and s.bounding_box().min.Z < FITTING[1] + 60
                        else s for s in out])


def strip_screw_places(k):
    r = R - RECESS + STRIP_T
    fa, fz = station_angle(k, FITTING[0]), FITTING[1]
    places = []
    for i, (z0, z1) in enumerate(zip(STRIP_Z[:-2], STRIP_Z[1:-1])):
        z = z1 - 14 if i == 0 else z0 + 14
        for a in (4.0, LAND_MID, 25.0):
            ang = station_angle(k, a)
            if math.hypot(math.radians(ang - fa) * R, z - fz) > 62:
                places.append((ang, r, 0, z))
    for a in (4.0, LAND_MID - 4.5, LAND_MID + 4.5, 25.0):
        for z in (915.0, 1050.0, 1175.0):
            places.append((station_angle(k, a), r, 0, z))
    return places


def fitting(k):
    """Fin-shaft fitting: Ø96 plug in a pocket, counterbore and a square socket turned 45° (a diamond)."""
    f = radial_cylinder(48, 0, 37)
    f = bd.chamfer(f.edges().filter_by(bd.GeomType.CIRCLE).sort_by(bd.Axis.X)[-1:], 2.0)
    f -= radial_cylinder(30, 33, 40)
    f -= zbox(11, 34, -17, 17, -17, 17).rotate(bd.Axis.X, 45)
    return at(f, station_angle(k, FITTING[0]), FITTING[1], R - 40)


def fitting_screw_places(k):
    a = station_angle(k, FITTING[0])
    return [(a, R - 3, 38 * math.cos(math.radians(45 + 90 * j)), FITTING[1] + 38 * math.sin(math.radians(45 + 90 * j)))
            for j in range(4)]


def fold_hinge(k):
    """Body half of the fold hinge: leaf screwed to the well wall, three knuckles on webs, bored for the pin."""
    n, t = HINGE
    h = zbox(284, 300, -SLOT_HALF, -SLOT_HALF + 3, KNUCKLES[0][0], KNUCKLES[-1][1])
    for z0, z1 in KNUCKLES:
        h += bd.Cylinder(10, z1 - z0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).moved(bd.Location((n, t, z0)))
        h += zbox(n - 6, n + 4, -SLOT_HALF + 3, t, z0, z1)
    h -= bd.Cylinder(4.2, 800).moved(bd.Location((n, t, 820)))
    return h.rotate(bd.Axis.Z, slot_angle(k))


def hinge_pin(k):
    n, t = HINGE
    z0, z1 = KNUCKLES[0][0], KNUCKLES[-1][1]
    pin = bd.Cylinder(4, z1 - z0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).moved(bd.Location((n, t, z0)))
    for z in (z0 - 3, z1):
        pin += bd.Cylinder(7, 3, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).moved(bd.Location((n, t, z)))
    return pin.rotate(bd.Axis.Z, slot_angle(k))


def liner(k):
    top, half, z0, z1 = LINER
    plate = zbox(SLOT_FLOOR, top, -half, half, z0, z1)
    plate = bd.fillet(plate.edges().filter_by(bd.Axis.X), 10.0)
    plate -= bd.Cylinder(7, 20, rotation=(0, 90, 0)).moved(bd.Location((SLOT_FLOOR, 40, 830)))
    return plate.rotate(bd.Axis.Z, slot_angle(k))


def liner_screw_places(k):
    a = slot_angle(k)
    return [(a, LINER[0], t, z) for t, z in [(-115, 460), (-115, 800), (-115, 1150), (115, 460), (115, 700)]]


def rail(k):
    r = rail_tool(k, R) - slot_tool(k)
    taper = bd.Polyline((R - 10, 0, 89), (R + 30, 0, 89), (R + 30, 0, 89 + 160), close=True)
    return r - bd.revolve(bd.Face(bd.Wire(taper.edges())), bd.Axis.Z, 360)


def rail_screw_places(k):
    return [(station_angle(k, 84.0), R, 0, 170.0 + 120 * i) for i in range(9)]


def fin(k):
    """Folding fin, stowed: planform in (u = span from the hinge, z), 16 thick, knuckles between the body's."""
    pts = [(0, 0, FIN_ROOT[0]), (FIN_SPAN, 0, FIN_TIP_LE), (FIN_SPAN, 0, FIN_ROOT[1]), (0, 0, FIN_ROOT[1])]
    plate = bd.extrude(bd.Face(bd.Wire(bd.Polyline(*pts, close=True).edges())), amount=FIN_T / 2, both=True)
    le = plate.faces().filter_by(lambda f: f.normal_at().X > 0.5 and f.normal_at().Z < -0.3)
    plate = bd.chamfer(le.edges().filter_by(lambda e: e.length > 300), 6.0)
    te = plate.faces().sort_by(bd.Axis.Z)[-1]
    plate = bd.chamfer(te.edges().filter_by(bd.Axis.X), 3.0)
    for z0, z1 in KNUCKLES:
        plate -= zbox(-20, 11, -20, 20, z0 - 1, z1 + 1)
    for z0, z1 in zip([k1 for _, k1 in KNUCKLES[:-1]], [k0 for k0, _ in KNUCKLES[1:]]):
        plate += bd.Cylinder(10, z1 - z0 - 2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)).moved(
            bd.Location((0, 0, z0 + 1)))
    plate -= bd.Cylinder(4.2, 800).moved(bd.Location((0, 0, 820)))
    n, t = HINGE
    return plate.rotate(bd.Axis.Z, 90 + FIN_DROP).moved(bd.Location((n, t, 0))).rotate(bd.Axis.Z, slot_angle(k))


def fold_axis(k):
    """The fold hinge axis in the model's frame (+X along the section): deploying turns the fin about -X."""
    psi = math.radians(slot_angle(k))
    n, t = HINGE
    x, y = n * math.cos(psi) - t * math.sin(psi), n * math.sin(psi) + t * math.cos(psi)
    return bd.Axis((820.0, y, -x), (-1, 0, 0))   # local (x, y, z) -> (z, y, -x)


# --- assembly ----------------------------------------------------------------------------------------------------

def section(with_fins=False):
    to_x = bd.Rot(0, 90, 0)  # local +Z (section axis) -> +X; local 180° -> +Z (up)
    groups = {"structure": []}

    def add(group, label, finish, shape):
        part = labelled(shape.moved(to_x), label, colour(finish), finish)
        groups.setdefault(group, []).append(part)
        return part

    relief = None if with_fins else debris_relief()
    metal = "machined_steel" if with_fins else "tube_bundle"
    screws_finish = "fastener" if with_fins else "hot_alloy"
    shell = add("structure", "body", metal, body(relief))
    if not with_fins:
        paint(shell, shell.faces().sort_by(bd.Axis.X)[-1], "#242527")
    add("structure", "aft_ring", "dark_steel" if with_fins else "satin_black", aft_ring())
    add("structure", "aft_lugs", metal, aft_lugs())
    add("structure", "joint_screws", screws_finish, joint_screws())
    pan = screw_head(9, 2.0)
    for k in range(STATIONS):
        g, s = f"fin_station_{k + 1}", k + 1
        panels = add(g, f"skin_strips_{s}", "tint_straw" if with_fins else "tube_bundle",
                     strips(k, exposed_crescent=not with_fins))
        add(g, f"fin_fitting_{s}", "machined_steel" if with_fins else "tube_bundle", fitting(k))
        add(g, f"panel_screws_{s}", screws_finish, screws(pan, strip_screw_places(k)))
        add(g, f"fitting_screws_{s}", screws_finish, screws(screw_head(7, 1.8), fitting_screw_places(k)))
        if with_fins:
            hinge = add(g, f"fold_hinge_{s}", "machined_steel", fold_hinge(k))
            add(g, f"hinge_pin_{s}", "fastener", hinge_pin(k))
            add(g, f"well_liner_{s}", "dark_steel", liner(k))
            add(g, f"liner_screws_{s}", "fastener", screws(screw_head(9, 1.5), liner_screw_places(k)))
            add(g, f"rail_{s}", "polished_alloy", rail(k))
            add(g, f"rail_screws_{s}", "fastener", screws(pan, rail_screw_places(k)))
        else:
            tarnish(panels)
            patch = add(g, f"well_liner_{s}", "graphite", patina().rotate(bd.Axis.Z, slot_angle(k)))
            paint(patch, [f for f in patch.faces() if f.area < 300], "#161716")
            paint(patch, patch.faces().sort_by(bd.SortBy.AREA)[-1], "#51584f")
            add(g, f"rail_{s}", "cast_alloy", debris_trim(k, R))
            add(g, f"rail_screws_{s}", screws_finish, screws(pan, rail_screw_places(k)[3:]))
        if with_fins:
            blade = add(g, f"fin_{s}", "paint_grey", fin(k))
            joint = bd.RevoluteJoint(f"fold_{s}", hinge, axis=fold_axis(k), angular_range=(0, FIN_DEPLOYED))
            bd.RigidJoint(f"fold_{s}", blade, joint.location)
            joint.connect_to(blade.joints[f"fold_{s}"], angle=0)
    label = "Tsirkon rear section, fins stowed" if with_fins else "Tsirkon rear section debris"
    return bd.Compound(children=[bd.Compound(children=c, label=g) for g, c in groups.items()], label=label)


@glb("../GLB/tsirkon_debris.glb", tolerance=0.5, angle=8.6)
@stl("../STL/tsirkon_debris.stl")
@step("../STEP/tsirkon_debris.step")
def tsirkon_debris():
    return section()


@model
def tsirkon_debris_fins():
    """Separate earlier moving illustration with the original rectangular pockets."""
    assembly = section(with_fins=True)
    folds = [f"fold_{k + 1}" for k in range(STATIONS)]
    mechanism_state(assembly, "stowed", **{f: 0 for f in folds})
    mechanism_state(assembly, "deployed", **{f: FIN_DEPLOYED for f in folds})
    return configuration_sequence(assembly, "deploy", [(0, "stowed"), (1.5, "deployed")])


if __name__ == "__main__":
    tsirkon_debris()
    tsirkon_debris_fins()
