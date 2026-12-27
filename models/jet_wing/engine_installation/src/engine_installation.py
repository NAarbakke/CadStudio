# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""What holds the four engines under the jet wing: pylons, cradles, straps, shrouds, heat shields, hoses and cables. Wing frame, mm.

Seen in photographs of the 2015 wing: two upright aluminium plates per pair with feet on the lower skin, a diagonal brace, aluminium blocks
between the engines, a steel strap with a latch round each case, one black shroud round both engines with two screws in its waist, bare
sheet with aluminium tape on the lower skin behind the engines, amber and white hoses. The sizes are read from those pictures by eye except
for the heat shields' outline, which was measured; Rossy states Kevlar round the engines and aluminium pylons.
"""
import sys
from math import hypot, sqrt
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "jet_wing")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import jet_wing_frame  # noqa: F401  (first: it puts every component's folder on the path)

import build123d as bd
import wing_shape as w
from cad import glb, step, stl
from engine_places import ENGINES, HALF_GAP, PAIR, X0, Z0, point
from jet_wing_frame import button_head, component, sided
from lib.shapes import lathe, sweep
from p400_frame import CLAMP
from wing_ports import PORTS, PYLON_BOLTS

SHROUD = (190.0, 345.0)                         # ends of the shroud, in the engine's own stations
WAIST, R_OUT, T = 70.0, 87.0, 5.0               # half height of the shroud's waist, radius round each engine, wall
TOP = 70.6                                      # top of the upper block above the engine axes
PLATE_Y, PLATE_T = 46.0, 3.0                    # pylon plates: inner face from the pair's centre, thickness
FOOT = (-380.0, -310.0)                         # feet on the wing


def local(shape):
    """From the pair's own frame (engine stations, y from the pair's centre, z from the axes) to the wing."""
    return bd.Pos(X0, PAIR, Z0) * shape


def cylinder(y, r, x0, x1):
    return bd.Pos((x0 + x1) / 2, y, 0) * bd.Cylinder(r, x1 - x0, rotation=(0, 90, 0))


def block(up):
    """Block between the two engines that seats on both straps; its tail carries the shroud. The upper one is relieved for the igniter of the
    engine beside it, on both sides, so that the same block fits the right and the left pair."""
    s = 1 if up else -1

    def box(x0, x1, top):
        return bd.Pos((x0 + x1) / 2, 0, s * (30 + top) / 2) * bd.Box(x1 - x0, 52, top - 30)
    x0, x1 = CLAMP[0] + 0.1, CLAMP[1] - 0.1
    body = box(128.0, 188.0, TOP) + box(188.0, 228.0, WAIST - T - 0.05)
    body = body - [cylinder(y, 75.4, 100, 240) for y in (-HALF_GAP, HALF_GAP)]
    body = body + (box(x0, x1, TOP) - [cylinder(y, 74.03, 100, 240) for y in (-HALF_GAP, HALF_GAP)])
    for x in (200.0, 216.0):
        body = body - bd.Pos(x, 0, s * 65) * bd.Cylinder(2.55, 20)
    if up:
        for side in (-1, 1):
            relief = bd.Pos(133.8, 0, 0) * bd.Pos(0, side * HALF_GAP, 0) * bd.Rot(90 + side * 55, 0, 0) * bd.Pos(0, 87.5, 0) * bd.Box(43.6, 31.0, 18.0)
            body = body - relief
        body = body - [bd.Pos(x, y, 66) * bd.Cylinder(2.55, 16) for x in (138.0, 172.0) for y in (-15.0, 15.0)]
    return local(w.one(body, "engine block"))


def strap(y):
    """Steel band in the case's groove, with the flat latch that closes it below."""
    x0, x1 = CLAMP[0] + 0.1, CLAMP[1] - 0.1
    band = lathe([(x0, 73.02), (x1, 73.02), (x1, 74.0), (x0, 74.0)], 0.0)
    latch = bd.Rot(250, 0, 0) * (bd.Pos((x0 + x1) / 2, 76.3, 0) * bd.fillet(bd.Box(x1 - x0 - 2, 5.0, 13.0).edges().filter_by(bd.Axis.X), 1.0)
                                 + bd.Pos((x0 + x1) / 2, 79.0, -3.0) * bd.Cylinder(1.6, x1 - x0 - 2, rotation=(0, 90, 0)))
    return bd.Pos(0, y, 0) * (band + (latch - cylinder(0, 73.6, 100, 240)))


def straps():
    return [local(strap(y)) for y in (-HALF_GAP, HALF_GAP)]


def eight(r, waist, fillet):
    """Outline round both engines, drawn in together between them."""
    face = bd.Pos(-HALF_GAP, 0) * bd.Circle(r) + bd.Pos(HALF_GAP, 0) * bd.Circle(r) + bd.Rectangle(2 * HALF_GAP, 2 * waist)
    y = HALF_GAP - sqrt(r * r - waist * waist)
    corners = [v for v in face.vertices() if abs(abs(v.X) - y) < 0.1 and abs(abs(v.Y) - waist) < 0.1]
    if len(corners) != 4:
        raise ValueError(f"the shroud's outline has {len(corners)} waist corners")
    return bd.fillet(corners, fillet)


def shroud():
    ring = eight(R_OUT, WAIST, 16.0) - eight(R_OUT - T, WAIST - T, 21.0)
    body = bd.extrude(bd.Plane(origin=(SHROUD[0], 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * ring, amount=SHROUD[1] - SHROUD[0])
    for x in (200.0, 216.0):
        body = body - bd.Pos(x, 0, 0) * bd.Cylinder(2.55, 200)
    return local(w.one(body, "shroud"))


def shroud_screws():
    out = []
    for x in (200.0, 216.0):
        for turn in (0, 180):
            out.append(local(bd.Rot(turn, 0, 0) * (bd.Pos(x, 0, WAIST) * button_head(10.5, 3.4, 4.0) + bd.Pos(x, 0, WAIST - 5.9) * bd.Cylinder(2.5, 12.0))))
    return out


def pylon():
    """Two leaning side plates on a bottom plate, with a foot each on the wing's lower skin."""
    floor, z1 = Z0 + TOP, 60.0
    x0, x1 = X0 + 125.0, X0 + 185.0
    lean = [(x0, floor), (x1, floor), (x1, floor + 16.0), (FOOT[1], 5.0), (FOOT[1], z1), (FOOT[0], z1), (FOOT[0], 5.0)]
    hole = [(x0 + 16, floor + 16), (x1 - 15, floor + 16), (FOOT[1] - 24, 0.0), (FOOT[0] + 12, 0.0)]
    body = bd.Pos((x0 + x1) / 2, PAIR, floor + 2) * bd.Box(x1 - x0, 2 * (PLATE_Y + PLATE_T), 4.0)
    for s in (-1, 1):
        face = bd.Face(bd.Wire.make_polygon([(x, 0, z) for x, z in lean], close=True))
        plate = bd.extrude(face, amount=PLATE_T, dir=(0, 1, 0))
        window = bd.extrude(bd.Face(bd.Wire.make_polygon([(x, -5, z) for x, z in hole], close=True)), amount=20, dir=(0, 1, 0))
        plate = plate - bd.fillet(window.edges().filter_by(bd.Axis.Y), 6.0)
        plate = bd.Pos(0, PAIR + (PLATE_Y if s > 0 else -PLATE_Y - PLATE_T), 0) * plate
        a, b = sorted((PAIR + s * (PLATE_Y + PLATE_T - 0.5), PAIR + s * 71.0))
        foot = w.onto(w.prism([(FOOT[0], a), (FOOT[1], a), (FOOT[1], b), (FOOT[0], b)], -100, 80), -1, 3.0)
        body = body + (plate - w.outer()) + foot
    for x, y in PYLON_BOLTS:
        body = body - bd.Pos(x, y, 0) * bd.Cylinder(2.55, 120)
    for x in (138.0, 172.0):
        for y in (-15.0, 15.0):
            body = body - bd.Pos(X0 + x, PAIR + y, floor) * bd.Cylinder(2.55, 20)
    return w.one(body, "pylon")


def pylon_bolts():
    """Bolts through the feet with a nut inside the wing, and four into the block."""
    out = []
    for x, y in PYLON_BOLTS:
        z = w.z_at(x, y, -1)
        low, high = min(w.z_at(x + a, y + b, -1) for a in (-5, 5) for b in (-5, 5)) - 3.05, z + w.SKIN + 1.2
        out.append(bd.Pos(x, y, low) * bd.Rot(180, 0, 0) * button_head(9.5, 3.0, 3.5) + bd.Pos(x, y, (low + high + 6) / 2) * bd.Cylinder(2.5, high + 6 - low)
                   + bd.Pos(x, y, high) * bd.extrude(bd.RegularPolygon(4.0, 6, major_radius=False), amount=4.0))
    for x in (138.0, 172.0):
        for y in (-15.0, 15.0):
            out.append(bd.Pos(X0 + x, PAIR + y, Z0 + TOP + 4.0) * (button_head(9.5, 3.0, 3.5) + bd.Pos(0, 0, -5.4) * bd.Cylinder(2.5, 11.0)))
    return out


def brace():
    """Diagonal from the pylon's floor to the wing behind it."""
    y, z = PAIR + 33.9, Z0 + TOP + 4.0
    points = [(-419.0, z), (-399.0, z), (-399.0, z + 5.0), (-240.0, 4.0), (-240.0, 60.0), (-262.0, 60.0), (-262.0, 5.0), (-419.0, z + 9.0)]
    bar = bd.extrude(bd.Face(bd.Wire.make_polygon([(a, y - 3, b) for a, b in points], close=True)), amount=6, dir=(0, 1, 0)) - w.outer()
    foot = w.onto(w.prism([(-272.0, y - 13), (-232.0, y - 13), (-232.0, y + 13), (-272.0, y + 13)], -100, 80), -1, 3.0)
    return w.one(bar + foot + bd.Pos(-409, y, z + 1.5) * bd.Box(20, 24, 3), "brace")


SHIELD = [(-20.0, 315.0), (458.0, 235.0), (458.0, 806.0), (-20.0, 705.0)]
SHEET, TAPE = 0.8, 0.95


def shield():
    """The two panes seen between the tapes; under them the sheet is left out, the tape being drawn as thick as both."""
    return w.onto(w.prism(SHIELD, -80, 120) - frame(), -1, SHEET) - w.notch_tool()


def frame():
    """Upright body over the shield's four edges and its middle, 32 wide."""
    def strip(p, q, side):
        n = hypot(q[0] - p[0], q[1] - p[1])
        u, v = (q[0] - p[0]) / n, (q[1] - p[1]) / n
        return w.prism([p, q, (q[0] - side * v * 32, q[1] + side * u * 32), (p[0] - side * v * 32, p[1] + side * u * 32)], -80, 120)
    a, b, c, d = SHIELD
    return bd.Part() + strip(a, b, 1) + strip(b, c, 1) + strip(c, d, 1) + strip(d, a, 1) + w.prism([(-20, 486), (458, 486), (458, 518), (-20, 518)], -80, 120)


def tapes():
    return w.onto(frame() & w.prism(SHIELD, -80, 120), -1, TAPE) - w.notch_tool()


# --- hoses and cables: the engines are alike on both sides, so the left side's runs are drawn, not mirrored ------------------------------

TEE = (16.0, 14.0, 14.0)


def tee(name, side):
    _, x, y, _ = PORTS[name]
    return x, side * y, w.z_at(x, y, -1) - 16.0 - TEE[2] / 2


def tees(side):
    return [bd.Pos(*tee(n, side)) * bd.fillet(bd.Box(*TEE).edges().filter_by(bd.Axis.X), 2.0) for n in ("fuel_port_inner", "fuel_port_outer")]


def pairs(side):
    names = ("right_inner", "right_outer") if side > 0 else ("left_inner", "left_outer")
    return zip(("fuel_port_inner", "fuel_port_outer"), (ENGINES[n] for n in names))


def fuel_hoses(side):
    """Amber hoses from the tees, looping forward and down to the engines' large fittings."""
    out = []
    for port, y in pairs(side):
        (x, yt, zt), (fx, fy, fz) = tee(port, side), point(y, 43.2, 62.0, 22.0)
        out.append(sweep([(x - TEE[0] / 2, yt, zt), (fx - 6.0, yt, zt), (fx - 26.0, (fy + yt) / 2, (fz + zt) / 2 + 10), (fx - 26.0, fy, fz), (fx, fy, fz)], 6.0, 14.0))
    return out


def lubrication_hoses(side):
    """White hoses from the tees' sides to the small fittings."""
    out = []
    for port, y in pairs(side):
        (x, yt, zt), (fx, fy, fz) = tee(port, side), point(y, 46.5, 62.0, 56.7)
        s = 1 if fy > yt else -1
        yb = yt + s * (TEE[1] / 2)
        out.append(sweep([(x, yb, zt), (x, yb + s * 14, zt), (fx - 2.0, (yb + 3 * fy) / 4, zt - 26), (fx - 20.0, fy, (zt + fz) / 2 - 10), (fx - 20.0, fy, fz), (fx, fy, fz)], 3.4, 8.0))
    return out



def cables(side):
    """Two cables from the port, forward over the engines, down between the starters and back to the windows."""
    out = []
    _, x, y, _ = PORTS["cable_port"]
    top = w.z_at(x, y, -1) - 12.0
    for d, name in ((-4.0, "inner"), (4.0, "outer")):
        e = ENGINES[f"{'right' if side > 0 else 'left'}_{name}"]
        ax, ay, az = point(e, 99.6, 92.02, 163.6)
        yc = side * (y + d)
        out.append(sweep([(x, yc, top - 0.05), (x, yc, -30.0), (X0 + 44.0, yc, -34.0), (X0 + 44.0, yc, az - 14.0), (ax, (yc + ay) / 2, az - 16.0), point(e, 99.6, 106.0, 163.6), (ax, ay, az)], 6.5, 11.0))
    return out


def plugs(side):
    out = []
    for name, y in ENGINES.items():
        if name.startswith("right" if side > 0 else "left"):
            body = bd.Pos(99.6, 72.5, 0) * bd.Box(5.5, 6.2, 10.4) + bd.Pos(99.6, 83.8, 0) * bd.fillet(bd.Box(9.0, 16.4, 13.0).edges().filter_by(bd.Axis.Y), 1.5)
            out.append(bd.Pos(X0, y, Z0) * bd.Rot(110.0 + 163.6, 0, 0) * body)
    return out


SIDE = [("mount", "pylon", "machined_steel", [("part", "Pylon", pylon)]), ("mount", "pylon_bolts", "fastener", [("part", "Bolts", pylon_bolts)]),
        ("mount", "brace", "machined_steel", [("part", "Brace", brace)]), ("mount", "upper_block", "anodised_alu", [("part", "Block", block, True)]),
        ("mount", "lower_block", "anodised_alu", [("part", "Block", block, False)]), ("mount", "engine_straps", "polished_steel", [("part", "Straps", straps)]),
        ("shroud", "shroud", "carbon_black", [("part", "Shroud", shroud)]), ("shroud", "shroud_screws", "fastener", [("part", "Screws", shroud_screws)]),
        ("heat_shield", "heat_shield", "shield_steel", [("part", "Sheet", shield)]), ("heat_shield", "heat_shield_tape", "alu_tape", [("part", "Tape", tapes)])]
SPEC = []
for name, sign in (("right", 1), ("left", -1)):
    SPEC += [(f"{name}_{g}", label, f, ops) for g, label, f, ops in sided(SIDE, name)]
    SPEC += [(f"{name}_lines", f"{name}_{label}", f, [("part", "Lines", make, sign)]) for label, f, make in (
        ("fuel_tees", "brass", tees), ("fuel_hoses", "hose_amber", fuel_hoses), ("lubrication_hoses", "hose_white", lubrication_hoses),
        ("engine_cables_below", "satin_black", cables), ("engine_plugs", "nylon_black", plugs))]
REPEATS = {}


@glb("../GLB/engine_installation.glb", tolerance=0.2, angle=10)
@stl("../STL/engine_installation.stl")
@step("../STEP/engine_installation.step")
def engine_installation():
    return component("engine_installation", SPEC, REPEATS)


if __name__ == "__main__":
    engine_installation()
