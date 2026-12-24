# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""3M22 Tsirkon, the whole missile in detail: exterior display model in flight trim, fins deployed and launch cap gone. Units mm.

It only puts together three models that share one frame (+X aft, x = 0 at the front of the rear section):
  - tsirkon_front_section (tsirkon_front.py): nose, band and second-stage casing, x = -4833 to 0;
  - tsirkon_rear_section (models/tsirkon_debris): rear section with its four fins, x = 0 to 942;
  - tsirkon_booster (models/tsirkon_booster): launch booster, moved aft by 942.
The launch cap (tsirkon_launch_cap) belongs over the nose while the fins are still folded, so it is a model of its own.
Sources, measurements and assumptions: the docstrings of those models and their profile/README.md. All of it is hollow.
"""
import sys
from pathlib import Path

MODELS = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(MODELS), str(MODELS / "tsirkon_debris/src"), str(MODELS / "tsirkon_booster/src")]

import build123d as bd
from cad import glb, step, stl
from tsirkon_booster import tsirkon_booster
from tsirkon_debris import X_END, tsirkon_rear_section
from tsirkon_front import tsirkon_front_section


@glb("../GLB/tsirkon_complete.glb", tolerance=0.3, angle=6)
@stl("../STL/tsirkon_complete.stl")
@step("../STEP/tsirkon_complete.step")
def tsirkon_complete():
    front, rear, booster = tsirkon_front_section().shape, tsirkon_rear_section().shape, tsirkon_booster().shape
    booster = booster.moved(bd.Location((X_END, 0, 0)))
    front.label, rear.label, booster.label = "front_section", "rear_section", "launch_booster"
    whole = bd.Compound(children=[front, rear, booster], label="3M22 Tsirkon")
    length = whole.bounding_box().size.X
    assert abs(length - (4832.5 + X_END + 2609)) < 2, length
    return whole


if __name__ == "__main__":
    tsirkon_complete()
