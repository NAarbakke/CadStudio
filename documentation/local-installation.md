# Local installation and updates

Inventory recorded on 2026-10-03 on Windows 11; engine updated to cadgen 0.7.19 on 2026-10-10 and migrated to
text-to-cad 0.11.13 on 2026-11-20. Paths are relative to the project root, which is wherever the repository is
cloned.

| Component | Location | Version / role |
|---|---|---|
| `cad` command | `~/.local/bin/cad` (a uv tool; Windows `%APPDATA%\uv\tools\cad`) | text-to-cad 0.11.13: `cad run`, the server, snapshots, inspection, exports, the viewer |
| CAD kernel environment | `~/.cache/cad/base/` (made by the first `cad run`) | build123d 0.13, OpenCascade 8 (OCP 8.0), Python 3.14; where the models build |
| text-to-cad plugin | Claude Code: `text-to-cad@earthtojake`; skills also vendored in `.claude/skills/` | The agent skills (cad, engineering-drawing, fea, pcb, print3d, render, robot-simulation, sendcutsend) |
| Project Python | `.venv/Scripts/python.exe` (Windows) or `.venv/bin/python` (Ubuntu) | Python 3.13 venv with `cad[build123d]==0.11.13`, for the tools, integrations, reports and tests |
| Browser viewer | served by the cad server (`cad server start`), default port 3245 | No separate install |
| Model sources | `models/<model>/src/`, shared code in `models/lib/` | Python geometry and dimension constants |
| text-to-cad examples | `examples/f1/`, `examples/hypercar/`, ... (see `examples/README.md`) | Upstream example projects (v0.11.13), source-only until built |
| Exports | `STEP/`, `STL/`, `GLB/` under each `models/<model>/` | Written by each model's file decorators on `cad run` |
| Report generators | `reports/` | `engineering_report.py`, `latex_report.py`, the LaTeX class and the cross-model fidelity report |
| Report definitions | `reports/` under each `models/<model>/` | YAML report content, LaTeX report script and template |
| Report outputs | the same `models/<model>/reports/` folder | Generated PDF and provenance JSON (ignored by Git) |

## Recreate the environment

Windows (PowerShell):

```powershell
irm https://www.texttocad.dev/install.ps1 | iex   # uv if missing, the cad command, the plugin in each agent app
cad doctor
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pip check
```

Ubuntu: see [Ubuntu setup](ubuntu.md) (`curl -fsSL https://texttocad.dev/install.sh | sh`, then the same venv).

Build a model with `cad server start` once, then `cad run models\<model>\src\<model>.py`. The model scripts
name `cad[build123d]` in their script header because they import `models/lib/` through `sys.path`, where
`cad run` does not look for imports.

## Updates

The cad server installs patch releases by itself (`cad update auto off` turns that off), and the plugin
follows (`cad plugin update auto`). A minor or major release waits for you:

1. Read the migration guide for the release
   (https://github.com/earthtojake/text-to-cad/tree/main/docs/migrations).
2. Run the install command again, then restart the agent apps.
3. Move the pin in `requirements.txt` to the same release and reinstall the venv.
4. Copy the plugin's `skills/` over `.claude/skills/` (they are vendored unmodified).
5. Rebuild every model and compare it with the build before (part labels, volumes, bounding boxes, finishes:
   the comparison in [verification](verification.md)); run `tools/start_viewer.py --check-all`,
   `tools/model_check.py` on changed models and the tests; regenerate affected reports. Record the versions and
   results in [verification](verification.md).

cad sends anonymous usage statistics and crash reports unless turned off: `cad telemetry off`.

Geometry specifications currently remain in Python. Report YAML is active;
the proposed `models/specs/` geometry YAML schema has not been implemented.
See [model specifications](model-specs.md) and
[engineering reports](engineering-reports.md).

The ramjet stem is `naca_lewis_16in_ramjet` across current Python, STEP, STL,
GLB and FreeCAD files. Superseded generic raw exports were retained under
ignored `tmp/renamed_ramjet_exports/`. Historical six-part SolidWorks files
and FreeCAD backups are older revisions, not current nine-part exports.
