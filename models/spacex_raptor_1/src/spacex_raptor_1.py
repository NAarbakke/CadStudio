# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""SpaceX Raptor 1 (2019-21) sea-level engine: full-flow staged combustion methane/oxygen engine.

The first flight generation, shown with its gimbal mount plate and block on a thrust frame, bolted flange
joints throughout, the pump discharge duct wrapped around the chamber, valves with actuators, thirteen small
lines in two layers, two engine controllers with wiring, a torch igniter, sensor ports on the injector and
jacket, the methane inlet head above the disc and the dark truss plate on the side of the powerhead.
Sources (models/spacex_raptor_1/profile/; public figures and photographs, no drawings):
  - Wikipedia "SpaceX Raptor": length 3.1 m, diameter 1.3 m, sea-level nozzle expansion ratio 34.34:1.
  - SpaceX photographs of Raptor 1, 2 and 3 (web/nse_img_1300-1302.jpg) and of a sea-level Raptor at
    Hawthorne: the stations and diameters of the main masses, read at about ±5 %.
  - Wikipedia: Raptor 1 thrust 185 tf, mass 2,080 kg, chamber pressure 250 bar.
  - Everyday Astronaut, "Raptor 1 vs Raptor 2: What did SpaceX change?": Raptor 1 is the flanged, heavily
    instrumented version.
Taken from the sources: overall length, exit diameter, the expansion ratio (which gives the Ø214 throat),
and from the photographs the layout: oxygen inlet, pump and preburner on the chamber axis, the Ø870
hot-gas manifold disc on the main injector, the methane turbopump beside the Ø430 chamber with its
studded inlet head above the disc (its diameters read at about ±10 %), the dark truss plate standing off
the side of the powerhead (its size, position and two struts are rough; its purpose is not known), the throat at 55 % of the length, and the coolant manifold just below it on a short, wide bell.
Everything else is assumed for appearance (lib/raptor.py): housing shapes, the chamber and bell contour,
duct routing and diameters, flange and bolt sizes and counts, corner radii, and the finishes
(lib/materials.py). The small lines, controllers, wiring and actuators shown are indicative: their number,
size and routing are not from the sources, and the real powerhead is far denser. The gimbal actuators are
not modelled. Fasteners are a nut and stud end standing on
a flange face; no holes are cut.
Axis = +X from the top of the engine toward the nozzle exit; the methane turbopump is at +Y. Units mm.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # models/, for the shared lib/

from cad import glb, step, stl
from lib.materials import finishes, groups, recipes
from lib.raptor import spec, top_gimbal
from lib.shapes import assemble

R_THROAT = 107.2                                 # 34.34:1 on the Ø1256 gas-side exit
BOLTED = {"disc", "preburners", "injector", "inlet"}
VALVES = {"fuel", "discharge"}
LINES = (40, 60, 80, 100, 120, 240, 260, 280, 300, 320)   # small lines: degrees about the axis from +Y toward +Z
OUTER_LINES = (250, 270, 290)                    # second layer, onto the chamber jacket
BRACKET = 225                                    # truss plate on the side of the powerhead
CONTROLLERS = (150, 210)                         # engine controller boxes, each with a wiring harness

SPEC = spec(R_THROAT, top_gimbal, bolted=BOLTED, valves=VALVES, ports=True, igniter=True, lines=LINES,
            controllers=CONTROLLERS, actuator=True, outer_lines=OUTER_LINES, bracket=BRACKET)
GROUPS = groups(SPEC)
MATERIALS = finishes(SPEC)


def parts():
    """[(label, colour, ops)] for assemble() and the native CAD builders."""
    return recipes(SPEC)


@glb("../GLB/spacex_raptor_1.glb", tolerance=1.0, angle=14.3)
@stl("../STL/spacex_raptor_1.stl")
@step("../STEP/spacex_raptor_1.step")
def spacex_raptor_1():
    return assemble(parts(), "SpaceX Raptor 1", GROUPS, finishes=MATERIALS)


if __name__ == "__main__":
    spacex_raptor_1()
