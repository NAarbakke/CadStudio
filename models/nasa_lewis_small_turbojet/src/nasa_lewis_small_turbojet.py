# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""NASA Lewis small expendable turbojet (1976-77), from its design report and published cross-section.

Sources (models/nasa_lewis_small_turbojet/profile/README.md):
  - models/nasa_lewis_small_turbojet/profile/small_expendable_turbojet_1977.pdf: Ø292 mm max, 965 mm long, 59 kg, 35 170 rpm rated.
  - models/nasa_lewis_small_turbojet/profile/TMX-3392_design_fabrication_1976.pdf (NASA TM X-3392, design and fabrication):
    Figure 1 cross-section (stations and walls read off it, x = 0 at the nose tip, ~±2 mm), Table II airfoil
    counts, Table III hub/tip chord, thickness, span and tip diameter of every row; text: two-strut inlet
    housing with the front bearing and a 5:1 gearbox in its centrebody, fuel control on top of it; welded
    4-stage blade-disk drum; casing halves split axially with threaded vane stems; annular combustor with a
    snout, perforated liners and no inner housing wall (the mainshaft is the inner boundary), 12 simplex fuel
    nozzles fed by one tube, two surface-discharge igniters; 35-vane one-piece turbine stator whose outer
    shroud runs ~25 mm past the vanes over the 57-blade rotor (tip Ø245.8); exhaust duct with three struts
    and the rear bearing housing; convergent nozzle; ball (205: 25 x 52 x 15) and roller (240: 20 x 47 x 14)
    main bearings.
  - The hardware photographs in the same report, saved as profile/figures/TMX-3392_fig*.png: Figure 3 (inlet
    housing with square as-cast pads for the fuel control and the trunnion supports), Figures 6-7 (vane stems
    and flanged lock nuts through the casing halves), Figure 9 (liner hole and slot rows, snout windows,
    fuel-nozzle holders in the firewall), Figures 10-11 (bolted turbine stub shaft), Figure 14 (oil mist lines).
Assumed: airfoil stagger, camber and twist (not tabulated), double-circular-arc sections with sharp edges
stacked radially, the 8-vane swirlers left out (their holders are modelled), the number, size and stations of
the liner holes, slots and snout windows (the photographs show the pattern, not dimensions), wall/flange
thicknesses, disk web/bore shapes, strut thickness, the fuel control envelope, pad and trunnion sizes, igniter
clocking, bearing element counts, and the routing of the fuel line and the two oil mist lines.
Axis = +X from the nose tip. Units mm.
26 parts in 7 sub-assemblies (inlet, externals, compressor, rotating_assembly, combustor, turbine, exhaust).
Assumed for appearance, not taken from the sources: every bolt circle (counts, sizes, radii) at the inlet
flange, the five casing joints, the casing split flanges, the trunnion pads and the stub shaft, edge chamfers on the castings and flanges, the bearings' corner radius, the
igniter bosses and the split of each igniter into a boss and a plug, and the finishes (lib/materials.py).
Figure 3b/c shows a stepped cover, side relief and cylindrical detail on the upper housing.
Their proportions, edge breaks and the cover screw pattern are cosmetic estimates.
Fasteners are a nut and stud end standing on a flange face; no holes are cut.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # models/, for the shared lib/

from cad import glb, step, stl
from lib.materials import finishes, groups, recipes
from lib.rocket import shell
from lib.shapes import assemble, bearing, flange_bolts, interp, tip_radius, x_half

GAP = 1.0              # rotor tip / stator hub clearance (0.4 mm at assembly, TM X-3392 p. 6)
# Compressor casing inner wall and rotor drum (x, r): Table III tip diameters and spans at the Figure 1 stations
C_OUTER = [(295, 99.2), (314, 99.2), (341, 99.4), (368, 100.2), (389, 101.2), (407, 102.1), (426, 102.9),
           (443, 103.7), (465, 104.3), (487, 104.5)]
C_HUB = [(300, 48.5), (314, 53.1), (341, 60.5), (368, 65.5), (389, 73.3), (407, 76.5), (426, 80.4), (443, 83.8),
         (465, 86.1), (475, 86.3)]
T_OUTER = [(725, 122.5), (752, 122.5), (752, 124), (800, 124)]  # vane ring shroud, then the rotor shroud
T_HUB = [(725, 81), (800, 81)]
# (name, kind, x, count, hub (chord, thick, stagger°, camber°), tip (same)): counts Table II, chord and thickness
# Table III, stations Figure 1; stagger and camber are assumed (compressor rows turn toward the axis, turbine rows away)
ROWS = [("Comp1Rotor", "R", 314, 23, (31.9, 2.7, 35, -30), (32.2, 1.3, 55, -12)),
        ("Comp1Stator", "S", 341, 28, (19.9, 1.1, -25, 30), (25.4, 2.2, -35, 26)),
        ("Comp2Rotor", "R", 368, 29, (23.7, 3.3, 35, -30), (23.7, 1.0, 55, -12)),
        ("Comp2Stator", "S", 389, 36, (17.8, 1.1, -25, 30), (20.0, 1.9, -35, 26)),
        ("Comp3Rotor", "R", 407, 36, (19.4, 1.8, 35, -28), (19.5, 0.9, 55, -12)),
        ("Comp3Stator", "S", 426, 42, (16.5, 1.3, -25, 30), (16.5, 1.8, -35, 26)),
        ("Comp4Rotor", "R", 443, 38, (18.7, 1.6, 35, -28), (18.8, 0.9, 55, -12)),
        ("Comp4Stator", "S", 465, 42, (16.8, 1.3, -25, 30), (16.8, 1.8, -35, 26)),
        ("TurbNozzle", "S", 738, 35, (29.1, 4.1, -38, -70), (21.9, 3.0, -42, -64)),  # tip thickness misprinted in Table III
        ("TurbRotor", "R", 776, 57, (21.2, 3.6, 25, 80), (18.6, 1.6, 45, 50))]
BORE = (26, 38)        # disk bore bulb, r (Figure 1 proportions)
LINER = [(724, 124.5), (700, 125), (552, 125), (545, 118), (545, 69), (552, 60), (690, 60), (715, 78.8), (724, 80.8),
         (724, 82.8), (715, 80.8), (690, 62), (554, 62), (547, 69.5), (547, 117.5), (554, 123), (700, 123), (724, 122.5)]
HOUSING = [(487, 104.5), (500, 110), (540, 127), (580, 140), (600, 143), (645, 143), (700, 131), (728, 128)]
EXHAUST = [(800, 124), (815, 128), (835, 130), (870, 122), (925, 100)]          # duct inner wall
CENTREBODY = [(805, 80), (835, 70), (870, 52), (930, 27), (952, 12), (958, 0)]  # tail cone outer surface
X_AXIS, BEVEL = (1, 0, 0), ((0, 0, 0), (1, 0, 0), True)   # lathe arguments: on the engine axis, corners chamfered
SPLIT_BOLTS = (320, 365, 407.5, 445.5)   # x of the casing split-flange bolts (assumed), clear of the vane lock nuts
CLOCK = 11.25          # bolt circles next to the casing split flanges (at ±Z) are turned clear of them


def bolts(name, r, size, n, faces, angle=0):
    """flange_bolts() on the engine axis."""
    return flange_bolts(name, (0, 0, 0), X_AXIS, r, size, n, faces, angle)


def row(name, kind, x, n, hub_sec, tip_sec, outer, hub):
    """Cambered blades ruled through hub, mid and tip sections; rotor roots sink into the drum, stator tips reach the casing."""
    dx = max(x_half(*hub_sec[:3]), x_half(*tip_sec[:3]))
    r_out = min(interp(outer, x - dx), interp(outer, x + dx))
    if kind == "R":
        root, tip = min(interp(hub, x - dx), interp(hub, x + dx)) - 2, tip_radius(r_out - GAP, *tip_sec[:3])
    else:
        root, tip = max(interp(hub, x - dx), interp(hub, x + dx)) + GAP, tip_radius(r_out, *tip_sec[:3])
    return ("blades", name, x, [(root + (tip - root) * k / 2, *(h + (t - h) * k / 2 for h, t in zip(hub_sec, tip_sec)))
                              for k in range(3)], n)


def rows(kind, outer, hub, names):
    return [row(*r, outer, hub) for r in ROWS if r[1] == kind and r[0].startswith(names)]


def disk(name, x, hub_sec, tip_sec):
    """Blade-disk rim under the drum line, a web and a bore bulb (stages 2-4; stage 1 is the front hub)."""
    dx = max(x_half(*hub_sec[:3]), x_half(*tip_sec[:3])) + 1
    rim = min(interp(C_HUB, x - dx), interp(C_HUB, x + dx)) - 6
    return ("revolve", f"{name}Disk", [(x - 7, BORE[0]), (x + 7, BORE[0]), (x + 7, BORE[1]), (x + 2.5, BORE[1]),
                                       (x + 2.5, rim), (x + dx, rim), (x + dx, interp(C_HUB, x + dx)),
                                       (x - dx, interp(C_HUB, x - dx)), (x - dx, rim), (x - 2.5, rim),
                                       (x - 2.5, BORE[1]), (x - 7, BORE[1])])


def rotor():
    """Welded drum: front hub + stub shaft, disks 2-4, rear cone, hollow mainshaft, turbine disk + rear stub shaft."""
    drum = [(x, r) for x, r in C_HUB]
    return [("revolve", "FrontHub", [(255, 0), (255, 12.5), (290, 12.5), (298, 30), (300, 48.5), (328, 56.8),
                                     (333, 40), (333, 0)]),
            ("revolve", "Drum", drum + [(x, r - 3) for x, r in reversed(drum)]),
            *[disk(r[0], r[2], r[4], r[5]) for r in ROWS if r[1] == "R" and r[0] in ("Comp2Rotor", "Comp3Rotor", "Comp4Rotor")],
            ("revolve", "MainShaft", [(458, 86.1), (472, 86.3), (497, 55), (752, 55), (752, 49), (490, 49), (458, 82)]),
            ("revolve", "TurbineDisk", [(752, 0), (752, 60), (765, 70), (765, 81), (787, 81), (787, 70), (800, 60),
                                        (800, 10), (856, 10), (856, 0)]),
            ("lathe", "StubShaftFlange", [(800, 10), (800, 38), (803, 38), (803, 10)], 1, *BEVEL),  # bolted stub shaft (Figure 10)
            *rows("R", C_OUTER, C_HUB, "Comp"), *rows("R", T_OUTER, T_HUB, "Turb")]


def control_housing():
    """Exterior relief on the previously plain box, after TM X-3392 Figure 3."""
    ops = [("box", "ControlBody", (285, 162.5, 0), (200, 41, 98))]
    for side, sign in (("Near", 1), ("Far", -1)):
        # Bevel the longitudinal edges but keep the original flat mounting face.
        for edge, y in (("Base", 142), ("Shoulder", 183)):
            ops.append(("cut_box", f"{side}{edge}", (285, y, sign * 49), (210, 6, 6), (45, 0, 0)))
        ops += [("cut_box", f"{side}Panel", (302, 163, sign * 49), (102, 26, 7)),
                ("lathe", f"{side}Relief", [(0, 0), (0, 10), (9, 10), (9, 8), (78, 8),
                                             (78, 6), (86, 6), (86, 0)], 1.1, (259, 163, sign * 46))]
    return ops + [
        ("box", "CoverLand", (285, 183.5, 0), (192, 2, 88)),
        ("box", "CoverPlate", (285, 185.25, 0), (198, 1.5, 94)),
        ("pin_row", "NearCoverHeads", (197, 187, 40), (88, 0, 0), 3, (0, 1, 0), 6, 2.4),
        ("pin_row", "FarCoverHeads", (197, 187, -40), (88, 0, 0), 3, (0, 1, 0), 6, 2.4),
        ("axial_pins", "PumpHousing", 405, 160, 34, 60, 1),
        ("axial_pins", "GovernorCap", 170, 164, 26, 30, 1),
        ("box", "ValveBlock", (300, 191, 20), (80, 10, 32)),
        ("pins", "SpeedSelector", 240, 186, 198, 16, 1)]


def spec():
    """[(sub-assembly, part label, finish, ops)]: one entry per part (see lib/shapes.py for the op format)."""
    stators = [r for r in ROWS if r[1] == "S" and r[0].startswith("Comp")]
    exhaust_out = [(x, r + 5) for x, r in EXHAUST]
    return [
        ("inlet", "nose_cone", "dark_steel", [("spline", "NoseCone", [(3, 0), (10, 15), (25, 28), (50, 40), (80, 46), (110, 48)])]),
        ("inlet", "inlet_housing", "cast_alloy", [  # one casting: shell, two struts, centrebody with gearbox and front bearing
            ("lathe", "InletShell", [(140, 101), (140, 124), (148, 124), (148, 130), (262, 130), (268, 112),
                                     (295, 112), (295, 99.2), (148, 101)], 2, *BEVEL),
            ("revolve", "Centrebody", [(110, 42), (294, 42), (294, 48), (110, 48)]),
            ("ring", "InletStruts", 205, 45, 103, 114, 20, 2, 0),  # two struts (vibration, p. 5), x 148-262
            ("lathe", "Gearbox", [(150, 0), (250, 0), (250, 36), (155, 36), (155, 42), (150, 42)], 2, *BEVEL),  # 5:1 fuel-pump drive
            ("lathe", "FrontBearingHousing", [(262, 26), (290, 26), (290, 42), (286, 42), (286, 34), (262, 34)], 1.5, *BEVEL),
            # square as-cast mounting pads (Figure 3 photographs): fuel control on top, a trunnion support each side
            ("box", "FuelControlBoss", (205, 135, 0), (60, 14, 60)),
            ("cut_pins", "QuillShaftBore", 205, 100, 145, 14, 1),   # the quill shaft to the gearbox runs down the upper strut
            ("box", "TrunnionPadLeft", (205, 0, -135), (60, 60, 14)), ("box", "TrunnionPadRight", (205, 0, 135), (60, 60, 14)),
            ("pins", "TrunnionPins", 205, 140, 152, 20, 2, 90)]),
        ("inlet", "trunnion_pad_bolts", "fastener",
         flange_bolts("TrunnionPad", (205, 0, 0), (0, 0, 1), 31.1, 4, 4, [(142, 1), (-142, -1)], 45)),
        ("inlet", "inlet_flange_bolts", "fastener", bolts("InletFlange", 113, 4, 12, [(140, -1)])),
        ("inlet", "fuel_control", "dark_steel", control_housing()),
        ("externals", "oil_mist_lines", "polished_alloy", [   # Figure 14: oil mist to the gearbox up the lower strut, and aft to the rear bearing
            ("sweep", "FrontOilMist", [(205, -130, 0), (205, -165, 0), (262, -165, 0)], 6, 12),
            ("sweep", "RearOilMist", [(262, -165, 0), (852, -165, 0), (852, -131.6, 0)], 6, 12)]),
        ("externals", "fuel_line", "polished_alloy", [   # the single tube feeding the manifold (p. 9); routing assumed
            ("sweep", "FuelLine", [(435, 160, 0), (512, 160, 0), (512, 117.6, 0)], 5, 12)]),
        ("inlet", "inlet_joint_bolts", "fastener", bolts("InletJoint", 117, 4, 16, [(295, -1), (302, 1)], CLOCK)),

        ("compressor", "compressor_casing", "machined_steel", [  # halves split axially; vane stems threaded through with lock nuts
            ("lathe", "CompCasing", C_OUTER + [(487, 124), (480, 124), (480, 110), (302, 110), (302, 124), (295, 124)], 1.5, *BEVEL),
            ("ring", "SplitFlanges", 391, 108, 120, 178, 10, 2, 0, 90),
            # Figure 6/7 photographs: every vane has a threaded stem through the casing with a flanged lock nut
            *[op for name, _, x, n, *_ in stators for op in (("radial_hex", f"{name}Nuts", x, 109, 114.5, 7, n),
                                                             ("pins", f"{name}Stems", x, 109, 117, 4, n))]]),
        ("compressor", "casing_split_bolts", "fastener", [   # bolts through the two axial split flanges, between the vane rows
            op for x in SPLIT_BOLTS for op in flange_bolts(f"Split{x}", (x, 0, 0), (0, 1, 0), 114, 4, 2, [(5, 1), (-5, -1)], 90)]),
        ("compressor", "compressor_stators", "machined_steel", rows("S", C_OUTER, C_HUB, "Comp")),
        ("compressor", "compressor_joint_bolts", "fastener", bolts("CompressorJoint", 117, 4, 16, [(480, -1), (494, 1)], CLOCK)),

        ("rotating_assembly", "rotor", "nozzle_alloy", rotor()),
        ("rotating_assembly", "bearings", "polished_alloy", [   # races with their balls and rollers (element counts assumed)
            *bearing("FrontBearing", 268, 283, 12.5, 26, 9),                 # 205 ball, 25 x 52 x 15
            *bearing("RearBearing", 841, 855, 10, 23.5, 11, roller=True)]),  # 240 roller, 20 x 47 x 14
        ("rotating_assembly", "stub_shaft_bolts", "fastener", bolts("StubShaft", 28, 4, 6, [(803, 1)])),  # Figure 10/11 photographs

        ("combustor", "combustor_housing", "nozzle_alloy", [  # hydroformed sheet shell, flanges, two igniter bosses
            ("revolve", "Housing", HOUSING + [(x, r + 2) for x, r in reversed(HOUSING)]),
            ("lathe", "HousingFwdFlange", [(487, 106.5), (494, 106.5), (494, 124), (487, 124)], 1, *BEVEL),
            ("lathe", "HousingAftFlange", [(721, 130), (728, 130), (728, 146), (721, 146)], 1, *BEVEL),
            ("pins", "IgniterBosses", 570, 125, 143, 18, 2, 90)]),
        ("combustor", "igniters", "dark_steel", [("pins", "Igniters", 570, 143, 150, 9, 2, 90)]),  # surface-discharge plugs
        ("combustor", "combustor_liner", "tint_bronze", [  # liner with dome, snout, fuel manifold and 12 simplex nozzles
            ("revolve", "Liner", LINER),
            # Figure 9 photographs: rows of round holes and rectangular dilution slots through both liners
            ("cut_pins", "OuterCoolingHoles1", 566, 119, 128, 2.5, 36), ("cut_pins", "OuterPrimaryHoles", 590, 119, 128, 8, 24, 7.5),
            ("cut_pins", "OuterCoolingHoles2", 618, 119, 128, 2.5, 36), ("cut_ring", "OuterDilutionSlots", 652, 119, 128, 16, 8, 24, 0),
            ("cut_pins", "OuterCoolingHoles3", 684, 119, 128, 2.5, 36),
            ("cut_pins", "InnerPrimaryHoles", 590, 57, 65, 6, 18, 10), ("cut_ring", "InnerDilutionSlots", 652, 57, 65, 12, 6, 18, 0),
            ("revolve", "Snout", [(480, 98), (547, 119), (547, 116.5), (484, 98), (547, 71.5), (547, 69)]),
            ("cut_ring", "SnoutWindows", 528, 106, 121, 12, 14, 16, 0, 11.25),   # air windows round the snout (Figure 9b)
            ("axial_pins", "SwirlerHolders", 551, 93, 19, 9, 12),               # fuel-nozzle holder and swirler cups in the firewall
            ("cut_axial_pins", "SwirlerBores", 549, 93, 12.5, 16, 12),
            ("torus", "FuelManifold", 512, 93, 4),
            ("axial_pins", "FuelNozzles", 530, 93, 8, 30, 12),
            ("pins", "FuelFeed", 512, 95, 113, 6, 1)]),
        ("combustor", "housing_aft_bolts", "fastener", bolts("HousingAft", 138, 4, 24, [(721, -1)])),

        ("turbine", "turbine_nozzle", "tint_straw", [  # one-piece 360° casting: vanes between shrouds, outer shroud over the rotor
            ("revolve", "InnerShroud", [(725, 79), (752, 79), (752, 82.8), (725, 82.8)]),
            ("revolve", "OuterShroud", [(725, 122.5), (752, 122.5), (752, 124), (800, 124), (800, 128), (725, 128)]),
            *[("blades", name, x, [(s[0] - 2 if i == 0 else s[0] + 2 if i == 2 else s[0], *s[1:])
                                 for i, s in enumerate(sections)], n)
              for _, name, x, sections, n in rows("S", T_OUTER, T_HUB, "Turb")]]),  # roots and tips sunk into the shrouds
        ("turbine", "turbine_casing", "hot_alloy", [
            ("lathe", "TurbCasing", [(728, 128), (800, 128), (800, 143), (745, 143), (745, 146), (728, 146)], 1, *BEVEL)]),

        ("exhaust", "exhaust_casing", "hot_alloy", [  # cast duct with its two flanges
            ("revolve", "ExhaustDuct", EXHAUST + list(reversed(exhaust_out))),
            ("lathe", "DuctFwdFlange", [(800, 129), (808, 129), (808, 143), (800, 143)], 1, *BEVEL),
            ("lathe", "DuctAftFlange", [(918, 103), (925, 100.5), (925, 115), (918, 115)], 1, *BEVEL)]),
        ("exhaust", "exhaust_fwd_bolts", "fastener", bolts("ExhaustFwd", 137, 3.5, 24, [(808, 1)])),
        ("exhaust", "exhaust_nozzle", "nozzle_alloy", [
            ("lathe", "Nozzle", [(925, 100), (965, 84), (965, 86), (931, 99.6), (931, 115), (925, 115)], 0.6, *BEVEL)]),
        ("exhaust", "nozzle_joint_bolts", "fastener", bolts("NozzleJoint", 108, 3.5, 20, [(931, 1)])),
        ("exhaust", "tail_cone", "hot_alloy", [  # three airfoil struts and the rear bearing housing on the tail cone
            ("revolve", "TailCone", shell(CENTREBODY, 3)),
            ("revolve", "RearBearingHousing", [(832, 23.5), (862, 23.5), (862, 54), (857, 57), (857, 30), (832, 30)]),
            ("fins", "ExhaustStruts", [(834.5, 50), (869.5, 45), *[(x, tip_radius(interp(EXHAUST, x), 0, 8, 0) - 0.2)
                                                                   for x in (869.5, 834.5)]], 8, 3)]),
    ]


SPEC = spec()
GROUPS = groups(SPEC)
MATERIALS = finishes(SPEC)


def parts():
    """[(label, colour, ops)] for assemble() and the native CAD builders."""
    return recipes(SPEC)


@glb("../GLB/nasa_lewis_small_turbojet.glb", tolerance=0.5, angle=8.6)
@stl("../STL/nasa_lewis_small_turbojet.stl")
@step("../STEP/nasa_lewis_small_turbojet.step")
def nasa_lewis_small_turbojet():
    return assemble(parts(), "nasa_lewis_small_turbojet", GROUPS, finishes=MATERIALS)


if __name__ == "__main__":
    nasa_lewis_small_turbojet()
