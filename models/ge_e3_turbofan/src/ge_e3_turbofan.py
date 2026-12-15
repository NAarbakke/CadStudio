# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""GE/NASA Energy Efficient Engine (E3) flight propulsion system: two-spool, long-duct mixed-flow turbofan.

Sources (see models/ge_e3_turbofan/profile/README.md):
  - models/ge_e3_turbofan/profile/E3_energy_efficient_engine_1981.pdf, Table I: fan Ø2108 mm, max nacelle Ø2489 mm,
    inlet length from fan face 1590 mm, nacelle length 6033 mm, exhaust nozzle Ø1590 mm,
    turbomachinery length 3180 mm, 162.4 kN takeoff thrust.
  - Same report, Figure 2 (cross-section): 32-blade fan with quarter-stage booster, 10-stage
    23:1 HPC, double-annular combustor, 2-stage HPT, 5-stage LPT, lobed mixer, centre plug.
  - Same report, Figure 20 (nacelle general arrangement): inlet, integral composite fan frame, hinged
    cascade reverser around the core compartment, tailpipe, pylon; Table I: highlight / max diameter 0.86.
  - E3 component design reports (models/ge_e3_turbofan/profile/): fan CR-165148 (part-span shrouds at 50 %
    span, 64 swept and leaned bypass OGVs, 56-blade quarter-stage rotor, chord 63.5-71.1 mm), HPC
    CR-165558 (airfoil counts per row; stators 2 and 5 read from a poor scan), HPT CR-167955 (46/76 and
    48/70 vanes/blades), LPT CR-167956 Figure 6 (nozzle/rotor counts per stage), FPS CR-168219 (mixer:
    18 scalloped lobes with radial sidewalls).
  - ICLS design and performance report CR-168211 (text, Figure 3 FPS cross-section and the hardware photographs
    saved in profile/figures/ICLS_CR-168211_*.png): 60 swirl cups fed by 30 dual-tip fuel nozzles, inlet guide
    vanes and stators 1-6 variable, five main bearings in two sumps, core-mounted accessory gearbox, active
    clearance control manifolds as rings of tube round the HPT and LPT casings (Figure 57 photograph), turbine
    rear frame with 12 struts (Figure 59 photograph), disks with webs and bores on a drum (Figures 25 and 39).
Stations and radii of the gas path are digitized from the 1981 Figure 2 (scale from the fan diameter, ~±15 mm).
Axis = +X, x = 0 at the fan leading edge (fan face). Units mm.
32 parts in 7 sub-assemblies (nacelle, fan_module, static_structure, spools, core_stators, core_externals, accessories).

Assumed, not taken from the sources:
  - airfoil sections (double circular arc, sharp edges), their camber, twist, taper and chord (from the stage
    pitch); the inlet guide vane count; stator bands and shrouds; disk web, bore and rim proportions, drum
    spacers and the LPT drive cone; shaft diameters; bearing sizes, element counts and exact stations (their
    order and sumps follow Figure 3); the hollow fan frame hub, sump cones and the eight core frame struts;
  - casing wall thicknesses, flange stations and sizes, every bolt circle; the variable-stator spindles and
    unison rings (levers left out), the clearance-control ring count and standoffs (the tube rings and the fuel
    manifold have an octagonal, not round, section), fuel manifold and feed
    stems, the gearbox and accessory envelopes, the control unit box and its mounts;
  - the mixer lobe contour (18 lobes ruled from a circle, crest and valley radii read from Figure 3 at about
    ±20 mm), liner dilution holes, the plug wall thickness;
  - the nacelle contour between the Table I dimensions (elliptical lip and forebody, boat-tail), the stations
    where its four sections meet, their skin thickness, the separate lip skin and bevelled joint lines, the
    pylon stub outline, the access panel and its circular recess. Figure 20 shows the silhouette
    and panel location. The sweep, taper, panel dimensions and relief depths are visual estimates.
    Finishes are from lib/materials.py.
Fasteners are a nut and stud end standing on a face; no holes are cut.
"""
from math import cos, radians, sin

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # models/, for the shared lib/

from cad import glb, step, stl
from lib.materials import finishes, groups, recipes
from lib.shapes import airfoil_rows, assemble, bearing, flange_bolts, interp, segment, tip_radius, tube_profile

FAN_TIP_R = 1054.0     # Table I: fan Ø2108
FAN_CASE_R = 1059.0    # 5 mm tip clearance
FAN_BLADES = 32        # Figure 2
GAP = 3.0              # core rotor tip / stator hub clearance
LP_SHAFT_R = 60.0
HP_SHAFT_R = 120.0     # HP shaft outer radius: the HPC and HPT disk bores sit on it
LPT_BORE = 222.0       # LPT disk bores, carried on a cone from the LP shaft
WALL, LPT_WALL, COWL_WALL = 10.0, 8.0, 6.0
X_COWL, X_COWL_END, X_MIXER = 850.0, 3040.0, 3250.0   # core cowl from the fan frame to the LPT exit; mixer inlet

# Core gas path (x, r) digitized from Figure 2: casing inner wall and hub.
GAS_OUTER = [(240, 685), (450, 680), (680, 600), (900, 480), (1100, 395), (1190, 377), (1880, 318),
             (1970, 410), (2200, 410), (2220, 377), (2450, 377), (2540, 480), (3060, 630), (3537, 462)]
GAS_HUB = [(186, 318), (470, 436), (800, 360), (1100, 250), (1190, 227), (1880, 241), (2220, 240),
           (2450, 245), (2540, 331), (3060, 331)]
BYPASS_COWL = [(240, 690), (500, 700), (800, 655), (1200, 630), (2000, 620), (2600, 650), (3060, 640), (3537, 470)]


def rows(prefix, xs, last_pitch, r_stagger, s_stagger, r_n, s_n, thick=3):
    """Rotor at each x, stator half a pitch behind it; chords scale with the local pitch. r_n/s_n: counts per row."""
    out, before = [], None
    for i, (x, nxt) in enumerate(zip(xs, xs[1:] + [xs[-1] + last_pitch]), 1):
        p = nxt - x
        rp, before = min(p, before or p), p   # rotor chord from the shorter pitch either side: clears the stator ahead
        out += [(f"{prefix}{i}Rotor", "R", x, 0.36 * rp / cos(radians(r_stagger)), thick, r_n[i - 1], r_stagger),
                (f"{prefix}{i}Stator", "S", x + p / 2, 0.36 * p / cos(radians(s_stagger)), thick, s_n[i - 1], s_stagger)]
    return out


# (name, kind, x, chord, thickness, count, stagger°)
HPC = [("HPCInletGuideVane", "S", 1142, 34, 3, 32, -12)] + rows(   # IGV count assumed; the rest CR-165558
    "HPC", [1190, 1303, 1412, 1494, 1566, 1644, 1698, 1771, 1825, 1880], 55, 45, -40,
    [28, 48, 50, 60, 70, 80, 82, 84, 88, 96], [50, 68, 82, 93, 92, 120, 112, 104, 118, 140])
VARIABLE = [st for st in HPC if st[1] == "S"][:7]   # IGV and stators 1-6 are variable (CR-168211)
HPT = [("HPT1Nozzle", "S", 2220, 40, 8, 46, -50), ("HPT1Rotor", "R", 2280, 42, 6, 76, 55),  # CR-167955
       ("HPT2Nozzle", "S", 2340, 40, 8, 48, -50), ("HPT2Rotor", "R", 2400, 42, 6, 70, 55)]
LPT = [st for i, (x, nn, nr) in enumerate(zip((2592, 2688, 2792, 2901, 3015), (72, 102, 96, 114, 120),
                                              (120, 122, 122, 156, 110)), 1)  # CR-167956 Figure 6
       for st in ((f"LPT{i}Nozzle", "S", x - 47, 45, 6, nn, -50), (f"LPT{i}Rotor", "R", x, 48, 6, nr, 55))]


def row_ops(stages, kind, bore=0, turbine=False):
    return airfoil_rows(stages, kind, outer=GAS_OUTER, hub=GAS_HUB, gap=GAP, bore=bore, turbine=turbine,
                        camber=60 if turbine else 30)


def bezier(p0, p1, p2, n=16):
    return [tuple((1 - t) ** 2 * a + 2 * (1 - t) * t * b + t * t * c for a, b, c in zip(p0, p1, p2))
            for t in (i / n for i in range(n + 1))]


# Long-duct mixed-flow nacelle (x, r): highlight 1590 mm ahead of the fan, 6033 mm long, Ø1590 exit (Table I).
NAC_MAX_R = 1244.5               # Table I: max nacelle Ø2489
NAC_LIP_R = 0.86 * NAC_MAX_R     # Table I: highlight / max diameter
NAC_THROAT = (-1250.0, 1010.0)   # inlet throat, read from Figure 2
NAC_EXIT = (4443.0, 795.0)       # Table I: exhaust nozzle Ø1590
# outside: elliptical forebody from the highlight to the max diameter, parallel section, boat-tail to the exit
NAC_OUTER = (bezier((-1590, NAC_LIP_R), (-1590, NAC_MAX_R), (-650, NAC_MAX_R), 32)
             + bezier((1300, NAC_MAX_R), (2750, NAC_MAX_R), (NAC_EXIT[0], NAC_EXIT[1] + 25)))
# inside: lip to the throat, diffuser (smoothstep) to the fan case, fan case, duct converging to the exit
NAC_INNER = (bezier((-1590, NAC_LIP_R), (-1590, NAC_THROAT[1]), NAC_THROAT, 32)
             + [(NAC_THROAT[0] + 1100 * t, NAC_THROAT[1] + (FAN_CASE_R - NAC_THROAT[1]) * t * t * (3 - 2 * t))
                for t in (i / 12 for i in range(1, 13))]
             + bezier((1000, FAN_CASE_R), (2700, FAN_CASE_R), NAC_EXIT))
NAC_JOINTS = (-1340, -80, 1000, 3100)  # lip skin | inlet | fan frame | reverser | tailpipe (Figure 20)
SKIN = 14.0                            # nacelle skin thickness where a section is hollow


def nacelle_section(name, x0, x1):
    """One axial slice of the nacelle, bevelled at its four edges so the joints read as panel lines, and hollow
    between an outer and an inner skin wherever the wall is thick enough."""
    xs = [x0 + 30 + (x1 - x0 - 60) * i / 24 for i in range(25)]
    xs = [x for x in xs if interp(NAC_OUTER, x) - interp(NAC_INNER, x) > 4.5 * SKIN]
    ops = [("lathe", name, segment(NAC_OUTER, NAC_INNER, x0, x1), 5, (0, 0, 0), (1, 0, 0), True)]
    if len(xs) > 1:
        ops.append(("cut", f"{name}Cavity", [(x, interp(NAC_OUTER, x) - SKIN) for x in xs]
                    + [(x, interp(NAC_INNER, x) + SKIN) for x in reversed(xs)]))
    return ops


def nacelle_lip():
    """Lip skin: outside and inside meet at the highlight, where the profile turns without a corner."""
    x1 = NAC_JOINTS[0]
    outer = [p for p in NAC_OUTER if p[0] < x1] + [(x1, interp(NAC_OUTER, x1))]
    inner = [(x1, interp(NAC_INNER, x1))] + [p for p in reversed(NAC_INNER) if p[0] < x1][:-1]
    return [("lathe", "LipSkin", outer + inner, 5, (0, 0, 0), (1, 0, 0), True)]


def pylon():
    """Swept pylon with a narrow leading fairing, following the silhouette in Figure 20."""
    outline = (bezier((-1120, 1210), (-810, 1365), (300, 1560), 12)
               + [(3400, 1560), (4200, 820), (4200, 600), (-1120, 600)])
    # In plan view the two cheeks broaden from the front to the parallel stub.
    cheek = [(-1140, 12), (-600, 84), (220, 140), (220, 185), (-1140, 185)]
    return [("fins", "Pylon", outline, 280, 1),
            ("cut_fins", "FairingTaper", cheek, 3400, 2, 90),
            ("cut", "PylonNacelleTrim", NAC_OUTER + [(NAC_EXIT[0], 0), (-1590, 0)])]


def frame_cowl():
    """Trace the single lower-side panel from Figure 20 on the curved outer skin."""
    ops = nacelle_section("FanFrameCowl", *NAC_JOINTS[1:3])
    left, right = 365, 820
    top, bottom = 96, 116

    def on_skin(x, angle):
        return (x, NAC_MAX_R * cos(radians(angle)), NAC_MAX_R * sin(radians(angle)))

    # Start and finish on the straight run. Splitting the arcs limits the chord
    # error to less than 0.4 mm on this 14 mm skin.
    half = (left + right) / 2
    path = ([on_skin(half, top)]
            + [on_skin(right, a) for a in range(top, bottom + 1, 2)]
            + [on_skin(left, a) for a in range(bottom, top - 1, -2)]
            + [on_skin(half, top)])
    ops += [("cut_sweep", "AccessPanelSeam", path, 14, 38),
            ("cut_pins", "LatchRecess", half, NAC_MAX_R - 8, NAC_MAX_R + 1, 63, 1, 100),
            ("pins", "LatchFace", half, NAC_MAX_R - 9, NAC_MAX_R - 1, 42, 1, 100)]
    return ops


def fan():
    """Fan disk (rim, web, bore) with 32 cambered, twisted blades; leading edge at x=0, trailing edge at x=186."""
    root, tip = (300, 190, 26, 25, -40), (tip_radius(FAN_TIP_R, 330, 7, 58), 330, 7, 58, -8)  # (r, chord, thick, stagger°, camber°)
    sections = [tuple(p + (q - p) * i / 5 for p, q in zip(root, tip)) for i in range(6)]
    return [("revolve", "FanDisk", [(0, 330), (186, 318), (186, 262), (115, 262), (115, 140), (135, 140), (135, 100),
                                    (60, 100), (60, 140), (78, 140), (78, 262), (0, 270)]),
            ("blades", "FanBlades", 93, sections, FAN_BLADES),
            ("revolve", "PartSpanShroud", [(78, 670), (108, 670), (108, 680), (78, 680)])]  # clappers at 50 % span


def booster():
    """Booster drum bolted to the back of the fan disk, with the 56 quarter-stage blades."""
    tip = tip_radius(interp(GAS_OUTER, 425) - GAP, 67, 4, 46)
    return [("revolve", "BoosterDrum", [(186, 318), (470, 436), (470, 400), (200, 290), (186, 290)]),
            ("blades", "BoosterRotor", 400, [(interp(GAS_HUB, 400) - 10, 71, 6, 34, -26), (tip, 63.5, 4, 46, -14)], 56)]


def core_casing():
    """Splitter island and fan frame ring (hollow), then the thin casing round the core to the mixer inlet, with
    its flanges; 64 bypass OGVs (integrated vane-frame) from the island to the fan case."""
    def wall(x):
        return WALL if x < 2450 else LPT_WALL
    outer = [(x, r + wall(x)) for x, r in GAS_OUTER if X_COWL < x < X_MIXER]
    profile = ([p for p in BYPASS_COWL if p[0] < X_COWL] + [(X_COWL, interp(BYPASS_COWL, X_COWL))]
               + [(X_COWL, interp(GAS_OUTER, X_COWL) + WALL)] + outer
               + [(X_MIXER, interp(GAS_OUTER, X_MIXER) + LPT_WALL), (X_MIXER, interp(GAS_OUTER, X_MIXER))]
               + [p for p in reversed(GAS_OUTER) if p[0] < X_MIXER])
    ogv_tip = tip_radius(FAN_CASE_R, 140, 8, 20)
    return [("revolve", "CoreCasing", profile),
            ("cut", "FanFrameCavity", [(620, 640), (830, 540), (830, 632), (620, 672)]),
            *[("lathe", f"Flange{x}", tube_profile(x - 8, x + 8, interp(GAS_OUTER, x) + wall(x) - 5,
                                                   interp(GAS_OUTER, x) + wall(x) + h), 3, (0, 0, 0), (1, 0, 0), True)
              for x, h, _, _ in FLANGES],
            ("blades", "BypassOGVs", 760, [(640, 140, 12, 14, -30), (ogv_tip, 140, 8, 20, -36)], 64)]


FLANGES = [(1190, 30, 8, 72), (1870, 30, 8, 72), (2190, 30, 8, 72), (2440, 30, 8, 72), (3060, 16, 5, 90)]  # x, height, stud, count


def casing_bolts():
    def wall(x):
        return WALL if x < 2450 else LPT_WALL
    return [op for x, h, size, n in FLANGES
            for op in flange_bolts(f"Casing{x}", (0, 0, 0), (1, 0, 0), interp(GAS_OUTER, x) + wall(x) + 0.58 * h, size, n,
                                   [(x - 8, -1), (x + 8, 1)])]


def core_cowl():
    """Core cowl: the inner wall of the bypass duct from the fan frame to the LPT exit, round the core compartment."""
    line = ([(X_COWL, interp(BYPASS_COWL, X_COWL))] + [p for p in BYPASS_COWL if X_COWL < p[0] < X_COWL_END]
            + [(X_COWL_END, interp(BYPASS_COWL, X_COWL_END))])
    return [("lathe", "CoreCowl", line + [(x, r - COWL_WALL) for x, r in reversed(line)], 2, (0, 0, 0), (1, 0, 0), True)]


def frame_hub():
    """Hollow fan frame hub (the inner wall of the gooseneck), forward sump cone to the No. 1 bearing, the No. 2
    bearing support and eight struts across the core duct."""
    def top(x):
        return interp(GAS_OUTER, x) - 1.5
    return [("lathe", "FrameHub", [(475, 436), (800, 360), (1100, 252), (1160, 232), (1160, 130), (475, 130)], 6),
            ("cut", "FrameHubCavity", [(495, 416), (800, 340), (1100, 233), (1140, 224), (1140, 150), (495, 150)]),
            ("revolve", "ForwardSumpCone", [(296, 100), (344, 100), (344, 112), (475, 160), (475, 178), (330, 124), (296, 112)]),
            ("revolve", "No2BearingSupport", tube_profile(813, 857, 92, 131)),
            ("fins", "CoreStruts", [(840, 330), (960, 292), (960, top(960)), (900, top(900)), (840, top(840))], 18, 8, 22.5)]


def tube_ring(name, x, r, tube_r):
    """A ring of tube round the engine axis with an octagonal section: it takes radial posts without the
    boolean failures a true torus gave here."""
    return ("lathe", name, tube_profile(x - tube_r, x + tube_r, r - tube_r, r + tube_r), 0.6 * tube_r, (0, 0, 0), (1, 0, 0), True)


def vsv_system():
    """Variable stator actuation on the IGV and stators 1-6: a spindle per vane through the casing and a unison
    ring over each row (the lever arms and actuators are left out)."""
    ops = []
    for name, _, x, _, _, n, _ in VARIABLE:
        r = interp(GAS_OUTER, x) + WALL
        ops += [("revolve", f"{name}UnisonRing", tube_profile(x - 5, x + 5, r + 17, r + 27)),   # rectangular section, as unison rings are
                ("pins", f"{name}Spindles", x, r + 1.5, r + 22, 7, n)]
    return ops


def clearance_control():
    """Active clearance control manifolds: rings of tube round the HPT and LPT casings on standoffs (Figure 57)."""
    ops = []
    for i, x in enumerate((2262, 2300, 2338, 2376) + tuple(2560 + 68 * k for k in range(6)), 1):
        r = interp(GAS_OUTER, x) + (WALL if x < 2450 else LPT_WALL)
        ops += [tube_ring(f"ACCRing{i}", x, r + 20, 7), ("pins", f"ACCStandoffs{i}", x, r + 1.5, r + 20, 6, 12, 15)]
    return ops


def fuel_system():
    """Fuel manifold round the combustor casing with a feed stem to each of the 30 nozzles."""
    r = interp(GAS_OUTER, 2010) + WALL
    return [tube_ring("FuelManifold", 2010, r + 30, 8), ("pins", "FeedStems", 2010, r + 1.5, r + 30, 8, 30)]


def gearbox():
    """Core-mounted accessory gearbox under the compressor (Figure 3), its tower shaft housing and three accessories."""
    return [("box", "GearboxCase", (1450, -510, 0), (500, 140, 300)),
            ("pins", "TowerShaftHousing", 1300, interp(GAS_OUTER, 1300) + WALL + 2.5, 442, 36, 1, 180),
            ("axial_pins", "Starter", 1760, 510, 110, 120, 1, 188),
            ("axial_pins", "HydraulicPump", 1750, 510, 90, 100, 1, 172),
            ("axial_pins", "FuelPump", 1150, 520, 100, 100, 1, 176)]


def control_unit():
    """Engine control unit on two posts above the compressor casing (Figure 2 of CR-168211 labels a FADEC here)."""
    posts = [("pins", f"Post{x}", x, interp(GAS_OUTER, x) + WALL + 2.5, 492, 14, 1) for x in (1405, 1492)]
    return [("box", "ControlUnit", (1450, 520, 0), (300, 60, 220)), *posts]


def combustor():
    """Double-annular liner (open aft) with dilution holes, and two rows of 30 fuel nozzle tips (60 swirl cups,
    CR-168211) on stems from the casing."""
    x_stem = 1985  # casing is flat (r=410) from 1970, so the Ø12 stems seat without clipping the diffuser slope
    r_wall = tip_radius(interp(GAS_OUTER, x_stem), 0, 12, 0)
    ops = [("revolve", "Liner", [(1975, 290), (1995, 262), (2190, 255), (2190, 400), (1995, 395), (1975, 370)]),
           ("cut", "LinerInside", [(1985, 293), (2003, 268), (2200, 262), (2200, 393), (2003, 389), (1985, 366)]),
           ("cut_pins", "OuterDilutionHoles", 2110, 380, 404, 12, 60), ("cut_pins", "InnerDilutionHoles", 2110, 250, 272, 10, 60),
           ("revolve", "CentreBody", tube_profile(1985, 2080, 326, 332))]  # splits the two annuli
    for row, (r, angle) in (("Inner", (300, 0)), ("Outer", (358, 6))):  # outer row staggered by half a pitch
        ops += [("axial_pins", f"{row}Nozzles", 1980, r, 14, 30, 30, angle),
                ("pins", f"{row}Stems", x_stem, r, r_wall, 12, 30, angle)]
    return ops


def exhaust_plug():
    """Hollow centre plug with the No. 5 bearing support, held by the 12 struts of the turbine rear frame (Figure 59)."""
    return [("lathe", "Plug", [(3080, 0), (3080, 309), (3300, 280), (3900, 160), (4580, 0)], 20),
            ("cut", "PlugInside", [(3096, 0), (3096, 290), (3300, 263), (3890, 145), (4480, 0)]),
            ("revolve", "No5BearingSupport", tube_profile(3028, 3080, 95, 112)),
            ("fins", "RearFrameStruts", [(3085, 300), (3200, 286), (3200, interp(GAS_OUTER, 3200) - 1.5),
                                         (3085, interp(GAS_OUTER, 3085) - 1.5)], 16, 12)]


def spec():
    """[(sub-assembly or None, part label, finish, ops)]: one entry per part (see lib/shapes.py for the op format)."""
    return [
        ("nacelle", "inlet_lip", "polished_alloy", nacelle_lip()),
        ("nacelle", "inlet", "paint_grey", nacelle_section("Inlet", *NAC_JOINTS[0:2])),
        ("nacelle", "fan_frame_cowl", "composite", frame_cowl()),
        ("nacelle", "reverser", "paint_grey", nacelle_section("Reverser", *NAC_JOINTS[2:4])),
        ("nacelle", "tailpipe", "nozzle_alloy", nacelle_section("Tailpipe", NAC_JOINTS[3], NAC_EXIT[0])),
        ("nacelle", "pylon", "paint_grey", pylon()),
        ("nacelle", "core_cowl", "paint_grey", core_cowl()),

        ("fan_module", "spinner", "dark_steel", [  # hollow, with a rear bulkhead against the fan disk
            ("spline", "Spinner", [(-568, 0), (-400, 190), (-200, 295), (0, 330)]),
            ("cut", "SpinnerInside", [(-470, 0), (-380, 180), (-200, 278), (-8, 312), (-8, 0)])]),
        ("fan_module", "fan", "machined_steel", fan()),

        ("static_structure", "core_casing", "cast_alloy", core_casing()),
        ("static_structure", "casing_bolts", "fastener", casing_bolts()),
        ("static_structure", "fan_frame_hub", "cast_alloy", frame_hub()),
        ("static_structure", "mixer", "nozzle_alloy", [  # 18 lobes (CR-168219), ruled from the round mixer inlet
            ("mixer", "Mixer", X_MIXER, 3537, interp(GAS_OUTER, X_MIXER) + LPT_WALL, 630, 390, 18, 6)]),
        ("static_structure", "exhaust_plug", "hot_alloy", exhaust_plug()),
        ("static_structure", "plug_bolts", "fastener", flange_bolts("Plug", (0, 0, 0), (1, 0, 0), 200, 16, 24, [(3080, -1)])),

        # fan-driven spool: shaft with its forward cone, booster, 5 LPT rotors on a drum and drive cone
        ("spools", "lp_shaft", "dark_steel", [
            ("revolve", "LPShaft", [(135, 100), (135, 150), (150, 150), (150, 125), (290, LP_SHAFT_R), (3075, LP_SHAFT_R), (3075, 42),
                                    (280, 42), (150, 100)])]),
        ("spools", "fan_shaft_bolts", "fastener", flange_bolts("FanShaft", (0, 0, 0), (1, 0, 0), 138, 10, 24, [(150, 1)])),
        ("spools", "booster", "machined_steel", booster()),
        ("spools", "lpt_rotor", "hot_alloy", [
            *row_ops(LPT, "R", LPT_BORE, turbine=True),
            ("revolve", "LPTDriveCone", [(2780, LPT_BORE), (2805, LPT_BORE), (2952, LP_SHAFT_R), (2925, LP_SHAFT_R)])]),
        # core spool: shaft with its forward stub, 10 HPC rotors, 2 HPT rotors
        ("spools", "hp_shaft", "dark_steel", [
            ("revolve", "HPShaft", [(1090, 80), (1090, 100), (1150, 100), (1150, HP_SHAFT_R), (2460, HP_SHAFT_R), (2460, 100),
                                    (1170, 100), (1170, 80)])]),
        ("spools", "hpc_rotor", "nozzle_alloy", row_ops(HPC, "R", HP_SHAFT_R)),
        ("spools", "hpt_rotor", "hot_alloy", row_ops(HPT, "R", HP_SHAFT_R, turbine=True)),
        ("spools", "bearings", "polished_alloy", [   # five main bearings in two sumps (Figure 3); sizes assumed
            *bearing("No1Ball", 300, 340, LP_SHAFT_R, 100, 18), *bearing("No2Roller", 815, 855, LP_SHAFT_R, 92, 20, roller=True),
            *bearing("No3Ball", 1100, 1134, 100, 130, 24), *bearing("No4Roller", 2420, 2450, LP_SHAFT_R, 100, 18, roller=True),
            *bearing("No5Roller", 3032, 3064, LP_SHAFT_R, 95, 18, roller=True)]),

        ("core_stators", "combustor", "tint_bronze", combustor()),
        ("core_stators", "hpc_stators", "machined_steel", row_ops(HPC, "S")),
        ("core_stators", "hpt_nozzles", "tint_straw", row_ops(HPT, "S", turbine=True)),
        ("core_stators", "lpt_stators", "hot_alloy", row_ops(LPT, "S", turbine=True)),

        ("core_externals", "vsv_system", "machined_steel", vsv_system()),
        ("core_externals", "clearance_control", "polished_alloy", clearance_control()),
        ("core_externals", "fuel_system", "polished_alloy", fuel_system()),

        ("accessories", "accessory_gearbox", "cast_alloy", gearbox()),
        ("accessories", "control_unit", "electronics", control_unit()),
    ]


SPEC = spec()
GROUPS = groups(SPEC)
MATERIALS = finishes(SPEC)


def parts():
    """[(label, colour, ops)] for assemble() and the native CAD builders."""
    return recipes(SPEC)


@glb("../GLB/ge_e3_turbofan.glb", tolerance=0.5, angle=8.6)
@stl("../STL/ge_e3_turbofan.stl")
@step("../STEP/ge_e3_turbofan.step")
def ge_e3_turbofan():
    return assemble(parts(), "ge_e3_turbofan", GROUPS, finishes=MATERIALS)


if __name__ == "__main__":
    ge_e3_turbofan()
