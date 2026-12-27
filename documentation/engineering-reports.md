# Engineering PDF reports

`reports/engineering_report.py` combines CAD renders, specification tables,
component measurements, material/mass entries, sources and vector engineering
drawings in one PDF. Its report definition is a YAML file in the model's own
`models/<model>/reports/` folder.
The NACA Lewis 16-inch ramjet is the first working example. For analysis
documents with equations and plots, see [LaTeX reports](latex-reports.md).

## Generate

From the CadStudio root. Windows (PowerShell):

```powershell
.venv\Scripts\python -m pip install -r requirements.txt
cad run models\naca_lewis_16in_ramjet\src\naca_lewis_16in_ramjet.py
.venv\Scripts\python reports\engineering_report.py models\naca_lewis_16in_ramjet\reports\naca_lewis_16in_ramjet.yaml
```

Ubuntu (see [Ubuntu setup](ubuntu.md)):

```bash
.venv/bin/python -m pip install -r requirements.txt
cad run models/naca_lewis_16in_ramjet/src/naca_lewis_16in_ramjet.py
.venv/bin/python reports/engineering_report.py models/naca_lewis_16in_ramjet/reports/naca_lewis_16in_ramjet.yaml
```

Renders are drawn by the `cad` command (`cad step snapshot`, `cad glb snapshot`; the cad server must be
running), the drawings and measurements by the `cad` library in the venv.

The generator can regenerate the model first with `--build` (`cad run` of the source). By default it
reports the saved STEP revision. `--reuse-renders` reuses image files only when
the STEP, source and manifest hashes match. `--output <path>.pdf` chooses a
different final destination.

The default deliverables are:

- `models/<model>/reports/<model>_engineering_report.pdf`
- `models/<model>/reports/<model>_engineering_report.json` with full input hashes, measured
  volume, geometry-validity result, component count and page sizes.

Intermediate images and drawing sheets live under ignored `tmp/reports/`.
Final reports are generated artifacts in the same folder and are ignored by Git; retain the
generator, manifest and model source in Git.

Every model in `models/` has a manifest, `models/<model>/reports/<model>.yaml`, and its PDF and JSON are written
beside it. Tables and text continue on further pages when they do not fit one. The component inventory lists the
sub-assembly of each part from the model's `GROUPS`. To build all of them, one at a time:

```powershell
foreach ($m in Get-ChildItem models -Directory) { $y = "models\$($m.Name)\reports\$($m.Name).yaml"; if (Test-Path $y) { .venv\Scripts\python reports\engineering_report.py $y } }
```

## Define another report

Copy the example manifest and update its model paths, title, document ID,
views, dimensions and references. Paths in manifests are relative to the
CadStudio root, so the generator can be launched from any working directory.

`schema_version: 1` requires `title`, `model.source`, `model.step`, `renders`
and `drawings`. Optional fields include `subtitle`, `summary`, `status`,
`document_id`, `revision`, `specifications`, `sources`, `assumptions`,
`materials` and `part_materials`. Duplicate YAML keys are rejected.

Renders have unique `id` filenames, a `camera` preset or `azimuth:elevation`,
and a display preset such as `render` (the lit preview) or `solid`. A section uses
`mode: section` and a plane such as `section: XY` (the clip plane normal to Z). `hide` names actual STEP
component labels; an unknown label stops the report.

A render with `source: glb` is made from the model's GLB (`models/<model>/GLB/<model>.glb`, or
`model.glb` in the manifest) instead of the STEP: it is much faster and copes with the large engines,
but cannot hide parts or cut sections. Use it for the exterior and plan views and keep `mode: section`
and `hide` renders on the STEP. The STEP part listing that `hide` needs is only read when a render hides parts.

A render with `image: models/<model>/renders/<name>.png` puts in a finished picture, such as one made with Blender, as it is.
The report does not check that the picture is newer than the model: draw it again after a rebuild.

Each drawing creates an ISO A-series sheet using cad's engineering drawing
API (`cad.eng_drawing`). Geometry is projected from the saved STEP with hidden-line removal.
The default layout has top, front and right views in third-angle arrangement.
Custom `views` specify view names and their centre positions `at` in sheet mm.
`parts` optionally selects named components; no simplified outline replaces
the selected geometry.

`scale` is the model-to-paper ratio: `0.0625` is 1:16. `scale: auto` picks the largest standard scale at which the
three views of the whole model fit an A3 sheet. Native A3 drawing pages
are appended without resizing. Print those pages at actual size to retain the
title-block scale. Report narrative pages are A4.

Dimensions are grouped by view. Supported types are `overall`, `linear`,
`diameter`, `radius` and `note`. Overall extents come from the projected CAD;
linear dimensions measure two model-space points; radius/diameter callouts
require the feature's centre and radius. There is no arbitrary dimension-text
override. Literal coordinates are in model millimetres. A coordinate can bind
to a numeric Python model constant:

```yaml
type: linear
p1: [0, 0, 0]
p2: [{parameter: X_EXIT, unit: in}, 0, 0]
orientation: h
```

Bindings support `mm`, `in` and `m`, and apply unit conversion before drawing.
The named constant is read from the model source without building the model.
Geometry remains in Python; report YAML cannot override geometry parameters.
Choose callout points that belong to the feature or datum being measured.

## Materials and mass

Display colours do not imply physical materials. Unknown materials and masses
remain unknown. To calculate a component's model mass, supply a material with
an explicit positive density and assign its ID to an actual STEP label:

```yaml
materials:
  example_material:
    name: Documented material grade
    density_kg_m3: 7800
part_materials:
  component_label: example_material
```

The number above illustrates the format; it is not a ramjet assignment.
Calculated mass uses `CAD volume in mm3 * density in kg/m3 * 1e-9`. It describes
the simplified solid model, not a reported complete-engine dry mass. Identify
material evidence in the report's source and assumption notes.

## Verify

```powershell
.venv\Scripts\python -m unittest discover -s tests   # Windows
```

```bash
.venv/bin/python -m unittest discover -s tests       # Ubuntu
```

The generator rejects invalid geometry, unknown components/materials, invalid
units, duplicate keys, non-finite coordinates and invalid densities. cad
checks the vector drawing document and reports annotation/layout notices.
Page overflow is rejected rather than emitting clipped tables or paragraphs.
Review the rendered PDF pages after changing a manifest; drawing callout
placement and legibility still need visual inspection.
