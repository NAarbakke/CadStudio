# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Breeze-KM upper stage of Rockot: equipment compartment, tanks, main engine, thruster clusters and pressurisation, each a
component of its own in a folder beside this one. Units mm, vehicle frame.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "rockot_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from rockot_frame import whole
from breeze_tanks import breeze_tanks
from engine_s5_98 import engine_s5_98
from equipment_compartment import equipment_compartment
from pressurisation import pressurisation
from thruster_clusters import thruster_clusters


@glb("../GLB/breeze_km.glb", tolerance=0.5, angle=10)
@stl("../STL/breeze_km.stl")
@step("../STEP/breeze_km.step")
def breeze_km():
    return whole("breeze_km", equipment_compartment().shape, breeze_tanks().shape, engine_s5_98().shape, thruster_clusters().shape, pressurisation().shape)


if __name__ == "__main__":
    breeze_km()
