# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""RSM-56 Bulava (SS-N-32) submarine-launched missile, exterior display model: an assembly of four assemblies. Units mm.

Axis = +X from the nose tip aft, 12,100 long, body 2,000 in diameter. This script only composes; every component is built in its own folder:

  front_section/   nose_fairing, external_equipment
  third_stage/     outer_skin, external_equipment
  second_stage/    outer_skin, external_equipment
  first_stage/     outer_skin, external_equipment, tail_section

Sources: START memorandum data (January 2006) for length and diameter, a published drawing of 19.12.2010 for the joints and the outline,
photographs of launches from submarines in service for the plain dark paint; profile/README.md has the list, the measured stations and the
departures. The checks of the flight tests are in ss_n_32_bulava_flight_test.py. Outside only: plain shells with nothing behind them and a
closed base. Skin thickness, cable covers and all fasteners are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_n_32_bulava")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from bulava_frame import LENGTH, whole
from first_stage import first_stage
from front_section import front_section
from second_stage import second_stage
from third_stage import third_stage
from vehicle_tree import GROUPS, REPEATS  # noqa: F401  (the report's parts list reads them here)


@glb("../GLB/ss_n_32_bulava.glb", tolerance=0.8, angle=12)
@stl("../STL/ss_n_32_bulava.stl")
@step("../STEP/ss_n_32_bulava.step")
def ss_n_32_bulava():
    missile = whole("ss_n_32_bulava", front_section().shape, third_stage().shape, second_stage().shape, first_stage().shape)
    box = missile.bounding_box(optimal=False)
    assert abs(box.min.X) < 2 and abs(box.max.X - LENGTH) < 2, box
    return missile


if __name__ == "__main__":
    ss_n_32_bulava()
