"""Shared factories for axisymmetric engine models. Axis = +X, profiles are (x, r) in mm.

Parts are described as recipes: a list of ops applied in order (each op is added, "cut" removes).
build() turns a recipe into a build123d solid; integrations/solidworks/solidworks_api.py PartBuilder.build() turns the
same recipe into native SolidWorks features, so both outputs come from one set of numbers.

    ("revolve", name, points)                               closed (x, r) polygon revolved about X
    ("offset_revolve", name, points, axis_y)                same, about a line parallel to X at height axis_y
    ("spline", name, points)                                spline through points (first on the axis), closed to the axis
    ("cut", name, points)                                   revolved polygon removed from everything before it
    ("torus", name, x, r, tube_r)
    ("ring", name, x, r0, r1, chord, thick, n, stagger, angle=0)   n flat blades from r0 to r1
    ("pins", name, x, r0, r1, dia, n, angle=0)              n radial round pins from r0 to r1
    ("axial_pins", name, x, r, dia, length, n, angle=0)     n cylinders along X, centred on x
    ("loft", name, x, sections, n)                          n blades lofted through elliptical sections [(r, chord, thick, twist°)]
    ("duct", name, stations, wall)                          hollow duct through circles [(x, y_centre, r_outer)], wall thickness
    ("offset_ring", name, points, axis_y, n)                n copies of an offset_revolve around X (e.g. a ring of cones)
    ("fins", name, points, thick, n, angle=0)               n flat fins: (x, r) planform polygon, thickness thick, first fin at +Y
    ("pipe", name, points, dia)                             solid round pipe along a 3D polyline [(x, y, z)], spherical elbows
                                                            (build123d and FreeCAD only; the SolidWorks builder raises)
    ("sweep", name, points, dia, radius)                    solid round duct along a 3D polyline whose corners are arcs of
                                                            `radius` (see sweep_path); build123d and FreeCAD only
    ("lathe", name, points, radius, origin=(0, 0, 0), axis=(1, 0, 0), chamfer=False)
                                                            closed (a, r) polygon revolved about any axis through origin,
                                                            a along the axis; corners rounded to `radius` (see round_profile),
                                                            or cut straight across with chamfer=True
    ("hex_circle", name, origin, axis, r, flats, length, n, angle=0)
                                                            n hex prisms (nuts, bolt heads) on a circle of radius r about the
                                                            axis, each along the axis and centred on the plane through origin
    ("pin_circle", name, origin, axis, r, dia, length, n, angle=0)   the same with round pins (studs)
                                                            (these three: build123d and FreeCAD only)
    ("contour", name, segs, origin=(0, 0, 0), axis=(1, 0, 0))
                                                            closed profile of lines and arcs, ("line", p, q) or ("arc", p, mid, q)
                                                            in (a, r), revolved like a lathe: smooth curves without facets
    ("tiles", name, segs, planform, n, angle=0)             n pieces cut from the thin layer that a contour profile encloses:
                                                            `planform` is their outline seen from outside, [(x, sideways)]
                                                            (these two: build123d and FreeCAD only)

    ("blades", name, x, sections, n, angle=0)               n cambered blades ruled through double-circular-arc sections
                                                            [(r, chord, thick, stagger°, camber°)] (see dca_section)
    ("radial_hex", name, x, r0, r1, flats, n, angle=0)      n hex prisms standing radially from r0 to r1 (lock nuts, bosses)
    ("box", name, centre, size, rotation=(0, 0, 0))         box (dx, dy, dz) about its centre, turned by XYZ Euler angles
    ("ball_circle", name, origin, axis, r, dia, n, angle=0) n balls on a circle about the axis (bearing balls)
    ("mixer", name, x0, x1, r0, crest, valley, n, wall)     lobed (daisy) mixer shell: a circle of radius r0 at x0 ruled to an
                                                            n-lobe contour between radii valley and crest at x1
                                                            (these five: build123d only)
    ("helix", name, x0, x1, r, tube_r, turns)               round tube wound about X from x0 to x1 on radius r (a coil);
                                                            both ends at +Z; build123d only
    ("pin_row", name, start, step, n, axis, dia, length)    n cylinders along `axis`, centred on start + i * step; build123d only
    ("part", name, make, *args)                             whatever make(*args) returns: a solid that ops cannot describe
                                                            (e.g. a blade from lib/airfoils.py); build123d only
    ("cut_<op>", name, ...)                                 any op above removed from everything before it instead of added
                                                            (e.g. cut_pins for radial holes, cut_ring for slots); in FreeCAD only
                                                            where the op itself works there, and not in SolidWorks

`name` becomes the SolidWorks feature name; `angle` rotates the whole ring about X (degrees).
"""
from copy import copy
from math import acos, cos, pi, radians, sin, sqrt, tan

import build123d as bd


def revolved(points, spline=False):
    """Revolve a closed (x, r) profile about the X axis. A spline profile must start on the axis."""
    with bd.BuildPart() as part:
        with bd.BuildSketch(bd.Plane.XY):
            with bd.BuildLine():
                if spline:
                    bd.Spline(*points)
                    bd.Polyline(points[-1], (points[-1][0], 0), points[0])
                else:
                    bd.Polyline(*points, close=True)
            bd.make_face()
        bd.revolve(axis=bd.Axis.X)
    return part.part


def interp(table, x):
    """Piecewise-linear lookup in a sorted [(x, value), ...] table, clamped at the ends."""
    if x <= table[0][0]:
        return table[0][1]
    for (x0, v0), (x1, v1) in zip(table, table[1:]):
        if x <= x1:
            return v0 + (v1 - v0) * (x - x0) / (x1 - x0)
    return table[-1][1]


def tip_radius(r_limit, chord, thick, stagger):
    """Largest radius a flat-ended blade can reach so its corners stay inside r_limit."""
    a = radians(stagger)
    z_ext = chord / 2 * abs(sin(a)) + thick / 2 * abs(cos(a))
    return sqrt(r_limit ** 2 - z_ext ** 2)


def _around(shape, n, angle=0):
    return [bd.Rot(angle + 360 / n * i, 0, 0) * shape for i in range(n)]


def blade_ring(x, r0, r1, chord, thick, n, stagger, angle=0):
    """n flat blades spanning radius r0..r1 at axial station x, staggered about their radial axis."""
    return _around(bd.Pos(x, (r0 + r1) / 2, 0) * bd.Rot(0, stagger, 0) * bd.Box(chord, r1 - r0, thick), n, angle)


def pins(x, r0, r1, dia, n, angle=0):
    return _around(bd.Pos(x, (r0 + r1) / 2, 0) * bd.Cylinder(dia / 2, r1 - r0, rotation=(90, 0, 0)), n, angle)


def axial_pins(x, r, dia, length, n, angle=0):
    return _around(bd.Pos(x, r, 0) * bd.Cylinder(dia / 2, length, rotation=(0, 90, 0)), n, angle)


def torus(x, r, tube_r):
    return bd.Pos(x, 0, 0) * bd.Torus(r, tube_r, rotation=(0, 90, 0))


def blade_section(x, r, chord, thick, twist, k=16):
    """k points around an elliptical blade section on the plane y=r, chord turned `twist`° from +X toward +Z.

    Sections are closed splines through these points rather than true ellipses: point i of every
    section sits at the same angle, so a twisted loft joins matching points in any CAD kernel
    (lofts between ellipses have no defined start point and pinch or bulge when twisted).
    """
    a = radians(twist)
    return [(x + u * cos(a) + w * sin(a), r, u * sin(a) - w * cos(a))
            for u, w in ((chord / 2 * cos(t), thick / 2 * sin(t)) for t in (2 * pi * i / k for i in range(k)))]


def loft_ring(x, sections, n):
    """n blades lofted through blade_section() splines, one per (r, chord, thick, twist) station.

    Ruled (straight between stations): OpenCascade's smooth loft overshoots ~12 % next to the end
    sections; ruled through closely spaced stations matches SolidWorks' smooth loft to 0.01 % in volume.
    """
    wires = [bd.Wire(bd.Edge.make_spline(blade_section(x, *s), periodic=True)) for s in sections]
    return _around(bd.Solid.make_loft(wires, ruled=True), n)


def dca_section(x, r, chord, thick, stagger, camber):
    """Double-circular-arc airfoil on the plane y=r: (leading edge, suction mid, trailing edge, pressure mid).

    The chord is turned `stagger`° from +X toward +Z, as in blade_section. The camber line is a circular arc
    turning `camber`° (signed: positive bulges toward the section's +w side); the two surfaces are arcs through
    the sharp leading and trailing edges and the points thick/2 either side of the camber line at mid-chord.
    """
    a, sag = radians(stagger), chord / 2 * tan(radians(camber) / 4)

    def at(u, w):
        return (x + u * cos(a) + w * sin(a), r, u * sin(a) - w * cos(a))
    return at(-chord / 2, 0), at(0, sag + thick / 2), at(chord / 2, 0), at(0, sag - thick / 2)


def dca_wire(x, r, chord, thick, stagger, camber):
    le, top, te, bottom = dca_section(x, r, chord, thick, stagger, camber)
    flat = abs(chord / 2 * tan(radians(camber) / 4) - thick / 2) < 1e-3 * chord   # pressure side straight
    return bd.Wire([bd.Edge.make_three_point_arc(le, top, te),
                    bd.Edge.make_line(te, le) if flat else bd.Edge.make_three_point_arc(te, bottom, le)])


def blades(x, sections, n, angle=0):
    """n cambered blades, ruled between dca_wire() sections: two faces per span step, so a row stays light."""
    return _around(bd.Solid.make_loft([dca_wire(x, *s) for s in sections], ruled=True), n, angle)


def radial_hex(x, r0, r1, flats, n, angle=0):
    """n hex prisms `flats` across standing radially from r0 to r1 at station x."""
    seed = bd.extrude(bd.RegularPolygon(flats / 2, 6, major_radius=False), amount=r1 - r0)   # along +Z from z=0
    return _around(bd.Pos(x, r0, 0) * bd.Rot(-90, 0, 0) * seed, n, angle)


def box(centre, size, rotation=(0, 0, 0)):
    return bd.Pos(*centre) * bd.Rot(*rotation) * bd.Box(*size)


def ball_circle(origin, axis, r, dia, n, angle=0):
    return _circle(bd.Rot(0, 0, 90) * bd.Sphere(dia / 2), origin, axis, r, n, angle)   # seam turned away from the races


def mixer(x0, x1, r0, crest, valley, n, wall, k=12):
    """Lobed mixer shell: ruled from a circle (r0 at x0) to an n-lobe contour (valley..crest at x1), `wall` thick.

    The contour is a periodic spline through k points per lobe; the lobe flanks are steepened (a cosine pushed
    toward a square wave) so the lobes read as chutes with near-radial sidewalls rather than a sine ripple.
    """
    def lobed(dr):
        pts = []
        for i in range(n * k):
            t = 2 * pi * i / (n * k)
            c = cos(n * t)
            c = c * (1.5 - 0.5 * c * c)   # steeper flanks, same extremes
            rr = (crest + valley) / 2 + (crest - valley) / 2 * c - dr
            pts.append((x1, rr * cos(t), rr * sin(t)))
        return bd.Wire(bd.Edge.make_spline(pts, periodic=True))

    def loft(dr):
        ring = bd.Wire(bd.Edge.make_circle(r0 - dr, bd.Plane(origin=(x0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))))
        return bd.Solid.make_loft([ring, lobed(dr)], ruled=True)
    return loft(0) - loft(wall)


def helix(x0, x1, r, tube_r, turns):
    """A tube of radius tube_r swept along a helix about X: `turns` whole turns from x0 to x1, starting at +Z."""
    path = bd.Helix((x1 - x0) / turns, x1 - x0, r)   # about +Z from (r, 0, 0)
    section = bd.Plane(origin=path @ 0, z_dir=path % 0) * bd.Circle(tube_r)
    coil = bd.sweep(section, path=path, is_frenet=True)
    return bd.Pos(x0, 0, 0) * bd.Rot(0, 90, 0) * bd.Rot(0, 0, 180) * coil   # helix axis Z -> engine axis X


def pin_row(start, step, n, axis, dia, length):
    seed = bd.Plane(origin=(0, 0, 0), z_dir=axis).location * bd.Cylinder(dia / 2, length)
    return [bd.Pos(*(a + b * i for a, b in zip(start, step))) * seed for i in range(n)]


def offset_revolve(points, axis_y):
    return bd.Pos(0, axis_y, 0) * revolved(points)


def offset_ring(points, axis_y, n):
    return _around(offset_revolve(points, axis_y), n)


def duct_stations(start, end, n=9):
    """n circle stations (x, y_centre, r) from start to end; the centreline is an S-bend (smoothstep)."""
    out = []
    for i in range(n):
        t = i / (n - 1)
        s = t * t * (3 - 2 * t)
        out.append((start[0] + (end[0] - start[0]) * t, start[1] + (end[1] - start[1]) * s,
                    start[2] + (end[2] - start[2]) * t))
    return out


def duct(stations, wall):
    """Hollow duct lofted through circles on planes normal to X (ruled: see loft_ring)."""
    def loft(dr):
        return bd.Solid.make_loft([bd.Wire(bd.Edge.make_circle(r - dr, bd.Plane(origin=(x, y, 0), z_dir=(1, 0, 0))))
                                   for x, y, r in stations], ruled=True)
    return loft(0) - loft(wall)


def fins(points, thick, n, angle=0):
    """n flat fins: (x, r) planform in the XY plane, extruded symmetrically to `thick` in Z."""
    with bd.BuildPart() as fin:
        with bd.BuildSketch(bd.Plane.XY):
            with bd.BuildLine():
                bd.Polyline(*points, close=True)
            bd.make_face()
        bd.extrude(amount=thick / 2, both=True)
    return _around(fin.part, n, angle)


def pipe(points, dia):
    """Cylinders between consecutive (x, y, z) points plus a sphere at each inner point (the elbows)."""
    segs = [(bd.Vector(a), bd.Vector(b)) for a, b in zip(points, points[1:])]
    return ([bd.Solid.make_cylinder(dia / 2, (b - a).length, bd.Plane(origin=a, z_dir=b - a)) for a, b in segs]
            + [bd.Pos(*p) * bd.Solid.make_sphere(dia / 2) for p in points[1:-1]])


def sweep_path(points, radius):
    """A 3D polyline with every corner turned into a tangent arc: [("line", p, q) | ("arc", p, mid, q, r)].

    Each arc has `radius`, shortened where a leg is short (tangent length at most 0.45 of it). The end
    points stay where they are. Corners turning less than 1 degree are passed straight through.
    """
    def unit(v):
        length = sqrt(sum(c * c for c in v))
        return [c / length for c in v], length
    segs, at = [], tuple(points[0])
    for p, v, q in zip(points, points[1:], points[2:]):
        (u, lu), (w, lw) = unit([a - b for a, b in zip(p, v)]), unit([a - b for a, b in zip(q, v)])
        turn = pi - acos(max(-1.0, min(1.0, sum(a * b for a, b in zip(u, w)))))
        if turn < radians(1):
            continue
        d = min(radius * tan(turn / 2), 0.45 * lu, 0.45 * lw)
        r = d / tan(turn / 2)
        bis, _ = unit([a + b for a, b in zip(u, w)])
        a, b = tuple(c + e * d for c, e in zip(v, u)), tuple(c + e * d for c, e in zip(v, w))
        mid = tuple(c + e * (r / cos(turn / 2) - r) for c, e in zip(v, bis))
        segs += [("line", at, a), ("arc", a, mid, b, r)]
        at = b
    return segs + [("line", at, tuple(points[-1]))]


def sweep(points, dia, radius):
    """A circle of `dia` swept along sweep_path(points, radius): a duct with real bends and flat ends."""
    segs = sweep_path(points, radius)
    if any(s[0] == "arc" and s[4] <= dia / 2 for s in segs):
        raise ValueError("a bend is tighter than the duct is wide; lengthen the legs or reduce the diameter")
    edges = [bd.Edge.make_line(s[1], s[2]) if s[0] == "line" else bd.Edge.make_three_point_arc(s[1], s[2], s[3])
             for s in segs]
    start = bd.Plane(origin=points[0], z_dir=tuple(bd.Vector(segs[0][2]) - bd.Vector(segs[0][1])))
    return bd.Solid.sweep(bd.Face(bd.Wire(bd.Edge.make_circle(dia / 2, start))), bd.Wire(edges))

def frame(axis):
    """(x, y, z) unit vectors for an op axis: z along it, x = Z cross axis (+Y for the engine axis +X)."""
    z = bd.Vector(axis).normalized()
    x = bd.Vector(0, 0, 1).cross(z)
    x = x.normalized() if x.length > 1e-9 else bd.Vector(1, 0, 0)
    return x, z.cross(x), z


def round_profile(points, radius, chamfer=False):
    """Closed polygon with its corners rounded: [("line", p, q) | ("arc", p, mid, q)] in profile coordinates.

    Each corner gets a tangent arc of `radius`, shortened where an adjacent side is short (tangent
    length at most 0.4 of it). Corners on the axis (r = 0) and bends under 12 degrees (points along
    a curve) stay as they are. chamfer=True joins the tangent points with a line instead: use it for a
    small radius on a large diameter, where a rounded edge meshes into a very large number of triangles.
    `radius` may be a function of the corner (a, r), e.g. to leave the corners that a later cut crosses sharp.
    """
    n, cut, pick = len(points), [], radius if callable(radius) else lambda corner: radius
    for i, v in enumerate(points):
        radius = pick(v)
        p, q = points[i - 1], points[(i + 1) % n]
        u, w = (p[0] - v[0], p[1] - v[1]), (q[0] - v[0], q[1] - v[1])
        lu, lw = sqrt(u[0] ** 2 + u[1] ** 2), sqrt(w[0] ** 2 + w[1] ** 2)
        u, w = (u[0] / lu, u[1] / lu), (w[0] / lw, w[1] / lw)
        half = acos(max(-1.0, min(1.0, u[0] * w[0] + u[1] * w[1]))) / 2  # half the interior angle
        if radius <= 0 or abs(v[1]) < 1e-9 or half > radians(84):
            cut.append((v, None, v))
            continue
        d = min(radius / tan(half), 0.4 * lu, 0.4 * lw)
        r = d * tan(half)
        bis = (u[0] + w[0], u[1] + w[1])
        lb = sqrt(bis[0] ** 2 + bis[1] ** 2)
        k = r / sin(half) - r  # corner to the arc's midpoint, along the bisector
        cut.append(((v[0] + u[0] * d, v[1] + u[1] * d), (v[0] + bis[0] / lb * k, v[1] + bis[1] / lb * k),
                    (v[0] + w[0] * d, v[1] + w[1] * d)))
    segs = []
    for i, (a, mid, b) in enumerate(cut):
        if mid is not None:
            segs.append(("line", a, b) if chamfer else ("arc", a, mid, b))
        segs.append(("line", b, cut[(i + 1) % n][0]))
    return segs


def lathe(points, radius, origin=(0, 0, 0), axis=(1, 0, 0), chamfer=False):
    """Revolve a closed (a, r) profile with rounded (or chamfered) corners about the axis through origin."""
    return contour(round_profile(points, radius, chamfer), origin, axis)


def contour(segs, origin=(0, 0, 0), axis=(1, 0, 0)):
    """Revolve a closed (a, r) profile of ("line", p, q) and ("arc", p, mid, q) about the axis through origin."""
    x, _, z = frame(axis)

    def at(p):
        return bd.Vector(origin) + z * p[0] + x * p[1]
    edges = [bd.Edge.make_line(at(s[1]), at(s[2])) if s[0] == "line"
             else bd.Edge.make_three_point_arc(at(s[1]), at(s[2]), at(s[3])) for s in segs]
    return bd.revolve(bd.Face(bd.Wire(edges)), bd.Axis(origin, tuple(z)))


def tiles(segs, planform, n, angle=0):
    """n copies about X of the piece of a thin revolved layer inside `planform` [(x, sideways)], seen along the radius at
    +Y: markings and tiles that follow a curved skin."""
    high = max(p[1] for s in segs for p in s[1:]) + 10
    prism = bd.extrude(bd.Face(bd.Wire.make_polygon([(x, 0, w) for x, w in planform], close=True)), amount=high, dir=(0, 1, 0))
    seed = (contour(segs) & prism).solids()
    if len(seed) != 1:
        raise ValueError(f"a tile came out as {len(seed)} pieces")
    return _around(seed[0], n, angle)


def _circle(seed, origin, axis, r, n, angle):
    """n copies of a seed solid (built along local +Z about the local origin) on a circle about the op axis."""
    x, _, z = frame(axis)
    loc = bd.Plane(origin=origin, x_dir=tuple(x), z_dir=tuple(z)).location
    return [loc * bd.Rot(0, 0, angle + 360 / n * i) * bd.Pos(r, 0, 0) * seed for i in range(n)]


def hex_circle(origin, axis, r, flats, length, n, angle=0):
    """n hex prisms `flats` across, one corner pointing away from the axis."""
    seed = bd.Pos(0, 0, -length / 2) * bd.extrude(bd.RegularPolygon(flats / 2, 6, major_radius=False), amount=length)
    return _circle(seed, origin, axis, r, n, angle)


def pin_circle(origin, axis, r, dia, length, n, angle=0):
    return _circle(bd.Cylinder(dia / 2, length), origin, axis, r, n, angle)


def along(origin, axis, a):
    """The point `a` along an op axis from origin."""
    length = sqrt(sum(c * c for c in axis))
    return tuple(o + c / length * a for o, c in zip(origin, axis))


def flange_bolts(name, origin, axis, r, size, n, faces, angle=0):
    """Ops for a bolt circle on a flange: a nut and stud end standing on each given face.

    `faces` are (a, side) pairs: the face at `a` along the axis, fasteners on its -1 or +1 side.
    Nuts are 1.6 x size across flats and 0.8 x size high on a stud of diameter `size`. Nothing
    passes through the flange, so the fasteners touch it without intersecting it.
    """
    ops = []
    for i, (a, side) in enumerate(faces):
        ops += [("hex_circle", f"{name}Nuts{i + 1}", along(origin, axis, a + side * 0.4 * size), axis, r,
                 1.6 * size, 0.8 * size, n, angle),
                ("pin_circle", f"{name}Studs{i + 1}", along(origin, axis, a + side * 0.65 * size), axis, r,
                 size, 1.3 * size, n, angle)]
    return ops


def bearing(name, x0, x1, r_in, r_out, n, roller=False):
    """Ops for a rolling bearing on the engine axis: inner and outer race with n balls (or rollers) between.

    Each race takes 0.27 of the radial section; the elements sink 0.5 mm into both, as a ball sits in its
    groove, so the bearing fuses into one solid. Cage, seals and the race grooves are not modelled.
    """
    h, xm, rm = 0.27 * (r_out - r_in), (x0 + x1) / 2, (r_in + r_out) / 2
    dia = (r_out - r_in) - 2 * h + 1.0
    return [("lathe", f"{name}InnerRace", tube_profile(x0, x1, r_in, r_in + h), 0.6),
            ("lathe", f"{name}OuterRace", tube_profile(x0, x1, r_out - h, r_out), 0.6),
            ("axial_pins", f"{name}Rollers", xm, rm, dia, 0.6 * (x1 - x0), n) if roller
            else ("ball_circle", f"{name}Balls", (xm, 0, 0), (1, 0, 0), rm, dia, n)]


def segment(outer, inner, x0, x1):
    """Closed (x, r) profile of a wall between two sorted tables, cut to x0..x1 (axial slice of a shell)."""
    def cut(table):
        return [(x0, interp(table, x0))] + [p for p in table if x0 < p[0] < x1] + [(x1, interp(table, x1))]
    return cut(outer) + list(reversed(cut(inner)))


def tube_profile(x0, x1, r_in, r_out):
    return [(x0, r_in), (x1, r_in), (x1, r_out), (x0, r_out)]


def tube(x0, x1, r_in, r_out):
    """Hollow cylinder along X from x0 to x1."""
    return revolved(tube_profile(x0, x1, r_in, r_out))


OPS = {"revolve": revolved, "offset_revolve": offset_revolve, "duct": duct, "fins": fins, "offset_ring": offset_ring, "spline": lambda pts: revolved(pts, spline=True), "torus": torus,
       "ring": blade_ring, "pins": pins, "axial_pins": axial_pins, "loft": loft_ring, "pipe": pipe, "sweep": sweep,
       "lathe": lathe, "contour": contour, "tiles": tiles, "hex_circle": hex_circle, "pin_circle": pin_circle, "blades": blades, "radial_hex": radial_hex,
       "box": box, "ball_circle": ball_circle, "mixer": mixer, "helix": helix, "pin_row": pin_row,
       "part": lambda make, *args: make(*args)}


def exact_volume(shape, eps=1e-6):
    """Volume by adaptive integration: build123d's `.volume` is ~10 % off on spline lofts (blade rows)."""
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape.wrapped, props, eps, False)
    return props.Mass()


def build(ops):
    """build123d solid from a recipe (see module docstring)."""
    part = bd.Part()
    for kind, name, *args in ops:
        if kind == "cut":
            part = part - revolved(*args)
            continue
        if kind.startswith("cut_"):
            part = part - OPS[kind[4:]](*args)
            continue
        base, part = part, part + OPS[kind](*args)
        # the kernel can return an inside-out or partial solid without an error; `.volume` is the cheap test,
        # confirmed by integration because it also drops when a spline loft is added to a sound solid
        if part.volume < 0.999 * base.volume and exact_volume(part) < 0.999 * (exact_volume(base) if base else 0.0):
            raise ValueError(f"{name}: adding this {kind} lost material (boolean failure); move or reshape it")
    return part


def labelled(shape, label, color, finish=None):
    """Label the part and give it its finish (lib/materials.py look()), or a plain sRGB hex colour."""
    shape.label = label
    if finish is not None:
        from lib.materials import look
        shape.material = look(finish)
    shape.color = color
    return shape


def row(shape, label, places):
    """Compound `label` of copies `<label>_001`... of a part turned about X. `places` is (n, first angle) for n evenly
    spaced copies, or a list of angles. The copies share one geometry, so STEP and GLB files store it once."""
    angles = [places[1] + 360 / places[0] * i for i in range(places[0])] if isinstance(places, tuple) else places
    copies = []
    for i, angle in enumerate(angles, 1):
        c = copy(shape)
        c.locate(bd.Rot(angle, 0, 0) * shape.location)
        c.label = f"{label}_{i:03d}"
        copies.append(c)
    return bd.Compound(children=copies, label=label)


def assemble(parts, label, groups=None, finishes=None, repeats=None):
    """Compound of labelled parts from [(label, color, ops), ...].

    `groups` {group label: [part labels]} nests those parts under a sub-assembly, placed where its
    first part stands in the list; parts in no group stay at the top level. `finishes` {part label:
    finish id} gives each part its finish's look (lib/materials.py); parts without one get `color` alone.
    `repeats` {part label: places} stands copies of that part round the axis (see row()).
    """
    owner = {name: group for group, names in (groups or {}).items() for name in names}
    children, nested = [], {}
    for name, color, ops in parts:
        shape, group = labelled(build(ops), name, color, (finishes or {}).get(name)), owner.get(name)
        if name in (repeats or {}):
            shape = row(shape, name, repeats[name])
        if group is None:
            children.append(shape)
        elif group in nested:
            nested[group].append(shape)
        else:
            nested[group] = [shape]
            children.append(group)
    return bd.Compound(children=[bd.Compound(children=nested[c], label=c) if isinstance(c, str) else c
                                 for c in children], label=label)


def x_half(chord, thick, stagger):
    """Axial half-extent of a staggered flat blade."""
    a = radians(stagger)
    return chord / 2 * abs(cos(a)) + thick / 2 * abs(sin(a))


def stage(name, kind, x, chord, thick, n, stagger, *, bore, outer, hub, gap):
    """Ops for one blade row in a gas path given as (x, r) tables `outer` (casing) and `hub`.

    Rotor ("R"): disk "<name>Disk" from `bore` to the hub + blades reaching to `gap` below the casing.
    Stator ("S"): vanes from `gap` above the hub, flush with the casing (corner-safe).
    """
    dx = x_half(chord, thick, stagger)
    r_out = min(interp(outer, x - dx), interp(outer, x + dx))
    if kind == "R":
        r_hub = interp(hub, x)
        tip = tip_radius(r_out - gap, chord, thick, stagger)
        return [("revolve", f"{name}Disk", tube_profile(x - dx - 2, x + dx + 2, bore, r_hub)),
                ("ring", name, x, r_hub - 5, tip, chord, thick, n, stagger)]
    root = max(interp(hub, x - dx), interp(hub, x + dx)) + gap
    return [("ring", name, x, root, tip_radius(r_out, chord, thick, stagger), chord, thick, n, stagger)]


def web_disk(name, x, half, r_rim, bore):
    """Revolve op for a rotor disk: bore bulb on `bore`, a thin web, and a rim `half` either side of x up to r_rim.

    Falls back to a plain ring when the rim is too close to the bore for a web. Proportions are assumed.
    """
    rim, bulb = max(10.0, 0.10 * r_rim), max(12.0, 0.08 * r_rim)
    web, wide = max(4.0, 0.3 * half), min(half, max(0.65 * half, 8.0))
    if r_rim - rim < bore + bulb + (wide - web) + 6 or wide <= web:
        return ("revolve", f"{name}Disk", tube_profile(x - half, x + half, bore, r_rim))
    neck = bore + bulb + (wide - web)
    return ("revolve", f"{name}Disk", [(x - wide, bore), (x + wide, bore), (x + wide, bore + bulb), (x + web, neck),
                                       (x + web, r_rim - rim), (x + half, r_rim - rim), (x + half, r_rim),
                                       (x - half, r_rim), (x - half, r_rim - rim), (x - web, r_rim - rim),
                                       (x - web, neck), (x - wide, bore + bulb)])


def airfoil_rows(stages, kind, *, outer, hub, gap, bore=0, turbine=False, camber=30, twist=6):
    """Ops for the rotor ("R") or stator ("S") rows of a gas path given as (x, r) tables `outer` and `hub`.

    stages: (name, kind, x, chord, thick, n, stagger°). Blades are cambered (see the `blades` op) and twisted
    +-`twist`° about the given stagger from hub to tip; compressor rows turn the flow toward the axis, turbine
    rows (turbine=True, built at 0.7 of the stagger) away from it. Camber, twist and taper are assumed.
    Rotors: a web disk per row on `bore` (web_disk), drum spacers between neighbouring rims, blades to `gap`
    below the casing. Stators: an outer band against the casing, vanes, and an inner shroud `gap` above the hub.
    """
    ops, last = [], None
    for name, k, x, chord, thick, n, stagger in stages:
        if k != kind:
            continue
        sign = 1 if stagger >= 0 else -1
        mid = abs(stagger) * (0.7 if turbine else 1.0)
        thick = thick if turbine else max(thick, 0.06 * chord)
        bend = sign * camber if turbine else -sign * camber
        secs = [(chord, 1.25 * thick, sign * (mid - twist), bend), (chord, 0.75 * thick, sign * (mid + twist), bend * (0.55 if kind == "R" else 0.9))]
        dx = max(x_half(*s[:3]) for s in secs)
        xs = [x - dx] + [p[0] for p in outer if x - dx < p[0] < x + dx] + [x + dx]
        r_out = min(interp(outer, v) for v in xs)
        if kind == "R":
            r_hub, half = interp(hub, x), dx + 2
            ops.append(web_disk(name, x, half, r_hub, bore))
            if last:
                lx, lhalf, lhub = last
                r0 = min(r_hub, lhub) - 9
                ops.append(("revolve", f"{name}Spacer", tube_profile(lx + lhalf, x - half, r0, r0 + 5)))
            last = (x, half, r_hub)
            ops.append(("blades", name, x, [(r_hub - 5, *secs[0]), (tip_radius(r_out - gap, *secs[1][:3]), *secs[1])], n))
        else:
            root = max(interp(hub, x - dx), interp(hub, x + dx)) + gap
            ops += [("revolve", f"{name}Band", [(v, interp(outer, v)) for v in xs] + [(x + dx, r_out - 4), (x - dx, r_out - 4)]),
                    ("revolve", f"{name}Shroud", tube_profile(x - dx, x + dx, root, root + 3)),
                    ("blades", name, x, [(root + 1.5, *secs[0]), (tip_radius(r_out - 2, *secs[1][:3]), *secs[1])], n)]
    return ops
