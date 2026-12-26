# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Rockot / Breeze-KM space launch vehicle, inside and out: an assembly of three assemblies. Units mm.

Axis = +X from the nose tip aft, 29,150 long; body 2,500, fairing 2,500 x 2,620. Body axes of the user's guide: I = +Z, II = +Y, III = -Z,
IV = -Y; its side view is seen from -Y. This script only composes; every component is built in its own folder:

  upper_composite/  payload_fairing (half_shell), spacecraft, payload_adapter, interstage,
                    breeze_km (equipment_compartment, propellant_tanks, main_engine_s5_98, thruster_clusters, pressurisation)
  second_stage/     airframe, propellant_tanks, main_engine_rd0235, vernier_engine_rd0236, external_equipment
  first_stage/      forward_section, propellant_tanks, feed_system, tail_section, engine_rd0233, retro_rockets, external_equipment

Sources: Rockot User's Guide EHB0003, Issue 5 Revision 0 (August 2011) for all stated sizes and the drawings, launch photographs
for the outside. profile/README.md has the list, the measured stations and the departures. This is a display model: walls, stringers,
frames, fasteners and all engine plumbing are assumed, propellants are plain volumes, and the spacecraft is a made-up one that stays
inside the payload envelope. The operator's lettering and emblems are left out.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "rockot_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from rockot_frame import LENGTH, whole
from first_stage import first_stage
from second_stage import second_stage
from upper_composite import upper_composite
from vehicle_tree import GROUPS, REPEATS  # noqa: F401  (the report's parts list reads them here)


@glb("../GLB/rockot_slv.glb", tolerance=1.0, angle=14)
@stl("../STL/rockot_slv.stl")
@step("../STEP/rockot_slv.step")
def rockot_slv():
    vehicle = whole("rockot_slv", upper_composite().shape, second_stage().shape, first_stage().shape)
    box = vehicle.bounding_box(optimal=False)
    assert abs(box.min.X) < 2 and abs(box.max.X - LENGTH) < 2, box
    return vehicle


if __name__ == "__main__":
    rockot_slv()
