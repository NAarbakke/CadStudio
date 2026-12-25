# GE/NASA E3 turbofan

CAD model of the Energy Efficient Engine, a two-spool, long-duct mixed-flow turbofan, rebuilt on 2026-12-25 from NASA's
component design reports. Axis = +X, x = 0 at the fan leading edge, +Y up, millimetres.

**Not every file in this folder shows the new engine.** For the current model, open `STEP/ge_e3_turbofan.step`.

## Which files are current

Status on 2026-12-25. Update these tables whenever a file is rebuilt or removed.

### New engine

| File | Contents | Built |
|---|---|---|
| `src/ge_e3_turbofan.py`, `src/e3_*.py` | the model's source; edit this | 2026-12-25 |
| `STEP/ge_e3_turbofan.step` | exact solids, 269 MB; use this one in other CAD programs | 2026-12-25 |
| `GLB/ge_e3_turbofan.glb` | mesh with colours and finishes, 97 MB | 2026-12-25 |
| `STL/ge_e3_turbofan.stl` | mesh only, 494 MB | 2026-12-25 |
| `Blender/ge_e3_turbofan.blend`, `.png` | scene and exterior picture | 2026-12-25 |
| `Blender/ge_e3_turbofan_cutaway.png`, `ge_e3_turbofan_cutaway_core.png` | cutaway pictures, made with `Blender/cutaway.py` | 2026-12-25 |
| `reports/ge_e3_turbofan_engineering_report.pdf`, `.json` | 18-page report; the `.json` holds the SHA-256 of the STEP it describes | 2026-12-25 |
| `reports/ge_e3_turbofan.yaml` | text and settings of that report | 2026-12-25 |

### Old engine

These were made from earlier versions of the model and do not update themselves.

| File or folder | Shows | Built |
|---|---|---|
| `SolidCraft/` | the 32-part model | 2026-12-23 |
| `STEP/ge_e3_turbofan_refined.step` | the 32-part model with revised surfaces | 2026-12-14 |
| `Blender/refined/` | scene, picture and parts of that revised version | 2026-12-14 |
| `FreeCAD/` | an earlier, simpler version | 2026-10-10 |
| `SolidWorks/` | the first 12-part version, as native SolidWorks features | 2026-09-25 to 26 |
| `../model_fidelity.pdf` | report on several models; its turbofan pages are out of date | 2026-11-14 |

To tell them apart: the new engine has 5,127 parts and a nacelle 6,266 mm long. The version before it had 32 parts and
a 6,033 mm nacelle.

`profile/` holds the source reports and figures, not a model.

### In git

Git tracks `src/`, `reports/ge_e3_turbofan.yaml` and this file. The exports, Blender files, report PDF and `profile/` are
ignored, so they exist only on this computer. The new engine's files can be rebuilt with the commands below. The old
copies cannot be rebuilt from the current source, so deleting them is permanent.

## What is modelled

232 distinct parts, 5,127 in place. Every blade, vane, bolt and bearing element is a part of its own.

| Sub-assembly | Distinct parts | Contents |
|---|---:|---|
| `fan_module` | 9 | spinner, disk, 32 fan blades with part-span shrouds, quarter-stage booster and its vanes |
| `fan_frame` | 10 | fan case, splitter, frame, 64 inner and 34 bypass outlet guide vanes |
| `sumps_and_shafts` | 26 | fan shaft, low-pressure shaft, five main bearings, sump walls |
| `hp_compressor_rotor` | 17 | ten stages of dovetailed blades on disks and drum |
| `hp_compressor_stator` | 30 | casing, inlet guide vanes, stators |
| `variable_vane_gear` | 21 | bushes, levers and unison rings for the inlet guide vanes and stators 1 to 6 |
| `combustor` | 20 | split diffuser, double-annular combustor, 30 fuel nozzles, 60 swirl cups |
| `hp_turbine` | 21 | high-pressure shaft, two stages with fir-tree blade roots, casing |
| `lp_turbine` | 47 | five stages, clearance-control tubes |
| `rear_frame_and_exhaust` | 7 | 12-strut frame, 18-lobe mixer, plug |
| `nacelle` | 14 | inlet, cowls, cascade thrust reverser, tailpipe, pylon stub |
| `accessories` | 10 | gearbox, accessories, control unit |

## Accuracy

- **From NASA's design tables:** airfoil chord, angles, thickness and counts, gas path at the blade edges, bearing sizes.
- **Read from scanned drawings:** disks, casings, frames, combustor and nacelle, about ±3 mm in the core and ±10 mm on the
  nacelle.
- **Assumed:** bolt sizes and counts, blade root details, vanes per segment, seal teeth, swirl cup interiors, accessory shapes.
- **Left out:** cooling passages and film holes (the airfoils are solid), shaft splines, vane actuators, engine mounts,
  harnesses, and pipework beyond the fuel manifolds and cooling air tubes.

Sources, table by table, and the full list of departures: `profile/README.md`.

## Checks on the current STEP

- All 232 distinct parts are valid solids.
- No overlap above 1 mm³ in 4,993 of 43,389 neighbouring pairs. This tests up to six copies from each row, not every copy.
- The mixer and the compressor vane bushes, both repaired during the rebuild, were checked in all 1,991 differing positions.

Method and full results: `documentation/verification.md`, first section.

## Rebuilding

Run from the project root. Keep 10 GB of memory and 2 GB of disk free for the model build.

```powershell
# STEP, STL and GLB: about 23 min from nothing, 6 to 9 min after an edit
cad server start
cad run models\ge_e3_turbofan\src\ge_e3_turbofan.py

# overlap check, engineering report, Blender scene with a full-size picture
.venv\Scripts\python tools\model_check.py models\ge_e3_turbofan\STEP\ge_e3_turbofan.step
.venv\Scripts\python reports\engineering_report.py models\ge_e3_turbofan\reports\ge_e3_turbofan.yaml
.venv\Scripts\python integrations\blender\blender_build.py ge_e3_turbofan --view quarter --render --force
```

The cutaway pictures start from the Blender scene. Run this in `Blender/`; the last word is `whole` or `core`:

```powershell
blender --background ge_e3_turbofan.blend --python cutaway.py -- ge_e3_turbofan_cutaway.png 2200 24 whole
```

### Bringing the old copies up to date

None of these has been tried with the new engine yet.

| Copy | How |
|---|---|
| SolidCraft | `.venv\Scripts\python integrations\solidcraft\solidcraft_import.py ge_e3_turbofan --preview --force` |
| SolidWorks | open SolidWorks and log in, then `.venv\Scripts\python integrations\solidworks\solidworks_import.py models\ge_e3_turbofan\STEP\ge_e3_turbofan.step`; gives plain solids in `SolidWorks/imported/`, not editable features |
| FreeCAD | open the STEP in FreeCAD; `freecad_build.py` cannot build the new blade shapes |
| Refined versions | no replacement planned; they are revisions of the old engine |
| `../model_fidelity.pdf` | `.venv\Scripts\python reports\model_fidelity.py` |
