# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Payload of the Shtil-1 on the seats behind the third stage's tank: the capsule with both Tubsat satellites and, opposite, the telemetry container.
Units mm, vehicle frame. The other two seats stay empty.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "shtil_1_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from shtil_frame import placed, whole
from satellite_capsule import SATELLITES, satellite_capsule
from telemetry_container import telemetry_container
from tubsat_n import tubsat_n


@glb("../GLB/payload.glb", tolerance=0.3, angle=9)
@stl("../STL/payload.stl")
@step("../STEP/payload.step")
def payload():
    return whole("payload", satellite_capsule().shape, placed(tubsat_n().shape, "spacecraft", SATELLITES), telemetry_container().shape)


if __name__ == "__main__":
    payload()
