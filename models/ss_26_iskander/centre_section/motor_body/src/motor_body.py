# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Middle body of the Iskander missile, outside only: a plain solid cylinder with its joint lines and stencils. Units mm, missile frame.

The double line at mid length and the lines before the rear band show on the missiles of 2014, 2016 and 2018, the centre-of-mass marks on the
one of 2018. There is nothing inside: the motor is not modelled.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_26_iskander")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from iskander_frame import INSTRUMENT_END, MOTOR_END, WELD, arcs, component, groove, outline, stencil

MASS, MARKS_AT = (4450.0, 5020.0), (-23.0, 203.0)    # the lines lie on the side away from the strip
SEAMS = (WELD - 10, WELD + 10, 5850.0, 5885.0, 5995.0, 6030.0)


def words():
    return [s for a in MARKS_AT for x in MASS for s in stencil("Ц.М", x - 34, a + (3 if a < 0 else -3), 36)]


SPEC = [
    ("body", "middle_body", "iskander_olive", [("revolve", "Body", outline(INSTRUMENT_END, MOTOR_END))] + [groove(f"Seam{i}", x) for i, x in enumerate(SEAMS, 1)]),
    ("stencils", "lines", "iskander_marking", [("part", "Lines", arcs, [(x, a, 21) for a in MARKS_AT for x in MASS])]),
    ("stencils", "words", "iskander_marking", [("part", "Words", words)]),
]
REPEATS = {}
PREFIX = "middle_"


@glb("../GLB/motor_body.glb", tolerance=0.3, angle=10)
@stl("../STL/motor_body.stl")
@step("../STEP/motor_body.step")
def motor_body():
    return component("motor_body", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    motor_body()
