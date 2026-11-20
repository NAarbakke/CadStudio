"""Open this project's saved exports in the CAD Viewer (cad 0.11's server) and check that they read.

    .venv\\Scripts\\python tools\\start_viewer.py ge_e3_turbofan [--format GLB] [--open]
    .venv\\Scripts\\python tools\\start_viewer.py --check-all

The viewer is the cad server's (`cad server start`; this starts it when it is not running). Each file is
registered with `cad viewer --json` and gets a page of its own, /<id>, which follows the file on disk. A STEP
or a GLB is checked with `cad <type> inspect`, which reads the file as the viewer does and counts its parts;
an STL is a single mesh, checked for being non-empty. Results go to tmp/viewer/session.json.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
import webbrowser

from cadcli import cad_exe, run as cad

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models"
FORMATS = ("STEP", "GLB", "STL")


def ensure_server():
    """Start the cad server unless it is running (`cad server status` fails when none is)."""
    if subprocess.run([cad_exe(), "server", "status"], capture_output=True, text=True).returncode:
        print(cad(["server", "start"]).strip(), flush=True)


def register(paths):
    """{absolute path: page url} for the files, and the server's announcement."""
    out = json.loads(cad(["viewer", "--json", "--no-open", *[p.resolve() for p in paths]]))
    if not out.get("ok"):
        raise RuntimeError(out.get("error") or out)
    pages = {Path(d["file"]).resolve(): d["url"] for d in out.get("documents", [])}
    return pages, {k: out.get(k) for k in ("apiUrl", "port", "pid", "start", "action")}


def check(path):
    """{"ok", "parts"} for a STEP or GLB read as a document, {"ok", "bytes"} for an STL."""
    kind = path.suffix.lower().lstrip(".")
    if kind == "stl":
        size = path.stat().st_size
        if size <= 84:   # a binary STL's header and count alone
            raise RuntimeError("Export is empty")
        return {"ok": True, "bytes": size}
    summary = json.loads(cad([kind, "inspect", path.resolve(), "--query", "structure", "--json"]))["summary"]
    parts = summary["parts"]["occurrences"]
    if not parts:
        raise RuntimeError("Document has no parts")
    return {"ok": True, "parts": parts}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("model", nargs="?", help="Source stem, e.g. ge_e3_turbofan")
    parser.add_argument("--format", choices=FORMATS, default="STEP")
    parser.add_argument("--open", action="store_true", help="Open the system browser")
    parser.add_argument("--check-all", action="store_true", help="Check all saved STEP/STL/GLB exports")
    args = parser.parse_args()
    # A model is a folder models/<stem>/ whose src/ holds <stem>.py.
    stems = sorted({path.parent.parent.name for path in MODELS.glob("*/src/*.py")
                    if path.stem == path.parent.parent.name})
    if args.model is not None and args.model not in stems:
        parser.error("Unknown model. Choose: " + ", ".join(stems))
    target = None
    if args.model:
        target = MODELS / args.model / args.format / f"{args.model}.{args.format.lower()}"
        if not target.is_file():
            parser.error(f"Missing {target.relative_to(ROOT)}. Run `cad run models/{args.model}/src/{args.model}.py` first.")
    ensure_server()

    failures, checks = [], {}
    wanted = [target] if target else []
    if args.check_all:
        for stem in stems:
            if not any((MODELS / stem / fmt).is_dir() for fmt in FORMATS):
                print(f"SKIPPED {stem}: never built", flush=True)
                continue
            for fmt in FORMATS:
                path = MODELS / stem / fmt / f"{stem}.{fmt.lower()}"
                ref = path.relative_to(MODELS).as_posix()
                try:
                    if not path.is_file():
                        raise RuntimeError("Export missing; run the model source first")
                    checks[ref] = check(path)
                    wanted.append(path)
                    what = f"{checks[ref]['parts']} parts" if "parts" in checks[ref] else f"{checks[ref]['bytes']:,} bytes"
                    print(f"OK {ref}: {what}", flush=True)
                except Exception as exc:
                    failures.append(ref)
                    checks[ref] = {"ok": False, "error": str(exc)}
                    print(f"FAILED {ref}: {exc}", flush=True)
    steps = [MODELS / s / "STEP" / f"{s}.step" for s in stems if (MODELS / s / "STEP" / f"{s}.step").is_file()]
    pages, server = register(list(dict.fromkeys([*wanted, *steps])) or steps)
    url = pages.get(target.resolve()) if target else (server.get("apiUrl") or "") + "/"
    state = {"checked_at": datetime.now(timezone.utc).isoformat(), "url": url, "server": server, "checks": checks,
             "model_urls": {p.parents[1].name: pages[p.resolve()] for p in steps if p.resolve() in pages}}
    state_path = ROOT / "tmp" / "viewer" / "session.json"
    state_path.parent.mkdir(parents=True, exist_ok=True)
    state_path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    print(f"CAD Viewer on port {server.get('port')}", flush=True)
    print(f"Open: {url}", flush=True)
    print(f"Session and check results: {state_path}", flush=True)
    if args.open and url:
        webbrowser.open(url)
    return 1 if failures else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError) as exc:
        print(f"Viewer error: {exc}", file=sys.stderr)
        raise SystemExit(1)
