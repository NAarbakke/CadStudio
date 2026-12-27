"""What the exterior model of the Iskander missile consists of, and what every part is called: the parts list of reports/engineering_report.py."""
import iskander_frame  # noqa: F401  (puts the component folders on the path)
# imported by name, not with importlib: the server rebuilds this model only for modules it can see here
import cable_strip, fins, front_band, instrument_section, motor_body, nose_cone, rear_band, rear_equipment, tail_skin

TREE = {
    "front_section": {"nose_cone": nose_cone, "instrument_section": instrument_section},
    "centre_section": {"motor_body": motor_body, "cable_strip": cable_strip},
    "tail_section": {"tail_skin": tail_skin, "fins": fins, "rear_equipment": rear_equipment},
    "launch_bands": {"front_band": front_band, "rear_band": rear_band},
}
COMPONENTS = [(f"{section} / {name}", module) for section, parts in TREE.items() for name, module in parts.items()]
GROUPS = {path: [module.PREFIX + part[1] for part in module.SPEC] for path, module in COMPONENTS}
REPEATS = {module.PREFIX + label: places for _, module in COMPONENTS for label, places in module.REPEATS.items()}
