"""Recipe helpers for missile cutaway models: thin shells, solid-rocket motors, simple solids.

Illustration level: parts sit where the sources put them with plausible proportions. Grains are
plain cylindrical-bore cartridges and payloads are placeholder volumes; nothing here is
performance or design data. All helpers return (x, r) profiles or recipe ops (see shapes.py).
"""
from math import cos, pi, sin, sqrt

from lib.shapes import interp


def ogive(length, r_base, n=14):
    """Tangent-ogive (x, r) points from the tip (x=0) to the base (x=length)."""
    rho = (r_base ** 2 + length ** 2) / (2 * r_base)
    xs = [length * (i / n) ** 1.6 for i in range(n + 1)]  # denser near the tip
    return [(x, max(0.0, sqrt(rho ** 2 - (length - x) ** 2) + r_base - rho)) for x in xs]


def smooth(points, per_segment=5):
    """Monotone cubic (Fritsch-Carlson) through digitized (x, r) points: no overshoot, no facets."""
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    d = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(len(xs) - 1)]
    m = [0.0 if d[i - 1] * d[i] <= 0 else 2 / (1 / d[i - 1] + 1 / d[i]) for i in range(1, len(d))]
    m = [d[0]] + m + [d[-1]]
    out = []
    for i in range(len(d)):
        h = xs[i + 1] - xs[i]
        for k in range(per_segment):
            t = k / per_segment
            h00, h10, h01, h11 = 2 * t**3 - 3 * t**2 + 1, t**3 - 2 * t**2 + t, -2 * t**3 + 3 * t**2, t**3 - t**2
            out.append((xs[i] + t * h, h00 * ys[i] + h10 * h * m[i] + h01 * ys[i + 1] + h11 * h * m[i + 1]))
    return out + [points[-1]]


def shell(outer, t):
    """Closed profile of a wall of thickness t under an outer (x, r) curve (tip on the axis allowed)."""
    inner = [(x, r - t) for x, r in outer if r - t > 0]
    pts = outer + list(reversed(inner))
    if outer[0][1] == 0:  # solid tip: close back to it along the axis
        pts.append((inner[0][0], 0.0))
    return pts


def tube(x0, x1, r_out, t):
    return [(x0, r_out - t), (x1, r_out - t), (x1, r_out), (x0, r_out)]


def dome(xe, r, a, y_min, forward, n=7):
    """Ellipsoidal dome points from radius y_min up to the equator r (forward: bulges to -X)."""
    s = -1 if forward else 1
    ys = [y_min + (r - y_min) * sin(pi / 2 * i / n) for i in range(n + 1)]
    return [(xe + s * a * sqrt(max(0.0, 1 - (y / r) ** 2)), y) for y in ys]


def _from_radius(pts, y0):
    """Polyline (ordered by rising r) cut to start exactly at r = y0."""
    for (x0, r0), (x1, r1) in zip(pts, pts[1:]):
        if r0 <= y0 <= r1:
            return [(x0 + (x1 - x0) * (y0 - r0) / (r1 - r0), y0)] + [pt for pt in pts if pt[1] > y0]
    raise ValueError(f"radius {y0} outside {pts[0][1]}..{pts[-1][1]}")


def polar_flange(dome_pts, r0, r1, depth):
    """(x, r) profile of a flange ring seated on an aft dome's outer surface from radius r0 to r1.

    dome_pts are the dome() points the case is built from, so the seat follows the same chords and the
    ring touches the case without cutting into it; the flat aft face stands `depth` behind the seat at r0.
    A negative depth puts the flat face ahead of the seat: a closure ring on a forward dome.
    """
    by_r = [(r, x) for x, r in dome_pts]
    seat = [(interp(by_r, r0), r0)] + [p for p in dome_pts if r0 < p[1] < r1] + [(interp(by_r, r1), r1)]
    return seat + [(seat[0][0] + depth, r1), (seat[0][0] + depth, r0)]


def skin_screws(name, x, r, dia, n, angle=0):
    """Op for a row of n screw heads standing 0.2 x dia proud of a cylindrical skin of radius r at station x."""
    return ("pins", name, x, r, r + 0.2 * dia, dia, n, angle)


def bare_inside(skin, metal="tank_alloy"):
    """A finished skin is painted on the outside only: its faces that do not look away from the X axis get the finish `metal`."""
    from cad.build123d import paint
    from lib.materials import look
    inner = []
    for f in skin.faces():
        p = f.position_at(0.5, 0.5)
        n = f.normal_at(p)
        if n.Y * p.Y + n.Z * p.Z <= 0.5 * sqrt(p.Y ** 2 + p.Z ** 2):
            inner.append(f)
    paint(skin, inner, look(metal))


def sphere(xc, r, n=12):
    """Half-circle profile; the end points are exactly on the axis (sin(pi) is 1e-16, not 0)."""
    return [(xc - r * cos(pi * i / n), 0.0 if i in (0, n) else r * sin(pi * i / n)) for i in range(n + 1)]


def motor(name, *, xe0, xe1, r, t, a, port_fwd, port_aft, bore, throat, exit, skirts=None, t_nozzle=12):
    """Ops for one solid motor: case (+ skirts), grain, igniter, nozzle; returns {part: ops}.

    xe0/xe1 are the dome equator stations, a the dome depth, throat=(x, r), exit=(x, r).
    "fwd_dome" / "aft_dome" hold the case's outer dome points (for polar_flange), not ops.
    """
    fwd_o, aft_o = dome(xe0, r, a, port_fwd, True), dome(xe1, r, a, port_aft, False)
    fwd_i, aft_i = dome(xe0, r - t, a - t, port_fwd, True), dome(xe1, r - t, a - t, port_aft, False)
    case = fwd_o + list(reversed(aft_o)) + aft_i + list(reversed(fwd_i))
    ops = {"case": [("revolve", f"{name}Case", case)], "fwd_dome": fwd_o, "aft_dome": aft_o}
    for i, (x0, x1) in enumerate(skirts or []):
        ops["case"].append(("revolve", f"{name}Skirt{i + 1}", tube(x0, x1, r, t)))
    # the grain follows the case's inner dome points exactly (same chords), cut off at the bore radius
    g_fwd, g_aft = _from_radius(fwd_i, bore), _from_radius(aft_i, bore)
    ops["grain"] = [("revolve", f"{name}Grain", g_fwd + list(reversed(g_aft)))]
    x_port_o, x_port_i = fwd_o[0][0], fwd_i[0][0]
    ops["igniter"] = [("revolve", f"{name}Igniter", [(x_port_o - 30, 0), (x_port_i + 220, 0),
                                                        (x_port_i + 220, port_fwd * 0.7), (x_port_i, port_fwd * 0.7),
                                                        (x_port_i, port_fwd), (x_port_o - 30, port_fwd)])]
    x_att = aft_i[0][0]
    (xt, rt), (xx, rx) = throat, exit
    ops["nozzle"] = [("revolve", f"{name}Nozzle", [
        (x_att, port_aft), (xt, rt + t_nozzle), (xx, rx + t_nozzle), (xx, rx), (xt, rt), (x_att, port_aft - t_nozzle)])]
    return ops
