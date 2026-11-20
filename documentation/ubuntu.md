# Ubuntu setup

## Status

Until 2026-11-20 the project could not install on Linux: cadgen 0.7.19 required
`cadquery-ocp-novtk>=7.9,<8`, and 7.9 was published with Windows wheels only. text-to-cad 0.11.13
(the migration of 2026-11-20) runs on OpenCascade 8 (`cadquery-ocp-novtk` 8.0, which has Linux wheels), so
that blocker is gone. **These steps have not yet been run on Ubuntu**; the models themselves were rebuilt
and compared on Windows only.

## Not supported on Linux

- **SolidWorks** (`integrations/solidworks/`): COM automation, Windows only.
  The scripts stop with a message on Linux.
- **Autodesk Fusion** (`integrations/fusion/`): runs inside Fusion, which is
  Windows and macOS only.

FreeCAD (`integrations/freecad/`) works if `freecadcmd` is on the PATH
(`sudo apt install freecad`), or set `FREECADCMD` to its path.
Onshape (`integrations/onshape/`) needs internet access and `requests`.

## Steps

System packages (names are typical for Ubuntu 24.04; add any that `cad doctor`
or a missing shared library asks for):

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip git curl libgl1 libglu1-mesa
```

text-to-cad (uv if missing, the `cad` command, the plugin in each agent app):

```bash
curl -fsSL https://texttocad.dev/install.sh | sh
cad doctor
```

From the project root:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Build and view:

```bash
cad server start
cad run models/naca_lewis_16in_ramjet/src/naca_lewis_16in_ramjet.py
.venv/bin/python reports/engineering_report.py models/naca_lewis_16in_ramjet/reports/naca_lewis_16in_ramjet.yaml
.venv/bin/python tools/start_viewer.py naca_lewis_16in_ramjet --open
```

LaTeX reports (optional) need a TeX installation that provides `latexmk` and
LuaLaTeX:

```bash
sudo apt install -y latexmk texlive-luatex texlive-latex-recommended texlive-fonts-recommended texlive-science lmodern
```

## Path conventions

The other docs show Windows (PowerShell) and Ubuntu commands side by side. On
Ubuntu, `.venv/bin/python` replaces `.venv\Scripts\python` and forward slashes
replace backslashes in paths.
