# /// script
# dependencies = ["cad[build123d]"]  # lib/ is imported through sys.path, where `cad run` does not look
# ///
"""Feed system of the Shtil-1's second stage: fuel line through the oxidizer tank, intakes, level sensors and pressurisation. Units mm, vehicle frame.

The colour cutaway shows the fuel line on the axis with a bellows and a coupling, bent outwards ahead of the engine recess. Baffles, sensors,
bottles and their fittings are assumed.
"""
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "shtil_1_slv")
sys.path[:0] = [str(ROOT.parent), str(ROOT / "src")]

from cad import glb, step, stl
from shtil_frame import at, bd, component, fit, line, ring, turned, under_skin
from stage2_tanks import COMMON, R_SUMP, T, aft_x, behind

SUMP = COMMON.x(R_SUMP)
A_LINE, R_DOWN, D_LINE = 270.0, 700.0, 110.0    # the fuel line's angle and radius beside the engine recess
BORE = 50.0


def cruciform(x0, x1, half, r_in, t=4.0):
    """Four baffle plates in the sump, against the swirl."""
    return [bd.Pos((x0 + x1) / 2, *at((half + r_in) / 2, a)) * bd.Rot(a, 0, 0) * bd.Box(x1 - x0, half - r_in, t) for a in (0, 90, 180, 270)]


SPEC = fit([
    ("fuel_line", "fuel_sump", "machined_steel", [turned("Sump", [(SUMP - 2, 62), (SUMP - 2, R_SUMP), (SUMP + T, R_SUMP), (SUMP + T, 96), (SUMP + T + 12, 96), (SUMP + 70, D_LINE / 2 + 5), (SUMP + 90, D_LINE / 2 + 5), (SUMP + 90, BORE), (SUMP + 60, BORE)])]),
    ("fuel_line", "fuel_baffle", "anodised_alu", [("part", "Vanes", cruciform, SUMP - 60, SUMP + 40, 58, 6), turned("Hub", [(SUMP - 60, 0), (SUMP - 60, 12), (SUMP + 40, 12), (SUMP + 40, 0)])]),
    ("fuel_line", "fuel_strainer", "tube_bundle", [ring("Screen", SUMP - 74, SUMP - 60, 0, 62, 2)]),
    ("fuel_line", "upper_line", "polished_steel", [ring("Line", SUMP + 90, 5835, BORE, D_LINE / 2, 0), ring("Flange", 5790, 5806, D_LINE / 2, 78, 2)]),
    ("fuel_line", "line_bellows", "polished_alloy", [turned("Bellows", [(5835, BORE), (5835, 60), *[(5842 + 13 * i, 60 + 18 * (i % 2)) for i in range(22)], (6120, 60), (6120, BORE)])]),
    ("fuel_line", "middle_line", "polished_steel", [ring("Line", 6120, 6370, BORE, D_LINE / 2, 0)]),
    ("fuel_line", "line_coupling", "cast_alloy", [turned("Coupling", [(6350, D_LINE / 2), (6350, 92), (6386, 92), (6400, 76), (6500, 76), (6514, 92), (6550, 92), (6550, BORE), (6370, BORE), (6370, D_LINE / 2)], lambda p: 2 if p[1] > 60 else 0)]),
    ("fuel_line", "coupling_bolts", "fastener", [("hex_circle", "Front", (6345, 0, 0), (1, 0, 0), 84, 12, 10, 16), ("hex_circle", "Aft", (6555, 0, 0), (1, 0, 0), 84, 12, 10, 16)]),
    ("fuel_line", "bent_line", "polished_steel", [("sweep", "Line", line((6550, 0, 0), (6740, 0, 0), (6990, R_DOWN, A_LINE), (aft_x(R_DOWN) + 8, R_DOWN, A_LINE)), D_LINE, 130), ("cut_axial_pins", "Entry", 6540, 0, 200, 20, 1), ("cut_part", "Bulkhead", behind)]),
    ("fuel_line", "bulkhead_fitting", "machined_steel", [("axial_pins", "Fitting", aft_x(R_DOWN) - 20, R_DOWN, D_LINE + 50, 200, 1, A_LINE), ("cut_part", "Bulkhead", behind)]),
    ("fuel_line", "line_braces", "anodised_alu", [ring("Collar", 5792, 5804, 78, 96, 2), ("pins", "Rod", 5798, 95, 955, 18, 3, 66), under_skin(5700, 5900)]),
    ("oxidizer", "oxidizer_intake", "machined_steel", [("axial_pins", "Fitting", aft_x(R_DOWN) - 20, R_DOWN, 160, 200, 1, 90), ("cut_part", "Bulkhead", behind)]),
    ("oxidizer", "oxidizer_strainer", "tube_bundle", [("axial_pins", "Screen", aft_x(R_DOWN) - 155, R_DOWN, 120, 70, 1, 90)]),
    ("instruments", "oxidizer_level_sensor", "polished_steel", [("axial_pins", "Tube", 6340, 480, 30, 1500, 1), ("axial_pins", "Floats", 5900, 480, 46, 40, 1), ("axial_pins", "Float2", 6500, 480, 46, 40, 1), ("axial_pins", "Float3", 6950, 480, 46, 40, 1)]),
    ("instruments", "fuel_level_sensor", "polished_steel", [("axial_pins", "Tube", 4700, 780, 26, 800, 1), ("axial_pins", "Float", 4500, 780, 42, 40, 1), ("axial_pins", "Float2", 4900, 780, 42, 40, 1)]),
    ("instruments", "sensor_brackets", "anodised_alu", [("pins", "Oxidizer", 6015, 494, 955, 16, 1), ("pins", "Oxidizer2", 6749, 494, 955, 16, 1), ("pins", "Fuel", 4585, 792, 955, 14, 1), ("pins", "Fuel2", 4803, 792, 955, 14, 1), under_skin(4500, 6800)]),
    ("pressurisation", "gas_diffusers", "brass", [("pins", "Fuel", 3496, 876, 955, 36, 1, 48), ("pins", "FuelPlate", 3496, 866, 878, 70, 1, 48), ("pins", "Oxidizer", 5457, 800, 955, 36, 1, 48), ("pins", "OxidizerPlate", 5457, 792, 802, 90, 1, 48), under_skin(3400, 5500)]),
], {"fuel_baffle": ["fuel_sump"], "fuel_strainer": ["fuel_baffle"], "bulkhead_fitting": ["bent_line"], "sensor_brackets": ["oxidizer_level_sensor", "fuel_level_sensor"]})
REPEATS = {}
WHOLE = "all"
PREFIX = "s2_"


@glb("../GLB/stage2_feed.glb", tolerance=0.4, angle=10)
@stl("../STL/stage2_feed.stl")
@step("../STEP/stage2_feed.step")
def stage2_feed():
    return component("feed_system", SPEC, REPEATS, PREFIX)


if __name__ == "__main__":
    stage2_feed()
