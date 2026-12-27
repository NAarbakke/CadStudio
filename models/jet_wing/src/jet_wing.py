# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Jet wing of 2015 (Jetman Dubai) with four JetCat P400 turbojets: an assembly of assemblies. Units mm.

Wing frame: +X aft, +Y to the pilot's right, +Z up out of the upper surface; x = 0 is the leading edge at the wing tip. This script only
composes; every component is built in its own folder:

  wing/                 structure, skins, tip_plates, fuel_system, electronics
  engine_jetcat_p400/   intake_and_starter, hood_controls, compressor, diffuser_and_case, rotor_and_bearings, combustor, turbine,
                        exhaust_nozzle, mounting_clamp (delivered with the engine, not used on the wing)
  engine_installation/  pylons, cradles, straps, shrouds, heat shields, hoses, cables
  harness/              back shell, parachute container, belts, release handles, throttle

The outline, twist and section of the wing are measured in photographs, the engine's outside follows JetCat's drawing. The inside of the
wing, the harness and most of the engine's inside are assumed. profile/README.md lists what was measured, stated and assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "jet_wing")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import jet_wing_frame  # noqa: F401  (first: it puts every component's folder on the path)

from cad import glb, step, stl
from engine_installation import engine_installation
from engine_places import ENGINES, place
from jet_wing_frame import placed, whole
from jetcat_p400 import engine
from pilot_harness import pilot_harness
from wing_electronics import wing_electronics
from wing_fuel import wing_fuel
from wing_skins import wing_skins
from wing_structure import wing_structure
from wing_tip_plates import wing_tip_plates

def shape(made):
    return getattr(made, "shape", made)


def assembly():
    power = engine(clamp=False)                                        # one engine; the four copies share its geometry
    engines = whole("engines", *(placed(power, f"engine_{name}", place(y), f"{name}_") for name, y in ENGINES.items()))
    wing = whole("wing", *(shape(make()) for make in (wing_structure, wing_skins, wing_tip_plates, wing_fuel, wing_electronics)))
    return whole("jet_wing", wing, engines, shape(engine_installation()), shape(pilot_harness()))


@glb("../GLB/jet_wing.glb", tolerance=0.4, angle=14)
@stl("../STL/jet_wing.stl")
@step("../STEP/jet_wing.step")
def jet_wing():
    return assembly()


if __name__ == "__main__":
    jet_wing()
