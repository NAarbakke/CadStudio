# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Electrical equipment in the jet wing: batteries, engine interfaces, control box, wiring. Wing frame, mm.

Not documented for this wing; everything here is assumed. JetCat's engines each need a battery and a ground support or interface box, so two
of each lie behind the rear spar on both sides; one control box sits in the centre section and joins the cable to the pilot's throttle.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "jet_wing")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import jet_wing_frame  # noqa: F401  (first: it puts every component's folder on the path)

import build123d as bd
import wing_shape as w
from cad import glb, step, stl
from jet_wing_frame import component, sided
from lib.shapes import sweep
from wing_ports import PORTS, seat
from wing_structure import CABLE_Y, RIB_T, RIBS, SPARS, holes

S_BOX, S_BUS = 0.752, 0.80                      # shares of the chord: boxes behind the rear spar, wiring through the ribs' rear holes


def tray(y, s, size, dz=0.0, lift=0.0):
    """Box on the mean line at (y, s), turned to lie along the wing."""
    x, z = w._line(y, s, 0)
    _, z1 = w._line(y, s + 0.05, 0)
    x1, _ = w._line(y, s + 0.05, 0)
    tilt = bd.Rot(0, -57.2958 * (z1 - z) / (x1 - x), 0)
    return bd.Pos(x, y, z + dz) * tilt * bd.Pos(0, 0, lift) * bd.fillet(bd.Box(*size).edges().filter_by(bd.Axis.Z), 3.0)


BATTERIES = [(388.0, S_BOX - 0.018, (42.0, 104.0, 26.0)), (614.0, S_BOX - 0.012, (38.0, 104.0, 24.0))]        # y, share, size
INTERFACES = [(y, S_BOX - 0.012, (34.0, 60.0, 18.0)) for y in (502.0, 750.0)]
CONTROL = (0.0, 0.76, (90.0, 104.0, 40.0))


def batteries():
    return [tray(*b) for b in BATTERIES]


def interfaces():
    return [tray(*b) for b in INTERFACES]


def shelf(y, s, size):
    """Sheet under a box, from the rear spar's web to the box's far edge."""
    x, z = w._line(y, s, 0)
    x1, z1 = w._line(y, s + 0.05, 0)
    tilt = bd.Rot(0, -57.2958 * (z1 - z) / (x1 - x), 0)
    plate = bd.Pos(x, y, z) * tilt * bd.Pos(-40, 0, -size[2] / 2 - 0.82) * bd.Box(size[0] + 80, size[1], 1.6)
    share, t = SPARS["rear_spar"]
    web = w.slab(share, t, -w.Y_ROOT, w.Y_ROOT) if y == 0 else w.slab(share, t, w.Y_ROOT, w.Y_TIP)
    return max((plate - web).solids(), key=lambda piece: piece.center().X)


def shelves():
    return [shelf(*b) for b in BATTERIES + INTERFACES]


def loom_grommets():
    """Rubber discs that hold the loom in the ribs' holes."""
    loom = sweep(run(), 9.02, 20.0)
    return [holes(y, (S_BUS,))[0] & bd.Pos(0, y, 0) * bd.Box(3000, RIB_T, 1000) - loom for y in RIBS if LOOM[0] < y < LOOM[1]]


def labels():
    """Yellow plates on the batteries."""
    return [tray(388.0, S_BOX - 0.018, (30.0, 70.0, 0.4), lift=13.2), tray(614.0, S_BOX - 0.012, (28.0, 70.0, 0.4), lift=12.2)]


LOOM = (268.0, 760.0)


def run():
    return [(w._line(y, S_BUS, 0)[0], y, sum(w._line(y, S_BUS, k)[1] for k in (-1, 1)) / 2) for y in LOOM]


def wire_run():
    """Main loom along the rear holes of the ribs, from the root to the outer interface box."""
    return sweep(run(), 9.0, 20.0)


def engine_cables():
    """Two cables from the interface box forward past the spars and down through the port above the engines."""
    x, z = PORTS["cable_port"][1], w.z_at(PORTS["cable_port"][1], CABLE_Y, -1)
    out = []
    for d in (-4.0, 4.0):
        line = [(*[w._line(CABLE_Y, s, 0)[0]], CABLE_Y + d, w._line(CABLE_Y, s, 0)[1]) for s in (0.7215, 0.52, 0.36, 0.20)]
        out.append(sweep(line + [(x, CABLE_Y + d, line[-1][2]), (x, CABLE_Y + d, z - 12.0)], 6.5, 14.0))
    return out


def grommet():
    _, x, y, r = PORTS["cable_port"]
    z = w.z_at(x, y, -1)
    ring = seat("cable_port") * (bd.Pos(0, 0, 1.4) * bd.Cylinder(r + 4, 2.4) + bd.Pos(0, 0, -1.0) * bd.Cylinder(r - 0.05, 7))
    return ring - [bd.Pos(x, y + d, z) * bd.Cylinder(3.3, 40) for d in (-4.0, 4.0)]


SIDE = [("electrics", "engine_batteries", "satin_black", [("part", "Batteries", batteries)]), ("electrics", "battery_labels", "trim_yellow", [("part", "Labels", labels)]),
        ("electrics", "engine_interfaces", "electronics", [("part", "Boxes", interfaces)]), ("electrics", "main_loom", "satin_black", [("part", "Loom", wire_run)]),
        ("electrics", "equipment_shelves", "anodised_alu", [("part", "Shelves", shelves)]), ("electrics", "loom_grommets", "nylon_black", [("part", "Grommets", loom_grommets)]),
        ("electrics", "engine_cables", "satin_black", [("part", "Cables", engine_cables)]), ("electrics", "cable_grommet", "nylon_black", [("part", "Grommet", grommet)])]
SPEC = [(f"{side}_{g}", label, f, ops) for side in ("right", "left") for g, label, f, ops in sided(SIDE, side)]
SPEC += [("centre_electrics", "control_box", "electronics", [("part", "Box", tray, *CONTROL)]), ("centre_electrics", "control_box_shelf", "anodised_alu", [("part", "Shelf", shelf, *CONTROL)]),
         ("centre_electrics", "control_box_lid", "anodised_alu", [("part", "Lid", tray, 0.0, 0.76, (86.0, 100.0, 1.5), 0.0, 20.75)])]
REPEATS = {}


@glb("../GLB/wing_electronics.glb", tolerance=0.3, angle=10)
@stl("../STL/wing_electronics.stl")
@step("../STEP/wing_electronics.step")
def wing_electronics():
    return component("electronics", SPEC, REPEATS)


if __name__ == "__main__":
    wing_electronics()
