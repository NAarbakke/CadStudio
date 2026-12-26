# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""SS-27 Mod 2 (RS-24 Yars): cutaway display model, as reconstructed from open sources.

The 2nd and 3rd stages are the Oreshnik's 1st and 2nd: this script takes them, the front section and their markings from
models/oreshnik/src/oreshnik.py part by part and adds what stands behind them (interstage and first stage) and two features
seen in photographs. A change there therefore reaches both models. The earlier model of this name was the Topol-M (Mod 1), outside only.

Sources (models/oreshnik/profile/, see also models/ss_27/profile/README.md):
  - Luftlage, "The missile that came in from the cold" (2026), article/fig08: side view of the "RS-24 Yars baseline"
    above the Oreshnik built from its 2nd and 3rd stages, both to one scale. Every joint the two share stands at the same
    station from the tip; those joints give the scale used here, 19.758 mm/px, with 7 mm left over at most.
  - references/START MOU 1998 Annex F, Topol-M: 1st stage Ø1.86 m and 8.04 m long, 2nd Ø1.61 m, 3rd Ø1.58 m. In fig08 the
    first stage is 1.154 times as wide as the 2nd, which gives the same Ø1.86 m.
  - CSIS Missile Threat, RS-24: three stages, three reentry vehicles, 22.5 m. The drawing gives 21.56 m, which is kept,
    because at 22.5 m the upper stages would no longer be the Oreshnik's.
Stations (fig08 px -> mm from the tip at px 1658.1): thin silver lines at px 1065.3 (11713, the Oreshnik's skirt line),
993.6 (13130), 959.4 (13805), 945.3 (14084) and 640.0 (20116); the body widens in a straight taper between the first two;
olive from 13130 to 13805 and from 20116 to the body end at px 577.9 (21343); nozzle exit px 566.9 (21560), Ø1.565 m,
its rim opening by about 6 deg. Five launch photographs, each fitted to these stations, agree within 50 mm.
Only in photographs (profile README, "Measured from the photographs"): a red stripe along the first stage's case, 35 deg wide,
and a rounded fitting on the fairing with a pale rim, 100 mm proud at 1385 mm, which the Topol-M does not show. The stripe
stands 115 deg from the fitting; the fitting's place comes from the port and the marks beside it, good to about 10 deg.
Reading (as on the Oreshnik, no source says so): 11740-13107 interstage, carried by the first stage as the Oreshnik's
lower stage carries its own; 13805 and 20116 joints of the case with its skirts; 14084 front end of its cylinder.
Parts (57 in 7 sub-assemblies): nose_section, instrument_compartment, post_boost_vehicle and exterior_markings as on the
Oreshnik, with fairing_fitting, its rim and stage1_stripe added and the fairing's triangles cleared round the fitting;
third_stage and second_stage are its second_stage and first_stage without the aft skirt; first_stage has the interstage,
forward and aft skirts, joint rings, case, closure ring, grain, igniter, nozzle flange, nozzle, bolt circles and skin screws.
Assumed (no source gives them): everything the Oreshnik script lists as assumed; inside the first stage the same simple
placeholders at its size: wall 15 mm, dome depth 520 mm (the stage then measures 8.0 m), plain cylindrical grain, nozzle
throat and bell shape; joint frames, 40 x M14 bolt circles, 48-head screw rows, and rings 45 mm wide standing 4 mm proud;
the outline of the fitting between its measured ends, width and height, and what it is for, which no source says.
The payload is a placeholder too: three plain cones, where the Oreshnik has six.
Axis = +X from the tip, +Y up in fig08, whose viewer stands at -Z. Units mm.
"""
import re
import sys
from math import cos, pi, radians, sin
from pathlib import Path

MODELS = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(MODELS), str(MODELS / "oreshnik/src")]  # the shared lib/, and the model it shares its stages with

import oreshnik as ore
from cad import glb, step, stl
from lib.materials import finishes, groups, recipes
from lib.rocket import motor, tube
from lib.shapes import assemble

R, T = 930.0, ore.T    # Ø1.86 m: first stage (START MOU); wall as on the Oreshnik
LENGTH = 21560.0
TAPER = 13107.0        # end of the interstage; its silver line stands just behind it
FWD_JOINT = 13805.0    # forward skirt / case (fig08 px 959.4)
CASE_FWD = 14084.0     # front end of the case's cylinder (px 945.3)
CASE_AFT = 20000.0     # aft end of its cylinder: the dome is then clear of the aft skirt
AFT_JOINT = 20116.0    # case / aft skirt (px 640.0)
BODY_END = 21343.0     # aft skirt end, nozzle exit visible behind it (px 577.9)
THROAT, EXIT = (20700, 230), (LENGTH, 767)
JOINT_R, JOINT_N = 880.0, 40  # bolt circles on the first stage's joint frames
# from the photographs; elevations as in the Oreshnik script: above the horizontal of the side fig08 shows
FITTING, FITTING_TOP, FITTING_E = (1200.0, 1520.0), (1385.0, 100.0), 22.0  # ends, highest point (x, height), elevation
FITTING_W, STRIPE_W, STRIPE_E = 130.0, 35.0, FITTING_E - 115               # width in mm; width in degrees

STAGE1 = motor("S1", xe0=CASE_FWD, xe1=CASE_AFT, r=R, t=T, a=520, port_fwd=170, port_aft=350, bore=350,
               throat=THROAT, exit=EXIT, t_nozzle=T, skirts=[(FWD_JOINT, CASE_FWD), (CASE_AFT, AFT_JOINT)])
CLOSURE, CLOSURE_BOLTS = ore.closure("S1Closure", STAGE1, "fwd")
FLANGE, FLANGE_BOLTS = ore.closure("S1NozzleFlange", STAGE1, "aft", THROAT)

GROUP = {"second_stage": "third_stage", "first_stage": "second_stage"}  # Oreshnik sub-assembly -> here
# the Oreshnik's tail, behind the skirt joint of the 2nd stage: op names in its script
NOT_SHARED = {"AftSkirt", "AftSkirtRing", "S1SkirtNuts1", "S1SkirtStuds1", "S1Screws2", "S1Screws3"}


def shared():
    """The Oreshnik's parts without its tail, its two stages counted one higher."""
    up = lambda name: re.sub(r"^(stage|S)([12])", lambda m: m[1] + str(int(m[2]) + 1), name)
    out, left_out = [], set()
    for group, label, finish, ops in ore.spec():
        left_out |= {op[1] for op in ops} & NOT_SHARED
        ops = [(op[0], up(op[1]), *op[2:]) for op in ops if op[1] not in NOT_SHARED]
        if label == "payload":
            ops = [(*op[:-1], 3) if op[1] == "PayloadCones" else op for op in ops]
        if label == "fairing_tiles":
            ops = ops + [("cut_tiles", "FittingGap", ore.nose_layer(1150, 1570, -1.0, 3.0), stadium(17), 1, FITTING_E - 90)]
        label = {"first_stage_joint_bolts": "second_stage_joint_bolts", "skirt_joint_ring": "stage2_skirt_ring"}.get(label, up(label))
        if ops:
            out.append((GROUP.get(group, group), label, finish, ops))
    assert left_out == NOT_SHARED, f"no longer in oreshnik.py: {NOT_SHARED - left_out}"
    return out


def stadium(out=0.0, n=8):
    """Outline of the fairing fitting seen from outside, `out` mm larger all round."""
    (x0, x1), r = FITTING, FITTING_W / 2 + out
    ends = (x1 + out - r, 0.0), (x0 - out + r, pi)
    return [(x + r * cos(a), r * sin(a)) for x, turn in ends for a in (turn - pi / 2 + pi * i / n for i in range(n + 1))]


def fitting():
    """Rounded body standing on the fairing, and the pale rim round its foot."""
    (x0, x1), (xt, h) = FITTING, FITTING_TOP
    foot = ore.nose_layer(x0, x1, 0.0, 6.0)
    (_, a, _, b), rest = foot[0], foot[1:]
    body = [("arc", a, (xt, ore.nose_r(xt) + h), b), *rest]
    angle = FITTING_E - 90
    return [("fairing_fitting", "case_black", [("tiles", "FairingFitting", body, stadium(), 1, angle)]),
            ("fairing_fitting_rim", "marking_pale", [
                ("tiles", "FittingRim", ore.nose_layer(1150, 1570, 0.0, 3.0), stadium(14), 1, angle),
                ("cut_tiles", "FittingRimOpening", ore.nose_layer(1140, 1580, -1.0, 4.0), stadium(1), 1, angle)])]


def stripe():
    """Red stripe between the rings at the two ends of the case's cylinder; 3 mm thick, or the case's mesh shows through it."""
    x0, x1 = CASE_FWD + 28, AFT_JOINT - 28
    pts = [(x0, R), (x1, R), (x1, R + 3), (x0, R + 3)]
    layer = [("line", p, q) for p, q in zip(pts, pts[1:] + pts[:1])]
    return ("stage1_stripe", "stripe_signal", [
        ("tiles", "Stage1Stripe", layer, ore.box(x0, x1, R * sin(radians(STRIPE_W / 2))), 1, STRIPE_E - 90)])


def ring(name, x):
    """Thin silver line of fig08, 45 mm wide, centred on x."""
    return ("lathe", name, [(x - 22.5, R), (x + 22.5, R), (x + 22.5, R + 4), (x - 22.5, R + 4)], 1.0, *ore.X_AXIS, True)


def first_stage():
    case = STAGE1["case"][:1] + ore.lathed(STAGE1["case"][1:], 2.0, True)
    parts = [
        ("interstage", "case_black", [  # fig08: straight taper Ø1.61 -> Ø1.86 behind the 2nd stage
            ("lathe", "Interstage", [(ore.SKIRT, ore.R - T), (TAPER, R - T), (TAPER, R), (ore.SKIRT, ore.R)], 2.0, *ore.X_AXIS, True),
            ore.frame("InterstageAftFrame", TAPER - 60, TAPER, 855, R - T + 2)]),
        ("forward_skirt", "launch_olive_dark", [
            ("lathe", "ForwardSkirt", tube(TAPER, FWD_JOINT, R, T), 2.0, *ore.X_AXIS, True),
            ore.frame("ForwardSkirtRing", TAPER, TAPER + 60, 855, R - T + 1)]),
        ("stage1_joint_rings", "polished_alloy",
         [ring(f"JointRing{i + 1}", x) for i, x in enumerate((TAPER + 23, FWD_JOINT, CASE_FWD, AFT_JOINT))]),
        ("stage1_case", "case_black", case),
        ("stage1_closure", "tint_bronze", CLOSURE),
        ("stage1_closure_bolts", "fastener", CLOSURE_BOLTS),
        ("stage1_grain", "propellant", STAGE1["grain"]),
        ("stage1_igniter", "brass", ore.lathed(STAGE1["igniter"], 4.0)),
        ("stage1_nozzle_flange", "cast_alloy", FLANGE),
        ("stage1_nozzle_flange_bolts", "fastener", FLANGE_BOLTS),
        ("stage1_nozzle", "graphite", ore.nozzle("S1", STAGE1, THROAT, EXIT, 42, 6)),
        ("aft_skirt", "launch_olive_dark", [
            ("lathe", "AftSkirt", tube(AFT_JOINT, BODY_END, R, T), 2.0, *ore.X_AXIS, True),
            ore.frame("AftSkirtRing", BODY_END - 60, BODY_END, 855, R - T + 1)]),
        ("first_stage_joint_bolts", "fastener",
         ore.bolts("S1Joint", JOINT_R, JOINT_N, (TAPER - 60, -1), (TAPER + 60, 1))
         + ore.bolts("S1AftSkirt", JOINT_R, JOINT_N, (BODY_END - 60, -1))),
        ("stage1_skin_screws", "dark_steel",
         ore.screws("S1Screws", R, TAPER + 75, FWD_JOINT - 50, FWD_JOINT + 50, AFT_JOINT + 50, BODY_END - 30)),
    ]
    return [("first_stage", *part) for part in parts]


def spec():
    """[(sub-assembly, part label, finish, ops)] from the nose aft; the markings stay last."""
    parts = shared()
    marks = [p for p in parts if p[0] == "exterior_markings"]
    body = [p for p in parts if p not in marks]
    at = [p[1] for p in body].index("fairing_tiles") + 1
    body[at:at] = [("nose_section", *p) for p in fitting()]
    return body + first_stage() + marks + [("exterior_markings", *stripe())]


SPEC = spec()
GROUPS = groups(SPEC)
MATERIALS = finishes(SPEC)


def parts():
    """[(label, colour, ops)] for assemble() and the native CAD builders."""
    return recipes(SPEC)


@glb("../GLB/ss_27.glb", tolerance=1.0, angle=14.3)
@stl("../STL/ss_27.stl")
@step("../STEP/ss_27.step")
def ss_27():
    return assemble(parts(), "ss_27", GROUPS, finishes=MATERIALS)


if __name__ == "__main__":
    ss_27()
