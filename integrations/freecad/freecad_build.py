"""Build a model as a parametric FreeCAD document and check it against the model's STEP (cad).

    .venv\\Scripts\\python integrations\\freecad\\freecad_build.py MODEL [--no-verify]

Evaluates models/<MODEL>/src/<MODEL>.py parts() here (FreeCAD's Python has no cad), writes the recipes
as JSON, runs integrations/freecad/freecad_builder.py in freecadcmd, and saves
models/<MODEL>/FreeCAD/<MODEL>.FCStd. Then each part is compared with the cad part like solidworks/solidworks_verify.py
(volume, fuzzy-boolean overlap). FreeCAD 1.x; set FREECADCMD if it is not in the default place.
"""
import argparse
import importlib
import json
import os
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "models"))  # the shared lib/
if sys.platform == "win32":
    FREECADCMD_DEFAULT = str(pathlib.Path(os.environ["LOCALAPPDATA"]) / "Programs/FreeCAD 1.1/bin/freecadcmd.exe")
else:
    FREECADCMD_DEFAULT = "freecadcmd"  # on PATH after `apt install freecad`
FREECADCMD = os.environ.get("FREECADCMD", FREECADCMD_DEFAULT)


def recipes(model):
    from lib.shapes import blade_section, frame, round_profile, sweep_path

    def placed(segs, origin=(0, 0, 0), axis=(1, 0, 0)):
        """The lines and arcs of a profile, moved from (a, r) to model coordinates; and the axis direction."""
        x, _, z = (tuple(v) for v in frame(axis))
        return [(s[0], *[tuple(o + z[i] * a + x[i] * r for i, o in enumerate(origin)) for a, r in s[1:]]) for s in segs], z
    parts = []
    for label, color, ops in importlib.import_module(model).parts():
        out = []
        for op in ops:
            if op[0] == "loft":  # hand FreeCAD the exact section points build123d lofts through
                kind, name, x, sections, n = op
                op = (kind, name, x, [(s[0], blade_section(x, *s)) for s in sections], n)
            elif op[0] == "lathe":  # the rounded profile as lines and arcs in model coordinates
                kind, name, points, radius, origin, axis, chamfer = (*op, *((0, 0, 0), (1, 0, 0), False)[len(op) - 4:])
                segs, z = placed(round_profile(points, radius, chamfer), origin, axis)
                op = (kind, name, segs, origin, z)
            elif op[0] == "contour":  # built like a lathe, from the lines and arcs as given
                kind, name, segs, origin, axis = (*op, *((0, 0, 0), (1, 0, 0))[len(op) - 3:])
                segs, z = placed(segs, origin, axis)
                op = ("lathe", name, segs, origin, z)
            elif op[0] == "tiles":
                kind, name, segs, *rest = op
                op = (kind, name, placed(segs)[0], *rest)
            elif op[0] == "sweep":  # the path as lines and arcs, the same ones build123d sweeps along
                kind, name, points, dia, radius = op
                op = (kind, name, sweep_path(points, radius), dia)
            elif op[0] in ("hex_circle", "pin_circle"):  # the op frame build123d places the pattern in
                kind, name, origin, axis, *rest = op
                op = (kind, name, origin, *[tuple(v) for v in frame(axis)], *rest)
            out.append(op)
        parts.append((label, color, out))
    return {"model": model, "parts": parts}


def verify(model, steps):
    import build123d as bd
    from cad import step
    from cad.build123d import leaves
    from compare import compare
    ref = {c.label: c for c in leaves(step.read(ROOT / "models" / model / "STEP" / f"{model}.step"))}
    lofted = {n for n, _, ops in importlib.import_module(model).parts() if any(o[0] in ("loft", "duct") for o in ops)}
    ok = True
    for f in sorted(steps.glob("*.step")):
        good, v_fc, v_cad, note = compare(bd.import_step(str(f)), ref[f.stem], f.stem in lofted)
        ok &= good
        print(f"{'OK ' if good else 'BAD'} {f.stem:24s} FreeCAD {v_fc / 1e6:9.4f} L  cad {v_cad / 1e6:9.4f} L  {note}", flush=True)
    print("ALL OK" if ok else "PROBLEMS FOUND")
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("model")
    ap.add_argument("--no-verify", action="store_true")
    args = ap.parse_args()
    out = ROOT / "models" / args.model / "FreeCAD" / f"{args.model}.FCStd"
    out.parent.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(ROOT / "models" / args.model / "src"))
    work = pathlib.Path(tempfile.mkdtemp(prefix=f"fc_{args.model}_"))
    (work / "steps").mkdir()
    (work / "recipe.json").write_text(json.dumps(recipes(args.model)), encoding="utf-8")
    env = dict(os.environ, FC_JSON=str(work / "recipe.json"), FC_OUT=str(out), FC_STEPS=str(work / "steps"))
    run = subprocess.run([FREECADCMD, str(ROOT / "integrations" / "freecad" / "freecad_builder.py")],
                         env=env, capture_output=True, text=True)
    log = run.stdout + run.stderr
    for line in log.splitlines():
        if line.startswith(("FC_", "Traceback")) or "Error" in line:
            print(line)
    if "FC_SAVED" not in log:
        raise SystemExit(f"FreeCAD build failed:\n{log[-3000:]}")
    if not args.no_verify:
        sys.path.insert(0, str(ROOT / "integrations"))
        sys.exit(0 if verify(args.model, work / "steps") else 1)


if __name__ == "__main__":
    main()
