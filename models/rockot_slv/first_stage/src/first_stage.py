# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""First stage of Rockot: forward section, tanks, feed system, tail section, four engines, retro rockets and outside equipment.
Units mm, vehicle frame.

The user's guide states three RD-0233 and one RD-0234; which axis the RD-0234 stands on is not given. Here it is axis IV.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "rockot_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

import build123d as bd
from cad import glb, step, stl
from rockot_frame import LENGTH, placed, whole
from engine_rd0233 import engine_rd0233
from retro_rockets import retro_rockets
from stage1_external import stage1_external
from stage1_feed import R_ENGINE, stage1_feed
from stage1_forward import stage1_forward
from stage1_tail import stage1_tail
from stage1_tanks import stage1_tanks

ENGINES = {"engine_rd0233_1": 0, "engine_rd0233_2": 90, "engine_rd0234": 180, "engine_rd0233_3": 270}   # angle about X; the heat exchanger stands at 180


@glb("../GLB/first_stage.glb", tolerance=0.8, angle=12)
@stl("../STL/first_stage.stl")
@step("../STEP/first_stage.step")
def first_stage():
    engine = engine_rd0233().shape
    engines = [placed(engine, name, bd.Rot(a, 0, 0) * bd.Pos(LENGTH, R_ENGINE, 0), name.removeprefix("engine_") + "_") for name, a in ENGINES.items()]
    return whole("first_stage", stage1_forward().shape, stage1_tanks().shape, stage1_feed().shape, stage1_tail().shape, retro_rockets().shape, stage1_external().shape, whole("engines", *engines))


if __name__ == "__main__":
    first_stage()
