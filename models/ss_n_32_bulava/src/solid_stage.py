"""What the three solid-propellant stages of the Bulava have in common: their sizes and the parts each component is made of. Units mm.

Stations of domes, openings, nozzle exits and stowed extension cones are read from the section of 19.12.2010 (profile/README.md), itself a
reconstruction. Display level, as in models/lib/rocket.py: wall thicknesses, throats, bolts and drives are assumed, and the propellant is a plain
cylinder with a round bore. Nothing here is performance or design data.
"""
from dataclasses import dataclass
from math import atan2, cos, radians, sin, sqrt, tan

import build123d as bd
from bulava_frame import (GAP, JOINT, OFF_RACEWAY, R, R_FRM, R_IN, R_SKIN, R_STR, RACEWAYS, ROWS, around, back, bars, bolts, clear_of, closed, fit,
                          frames, ring, rod, screws, sector, turned)

CASE, LINER = 14.0, 22.0                        # depths under R_IN: inside of the wound case, inside of its insulation


class Head:
    """Domed end of a motor case: a spherical crown and a rounded edge, tangent to each other and to the cylinder. sign -1 = forward."""

    def __init__(self, eq, sign, depth, edge):
        self.eq, self.sign, self.edge = eq, sign, edge
        self.crown = (depth ** 2 + (R_IN - edge) ** 2 - edge ** 2) / (2 * (depth - edge))
        self.centre = eq + sign * (depth - self.crown)
        self.turn = (abs(eq - self.centre) / (self.crown - edge), (R_IN - edge) / (self.crown - edge))   # direction to where they meet

    def x(self, r, t=0.0):
        """Station of the surface t inside the outside, at radius r."""
        if r <= self.turn[1] * (self.crown - t):
            return self.centre + self.sign * sqrt((self.crown - t) ** 2 - r * r)
        return self.eq + self.sign * sqrt((self.edge - t) ** 2 - (r - R_IN + self.edge) ** 2)

    def side(self, r, t=0.0):
        """Outline from radius r out to the cylinder."""
        meet, half = self.turn[1] * (self.crown - t), sqrt(0.5)
        u, v = self.turn
        n = sqrt(u ** 2 + (v + 1) ** 2)         # half way between the direction to the meeting point and straight out
        mid = (self.eq + self.sign * (self.edge - t) * u / n, R_IN - self.edge + (self.edge - t) * (v + 1) / n)
        rm = (r + meet) / 2
        a, b = (self.x(meet, t), meet), (self.eq, R_IN - t)
        return [("arc", (self.x(r, t), r), (self.x(rm, t), rm), a), ("arc", a, mid, b)]


@dataclass(frozen=True)
class Motor:
    no: int
    front: float                                # joint in front of the stage, and behind it
    aft: float
    head0: Head
    head1: Head
    hole0: float                                # radii of the openings in the domes
    hole1: float
    bore: float
    cavity: float                               # the bore widens round the sunk nozzle from here aft
    throat: tuple                               # (station, radius)
    exit: tuple
    stowed: tuple = ()                          # extension cone before it slides out: ((station, radius), (station, radius))

    @property
    def face0(self):                            # outer faces of the metal rings in the openings
        return self.head0.x(self.hole0) - 20

    @property
    def face1(self):
        return self.head1.x(self.hole1) + 30

    @property
    def wound(self):                            # ends of the hoop winding between the two skirts
        return self.head0.eq + 80, self.head1.eq - 80


S3 = Motor(3, 3306.0, 5070.0, Head(3710, -1, 340, 200), Head(4190, 1, 380, 220), 160, 480, 205, 4020, (4200, 115), (4900, 555), ((4600, 625), (5045, 850)))
S2 = Motor(2, 5070.0, 8307.0, Head(5390, -1, 370, 210), Head(6960, 1, 440, 240), 170, 430, 205, 6990, (7230, 150), (8140, 640), ((7640, 690), (8270, 868)))
S1 = Motor(1, 8307.0, 11195.0, Head(8690, -1, 330, 190), Head(11090, 1, 270, 160), 180, 500, 205, 10880, (11190, 215), (12025, 705))


def shell(m, t0, t1, r0=None, r1=None):
    """Closed outline of the case layer between two depths."""
    def side(t):
        a, b = m.head0.side(r0 or m.hole0, t), m.head1.side(r1 or m.hole1, t)
        return a + [("line", a[-1][-1], b[-1][-1])] + back(b)
    return closed(side(t0), side(t1))


# --- airframe --------------------------------------------------------------------------------------------------------

def airframe(m):
    w0, w1 = m.wound
    front, aft = m.head0.eq - 100, m.head1.eq + 110
    last = m.aft - 40
    spec = [
        ("forward_skirt", "forward_skirt", "case_black", [ring("Skin", m.front, w0, R_IN, R_SKIN, 1)]),
        ("forward_skirt", "forward_joint_frame", "machined_steel", [ring("Frame", m.front, m.front + 40, R_FRM, R_IN, 3)]),
        ("forward_skirt", "forward_stringers", "anodised_alu", [bars("Stringer", m.front + 40, front, R_STR, R_IN, 24)]),
        ("forward_skirt", "forward_joint_bolts", "fastener", bolts("Front", JOINT["r"], m.front + 40, 1)),
        ("aft_skirt", "aft_skirt", "case_black", [ring("Skin", w1, m.aft, R_IN, R_SKIN, 1)]),
        ("aft_skirt", "aft_joint_frame", "machined_steel", [ring("Frame", last, m.aft, R_FRM, R_IN, 3)]),
        ("aft_skirt", "aft_joint_bolts", "fastener", bolts("Aft", JOINT["r"], last, -1)),
    ]
    repeats = {"forward_stringers": (36, 0), "forward_joint_bolts": (JOINT["n"], JOINT["first"]), "aft_joint_bolts": (JOINT["n"], JOINT["first"])}
    if last - aft > 200:                        # the long skirts round the nozzles of the upper stages
        n = max(2, round((last - aft) / 330))
        xs = [aft + (last - aft) * i / n for i in range(1, n)]
        spec += [("aft_skirt", "aft_frames", "anodised_alu", frames("Frame", xs, 18, 940.0, R_STR)),
                 ("aft_skirt", "aft_stringers", "anodised_alu", [bars("Stringer", aft, last, R_STR, R_IN, 24)])]
        repeats["aft_stringers"] = (36, 0)
    return spec, repeats


# --- motor case, propellant, igniter ----------------------------------------------------------------------------------

def motor_case(m):
    w0, w1 = m.wound
    in0, in1 = m.head0.x(m.hole0, LINER), m.head1.x(m.hole1, LINER)
    return [
        ("case", "wound_case", "composite", [("contour", "Case", shell(m, 0, CASE))]),
        ("case", "hoop_winding", "case_black", [ring("Hoops", w0, w1, R_IN, R_SKIN, 0)]),
        ("case", "insulation", "hypalon_black", [("contour", "Insulation", shell(m, CASE, LINER))]),
        ("polar_rings", "forward_ring", "machined_steel", [ring("Ring", m.face0, in0 + 10, m.hole0 - 50, m.hole0, 3)]),
        ("polar_rings", "aft_ring", "machined_steel", [ring("Ring", in1 - 10, m.face1, m.hole1 - 60, m.hole1, 3)]),
    ]


def propellant_charge(m):
    wide = m.hole1 + 20
    far = m.head1.eq + 600
    return [("charge", "propellant", "propellant", [("contour", "Grain", grain(m)), ("cut", "Cavity", [(m.cavity, 0), (m.cavity + 60, wide), (far, wide), (far, 0)])]),
            ("charge", "bore_inhibitor", "tint_straw", [ring("Sleeve", m.head0.x(m.bore, LINER) + 70, m.head0.x(m.bore, LINER) + 100, m.bore - 6, m.bore, 0)])]


def grain(m):
    a, b = m.head0.side(m.bore, LINER), m.head1.side(m.bore, LINER)
    outer = a + [("line", a[-1][-1], b[-1][-1])] + back(b)
    return outer + [("line", outer[-1][-1], outer[0][1])]


def ignition_system(m):
    f, plug = m.face0, m.head0.x(m.hole0, LINER) + 10
    r, end = m.hole0 - 50, plug + 300
    spec = [
        ("closure", "closure", "tint_bronze", [turned("Closure", [(f - 22, 0), (f - 22, m.hole0 - 5), (f, m.hole0 - 5), (f, r), (plug, r), (plug, 0)], 2)]),
        ("closure", "closure_bolts", "fastener", bolts("Closure", m.hole0 - 24, f - 22, -1, 12)),
        ("igniter", "igniter_body", "brass", [("lathe", "Body", [(plug, 0), (plug, 82), (plug + 14, 82), (plug + 14, 64), (end - 30, 64), (end, 34), (end, 0)], 3),
                                              *[("cut_pins", f"Ports{i}", x, 40, 90, 16, 8, 22.5 * (i % 2)) for i, x in enumerate(range(int(plug) + 60, int(end) - 40, 45))]]),
        ("safe_and_arm", "arming_unit", "electronics", [("box", "Unit", (f - 22 - 20, 0, 0), (40, 118, 74)), ("box", "Lid", (f - 22 - 42, 0, 0), (4, 104, 60))]),
        ("safe_and_arm", "initiators", "dark_steel", [("axial_pins", "Squib", f - 22 - 16, 84, 22, 32, 1)]),
        ("safe_and_arm", "initiator_leads", "vinyl_black", [("sweep", "Lead", [(f - 54, 84, 0), (f - 70, 84, 0), (f - 70, 84, 46), (f - 40, 84, 46), (f - 40, 58, 32)], 7, 7)]),
    ]
    return fit(spec, {"initiator_leads": ["arming_unit", "initiators"]}), {"closure_bolts": (16, 11.25), "initiators": (2, 0), "initiator_leads": (2, 0)}


# --- nozzle ----------------------------------------------------------------------------------------------------------

LIP = 1.0                                       # the entrance reaches this many throat radii forward of the throat
WALL = (0.0, 14.0, 26.0)                        # flow surface, back of the carbon liner, back of the composite shell


def flow(m):
    """(x, r) points of the flow surface: entrance, throat arc and one plain curve to the exit, chosen for its looks."""
    (xt, rt), (xe, re) = m.throat, m.exit
    rho, a0 = 0.5 * rt, radians(33)
    k1 = tan(atan2(re - rt, xe - xt) - radians(10))   # slope at the exit
    for _ in range(20):                         # the curve leaves the throat arc along its tangent
        x0, r0 = xt + rho * sin(a0), rt + rho * (1 - cos(a0))
        x1 = x0 + 0.4 * (xe - x0)
        r1 = re - k1 * (xe - x1)
        a0 = atan2(r1 - r0, x1 - x0)
    pts = [(xt - LIP * rt * (1 - i / 8), rt + 0.5 * rt * (1 - i / 8) ** 2) for i in range(8)] + [(xt, rt)]
    pts += [(xt + rho * sin(a0 * i / 3), rt + rho * (1 - cos(a0 * i / 3))) for i in (1, 2, 3)]
    return pts + [((1 - s) ** 2 * x0 + 2 * s * (1 - s) * x1 + s * s * xe, (1 - s) ** 2 * r0 + 2 * s * (1 - s) * r1 + s * s * re) for s in (i / 9 for i in range(1, 10))]


def flow_r(m, x):
    pts = flow(m)
    for (x0, r0), (x1, r1) in zip(pts, pts[1:]):
        if x0 <= x <= x1:
            return r0 + (r1 - r0) * (x - x0) / (x1 - x0)
    raise ValueError(x)


def curve(m, t):
    return bd.Edge.make_spline([bd.Vector(x, r + t, 0) for x, r in flow(m)])


def liner(m, t0, t1):
    """Wall between two distances outside the flow surface, the whole length of the nozzle; t0 None fills it to the axis."""
    a, b = flow(m)[0], flow(m)[-1]
    top = curve(m, t1)
    if t0 is None:
        rest = [bd.Edge.make_line((b[0], b[1] + t1, 0), (b[0], 0, 0)), bd.Edge.make_line((b[0], 0, 0), (a[0], 0, 0)), bd.Edge.make_line((a[0], 0, 0), (a[0], a[1] + t1, 0))]
    else:
        rest = [bd.Edge.make_line((b[0], b[1] + t1, 0), (b[0], b[1] + t0, 0)), curve(m, t0), bd.Edge.make_line((a[0], a[1] + t0, 0), (a[0], a[1] + t1, 0))]
    return bd.revolve(bd.Face(bd.Wire([top, *rest])), bd.Axis.X)


def body(m):
    """Everything inside the back of the nozzle's shell: what stands round the nozzle is cut to it."""
    return liner(m, None, WALL[2])


def cone(points, t0, t1):
    (x0, r0), (x1, r1) = points
    return [(x0, r0 + t0), (x1, r1 + t0), (x1, r1 + t1), (x0, r0 + t1)]


def nozzle(m, drives):
    """Parts of a swivelling nozzle sunk into the motor; `drives` = angles of the steering drives."""
    (xt, rt), (xe, re) = m.throat, m.exit
    f, h = m.face1, m.hole1
    split = (xt - 0.55 * rt, xt + 0.45 * rt)    # ends of the throat insert
    seat = flow_r(m, f + 24) + WALL[2] + 26     # inside of the fixed ring; the flexible joint fills the space to the nozzle
    xs = f + 24 + 0.55 * (xe - f - 24)          # ring that the steering drives push
    rs = flow_r(m, xs) + WALL[2] + 40
    foot, push = (f + 24, h - 42), (xs, rs + 16)
    n = 7
    slices = [ring(f"Slice{i}", f - 30 + 54 / n * i, f - 30 + 54 / n * (i + 1), seat - 90, seat, 0) for i in range(n)]
    clear = ("cut_part", "Nozzle", body, m)
    out = 2000
    spec = [
        ("flow_path", "entrance_ring", "composite", [("part", "Liner", liner, m, 0.0, WALL[1]), ("cut", "Aft", [(split[0], 0), (xe + 10, 0), (xe + 10, out), (split[0], out)])]),
        ("flow_path", "throat_insert", "graphite", [("part", "Liner", liner, m, 0.0, WALL[1]), ("cut", "Aft", [(split[1], 0), (xe + 10, 0), (xe + 10, out), (split[1], out)]),
                                                    ("cut", "Forward", [(xt - 2 * rt, 0), (split[0], 0), (split[0], out), (xt - 2 * rt, out)])]),
        ("flow_path", "exit_cone_liner", "case_black", [("part", "Liner", liner, m, 0.0, WALL[1]), ("cut", "Forward", [(xt - 2 * rt, 0), (split[1], 0), (split[1], out), (xt - 2 * rt, out)])]),
        ("flow_path", "nozzle_shell", "nozzle_alloy", [("part", "Shell", liner, m, WALL[1], WALL[2])]),
        ("flow_path", "exit_rim", "machined_steel", [ring("Rim", xe - 30, xe, re - 60, re + WALL[2] + 14, 1), clear]),
        ("flexible_joint", "fixed_ring", "cast_alloy", [turned("Ring", [(f - 30, seat), (f - 30, seat + 22), (f, seat + 22), (f, h - 6), (f + 24, h - 6), (f + 24, seat)], 2)]),
        ("flexible_joint", "fixed_ring_bolts", "fastener", bolts("Ring", h - 24, f + 24, 1, 14)),
        ("flexible_joint", "joint_rubber", "hypalon_black", slices[0::2] + [clear]),
        ("flexible_joint", "joint_shims", "machined_steel", slices[1::2] + [clear]),
        ("steering", "push_ring", "machined_steel", [ring("Ring", xs - 16, xs + 16, rs - 160, rs, 2), clear]),
        ("steering", "push_lugs", "machined_steel", [("box", "Lug", (xs, rs + 14, 0), (34, 44, 44)), ("cut", "Ring", [(xs - 60, 0), (xs - 60, rs), (xs + 60, rs), (xs + 60, 0)])]),
        ("steering", "drive_feet", "machined_steel", [("box", "Foot", (f + 24 + 17, h - 42, 0), (34, 56, 60))]),
        ("steering", "steering_drives", "cast_alloy", [rod("Drive", foot, push, [(6, 0), (6, 16), (44, 16), (44, 34), (-90, 34), (-90, 0)], 3)]),
        ("steering", "drive_rods", "polished_steel", [rod("Rod", foot, push, [(-90, 0), (-90, 15), (-6, 15), (-6, 0)], 2)]),
    ]
    cuts = {"drive_feet": ["steering_drives"], "push_lugs": ["drive_rods"]}
    repeats = {"fixed_ring_bolts": (32, 5.625), **dict.fromkeys(("push_lugs", "drive_feet", "steering_drives", "drive_rods"), drives)}
    if m.stowed:
        extra, more, places = extension(m)
        spec, cuts, repeats = spec + extra, {**cuts, **more}, {**repeats, **places}
    return fit(spec, cuts), repeats


def extension(m):
    """The cone that slides out behind the nozzle once the stage has parted from the one below, stowed round it, and what drives it."""
    (x0, r0), (x1, r1) = m.stowed
    slope = (r1 - r0) / (x1 - x0)
    def at(x, t=0.0):
        return r0 + slope * (x - x0) + t
    f, h, w = m.face1, m.hole1, 10.0
    end = x1 - 70
    foot, top = (f + 24, h - 42), (end, at(end) - 26)
    big, bx = 95.0 if m.no == 3 else 105.0, m.head1.x(860) + 125.0
    seat = (bx, 860.0)
    spec = [
        ("extension", "extension_cone", "graphite", [turned("Cone", cone(m.stowed, 0, w))]),
        ("extension", "extension_rings", "machined_steel", [turned(f"Ring{i}", [(x, at(x, w)), (x + 24, at(x + 24, w)), (x + 24, at(x + 24, w) + 14), (x, at(x + 24, w) + 14)]) for i, x in enumerate((x0 + 6, (x0 + x1) / 2, x1 - 30))]),
        ("extension", "guide_feet", "machined_steel", [("box", "Foot", (f + 24 + 15, h - 42, 0), (30, 52, 50))]),
        ("extension", "guide_rods", "polished_steel", [rod("Rod", foot, top, [(6, 0), (6, 13), (-6, 13), (-6, 0)], 2), rod("Screw", foot, top, [(40, 13), (40, 22), (-130, 22), (-130, 13)], 2)]),
        ("extension", "guide_lugs", "machined_steel", [("box", "Lug", (end, at(end) - 20, 0), (40, 90, 46)), ("cut", "Cone", [(x0, at(x0)), (x1 + 100, at(x1 + 100)), (x1 + 100, 2000), (x0, 2000)])]),
        ("gas_supply", "gas_bottles", "tint_bronze", [("part", "Bottle", bottle, seat, big)]),
        ("gas_supply", "bottle_straps", "dark_steel", [("part", "Strap", sector, bx - 14, bx + 14, 860, R_IN, 1.6)]),
        ("gas_supply", "bottle_valves", "brass", [("axial_pins", "Valve", bx + big + 14, 860, 26, 36, 1)]),
    ]
    cuts = {"guide_feet": ["guide_rods"], "guide_lugs": ["guide_rods"], "bottle_straps": ["gas_bottles"], "bottle_valves": ["gas_bottles"]}
    sixfold = (6, 30)
    return spec, cuts, {**dict.fromkeys(("guide_feet", "guide_rods", "guide_lugs"), sixfold), **dict.fromkeys(("gas_bottles", "bottle_straps", "bottle_valves"), [35.0, 145.0, 215.0, 325.0])}


def bottle(centre, r):
    return bd.Pos(*centre, 0) * bd.Rot(0, 0, 90) * bd.Sphere(r)


# --- outside ---------------------------------------------------------------------------------------------------------

def paint_fields(x0, x1):
    """Coat between two joints as [(label, finish, ends, angles)]: two fields of each colour in every row, half a turn apart."""
    out = []
    for i, (a, b) in enumerate(zip(ROWS, ROWS[1:])):
        lo, hi = max(a, x0 + GAP), min(b, x1 - GAP)
        if lo < hi:
            for colour, finish, first in (("dark", "case_black", 90 * (i % 2)), ("white", "gelcoat_white", 90 * ((i + 1) % 2))):
                out.append((f"coat_{colour}_{i + 1}", finish, (lo, hi), [first, first + 180]))
    return out


def external_equipment(x0, x1, rows, fields=None):
    """Coat, cable covers and screw rows of one section between its joints."""
    spec, repeats = [], {}
    for label, finish, (a, b), angles in paint_fields(x0, x1) if fields is None else fields:
        spec.append(("coat", label, finish, [("part", "Field", sector, a, b, R_SKIN, R, 45)]))
        repeats[label] = angles
    n, edge = max(2, round((x1 - x0 - 180) / 150)), radians(2.05)
    holes = [("pin_row", f"Row{s}", (x0 + 90, (R + 9.6) * cos(edge), s * (R + 9.6) * sin(edge)), ((x1 - x0 - 180) / n, 0, 0), n + 1, (0, 1, 0), 7, 3) for s in (1, -1)]
    spec += [("cable_covers", "raceway", "satin_black", [("part", "Base", sector, x0 + 50, x1 - 50, R, R + 9, 2.4), ("part", "Top", sector, x0 + 56, x1 - 56, R + 9, R + 19, 1.7)]),
             ("cable_covers", "raceway_ends", "dark_steel", [("part", f"End{i}", sector, a, a + 42, R, R + 24, 2.9) for i, a in enumerate((x0 + 8, x1 - 50))]),
             ("cable_covers", "raceway_screws", "fastener", holes)]
    repeats |= dict.fromkeys(("raceway", "raceway_ends", "raceway_screws"), list(RACEWAYS))
    for i, x in enumerate(rows, 1):
        spec.append(("skin_screws", f"screws_{i}", "fastener", [screws("Row", x)]))
        repeats[f"screws_{i}"] = clear_of(around(48, 3.75), OFF_RACEWAY)
    return spec, repeats
