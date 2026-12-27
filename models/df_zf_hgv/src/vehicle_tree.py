"""What the exterior model of the DF-ZF consists of, and what every part is called: the parts list of reports/engineering_report.py."""
import df_zf_frame  # noqa: F401  (puts the component folders on the path)
# imported by name, not with importlib: the server rebuilds this model only for modules it can see here
import base_cover, fins, launch_adapter, main_body, markings, nose_cap, side_covers

TREE = {
    "nose_section": {"nose_cap": nose_cap},
    "body": {"main_body": main_body, "side_covers": side_covers, "markings": markings},
    "tail_section": {"fins": fins, "base_cover": base_cover},
}
PARADE_TREE = {**TREE, "launch_adapter": {"launch_adapter": launch_adapter}}
COMPONENTS = [(f"{section} / {name}", module) for section, parts in TREE.items() for name, module in parts.items()]
GROUPS = {path: [module.PREFIX + part[1] for part in module.SPEC] for path, module in COMPONENTS}
REPEATS = {}
