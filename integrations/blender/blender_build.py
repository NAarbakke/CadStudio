"""Build an editable Blender scene from one or more CadStudio GLB exports."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
MODELS = HERE.parents[1] / "models"


def blender_executable():
    explicit = os.environ.get("BLENDER")
    if explicit:
        return explicit
    found = shutil.which("blender")
    if found:
        return found
    if sys.platform == "win32":
        base = Path(os.environ.get("ProgramFiles", "C:/Program Files"))
        return base / "Blender Foundation/Blender 5.2/blender.exe"
    if sys.platform == "darwin":
        return "/Applications/Blender.app/Contents/MacOS/Blender"
    return "blender"


def paths(model, out=None):
    """Resolve a project name or an explicit GLB without making any directories."""
    source = Path(model)
    if source.suffix.lower() != ".glb":
        if source.name != model or source.suffix or model in ("", ".."):
            raise ValueError(f"Expected a model name or .glb path, got {model!r}")
        source = MODELS / model / "GLB" / f"{model}.glb"
    if not source.is_file():
        raise ValueError(f"No export at {source}. Build the model with cad run first.")
    source = source.resolve()
    folder = source.parent
    if folder.name.lower() == "glb":
        folder = folder.parent
    return source, (out or folder / "Blender").resolve() / f"{source.stem}.blend"


def jobs(args):
    """Check the whole batch before launching Blender, including duplicate output names."""
    result = []
    seen = set()
    for name in args.models:
        source, dest = paths(name, args.out)
        if dest in seen:
            raise ValueError(f"Two inputs would write {dest}")
        seen.add(dest)
        for path in [dest] + ([dest.with_suffix(".png")] if args.render else []):
            if path.exists() and not args.force:
                raise ValueError(f"{path} exists. Choose another --out or use --force to replace it.")
        result.append((source, dest))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("models", nargs="+", help="model names or GLB paths")
    parser.add_argument("--out", type=Path, help="override each model's Blender/ folder")
    render = parser.add_mutually_exclusive_group()
    render.add_argument("--render", action="store_true", help="also render a full-size PNG with Cycles")
    render.add_argument("--draft", action="store_true", help="also render a half-size low-sample PNG")
    parser.add_argument("--view", choices=("studio", "quarter", "side", "front"), default="studio")
    parser.add_argument("--up", choices=("auto", "Y", "Z"), default="auto", help="up axis of the CAD source")
    parser.add_argument("--weathered", action="store_true", help="add editable grain, scuffs and patina to CAD finishes")
    parser.add_argument("--force", action="store_true", help="allow replacing generated files")
    args = parser.parse_args()
    mode = "draft" if args.draft else "render" if args.render else "save"
    args.render = mode != "save"
    try:
        batch = jobs(args)
    except ValueError as error:
        parser.error(str(error))

    # Run each import in an isolated, fresh process. Blender uses its own Python and
    # NumPy, and only needs the project environment for the cad.blender loader.
    import cad
    packages = Path(cad.__file__).resolve().parent.parent
    for source, dest in batch:
        command = [blender_executable(), "--background", "--factory-startup", "--disable-autoexec",
                   "--python-exit-code", "1", "--python", HERE / "scene.py", "--",
                   packages, source, dest, args.view, args.up, mode, "weathered" if args.weathered else "clean"]
        try:
            run = subprocess.run(command)
        except FileNotFoundError:
            parser.error(f"Blender not found at {command[0]}. Set BLENDER to the executable path.")
        if run.returncode:
            raise SystemExit(f"Blender failed for {source.name} (exit {run.returncode})")
        print(f"Scene: {dest}", flush=True)


if __name__ == "__main__":
    main()
