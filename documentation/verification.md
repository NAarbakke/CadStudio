# Verification record

## DF-ZF glide vehicle, 2026-12-27

`models/df_zf_hgv` is new: the DF-ZF (WU-14), the hypersonic glide vehicle of the Chinese DF-17 missile, exterior only, as an assembly of assemblies. 6 components have a folder, a script and
exports of their own, and so has the flared launch adapter, which only the parade version shows. `src/df_zf_hgv.py` has the paint of the live rounds on Chinese state television,
`src/df_zf_hgv_parade.py` that of the parades. The bodies are solid and the base is closed by a plain plate. Stated values, how the shape was measured and everything assumed:
`models/df_zf_hgv/profile/README.md` (not in git).

| Check | Result |
|---|---|
| Overall size | about 4,545 mm long, 1,038 mm wide, 1,516 mm over the side fins; **no size of the vehicle is published**, the scale comes from the stated 11 m of the whole missile, and 5 per cent on that length is 5 per cent on everything |
| Shape | one symmetric shape and eight cameras fitted together to photographs of 2019, 2022 and 2025; half of the 276 numbers met within 5 mm, 12 mm root mean square |
| Built parade model drawn through six of the cameras beside the photographs | outline, fins, edge of the white nose, joint and adapter in the same places; the lettering was then shortened, the lower side edge smoothed and three of the views drawn again; after the last change, to the adapter, one |
| Shape against the live rounds | outlines ahead of the fins agree within a third of a pixel in two pictures, seen at 50 and 80 degrees of roll; the pictures are too small to prove that the shape is the same |
| Least certain | the rear half of the underside, hidden or dark in every picture; the base, never seen |
| `tools/model_check.py` | live version 12 parts, parade version 16 parts, all valid, no overlap above 1 mm³ in all 28 and 32 neighbouring pairs |
| Contact, separate script | every solid of both versions touches its neighbour: 23 and 33 solids; after the last change only the adapter's parts were tested again |
| Signed volume of every mesh in both GLB files | all positive |
| Studio pictures, `render/photos.py` | five, each looked at |
| Engineering report | 7 pages, one drawing sheet, each looked at; all 12 parts listed in 6 components |
| Project tests | 36 passed; none is for this model |

The checks on the saved files are for the STEP files whose SHA-256 start with 96f633be (live) and 0994b1d5 (parade). No FreeCAD, SolidWorks or SolidCraft build and no fidelity figures have been
made for this model, and no flight or heating was calculated.

## Jet wing with JetCat P400 engines, 2026-12-27

`models/jet_wing` is new: the four-engine jet wing of Jetman Dubai as flown in 2015, inside and out, as an assembly of assemblies. 16 components have a folder, a script and exports of their own:
five of the wing, nine of the engine, the engine installation and the harness. `engine_jetcat_p400/src/jetcat_p400.py` puts one engine together, `jetcat_p400_cutaway.py` leaves out a quarter of it, and
`src/jet_wing.py` puts everything together. 556 pieces, 111 in the engine with its clamp. The wing's outline is measured in photographs and the engine's outside follows JetCat's drawing; the inside of the wing
and most of the engine's inside are assumed. What is stated, measured and assumed: `models/jet_wing/profile/README.md` (not in git).

| Check | Result |
|---|---|
| Overall size | engine 376 mm long, 148 mm case, 198.4 mm over the clamp, as in JetCat's drawing; wing 2,015 mm over the tip plates, measured to +/-66 mm (about 2 m is stated) |
| Model points through the solved cameras | leading edge within 3 mm, trailing edge at the tip 5 to 11 mm, starters 7 to 30 mm, tip plates 0 to 18 mm; lower corners of the tip plates 56 to 65 mm off in the flight photograph, which shows another plate. The same photographs gave the numbers |
| Independent photograph | six points of the outline within 9 to 40 mm, inner corner of the trailing-edge notch 89 mm |
| `cad model interference` | no two parts share volume: 556 parts of the wing, 111 of the engine |
| Loose parts, separate script | engine: all 173 solids hang together; wing, installation and harness: none loose. Limit 0.25 mm; a screw planted clear of its hole was reported |
| Parts inside the wing against the skins' own formula | about 30,000 points, none beyond the inner faces except at the shared holes |
| Validity | all 173 solids of the engine and all 280 of the rest |
| Signed volume of every mesh in the GLBs | all positive |
| Studio pictures, `render/photos.py` | seven, each looked at; the three of the engine at full size, the four of the wing are half-size drafts. The engineering report's manifest is written, but the report has not been built |
| Project tests | 36 passed; none is for this model |

The first build of the whole wing had 104 overlapping pairs and 13 loose groups, although every part was valid alone. The parachute opening had not been cut out of the centre skins, because the tool's sides lay
exactly in their end faces; the ribs' slots were up to 4 mm off; fuel ports stood under a spar, a filler over a rib; batteries, wiring and parachute packs hung in the air. One overlap was the
kernel's mistake: it took a pipe in the open bay for part of the skin above one drilled hole, and stopped when the hole was moved.
The cutaway was looked at but not checked for overlaps or loose parts: the cut leaves pieces without their holders on purpose. No loads, masses, flight or engine performance were calculated.
The checks on the saved files are for the STEP files whose SHA-256 start with ecbf0873 (wing) and 0ce82c76 (engine). No FreeCAD, SolidWorks or SolidCraft build and no fidelity figures have been made for this model.

## SS-26 Iskander, 2026-12-27

`models/ss_26_iskander` is new: the 9M723 missile of the Iskander-M system as loaded and launched at Kapustin Yar on 2 March 2018, exterior only, as an assembly of
assemblies. 9 components have a folder, a script and exports of their own; four section scripts and `src/ss_26_iskander.py` only put them together. 69 distinct parts, 174
pieces with the repeated ones. The bodies are solid and the rear opening is closed by a cover. Stated values, stations, how they were measured and everything assumed:
`models/ss_26_iskander/profile/README.md` (not in git).

| Check | Result |
|---|---|
| Overall size | 7,185 mm long and 920 mm in diameter, as published; other sources round the length to 7.2 or 7.3 m |
| Stations | two photographs of 2014 and 2018 solved with a camera each, 1.7 pixels on average (root mean square); 18 stations of the model within 9 mm of that solution |
| How sure the stations are | the photographs barely fix the length: solutions with the end of the skin from 6,830 to 7,070 mm fit about as well, so a station counted from the tip is good to about 50 mm |
| Model drawn through both cameras beside the photographs | outline, fins, rings, stencils, side locks and bands in the same places; the bands of 2014 are mounted the other way up |
| `tools/model_check.py` | 174 pieces valid, no overlap above 1 mm³ in 346 of 473 neighbouring pairs (repeated pairs left out) |
| Overlap and contact, separate script | no overlap; three parts that had stood 1 to 3 mm off their neighbours were found and seated |
| Signed volume of every mesh in the GLB | all 69 positive |
| Engineering report | 9 pages, one drawing sheet, each looked at; all 174 pieces listed in 9 components |
| Studio pictures, `render/photos.py` | four, each looked at; the ones of the bands and the tail were drawn from the build before the last one, which only changed the letters of the front support mark |
| Project tests | 36 passed; none is for this model |

The separate script ran over all components once, and after the last changes again over the changed ones in groups. It compares round bodies by sampled points, which cannot
see an overlap below 0.3 mm; `model_check.py` is exact. The checks on the saved files are for the STEP whose SHA-256 starts with 26c48c7b. No FreeCAD, SolidWorks or
SolidCraft build and no fidelity figures have been made for this model.

## SS-X-29 Sarmat, 2026-12-26

`models/ss_x_29_sarmat` is new: the RS-28 Sarmat as launched on 12 May 2026, exterior only, as an assembly of assemblies. 5 components in `exterior/` have a folder, a
script and exports of their own; `src/ss_x_29_sarmat.py` only puts them together. 51 distinct parts, 648 pieces with the repeated ones. The bodies are solid, and a plain
drum stands in place of the engines. Stated values, stations, how they were measured and everything assumed: `models/ss_x_29_sarmat/profile/README.md` (not in git).

| Check | Result |
|---|---|
| Overall size | 35,300 mm long and 3,000 mm in diameter as stated by CSIS and FRS; about 3,090 mm over the raceways and belts |
| Stations | fitted to five pictures of 2022 and 2026 at once; most agree within about 0.15 m, the tail is less certain |
| Model beside the film of 12 May 2026, three cameras | tip, raised cover on it, rows of triangles, belts, seams and light dots in the same places |
| Grey of the body against the white belts, same camera and same measurement | 0.24-0.26 in the film, 0.235 in the model; nearly neutral in both |
| Cover on the tip and raised covers | outline measured on two frames of the film of 2022 whose camera is level with the nose, 25 mm per pixel; where the cover on the tip ends comes from three cameras of 2026 and that frame, within about 10 degrees |
| `tools/model_check.py` | 648 pieces valid, no overlap above 1 mm³ in 551 of 2,011 neighbouring pairs (repeated pairs left out) |
| Contact and overlap between components, separate script | all 1,665 solids touch the model; no overlap |
| Signed volume of every mesh in the GLB | all 51 positive |
| Engineering report | 10 pages, one drawing sheet; all 648 pieces listed in 5 sub-assemblies |
| Studio pictures, `render/photos.py` | four, each looked at; drawn from the GLB of the same build |
| Project tests | 36 passed; none is for this model |

Two versions came before this one. The first showed the white missile of April 2022. The second had the livery of May 2026, but its body was judged by eye and came out too dark and too olive,
and the part on the tip was an open plate held off the skin, which looked like a loose ring. A bright patch beside the tip had been taken for sky; in the sharpest still it is far brighter than the sky.
What that part is for is not published. `model_check.py` also found two belt blocks that overlapped on the short arc beside a raceway; the arc now has one block, and the separate script, which
had missed it, tests such pairs too.
The checks on the saved files are for the STEP whose SHA-256 starts with 6efc418b.

The scripts in `nose_section/` and `second_stage/` are drafts of an inside that was given up. The model takes the places of the base locks, the fairing's outline, the screws of the round covers and a few
stations from three of them (`payload_fairing.py`, `instrument_section.py`, `stage2_aft.py`). The other four (`payload_placeholder.py`, `stage2_tanks.py`, `stage2_main_engine.py`,
`stage2_vernier_engine.py`) are unused and not checked, and one part of the last does not build. No FreeCAD, SolidWorks or SolidCraft build and no fidelity figures have been made for this model.

## SS-N-32 Bulava, 2026-12-26

`models/ss_n_32_bulava` is new: the RSM-56 Bulava in the plain dark paint of launches from submarines in service, exterior only, as an assembly of assemblies. 9 components have a folder, a
script and exports of their own; four stage scripts and `src/ss_n_32_bulava.py` only put them together. 53 distinct parts, 831 pieces with the repeated
ones. `src/ss_n_32_bulava_flight_test.py` is the same missile in the black, white and orange checks of the flight tests (59 distinct parts, 856 pieces). Stated values, stations, disagreements between sources and everything assumed: `models/ss_n_32_bulava/profile/README.md`.

| Check | Result |
|---|---|
| Overall size | 12,100 mm long and 2,000 mm in diameter as stated in the START data; 2,067 mm over the bulge of the tail |
| Nose outline against the drawing of 19.12.2010, 22 points | within 14 mm (one pixel is 16.8 mm) |
| First stage with its tail | 3,793 mm; 3.8 m is stated |
| Paint | no checks, stripes or orange in the photographs of the 2016 and 2018 salvos; two lighter rings in the 2016 one, placed as measured there (+/-100 mm) |
| `tools/model_check.py` | 831 pieces valid, no overlap above 1 mm³ in 295 of 1,469 neighbouring pairs (repeated pairs left out); flight-test model: 856 pieces valid, no overlap in 384 of 1,554 |
| Overlap and contact over the 9 components, separate script | no overlap and no part that touches nothing in 194 tests; screw heads that sank into the nose cone and the cable covers had been found and repaired before |
| Signed volume of every mesh in the GLB | all 53 positive, and all 59 of the flight-test model |
| Engineering report | 8 pages, one drawing sheet |
| Project tests | 36 passed; none is for this model |

The separate script ran on the in-service model only, in four groups that overlap at the stage joints. The checks on the saved files are for the STEPs whose
SHA-256 starts with 85357097 (in service) and d19b852c (flight test).

`src/solid_stage.py` and the folders `airframe`, `motor_case`, `propellant_charge`, `ignition_system` and `nozzle_*` are unused drafts. The model does not
import them, and they are not checked. No FreeCAD, SolidWorks or SolidCraft build and no fidelity figures have been made for this model.

## Shtil-1 launch vehicle, 2026-12-26

`models/shtil_1_slv` is new: the Shtil-1, the satellite launcher made from the submarine-launched R-29RM (SS-N-23), as it flew on 7 July 1998 with Tubsat-N and
Tubsat-N1; inside and out, as an assembly of assemblies. 22 components have a folder, a script and exports of their own; `payload.py`, `third_stage.py`, `upper_composite.py`,
`second_stage.py`, `first_stage.py` and `src/shtil_1_slv.py` only put them together. 417 distinct parts, 1,960 pieces with the repeated ones. `shtil_1_slv_cutaway.py` leaves out a
quarter (1,571 pieces), `shtil_1_slv_loaded.py` adds the launch adapter (2,087 pieces). No dimensioned drawing is public: stated values, stations read from one small published cutaway,
disagreements between sources and everything assumed are in `models/shtil_1_slv/profile/README.md` (not in git).

| Check | Result |
|---|---|
| Overall size | 14,800 mm long and 1,900 mm in diameter as stated; 1,980 mm envelope with what sits on the outside; 15,300 mm with the adapter |
| `tools/model_check.py`, full model | 1,960 pieces valid, no overlap above 1 mm³ in 5,339 of 11,603 neighbouring pairs (repeated pairs left out) |
| `tools/model_check.py`, cutaway | 1,571 pieces valid, no overlap above 1 mm³ in 4,935 of 9,304 neighbouring pairs (repeated pairs left out) |
| Overlap test on the exported meshes, separate script without the CAD kernel | vehicle 4,973 pairs, with adapter 5,046, cutaway 4,602: no vertex lies deeper than 1 mm in another part |
| Contact, component by component, separate script | on the first version: no part that touches nothing; repeated parts judged by kind, not one by one. On the meshes of the final vehicle and cutaway, with two copies of each part that repeats: every piece lies within 1.2 mm of another; those of four parts (steering chambers, end blocks, nose and deck clamps) rest only on a piece of their own part |
| Signed volume of every mesh in the three GLBs | all 417, 413 and 428 positive |
| Room in the tanks | 30.4 t of propellant, measured before the propellant bodies were taken out; the real vehicle weighs 40.3 t at lift-off, so the modelled tanks are too small by several tonnes |
| Engineering report | 31 pages, one drawing sheet; all 1,960 pieces listed in 21 sub-assemblies |
| Studio pictures, `render/photos.py` | eleven, each looked at in full size; those of the nose and the satellites are of an earlier build, which looks the same there |
| Project tests | 36 passed; none is for this model |

The first run of `model_check.py` on the finished vehicle found 58 overlapping pairs in 13 groups, although most components had passed a check of their own: some had been edited after it, both big
tanks had never had one, and one fault was invisible to it. The RD-0244's cooling ring ran through the nozzle wall (578 cm³); the kernel's cut had split the ring without
taking anything away, and its intersection then returned zero. `manifold()` in `shtil_frame.py` now builds the three engines' cooling rings and compares their volume with
an integral. The mesh test was written for this kind of fault. In the old file it found that one and 15 more of the 24 kinds of overlap `model_check.py` listed, and no others; it cannot see an
overlap where no vertex lies inside the other part, so it adds to `model_check.py` and does not replace it.

Also repaired: the rings at the aft bulkheads of both stages stood in the bulkhead and the propellant, cable connectors in the tail reached 45 mm into the fuel tank, and the steering engine's
lines ran into their feed pipes.

The tanks were redone on the same day, after the user found them odd: the propellants were solid red and yellow bodies that hid everything in the tanks. They are gone; the walls have a waffle of ribs
of equal height in both directions, smooth bands along the welds and bare metal inside, as on the cutaway drawing. Level sensors and a pipe's braces that hung in the quarter left out were
turned to the wall that stays.

On 2026-12-27 the walls were redone once more, after photographs of a recovered piece of an RSM-54's first stage that the user supplied: the front of its fuel tank, stations 10,885 to 13,120.
The camera of three photographs was solved on the rim, the frames and the ribs, and the rest read off as points on the wall. The waffle's pitch, the frames with their holes, the weld zone, the
oxidizer line's bellows and collars, both wall fittings, the tubes, the sensor strip, the second ring charge and the stencils in that stretch now follow the piece; the other tanks of stages 1 and 2
repeat its pattern. Seen through the solved camera, the model's rim, frames, fittings and line fall on those of the photograph to within about 30 pixels in a picture 1,050 wide. A new mesh test (booleans of
manifold3d on the exported files, proved on a planted 3 mm shift) found three overlaps in the new parts, all repaired: a gas diffuser in the common bulkhead, the sensor strip's bracket in the strip,
and the cable ducts across the ring charge and the bulkhead's bead. It lets overlaps thinner than about 1 mm pass; `model_check.py` then found four of those, of 6 to 172 mm³, in the feed system's
clips, branch line and strip bracket, also repaired. Twenty-two bolts, locks and other small parts that hung in the open quarter of the cutaway are now cut with the wall they sit on. The table gives the results after these changes, for the STEPs whose SHA-256 starts with c3d02fde (vehicle) and 24cc7f51 (cutaway).

No FreeCAD, SolidWorks or SolidCraft build and no fidelity figures have been made for this model.

## Rockot launch vehicle, 2026-12-26

`models/rockot_slv` is new: the Rockot / Breeze-KM of the Rockot user's guide (Issue 5, 2011), inside and out, as an assembly of assemblies. 22 components
have a folder, a script and exports of their own; three stage scripts, `breeze_km.py` and `src/rockot_slv.py` only put them together. 324 distinct parts, 2,446
pieces with the repeated ones. `rockot_slv_cutaway.py` leaves out a quarter (1,922 pieces). Stated values, stations, disagreements between sources and
everything assumed: `models/rockot_slv/profile/README.md`.

| Check | Result |
|---|---|
| Overall size | 29,150 mm long and 2,500 mm in diameter as stated in the guide; 2,876 mm over the retro rockets |
| Fairing | 6,735 x 2,500 x 2,620 mm as stated; screw heads stand 2.8 mm proud |
| `tools/model_check.py`, full model | 2,446 pieces valid, no overlap above 1 mm³ in 4,062 of 10,222 neighbouring pairs (repeated pairs left out) |
| `tools/model_check.py`, cutaway | 1,922 pieces valid, no overlap above 1 mm³ in 4,151 of 8,231 neighbouring pairs (repeated pairs left out) |
| Overlap and contact over all 22 components, separate script | 2,639 exact tests before the change below: no two pieces share more than 1 mm³, no part that touches nothing |
| Overlap test on the exported mesh, separate script without the CAD kernel | vehicle 3,757 pairs, cutaway 3,840: no vertex lies deeper than 1 mm in another part |
| Signed volume of every mesh in both GLBs | all 324 and all 336 positive |
| Room in the tanks | Breeze-KM holds the stated propellant; the first stage has room for 72 t where about 82 t are needed (drawn that way in the guide); measured before the propellant bodies were taken out |
| Engineering report | 27 pages, one drawing sheet; all 2,446 pieces listed in 26 sub-assemblies |
| Project tests | 36 passed; none is for this model |

The contact script ran before the RD-0235's head flange was widened; that engine was tested again on its own (95 tests) and against the parts around it (33).
Its limit is for two pieces: 24 bolts that each cut 0.9 mm³ into that head passed it, and only `model_check.py`, which adds up a row, reported them.
The checks on the saved files are for the STEPs whose SHA-256 starts with db0d22b5 (vehicle) and 667641c7 (cutaway).

Faults found by the checks and repaired: injector head bolts cut into the heads of three engines, neighbouring mounting struts of the RD-0235 crossed, the
first stage's oxidizer line reached 4.8 cm³ into the aft bulkhead, and screws stood in the tail windows' corners. Two cuts had silently done nothing, both with a
tool tangent to the part. The cutaway script loaded its components with `importlib`, which the cad server does not track, so an edited component left the
cutaway's files as they were; it now imports them by name.

On 2026-12-27 the six red and yellow propellant bodies were taken out, as in the Shtil-1: they hid the ribs, frames and bulkheads. The tanks are now empty, with bare metal
inside and paint outside only. Parts that the bodies used to trim are cut by undrawn volumes instead and are the same as before, by solids and volume. The rebuild brought out an older fault:
the cooling rings of the RD-0236's four chambers stood 17 cm³ deep in the nozzle walls. The kernel had split each ring at the wall without taking anything away and then found no common
volume; `model_check.py` reported it once and cleared it on its second look. The ring now keeps its outer piece only, and its volume agrees with an integral (183,730 and 183,743 mm³).
In the cutaway one exhaust deflector stands free on purpose, as its wall is in the quarter left out. The table gives the results after these changes.

No FreeCAD, SolidWorks or SolidCraft build and no fidelity figures have been made for this model.

## Dnepr-1 launch vehicle, 2026-12-26

`models/dnepr_slv` is new: the vehicle of the Dnepr user's guide (Issue 2, 2001), inside and out, in 118 parts and 9 sub-assemblies (346 pieces with
the repeated ones). `dnepr_slv_cutaway.py` builds the same parts with a quarter of the shells and tanks left out (298 pieces). Stated values, stations
read from the guide's cutaway, disagreements between sources and everything assumed: `models/dnepr_slv/profile/README.md`.

| Check | Result |
|---|---|
| Overall size | 34,300 mm long, body 3,000 mm in diameter as stated in the guide; 3,159 mm over the belts |
| Side outline against the guide's cutaway, 213 stations | within 31 mm (one pixel) at 212, within 62 mm at the last |
| `tools/model_check.py`, full model | 346 pieces valid, no overlap above 1 mm³ in 1,272 of 3,302 neighbouring pairs (repeated pairs left out) |
| `tools/model_check.py`, cutaway | 298 pieces valid, no overlap above 1 mm³ in 1,184 of 2,529 neighbouring pairs (repeated pairs left out) |
| Every part touches another part (gap up to 0.5 mm) | all 118 parts |
| Signed volume of every mesh in both GLBs | all 118 positive |
| Spacecraft against the guide's payload envelope | inside, by its dimensions |
| Project tests | 36 passed |

Faults found on the way and repaired: nine overlapping pairs (among them the third stage's front bolts in the adapter foot and the nozzle joint nuts in the
bell), and eight parts that touched nothing (platform A fittings, seam pyro-devices, third-stage tanks and instrument boxes, steering chambers and their
ducts, first-stage gimbals, the rod outside the tail). As `model_check.py` does not look for loose parts, contact was tested with a separate script:
up to three solids of one copy of each part, on the shapes the model script makes.

On 2026-12-27 the four red and yellow propellant bodies were taken out, as in the Shtil-1: they hid the ribs and frames of the tanks. The tanks are now empty, with
bare metal inside and paint outside only. The table gives the results after this change.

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
