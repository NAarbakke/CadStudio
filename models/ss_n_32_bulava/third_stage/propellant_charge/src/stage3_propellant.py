# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Propellant of the 3D42 motor as a plain volume with a round bore and room for the sunk nozzle. Units mm, missile frame.

A placeholder: the real shape of the charge is not public, and the one drawn in the section of 19.12.2010 is not copied.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_n_32_bulava")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from bulava_frame import component
from solid_stage import S3, propellant_charge

SPEC, REPEATS = propellant_charge(S3), {}
PREFIX = "s3_"


@glb("../GLB/stage3_propellant.glb", tolerance=0.8, angle=12)
@stl("../STL/stage3_propellant.stl")
@step("../STEP/stage3_propellant.step")
def stage3_propellant():
    return component("propellant_charge", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    stage3_propellant()
