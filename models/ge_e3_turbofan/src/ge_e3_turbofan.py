# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""GE/NASA Energy Efficient Engine (E3) flight propulsion system: two-spool, long-duct mixed-flow turbofan.

Built from NASA's design reports, module by module. Axis = +X, x = 0 at the fan leading edge, +Y up, mm. Every blade, vane,
bolt and bearing element is a part of its own; rows are named <part>_001, _002, ...

  e3_data.py     numbers transcribed from the reports: airfoil tables, counts, gas path, bearings
  e3_fan.py      fan, quarter-stage booster, splitter island, fan frame, sumps, bearings, shafts
  e3_hpc.py      ten-stage compressor: rotor drum and disks, casings, vanes, variable-vane levers and rings
  e3_hot.py      diffuser, double-annular combustor, fuel system, two-stage HP turbine
  e3_lpt.py      five-stage LP turbine, rear frame, mixer, plug
  e3_nacelle.py  inlet, fan cowl, cascade reverser, tailpipe, core cowl, pylon stub, gearbox and accessories

What is measured and how well:
  - airfoils (chord, stagger, inlet and exit angles, thickness, by height): the design tables of CR-165148 (fan),
    CR-165558 (compressor), CR-167955 (HP turbine) and CR-167956 (LP turbine). Counts are theirs too. The section between
    these numbers is a standard one (circular-arc or two-part camber line with a rounded edge), not the coordinate lists;
  - gas path: the reports' tables at the blade edges, +-1 to 2 mm; elsewhere read from Figures 3 and 20 of CR-168211;
  - disks, drums, casings, frames, combustor and nacelle: read from the cross-sections in those reports, about
    +-3 mm in the core and +-10 mm on the nacelle; bearing sizes and element counts: CR-167871;
  - nacelle: 2489 mm largest and 1590 mm nozzle diameter from Table I of CR-165562. Its length follows the final drawing
    (CR-168211 Figure 3), 6266 mm; Table I of 1981 gave 6033 mm for an earlier nacelle.

Assumed, because the sources do not give it: vanes per cast segment, bolt sizes and counts, slot and fir-tree details,
swirl cup and nozzle interiors, shaft splines (left out), seal tooth sizes, reverser door links, accessory shapes, control
unit. Film-cooling holes and the blades' inner cooling passages are left out. Variable vanes are the inlet guide vanes and
stators 1 to 6, as on the tested engine. Running clearances are the cold ones drawn, 0.5 to 1.5 mm. Finishes are from
lib/materials.py.
"""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[2]), str(Path(__file__).resolve().parent)]  # models/ (lib/) and the e3_ modules

from cad import glb, step, stl

import e3_fan
import e3_hot
import e3_hpc
import e3_lpt
import e3_nacelle
from e3_nacelle import NAC_MAX_R  # noqa: F401  (used by tests)
from lib.materials import finishes, groups, recipes
from lib.shapes import assemble

MODULES = (e3_nacelle, e3_fan, e3_hpc, e3_hot, e3_lpt)
SPEC = [entry for module in MODULES for entry in module.SPEC]
REPEATS = {label: places for module in MODULES for label, places in module.REPEATS.items()}
GROUPS = groups(SPEC)
MATERIALS = finishes(SPEC)


def parts():
    """[(label, colour, ops)], one entry per distinct part; REPEATS says where its copies stand."""
    return recipes(SPEC)


@glb("../GLB/ge_e3_turbofan.glb", tolerance=0.5, angle=17)
@stl("../STL/ge_e3_turbofan.stl")
@step("../STEP/ge_e3_turbofan.step")
def ge_e3_turbofan():
    return assemble(parts(), "ge_e3_turbofan", GROUPS, finishes=MATERIALS, repeats=REPEATS)


if __name__ == "__main__":
    ge_e3_turbofan()
