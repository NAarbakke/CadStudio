"""What the Shtil-1 consists of: its components in the order of the assemblies, where the one with a frame of its own stands, and what every part is called.

shtil_1_slv_cutaway.py builds from TREE. GROUPS and REPEATS are for the parts list of reports/engineering_report.py.
"""
# imported by name, not with importlib: the server rebuilds this model only for modules it can see here
import shtil_frame  # noqa: F401  puts every component's folder on the path
import engine_3d36, engine_3d38, engine_3d39, engine_rd0244, engine_rd0245, instrument_compartment, roll_control, satellite_capsule
import stage1_external, stage1_feed, stage1_separation, stage1_tail, stage1_tanks, stage2_external, stage2_feed, stage2_separation, stage2_tanks
import stage3_external, stage3_tanks, telemetry_container, tubsat_n

TREE = {
    "upper_composite": {"instrument_compartment": instrument_compartment,
                        "third_stage": {"propellant_tanks": stage3_tanks, "main_engine_3d39": engine_3d39, "steering_engine_3d36": engine_3d36, "external_equipment": stage3_external},
                        "payload": {"satellite_capsule": satellite_capsule, "spacecraft": tubsat_n, "telemetry_container": telemetry_container}},
    "second_stage": {"propellant_tanks": stage2_tanks, "feed_system": stage2_feed, "main_engine_3d38": engine_3d38, "roll_control": roll_control,
                     "separation_system": stage2_separation, "external_equipment": stage2_external},
    "first_stage": {"propellant_tanks": stage1_tanks, "feed_system": stage1_feed, "main_engine_rd0244": engine_rd0244, "steering_engine_rd0245": engine_rd0245,
                    "tail_section": stage1_tail, "separation_system": stage1_separation, "external_equipment": stage1_external},
}
PLACES = {"spacecraft": satellite_capsule.SATELLITES}


def prefix(module):
    """What goes before the part names of a component."""
    return getattr(module, "PREFIX", "")


def components(tree=TREE, path=""):
    """(path in the vehicle, part-name prefix, module) of every component."""
    for label, node in tree.items():
        if isinstance(node, dict):
            yield from components(node, f"{path}{label} / ")
        else:
            yield path + label, prefix(node), node


GROUPS = {path: [before + part[1] for part in module.SPEC] for path, before, module in components()}
REPEATS = {before + label: places for _, before, module in components() for label, places in module.REPEATS.items()}
