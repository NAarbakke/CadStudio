"""Turbomachinery airfoils and the parts round them: platforms, dovetails, slotted disks, vane trunnions.

Axis = +X, one blade stands on +Y, +Z is the direction of rotation; mm and degrees. A blade is built once
and repeated round the axis by assemble() (lib/shapes.py, `repeats`), so it can carry real detail.

Angles are measured from the axial direction and signed: positive leans toward +Z. A compressor rotor has
negative angles (the relative flow comes from ahead of the rotation), its stators positive ones.
"""
from bisect import bisect_right
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt, tan

import build123d as bd


# ---- section shapes, in chord or axial coordinates --------------------------------------------------------

NOSE = 3                                                     # section points that round the trailing edge

def thickness(tc, xt, te, le_index=6.0, k=18):
    """[(s, half thickness)] over a unit chord: the NACA modified four-digit distribution.

    tc: maximum thickness, xt: its position, te: trailing-edge thickness (all as fractions of the chord);
    le_index: 6 is the standard leading-edge radius, larger is blunter, and the radius grows with its square.
    """
    slope = {0.2: 0.200, 0.3: 0.234, 0.4: 0.315, 0.5: 0.465, 0.6: 0.700, 0.7: 1.0}   # trailing-edge slope for tc = 0.2
    keys = sorted(slope)
    i = min(max(bisect_right(keys, xt) - 1, 0), len(keys) - 2)
    d1 = (slope[keys[i]] + (slope[keys[i + 1]] - slope[keys[i]]) * (xt - keys[i]) / (keys[i + 1] - keys[i])) * tc / 0.2
    h, d0, b = tc / 2, te / 2, 1 - xt
    d1 = min(d1, 1.9 * (h - d0) / b)                         # keeps the aft half from overshooting the maximum
    d2 = (3 * (h - d0) - 2 * d1 * b) / b ** 2                 # value h and zero slope at xt
    d3 = (d1 * b - 2 * (h - d0)) / b ** 3
    curve = 2 * d2 + 6 * d3 * b                               # curvature carried over to the fore half
    a0 = 0.2969 * tc / 0.2 * le_index / 6                     # nose radius = a0^2 / 2
    # a0 sqrt(s) + a1 s + a2 s^2 + a3 s^3 through (xt, h) with zero slope and that curvature
    r0, r1, r2 = h - a0 * sqrt(xt), -a0 / (2 * sqrt(xt)), curve + a0 / (4 * xt ** 1.5)
    a3 = (r2 * xt ** 2 - 2 * r1 * xt + 2 * r0) / (2 * xt ** 3)
    a2 = (r1 * xt - r0) / xt ** 2 - 2 * a3 * xt
    a1 = r1 - 2 * a2 * xt - 3 * a3 * xt ** 2
    out = []
    for j in range(k + 1):
        s = (1 - cos(pi * j / k)) / 2
        t = a0 * sqrt(s) + a1 * s + a2 * s * s + a3 * s ** 3 if s < xt else d0 + d1 * (1 - s) + d2 * (1 - s) ** 2 + d3 * (1 - s) ** 3
        out.append((s, max(t, 0.0)))
    return out


def compressor_section(chord, stagger, beta1, beta2, tc, xt=0.5, te=0.012, le_index=6.0, k=18):
    """Closed loop [(u, w)] from the trailing edge round the leading edge and back, u axial, w toward +Z, centred on
    the centroid. The camber line is the cubic that meets the metal angles beta1 and beta2 at the two ends."""
    m0, m1 = tan(radians(beta1 - stagger)), tan(radians(beta2 - stagger))
    a = radians(stagger)
    upper, lower = [], []
    for s, t in thickness(tc, xt, te, le_index, k):
        y = m0 * s * (1 - s) ** 2 + m1 * s * s * (s - 1)
        dy = m0 * (1 - s) * (1 - 3 * s) + m1 * s * (3 * s - 2)
        n = hypot(1, dy)
        upper.append((s - t * dy / n, y + t / n))
        lower.append((s + t * dy / n, y - t / n))
    loop = [(chord * p, chord * q) for p, q in upper[::-1] + lower[1:] + _nose(lower[-1], upper[-1])]
    return _centred([(p * cos(a) - q * sin(a), p * sin(a) + q * cos(a)) for p, q in loop])


def turbine_section(axial, rise, beta1, beta2, tmax, te, le_radius, xt=0.32, k=18, lead=0.38, trail=0.42):
    """[(u, w)] of a turbine airfoil: `axial` width, tangential `rise` from leading to trailing edge, a cubic
    Bezier camber line leaving at beta1 and arriving at beta2, thickness `tmax` at `xt` of the camber line.
    `lead` and `trail` are the Bezier handle lengths as fractions of the chord."""
    chord = hypot(axial, rise)
    p1 = (lead * chord * cos(radians(beta1)), lead * chord * sin(radians(beta1)))
    p2 = (axial - trail * chord * cos(radians(beta2)), rise - trail * chord * sin(radians(beta2)))
    pts = []
    for i in range(201):
        t = i / 200
        a, b, c = 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
        pts.append((a * p1[0] + b * p2[0] + c * axial, a * p1[1] + b * p2[1] + c * rise))
    length = [0.0]
    for p, q in zip(pts, pts[1:]):
        length.append(length[-1] + hypot(q[0] - p[0], q[1] - p[1]))
    total = length[-1]
    index = 6 * sqrt(2 * le_radius / total) / (0.2969 * (tmax / total) / 0.2)
    upper, lower = [], []
    for s, t in thickness(tmax / total, xt, te / total, index, k):
        i = min(max(bisect_right(length, s * total) - 1, 0), 199)
        f = (s * total - length[i]) / (length[i + 1] - length[i])
        x, y = (pts[i][j] + f * (pts[i + 1][j] - pts[i][j]) for j in (0, 1))
        dx, dy = (pts[i + 1][j] - pts[i][j] for j in (0, 1))
        n = hypot(dx, dy)
        upper.append((x - t * total * dy / n, y + t * total * dx / n))
        lower.append((x + t * total * dy / n, y - t * total * dx / n))
    return _centred(upper[::-1] + lower[1:] + _nose(lower[-1], upper[-1]))


def _nose(a, b):
    """Points of the half circle that rounds the trailing edge, going from a to b."""
    cx, cy, dx, dy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[0] - b[0]) / 2, (a[1] - b[1]) / 2
    return [(cx + dx * cos(t) - dy * sin(t), cy + dx * sin(t) + dy * cos(t)) for t in (pi * i / (NOSE + 1) for i in range(1, NOSE + 1))]


def centroid(loop):
    area = mx = my = 0.0
    for (x0, y0), (x1, y1) in zip(loop, loop[1:] + loop[:1]):
        c = x0 * y1 - x1 * y0
        area, mx, my = area + c, mx + (x0 + x1) * c, my + (y0 + y1) * c
    return mx / (3 * area), my / (3 * area)


def _centred(loop):
    cx, cy = centroid(loop)
    return [(x - cx, y - cy) for x, y in loop]


def middle(loop):
    """Axial middle of a section: half way between its leading and trailing edge."""
    us = [u for u, _ in loop]
    return (min(us) + max(us)) / 2


def lookup(rows, r, col):
    """Value of column `col` at radius r in rows sorted by column 0: a monotone cubic (PCHIP) through the table,
    carried on along the end slope outside it."""
    xs, ys = [row[0] for row in rows], [row[col] for row in rows]
    if len(xs) == 1:
        return ys[0]
    h = [b - a for a, b in zip(xs, xs[1:])]
    d = [(b - a) / c for a, b, c in zip(ys, ys[1:], h)]
    m = [d[0]] + [0.0 if p * q <= 0 else 3 * (h0 + h1) / ((2 * h1 + h0) / p + (h1 + 2 * h0) / q)
                  for p, q, h0, h1 in zip(d, d[1:], h, h[1:])] + [d[-1]]
    if r <= xs[0]:
        return ys[0] + m[0] * (r - xs[0])
    if r >= xs[-1]:
        return ys[-1] + m[-1] * (r - xs[-1])
    i = min(bisect_right(xs, r) - 1, len(h) - 1)
    t = (r - xs[i]) / h[i]
    return ((1 + 2 * t) * (1 - t) ** 2 * ys[i] + t * (1 - t) ** 2 * h[i] * m[i]
            + t * t * (3 - 2 * t) * ys[i + 1] + t * t * (t - 1) * h[i] * m[i + 1])


# ---- solids ------------------------------------------------------------------------------------------------

def spaced(rows):
    """Parameters 0..1 along point rows of equal length from their chord lengths, averaged over the rows."""
    spacing = []
    for row in rows:
        steps = [sqrt(sum((c - d) ** 2 for c, d in zip(p, q))) for p, q in zip(row, row[1:])]
        spacing.append([d / sum(steps) for d in steps])
    out = [0.0]
    for steps in zip(*spacing):
        out.append(out[-1] + sum(steps) / len(steps))
    return [u / out[-1] for u in out]


def skin(loops, us=None):
    """B-spline surface through closed loops of 3D points (equal counts), smooth both ways. All loops are interpolated
    at the same parameters, so their splines share one knot vector and the second direction is an interpolation
    through their poles. The kernel's own smooth loft took minutes per blade and lost material."""
    from OCP.Geom import Geom_BSplineSurface
    from OCP.GeomAPI import GeomAPI_Interpolate
    from OCP.collections import Array2_gp_Pnt, HArray1_double, HArray1_gp_Pnt
    from OCP.gp import gp_Pnt

    def spline(points, params, periodic):
        pts, us = HArray1_gp_Pnt(1, len(points)), HArray1_double(1, len(params))
        for i, q in enumerate(points, 1):
            pts.SetValue(i, gp_Pnt(*q))
        for i, u in enumerate(params, 1):
            us.SetValue(i, u)
        fit = GeomAPI_Interpolate(pts, us, periodic, 1e-7)
        fit.Perform()
        curve = fit.Curve()
        if periodic:
            curve.SetNotPeriodic()
        return curve

    us = us or spaced([[*loop, loop[0]] for loop in loops])
    vs = spaced([[loop[i] for loop in loops] for i in range(0, len(loops[0]), max(1, len(loops[0]) // 12))])
    curves = [spline(loop, us, True) for loop in loops]
    first, columns = curves[0], []
    for i in range(1, first.NbPoles() + 1):
        poles = [c.Pole(i) for c in curves]
        columns.append(spline([(q.X(), q.Y(), q.Z()) for q in poles], vs, False))
    net = Array2_gp_Pnt(1, len(columns), 1, columns[0].NbPoles())
    for i, c in enumerate(columns, 1):
        for j in range(1, c.NbPoles() + 1):
            net.SetValue(i, j, c.Pole(j))
    return Geom_BSplineSurface(net, first.Knots(), columns[0].Knots(), first.Multiplicities(), columns[0].Multiplicities(),
                               first.Degree(), columns[0].Degree(), False, False)


def sewn(faces, tolerance=1e-4):
    """One valid solid from faces that close a volume."""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeSolid, BRepBuilderAPI_Sewing
    from OCP.TopAbs import TopAbs_SHELL
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopoDS import TopoDS
    from lib.shapes import exact_volume
    sewing = BRepBuilderAPI_Sewing(tolerance)
    for f in faces:
        sewing.Add(getattr(f, "wrapped", f))
    sewing.Perform()
    shells = TopExp_Explorer(sewing.SewedShape(), TopAbs_SHELL)
    shell = TopoDS.Shell(shells.Current())
    solid = bd.Solid(BRepBuilderAPI_MakeSolid(shell).Solid())
    # the quick .volume can have the wrong sign on spline skins; and turn the shell, since the exports ignore a solid's own flag
    if exact_volume(solid, 1e-3) < 0:
        solid = bd.Solid(BRepBuilderAPI_MakeSolid(TopoDS.Shell(shell.Reversed())).Solid())
    if not solid.is_valid:
        raise ValueError("the faces do not close into a valid solid")
    return solid


def _face(surface):
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace
    return BRepBuilderAPI_MakeFace(surface, 1e-6).Face()


def _edge(curve):
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge
    return BRepBuilderAPI_MakeEdge(curve).Edge()


def airfoil(stations, nose=NOSE):
    """Solid through [(loop, origin, u direction)]: each loop lies in the plane of its u direction and Z, with
    origin (x, y) and u direction (dx, dy) in the XY plane. One smooth surface divided, as on a real blade model, into
    pressure side, suction side, leading and trailing edge (the edges need a fine mesh, the sides do not), plus the two
    flat ends. The loops run from the trailing edge round the leading edge and back, ending with `nose` points that
    round the trailing edge."""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace
    loops = [[(x + u * dx, y + u * dy, w) for u, w in loop] for loop, (x, y), (dx, dy) in stations]
    us = spaced([[*loop, loop[0]] for loop in loops])
    surface, k = skin(loops, us), (len(loops[0]) - 1 - nose) // 2
    cuts = [0.0, us[k - k // 6], us[k + k // 6], us[2 * k], 1.0]
    patches = []
    for u0, u1 in zip(cuts, cuts[1:]):
        patch = surface.Copy()
        patch.Segment(u0, u1, 0.0, 1.0)
        patches.append(patch)
    ends = [BRepBuilderAPI_MakeFace(bd.Wire([bd.Edge(_edge(p.VIso(v))) for p in patches]).wrapped, True).Face() for v in (0.0, 1.0)]
    solid = sewn([*(_face(p) for p in patches), *ends])
    if len(solid.faces()) != 6:
        raise ValueError("airfoil surface did not close into six faces")
    return solid


def ruled(a, b):
    """Ruled B-spline surface between two curves with the same knots."""
    from OCP.Geom import Geom_BSplineSurface
    from OCP.collections import Array1_double, Array1_int, Array2_gp_Pnt
    net, ends, twice = Array2_gp_Pnt(1, a.NbPoles(), 1, 2), Array1_double(1, 2), Array1_int(1, 2)
    for j, curve in enumerate((a, b), 1):
        ends.SetValue(j, j - 1.0)
        twice.SetValue(j, 2)
        for i in range(1, curve.NbPoles() + 1):
            net.SetValue(i, j, curve.Pole(i))
    return Geom_BSplineSurface(net, a.Knots(), ends, a.Multiplicities(), twice, a.Degree(), 1, False, False)


def shell_between(outer, inner):
    """Thin-walled tube between two skins given as loops of 3D points, its two ends closed by ruled strips. The ends
    need not be flat: a scalloped edge is drawn by the points themselves."""
    us = spaced([[*loop, loop[0]] for loop in outer])         # shared, so that the strips can be ruled
    a, b = skin(outer, us), skin(inner, us)
    return sewn([_face(s) for s in (a, b, ruled(a.VIso(0.0), b.VIso(0.0)), ruled(a.VIso(1.0), b.VIso(1.0)))], 1e-3)


def straightened(points, tol=1e-3):
    """A closed polygon without repeated points and without points in the middle of a straight side: two pieces of one
    cone side by side make the kernel's booleans drop both."""
    pts = [p for i, p in enumerate(points) if hypot(p[0] - points[i - 1][0], p[1] - points[i - 1][1]) > 1e-6]
    i = 0
    while len(pts) > 3 and i < len(pts):
        a, p, b = pts[i - 1], pts[i], pts[(i + 1) % len(pts)]
        ux, uy, vx, vy = p[0] - a[0], p[1] - a[1], b[0] - p[0], b[1] - p[1]
        if abs(ux * vy - uy * vx) < tol * hypot(b[0] - a[0], b[1] - a[1]) and ux * vx + uy * vy > 0:
            pts.pop(i)
            i = max(i - 1, 0)
        else:
            i += 1
    return pts


def profile(points):
    """Face from a closed (x, r) polygon in the XY plane, always facing +Z so that profiles join."""
    points = straightened(points)
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, [*points[1:], points[0]])) < 0:
        points = points[::-1]
    return bd.Face(bd.Wire(bd.Polyline(*[(p[0], p[1], 0) for p in points], close=True).edges()))


def ring(points):
    """The polygon turned all the way round X."""
    return bd.revolve(profile(points), bd.Axis.X)


def wedge(n, x0, x1, y0, y1, skew=0.0, gap=0.3, xm=None, shift=0.0):
    """The share of one blade in a row of n: between two planes at +-180/n degrees, both turned by `skew` about
    the blade's radial line at xm, with `gap` left to the neighbour. `shift` turns the whole wedge (degrees)."""
    a, xm = radians(180 / n), (x0 + x1) / 2 if xm is None else xm
    faces = []
    for y in (y0, y1):
        half, slope = y * tan(a) - gap / 2 / cos(radians(skew)), tan(radians(skew)) / cos(a)
        faces.append(bd.Wire(bd.Polyline(*[(x, y, slope * (x - xm) + side * half) for x, side in
                                           ((x0, -1), (x1, -1), (x1, 1), (x0, 1))], close=True).edges()))
    return bd.Rot(shift, 0, 0) * bd.Solid.make_loft(faces, ruled=True)


def sector(points, n, skew=0.0, gap=0.3, xm=None, shift=0.0):
    """One blade's share of the turned polygon: a platform, a band or a shroud segment."""
    xs, rs = [p[0] for p in points], [p[1] for p in points]
    xm = (min(xs) + max(xs)) / 2 if xm is None else xm
    half = 180 / n + degrees(atan2((max(xs) - min(xs)) * abs(tan(radians(skew))), max(min(rs), 1))) + 1.0
    arc = min(2 * half, 359.0)
    seg = bd.Rot(shift - arc / 2, 0, 0) * bd.revolve(profile(points), bd.Axis.X, arc)
    expected = seg.volume * 360 / n / arc

    def by_wedge():
        low = min(rs) * cos(radians(min(arc / 2, 80))) - 2
        return seg & wedge(n, min(xs) - 1, max(xs) + 1, low, max(rs) + 1, skew, gap, xm, shift)

    def by_halves():
        out, a, big = seg, radians(180 / n), 4 * max(rs)
        for side in (-1, 1):                                  # the wedge's two planes, as large boxes standing on them
            normal = bd.Vector(-tan(radians(skew)) / cos(a), -side * tan(a), 1.0) * side
            plane = bd.Plane(origin=(xm, max(rs), side * (max(rs) * tan(a) - gap / 2 / cos(radians(skew)))), z_dir=normal.normalized())
            out = out - bd.Rot(shift, 0, 0) * plane.location * bd.Pos(0, 0, big / 2) * bd.Box(big, big, big)
        return out
    for attempt in (by_wedge, by_halves):                     # the kernel sometimes returns nothing for the first
        cut = attempt()
        if cut is not None and len(cut.solids()) == 1 and abs(cut.volume - expected) < 0.25 * expected:
            return cut.solids()[0]
    raise ValueError(f"platform sector: no cut near the expected {expected:.0f} mm3")


def one(shape):
    """The single solid of a boolean result."""
    solids = shape.solids()
    if len(solids) != 1:
        raise ValueError(f"expected one solid, got {len(solids)} of volume {[round(s.volume, 1) for s in solids]}")
    return solids[0]


def prism(points, x0, x1, skew=0.0, xm=None, fillet=0.0):
    """A (z, y) outline run along X from x0 to x1, turned by `skew` about the radial line at xm."""
    xm = (x0 + x1) / 2 if xm is None else xm
    k, long = 1 / cos(radians(skew)), abs(tan(radians(skew))) * max(abs(z) for z, _ in points) + 1 if skew else 0
    face = bd.Face(bd.Wire(bd.Polyline(*[(0, y, z) for z, y in points], close=True).edges()))
    if fillet:
        face = face.fillet_2d(fillet, face.vertices())
    a, b = (x0 - xm) * k - long, (x1 - xm) * k + long
    body = bd.Pos(a, 0, 0) * bd.extrude(face, amount=b - a, dir=(1, 0, 0))
    body = bd.Pos(xm, 0, 0) * bd.Rot(0, -skew, 0) * body
    if skew:
        ys = [y for _, y in points]
        body = body & bd.Pos((x0 + x1) / 2, (min(ys) + max(ys)) / 2, 0) * bd.Box(x1 - x0, max(ys) - min(ys) + 10, 4 * max(abs(z) for z, _ in points) + 4 * long + 10)
    return one(bd.Part() + body)


def dovetail(r_top, r_bottom, neck, flare, clear=0.0):
    """(z, y) outline of a single-tang axial dovetail: `neck` wide at the top, `flare` wide at its tang."""
    h = r_top - r_bottom
    c = clear
    return [(-neck / 2 - c, r_top + (1 if c else 0)), (-neck / 2 - c, r_top - 0.34 * h), (-flare / 2 - c, r_top - 0.66 * h - c / 2),
            (-flare / 2 - c, r_bottom + 0.14 * h - c), (-flare / 2 + 0.12 * h, r_bottom - c), (flare / 2 - 0.12 * h, r_bottom - c),
            (flare / 2 + c, r_bottom + 0.14 * h - c), (flare / 2 + c, r_top - 0.66 * h - c / 2), (neck / 2 + c, r_top - 0.34 * h),
            (neck / 2 + c, r_top + (1 if c else 0))]


def firtree(r_top, r_bottom, width, tangs=2, clear=0.0):
    """(z, y) outline of a turbine fir tree with `tangs` pairs of teeth, narrowing toward the bore. `width` is
    the widest tang; each neck is about 0.62 of the tang above it."""
    c, step = clear, (r_top - r_bottom) / tangs
    right = [(0.34 * width + c, r_top + (1 if c else 0))]
    for i in range(tangs):
        w = width * (1 - 0.24 * i)
        y = r_top - i * step
        right += [(0.34 * w + c, y - 0.22 * step), (0.50 * w + c, y - 0.46 * step - c / 2), (0.50 * w + c, y - 0.64 * step - c)]
        right.append((0.5 * w * 0.52 + c, y - step - (c if i == tangs - 1 else 0)))
    return [(-z, y) for z, y in right] + [(z, y) for z, y in reversed(right)]


def around(shape, n, angle=0.0):
    """n located copies about X."""
    return [bd.Rot(angle + 360 / n * i, 0, 0) * shape for i in range(n)]


def cut_row(body, tool, n, angle=0.0):
    """body with n copies of tool removed. The kernel can drop some tools of a many-tool cut without an error, so
    the lost volume is compared with n times that of the first copy."""
    from lib.shapes import exact_volume
    seed = body & (bd.Rot(angle, 0, 0) * tool)
    out = body - around(tool, n, angle)
    for volume in (lambda s: s.volume, exact_volume):         # the quick measure first, the exact one if it disagrees
        first, lost = volume(seed), volume(body) - volume(out)
        if abs(lost - n * first) <= 0.02 * n * first + 1.0:
            return out
    raise ValueError(f"row of {n} cuts removed {lost:.0f} mm3, expected {n * first:.0f}")


def radial_pin(x, r0, r1, dia, z=0.0):
    return bd.Pos(x, (r0 + r1) / 2, z) * bd.Rot(90, 0, 0) * bd.Cylinder(dia / 2, r1 - r0)


def axial_pin(x0, x1, r, dia):
    return bd.Pos((x0 + x1) / 2, r, 0) * bd.Rot(0, 90, 0) * bd.Cylinder(dia / 2, x1 - x0)


def fit_skew(stations, n, xm, limit=65.0):
    """(skew, shift, margin): the turn of a row's platform joints that best keeps these airfoil sections between
    them, the angle the pair of joints is shifted by, and the room left on each side in mm."""
    r = min(y for _, (_, y), _ in stations)
    pts = [(x + u * d[0] - xm, w) for loop, (x, _), d in stations for u, w in loop]
    best = None
    for i in range(int(-2 * limit), int(2 * limit) + 1):
        skew = i / 2
        off = [w - tan(radians(skew)) * u for u, w in pts]
        margin = (r * pi / n - (max(off) - min(off)) / 2) * cos(radians(skew))
        if best is None or margin > best[2]:
            best = (skew, degrees((max(off) + min(off)) / 2 / r), margin)
    return best


def bands(stations, n, per, x, *polygons, gap=0.3):
    """The turned polygons cut to a segment of `per` of a row's n airfoils. The joints between segments run straight aft,
    or are skewed along the airfoils where a straight one would cross them."""
    skew, shift, margin = fit_skew(stations, n, x, 0)
    if margin < 0.4:
        skew, shift, _ = fit_skew(stations, n, x, 50)
    return [sector(p, n / per, skew, gap, x, shift) for p in polygons]


# ---- rows of a gas path ------------------------------------------------------------------------------------

def compressor_stations(rows, sign, xmid, r0, r1, n=9, te=0.012, at=None):
    """airfoil() stations from r0 to r1 for table rows (r, chord, beta1, beta2, stagger, t/c, thickness position %),
    lengths in cm as printed. sign: -1 rotor, +1 stator. xmid(r): axial middle of the section, or None to stack the
    centroids at x = at."""
    rows, out = sorted(rows), []
    for i in range(n):
        r = r0 + (r1 - r0) * i / (n - 1)
        c, b1, b2, xi, tc, xt = (lookup(rows, r / 10, k) for k in range(1, 7))
        loop = compressor_section(10 * c, sign * xi, sign * b1, sign * b2, tc, xt / 100, te)
        out.append((loop, (xmid(r) - middle(loop) if xmid else at, r), (1, 0)))
    return out


def turbine_stations(rows, x, r0, r1, n=7):
    """airfoil() stations from r0 to r1 for rows (r, axial, rise, beta1, beta2, tmax, te, nose radius), mm."""
    out = []
    for i in range(n):
        r = r0 + (r1 - r0) * i / (n - 1)
        loop = turbine_section(*(lookup(rows, r, k) for k in range(1, 8)))
        out.append((loop, (x - middle(loop), r), (1, 0)))
    return out


def level(line, x):
    """Radius of a sorted (x, r) line at x, carried on along its end segments."""
    i = min(max(bisect_right([p[0] for p in line], x) - 1, 0), len(line) - 2)
    (x0, r0), (x1, r1) = line[i], line[i + 1]
    return r0 + (r1 - r0) * (x - x0) / (x1 - x0)


def span(line, x0, x1, dr=0.0):
    """The part of an (x, r) line between x0 and x1, moved out by dr."""
    return [(x0, level(line, x0) + dr)] + [(x, r + dr) for x, r in line if x0 + 0.5 < x < x1 - 0.5] + [(x1, level(line, x1) + dr)]


def band(line, x0, x1, a, b):
    """Closed (x, r) polygon between the line moved by a and by b, from x0 to x1."""
    return span(line, x0, x1, a) + span(line, x0, x1, b)[::-1]


def arc_of(points, half, shift=0.0):
    """The polygon turned about X from -half to +half degrees round +Y."""
    return bd.Rot(shift - half, 0, 0) * bd.revolve(profile(points), bd.Axis.X, 2 * half)


def reach(stations):
    """Half angle (degrees) that holds every section of the stations."""
    return max(degrees(atan2(max(abs(w) for _, w in loop), y)) for loop, (_, y), _ in stations) + 3


def between(stations, inner, outer, a=0.0, b=0.0):
    """The airfoil cut to the surfaces turned from the lines `inner` + a and `outer` + b, checked against the
    section areas: the kernel now and then returns nothing, or the wrong side, for one position of the cutter."""
    xs = [x + u * d[0] for loop, (x, _), d in stations for u, _ in loop]
    x0, x1, blade = min(xs) - 2, max(xs) + 2, airfoil(stations)
    whole = blade.bounding_box()
    for wider in (0.0, 1.7, 4.1):
        cut = blade & arc_of(span(inner, x0 - wider, x1 + wider, a) + span(outer, x0 - wider, x1 + wider, b)[::-1], reach(stations) + wider)
        if cut is not None and len(cut.solids()) == 1:
            box = cut.bounding_box()
            if cut.is_valid and box.max.Y - box.min.Y > 0.5 * (whole.max.Y - whole.min.Y):
                return cut.solids()[0]
    raise ValueError("the airfoil could not be cut to the gas path")


# ---- turned parts, disks and fasteners -----------------------------------------------------------------------

def joined(*polygons, minus=()):
    """Corner points of the union of (x, r) polygons, less those in `minus`, as one closed polygon."""
    shape = bd.Sketch() + [profile(p) for p in polygons]
    if minus:
        shape = shape - [profile(p) for p in minus]
    faces = shape.faces()
    if len(faces) != 1 or faces[0].inner_wires():
        boxes = [f.bounding_box() for f in faces]
        raise ValueError("the profiles do not join to one face without holes: " + ", ".join(
            f"x {b.min.X:.1f}..{b.max.X:.1f} r {b.min.Y:.1f}..{b.max.Y:.1f}" for b in boxes))
    edges = faces[0].outer_wire().order_edges()
    pts = [(e @ 0) for e in edges]
    pts = [(p.X, p.Y) for p in pts]
    keep = []
    for i, p in enumerate(pts):                               # drop points on a straight run
        a, b = pts[i - 1], pts[(i + 1) % len(pts)]
        if abs((p[0] - a[0]) * (b[1] - a[1]) - (p[1] - a[1]) * (b[0] - a[0])) > 1e-6 * hypot(b[0] - a[0], b[1] - a[1]) + 1e-9:
            keep.append(p)
    return keep


def turned(*polygons, radius=1.0, minus=(), sharp=()):
    """Solid of revolution of joined(polygons) with its corners rounded to `radius`, except inside the boxes
    (x0, x1, r0, r1) in `sharp`: cutting slots or holes through a rounded edge is some fifty times slower."""
    from lib.shapes import lathe
    return one(lathe(joined(*polygons, minus=minus),
                     lambda p: 0 if any(a <= p[0] <= b and c <= p[1] <= d for a, b, c, d in sharp) else radius))


def disk(x, bore, bulb_top, bulb, web, rim_in, rim_out, rim, slope=1.0):
    """(x, r) polygon of a rotor disk: bore bulb, web and rim, half widths bulb, web and rim about x."""
    up, down = bulb_top + (bulb - web) * slope, rim_in - (rim - web) * 0.7
    return [(x - bulb, bore), (x + bulb, bore), (x + bulb, bulb_top), (x + web, up), (x + web, down), (x + rim, rim_in), (x + rim, rim_out),
            (x - rim, rim_out), (x - rim, rim_in), (x - web, down), (x - web, up), (x - bulb, bulb_top)]


def tooth(x, r0, r1, base=3.0, lean=0.0):
    """Labyrinth seal tooth on the radius r0 (sunk 1 mm) with its tip at r1."""
    return [(x - base / 2, r0 - 1), (x + base / 2, r0 - 1), (x + lean + 0.35, r1), (x + lean - 0.35, r1)]


def bolt(x0, x1, r, d):
    """Hex bolt through flanges from x0 to x1 at radius r, head at the x0 side, washer and nut at x1."""
    def hexagon(a, b, flats):
        return bd.Pos(a, r, 0) * bd.Rot(0, 90, 0) * bd.extrude(bd.RegularPolygon(flats / 2, 6, major_radius=False), amount=b - a)
    return one(axial_pin(x0 - 0.2, x1 + 1.25 * d, r, d) + hexagon(x0 - 0.62 * d, x0, 1.5 * d) + hexagon(x1 + 0.12 * d, x1 + 1.0 * d, 1.5 * d)
               + axial_pin(x1, x1 + 0.12 * d, r, 1.7 * d))


def drill(body, x0, x1, r, d, n, angle=0.0):
    """Bolt holes (0.4 mm over d) through body between x0 and x1."""
    return one(cut_row(body, axial_pin(x0 - 0.5, x1 + 0.5, r, d + 0.4), n, angle))


def slotted(x0, x1, r0, r1, outline, n):
    """Rim from r0 to r1 with n axial slots of a (z, y) outline (open at the top, wider than r1 or level with it),
    drawn as one closed wire and extruded: no boolean, so 156 slots cost no more than one."""
    pts = [(z, y) for z, y in outline if y <= r1 - 0.05]
    zl, zr = pts[0][0], pts[-1][0]                            # the slot's walls where they meet the rim
    pts = [(zl, sqrt(r1 ** 2 - zl ** 2))] + [p for p in pts if p[1] < sqrt(r1 ** 2 - p[0] ** 2) - 0.05] + [(zr, sqrt(r1 ** 2 - zr ** 2))]
    edges, pitch = [], 2 * pi / n

    def turn(p, a):
        return bd.Vector(x0, p[1] * cos(a) - p[0] * sin(a), p[1] * sin(a) + p[0] * cos(a))
    for i in range(n):
        a = i * pitch
        run = [turn(p, a) for p in pts]
        edges += [bd.Edge.make_line(p, q) for p, q in zip(run, run[1:])]
        edges.append(bd.Edge.make_three_point_arc(run[-1], turn((0, r1), a + pitch / 2), turn(pts[0], a + pitch)))
    outer = bd.Wire(edges)
    inner = bd.Wire(bd.Edge.make_circle(r0, bd.Plane(origin=(x0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))))
    return bd.Solid.extrude(bd.Face(outer, [inner]), (x1 - x0, 0, 0))


def set_rim(body, rim, r):
    """body with a rim sat on its outer cylinder of radius r. The two share that whole face, so it is dropped from
    both and the shells are sewn: a boolean union needs a minute for a disk with 70 fir-tree slots."""
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.GeomAbs import GeomAbs_Cylinder
    a = rim.bounding_box()

    def seat(shape):
        found, near = [], []
        for f in shape.faces():
            surface = BRepAdaptor_Surface(f.wrapped)
            if surface.GetType() == GeomAbs_Cylinder and abs(surface.Cylinder().Radius() - r) < 1e-3:
                b = f.bounding_box()
                near.append((round(b.min.X, 2), round(b.max.X, 2)))
                if abs(b.min.X - a.min.X) < 0.01 and abs(b.max.X - a.max.X) < 0.01:
                    found.append(f)
        if len(found) != 1:
            raise ValueError(f"{len(found)} seats of radius {r} from x {a.min.X:.2f} to {a.max.X:.2f}, expected one; that radius has {near}")
        return found[0]
    drop = seat(body), seat(rim)
    out = sewn([f for shape, gone in zip((body, rim), drop) for f in shape.faces() if not f.is_same(gone)])
    if abs(out.volume - body.volume - rim.volume) > 0.002 * out.volume:
        raise ValueError("the rim and the disk do not sew into one solid")
    return out
