"""What Rockot consists of: its components in the order of the assemblies, where the repeated ones stand, and what every part is called.

rockot_slv_cutaway.py builds from TREE. GROUPS and REPEATS are for the parts list of reports/engineering_report.py.
"""
import build123d as bd
from rockot_frame import LENGTH
# imported by name, not with importlib: the server rebuilds this model only for modules it can see here
import breeze_tanks, engine_rd0233, engine_rd0235, engine_rd0236, engine_s5_98, equipment_compartment, fairing_half_shell, interstage
import payload_adapter, payload_fairing, pressurisation, retro_rockets, spacecraft, stage1_external, stage1_feed, stage1_forward
import stage1_tail, stage1_tanks, stage2_airframe, stage2_external, stage2_tanks, thruster_clusters
from first_stage import ENGINES
from payload_fairing import HALVES
from stage1_feed import R_ENGINE

TREE = {
    "upper_composite": {"payload_fairing": {"half_shell_I": fairing_half_shell, "half_shell_III": fairing_half_shell, "fittings": payload_fairing},
                        "spacecraft": spacecraft, "payload_adapter": payload_adapter,
                        "breeze_km": {"equipment_compartment": equipment_compartment, "propellant_tanks": breeze_tanks, "main_engine_s5_98": engine_s5_98,
                                      "thruster_clusters": thruster_clusters, "pressurisation": pressurisation}, "interstage": interstage},
    "second_stage": {"airframe": stage2_airframe, "propellant_tanks": stage2_tanks, "main_engine_rd0235": engine_rd0235, "vernier_engine_rd0236": engine_rd0236,
                     "external_equipment": stage2_external},
    "first_stage": {"forward_section": stage1_forward, "propellant_tanks": stage1_tanks, "feed_system": stage1_feed, "tail_section": stage1_tail,
                    "retro_rockets": retro_rockets, "external_equipment": stage1_external, "engines": dict.fromkeys(ENGINES, engine_rd0233)},
}
PLACES = {**HALVES, **{name: bd.Rot(a, 0, 0) * bd.Pos(LENGTH, R_ENGINE, 0) for name, a in ENGINES.items()}}


def prefix(label, module):
    """What goes before the part names of the component that stands in TREE as `label`."""
    if label in PLACES:
        return label.removeprefix("engine_").removeprefix("half_shell_") + "_"
    return getattr(module, "PREFIX", "")


def components(tree=TREE, path=""):
    """(path in the vehicle, part-name prefix, module) of every component."""
    for label, node in tree.items():
        if isinstance(node, dict):
            yield from components(node, f"{path}{label} / ")
        else:
            yield path + label, prefix(label, node), node


GROUPS = {path: [before + part[1] for part in module.SPEC] for path, before, module in components()}
REPEATS = {before + label: places for _, before, module in components() for label, places in module.REPEATS.items()}
