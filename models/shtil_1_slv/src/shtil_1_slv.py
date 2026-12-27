# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Shtil-1 space launch vehicle, inside and out: an assembly of three assemblies. Units mm.

The Shtil-1 is the submarine-launched R-29RM (SS-N-23) turned into a satellite launcher; it flew on 7 July 1998 with Tubsat-N and Tubsat-N1, the payload shown here.
Axis = +X from the nose tip aft, 14,800 long, 1,900 across. Body axes: I = +Z, II = +Y, III = -Z, IV = -Y. This script only composes; every component is
built in its own folder:

  upper_composite/  instrument_compartment, third_stage (propellant_tanks, main_engine_3d39, steering_engine_3d36, external_equipment),
                    payload (satellite_capsule, spacecraft, telemetry_container)
  second_stage/     propellant_tanks, feed_system, main_engine_3d38, roll_control, separation_system, external_equipment
  first_stage/      propellant_tanks, feed_system, main_engine_rd0244, steering_engine_rd0245, tail_section, separation_system, external_equipment

profile/README.md has the sources, the measured stations and the departures. This is a display model: overall sizes are stated, stations are measured on one
published cutaway and, for the front of the first stage's fuel tank, on photographs of a recovered piece; plate thicknesses, fasteners, turbopumps and most
plumbing are assumed. The tanks are shown empty. It carries satellites, no warheads.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "shtil_1_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from shtil_frame import LENGTH, whole
from first_stage import first_stage
from second_stage import second_stage
from upper_composite import upper_composite
from vehicle_tree import GROUPS, REPEATS  # noqa: F401  (the report's parts list reads them here)


@glb("../GLB/shtil_1_slv.glb", tolerance=1.0, angle=14)
@stl("../STL/shtil_1_slv.stl")
@step("../STEP/shtil_1_slv.step")
def shtil_1_slv():
    vehicle = whole("shtil_1_slv", upper_composite().shape, second_stage().shape, first_stage().shape)
    box = vehicle.bounding_box(optimal=False)
    assert abs(box.min.X) < 2 and abs(box.max.X - LENGTH) < 2, box
    return vehicle


if __name__ == "__main__":
    shtil_1_slv()
