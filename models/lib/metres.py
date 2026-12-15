"""Solids authored in metres in a Y-up frame, returned in the project's millimetres with +Z up.

For the models ported from SystemsAnalysisTool, whose Blender sources are written +X forward, +Y up,
+Z to starboard: keeping that frame keeps every station as it was measured. A point (x, y, z) here is
(1000 x, -1000 z, 1000 y) in the model (so +Y is to port). `assembly()` takes
[(sub-assembly, label, finish, [solids])], fuses each part and trims it clear of the parts listed before
it, so no two parts share volume.
"""
from math import atan2, cos, hypot, pi, sin, tan

import build123d as bd

from lib.materials import colour
from lib.shapes import labelled

S = 1000.0


def V(p):
    return bd.Vector(p[0] * S, -p[2] * S, p[1] * S)


# ------------------------------------------------------------------------------------------- outlines ---
def rounded(pts, r, seg=4):
    """Closed 2D polygon with its corners rounded."""
    out, n = [], len(pts)
    for i in range(n):
        (ax, ay), (bx, by), (cx, cy) = pts[i - 1], pts[i], pts[(i + 1) % n]
        l1, l2 = hypot(ax - bx, ay - by), hypot(cx - bx, cy - by)
        d1, d2 = ((ax - bx) / l1, (ay - by) / l1), ((cx - bx) / l2, (cy - by) / l2)
        ang = atan2(abs(d1[0] * d2[1] - d1[1] * d2[0]), d1[0] * d2[0] + d1[1] * d2[1])
        if r <= 0 or ang > pi - 1e-3:
            out.append((bx, by))
            continue
        t = min(r / tan(ang / 2), .45 * l1, .45 * l2)
        rr = t * tan(ang / 2)
        m = hypot(d1[0] + d2[0], d1[1] + d2[1])
        k = rr / sin(ang / 2) / m
        ox, oy = bx + (d1[0] + d2[0]) * k, by + (d1[1] + d2[1]) * k
        a1 = atan2(by + d1[1] * t - oy, bx + d1[0] * t - ox)
        da = (atan2(by + d2[1] * t - oy, bx + d2[0] * t - ox) - a1 + pi) % (2 * pi) - pi
        out += [(ox + rr * cos(a1 + da * j / seg), oy + rr * sin(a1 + da * j / seg)) for j in range(seg + 1)]
    return out


def rect(u0, u1, v0, v1, r=0.0):
    return rounded([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], r)


# --------------------------------------------------------------------------------------------- solids ---
def wire(points, close=True):
    return bd.Wire.make_polygon([V(p) for p in points], close=close)


def loft(rings, ruled=True):
    """Solid through closed rings of (x, y, z) points; the end rings must be planar."""
    return bd.Solid.make_loft([wire(r) for r in rings], ruled)


def smooth_loft(rings, ruled=False):
    """Solid through closed spline rings; the skin a spline through them unless `ruled`."""
    wires = [bd.Wire([bd.Edge.make_spline([V(p) for p in r], periodic=True)]) for r in rings]
    return bd.Solid.make_loft(wires, ruled)


def foil_loft(rings):
    """Straight-tapered surface between aerofoil rings listed from the leading edge, upper side first."""
    def foil(r):
        half = len(r) // 2
        upper, lower = r[:half + 1], r[half:] + r[:1]
        return bd.Wire([bd.Edge.make_spline([V(p) for p in upper]), bd.Edge.make_spline([V(p) for p in lower])])

    return bd.Solid.make_loft([foil(r) for r in rings], True)


def skin(path, radii):
    """Round section of varying radius through the points of a path, ruled between them (cheap to trim against)."""
    last = len(path) - 1
    wires = []
    for i, p in enumerate(path):
        t = V(path[min(i + 1, last)]) - V(path[max(i - 1, 0)])
        wires.append(bd.Wire(bd.Edge.make_circle(radii[i] * S, bd.Plane(origin=V(p), z_dir=t))))
    return bd.Solid.make_loft(wires, True)


def prism(points, direction):
    """Planar polygon of (x, y, z) points extruded by the (x, y, z) vector `direction`."""
    return bd.Solid.extrude(bd.Face(wire(points)), V(direction))


def plate(outline, holes, thick, place, edge=0.0):
    """Flat plate from a 2D (u, v) outline with holes; place(u, v, w) maps it to (x, y, z), w across it."""
    def face(loop):
        return bd.Face(wire([place(u, v, -thick / 2) for u, v in loop]))

    out = face(outline)
    a, b = V(place(0, 0, -thick / 2)), V(place(0, 0, thick / 2))
    solid = bd.Solid.extrude(out, b - a)
    for hole in holes:
        cutter = bd.Solid.extrude(face(hole).moved(bd.Location(a - b)), (b - a) * 3)
        solid = one(solid - cutter)
    return eased(solid, edge) if edge else solid


def one(shape):
    """The single solid of a boolean result, or a compound when it came apart."""
    solids = shape.solids()
    return solids[0] if len(solids) == 1 else bd.Compound(children=list(solids))


def eased(solid, edge):
    """The solid with its edges chamfered; unchanged where the kernel cannot."""
    try:
        out = solid.chamfer(edge * S, None, solid.edges())
        return out if out.is_valid else solid
    except Exception:
        return solid


def box(c, s, edge=0.0):
    x, y, z = c
    sx, sy, sz = s
    b = bd.Solid.make_box(sx * S, sz * S, sy * S, bd.Plane(origin=V((x - sx / 2, y - sy / 2, z + sz / 2))))
    return eased(b, edge) if edge else b


def span(x0, x1, y0, y1, z0, z1, edge=0.0):
    return box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), edge)


def cyl(a, b, r, r1=None):
    """Cylinder (or cone, with r1) from point a to point b."""
    a, b = V(a), V(b)
    plane = bd.Plane(origin=a, z_dir=b - a)
    if r1 is None or abs(r1 - r) < 1e-9:
        return bd.Solid.make_cylinder(r * S, (b - a).length, plane)
    return bd.Solid.make_cone(r * S, r1 * S, (b - a).length, plane)


def turned(profile, origin=(0, 0, 0), axis=(0, 1, 0), curve=None):
    """Solid of revolution: (distance along `axis`, radius) pairs revolved about the axis through `origin`.

    `curve` (first, last) joins those profile points with one spline instead of straight segments.
    """
    o, z = V(origin), V(axis).normalized()
    x = bd.Vector(1, 0, 0) if abs(z.X) < 0.9 else bd.Vector(0, 1, 0)
    x = (x - z * x.dot(z)).normalized()
    pts = [o + z * (a * S) + x * (r * S) for a, r in profile]
    pts += [o + z * (profile[-1][0] * S), o + z * (profile[0][0] * S)]
    clean = [pts[0]]
    for p in pts[1:]:
        if (p - clean[-1]).length > 1e-6:
            clean.append(p)
    if (clean[-1] - clean[0]).length < 1e-6:
        clean.pop()
    if curve:
        ia, ib = (min(range(len(clean)), key=lambda k: (clean[k] - pts[i]).length) for i in curve)
        ring = clean[ib:] + clean[:ia + 1]
        edges = [bd.Edge.make_spline(clean[ia:ib + 1])] + [bd.Edge.make_line(p, q) for p, q in zip(ring, ring[1:])]
        face = bd.Face(bd.Wire(edges))
    else:
        face = bd.Face(bd.Wire.make_polygon(clean, close=True))
    return bd.Solid.revolve(face, 360, bd.Axis(o, z))


def rod(points, r):
    """Round rod along a polyline: a cylinder per leg and a ball at each inner point."""
    parts = [cyl(a, b, r) for a, b in zip(points, points[1:])]
    return parts + [bd.Solid.make_sphere(r * S, bd.Plane(origin=V(p))) for p in points[1:-1]]


def tube(points, r, bend):
    """Round tube along a polyline with its corners bent to radius `bend`."""
    from lib.shapes import sweep

    return sweep([tuple(V(p)) for p in points], 2 * r * S, max(bend, 1.2 * r) * S)


def moved(solid, about, axis, degrees):
    """The solid turned about the line through `about` along `axis` (both in the Y-up frame)."""
    return solid.rotate(bd.Axis(V(about), V(axis).normalized()), degrees)


# ------------------------------------------------------------------------------------------- assembly ---
def _apart(a, b):
    return (a.max.X <= b.min.X or b.max.X <= a.min.X or a.max.Y <= b.min.Y or b.max.Y <= a.min.Y
            or a.max.Z <= b.min.Z or b.max.Z <= a.min.Z)


def assembly(spec, label):
    """Compound of the parts, grouped by sub-assembly, each fused and trimmed clear of the earlier ones."""
    done, groups = [], {}
    for group, name, finish, solids in spec:
        flat = [s for item in solids for s in (item if isinstance(item, list) else [item])]
        shape = flat[0].fuse(*flat[1:]).clean() if len(flat) > 1 else flat[0]
        if not shape.is_valid:
            shape = flat[0].fuse(*flat[1:]) if len(flat) > 1 else flat[0]
        mine = [f.bounding_box() for f in shape.faces()]
        whole = shape.bounding_box()
        # faces, not whole bodies: a long body's box (a boat's tube collar) covers everything inside its sweep
        near = [other for other, box_, faces in done
                if not _apart(whole, box_) and any(not _apart(whole, f) and any(not _apart(f, g) for g in mine) for f in faces)]
        if near:
            shape = shape.cut(*near)
        bodies = [s for s in shape.solids() if s.volume > 1.0]     # drop slivers left by the trim
        if not bodies:
            raise ValueError(f"{name}: nothing left after trimming it clear of the earlier parts")
        done += [(body, body.bounding_box(), [f.bounding_box() for f in body.faces()]) for body in bodies]
        part = bodies[0] if len(bodies) == 1 else bd.Compound(children=bodies)
        groups.setdefault(group, []).append(labelled(part, name, colour(finish), finish))
    return bd.Compound(children=[bd.Compound(children=parts, label=group) for group, parts in groups.items()], label=label)
