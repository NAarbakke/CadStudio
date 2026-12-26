# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Dnepr-1 space launch vehicle: three stages and the space head module, inside and out. Units mm.

Axis = +X from the nose tip aft, 34,300 long and 3,000 in diameter. Body axes of the user's guide (Figure 4.3-1):
I = +Z, II = +Y, III = -Z, IV = -Y. `V(phi)` turns an angle seen in the guide's side view (0 = towards the viewer,
positive to the right with the nose up) into an angle about X; the viewer stands on -Y.

Sources (profile/README.md has the list, the measured stations and the departures):
  - Dnepr Space Launch System User's Guide, Issue 2 (November 2001). Stated there: length, diameter, the space head module
    (5250 long; fairing on a 2080 intermediate section of platforms A 1380 and B 700; adapter 550), the payload envelope,
    the numbers of pyro-devices (28 on the fairing seam, 8 at its base, 6 between the platforms), four single-chamber
    first-stage engines, one main and one four-chamber engine on the second stage. Figure 4.1-1 (cutaway, 31.2 mm/px) gives
    every other station; Figure 4.4.1-1 at 600 dpi (3.02 mm/px) gives the fairing and shield outlines.
  - missilery.info on the R-36M / R-36M UTTH: second-stage engine inside a toroidal fuel tank, shared bulkheads, first-stage
    lower bulkhead domed forward, cable and pipe runs under covers along the body.
  - RD-263 envelope 2150 x 1080 (Wikipedia). Launch photographs: colours, belts, slot covers, windows, conduits.

This is a display model. Engines are outside shapes with plausible plumbing, propellants are plain volumes filled to the
levels drawn in the guide, avionics are boxes, and the spacecraft is a made-up one that stays inside the payload envelope.
Assumed: wall thicknesses, stringer and frame sections, all engine plumbing, brackets and mounts, fasteners, hatch
outlines, how far things stand off the skin. The name on the fairing is set in plain Arial; the operator's lettering and
emblem are left out. The three support belts are shed just after the vehicle leaves the silo; hide `support_belts` for flight.
"""
from math import asin, atan2, cos, degrees, pi, radians, sin, sqrt

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # models/, for the shared lib/

import build123d as bd
from cad import glb, step, stl
from lib.materials import finishes, groups, recipes
from lib.rocket import skin_screws, smooth
from lib.shapes import assemble, contour, flange_bolts, interp, lathe

AXIS = (0, 0, 0), (1, 0, 0)
LENGTH, R = 34300.0, 1500.0
RI = 1488.0                                    # inside of the 12 mm skins
R_STR, R_FRM, R_FILL = 1462.0, 1430.0, 1425.0  # stringers reach in to R_STR, frames to R_FRM; propellant volume

# space head module (guide 4.4.1, 4.4.2)
CAP = (105.0, 230.0)                           # end of the round nose cap, tangent to the first cone
CONES = [CAP, (710.0, 748.0), (1210.0, 1072.0), (2140.0, 1406.0), (3170.0, R)]
CAP_R, R_TIP = 304.4, 70.0                     # radius of the cap; the copper tip piece
A0, B0, SHM = 3170.0, 4550.0, 5250.0           # platform A, platform B, end of the module
ADAPTER = SHM - 550.0
SHIELD = [(582, 0), (590, 110), (620, 230), (660, 330), (707, 421), (888, 607), (1070, 728), (1251, 837), (1432, 931), (1614, 1018),
          (1795, 1097), (1976, 1163), (2157, 1218), (2339, 1269), (2520, 1309), (2701, 1342), (2883, 1363), (3064, 1381), (A0 - 20, 1388)]

# stages (Figure 4.1-1)
S3_CYL, WAIST, R_WAIST = 6466.0, 6871.0, 1320.0   # third-stage skin: cylinder, then a cone in to the separation plane
S2 = (7190.0, 7416.0, 9566.0, 9816.0, 12293.0, 12480.0)      # joint | ring | barrel | ring | barrel | ring
IS_END = 13789.0                                             # interstage
S1 = (IS_END, 13991.0, 21392.0, 21532.0, 23588.0, 31783.0)   # ring | barrel | ring | barrel | black barrel
AFT_RING, STEP_END, SHROUD_END = 32053.0, 32350.0, 33190.0
R_STEP, R_SHROUD = 1396.0, 1345.0

OUTLINE = CONES + [(S3_CYL, R), (WAIST, R_WAIST), (S2[0], R), (AFT_RING, R)]
R_ENG, ENGINES = 870.0, (4, 0)                 # first-stage engine axes; every fourfold item sits on 0/90/180/270
WEDGE = (90.0, 180.0)                          # quarter left out of the cutaway's shells: the guide's cut side


def V(phi):
    return 180.0 - phi


# --- profiles and small shapes ---------------------------------------------------------------------------------------

def ring(name, x0, x1, r0, r1, c=2.0):
    return ("lathe", name, [(x0, r0), (x1, r0), (x1, r1), (x0, r1)], c, *AXIS, True)


def turned(name, points, c=0.0, origin=(0, 0, 0)):
    return ("lathe", name, points, c, origin, (1, 0, 0), True)


def polyline(points):
    return [("line", p, q) for p, q in zip(points, points[1:] + points[:1])]


class Dome:
    """Spherical bulkhead from its apex on the axis to its edge at radius r (the drawing's domes are close to spheres)."""

    def __init__(self, apex, edge, r=RI):
        s = edge - apex
        self.apex, self.sign, self.rho, self.r = apex, (1 if s > 0 else -1), (r * r + s * s) / (2 * abs(s)), r

    def x(self, r, dx=0.0):
        return self.apex + dx + self.sign * (self.rho - sqrt(self.rho ** 2 - r * r))

    def radius_at(self, x, dx=0.0):
        d = self.rho - abs(x - self.apex - dx)
        return sqrt(self.rho ** 2 - d * d)

    def arc(self, r0, r1, dx=0.0):
        rm = (r0 + r1) / 2
        return ("arc", (self.x(r0, dx), r0), (self.x(rm, dx), rm), (self.x(r1, dx), r1))

    def plate(self, name, t=10.0, r0=0.0):
        a, b = self.arc(r0, self.r), self.arc(self.r, r0, t)
        return ("contour", name, [a, ("line", a[3], b[1]), b, ("line", b[3], a[1])])


def bar(x0, x1, r0, r1, width):
    """Lengthwise bar whose top and bottom follow the skin: a narrow slice of a tube, centred on +Y."""
    a = degrees(width / r1)
    face = bd.Face(bd.Wire.make_polygon([(x0, r0, 0), (x1, r0, 0), (x1, r1, 0), (x0, r1, 0)], close=True))
    return bd.Rot(-a / 2, 0, 0) * bd.revolve(face, bd.Axis.X, a)


def bars(name, x0, x1, r0, r1, width):
    return ("part", name, bar, x0, x1, r0, r1, width)


def layer(x0, x1, h0, h1):
    """Closed profile of a layer h0..h1 above the vehicle's outline."""
    xs = [x0] + [x for x, _ in OUTLINE if x0 < x < x1] + [x1]
    return polyline([(x, interp(OUTLINE, x) + h0) for x in xs] + [(x, interp(OUTLINE, x) + h1) for x in reversed(xs)])


def oblong(x, dx, w, c=0.0):
    """Outline of a patch dx long and w wide with corners cut by c."""
    a, b = dx / 2, w / 2
    if c <= 0:
        return [(x - a, -b), (x + a, -b), (x + a, b), (x - a, b)]
    if c >= b:                                                     # round ends
        n = 8
        end = [(sin(pi * i / n) * b, -cos(pi * i / n) * b) for i in range(n + 1)]
        return [(x + a - b + u, s) for u, s in end] + [(x - a + b - u, -s) for u, s in end]
    return [(x - a + c, -b), (x + a - c, -b), (x + a, -b + c), (x + a, b - c), (x + a - c, b), (x - a + c, b), (x - a, b - c), (x - a, -b + c)]


def sheet(x0, x1, h0, h1, half):
    """The layer h0..h1 above the outline between x0 and x1, `half` degrees either side of +Y."""
    pts = [p for _, p, _ in layer(x0, x1, h0, h1)]
    face = bd.Face(bd.Wire.make_polygon([(x, r, 0) for x, r in pts], close=True))
    return bd.Rot(-half, 0, 0) * bd.revolve(face, bd.Axis.X, 2 * half)


def plate(x, dx, w, phis, h, h0, c):
    """A plate on the skin, dx long and w wide with its corners cut by c, at each view angle in phis."""
    x0, x1 = x - dx / 2, x + dx / 2
    r = min(interp(OUTLINE, x0), interp(OUTLINE, x1))
    if c:
        prism = bd.extrude(bd.Face(bd.Wire.make_polygon([(a, 0, b) for a, b in oblong(x, dx, w, c)], close=True)), amount=R + 200, dir=(0, 1, 0))
        seed = sheet(x0 - 5, x1 + 5, h0, h, degrees(asin(w / 2 / r)) + 2) & prism
    else:
        seed = sheet(x0, x1, h0, h, degrees(w / 2 / r))
    return [bd.Rot(V(phi), 0, 0) * seed for phi in phis]


def patch(name, x, dx, w, phi, n=1, h=3.0, h0=0.0, c=0.0):
    """Op for plates at view angle phi: n copies round the body, or one at each angle of a list."""
    return ("part", name, plate, x, dx, w, phi if isinstance(phi, list) else [phi + 360 / n * i for i in range(n)], h, h0, c)


def roundel(x, phi, r0, r1, h):
    ring_ = bd.Circle(r1) - bd.Circle(r0)
    prism = bd.extrude(bd.Plane(origin=(x, 0, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0)) * ring_, amount=R + 50)
    return bd.Rot(V(phi), 0, 0) * (sheet(x - r1 - 10, x + r1 + 10, 0, h, degrees(asin(r1 / R)) + 2) & prism)


def lettering(word, stations, phi, size, h=1.6):
    """The word down the body, one letter per station, standing up towards the nose."""
    out = []
    for letter, x in zip(word, stations):
        flat = bd.Text(letter, font_size=size, font="Arial", font_style=bd.FontStyle.BOLD, align=(bd.Align.CENTER, bd.Align.CENTER))
        prism = bd.extrude(bd.Plane(origin=(x, 0, 0), x_dir=(0, 0, -1), z_dir=(0, 1, 0)) * flat, amount=R + 50)
        out += list((sheet(x - size, x + size, 0, h, 20) & prism).solids())
    return [bd.Rot(V(phi), 0, 0) * s for s in out]


def sectors(gaps):
    """Sectors of the space round the skin, (view angle, half width in degrees, x from, x to): what the painted lines leave free."""
    out = []
    for phi, half, x0, x1 in gaps:
        face = bd.Face(bd.Wire.make_polygon([(x0, R - 20, 0), (x1, R - 20, 0), (x1, R + 20, 0), (x0, R + 20, 0)], close=True))
        out.append(bd.Rot(V(phi) - half, 0, 0) * bd.revolve(face, bd.Axis.X, 2 * half))
    return out


def clips():
    """Pairs of clips along the cable raceways; one pair per run is made and moved along it."""
    out = []
    for x0, x1, phi in RACEWAYS:
        xs = list(steps(x0 + 40, x1 - 40, 538))
        pair = plate(xs[0], 46, 34, [phi - 2, phi + 2], 10, 0, 0)
        out += [bd.Pos(x - xs[0], 0, 0) * c for x in xs for c in pair]
    return out


def half_round(x, r):
    """Outline of a half disc with its flat side aft, at station x."""
    return [(x - r * sin(pi * i / 14), -r * cos(pi * i / 14)) for i in range(15)]


def conduit(x0, x1, r, phi):
    """Half-round cover lying on the cylindrical skin."""
    tube = bd.Pos((x0 + x1) / 2, R, 0) * bd.Cylinder(r, x1 - x0, rotation=(0, 90, 0))
    return bd.Rot(V(phi), 0, 0) * (tube - bd.Pos((x0 + x1) / 2, 0, 0) * bd.Cylinder(R, x1 - x0 + 10, rotation=(0, 90, 0)))


def wedge():
    a0, a1 = WEDGE
    face = bd.Face(bd.Wire.make_polygon([(-50, 0, 0), (LENGTH + 50, 0, 0), (LENGTH + 50, 1800, 0), (-50, 1800, 0)], close=True))
    return bd.Rot(a0, 0, 0) * bd.revolve(face, bd.Axis.X, a1 - a0)


# --- space head module -----------------------------------------------------------------------------------------------

INNER = [(3170.0, 1470.0), (2146.0, 1375.0), (1222.0, 1040.0), (728.0, 717.0), (132.0, 207.0), (48.0, R_TIP)]


def fairing_half(side):
    """One of the two half-shells (side +1: axis II, -1: axis IV) with its frames and seam longerons; seam on axes I and III."""
    x_tip = CAP_R - sqrt(CAP_R ** 2 - R_TIP ** 2)
    rm = (R_TIP + CAP[1]) / 2
    shell = contour([("arc", (x_tip, R_TIP), (CAP_R - sqrt(CAP_R ** 2 - rm ** 2), rm), CAP)] + [("line", p, q) for p, q in zip(CONES, CONES[1:])]
                    + [("line", p, q) for p, q in zip([CONES[-1]] + INNER, INNER)] + [("line", INNER[-1], (x_tip, R_TIP))])
    table = sorted(INNER)
    for x, w, depth in ((740, 24, 45), (1235, 24, 50), (1680, 20, 40), (2160, 26, 55), (2650, 20, 40), (3140, 60, 26)):
        x0, x1 = x - w / 2, x + w / 2
        r0, r1 = interp(table, x0), interp(table, x1)
        shell = shell + lathe([(x0, min(r0, r1) - depth), (x1, min(r0, r1) - depth), (x1, r1 + 4), (x0, r0 + 4)], 0)
    shell = shell & bd.Pos(1600, side * 1002, 0) * bd.Box(3400, 2000, 3400)
    edge = [p for p in table if 200 < p[0] < 3100]
    pts = [(200, interp(table, 200))] + edge + [(3105, interp(table, 3105))]
    seam = contour(polyline([(x, r + 4) for x, r in pts] + [(x, r - 50) for x, r in reversed(pts)]))
    return shell + (seam & bd.Pos(1600, side * 9, 0) * bd.Box(3400, 14, 3400))


SEAM_X = [320, 480, 640, 830, 990, 1130, 1330, 1530, 1730, 1930, 2060, 2260, 2560, 2860]    # 14 a side make the guide's 28, clear of the joints between the cones


def seam_pyros():
    out, table = [], sorted(INNER)
    for x in SEAM_X:
        r0, r1 = interp(table, x - 45), interp(table, x + 45)
        tilt = degrees(atan2(r1 - r0, 90))
        for s in (1, -1):
            body = bd.Box(80, 60, 26) + bd.Cylinder(11, 84, rotation=(90, 0, 0))
            out.append(bd.Pos(x, 0, s * ((r0 + r1) / 2 - 50 - 13.35 / cos(radians(tilt)))) * bd.Rot(0, -s * tilt, 0) * body)
    return out


def shield():
    outer = smooth(SHIELD, 2)
    inner = [(x + 9, max(0.0, r - 9)) for x, r in outer if r > 60]
    inner = [(594.0, 0.0)] + [p for p in inner if p[1] > 60]
    return lathe(outer + [(A0 - 20, 1435), (A0, 1435), (A0, 1376)] + list(reversed(inner)), 0)


def spacecraft_cells():
    """Folded solar panels: two leaves on each of two sides, ten by six cells each."""
    out = []
    for s in (1, -1):
        for x0 in (2700, 3560):
            for i in range(10):
                for j in range(6):
                    out.append(bd.Pos(x0 + 40 + 76 * i + 33, s * 773, -475 + 190 * j) * bd.Box(66, 4, 178))
    return out


BUS = (2560.0, 4430.0, 670.0)                  # spacecraft body: x from, to, half width


# --- engines ---------------------------------------------------------------------------------------------------------

def bell(inner, t):
    pts = smooth(inner, 4)
    return pts + [(x, r + t) for x, r in reversed(pts)]


NOZZLE1 = [(33210, 250), (33350, 318), (33500, 372), (33700, 428), (33900, 470), (34100, 504), (LENGTH, 528)]
NOZZLE2 = [(11560, 80), (11680, 150), (11900, 262), (12200, 385), (12600, 510), (13000, 606), (13243, 650)]
E1 = (0, R_ENG, 0)                             # chamber axis of the engine at +Y
R_TPU = 585.0                                  # its turbopump axis, inboard


def first_stage_engine():
    """{label: (finish, ops)} for the engine at +Y; REPEATS stands the other three round the body."""
    pump = (0, R_TPU, 0)
    band = lambda name, x, w, d: turned(name, [(x - w / 2, interp(NOZZLE1, x) + 5), (x + w / 2, interp(NOZZLE1, x) + 5),
                                               (x + w / 2 - 4, interp(NOZZLE1, x) + 12 + d), (x - w / 2 + 4, interp(NOZZLE1, x) + 12 + d)], 0, E1)
    return {
        "s1_nozzle": ("nozzle_alloy", [
            turned("Bell", bell(NOZZLE1, 12.0), 0, E1),
            turned("JointFlange", [(33210, 256), (33232, 256), (33232, 322), (33210, 322)], 2, E1),
            band("CollarA", 33560, 34, 10), band("CollarB", 33840, 46, 16), band("CollarC", 34010, 26, 10)]),
        "s1_chamber": ("hot_alloy", [
            turned("Chamber", [(32500, 0), (32500, 95), (32560, 140), (32850, 140), (32950, 112), (33080, 166), (33188, 240), (33188, 322), (33210, 322),
                               (33210, 232), (33080, 140), (32960, 88), (32850, 118), (32620, 118), (32620, 0)], 0, E1),
            turned("HeadFlange", [(32600, 138), (32630, 138), (32630, 160), (32600, 160)], 2, E1),
            turned("CoolantRing", [(33120, 188), (33160, 214), (33160, 244), (33120, 244)], 4, E1),
            # lugs that take the actuator rods
            *[("pipe", f"Lug{'AB'[i]}", [(33140, R_ENG + 0.456 * 236, s * 0.89 * 236), (33140, R_ENG + 0.456 * 301.6, s * 0.89 * 301.6)], 40) for i, s in enumerate((1, -1))]]),
        "s1_joint_bolts": ("fastener", flange_bolts("NozzleJoint", E1, (1, 0, 0), 306, 10, 36, [(33188, -1), (33232, 1)])),
        "s1_turbopump": ("cast_alloy", [
            turned("OxidizerPump", [(32490, 0), (32490, 114), (32520, 114), (32540, 100), (32560, 115), (32640, 115), (32650, 75), (32700, 75),
                                    (32700, 112), (32800, 112), (32812, 70), (32826, 70), (32826, 96), (32880, 96), (32890, 40), (32905, 40), (32905, 0)], 3, pump),
            ("lathe", "GasGenerator", [(32690, 0), (32690, 50), (32710, 66), (32850, 66), (32880, 40), (32880, 0)], 4, (0, R_TPU, -205), (1, 0, 0), True),
            ("box", "GasLink", (32760, R_TPU, -120), (60, 60, 70)),
            ("hex_circle", "PumpBolts", (32534, R_TPU, 0), (1, 0, 0), 107, 12, 12, 20)]),
        "s1_gas_duct": ("tint_bronze", [
            ("sweep", "GasDuct", [(32750, R_TPU, 112), (32750, R_TPU, 285), (32370, R_ENG, 285), (32370, R_ENG, 0), (32500, R_ENG, 0)], 94, 120)]),
        "s1_gimbal": ("machined_steel", [
            turned("GimbalRing", [(32925, 195), (32985, 195), (32985, 232), (32925, 232)], 3, E1),
            ("box", "TrunnionA", (32955, R_ENG, 160.9), (36, 36, 78.2)), ("box", "TrunnionB", (32955, R_ENG, -160.9), (36, 36, 78.2)),   # reach the chamber
            ("box", "OuterArm", (32955, 1210, 0), (50, 224, 64)), ("box", "ArmFoot", (32955, 1321, 0), (140, 40, 150)),
            ("cut", "Shroud", [(32800, R_SHROUD - 10), (33099, R_SHROUD - 10), (33099, 1500), (32800, 1500)])]),
        "s1_actuators": ("dark_steel", [
            ("pipe", "BodyA", [(32520, 1160, 330), (32860, 1085, 305)], 70), ("pipe", "RodA", [(32840, 1089, 306), (33164, 1017.5, 282)], 34),
            ("pipe", "BodyB", [(32520, 1160, -330), (32860, 1085, -305)], 70), ("pipe", "RodB", [(32840, 1089, -306), (33164, 1017.5, -282)], 34)]),
        "s1_coolant_line": ("machined_steel", [
            ("sweep", "CoolantLine", [(32856, R_TPU, 97), (32856, R_TPU, 175), (33000, R_TPU, 175), (33050, 737, 175), (33120, 737, 175)], 40, 55)]),
    }


def second_stage_engine():
    axis0 = (0, 0, 0)
    return [
        ("s2_main_engine", "s2_nozzle", "nozzle_alloy", [
            turned("Bell", bell(NOZZLE2, 10.0)),
            ring("ExitBand", 13205, 13235, 645, 672), ring("MidBand", 12380, 12420, 445, 478), ring("TopBand", 11870, 11900, 262, 292)]),
        ("s2_main_engine", "s2_chamber", "hot_alloy", [
            turned("Chamber", [(11080, 0), (11080, 110), (11140, 175), (11420, 175), (11530, 108), (11560, 108), (11560, 80), (11520, 80), (11400, 150),
                               (11200, 150), (11200, 0)]),
            ring("HeadFlange", 11180, 11210, 170, 205)]),
        ("s2_main_engine", "s2_turbopump", "cast_alloy", [
            turned("Pump", [(10700, 0), (10700, 80), (10740, 120), (10850, 120), (10870, 80), (10910, 80), (10910, 115), (11010, 115), (11030, 60), (11060, 60), (11060, 0)],
                   3, (0, 340, 0)),
            ("lathe", "GasGenerator", [(10760, 0), (10760, 60), (10960, 60), (10990, 35), (10990, 0)], 4, (0, 340, -200), (1, 0, 0), True),
            ("box", "GasLink", (10890, 340, -115), (60, 60, 80))]),
        ("s2_main_engine", "s2_gas_duct", "tint_bronze", [
            ("sweep", "GasDuct", [(10960, 225, 0), (10960, 0, 0), (11080, 0, 0)], 92, 60)]),
        ("s2_main_engine", "s2_feed_line", "polished_steel", [   # from the oxidizer bulkhead down to the pump
            ("sweep", "FeedLine", [(10201, 340, 0), (10460, 340, 0), (10700, 340, 0)], 150, 200)]),
        ("s2_main_engine", "s2_mount", "machined_steel", [       # assumed: four legs from the head flange to the tank's inner wall
            ring("MountRing", 11210, 11240, 176, 234)] + [
            ("pipe", f"Leg{k}", [(11225, 226 * cos(a), 226 * sin(a)), (10925, 520 * cos(a), 520 * sin(a))], 44) for k, a in enumerate(radians(45 + 90 * i) for i in range(4))]),
    ]


# --- tanks -----------------------------------------------------------------------------------------------------------

S2_FRONT, S2_COMMON = Dome(7165, 7668), Dome(10200, 9830)
S1_FRONT, S1_COMMON = Dome(13264, 13907), Dome(24180, 23860)
S2_LEVEL, S1_LEVEL = 7416.0, 13546.0           # flat tops of the oxidizer as drawn
S1_AFT = smooth([(31521, 135), (31560, 250), (31680, 430), (31780, 560), (31822, 707), (31943, 983), (32130, 1219), (32318, 1384)], 3)
AFT_PLATE = S1_AFT + [(x + 10, r) for x, r in reversed(S1_AFT)]
R_TUNNEL = 130.0                               # oxidizer line through the first-stage fuel tank


def oxidizer(front, common, level):
    r = front.radius_at(level, 13)
    aft = common.arc(R_FILL, 0, -4)
    side = front.arc(r, R_FILL, 13)
    return [("line", (level, 0), (level, r)), ("arc", (level, r), side[2], side[3]), ("line", side[3], aft[1]), aft, ("line", aft[3], (level, 0))]


def s1_fuel():
    top = S1_COMMON.arc(R_TUNNEL + 20, R_FILL, 14)
    aft = [(x - 5, r) for x, r in S1_AFT if R_TUNNEL + 20 < r < 1365]
    pts = [top[3], (32036, R_FILL), (32036, 1370), (interp([(r, x) for x, r in S1_AFT], 1370) - 5, 1370)] + list(reversed(aft))
    pts += [(interp([(r, x) for x, r in S1_AFT], R_TUNNEL + 20) - 5, R_TUNNEL + 20), top[1]]
    return [top] + [("line", p, q) for p, q in zip(pts, pts[1:])]


def s2_fuel():
    top = S2_COMMON.arc(528, R_FILL, 14)
    pts = [top[3], (12305, R_FILL), (12488, 1188), (12498, 1076), (10832, 528), top[1]]
    return [top] + [("line", p, q) for p, q in zip(pts, pts[1:])]


def frames(name, xs, w=22.0):
    return [ring(f"{name}{i + 1}", x - w / 2, x + w / 2, R_FRM, R_STR, 3) for i, x in enumerate(xs)]


def steps(x0, x1, pitch):
    n = int((x1 - x0) // pitch)
    start = (x0 + x1 - n * pitch) / 2
    return [start + pitch * i for i in range(n + 1)]


BELTS = {"front": (S2[0] + 8, S2[1] - 8), "middle": (S1[0] + 6, S1[1] - 6), "aft": (S1[5] + 35, AFT_RING - 25)}


def belts():
    """Support and sealing belts: 36 blocks each on a band, standing on the ring sections. Shed after the vehicle leaves the silo."""
    out = []
    for name, (x0, x1) in BELTS.items():
        block = polyline([(x0 + 6, 1530), (x1 - 6, 1530), (x1 - 6, 1568), (x1 - 18, 1580), (x0 + 18, 1580), (x0 + 6, 1568)])
        out += [("support_belts", f"belt_{name}_band", "dark_steel", [ring("Band", x0, x1, R, 1530)]),
                ("support_belts", f"belt_{name}_blocks", "gelcoat_white", [("tiles", "Blocks", block, oblong((x0 + x1) / 2, x1 - x0, 212), 36, 5)])]
    return out


# --- the parts -------------------------------------------------------------------------------------------------------

STRINGERS = [11.25 + 22.5 * i for i in range(16)]
SEAMS_FWD, SEAMS_AFT = [V(-30 + 60 * i) for i in range(6)], [V(-5 + 60 * i) for i in range(6)]
# view angles from the TanDEM-X launch photograph, where a slot cover (45 here) gives the zero
RACEWAYS = [(x0 + 60, x1 - 60, phi) for x0, x1, phi in ((S2[1], S2[2], -50), (S2[3], S2[4], -50), (S1[1], S1[2], 75), (S1[3], S1[4], 75), (S1[4], S1[5], 75))]
CONDUITS = [(S2[1] + 4, S1[0] - 9), (S1[1] + 9, S1[5] - 5)]   # between the belts


def spec():
    barrels = [("s2_forward_barrel", "second_stage", S2[1], S2[2], "tank_silver", SEAMS_FWD), ("s2_aft_barrel", "second_stage", S2[3], S2[4], "tank_silver", SEAMS_FWD),
               ("s1_forward_barrel", "first_stage", S1[1], S1[2], "tank_silver", SEAMS_AFT), ("s1_middle_barrel", "first_stage", S1[3], S1[4], "tank_silver", SEAMS_AFT),
               ("s1_aft_barrel", "first_stage", S1[4], S1[5], "case_black", SEAMS_AFT)]
    skins = {label: (group, label, finish, [ring("Skin", x0, x1, RI, R)]) for label, group, x0, x1, finish, _ in barrels}
    bus0, bus1, half = BUS
    return [
        # -- space head module
        ("space_head_module", "nose_tip", "copper", [("contour", "NoseTip", [
            ("arc", (0, 0), (CAP_R - sqrt(CAP_R ** 2 - 35 ** 2), 35), (CAP_R - sqrt(CAP_R ** 2 - R_TIP ** 2), R_TIP)),
            ("line", (CAP_R - sqrt(CAP_R ** 2 - R_TIP ** 2), R_TIP), (48, R_TIP)), ("line", (48, R_TIP), (48, 0)), ("line", (48, 0), (0, 0))])]),
        ("space_head_module", "fairing_half_II", "launcher_green", [("part", "Half", fairing_half, 1)]),
        ("space_head_module", "fairing_half_IV", "launcher_green", [("part", "Half", fairing_half, -1)]),
        ("space_head_module", "fairing_seam_pyros", "brass", [("part", "SeamPyros", seam_pyros)]),
        ("space_head_module", "fairing_base_pyros", "brass", [("axial_pins", "BasePyros", A0 + 75, 1443, 38, 90, 8, 22.5)]),
        ("space_head_module", "fairing_spring_pushers", "machined_steel", [("axial_pins", "Pushers", A0 + 95, 1443, 44, 130, 4, 45),
                                                                           ("axial_pins", "PusherCaps", A0 + 165, 1443, 30, 24, 4, 45)]),
        ("space_head_module", "gas_dynamic_shield", "gelcoat_white", [("part", "Shield", shield)]),
        ("space_head_module", "platform_a", "launcher_green", [
            ring("SkinA", A0, B0, 1490, R), ring("FrontFrameA", A0, A0 + 30, 1340, 1492), ring("RearFrameA", B0 - 30, B0, 1400, 1492)]),
        ("space_head_module", "platform_a_stringers", "cast_alloy", [bars("StringerA", A0 + 31, B0 - 31, 1472, 1490, 16)]),
        ("space_head_module", "platform_a_hoops", "cast_alloy", [ring(f"HoopA{i}", x - 8, x + 8, 1452, 1472, 3) for i, x in enumerate((3480, 3780, 4080, 4330))]),
        ("space_head_module", "platform_a_fittings", "machined_steel", [   # guide section C-C: two 350-wide fittings reaching in to r 1250
            ("part", "Fittings", lambda: [bd.Rot(a, 0, 0) * bd.Pos(3422.5, 1346, 0) * bd.Box(445, 188, 340) for a in (80.5, 260.5)])]),
        ("space_head_module", "platform_pyros", "brass", [("axial_pins", "PyrosA", B0 - 65, 1430, 46, 70, 6, 30), ("axial_pins", "PyrosB", B0 + 65, 1430, 46, 70, 6, 30)]),
        ("space_head_module", "platform_b", "launcher_green", [
            ring("SkinB", B0, SHM, 1490, R), ring("FrontFrameB", B0, B0 + 30, 1400, 1492), ring("RearFrameB", SHM - 30, SHM, 1370, 1492)]),
        ("space_head_module", "platform_b_stringers", "cast_alloy", [bars("StringerB", B0 + 31, SHM - 31, 1472, 1490, 16)]),
        ("space_head_module", "adapter", "polished_alloy", [
            turned("AdapterCone", [(ADAPTER, 1040), (ADAPTER, 1054), (SHM - 45, 1450), (SHM - 45, 1436)]),
            ring("AdapterTopFlange", ADAPTER, ADAPTER + 18, 975, 1056), ring("AdapterFoot", SHM - 48, SHM - 30, 1385, 1465)]),
        ("space_head_module", "adapter_bolts", "fastener", flange_bolts("AdapterTop", *AXIS, 1000, 12, 36, [(ADAPTER + 18, 1)])),
        ("space_head_module", "protective_membrane", "foil_gold", [("lathe", "Membrane", [(ADAPTER + 6, 0), (ADAPTER + 10, 0), (ADAPTER + 10, 975), (ADAPTER + 6, 975)], 0)]),
        ("space_head_module", "instrument_deck", "cast_alloy", [ring("Deck", SHM - 66, SHM - 54, 180, 1340)]),
        ("space_head_module", "instrument_units", "electronics", [
            ("ring", "OuterUnits", SHM - 191, 860, 1130, 250, 260, 12, 0, 15), ("ring", "InnerUnits", SHM - 216, 420, 700, 300, 220, 6, 0, 0)]),
        ("space_head_module", "instrument_harness", "vinyl_black", [("torus", "Harness", SHM - 80, 770, 14), ("torus", "HarnessOuter", SHM - 80, 1220, 14)]),

        # -- spacecraft (made up; inside the payload envelope)
        ("spacecraft", "sc_adapter_ring", "machined_steel", [
            turned("ScRing", [(bus1, 440), (bus1, 470), (ADAPTER, 1030), (ADAPTER, 985)])]),
        ("spacecraft", "sc_bus", "foil_gold", [("box", "Bus", ((bus0 + bus1) / 2, 0, 0), (bus1 - bus0, 2 * half, 2 * half))]),
        ("spacecraft", "sc_radiators", "gelcoat_white", [("box", f"Radiator{i}", (x, 0, s * (half + 6)), (620, 900, 12)) for i, (x, s) in
                                                         enumerate(((2960, 1), (2960, -1), (3900, 1), (3900, -1)))]),
        ("spacecraft", "sc_panels", "conduit_tan", [("box", f"Panel{i}", (x, s * 756, 0), (840, 30, 1180)) for i, (x, s) in
                                                    enumerate(((3120, 1), (3120, -1), (3980, 1), (3980, -1)))]
         + [("box", f"Hinge{i}", (x, s * 705.5, z), (60, 71, 60)) for i, (x, s, z) in enumerate((x, s, z) for x in (3120, 3980) for s in (1, -1) for z in (-400, 400))]),
        ("spacecraft", "sc_solar_cells", "solar_cell", [("part", "Cells", spacecraft_cells)]),
        ("spacecraft", "sc_instrument", "anodised_alu", [
            turned("Telescope", [(2120, 200), (2120, 230), (2300, 230), (2300, 250), (bus0, 250), (bus0, 0), (2520, 0), (2520, 200)], 3),
            ("lathe", "StarTracker", [(2390, 40), (2390, 70), (bus0, 70), (bus0, 0), (2540, 0), (2540, 40)], 2, (0, 440, 440), (1, 0, 0), True)]),

        # -- third stage
        ("third_stage", "s3_skin", "launcher_green", [ring("Skin", SHM, S3_CYL, RI, R), ring("FrontFrame", SHM, SHM + 30, 1370, 1490), ring("KneeFrame", S3_CYL - 40, S3_CYL - 14, 1430, 1490)]),
        ("third_stage", "s3_cone", "paint_grey", [
            turned("Cone", [(S3_CYL, RI), (S3_CYL, R), (WAIST, R_WAIST), (WAIST, R_WAIST - 12)]), ring("WaistFrame", WAIST - 26, WAIST, 1250, R_WAIST - 10)]),
        ("third_stage", "s3_deck", "cast_alloy", [ring("Deck", 6370, 6382, 605, RI)]
         + [("cut_axial_pins", "LighteningHoles", 6376, 1080, 210, 60, 8, 22.5)]),
        ("third_stage", "s3_central_tank", "polished_alloy", [
            turned("CentralTank", [(5940, 0), (5940, 540), (5985, 605), (6382, 605)] + [(6382 + 563 * sin(pi / 2 * i / 9), 605 * cos(pi / 2 * i / 9)) for i in range(1, 9)] + [(6945, 0)]),
            ring("GirthBandA", 6090, 6120, 600, 616), ring("GirthBandB", 6270, 6300, 600, 616)]),
        ("third_stage", "s3_fuel_tanks", "fuel_yellow", [("lathe", "Sphere", [(5880 - 200 * cos(pi * i / 16), 200 * sin(pi * i / 16) if 0 < i < 16 else 0.0) for i in range(17)], 0, (0, 1046, 0)),
                                                         ("pins", "Strut", 5880, 1150, 1496, 80, 1), ("cut", "Skin", [(5800, RI), (5960, RI), (5960, 1600), (5800, 1600)])]),
        ("third_stage", "s3_gas_bottles", "dark_steel", [("lathe", "Bottle", [(5719 - 185 * cos(pi * i / 16), 185 * sin(pi * i / 16) if 0 < i < 16 else 0.0) for i in range(17)], 0, (0, 457, 0)),
                                                         ("axial_pins", "Stand", 5915, 457, 80, 50, 1)]),
        ("third_stage", "s3_chambers", "nozzle_alloy", [     # stowed, as in the guide's cutaway; in flight they swing out past the skin
            ("lathe", "Chamber", [(6503, 0), (6503, 34), (6520, 46), (6600, 46), (6640, 22), (6663, 40), (6740, 82), (6850, 114), (6960, 134), (7064, 145), (7064, 140),
                                  (6960, 129), (6850, 109), (6740, 77), (6663, 34), (6640, 15), (6600, 36), (6530, 36), (6530, 0)], 0, (0, 712, 0)),
            ("axial_pins", "SwingArm", 6445, 712, 48, 126, 1), ("box", "SwingPivot", (6420, 712, 0), (76, 90, 150))]),
        ("third_stage", "s3_instrument_boxes", "electronics", [("box", "Unit", (5560, 1360, 0), (380, 150, 300)), ("box", "Lid", (5560, 1279, 0), (340, 12, 260)),
                                                               ("pins", "Connector", 5480, 1240, 1275, 46, 1), ("pins", "ConnectorB", 5640, 1240, 1275, 46, 1),
                                                               ("box", "RailA", (5560, 1463, 110), (380, 64, 40)), ("box", "RailB", (5560, 1463, -110), (380, 64, 40)),
                                                               ("cut", "Skin", [(5300, RI), (5800, RI), (5800, 1600), (5300, 1600)])]),
        ("third_stage", "s3_pump_unit", "cast_alloy", [
            ("lathe", "Pump", [(6382, 0), (6382, 60), (6410, 90), (6500, 90), (6520, 55), (6560, 55), (6560, 80), (6620, 80), (6620, 0)], 3, (0, 1040 * cos(radians(45)), 1040 * sin(radians(45))), (1, 0, 0), True)]),
        ("third_stage", "s3_front_bolts", "fastener", flange_bolts("S3Front", *AXIS, 1403, 14, 48, [(SHM - 48, -1), (SHM + 30, 1)])),
        ("third_stage", "s3_brackets", "stripe_red", [   # half-round covers in line with the slot covers
            ("tiles", "Covers", polyline([(6200, R), (6460, R), (6460, R + 66), (6420, R + 70), (6240, R + 40)]), half_round(6455, 200), 4, 45)]),
        ("third_stage", "s3_cone_hatches", "launcher_green", [patch("Hatches", 6665, 190, 150, 25, 4, c=30), patch("HatchesB", 6665, 190, 150, 65, 4, c=30)]),

        # -- second stage
        ("second_stage", "s2_adapter_cone", "launcher_green", [
            turned("Cone", [(WAIST, R_WAIST - 12), (WAIST, R_WAIST), (S2[0], R), (S2[0], RI)]), ring("WaistFrame", WAIST, WAIST + 26, 1250, R_WAIST - 2)]),
        ("second_stage", "s2_waist_bolts", "fastener", flange_bolts("Waist", *AXIS, 1280, 14, 40, [(WAIST - 26, -1), (WAIST + 26, 1)])),
        ("second_stage", "s2_cone_hatches", "stripe_red", [patch("Hatches", 7030, 210, 150, 7, 6, h=8, c=75)]),
        ("second_stage", "s2_front_ring", "paint_grey", [ring("Ring", S2[0], S2[1], RI, R)]),
        ("second_stage", "s2_front_bulkhead", "polished_alloy", [S2_FRONT.plate("FrontBulkhead"), ("lathe", "Manhole", [(7130, 0), (7130, 200), (7142, 215), (7175, 215), (7175, 0)], 3)]),
        skins["s2_forward_barrel"],
        ("second_stage", "s2_middle_ring", "paint_grey", [ring("Ring", S2[2], S2[3], RI, R)]),
        skins["s2_aft_barrel"],
        ("second_stage", "s2_aft_ring", "paint_grey", [ring("Ring", S2[4], S2[5], RI, R)]),
        ("second_stage", "s2_oxidizer_stringers", "cast_alloy", [bars("Stringer", 7705, 9815, R_STR, RI, 14)]),
        ("second_stage", "s2_oxidizer_frames", "cast_alloy", frames("Frame", steps(7760, 9760, 480))),
        ("second_stage", "s2_common_bulkhead", "polished_alloy", [S2_COMMON.plate("CommonBulkhead"), ("axial_pins", "FeedBoss", 10196.5, 340, 190, 9, 1)]),
        ("second_stage", "s2_fuel_stringers", "cast_alloy", [bars("Stringer", 9895, 12270, R_STR, RI, 14)]),
        ("second_stage", "s2_fuel_frames", "cast_alloy", frames("Frame", steps(9960, 12240, 261))),
        ("second_stage", "s2_engine_cavity_wall", "polished_alloy", [
            turned("CavityWall", [(S2_COMMON.x(515, 11), 515), (10834, 515), (12512, 1062), (12512, 1072), (10832, 523), (S2_COMMON.x(515, 11), 523)])]
         + [ring(f"CavityHoop{i}", x - 8, x + 8, r - 18, r + 2) for i, (x, r) in enumerate(((10330, 515), (10580, 515)))]),
        ("second_stage", "s2_fuel_bulkhead", "polished_alloy", [turned("FuelBulkhead", [(12512, 1072), (12500, 1190), (12315, 1425), (12290, RI), (12298, RI), (12323, 1427), (12510, 1193), (12522, 1072)])]),
        ("second_stage", "s2_oxidizer", "oxidizer_red", [("contour", "Oxidizer", oxidizer(S2_FRONT, S2_COMMON, S2_LEVEL))]),
        ("second_stage", "s2_fuel", "fuel_yellow", [("contour", "Fuel", s2_fuel())]),
        *second_stage_engine(),
        ("second_stage", "s2_steering_chambers", "nozzle_alloy", [
            ("lathe", "Chamber", [(12582, 0), (12582, 45), (12600, 62), (12700, 62), (12745, 30), (12780, 52), (12880, 90), (13010, 116), (13143, 131), (13143, 125), (13010, 110),
                                  (12880, 84), (12780, 46), (12745, 22), (12700, 50), (12620, 50), (12620, 0)], 0, (0, 1219, 0)),
            ("box", "Pivot", (12640, 1350, 0), (70, 190, 60)), ("box", "Foot", (12640, 1468, 0), (140, 66, 140)),
            ("cut", "Skin", [(12540, RI), (12740, RI), (12740, 1600), (12540, 1600)])]),
        ("second_stage", "interstage", "launcher_green", [
            ring("Skin", S2[5], IS_END, RI, R), ring("FrontFrame", S2[5], S2[5] + 24, 1440, 1490), ring("MiddleFrame", 13240, 13262, 1440, 1490),
            ("cut_tiles", "Windows", polyline([(13400, 1470), (13780, 1470), (13780, 1520), (13400, 1520)]), oblong(13586, 312, 380, 20), 4, 0)]),
        ("second_stage", "interstage_ducts", "gelcoat_white", [   # drawn in the guide from each steering chamber to its window
            ("sweep", "Duct", [(13175, 1219, 0), (13400, 1235, 0), (13575, 1455, 0)], 180, 190),
            ("box", "Arm", (13320, 1400, 0), (50, 200, 40)), ("cut", "Skin", [(13280, RI), (13360, RI), (13360, 1600), (13280, 1600)]),   # assumed: holds the duct to the skin
            ("cut_sweep", "DuctBore", [(13170, 1218.6, 0), (13400, 1235, 0), (13590, 1473.9, 0)], 164, 190)]),
        ("second_stage", "interstage_slot_covers", "paint_grey", [patch("SlotCovers", 12845, 529, 190, 45, 4, h=5, c=95)]),
        ("second_stage", "interstage_ports", "paint_grey", [patch("Ports", 12860, 100, 100, [15, 75, 165, 195, 255, 345], h=5, c=50)]),

        # -- first stage
        ("first_stage", "s1_front_ring", "paint_grey", [ring("Ring", S1[0], S1[1], RI, R)]),
        ("first_stage", "s1_front_bulkhead", "polished_alloy", [S1_FRONT.plate("FrontBulkhead")]),
        skins["s1_forward_barrel"],
        ("first_stage", "s1_middle_ring", "paint_grey", [ring("Ring", S1[2], S1[3], RI, R)]),
        skins["s1_middle_barrel"], skins["s1_aft_barrel"],
        ("first_stage", "s1_oxidizer_stringers", "cast_alloy", [bars("Stringer", 13945, 23845, R_STR, RI, 16)]),
        ("first_stage", "s1_oxidizer_frames", "cast_alloy", frames("Frame", steps(14000, 23800, 693))),
        ("first_stage", "s1_common_bulkhead", "polished_alloy", [S1_COMMON.plate("CommonBulkhead", r0=R_TUNNEL + 4)]),
        ("first_stage", "s1_fuel_stringers", "cast_alloy", [bars("Stringer", 23915, 31770, R_STR, RI, 16)]),
        ("first_stage", "s1_fuel_frames", "cast_alloy", frames("Frame", steps(23990, 31720, 580))),
        ("first_stage", "s1_aft_bulkhead", "polished_alloy", [
            turned("AftBulkhead", AFT_PLATE)]),
        ("first_stage", "s1_fuel_bosses", "tank_silver", [   # outlets of the four fuel lines, standing on the bulkhead
            ("axial_pins", "FuelBoss", 32080, sqrt(1090 ** 2 + 330 ** 2), 124, 110, 1, degrees(atan2(-330, 1090))),
            ("cut", "Bulkhead", [(31400, 135)] + [(x + 10, r) for x, r in S1_AFT] + [(31400, 1384)])]),
        ("first_stage", "s1_oxidizer", "oxidizer_red", [("contour", "Oxidizer", oxidizer(S1_FRONT, S1_COMMON, S1_LEVEL))]),
        ("first_stage", "s1_fuel", "fuel_yellow", [("contour", "Fuel", s1_fuel())]),
        ("first_stage", "s1_aft_ring", "paint_grey", [turned("AftRing", [(S1[5], R_FRM), (32042, R_FRM), (32042, R_STEP - 12), (AFT_RING, R_STEP - 12), (AFT_RING, R), (S1[5], R)], 2)]),
        ("first_stage", "s1_step_ring", "launcher_green", [ring("StepRing", AFT_RING, STEP_END, R_STEP - 12, R_STEP),
                                                           ring("StepFlange", STEP_END - 14, STEP_END, R_SHROUD - 10, R_STEP - 10)]),
        ("first_stage", "s1_tail_shroud", "launcher_green", [ring("Shroud", STEP_END, SHROUD_END, R_SHROUD - 10, R_SHROUD), ring("AftLip", SHROUD_END - 20, SHROUD_END, R_SHROUD - 36, R_SHROUD - 8)]),
        ("first_stage", "s1_heat_shield", "dark_steel", [ring("HeatShield", 33100, 33108, 60, R_SHROUD - 10), ("cut_axial_pins", "NozzleOpenings", 33104, R_ENG, 700, 60, 4)]),
        ("first_stage", "s1_thrust_ring", "machined_steel", [ring("ThrustRing", 32452, 32512, 1150, R_SHROUD - 10, 5)]),
        ("first_stage", "s1_service_pipe", "dark_steel", [("part", "ServicePipe", service_pipe)]),
        ("first_stage", "s1_step_screws", "fastener", [skin_screws("StepScrews", 32300, R_STEP, 16, 72), skin_screws("ShroudScrews", STEP_END + 40, R_SHROUD, 16, 72)]),

        # -- propellant feed and engines of the first stage
        ("first_stage_propulsion", "s1_oxidizer_line", "polished_steel", [ring("Line", S1_COMMON.x(R_TUNNEL, 0), 31540, R_TUNNEL - 12, R_TUNNEL)]),
        ("first_stage_propulsion", "s1_oxidizer_line_clamps", "dark_steel", [ring(f"Clamp{i}", x - 12, x + 12, R_TUNNEL, R_TUNNEL + 12) for i, x in enumerate(steps(24500, 31300, 467))]),
        ("first_stage_propulsion", "s1_oxidizer_manifold", "polished_steel", [
            turned("Manifold", [(31542, 0), (31542, 118), (31800, 118), (31880, 180), (32160, 180), (32230, 110), (32230, 0)], 6)]
         + [("sweep", f"Elbow{k}", [(32080, 150 * c, 150 * s), (32080, R_TPU * c, R_TPU * s), (32490, R_TPU * c, R_TPU * s)], 220, 190)
            for k, (c, s) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1)))]),
        ("first_stage_propulsion", "s1_fuel_lines", "machined_steel", [
            ("sweep", "FuelLine", [(32135, 1090, -330), (32300, 1090, -330), (32300, 800, -205), (32560, R_TPU, -205), (32690, R_TPU, -205)], 96, 130)]),
        *[("first_stage_propulsion", label, finish, ops) for label, (finish, ops) in first_stage_engine().items()],

        # -- outside: belts, raceways, seams and markings
        *belts(),
        ("exterior", "cable_raceway", "paint_grey", [patch(f"Raceway{i}", (x0 + x1) / 2, x1 - x0, 62, phi, h=20, c=6) for i, (x0, x1, phi) in enumerate(RACEWAYS)]),
        ("exterior", "raceway_clips", "dark_steel", [("part", "Clips", clips)]),
        ("exterior", "raceway_shoes", "conduit_tan", [patch("ShoeInterstage", 13600, 310, 110, 75, h=60, c=30), patch("ShoeStage2", 12386, 150, 110, -50, h=45, c=30),
                                                      patch("InterstageCover", 12930, 250, 210, 91, h=6, c=30)]),
        ("exterior", "conduit_IV", "conduit_tan", [("part", f"Conduit{i}", conduit, x0, x1, 45, -78) for i, (x0, x1) in enumerate(CONDUITS)]),
        ("exterior", "conduit_II", "launcher_green", [("part", f"Conduit{i}", conduit, x0, x1, 62, 107) for i, (x0, x1) in enumerate(((CONDUITS[0][0], 12050), (12990, CONDUITS[0][1]), CONDUITS[1]))]),
        ("exterior", "conduit_II_fairing", "launcher_green", [patch("Fairing", 12520, 940, 430, 107, h=85, c=130)]),
        ("exterior", "seam_lines", "launcher_green", [patch(f"Seam{i}", (x0 + x1) / 2, x1 - x0 - 100, 46, a, 6, h=2)
                                                      for i, (x0, x1, a) in enumerate(((S2[1], S2[2], -25), (S2[3], S2[4], -31), (S1[1], S1[2], -40), (S1[3], S1[4], -8)))]),
        ("exterior", "ring_lines", "launcher_green", [ring(f"Line{i}", x, x + 46, R, R + 2, 0) for i, x in enumerate(
            (S2[1] + 2, S2[2] - 48, S2[3] + 2, S2[4] - 48, S1[1] + 2, S1[2] - 48, S1[3] + 2, S1[4] - 48))]
         + [("cut_part", "ConduitGaps", sectors, [(107, 2.7, 7000, 24000), (-78, 2, 7000, 24000), (107, 9, 12030, 13000)])]),
        ("exterior", "seam_lines_dark", "seam_grey", [patch("SeamAft", (S1[4] + S1[5]) / 2, S1[5] - S1[4] - 8, 30, -8, 6, h=2)]),
        ("exterior", "ring_screws", "fastener", [skin_screws(f"Screws{i}", x, R, 16, 1) for i, x in
                                                 enumerate((A0 + 25, B0 - 25, B0 + 25, SHM - 25, SHM + 25, S2[2] + 125, S2[4] + 93, S1[2] + 70, S1[4] + 30, AFT_RING - 12))]),
        ("exterior", "tracking_marks_green", "launcher_green", [("part", f"Mark{k}{i}", roundel, x, phi, r0, r1, 2.0) for k, (x, phi) in enumerate(((10757, 2), (10757, 182)))
                                                                for i, (r0, r1) in enumerate(((330, 356), (120, 270)))]),
        ("exterior", "tracking_marks_white", "marking_white", [("part", f"Mark{k}{i}", roundel, x, phi, r0, r1, 2.0) for k, (x, phi) in enumerate(((24555, 24), (24555, 204)))
                                                               for i, (r0, r1) in enumerate(((330, 356), (120, 270)))]),
        ("exterior", "fairing_covers", "stripe_red", [patch("CoverUpper", 1560, 190, 300, 40, 2, c=12), patch("CoverLower", 2990, 260, 230, -32, 2, c=50),
                                                      patch("CoverBase", 2990, 260, 130, -42, 2, c=40)]),
        ("exterior", "platform_hatches", "launch_olive", [patch("Hatch", 4910, 490, 520, 14, 2, c=20), patch("HatchSmall", 3900, 260, 260, -58, 2, c=20)]),
        ("exterior", "name_lettering", "marking_white", [("part", "Name", name_letters)]),
    ]


def service_pipe():
    """The rod that both drawings show outside the tail, from the aft ring to half way down the nozzles. Its use is not stated."""
    y = R_SHROUD + 60
    rod = bd.Pos((32360 + 33840) / 2, y, 0) * bd.Cylinder(45, 33840 - 32360, rotation=(0, 90, 0))
    feet = [bd.Pos(x, R_SHROUD + 27, 0) * bd.Box(60, 70, 50) for x in (32480, 33120)]
    shroud = bd.Pos(32800, 0, 0) * bd.Cylinder(R_SHROUD, 800, rotation=(0, 90, 0))   # the feet follow its curve
    return bd.Rot(V(-45), 0, 0) * (rod + feet - shroud)


def name_letters():
    stations = (1700, 2420, 2960, 3560, 4110)
    return lettering("ДНЕПР", stations, -15, 430) + lettering("ДНЕПР", stations, 165, 430)


REPEATS = {
    "platform_a_stringers": (36, 5), "platform_b_stringers": (36, 5),
    "s3_fuel_tanks": (4, 0), "s3_gas_bottles": (4, 0), "s3_chambers": (4, 0),
    "s3_instrument_boxes": [a + 90 * k for k in range(4) for a in (22.5, 45, 67.5)],
    "s2_oxidizer_stringers": STRINGERS, "s2_fuel_stringers": STRINGERS, "s1_oxidizer_stringers": STRINGERS, "s1_fuel_stringers": STRINGERS,
    "ring_screws": [a for a in (2 + 7.5 * k for k in range(48)) if all(abs(a - b) > c for b, c in ((73, 10), (258, 4), (105, 4), (230, 4)))],
    "s2_steering_chambers": (4, 0), "interstage_ducts": (4, 0), "s1_fuel_lines": ENGINES, "s1_fuel_bosses": ENGINES,
    **{label: ENGINES for label in first_stage_engine()},
}

SPEC = spec()
GROUPS = groups(SPEC)
MATERIALS = finishes(SPEC)

# What the cutaway leaves out between axes I and IV. Copies standing in that quarter go; one-piece shells and volumes are cut.
WHOLE = {"nose_tip", "protective_membrane", "adapter", "adapter_bolts", "instrument_deck", "instrument_units", "instrument_harness", "s3_central_tank", "s3_pump_unit",
         "s1_oxidizer_line", "s1_oxidizer_line_clamps", "s1_oxidizer_manifold", "s1_service_pipe"}
KEEP_COPIES = {"s3_fuel_tanks", "s3_gas_bottles", "s3_chambers", "s2_steering_chambers", "interstage_ducts", "s1_fuel_lines", "s1_fuel_bosses", *first_stage_engine()}
KEEP_GROUPS = {"spacecraft", "s2_main_engine"}


def kept(points):
    """The part of a turned plate outside the wedge, revolved only that far."""
    face = bd.Face(bd.Wire.make_polygon([(x, r, 0) for x, r in points], close=True))
    return bd.Rot(WEDGE[1], 0, 0) * bd.revolve(face, bd.Axis.X, 360 - (WEDGE[1] - WEDGE[0]))


# the kernel returns an invalid solid when the wedge cuts this bulkhead's many cones
CUTAWAY_OPS = {"s1_aft_bulkhead": [("part", "AftBulkhead", kept, AFT_PLATE)]}


def cutaway_spec():
    """(spec, repeats) of the model without the quarter between axes I and IV."""
    out, repeats = [], {}
    for group, label, finish, ops in SPEC:
        if label in REPEATS:
            places = REPEATS[label]
            angles = [places[1] + 360 / places[0] * i for i in range(places[0])] if isinstance(places, tuple) else places
            repeats[label] = angles if label in KEEP_COPIES else [a for a in angles if not WEDGE[0] - 1 < a % 360 < WEDGE[1] + 1]
        elif label in CUTAWAY_OPS:
            ops = CUTAWAY_OPS[label]
        elif label not in WHOLE and group not in KEEP_GROUPS:
            ops = ops + [("cut_part", "CutawayWedge", wedge)]
        out.append((group, label, finish, ops))
    return out, repeats


def parts():
    """[(label, colour, ops)] for assemble() and the native CAD builders."""
    return recipes(SPEC)


@glb("../GLB/dnepr_slv.glb", tolerance=1.0, angle=14.3)
@stl("../STL/dnepr_slv.stl")
@step("../STEP/dnepr_slv.step")
def dnepr_slv():
    return assemble(parts(), "dnepr_slv", GROUPS, finishes=MATERIALS, repeats=REPEATS)


if __name__ == "__main__":
    dnepr_slv()
