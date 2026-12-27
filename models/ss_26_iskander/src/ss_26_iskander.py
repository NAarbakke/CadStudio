# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""9M723 missile of the Iskander-M system (NATO SS-26 Stone), exterior display model: an assembly of four assemblies. Units mm.

Axis = +X from the nose tip aft, 7,185 long, body 920 in diameter. This script only composes; every component is built in its own folder:

  front_section/   nose_cone, instrument_section
  centre_section/  motor_body, cable_strip
  tail_section/    tail_skin, fins, rear_equipment
  launch_bands/    front_band, rear_band (they drop off when the missile leaves the launcher)

The model shows the missile that was loaded and launched at Kapustin Yar on 2 March 2018: slim pointed nose, dark olive paint, two white rings and a black one.
Length and diameter are published by Ukrainian military intelligence; everything else was measured on photographs, mostly to about 50 mm along the axis
(profile/README.md). Outside only: the bodies are solid, the rear opening is closed by a cover, and warhead, motor, guidance and controls are not modelled. Screws,
fin thickness and the details of the bands are partly assumed. The missile alone, without its launcher.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_26_iskander")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from iskander_frame import LENGTH, whole
from centre_section import centre_section
from front_section import front_section
from launch_bands import launch_bands
from tail_section import tail_section
from vehicle_tree import GROUPS, REPEATS  # noqa: F401  (the report's parts list reads them here)


@glb("../GLB/ss_26_iskander.glb", tolerance=0.3, angle=10)
@stl("../STL/ss_26_iskander.stl")
@step("../STEP/ss_26_iskander.step")
def ss_26_iskander():
    front, tail = front_section().shape, tail_section().shape
    # the exact box: the quick one reaches 6 mm past the rounded housings
    ends = front.bounding_box(optimal=True).min.X, tail.bounding_box(optimal=True).max.X
    assert abs(ends[0]) < 0.5 and abs(ends[1] - LENGTH) < 0.5, ends
    return whole("ss_26_iskander", front, centre_section().shape, tail, launch_bands().shape)


if __name__ == "__main__":
    ss_26_iskander()
