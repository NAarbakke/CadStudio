"""Shapes that both launch bands of the Iskander have in common. The bands hold the missile on the launcher and drop off when it leaves. Units mm."""
import build123d as bd

from iskander_frame import R


def piece(points, a0, a1):
    """A closed (x, r) outline turned about X from angle a0 to a1."""
    face = bd.Face(bd.Wire.make_polygon([(x, r, 0) for x, r in points], close=True))
    return bd.Rot(a0, 0, 0) * bd.revolve(face, bd.Axis.X, a1 - a0)


def channel(x0, x1, front, back, web=472.0, lip=7.0):
    """Outline of the band's U-section: lips at both edges, `front` and `back` are their radii."""
    return [(x0, R), (x0, front), (x0 + lip, front), (x0 + lip, web), (x1 - lip, web), (x1 - lip, back), (x1, back), (x1, R)]


def ribs(x0, x1, angles, web=472.0, top=496.0, lip=7.0, t=7.0):
    """Ribs across the U-section."""
    rib = bd.Pos((x0 + x1) / 2, (web + top) / 2, 0) * bd.Box(x1 - x0 - 2 * lip, top - web, t)
    return [bd.Rot(a, 0, 0) * rib for a in angles]


def seated(shape):
    """The shape without what lies inside the body."""
    box = shape.bounding_box()
    return shape - bd.Pos(box.center().X, 0, 0) * bd.Cylinder(R, box.size.X + 20, rotation=(0, 90, 0))


def bolt(x, r, z, dia, h, flats=None):
    """Bolt head standing on a flat top at radius r of +Y, z to the side."""
    if flats:
        return bd.extrude(bd.Plane(origin=(x, r, z), z_dir=(0, 1, 0)) * bd.RegularPolygon(flats / 2, 6, major_radius=False), amount=h)
    return bd.Pos(x, r + h / 2, z) * bd.Cylinder(dia / 2, h, rotation=(90, 0, 0))


def fill(x0, x1, ranges, web=472.0, top=500.0, lip=7.0):
    """Stretches where the U-section is closed."""
    return [piece([(x0 + lip, web), (x0 + lip, top), (x1 - lip, top), (x1 - lip, web)], a, b) for a, b in ranges]


def hinge(x0, x1, angles, pin=62.0, web=472.0):
    """Hinge block with its cross pin, standing in the U-section."""
    x = (x0 + x1) / 2
    one = bd.Pos(x, 494, 0) * bd.Box(x1 - x0 - 16, 52, 44) - bd.Pos(x, 0, 0) * bd.Cylinder(web, 90, rotation=(0, 90, 0))
    one = one + bd.Pos(x, 505, 0) * bd.Cylinder(9, pin)
    return [bd.Rot(a, 0, 0) * one for a in angles]
