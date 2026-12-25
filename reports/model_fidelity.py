r"""LaTeX report: what the fidelity upgrade added to the models, measured against their state before it.

    .venv\Scripts\python reports\model_fidelity.py

Counts parts, sub-assemblies, fasteners, rounded profiles and finishes from each model's parts()
recipes, measures the saved STEP and GLB, and compares them with the same model built from its baseline
commit (BASELINE, the commit before the upgrade; the Raptors, added later, from RAPTOR_BASELINE), which is
checked out and built once under tmp/latex/model_fidelity/. The recipes at the last commit (PREVIOUS) are
counted as well, and its exports rendered where they have been built under WORK/previous_<commit>, to show
what the latest refinement pass (LATEST) changed.
Renders, the corner figure and the check results come from the saved exports, so build the models
first. --tex-only skips the LaTeX compile; --no-render leaves out the CAD images.

The baseline and previous commits are cadgen 0.7 code: they are built with cadgen 0.7.19 through uvx
(CADGEN_07), and their recipes are counted with a stand-in `cadgen` module (legacy_cadgen), since counting
builds nothing. The current models build on cad 0.11 (`cad run`).
"""
from __future__ import annotations

import argparse
from datetime import date
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "models"))
from latex_report import GREY, INK, TEXT_WIDTH_IN, build, plot_style, save_figure
from cadcli import part_labels, row_members, snapshot as cad_snapshot
from model_check import check

BASELINE = "173555b"   # the commit before the upgrade
RAPTOR_BASELINE = "8c4dafd"   # the commit that added the Raptors, already in the upgraded style
PREVIOUS = "994fc41"   # the commit before the latest refinement pass (11-12 November 2026)
LATEST_DATES = "11--12 November 2026"
PILOT = "rocketdyne_f1"
# What the latest pass changed on each model (LaTeX), from the source diffs against PREVIOUS.
LATEST = {
    "ge_e3_turbofan": [
        r"Every fan, compressor and turbine row is now a row of individual cambered double-circular-arc blades at its design airfoil count, in place of flat plates, carried on web disks with drum spacers; stators are banded and shrouded.",
        r"An inlet guide vane row ahead of the HPC; the guide vanes and stators 1--6 carry variable-stator spindles and unison rings.",
        r"Five main bearings in two sumps, each with its rolling elements.",
        r"Two new sub-assemblies: core externals (clearance-control tube rings round the HPT and LPT casings, fuel manifold and feed stems, VSV system) and accessories (core-mounted gearbox, control unit).",
        r"An 18-lobe mixer, liner dilution holes, eight core frame struts and a turbine rear frame with 12 struts (ICLS report photographs).",
        r"The nacelle sections are hollow between an outer and an inner skin; a core cowl and a pylon stub were added; bolt circles on the casing joints and the fan shaft.",
    ],
    "nasa_lewis_small_turbojet": [
        r"Compressor and turbine rows are cambered double-circular-arc blades in place of lofted elliptical sections.",
        r"Square as-cast pads on the inlet housing for the fuel control and the two trunnion supports, bolted (Figure~3 photographs); the fuel control is a body with pump housing, governor cap and valve block.",
        r"Bearings with rolling elements; bolted turbine stub shaft (Figures~10--11); split-flange bolts along the compressor casing halves.",
        r"Liner hole and slot rows, snout windows and fuel-nozzle holders (Figure~9).",
        r"A new externals sub-assembly: the fuel line and two oil mist lines (Figure~14).",
    ],
    "lyulka_nuclear_turbojet": [
        r"Compressor and turbine rows are cambered, twisted blades on web disks with drum spacers, banded and shrouded vanes.",
        r"Twelve radial inlet struts in place of eight, and an accessory gearbox with starter-generator, oil pump and hydraulic pump under the compressor (after an AL-7F photograph).",
        r"The reactor core is bored with 37 coolant channels and four control-rod channels, with a control rod under each drive housing.",
        r"Four saddles carry the shaft tunnel up to the vessel; four steady bearings support the long shaft, now hollow.",
    ],
    "naca_lewis_16in_ramjet": [
        r"The cooling coil is wound as four true helices at 1-inch pitch, in place of separate rings, with a water stub at each end.",
        r"The flame-holder gutters have scalloped trailing edges at 1.2-inch pitch for the corrugation in the Figure~3 photograph; two short tubes at the outer rim.",
        r"A new mounts sub-assembly from Figure~1: the flanged pedestal under the spool and the swing link under the diffuser.",
    ],
    "rocketdyne_f1": [
        r"534 ribs on the nozzle tube bundle at the published tube counts: 178 primary tubes down to the 3:1 plane and 356 secondary tubes below it. The hatbands ride on the rib crests.",
        r"Sixteen concentric grooves on the injector face for its ring pattern.",
        r"Flanged fuel inlet elbows on the turbopump, from the R-3896-1 Figure~1-1 photograph.",
    ],
    "tsirkon": [
        r"Wedge fairings ahead of each fin hinge.",
        r"The four raceways are broad light panels (190\,mm wide) as their own part, in place of narrow strips on the case.",
        r"A dark band round the aft end and round bosses at the vane shafts.",
    ],
    "oreshnik": [
        r"An orange ring over the joint between the nose cap and the fairing.",
        r"A round port boss on the instrumentation band.",
    ],
    "spacex_raptor_1": [
        r"The studded methane inlet head above the manifold disc, with the main fuel valve on its neck.",
        r"Thirteen small lines in two layers, where there were seven.",
        r"The dark truss plate on the side of the powerhead, on two struts.",
    ],
    "spacex_raptor_2": [
        r"The studded methane inlet head above the manifold disc, with the main fuel valve on its neck.",
        r"A band clamp on the wrapped pump discharge duct and a thin pipe down into the coolant manifold.",
        r"Five wiring bundles where there was one.",
    ],
    "spacex_raptor_3": [
        r"The large duct down the outside from the oxygen pump to the ring around the chamber, and a thin pipe from that ring to the coolant manifold.",
        r"The machined valve block beside the oxygen pump.",
        r"The methane inlet head above the disc and a joint band on the bell.",
    ],
}
TITLES = {"rocketdyne_f1": "Rocketdyne F-1", "naca_lewis_16in_ramjet": "NACA Lewis 16-inch ramjet",
          "lyulka_nuclear_turbojet": "Lyulka nuclear turbojet", "oreshnik": "Oreshnik", "tsirkon": "Tsirkon",
          "ge_e3_turbofan": "GE E3 turbofan", "nasa_lewis_small_turbojet": "NASA Lewis small turbojet",
          "spacex_raptor_1": "SpaceX Raptor 1", "spacex_raptor_2": "SpaceX Raptor 2", "spacex_raptor_3": "SpaceX Raptor 3"}
# Engines whose latest changes are inside a casing: the latest-changes figures show them with these parts hidden.
CUTAWAY = {
    "ge_e3_turbofan": ["inlet_lip", "inlet", "fan_frame_cowl", "reverser", "tailpipe", "pylon", "core_cowl",
                       # since the 2026-12-25 rebuild
                       "inlet_lip_bulkhead", "inlet_outer_barrel", "inlet_inner_barrel", "inlet_flange", "inlet_bolt",
                       "reverser_sleeve", "reverser_cascade", "blocker_door", "blocker_door_link", "fan_case", "containment_wrap"],
    "nasa_lewis_small_turbojet": ["compressor_casing", "combustor_housing", "turbine_casing", "exhaust_casing",
                                  "casing_split_bolts", "compressor_joint_bolts", "housing_aft_bolts",
                                  "exhaust_fwd_bolts", "inlet_joint_bolts", "compressor_stators"],
    "lyulka_nuclear_turbojet": ["compressor_casing", "compressor_bolts", "pressure_vessel", "turbine_casing",
                                "turbine_bolts", "exhaust_nozzle", "exhaust_nozzle_bolts"],
}
BASELINES = {model: RAPTOR_BASELINE if model.startswith("spacex_raptor") else BASELINE for model in TITLES}
WORK = ROOT / "tmp" / "latex" / "model_fidelity"
OLD = WORK / "baseline" / "models"
RENDER = '{"mode":"render","floor":{"placement":"lowest"}}'
VIEW = "215:25"
DETAIL = '{"position":[-2600,3000,2900],"target":[450,600,0],"up":[0,1,0]}'   # F-1 powerhead, mm


def run(args, cwd=ROOT):
    result = subprocess.run([str(a) for a in args], cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                            errors="replace")
    if result.returncode:
        raise RuntimeError(f"{' '.join(str(a) for a in args[:6])} failed:\n{(result.stderr or result.stdout)[-1500:]}")
    return result.stdout


# A 0.7 tree (a baseline or the previous commit) is built with the cadgen it was written for.
CADGEN_07 = ["uvx", "--no-config", "--managed-python", "--python", "3.13", "--from", "cadgen==0.7.19", "python"]


def legacy_cadgen():
    """A stand-in for 0.7's `cadgen` while a 0.7 source is imported to count its recipes: its build123d proxy is
    build123d, its file decorators leave the function as it is, srgb passes the colour through."""
    import types
    import build123d
    module = types.ModuleType("cadgen")
    module.build123d = build123d

    def decorator(*args, **kwargs):
        return lambda function: function
    for name in ("step", "glb", "stl", "threemf", "dxf"):
        setattr(module, name, decorator)
    module.srgb = lambda colour: colour
    return module


def load(source, name):
    """Import a model source file under its own module name (the baseline and current sources share stems)."""
    for cached in [m for m in sys.modules if m == "lib" or m.startswith("lib.")]:
        del sys.modules[cached]   # each tree brings its own lib/
    if "from cadgen import" in source.read_text(encoding="utf-8"):
        sys.modules["cadgen"] = legacy_cadgen()
    else:
        sys.modules.pop("cadgen", None)
    sys.path.insert(0, str(source.parent))
    try:
        spec = importlib.util.spec_from_file_location(name, source)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    finally:
        sys.path.remove(str(source.parent))


def source_stats(module):
    """What the recipes declare: parts, operations, fasteners, rounded profiles, finishes, sub-assemblies."""
    parts = module.parts()
    ops = [op for _, _, part_ops in parts for op in part_ops]
    return {
        "parts": len(parts), "operations": len(ops),
        "fasteners": sum(op[7] for op in ops if op[0] == "hex_circle") + sum(
            places[0] if isinstance(places, tuple) else len(places) for label, places in getattr(module, "REPEATS", {}).items()
            if module.MATERIALS.get(label) == "fastener"),
        "rounded": sum(op[0] == "lathe" for op in ops),
        "finishes": finish_count(getattr(module, "MATERIALS", {})),
        "groups": len(getattr(module, "GROUPS", {})),
    }


def finish_count(materials):
    """Distinct finishes: 0.7's `materials=` dict ({"definitions": ...}), or the {part label: finish} map since 0.11."""
    if "definitions" in materials:
        return len(materials["definitions"])
    return len(set(materials.values()))


def cached(path, newer_than, make):
    """JSON at `path`, recomputed by make() when it is missing or older than the file it describes."""
    if path.is_file() and path.stat().st_mtime >= newer_than.stat().st_mtime:
        return json.loads(path.read_text(encoding="utf-8"))
    value = make()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=1), encoding="utf-8")
    return value


def faces(step):
    from cad import step as cad_step
    from cad.build123d import leaves
    return sum(len(c.faces()) for c in leaves(cad_step.read(step)))


def extract(commit, paths, tree):
    """Check `paths` out of `commit` into `tree` (once)."""
    tree.mkdir(parents=True, exist_ok=True)
    archive = subprocess.run(["git", "archive", commit, *paths], cwd=ROOT, capture_output=True, check=True)
    subprocess.run(["tar", "-x", "-C", str(tree)], input=archive.stdout, check=True)


def short(commit):
    return run(["git", "rev-parse", "--short", commit]).strip()


def baseline(model):
    """Source statistics and export sizes of the model as it was at its baseline commit, building it once if needed."""
    if BASELINES[model] != BASELINE:   # per-model folder layout: models/<model>/{src,STEP,GLB}, shared models/lib
        commit = BASELINES[model]
        root = WORK / f"baseline_{commit}" / "models"
        source = root / model / "src" / f"{model}.py"
        step, glb = root / model / "STEP" / f"{model}.step", root / model / "GLB" / f"{model}.glb"
        if not source.is_file():
            extract(commit, ["models/lib", f"models/{model}/src"], root.parent)
        if not step.is_file():
            print(f"Building {model} at {commit} for comparison", flush=True)
            run([*CADGEN_07, source], cwd=root.parent)
    else:
        step, glb = OLD / "STEP" / f"{model}.step", OLD / "GLB" / f"{model}.glb"
        source = OLD / "src" / f"{model}.py"
    if not source.is_file():
        OLD.parent.mkdir(parents=True, exist_ok=True)
        archive = subprocess.run(["git", "archive", BASELINE, "models/src"], cwd=ROOT, capture_output=True, check=True)
        subprocess.run(["tar", "-x", "-C", str(OLD.parent)], input=archive.stdout, check=True)
    if not step.is_file():
        print(f"Building {model} at {BASELINE} for comparison", flush=True)
        run([*CADGEN_07, "-c", f"import sys; sys.path.insert(0, '.'); import {model} as m; m.{model}()"], cwd=source.parent)

    def measure():
        return {**source_stats(load(source, f"baseline_{model}")), "faces": faces(step),
                "step_mb": step.stat().st_size / 1e6, "glb_mb": glb.stat().st_size / 1e6 if glb.is_file() else None,
                "commit": BASELINES[model]}
    return cached(WORK / "baseline" / f"{model}.json", step, measure)


def previous(model, commit):
    """Recipe statistics of the model at `commit`, the state before the latest pass, and its exports where they
    have been built (run models/<model>/src/<model>.py inside WORK/previous_<commit> with CADGEN_07)."""
    root = WORK / f"previous_{commit}" / "models"
    source = root / model / "src" / f"{model}.py"
    if not source.is_file():
        extract(commit, ["models/lib", f"models/{model}/src"], root.parent)
    step, glb = (root / model / kind / f"{model}.{kind.lower()}" for kind in ("STEP", "GLB"))
    return {**source_stats(load(source, f"previous_{model}")),
            "step_mb": step.stat().st_size / 1e6 if step.is_file() else None, "glb": glb if glb.is_file() else None}


def current(model):
    source = ROOT / "models" / model / "src" / f"{model}.py"
    step, glb = (ROOT / "models" / model / kind / f"{model}.{kind.lower()}" for kind in ("STEP", "GLB"))
    module = load(source, f"current_{model}")
    if not step.is_file():
        raise FileNotFoundError(f"{step} is missing; run models/{model}/src/{model}.py first")
    result = cached(ROOT / "tmp" / "check" / f"{model}_check.json", step, lambda: check(step))
    log = ROOT / "tmp" / "check" / f"{model}_freecad.log"
    freecad = None
    if log.is_file() and log.stat().st_mtime >= step.stat().st_mtime:
        lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
        freecad = {"ok": sum(line.startswith("OK ") for line in lines), "bad": sum(line.startswith("BAD") for line in lines)}
    return module, {**source_stats(module), "faces": result["faces"], "step_mb": step.stat().st_size / 1e6,
                    "glb_mb": glb.stat().st_size / 1e6, "check": result, "freecad": freecad,
                    "upgraded": hasattr(module, "MATERIALS")}


def snapshot(step, target, camera, display="solid", size=(2400, 1500)):
    """Render a saved STEP unless the image is already newer than it ("render" is the lit preview)."""
    if not target.is_file() or target.stat().st_mtime < step.stat().st_mtime:
        cad_snapshot(step, target, camera=camera, display=display, width=size[0], height=size[1])
    return target.name


def cutaway(step, target, hide, size=(2400, 1100)):
    """Render a saved STEP in the default display with the named parts hidden (those it has), unless the image
    is already newer than it."""
    if not target.is_file() or target.stat().st_mtime < step.stat().st_mtime:
        labels = set(part_labels(step))
        cad_snapshot(step, target, camera=VIEW, display="solid", width=size[0], height=size[1],
                     hide=row_members(hide, labels))
    return target.name


def glb_snapshot(glb, target, camera, size=(2400, 1500)):
    """Render a saved GLB (fast, display only) unless the image is already newer than it."""
    if not target.is_file() or target.stat().st_mtime < glb.stat().st_mtime:
        cad_snapshot(glb, target, camera=camera, display="render", width=size[0], height=size[1])
    return target.name


def figure_corners(module, path):
    """A real profile from the pilot model, as drawn in the recipe and as lathe() rounds it."""
    from lib.shapes import round_profile
    name, points, radius = next((op[1], op[2], op[3]) for _, _, ops in module.parts() for op in ops
                                if op[0] == "lathe" and op[1] == "BearingHousing")
    fig, axes = plt.subplots(1, 2, figsize=(TEXT_WIDTH_IN, 2.5), sharex=True, sharey=True)
    closed = points + [points[0]]
    axes[0].plot([p[0] for p in closed], [p[1] for p in closed], "-")
    axes[0].plot([p[0] for p in points], [p[1] for p in points], "o", markerfacecolor="white", markersize=3.5)
    xs, ys = [], []
    for seg in round_profile(points, radius):
        if seg[0] == "line":
            xs += [seg[1][0], seg[2][0]]
            ys += [seg[1][1], seg[2][1]]
        else:   # three-point arc: draw the circle through the points
            (x1, y1), (x2, y2), (x3, y3) = seg[1:]
            d = 2 * (x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2))
            cx = ((x1 ** 2 + y1 ** 2) * (y2 - y3) + (x2 ** 2 + y2 ** 2) * (y3 - y1) + (x3 ** 2 + y3 ** 2) * (y1 - y2)) / d
            cy = ((x1 ** 2 + y1 ** 2) * (x3 - x2) + (x2 ** 2 + y2 ** 2) * (x1 - x3) + (x3 ** 2 + y3 ** 2) * (x2 - x1)) / d
            import numpy as np
            a1, a2, a3 = (np.arctan2(y - cy, x - cx) for x, y in seg[1:])
            a2, a3 = (a1 + (a - a1 + np.pi) % (2 * np.pi) - np.pi for a in (a2, a3))
            r = np.hypot(x1 - cx, y1 - cy)
            for a in np.linspace(a1, a3, 12):
                xs.append(cx + r * np.cos(a))
                ys.append(cy + r * np.sin(a))
    axes[1].plot(xs, ys, "-")
    for axis, title in zip(axes, ("recipe polygon", f"lathe, radius {radius:.1f} mm")):
        axis.set_aspect("equal")
        axis.set_xlabel("$a$, mm")
        axis.set_title(title, fontsize=10, color=GREY)
        axis.axhline(0, color=INK, linewidth=0.5, linestyle="-.")
    axes[0].set_ylabel("$r$, mm")
    return name, radius, save_figure(fig, path)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--tex-only", action="store_true", help="Write the .tex and figures without compiling")
    parser.add_argument("--no-render", action="store_true", help="Leave out the CAD images")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    WORK.mkdir(parents=True, exist_ok=True)
    plot_style()

    rows, modules = [], {}
    last = short(PREVIOUS)
    for model, title in TITLES.items():
        before = baseline(model)
        modules[model], after = current(model)
        rows.append({"model": model, "title": title, "before": before, "after": after, "previous": previous(model, last)})
    pilot = next(row for row in rows if row["model"] == PILOT)
    module = modules[PILOT]

    from lib.materials import FINISHES
    used = {}
    for _, label, finish, ops in module.SPEC:
        used.setdefault(finish, []).append(label)
    finishes = [{"id": key, **FINISHES[key], "hex": FINISHES[key]["baseColor"][1:], "parts": len(labels)}
                for key, labels in sorted(used.items(), key=lambda item: -len(item[1]))]
    by_label = {label: (finish, ops) for _, label, finish, ops in module.SPEC}
    groups = [{"name": group, "parts": len(labels),
               "fasteners": sum(op[7] for label in labels for op in by_label[label][1] if op[0] == "hex_circle"),
               "rounded": sum(op[0] == "lathe" for label in labels for op in by_label[label][1]),
               "finishes": len({by_label[label][0] for label in labels})}
              for group, labels in module.GROUPS.items()]
    loose = [label for group, label, _, _ in module.SPEC if group is None]

    profile_name, profile_radius, _ = figure_corners(module, WORK / "corners.pdf")
    images = None
    if not args.no_render:
        step, old_step = ROOT / "models" / PILOT / "STEP" / f"{PILOT}.step", OLD / "STEP" / f"{PILOT}.step"
        images = {"before": snapshot(old_step, WORK / "before_solid.png", VIEW),
                  "after": snapshot(step, WORK / "after_solid.png", VIEW),
                  "render": snapshot(step, WORK / "after_render.png", VIEW, RENDER),
                  "detail": snapshot(step, WORK / "after_detail.png", DETAIL, RENDER)}
        gallery = []
        for row in rows:
            if row["after"]["upgraded"] and row["model"] != PILOT:
                gallery.append({"title": row["title"], "image": glb_snapshot(
                    ROOT / "models" / row["model"] / "GLB" / f"{row['model']}.glb", WORK / f"{row['model']}_render.png", VIEW,
                    (2400, 1100))})
        images["gallery"] = gallery
        for row in rows:   # before / after the latest pass, same camera
            model, glb = row["model"], row["previous"].pop("glb")
            if glb is not None and model in CUTAWAY:
                old_step = glb.parents[1] / "STEP" / f"{model}.step"
                row["cutaway"] = True
                row["latest_images"] = {
                    "before": cutaway(old_step, WORK / f"{model}_previous_cutaway.png", CUTAWAY[model]),
                    "after": cutaway(ROOT / "models" / model / "STEP" / f"{model}.step",
                                     WORK / f"{model}_cutaway.png", CUTAWAY[model])}
            elif glb is not None:
                size = (2400, 1100)
                row["latest_images"] = {
                    "before": glb_snapshot(glb, WORK / f"{model}_previous.png", VIEW, size),
                    "after": glb_snapshot(ROOT / "models" / model / "GLB" / f"{model}.glb", WORK / f"{model}_render.png", VIEW, size)}
    for row in rows:
        row["previous"].pop("glb", None)
        row["changes"] = LATEST.get(row["model"], [])

    from cad import step as cad_step
    from cad.build123d import leaves as placed_leaves
    leaves = placed_leaves(cad_step.read(ROOT / "models" / PILOT / "STEP" / f"{PILOT}.step"))
    fastener_faces = sum(len(c.faces()) for c in leaves if by_label[c.label][0] == "fastener")

    mesh = re.search(r"mesh_tolerance=([\d.e-]+), mesh_angular_tolerance=([\d.]+)",
                     (ROOT / "models" / PILOT / "src" / f"{PILOT}.py").read_text(encoding="utf-8"))
    context = {
        "title": "Model fidelity upgrade", "subtitle": "Finishes, rounded edges, fasteners and sub-assemblies",
        "document_id": "CS-TR-002", "revision": "B", "date": f"{date.today().day} {date.today():%B %Y}",
        "baseline": BASELINE, "raptor_baseline": RAPTOR_BASELINE, "previous": last, "latest_dates": LATEST_DATES, "rows": rows,
        "latest_rows": sorted(rows, key=lambda r: (r["after"]["parts"] - r["previous"]["parts"],
                                                   r["after"]["operations"] - r["previous"]["operations"]), reverse=True),
        "native_freecad": [row for row in rows if row["after"]["freecad"]], "pilot": pilot, "pilot_title": TITLES[PILOT],
        "upgraded": [row for row in rows if row["after"]["upgraded"]],
        "pending": [row for row in rows if not row["after"]["upgraded"]],
        "finishes": finishes, "groups": groups, "loose": loose, "images": images,
        "profile_name": profile_name, "profile_radius": profile_radius,
        "tints": [FINISHES[key]["name"].split(", ")[1] for key in module.TINT],
        "tint_from": module.JACKET_CONE * module.IN, "tint_to": module.TINT_END * module.IN,
        "mesh_tolerance": float(mesh.group(1)), "mesh_angle": float(mesh.group(2)),
        "face_ratio": pilot["after"]["faces"] / pilot["before"]["faces"],
        "step_ratio": pilot["after"]["step_mb"] / pilot["before"]["step_mb"],
        "fastener_face_share": fastener_faces / pilot["after"]["faces"],
    }
    output = args.output.resolve() if args.output else ROOT / "models" / "model_fidelity.pdf"
    build("model_fidelity.tex", context, output, WORK, compile_pdf=not args.tex_only)


if __name__ == "__main__":
    main()
