# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""JetCat P400 with a quarter of its casings cut away, to show the rotor, combustor and turbine. Engine frame, mm.

The quarter between 0 and 90 degrees is removed from casings, covers and other turned parts; rotor, screws, pipes and the parts under the
hood stay whole.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "jet_wing")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import jet_wing_frame  # noqa: F401  (first: it puts every component's folder on the path)

import p400_case
import p400_combustor
import p400_compressor
import p400_exhaust
import p400_hood
import p400_intake
import p400_rotor
import p400_turbine
from cad import glb, step, stl
from jet_wing_frame import component, cutaway, whole

PARTS = {"intake_and_starter": p400_intake, "hood_controls": p400_hood, "compressor": p400_compressor, "diffuser_and_case": p400_case, "rotor_and_bearings": p400_rotor,
         "combustor": p400_combustor, "turbine": p400_turbine, "exhaust_nozzle": p400_exhaust}


@glb("../GLB/jetcat_p400_cutaway.glb", tolerance=0.1, angle=12)
@stl("../STL/jetcat_p400_cutaway.stl")
@step("../STEP/jetcat_p400_cutaway.step")
def jetcat_p400_cutaway():
    return whole("jetcat_p400_cutaway", *(component(label, *cutaway(module), module.PREFIX) for label, module in PARTS.items()))


if __name__ == "__main__":
    jetcat_p400_cutaway()
