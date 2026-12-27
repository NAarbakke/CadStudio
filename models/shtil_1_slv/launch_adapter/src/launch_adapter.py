# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Launch adapter of the Shtil-1: the ring under its tail that stays on the launch table in the submarine's tube. Units mm, vehicle frame.

That such a ring closes the gas volume under the engine and stays behind is stated (Russian Wikipedia on the R-29RM); the photograph of a hoisted missile
(figures/re_180709.jpg) shows it with the body's diameter. Its length follows from the overall length of 15,300 that one table gives. Stiffeners, pads, seal and
plugs are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "shtil_1_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from shtil_frame import BODY_END, R, component, fit, ring, screws, turned

END = 15300.0

SPEC = fit([
    ("ring", "adapter_front_ring", "machined_steel", [turned("Ring", [(BODY_END, 905), (BODY_END, R), (BODY_END + 34, R), (BODY_END + 34, 938), (BODY_END + 14, 938), (BODY_END + 14, 905)])]),
    ("ring", "adapter_skin", "medium_grey", [ring("Skin", BODY_END + 34, END - 40, 940, 948, 0)]),
    ("ring", "adapter_base_flange", "machined_steel", [turned("Flange", [(END - 40, 925), (END - 40, 948), (END - 26, 966), (END, 966), (END, 925)])]),
    ("ring", "adapter_frames", "anodised_alu", [ring(f"Frame{i}", x - 9, x + 9, 908, 940, 1) for i, x in enumerate((14660, 14860, 15060))]),
    ("ring", "adapter_stringers", "anodised_alu", [("box", f"Bar{i}", ((a + b) / 2, 932, 0), (b - a, 15.8, 10)) for i, (a, b) in enumerate(((14500, 14650), (14670, 14850), (14870, 15050), (15070, 15250)))]),
    ("fittings", "seal_band", "vinyl_black", [ring("Seal", 15120, 15180, 948, 962, 4)]),
    ("fittings", "centring_pads", "grip_pad_grey", [("box", "Pad", (14780, 955, 0), (240, 20, 150)), ("cut_lathe", "Skin", [(14600, 0), (14600, 948), (14960, 948), (14960, 0)], 0)]),
    ("fittings", "table_locks", "dark_steel", [("box", "Lock", (END - 60, 962, 0), (68, 36, 90)), ("cut_lathe", "Skin", [(15000, 0), (15000, 948), (END - 40, 948), (END - 26, 966), (END, 966), (END, 0)], 0)]),
    ("fittings", "umbilical_plugs", "brass", [("pins", f"Plug{s}", 14560, 946, 978, 60, 1, 180 + 7 * s) for s in (-1.5, -0.5, 0.5, 1.5)] + [("cut_lathe", "Skin", [(14500, 0), (14500, 948), (14700, 948), (14700, 0)], 0)]),
    ("fittings", "flange_bolts", "fastener", [("hex_circle", "Bolts", (END - 45, 0, 0), (1, 0, 0), 931, 14, 10, 48)]),
    ("fittings", "front_screws", "fastener", [screws("Front", BODY_END + 22)]),
], {})
REPEATS = {"adapter_stringers": (36, 5), "centring_pads": (8, 22.5), "table_locks": (4, 45), "front_screws": (72, 2.5)}
WHOLE = set()


@glb("../GLB/launch_adapter.glb", tolerance=0.6, angle=10)
@stl("../STL/launch_adapter.stl")
@step("../STEP/launch_adapter.step")
def launch_adapter():
    return component("launch_adapter", SPEC, REPEATS)


if __name__ == "__main__":
    launch_adapter()
