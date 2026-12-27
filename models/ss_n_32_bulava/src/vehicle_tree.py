"""What the exterior model of the Bulava consists of, and what every part is called: the parts list of reports/engineering_report.py."""
import bulava_frame  # noqa: F401  (puts the component folders on the path)
# imported by name, not with importlib: the server rebuilds this model only for modules it can see here
import front_external, nose_fairing, stage1_external, stage1_skin, stage2_external, stage2_skin, stage3_external, stage3_skin, tail_section

TREE = {
    "front_section": {"nose_fairing": nose_fairing, "external_equipment": front_external},
    "third_stage": {"outer_skin": stage3_skin, "external_equipment": stage3_external},
    "second_stage": {"outer_skin": stage2_skin, "external_equipment": stage2_external},
    "first_stage": {"outer_skin": stage1_skin, "external_equipment": stage1_external, "tail_section": tail_section},
}
COMPONENTS = [(f"{stage} / {name}", module) for stage, parts in TREE.items() for name, module in parts.items()]
GROUPS = {path: [module.PREFIX + part[1] for part in module.SPEC] for path, module in COMPONENTS}
REPEATS = {module.PREFIX + label: places for _, module in COMPONENTS for label, places in module.REPEATS.items()}
