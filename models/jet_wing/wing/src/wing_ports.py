"""Holes through the wing's skins that several components share: hose and cable ports and pylon bolts below, filler caps on top. Right
wing, mm."""
import build123d as bd
from wing_shape import z_at

# (side of the skin, x, y, radius of the hole)
PORTS = {
    "fuel_port_inner": (-1, -466.0, 372.0, 6.0),
    "fuel_port_outer": (-1, -424.0, 424.0, 6.0),
    "cable_port": (-1, -355.0, 502.0, 11.0),
    "vent_port": (-1, 140.0, 250.0, 3.3),                   # inboard of the heat shield, out of the exhaust
    "filler": (1, -90.0, 381.0, 26.0),
}
SEATED = ("filler", "cable_port")                # drilled square to the skin; the others are upright
PYLON_BOLTS = [(x, y) for y in (442.0, 562.0) for x in (-365.0, -325.0)]      # through the pylons' feet


def seat(name):
    """Placement on the skin at a port, z along the surface's outward normal."""
    side, x, y, _ = PORTS[name]
    dx, dy = (z_at(x + 1, y, side) - z_at(x - 1, y, side)) / 2, (z_at(x, y + 1, side) - z_at(x, y - 1, side)) / 2
    return bd.Plane(origin=(x, y, z_at(x, y, side)), z_dir=(-dx * side, -dy * side, side)).location


def port_tools(side):
    holes = [(x, y, r) for n, (s, x, y, r) in PORTS.items() if s == side and n not in SEATED] + [(x, y, 2.55) for x, y in PYLON_BOLTS if side == -1]
    tools = [bd.Pos(x, y, z_at(x, y, side)) * bd.Cylinder(r, 40) for x, y, r in holes]
    return tools + [seat(n) * bd.Cylinder(PORTS[n][3], 40) for n in SEATED if PORTS[n][0] == side]
