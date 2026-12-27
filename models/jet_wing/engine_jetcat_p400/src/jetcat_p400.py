# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""JetCat P400-PRO turbojet, assembled from its components. Engine frame (x aft from the starter's tip), mm.

Outside from JetCat's dimension drawing; inside from published figures where there are any, otherwise assumed. Each component's own file says
which is which. Order: intake_and_starter, hood_controls, compressor, diffuser_and_case, rotor_and_bearings, combustor, turbine,
exhaust_nozzle, mounting_clamp.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "jet_wing")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from jet_wing_frame import whole
from p400_case import p400_case
from p400_clamp import p400_clamp
from p400_combustor import p400_combustor
from p400_compressor import p400_compressor
from p400_exhaust import p400_exhaust
from p400_hood import p400_hood
from p400_intake import p400_intake
from p400_rotor import p400_rotor
from p400_turbine import p400_turbine

COMPONENTS = (p400_intake, p400_hood, p400_compressor, p400_case, p400_rotor, p400_combustor, p400_turbine, p400_exhaust)


def engine(clamp=True):
    """The engine as delivered, or without the clamp, as it hangs under the wing."""
    parts = [getattr(made, "shape", made) for made in (make() for make in (*COMPONENTS, *([p400_clamp] if clamp else [])))]
    return whole("jetcat_p400", *parts)


@glb("../GLB/jetcat_p400.glb", tolerance=0.1, angle=12)
@stl("../STL/jetcat_p400.stl")
@step("../STEP/jetcat_p400.step")
def jetcat_p400():
    return engine()


if __name__ == "__main__":
    jetcat_p400()
