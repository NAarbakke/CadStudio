# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""The exterior model of the Bulava in the paint of its flight tests: orange stripes and black panels on a white nose, an orange ring, and three
rows of black and white checks. Units mm. Shapes, stations and sources as in ss_n_32_bulava.py; only the paint differs.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "ss_n_32_bulava")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from bulava_frame import component, whole
from vehicle_tree import TREE


def painted(name, module):
    """The component in its flight-test paint, or as it is where both paints are the same."""
    return component(name, getattr(module, "TEST_SPEC", module.SPEC), getattr(module, "TEST_REPEATS", module.REPEATS), module.PREFIX)


@glb("../GLB/ss_n_32_bulava_flight_test.glb", tolerance=0.8, angle=12)
@stl("../STL/ss_n_32_bulava_flight_test.stl")
@step("../STEP/ss_n_32_bulava_flight_test.step")
def ss_n_32_bulava_flight_test():
    stages = [whole(stage, *(painted(name, module) for name, module in parts.items())) for stage, parts in TREE.items()]
    return whole("ss_n_32_bulava_flight_test", *stages)


if __name__ == "__main__":
    ss_n_32_bulava_flight_test()
