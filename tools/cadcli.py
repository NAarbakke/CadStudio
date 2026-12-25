"""The text-to-cad `cad` command, as the tools and reports call it (cad 0.11).

cad 0.11 is a command (`cad`, a uv tool the text-to-cad installer puts in ~/.local/bin), not a module of this
project's venv: snapshots, inspection and the viewer go through its server (`cad server start`). This module
finds the command and spells its snapshot options from what 0.7's `python -m cadgen.cli` took:

    0.7 (cadgen.cli)                     0.11 (cad)
    --display render                     --preview (lit, in the parts' finishes)
    --hide <occurrence ref>              {"hidden": [part labels]} in --display; labels are refs now
    --mode section --section XY          {"clip": {"axis": "z"}} in --display (the plane's normal axis)
    --mode list                          part_labels(): `cad step inspect --query structure --json`
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

SECTION_AXIS = {"XY": "z", "XZ": "y", "YZ": "x"}


def cad_exe() -> str:
    found = shutil.which("cad")
    if found:
        return found
    for folder in (Path.home() / ".local" / "bin", Path(os.environ.get("APPDATA", "")) / "uv" / "tools" / "cad" / "Scripts"):
        for name in ("cad.exe", "cad"):
            if (folder / name).is_file():
                return str(folder / name)
    raise SystemExit("the `cad` command was not found: install text-to-cad (documentation/local-installation.md)")


def run(args, *, cwd=None, check=True) -> str:
    result = subprocess.run([cad_exe(), *map(str, args)], cwd=cwd, capture_output=True, text=True)
    if check and result.returncode:
        raise RuntimeError(f"cad {' '.join(map(str, args[:2]))} failed ({result.returncode}): "
                           f"{(result.stderr or result.stdout).strip()}")
    return result.stdout


def part_labels(step) -> list[str]:
    """The labels of a STEP's parts (each a ref `hidden` takes): its leaves' occurrence paths, last name."""
    summary = json.loads(run(["step", "inspect", Path(step).resolve(), "--query", "structure", "--json"]))["summary"]
    paths = set(summary.get("unweighed") or [])
    for material in summary.get("materials") or []:
        paths.update(material.get("parts") or [])
    return sorted({p.rsplit("/", 1)[-1] for p in paths})


def row_members(names, labels) -> list[str]:
    """The part labels that `names` stand for: a label itself, or for a row of copies (lib/shapes.py row()) all of its
    <name>_001, <name>_002... A name that is neither is left out."""
    found = []
    for name in names:
        found += [name] if name in labels else sorted(l for l in labels if re.fullmatch(re.escape(name) + r"_\d{3,}", l))
    return found


def snapshot_args(src, out, *, camera=None, display="solid", width=None, height=None, hide=(), section=None):
    """Arguments of `cad <step|glb> snapshot` for 0.7-style options (display "render" is the lit preview)."""
    kind = "glb" if Path(src).suffix.lower() == ".glb" else "step"
    args = [kind, "snapshot", Path(src).resolve(), Path(out).resolve()]
    if camera:
        args += ["--camera", camera]
    if width:
        args += ["--width", width]
    if height:
        args += ["--height", height]
    shown = {"mode": "solid" if display in (None, "render") else display}
    if hide:
        shown["hidden"] = list(hide)
    if section:
        shown["clip"] = {"axis": SECTION_AXIS.get(section, section.lower())}
    if display == "render":
        args.append("--preview")
        if len(shown) > 1:
            args += ["--display", json.dumps(shown)]
    else:
        args += ["--display", json.dumps(shown) if len(shown) > 1 else shown["mode"]]
    return args


def snapshot(src, out, **options):
    run(snapshot_args(src, out, **options))
    return Path(out)
