# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Case of the 3D42 motor of the Bulava's third stage: wound body with domed ends, hoop winding, insulation and the metal rings in its two
openings. Units mm, missile frame. Domes and openings follow the section of 19.12.2010; the walls are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_n_32_bulava")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from bulava_frame import component
from solid_stage import S3, motor_case

SPEC, REPEATS = motor_case(S3), {}
PREFIX = "s3_"


@glb("../GLB/stage3_motor_case.glb", tolerance=0.8, angle=12)
@stl("../STL/stage3_motor_case.stl")
@step("../STEP/stage3_motor_case.step")
def stage3_motor_case():
    return component("motor_case", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    stage3_motor_case()
