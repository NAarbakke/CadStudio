# Blender scenes from CadStudio

Use the Python CAD model for dimensions and part geometry. Use its Blender scene for
camera angles, lighting, material experiments and presentation. Each part arrives as
a mesh, so the Blender file has no CAD feature history. Editing it leaves the CAD source alone.

Open the [eight-model visual review](blender-review.html) locally to compare the previews
and read the suggested changes. The gallery uses generated files in each model's
`Blender/` folder. To reproduce all eight views after the GLBs have been built, use
the E3 command below and the following batch for the seven remaining models.

```powershell
.venv\Scripts\python integrations\blender\blender_build.py nasa_lewis_small_turbojet lyulka_nuclear_turbojet naca_lewis_16in_ramjet burevestnik ss_27 oreshnik tsirkon --draft
```

## First scene

Use the [project environment](local-installation.md) and a local Blender installation.
The integration was tested on Windows with Blender 5.2.3 LTS and the project's Python 3.13
environment with `cad==0.11.13`. It uses Blender's bundled Python and the project's
`cad.blender.load`. No Blender add-on or separate installation of `bpy` is needed.

Run the following from the repository root. The first two commands are only needed
if the GLB is missing or out of date.

```powershell
cad server start
cad run models\ge_e3_turbofan\src\ge_e3_turbofan.py
.venv\Scripts\python integrations\blender\blender_build.py ge_e3_turbofan --view quarter --draft
```

Open `models/ge_e3_turbofan/Blender/ge_e3_turbofan.blend`. The scene opens in the
camera view. Press **Numpad 0** to leave the camera, **Home** to frame visible objects
and **F12** to render. The lighting and floor are in the **Studio** collection. The
floor is hidden in the viewport and visible in the render. The saved scene retains
full resolution even when the PNG beside it is a draft.

The launcher looks for `BLENDER` first, then `blender` on PATH, then the default
Windows 5.2 or macOS installation. For another location, set
`$env:BLENDER = 'D:\Tools\Blender\blender.exe'` in PowerShell. On Linux, use
`.venv/bin/python` and put Blender on PATH or set `BLENDER` to its executable.

## More views and batches

Each input gets a fresh Blender background process. Pass one or more model names
or paths to self-contained GLB files. The command checks the entire list for missing
files, output collisions and existing work before it starts.

```powershell
.venv\Scripts\python integrations\blender\blender_build.py nasa_lewis_small_turbojet naca_lewis_16in_ramjet --draft
.venv\Scripts\python integrations\blender\blender_build.py ge_e3_turbofan --view front --render --out tmp\fan
.venv\Scripts\python integrations\blender\blender_build.py models\naca_lewis_16in_ramjet\GLB\naca_lewis_16in_ramjet.glb --view side --out tmp\profile
```

| Option | Result |
|---|---|
| No render option | Saves a compressed, editable `.blend` with the camera and lights. |
| `--draft` | Also renders a half-size PNG with 8 Cycles samples. |
| `--render` | Also renders a full-size PNG with 32 Cycles samples. |
| `--weathered` | Adds editable colour variation, streaks, patina and fine bump texture to plain CAD materials. |
| `--view studio` | Default elevated three-quarter view. |
| `--view quarter` | Looks more directly along the X axis, with some side visible. |
| `--view front` or `--view side` | Looks from negative X or negative Y respectively. |
| `--up Y` or `--up Z` | Overrides the source up axis for this batch. |
| `--out DIR` | Saves the batch under a different folder, useful for alternate views. |
| `--force` | Allows replacement of existing outputs. Save hand-edited copies elsewhere first. |

The camera fits the projected mesh bounds. The frame is landscape (1920 × 1080),
square (1440 × 1440) or portrait (1080 × 1920) depending on the view. Pictures are
framed separately, so their on-screen sizes cannot be compared as a scale drawing.

The importer preserves the GLB's metre conversion, assembly hierarchy, names and
material settings. For the original Y-up CadStudio models it rotates the **CAD orientation**
parent by 90° around X. The newer Z-up exports and unrecognised filenames keep their
source orientation. Use `--up Y` if a renamed legacy export appears sideways.
The camera fits the initial pose. Check framing again after moving parts or changing poses.

Generated scenes and previews under `models/<name>/Blender/` are ignored by Git.
Regeneration starts from the current GLB. There is no automatic merge or live sync
with changes made in Blender.

## Review the surface changes

Open the local [before-and-after comparison](fidelity.html) and choose a model.
The slider compares each saved view with the same camera and lighting.
The three engine STEP revisions have the suffix `_refined.step` beside their
originals. Their revised Blender scenes and the five material studies are in
`models/<name>/Blender/refined/`. The gallery also links to the local reference
images from each engine's `profile/` folder. These assets are generated or stored
locally and are excluded from Git.

The new finish is optional. After rebuilding a GLB from the model source, this
example makes a separate weathered scene.

```powershell
.venv\Scripts\python integrations\blender\blender_build.py ge_e3_turbofan --view quarter --weathered --draft --out tmp\e3-review
```

Open the **Shading** workspace, select a mesh and adjust **Wear** on the
**CadStudio** node in its material. Zero keeps the imported colour and roughness
and disables the grain. The group is shared, and the sliders belong to each
material. The procedural texture follows the assembly parent and needs no
external image files. The wear settings are artistic estimates. Transparent
materials and shaders with existing colour, roughness or normal links are skipped.
