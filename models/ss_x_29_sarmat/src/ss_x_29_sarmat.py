# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""RS-28 Sarmat (NATO SS-X-29), outside only: an assembly of five components. Units mm.

Axis = +X from the nose tip aft, 35,300 long, body 3,000 across. This script only composes; every component is built in its own folder under exterior/:

  nose           pale metal tip with a raised cover on one side, copper fairing of flat triangles
  grey_section   grey section behind the fairing
  second_stage   dark grey body with two seams, ports and raceways
  first_stage    dark grey body with ports, slots and raceways, tail ring, plain closed tail
  support_belts  the three belts of the launch container

This is a display model of what photographs show. The bodies are solid: there are no engines, tanks or other internals, and a plain drum closes the tail.
Colours and the nose are those of the vehicle launched on 12 May 2026, in the film of the Russian Ministry of Defence. Length and diameter are stated by CSIS and FRS; the
other stations were measured from the launch films of 2022, compared with that film, and are good to about 0.15 m, the tail less so (profile/README.md). Rims, screws and the belts' details are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_x_29_sarmat")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from sarmat_frame import LENGTH, whole
import exterior_belts, exterior_first_stage, exterior_grey_section, exterior_nose, exterior_second_stage

COMPONENTS = {"nose": exterior_nose, "grey_section": exterior_grey_section, "second_stage": exterior_second_stage,
              "first_stage": exterior_first_stage, "support_belts": exterior_belts}
GROUPS = {name: [m.PREFIX + part[1] for part in m.SPEC] for name, m in COMPONENTS.items()}         # for the report's parts list
REPEATS = {m.PREFIX + label: places for m in COMPONENTS.values() for label, places in m.REPEATS.items()}


@glb("../GLB/ss_x_29_sarmat.glb", tolerance=1.0, angle=12)
@stl("../STL/ss_x_29_sarmat.stl")
@step("../STEP/ss_x_29_sarmat.step")
def ss_x_29_sarmat():
    missile = whole("ss_x_29_sarmat", exterior_nose.exterior_nose().shape, exterior_grey_section.exterior_grey_section().shape,
                    exterior_second_stage.exterior_second_stage().shape, exterior_first_stage.exterior_first_stage().shape, exterior_belts.exterior_belts().shape)
    box = missile.bounding_box(optimal=False)
    assert abs(box.min.X) < 2 and abs(box.max.X - LENGTH) < 2, box
    return missile


if __name__ == "__main__":
    ss_x_29_sarmat()
