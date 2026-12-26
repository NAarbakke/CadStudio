# Verification record

## Rockot launch vehicle, 2026-12-26

`models/rockot_slv` is new: the Rockot / Breeze-KM of the Rockot user's guide (Issue 5, 2011), inside and out, as an assembly of assemblies. 22 components
have a folder, a script and exports of their own; three stage scripts, `breeze_km.py` and `src/rockot_slv.py` only put them together. 330 distinct parts, 2,452
pieces with the repeated ones. `rockot_slv_cutaway.py` leaves out a quarter (1,928 pieces). Stated values, stations, disagreements between sources and
everything assumed: `models/rockot_slv/profile/README.md`.

| Check | Result |
|---|---|
| Overall size | 29,150 mm long and 2,500 mm in diameter as stated in the guide; 2,876 mm over the retro rockets |
| Fairing | 6,735 x 2,500 x 2,620 mm as stated; screw heads stand 2.8 mm proud |
| `tools/model_check.py`, full model | 2,452 pieces valid, no overlap above 1 mm³ in 4,442 of 11,216 neighbouring pairs (repeated pairs left out) |
| `tools/model_check.py`, cutaway | 1,928 pieces valid, no overlap above 1 mm³ in 4,529 of 9,036 neighbouring pairs (repeated pairs left out) |
| Overlap and contact over all 22 components, separate script | 2,639 exact tests: no two pieces share more than 1 mm³, no part that touches nothing |
| Signed volume of every mesh in both GLBs | all 330 and all 342 positive |
| Room in the tanks | Breeze-KM holds the stated propellant; the first stage has room for 72 t where about 82 t are needed (drawn that way in the guide) |
| Engineering report | 27 pages, one drawing sheet; all 2,452 pieces listed in 26 sub-assemblies |
| Project tests | 36 passed; none is for this model |

The contact script ran before the RD-0235's head flange was widened; that engine was tested again on its own (95 tests) and against the parts around it (33).
Its limit is for two pieces: 24 bolts that each cut 0.9 mm³ into that head passed it, and only `model_check.py`, which adds up a row, reported them.
The checks on the saved files are for the STEPs whose SHA-256 starts with 9e7605c0 (vehicle) and 7e3988a2 (cutaway).

Faults found by the checks and repaired: injector head bolts cut into the heads of three engines, neighbouring mounting struts of the RD-0235 crossed, the
first stage's oxidizer line reached 4.8 cm³ into the aft bulkhead, and screws stood in the tail windows' corners. Two cuts had silently done nothing, both with a
tool tangent to the part. The cutaway script loaded its components with `importlib`, which the cad server does not track, so an edited component left the
cutaway's files as they were; it now imports them by name.

No FreeCAD, SolidWorks or SolidCraft build and no fidelity figures have been made for this model.

## Dnepr-1 launch vehicle, 2026-12-26

`models/dnepr_slv` is new: the vehicle of the Dnepr user's guide (Issue 2, 2001), inside and out, in 122 parts and 9 sub-assemblies (350 pieces with
the repeated ones). `dnepr_slv_cutaway.py` builds the same parts with a quarter of the shells and tanks left out (302 pieces). Stated values, stations
read from the guide's cutaway, disagreements between sources and everything assumed: `models/dnepr_slv/profile/README.md`.

| Check | Result |
|---|---|
| Overall size | 34,300 mm long, body 3,000 mm in diameter as stated in the guide; 3,159 mm over the belts |
| Side outline against the guide's cutaway, 213 stations | within 31 mm (one pixel) at 212, within 62 mm at the last |
| `tools/model_check.py`, full model | 350 pieces valid, no overlap above 1 mm³ in 1,416 of 3,538 neighbouring pairs (repeated pairs left out) |
| `tools/model_check.py`, cutaway | 302 pieces valid, no overlap above 1 mm³ in 1,323 of 2,720 neighbouring pairs (repeated pairs left out) |
| Every part touches another part (gap up to 0.5 mm) | all 118 structural parts; the four propellant volumes are drawn a few millimetres clear of the tank walls on purpose |
| Signed volume of every mesh in both GLBs | all 122 positive |
| Spacecraft against the guide's payload envelope | inside, by its dimensions |
| Project tests | 36 passed |

Faults found on the way and repaired: nine overlapping pairs (among them the third stage's front bolts in the adapter foot and the nozzle joint nuts in the
bell), and eight parts that touched nothing (platform A fittings, seam pyro-devices, third-stage tanks and instrument boxes, steering chambers and their
ducts, first-stage gimbals, the rod outside the tail). As `model_check.py` does not look for loose parts, contact was tested with a separate script:
up to three solids of one copy of each part, on the shapes the model script makes.

The kernel returns an invalid solid when a wedge is cut out of the first stage's lower bulkhead, a stack of narrow cones; the cutaway revolves the
remaining 270 degrees instead. No FreeCAD, SolidWorks or SolidCraft build and no fidelity figures have been made for this model.

## SS-27 remade as the Mod 2 on the Oreshnik's stages, 2026-12-26

`models/ss_27` was an outside-only Topol-M. It is now the RS-24 Yars: 57 parts in 7 sub-assemblies, 468 fasteners. The front
section and the 3rd and 2nd stage are read from `models/oreshnik/src/oreshnik.py`, so a change there reaches both models. New are the
interstage, the first stage, a fitting on the fairing and the red stripe. Sources, measurements and doubts:
`models/ss_27/profile/README.md`. Payload, post-boost system, instruments and motors are simplified placeholders.

Faults found by the checks and repaired before this version: a joint frame inside the interstage cut 5.7 L into the 2nd stage's case
and grain, and the first stage's aft dome reached 0.8 cm³ into the aft skirt. The stripe is 3 mm thick, because the case's mesh
showed through at 1.5 mm.

| Check | Result |
|---|---|
| Shared parts against the Oreshnik's recipes | 36 of 40 identical; the other four differ on purpose: triangles cleared round the fitting, three payload cones, and the bolts and screws at the 2nd stage's aft joint |
| Stations against five launch photographs, each fitted with scale and perspective | rings within 50 mm (one pixel is 35 to 140 mm) |
| Side outline against the drawing, shared area | 0.985 (largest differences: 49 mm at the nose cap, 36 mm at the nozzle; one pixel is 20 mm) |
| `tools/model_check.py` on the saved STEP | 57 of 57 parts valid, no overlap above 1 mm³ in 186 of 186 neighbouring pairs |
| Every part, and one piece of every row, touches another part | 92 of 92 parts and rows |
| FreeCAD build against the STEP | 57 of 57 parts, 100.00 % overlap |
| SolidCraft import against the STEP | 57 of 57 parts by volume and centroid; four are reported as open bodies, as on the Oreshnik; the preview looks right |
| Project tests | 36 passed; two of them are for this model |

The outline was scored against edges traced from fig08's Yars, because `render_check.py` loses the dark body against the dark ground.
The checks on the saved file are for the STEP whose SHA-256 starts with ffebd229.

Change to shared code: `ss_27` is now on the Y-up list in `integrations/blender/scene.py`; without it the missile lay on its side.

## Oreshnik exterior after the drawing, 2026-12-25

`models/oreshnik` was reviewed against the Luftlage drawing (`profile/article/fig01.jpeg`) and its outside rebuilt: smooth nose,
triangle rows, blisters, dashed joint rings, alignment marks, ring notches, port, silver line and dark finishes. It has 41 parts
in 6 sub-assemblies. Measured stations and remaining departures: `models/oreshnik/profile/README.md`. The payload,
post-boost system, instruments and motors are still simplified placeholders; only the repairs below changed them.

Faults found in the earlier model and repaired: four actuator blocks of `post_boost_stage` touched nothing (they now stand on
brackets), both nozzle flanges ended 6 to 7 mm short of the nozzle, and the notes gave the closure rings 12 x M16 bolts where the
model has 16 x M12. The four guide pins on the aft face of the same part broke into its rounded edge, a face SolidCraft could not
close; they moved 3 mm outward, to radius 718.

The two blisters were first one arc turned about its own chord. The project's volume comparison passed in SolidCraft, but its
preview drew each as a whole ring, and FreeCAD's nose cap differed by 1.7 L. They now have ball-shaped ends of radius 12 and come
through right in both, so look at the SolidCraft preview as well as the comparison.

| Check | Result |
|---|---|
| Saved STEP of the earlier model against its source, part by part | 35 of 35 the same |
| Nose outline against nine points read from the drawing | within 8 mm (one pixel is 12 mm) |
| Side outline against the drawing, shared area | 0.983 (earlier model 0.982, same settings) |
| `tools/model_check.py` on the saved STEP | 41 of 41 parts valid, no overlap above 1 mm³ in 136 of 136 neighbouring pairs |
| Every part, and one piece of every row, touches another part | 67 of 67 parts and rows |
| FreeCAD build against the STEP | 41 of 41 parts, 100.00 % overlap |
| SolidCraft import against the STEP | 41 of 41 parts by volume and centroid; four are reported as open bodies; the preview looks right |
| Project tests | 34 passed |

`model_check.py` does not look for loose pieces, so the contact check was a separate script; on the earlier model it finds the
floating blocks.

Outline score: `render_check.py`'s `overlay` with box 228,212,1306,362, flipped, reference tolerance 8 and a model tolerance of 3.
With the tool's own model tolerance of 40 the score is 0.970, because the ivory band is taken for the light background.

`cad step snapshot` returned an earlier picture of this STEP path after a rebuild. The report's section view was therefore drawn
again from a copy under a new name; its other two views were compared with fresh ones and were current.

Changes to shared code: `lib/shapes.py` has two new ops, `contour` (a profile of lines and arcs) and `tiles` (pieces of a thin layer
on a curved skin). The FreeCAD builder has both, and also `cut_<op>`.

## Turbofan rebuilt from the design tables, 2026-12-25

`models/ge_e3_turbofan` was modelled again from NASA's component design reports (sources and remaining departures:
`models/ge_e3_turbofan/profile/README.md`). It has 232 distinct parts, 5,127 in place, in 12 sub-assemblies.

| Check | Result |
|---|---|
| Every distinct part one valid solid | 232 of 232 |
| `tools/model_check.py` on the saved STEP | no overlap above 1 mm³ in 4,993 of 43,389 neighbouring pairs (up to six copies of each row); six false alarms cleared |
| Mixer and vane bushes against everything near them, all 1,991 differing positions, second boolean setting | largest common volume 0.008 mm³ |
| Overlaps, mesh booleans over all copies of the 414 kinds of neighbouring pair, before the two repairs below | only the bushes, wrongly taken for touching faces; the mixer nuts were missed |
| Turning parts against fixed parts and the other spool, as (x, r) silhouettes | no contact outside the bearings |
| Compressor blade tip clearance, exact, stages 1 to 10 | 0.59 to 0.60 mm (0.6 drawn) |
| Every mesh in the GLB faces outward | 232 of 232 |
| Project tests | 33 passed |

The silhouettes are drawn on a 0.5 mm grid, so gaps below about 1 mm were not measured this way, except at the compressor tips.
The mesh booleans work on meshes within 0.04 mm of the surface (0.4 mm on the nacelle, fan case, mixer and plug).

The exact check found two real faults, both repaired: the 72 mixer nuts stood in the lobed skin (it now starts inside the
bolt circle, 4.5 mm clear of the nuts), and the necks of the vane bushes sank up to 0.9 mm into the sloping compressor casing.

`common_volume()` in `integrations/compare.py`, which `model_check.py` uses, let OpenCascade alter the shapes it was given. Parts
read from STEP and tested many times then took gigabytes, and a planted 0.5 mm overlap was missed. It now leaves its inputs
alone (`tests/test_overlap.py`), and a hit counts only if it shows at two of three boolean settings. **Overlap results in this
file from before 2026-12-25 come from the old version and have not been repeated**, so they may have missed something.

Changes to shared code: `lib/airfoils.py` is new; `lib/shapes.py` can place rows of copies (`row()`, `repeats=`) and take
a finished solid (`part`). Raptor 2, the small turbojet and the ramjet were built with the old and the new `shapes.py`: all 75 parts
have the same volume, faces and bounds. `tools/model_check.py` measures copies once, tests a sample of each row (`--copies`) and
can share the work between processes (`--jobs`); it gives the same result as before on Oreshnik and the small turbojet.

Not redone for the new geometry: the FreeCAD, SolidWorks and SolidCraft copies, `ge_e3_turbofan_refined.step`, `Blender/refined/`
and `models/model_fidelity.pdf`, which all still show the earlier model.

## Migration to text-to-cad 0.11.13, 2026-11-20

The text-to-cad plugin, the vendored skills (`.claude/skills/`, now the eight 0.11 skills), the example
projects (`examples/`, upstream `models/` at v0.11.13) and the engine moved from cadgen 0.7.19 to cad 0.11.13
(build123d 0.13 on OpenCascade 8), Windows 11. The plugin was installed with text-to-cad's own installer,
which also installs the `cad` command. The models now build with `cad run`.

Code changes: model imports and file decorators (`@glb(..., tolerance=, angle=)`, absolute mm and degrees in
place of 0.7's relative tolerance and radians); finishes moved from `@step(materials=)` into each part
(`lib/materials.py` `look()`: a PBR look on physics with no density, so no mass is implied);
`from cadgen import build123d` became `import build123d`; STEP reads use `leaves(step.read(...))`;
`integrations/compare.py` uses OCP 8's `List_TopoDS_Shape`; the tools and reports call the `cad` command
through `tools/cadcli.py`; `tools/start_viewer.py` was rewritten for the 0.11 viewer;
`tools/patch_cadgen_windows.py` was removed (it patched 0.7.19 internals that no longer exist).

All ten models were rebuilt cold and each STEP compared with the 0.7.19 STEP built before the migration,
part by part (occurrence path, volume by adaptive integration, bounding box, colour):

| Model | Parts | Volume (L) | Result | Cold build |
|---|---:|---:|---|---:|
| `spacex_raptor_3` | 25 | 360.9339 | identical | 33 s |
| `tsirkon` | 34 | 1703.7083 | identical | 22 s |
| `spacex_raptor_2` | 33 | 366.4343 | identical | 26 s |
| `spacex_raptor_1` | 39 | 362.6855 | identical | 38 s |
| `naca_lewis_16in_ramjet` | 16 | 125.5139 | identical | 67 s |
| `oreshnik` | 35 | 10966.5378 | identical | 77 s |
| `nasa_lewis_small_turbojet` | 26 | 13.2003 | identical | 123 s |
| `lyulka_nuclear_turbojet` | 26 | 4415.8125 | identical | about 6 min |
| `rocketdyne_f1` | 43 | 4326.5696 | identical | 527 s |
| `ge_e3_turbofan` | 32 | 2725.2640 | identical | 1044 s |

"Identical": the same part labels and tree, each part's volume within 1e-6 relative, its bounding box within
0.01 mm and its colour the same (0.7's reader returned linear RGB, 0.11's sRGB; compared after conversion).
The root label is now the name given to `assemble()` (`SpaceX Raptor 3`), and the STEP names each part's finish.
STEP bytes differ from the 0.7 exports. GLB files are 3 to 8 times smaller at the converted tolerances
(Raptor 3 9.9 to 2.9 MB), and showed no faceting in a lit snapshot of the whole model.

Also on 2026-11-20: `tools/model_check.py` on Raptor 3 (25 parts, 360.9 L, ALL OK); `tools/render_check.py`
(all five views, with a hidden part and the XY section); `tools/start_viewer.py`; `pip check`; 11 of the 13
project tests pass. The other two (`test_engineering_report.py`: `component_rows` called without its `module`
argument) have failed since 994fc41 and are not caused by the migration. Not run: the FreeCAD and SolidWorks
comparisons, `model_check.py` on the other nine models, and regeneration of the engineering reports and
`model_fidelity.pdf` (their STEP hashes changed, so they need rebuilding).

## Tsirkon and Oreshnik fidelity upgrade, 2026-10-16

Both models were rebuilt to the fidelity standard: a finish per part, rounded or chamfered turned parts,
named sub-assemblies, bolted joint frames, closure rings and skin screw rows.

| Export | Parts | `tools/model_check.py` |
|---|---|---|
| `tsirkon.step` | 32 in 5 sub-assemblies | OK, 75 pairs tested, envelope x -50...8570 mm |
| `oreshnik.step` | 34 | OK, 93 pairs tested, envelope x 0...13000 mm |

`model_check.py` first reported `post_boost_stage` of Oreshnik invalid although the part is valid as
read from the STEP: the fuzzy booleans of the pair test raise shape tolerances in place and the validity
test ran afterwards. Validity is now tested before the booleans.

Tsirkon was built in FreeCAD (`integrations/freecad/freecad_build.py`): every part matches the cadgen
part at 100.00 % overlap. Oreshnik stopped at `ic_shell` (a Draft polar array of crossing `LatticeRibs` plates is no
valid base for a boolean); `integrations/freecad/freecad_builder.py` now fuses such arrays, and all 34 Oreshnik parts
match at 100.00 %. Not rebuilt in SolidWorks. The two models were reviewed as Render-display GLB snapshots
(`tmp/check/<model>_render.png`). The 13 project tests passed.

## Engineering reports, 2026-10-17

Every model has a manifest `models/<model>/reports/<model>.yaml` and a generated
`<model>_engineering_report.pdf` and `.json` beside it (10 reports, 6-7 pages each: overview, exterior, plan and section
views, specifications, sub-assembly and component tables, sources and assumptions, an A3 general arrangement).
The generator now paginates tables, renders exteriors from the GLB, supports `scale: auto`, and when the kernel's
hidden-line projection fails on a spline face (`hot_gas_manifold` of the Raptors) turns that revolved part about the
axis, or leaves it out and says so on the sheet. The fidelity report (`models/model_fidelity.pdf`) was regenerated on 2026-10-17 with all seven upgraded models; its gallery now renders from the GLB files, because the 300 s STEP snapshot limit failed on the larger models.

## Turbofan nacelle upgrade, 2026-10-10 (recorded 2026-10-16)

The GE E3 nacelle was split into four sections (inlet with a separate lip skin, fan frame cowl,
reverser, tailpipe) in a new `nacelle` sub-assembly: 22 parts in 5 sub-assemblies, up from 18 parts.
The saved `ge_e3_turbofan.step` (built 2026-10-10 23:35) has 22 parts and passed `tools/model_check.py`:
every part a valid solid, no two parts intersecting (64 pairs tested), envelope x −1590…4580 mm,
Ø2489 mm (matches Table I). Not rebuilt in FreeCAD or SolidWorks, and the fidelity report was not
regenerated.

The 13 project tests passed on 2026-10-16.

## Engine update to cadgen 0.7.19, 2026-10-10

cadgen and the text-to-cad plugin were updated from 0.7.10 to 0.7.19 (Windows 11).
`pip check` found no broken requirements, the 13 project tests passed and
`tools/patch_cadgen_windows.py` patched the four worker launch sites.

`tools/start_viewer.py --check-all` completed successfully for all 21 expected
exports on viewer 0.7.19. The launcher was adapted to that viewer's HTTP routes:
files are named by absolute path, the compiled tree comes from the file's
catalog row, and the server reports the folder it was started in, not a served root.

| Saved STEP | Assembly parts |
|---|---:|
| `rocketdyne_f1.step` | 42 |
| `naca_lewis_16in_ramjet.step` | 15 |
| `lyulka_nuclear_turbojet.step` | 13 |
| `oreshnik.step` | 18 |
| `tsirkon.step` | 17 |
| `ge_e3_turbofan.step` | 18 |
| `nasa_lewis_small_turbojet.step` | 21 |

`models/tsirkon/src/tsirkon.py` was rebuilt on the new engine and passed
`tools/model_check.py` (17 parts, 1654.2 L, no intersections). The other six
exports were read as saved and not rebuilt, and no model was visually reviewed
in the browser after the update.

## Per-model folders, Raptor models and nuclear turbojet upgrade, 2026-10-10

Sources and exports moved to `models/<model>/{src,STEP,STL,GLB,FreeCAD,SolidWorks}` with the shared
code in `models/lib/`. All seven existing models were rebuilt from their new locations on cadgen 0.7.19.

`tools/model_check.py` on the rebuilt STEP files (every part a valid solid, no two parts intersecting):

| Saved STEP | Parts | Result |
|---|---:|---|
| `spacex_raptor_1.step` (new) | 36 | OK, envelope 3100 x Ø1300 mm |
| `spacex_raptor_2.step` (new) | 30 | OK, envelope 3100 x Ø1300 mm |
| `spacex_raptor_3.step` (new) | 21 | OK, envelope 3100 x Ø1300 mm |
| `lyulka_nuclear_turbojet.step` (upgraded) | 23 | OK |
| `ge_e3_turbofan.step` | 18 | OK |
| `naca_lewis_16in_ramjet.step` | 15 | OK |
| `nasa_lewis_small_turbojet.step` | 21 | OK (one boolean hit on the rotor cleared as a false hit) |
| `oreshnik.step` | 18 | OK after the four PBCS struts were moved aft of the PBV frame (they overlapped it by 97,703 mm3) |

The Raptor models and the nuclear turbojet were reviewed as Render-display GLB snapshots
(`tmp/check/<model>_render.png`). The Raptor layout was then reworked against the SpaceX photographs (`models/spacex_raptor_1/profile/README.md`) and rebuilt, then dressed with swept ducts (the new `sweep` op), small lines, controllers and wiring; the part counts above are the final models. The three Raptors were also built in FreeCAD
(`integrations/freecad/freecad_build.py`): every part matches the cadgen part at 100.00 % overlap.
The upgraded nuclear turbojet was not rebuilt in FreeCAD.

`tools/start_viewer.py --check-all` read all 30 exports of the ten built models on viewer 0.7.19 and
skipped the text-to-cad example projects, which have never been built.

## Viewer and saved exports, 2026-10-03

Viewer version: 0.7.10. Served folder: the project's `models/` directory
(Windows 11 at the time of this record).

`tools/start_viewer.py --check-all` completed successfully for all 21 expected
exports. Each STEP's current assembly JSON and native component geometry
could be read over HTTP. Every GLB and STL could be downloaded and was non-empty.

| Saved STEP | Assembly parts |
|---|---:|
| `rocketdyne_f1.step` | 12 |
| `naca_lewis_16in_ramjet.step` | 9 |
| `lyulka_nuclear_turbojet.step` | 13 |
| `oreshnik.step` | 18 |
| `tsirkon.step` | 17 |
| `ge_e3_turbofan.step` | 12 |
| `nasa_lewis_small_turbojet.step` | 14 |

Each STEP was selected from the viewer's file panel and visually checked in
Chrome after geometry finished loading. This confirms file switching and
browser rendering for the saved exports. It does not certify dimensions,
clearances or manufacturing suitability, or prove that an export matches
unbuilt source edits. The viewer never runs a model source when it opens a file.

Reproduce the access checks from the project root:

```powershell
.venv\Scripts\python tools\start_viewer.py --check-all   # Windows
```

```bash
.venv/bin/python tools/start_viewer.py --check-all       # Ubuntu
```

The launcher writes its machine-readable session to ignored
`tmp/viewer/session.json`. An invocation with `--check-all` includes individual
export results; a subsequent invocation without it replaces the record with
links and server information only. Run the check again to refresh the results
after rebuilding exports, reinstalling cadgen or restarting the viewer.

## Ramjet rename and report framework, 2026-10-03

- The old and renamed STEP both contained nine components and matching CAD
  volumes within relative tolerance `1e-9`: `119497291.45811792 mm3`.
- The current six-page engineering report was rendered and visually reviewed
  on every page: four A4 narrative/render/table pages and two A3 dimensioned
  vector drawing sheets. Final drawing paths and text remained within page bounds.
- Five engineering-report tests passed: duplicate YAML keys, unit conversion,
  invalid coordinates/units, density-to-mass conversion and unknown materials,
  and missing component/material assignments. The tests were rerun after the
  viewer/documentation update and all five passed.
- `pip check` found no broken requirements after the report dependencies
  were installed.

The report paths, generation command and YAML schema are documented in
[engineering reports](engineering-reports.md). Geometry dimensions remain in
Python; report definitions use YAML. Unknown material and mass values remain
unknown unless explicit evidence or density assignments are supplied.

Historical geometry and native FreeCAD/SolidWorks verification remains in
the main README. Those results apply to the revisions described there; they
were not all rerun during the viewer repair.
