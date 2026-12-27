# CadStudio

Parametric CAD models written as Python code (build123d on the OpenCascade kernel, via the
[text-to-cad](https://github.com/earthtojake/text-to-cad) `cad` package), exported to STEP / STL / GLB
and pushed into SolidWorks, SolidCraft, Fusion or Onshape. [Blender](documentation/blender.md) turns the GLBs
into editable scenes with named parts, material finishes and studio lighting.

| Model | Source script | What it is | Basis |
|---|---|---|---|
| Turbofan | `models/ge_e3_turbofan/src/ge_e3_turbofan.py` (modules `e3_*.py`) | GE/NASA Energy Efficient Engine (E3): two-spool, long-duct mixed-flow turbofan, every blade, vane, bolt and bearing element a part of its own; 32 fan blades with part-span shrouds, quarter-stage booster, 64 swept inner and 34 bypass vanes, ten-stage compressor with dovetailed blades, variable vanes with levers and unison rings, double-annular combustor with 30 dual-tip nozzles and 60 swirl cups, two-stage HP and five-stage LP turbine with fir-tree roots, five main bearings, clearance-control tubes, 12-strut rear frame, 18-lobe mixer, plug, gearbox and accessories, long-duct nacelle with cascade reverser; 232 distinct parts, 5,127 in place, in 12 sub-assemblies | Airfoil tables, counts and gas path from the E3 component design reports; disks, casings and nacelle read from their cross-sections, about ±3 mm in the core and ±10 mm on the nacelle (`models/ge_e3_turbofan/profile/`) |
| Turbojet | `models/nasa_lewis_small_turbojet/src/nasa_lewis_small_turbojet.py` | NASA Lewis small expendable turbojet: two-strut inlet housing with square mounting pads, gearbox and front bearing, fuel control, welded 4-stage drum with cambered airfoils at the design counts, casing halves with vane lock nuts and split-flange bolts, snout combustor with liner hole and slot rows, snout windows, swirler holders, manifold, 12 nozzles and igniters, hollow mainshaft, one-piece 35-vane turbine stator, 57-blade rotor with bolted stub shaft, ball and roller bearings with their elements, strutted exhaust, convergent nozzle, fuel and oil mist lines, bolted casing joints; 26 parts in 7 sub-assemblies | Design report NASA TM X-3392: Figure 1 cross-section, airfoil tables (`models/nasa_lewis_small_turbojet/profile/`) |
| Nuclear turbojet | `models/lyulka_nuclear_turbojet/src/lyulka_nuclear_turbojet.py` | OKB-165 (Lyulka) direct-cycle nuclear turbojet: offset reactor above the axis with a core bored for 37 coolant channels and four control rods, S-ducts from the compressor and to the turbine, long shaft in a tunnel on saddles with steady bearings, 12-strut intake, cambered blade rows on web disks, accessory gearbox under the compressor, flanged and bolted casing, duct, vessel and nozzle joints, vessel bands and control drive housings; 26 parts in 5 sub-assemblies | Layout from a period illustration, scaled to the AL-7 (`models/lyulka_nuclear_turbojet/profile/`) |
| Tsirkon | `models/tsirkon/src/tsirkon.py` | 3M22 Tsirkon (Zircon) cutaway: launch shroud, radome, seeker, electronics, payload placeholder, two solid motors (case, grain, igniter, nozzle) with closure rings and bolted nozzle flanges, extended gas duct with fin actuators and bracing spokes, folding fins, raceways, jet vanes, bolted joint frames and skin screw rows, hinge fairings, raceway panels and aft band; 34 parts in 5 sub-assemblies | Luftlage "Not quite a diamond" reconstruction (8.5 m × Ø0.67 m) + KNDISE side-view sketch (`models/tsirkon/profile/`) |
| Tsirkon, complete exterior | `models/tsirkon_complete/src/tsirkon_complete.py` | 3M22 Tsirkon as new, outside only and in more detail than the cutaway: front section (dark tip, white nose cone, grey band with screw rows, wound casing with 24 studs), the rear section from `models/tsirkon_debris` with its four fins deployed, and the launch booster below; 179 parts, 8.39 m long. The launch cap is a model of its own in `tsirkon_front.py` (30 parts), because the fins are still folded while it is on | Luftlage "Not quite a diamond" figures 1, 3 and 4, a photograph of the wreck, launch photographs and patent RU2776123; wall thicknesses, screw sizes and the depth of the cap's openings are assumed (`models/tsirkon_complete/profile/`, `models/tsirkon_debris/profile/`) |
| Tsirkon launch booster | `models/tsirkon_booster/src/tsirkon_booster.py` | The first stage, outside only: collar matching the rear section's four lands, tapered case, four raceways with white panels, aft skirt, nozzle shroud with four jet vanes and the drums on their shafts; 44 parts, 2.61 m long | Luftlage figures 1 and 3, checked against a launch photograph; the base is mostly assumed, since no picture shows it from behind (`models/tsirkon_booster/profile/`) |
| Oreshnik | `models/oreshnik/src/oreshnik.py` | Oreshnik IRBM: black body with dashed joint rings and alignment marks, smooth nose fairing with triangle rows, nose cap with orange ring and blisters, ivory instrumentation band with port, notched silver ring, aft skirt; inside, simplified placeholders for six payload cones on a plate, post-boost stage, instrumentation compartment and two solid motors, with bolted joint frames and skin screw rows; 41 parts in 6 sub-assemblies | Luftlage "The missile that came in from the cold" reconstruction (13 m × Ø1.61 m), with further references recorded in the source (`models/oreshnik/profile/`) |
| SS-27 | `models/ss_27/src/ss_27.py` | SS-27 Mod 2 (RS-24 Yars): the Oreshnik's front section and two stages, taken from its script as 3rd and 2nd stage, on a wider first stage with tapered interstage, olive skirts, silver joint rings, red stripe and nozzle, and a rounded fitting on the fairing; inside, simplified placeholders for three payload cones, post-boost stage, instrumentation compartment and three solid motors; 57 parts in 7 sub-assemblies | Luftlage "The missile that came in from the cold" fig08, Yars beside the Oreshnik to one scale (21.56 m × Ø1.86 m); START treaty data for the diameters; launch photographs for the stripe and the fitting (`models/ss_27/profile/`) |
| F-1 | `models/rocketdyne_f1/src/rocketdyne_f1.py` | Rocketdyne F-1 (Saturn V S-IC) rocket engine: gimbal, hollow LOX dome, baffled injector, regeneratively cooled tube-bundle chamber with hatbands and fuel manifold, Rao bell to 10:1, double-walled nozzle extension to 16:1, turbine exhaust manifold, turbopump, heat exchanger, gas generator, valves, flat-topped LOX dome with ring manifold and elbow inlets, four high-pressure ducts, bolted flanges, the tubes shown as 178 and 356 ribs on the bundle, injector ring grooves and two fuel inlet elbows; 43 parts in 8 sub-assemblies | R-3896-1 technical manual Fig 2-22 envelope dimensions + performance data, heroicrelics section drawings (`models/rocketdyne_f1/profile/`) |
| Ramjet | `models/naca_lewis_16in_ramjet/src/naca_lewis_16in_ramjet.py` | NACA Lewis 16-inch ram jet (1951 altitude-wind-tunnel engine): translating spike, sharp-lip conical diffuser, three-strut centre body with pilot cup, four dual-arc fuel bars with 16 upstream nozzles, gutter-grid flame holder, water-cooled Ø16 in chamber with a helical copper cooling coil and water stubs, scalloped gutters, convergent nozzle, movable tail plug on two strut rings, five bolted flange joints, tunnel mounts; 16 parts in 5 sub-assemblies | NACA RM E51C16 Table I coordinates, Figures 1-3 and text; RM E52D08 (`models/naca_lewis_16in_ramjet/profile/`) |
| Raptor 1 | `models/spacex_raptor_1/src/spacex_raptor_1.py` | SpaceX Raptor 1 sea-level engine: mount plate and gimbal block on a thrust frame, oxygen pump and preburner on the chamber axis, Ø870 hot-gas manifold disc on the main injector, methane turbopump beside the chamber (studded inlet head above the disc; turbine, preburner and pump under it), jacketed chamber with a coolant collector, heat-tinted throat, coolant manifold just below it fed by a duct wrapped around the chamber, short wide bell, swept ducts, thirteen small lines in two layers, two engine controllers with wiring, valves with actuators, torch igniter, sensor ports, a truss plate on the side of the powerhead, bolted flanges throughout; 39 parts in 5 sub-assemblies | Published envelope (3.1 m long, Ø1.3 m exit, 34.34:1 expansion); stations and diameters of the main masses read from SpaceX photographs at about ±5 % (`models/spacex_raptor_1/profile/`); the rest is assumed (`models/lib/raptor.py`) |
| Raptor 2 | `models/spacex_raptor_2/src/spacex_raptor_2.py` | The same layout simplified: oxygen inlet bellows on the axis, wider throat, welded preburners, a band clamp on the wrapped duct, a thin pipe into the coolant manifold, three small lines, one engine controller and five wiring bundles, green-grey oxidised bell, no igniter or sensor ports; 33 parts in 5 sub-assemblies | As Raptor 1; throat scaled from thrust over chamber pressure |
| Raptor 3 | `models/spacex_raptor_3/src/spacex_raptor_3.py` | The integrated engine: flanged oxygen inlet studded onto smooth dark welded housings, housing bosses, methane pump dropping straight onto the coolant manifold, one thin service line, bare dark bell with a joint band, the large side duct into the ring around the chamber, a pipe from that ring to the coolant manifold, a machined valve block, no visible oxygen line; 25 parts in 5 sub-assemblies | As Raptor 1; throat scaled from thrust over chamber pressure |
| F-16C | `models/f16/src/f16.py` | F-16C in flight, exterior only: blended body with strakes, chin intake with splitter, duct and engine face, one-piece canopy over a furnished cockpit with pilot, wing and tail control surfaces with real slots, wing-tip launchers and missiles, petalled nozzle, panel lines, antennas and lights; 91 parts in 9 groups, 15.06 m long, 9.96 m span | Wing, tails, length and span from published dimensions; body outlines from the US Air Force three-view (public domain); cross-sections between them, cockpit, panel lines and missiles assumed |
| Dnepr-1 | `models/dnepr_slv/src/dnepr_slv.py`, `dnepr_slv_cutaway.py` | Dnepr-1 launch vehicle (converted SS-18), inside and out: four-cone split fairing with its 28 seam pyros, gas-dynamic shield, platforms A and B, adapter, made-up spacecraft; third stage with tanks, bottles and stowed chambers; second stage with its engine inside the ring-shaped fuel tank and four steering chambers; first stage with ribbed tanks, oxidizer line and four engines with turbopumps and gimbals; belts, raceway, conduits and markings outside; 118 parts in 9 sub-assemblies, 34.3 m long. The second script leaves out a quarter of the shells and tanks | Dnepr user's guide (2001): stated sizes, stations read from its cutaway; outside details from launch photographs; engine plumbing, wall thicknesses and fasteners assumed |
| Rockot | `models/rockot_slv/src/rockot_slv.py`, `rockot_slv_cutaway.py` (22 component scripts in `upper_composite/`, `second_stage/` and `first_stage/`) | Rockot / Breeze-KM launch vehicle (converted SS-19), inside and out, as an assembly of assemblies: two-part sandwich fairing with split-line locks, made-up spacecraft, adapter, Breeze-KM with its tanks, S5.98, thruster clusters and gas bottles, interstage; second stage with RD-0235 and four-chamber RD-0236; first stage with exhaust hatches, ribbed tanks, oxidizer line, feed system, four gimballed engines, tail skirt, heat shield and retro rockets; 324 distinct parts, 2,446 pieces, 29.15 m long. Every component also builds on its own | Rockot user's guide (2011): stated sizes, stations read from Figures 2-1 and 2-2; outside details from launch photographs; engine plumbing, wall thicknesses and fasteners assumed |
| SS-N-32 Bulava | `models/ss_n_32_bulava/src/ss_n_32_bulava.py` (9 component scripts in `front_section/`, `third_stage/`, `second_stage/` and `first_stage/`) | RSM-56 Bulava, exterior only, as an assembly of assemblies: plain dark paint as on launches from submarines in service, with two faint lighter rings; nose fairing, three stages, cable covers, screw rows and the bulged tail with a closed base; 12.1 m long, body 2.0 m in diameter. `ss_n_32_bulava_flight_test.py` has the black, white and orange checks of the test flights. Every component also builds on its own | START data for length and diameter; joints, outline and paint read from a published drawing of 2010 and launch photographs; skin thickness, cable covers and fasteners assumed (`models/ss_n_32_bulava/profile/`) |
| Shtil-1 | `models/shtil_1_slv/src/shtil_1_slv.py`, `shtil_1_slv_cutaway.py`, `shtil_1_slv_loaded.py` (22 component scripts in `upper_composite/`, `second_stage/`, `first_stage/` and `launch_adapter/`) | Shtil-1 satellite launcher (converted SS-N-23), inside and out, as an assembly of assemblies: instrument compartment with star sight and gyro platform; third stage with its 3D39 engine and the four folded steering chambers of the 3D36; satellite capsule with Tubsat-N and N1 and the telemetry container; second stage with the conical recess for the payload, the swinging 3D38 engine, roll control and cutting charges; first stage with waffle tanks whose walls, frames and fittings follow photographs of a recovered piece, two-layer common bulkhead, RD-0243 engine sunk in the fuel tank, tail section and lengthwise cutting charges; 417 distinct parts, 1,960 pieces, 14.8 m long. The third script sets it on its launch adapter. Every component also builds on its own | Stated overall sizes; stations read from one published cutaway that fits them; outside from photographs; front of the first stage's fuel tank measured on photographs of a recovered piece; turbopumps, most plumbing, wall thicknesses and fasteners assumed (`models/shtil_1_slv/profile/`) |
| Sarmat | `models/ss_x_29_sarmat/src/ss_x_29_sarmat.py` (5 component scripts in `exterior/`) | RS-28 Sarmat (SS-X-29) as launched in May 2026, exterior only, as an assembly of assemblies: pale metal tip with a raised cover on one side, copper fairing of flat triangles with two raised covers at its base, light grey section, grey second and first stages with two seams, port rows and long slots, two raceways, three support belts; solid bodies without internals, a plain drum in place of the engines; 51 distinct parts, 648 pieces, 35.3 m long. Every component also builds on its own | Length and diameter as stated by CSIS and FRS; all other stations measured from launch films and photographs, good to about 0.15 m, the tail less so; screws, rims and belt details assumed (`models/ss_x_29_sarmat/profile/`) |
| SS-26 Iskander | `models/ss_26_iskander/src/ss_26_iskander.py` (9 component scripts in `front_section/`, `centre_section/`, `tail_section/` and `launch_bands/`) | 9M723 missile of the Iskander-M system as loaded and launched on 2 March 2018, exterior only, as an assembly of assemblies: slim pointed nose, dark olive paint with two white rings and a black one, stencilled sling and support marks, flat cable strip, four swept fins, round covered tubes and fin housings on the rear face, and the two launch bands that drop off at launch; solid bodies without internals, the rear opening closed by a cover, no launcher; 69 distinct parts, 174 pieces, 7.185 m long. Every component also builds on its own | Length and diameter as published; outline, joints, fins, paint and bands measured on photographs of 2014 and 2018 with solved cameras, good to about 50 mm along the axis; screws, fin thickness and channel depth of the bands assumed (`models/ss_26_iskander/profile/`) |
| DF-ZF glide vehicle | `models/df_zf_hgv/src/df_zf_hgv.py`, `df_zf_hgv_parade.py` (6 component scripts in `nose_section/`, `body/` and `tail_section/`, and `launch_adapter/`) | DF-ZF (WU-14), the hypersonic glide vehicle of the Chinese DF-17 missile, exterior only, as an assembly of assemblies: light nose, body with arched top, sharp edges, flat side walls and shallow underside, flush round covers, four fins; solid bodies without internals, the base closed by a plain plate. The main version has the paint of live rounds, the parade version the white nose, the "DF-17" lettering and the flared adapter behind. About 4.5 m long. Every component also builds on its own | No size of the vehicle is published: shape measured on eight parade photographs with solved cameras, scale from the stated 11 m of the whole missile; the pictures of live rounds agree with the shape but are too small to prove it |
| Jet wing | `models/jet_wing/src/jet_wing.py`, `engine_jetcat_p400/src/jetcat_p400.py`, `jetcat_p400_cutaway.py` (16 component scripts in `wing/`, `engine_jetcat_p400/`, `engine_installation/` and `harness/`) | Four-engine jet wing of Jetman Dubai as flown in 2015, inside and out, as an assembly of assemblies: ribs and spars, sandwich skins, tip plates, tanks and wiring; pylons, common shrouds, hoses and heat shields; back shell, belts, parachute container and hand throttle. The JetCat P400 is a model of its own: starter, hood with pump and electronics, compressor, diffuser, rotor with bearings, flame tube with vaporisers, turbine, nozzle and clamp. Outline measured in photographs, engine outside after JetCat's drawing, the inside of both assumed |

All engine models are display/study models: the envelope and flowpath follow the sources, but airfoils
(flat, elliptical or double-circular-arc sections) and internal structure are simplified, except on the turbofan, whose
airfoils follow the tables of its design reports. Blade counts are the published design
counts for the turbojet and turbofan and assumed for the nuclear turbojet. The three Raptor models share one layout: their overall size is from published figures and their main proportions from photographs, the rest is assumed. Units are mm (the F-1 and ramjet
are written in inches, as their sources are, and scaled once); the engine axis is +X.

`models/razorbill_farm_drone` comes from SystemsAnalysisTool: it reads its committed SolidWorks export in `source/` and
adds finishes. `models/burevestnik` is an 8 m exterior model measured from a video, with wings that fold back,
two side boosters and a launch booster. They are not yet held to the [fidelity standard](#model-fidelity-standard): no
FreeCAD build, engineering report or fidelity figures. The same goes for `models/tsirkon_complete`,
`models/tsirkon_booster` and `models/f16`. `models/dnepr_slv` has a report, but no FreeCAD build or fidelity figures,
and neither have `models/rockot_slv`, `models/shtil_1_slv`, `models/ss_n_32_bulava`, `models/ss_x_29_sarmat`,
`models/ss_26_iskander`, `models/df_zf_hgv` and `models/jet_wing`.

`models/goldfish_x-12_autonomous` is a boat modelled directly in Blender: edit `blend/goldfish_x-12_autonomous.blend`,
or run the scripts in its `src/` inside Blender. It has no build123d script and no STEP, STL or GLB.

## Setup

Requires Python 3.11+ (tested on 3.13, Windows 11).

Commands are shown in Windows PowerShell. On Ubuntu, use `.venv/bin/python` in place of
`.venv\Scripts\python` and forward slashes in paths. See [Ubuntu setup](documentation/ubuntu.md) for what does and does not work there.

The CAD engine and viewer are text-to-cad 0.11.13 (the `cad` command and its server; migrated from
cadgen 0.7.19 on 2026-11-20, see [verification](documentation/verification.md)).
Model dimensions and geometry recipes currently live in Python; see
[model specification format](documentation/model-specs.md) for the proposed YAML data
format, material/mass handling and cache-aware migration approach.

Engineering reports combine 3D renders, component/specification tables, source
notes and dimensioned vector drawings. See [engineering reports](documentation/engineering-reports.md).

```powershell
.venv\Scripts\python reports\engineering_report.py models\naca_lewis_16in_ramjet\reports\naca_lewis_16in_ramjet.yaml
```

The PDF is written to `models/naca_lewis_16in_ramjet/reports/naca_lewis_16in_ramjet_engineering_report.pdf`.

Reports with equations, plots and numbered tables can be typeset with LaTeX instead
(optional; needs TeX Live or MiKTeX). See [LaTeX reports](documentation/latex-reports.md).

```powershell
.venv\Scripts\python models\naca_lewis_16in_ramjet\reports\naca_lewis_16in_ramjet_flow_path.py
```

```powershell
irm https://www.texttocad.dev/install.ps1 | iex       # the `cad` command and the text-to-cad plugin, in every agent app
cad doctor                                           # the installation, the CAD kernel and the server
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt   # cad (library), integrations, reports, tests
```

`cad` builds the models in its own environment and serves the viewer; `.venv` is for the tools,
integrations, reports and tests, which import the `cad` library (pinned to the same release) directly.
On Ubuntu, see [Ubuntu setup](documentation/ubuntu.md).

## Build

One script per model is the single source of truth. Running it with `cad run` builds it in the cad server
(`cad server start` first) and writes every declared format together:

```powershell
cad run models\ge_e3_turbofan\src\ge_e3_turbofan.py    # -> STEP/, STL/, GLB/ beside its src/ (~23 min cold)
cad run models\nasa_lewis_small_turbojet\src\nasa_lewis_small_turbojet.py
cad run models\naca_lewis_16in_ramjet\src\naca_lewis_16in_ramjet.py
cad run models\lyulka_nuclear_turbojet\src\lyulka_nuclear_turbojet.py
cad run models\tsirkon\src\tsirkon.py
cad run models\tsirkon_complete\src\tsirkon_front.py       # the front section and the launch cap
cad run models\tsirkon_complete\src\tsirkon_complete.py    # the whole missile; builds the booster and rear section too
cad run models\oreshnik\src\oreshnik.py
cad run models\ss_27\src\ss_27.py
cad run models\rocketdyne_f1\src\rocketdyne_f1.py
cad run models\spacex_raptor_1\src\spacex_raptor_1.py
cad run models\spacex_raptor_2\src\spacex_raptor_2.py
cad run models\spacex_raptor_3\src\spacex_raptor_3.py
cad run models\f16\src\f16.py
cad run models\dnepr_slv\src\dnepr_slv.py
cad run models\dnepr_slv\src\dnepr_slv_cutaway.py   # the same, a quarter left out
cad run models\rockot_slv\src\rockot_slv.py          # builds every component and stage too (~7 min cold)
cad run models\rockot_slv\src\rockot_slv_cutaway.py
cad run models\ss_n_32_bulava\src\ss_n_32_bulava.py   # exterior only; builds every component and stage too
cad run models\ss_n_32_bulava\src\ss_n_32_bulava_flight_test.py   # the same in the paint of the test flights
cad run models\shtil_1_slv\src\shtil_1_slv_loaded.py   # vehicle, launch adapter, every component and stage
cad run models\shtil_1_slv\src\shtil_1_slv_cutaway.py
cad run models\ss_x_29_sarmat\src\ss_x_29_sarmat.py   # exterior only, with every component
cad run models\ss_26_iskander\src\ss_26_iskander.py   # exterior only, with every component
cad run models\df_zf_hgv\src\df_zf_hgv.py   # exterior only, with every component
cad run models\df_zf_hgv\src\df_zf_hgv_parade.py   # the same as shown on parade, with the adapter behind it
cad run models\jet_wing\src\jet_wing.py   # builds every component too (~6 min cold)
cad run models\jet_wing\engine_jetcat_p400\src\jetcat_p400.py   # one engine with its clamp; jetcat_p400_cutaway.py leaves out a quarter
```

The server keeps every kernel operation, so a rerun replays what an edit did not reach (a rerun with no
change takes under a second); `CAD_ENGINE_MEMO=0 cad run ...` rebuilds without replay. Each run prints the
model's page in the viewer (`view:`). Generated files are git-ignored; rebuild them after cloning.

```
models/
  lib/              shared factories: revolve profiles, blade rows, clearances (shapes.py), blades from design tables (airfoils.py)
  <model>/
    src/            the model script, <model>.py (edit this)
    STEP/ STL/ GLB/ generated exports
    Blender/        generated scene and optional PNG preview (blender_build.py)
    FreeCAD/        generated: <model>.FCStd (freecad_build.py)
    SolidWorks/     generated: native parts (solidworks_build.py), imported/ (solidworks_import.py)
    SolidCraft/     generated: <model>.sc and optional PNG preview (solidcraft_import.py)
    reports/        report definition (.yaml), LaTeX report script and template; generated PDFs
    profile/        gitignored reference material (source reports, digitized figures, notes)
reports/          report generators: engineering_report.py, latex_report.py, cadstudio.cls, model_fidelity
integrations/     solidworks/ (native builder, editor, verify, STEP import), freecad/, solidcraft/, fusion/, onshape/, blender/
examples/         text-to-cad 0.11.13 example projects (upstream `models/`, MIT), source-only until built
```

`examples/` holds the text-to-cad example projects (`f1`, `f14d`, `hypercar`, `falcon_heavy`, `tendon_hand`,
`galatea`, `electronics`, `mujoco` and others; MIT, see `examples/LICENSE-text-to-cad`), copied from upstream's
`models/` at v0.11.13 and catalogued in `examples/README.md` (which calls the folder `models/`). They are
source-only until built: `cad run` a project's script. The viewer launcher serves `models/` only.

Tunable dimensions sit as constants and tables at the top of each script (gas-path radii, stage
positions, blade counts, clearances). Each script's `parts()` returns one recipe per part: a list
of named ops (revolve, offset revolve, offset ring, spline, cut, blade ring, pins, loft, duct, fins, pipe, sweep; see `lib/shapes.py`; missile helpers: shells, ogives, solid motors in `lib/rocket.py`). build123d (through cad) builds the
STEP/STL/GLB from the recipes and `integrations/solidworks/solidworks_build.py` builds the same recipes as native
SolidWorks features. Blade rows come from `stage()`, which sizes tips and roots so flat blade
corners never cut into the casing.

## Model fidelity standard

Every model should read as built hardware, not as a diagram of primitives. A new or edited model
is expected to have:

- **Finishes, not function colours.** Each part takes a named finish from `lib/materials.py` (base
  colour, roughness, metalness), and the model passes `finishes=MATERIALS` to `assemble()`, which gives
  each part the finish's look as its material (`look()`: a PBR look on physics with no density). Keep base colours mid
  to light and metalness moderate (about 0.35 to 0.6): near 1 the Render display turns large
  surfaces almost black. Finishes are display properties and assign no alloy, density or mass.
- **Rounded or chamfered edges.** Use the `lathe` op in place of `revolve` for flanges, housings and
  turned parts; it also revolves about any axis. Chamfer (`chamfer=True`) a small radius on a large
  thin ring, where a rounded edge meshes into a very large number of triangles.
- **Fasteners on flanges.** `flange_bolts()` adds a bolt circle (`hex_circle` nuts on `pin_circle`
  stud ends) standing on a flange face. No holes are cut. One part per bolt circle.
- **Sub-assemblies of real components.** Split a component into the housings and flanges it is
  built from, give each a label, and nest them with `GROUPS` passed to `assemble()`, in place of one
  fused solid per function.
- **Assumptions declared.** The docstring says which details are for appearance and not from the
  sources (flange sizes, bolt counts, corner radii, component splits).

Check the saved STEP after every build. Every part must be a valid solid and no two parts may intersect:

```powershell
.venv\Scripts\python tools\model_check.py models\rocketdyne_f1\STEP\rocketdyne_f1.step
```

Where the model builds in FreeCAD, run `integrations\freecad\freecad_build.py <model>` as well; that
comparison has caught a part the kernel silently dropped. Review a lit snapshot
(`cad glb snapshot models\<model>\GLB\<model>.glb tmp\look.png --preview`); `cad model interference <id>`
(the id a run prints) measures every part pair exactly.
`lathe`, `hex_circle`, `pin_circle` and `sweep` (a round duct with real bends) build in build123d and FreeCAD; the SolidWorks builder does not
have them, so bring such a model into SolidWorks with `solidworks_import.py`.

`reports\model_fidelity.py` writes `models/model_fidelity.pdf`, which measures each model
against its state before the upgrade (commit `173555b`; the Raptors against `8c4dafd`, where they were
added) and counts the recipes at the last commit to show the latest pass (parts, fasteners, rounded
profiles, finishes, file sizes, check results). Status: all eleven models meet the standard: the F-1 (43
parts, 574 fasteners), ramjet (16, 240), small turbojet (26, 174), turbofan (232 distinct parts, 1,062 fasteners), nuclear turbojet
(26, 600), Tsirkon (34, 112), Oreshnik (41, 352), SS-27 (57, 468) and Raptor 1, 2 and 3 (39, 33 and 25 parts; 304, 192
and 88 fasteners). Only the F-1, Tsirkon, Oreshnik, SS-27 and Raptor 2 still build natively in FreeCAD; the
others use build123d-only ops (`blades`, `bearing`, `helix`, `pin_row`, `box`, ...). The SS-27 was remade later and is not in the PDF. All use `lathe` and
bolt-circle ops, so `solidworks_build.py` stops at them.

## View

- **CAD Viewer** (text-to-cad's, served by the cad server, in the browser):
  ```powershell
  .venv\Scripts\python tools\start_viewer.py --open
  .venv\Scripts\python tools\start_viewer.py ge_e3_turbofan --open
  ```
  The launcher starts the cad server if it is not running, registers the
  model's export (STEP by default, `--format GLB` or `STL`) and prints its page,
  which follows the file as builds rewrite it. Ports can change; use that URL.
  A `cad run` also prints a page of the model itself (`view:`), which updates on
  every run. STEP supports topology selection and measurement. See [viewer operation and troubleshooting](documentation/viewer.md).
  Settings provide clipping/sections and display presets.
- **PyVista** (desktop window, local OpenGL):
  ```powershell
  .venv\Scripts\python -c "import pyvista as pv; p = pv.Plotter(); p.import_gltf('models/ge_e3_turbofan/GLB/ge_e3_turbofan.glb'); p.show()"
  ```
- **Snapshot to PNG**: `cad step snapshot models\nasa_lewis_small_turbojet\STEP\nasa_lewis_small_turbojet.step tmp\view.png [--camera 200:15] [--display '{"mode":"solid","clip":{"axis":"z"}}'] [--preview]`
  (`tools/cadcli.py` maps 0.7's `--mode section`, `--hide` and `render` options for the tools and reports)

See [local installation and update notes](documentation/local-installation.md) for the
engine and viewer locations. For a full export-access check:

```powershell
.venv\Scripts\python tools\start_viewer.py --check-all
```

## Blender

After building the model, run the following from the project root with Blender 5.2 installed.

```powershell
.venv\Scripts\python integrations\blender\blender_build.py ge_e3_turbofan --view quarter --draft
```

Open `models/ge_e3_turbofan/Blender/ge_e3_turbofan.blend` to edit the scene. The PNG beside it
is a half-size preview. See the [Blender workflow](documentation/blender.md) for batch imports,
other camera angles and full-size renders.

The [local comparison gallery](documentation/fidelity.html) shows the eight revised
scenes, their original renders and the engine reference images. Use `--weathered`
for editable surface textures in a new scene.

The detailed Tsirkon models have render scripts of their own, with the camera, lights, materials and quality set in
the script. Build both `tsirkon_complete` scripts first, then:

```powershell
$blender = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
& $blender --background --factory-startup --python-exit-code 1 --python models\tsirkon_complete\render\complete.py
& $blender --background --factory-startup --python-exit-code 1 --python models\tsirkon_complete\render\complete.py -- --nose
```

The first writes `complete.png` and an editable `complete.blend` to `models/tsirkon_complete/Blender/` (about 6 minutes
on a 2 GB graphics card). After `--`, use `--nose` for a close-up, `--capped` for the nose with its launch cap on, `--flat` for side
views without perspective, or `--draft` for a quick half-size check. The booster (`models/tsirkon_booster/render/booster.py`) and
rear section (`models/tsirkon_debris/render/clean.py`, or `weathered.py` for the wreck) have their own scripts; run the
model's `src` script first. Each lists its options at the top.

The Shtil-1 has eleven studio pictures: the vehicle, its nose and tail, its stencils, the vehicle standing on its launch adapter, five of the cutaway, and the
satellites beside their opened capsule. This draws the ones named into `models/shtil_1_slv/renders/`:

```powershell
& $blender --background --factory-startup --python-exit-code 1 --python models\shtil_1_slv\render\photos.py -- vehicle cutaway
```

## CAD platform integrations

STEP is the exchange format: the Python script stays the master, the CAD platform receives a
non-parametric (dumb-solid) import. Edit the script, rebuild, re-import.

| Script | Platform | How it connects | Status |
|---|---|---|---|
| `integrations/solidworks/solidworks_import.py` | SolidWorks (Windows) | COM API via pywin32; imports STEP, saves `.SLDASM` + one `.SLDPRT` per part to `models/<name>/SolidWorks/imported/` | Tested with SOLIDWORKS 2026 SP3 (3DEXPERIENCE): all three engines import and save; the reopened ramjet assembly resolves all 6 parts from the output folder |
| `integrations/solidcraft/solidcraft_import.py` | SolidCraft | `solidcraft-cli`, headless; imports STEP with nested components, part names and finishes, saves `models/<name>/SolidCraft/<name>.sc` | Tested with SolidCraft 0.27.1 on 16 models: 15 match their STEP part by part; the F-1's `chamber_jacket` imports as an open body with wrong geometry. Four parts each of Oreshnik and SS-27 are also reported as open bodies, but match. Look at the preview too: the comparison misses faces that are only drawn wrongly |
| `integrations/fusion/` | Autodesk Fusion | Fusion script (runs inside Fusion only): file picker, imports each STEP into a new design | Not tested (Fusion not installed here) |
| `integrations/onshape/onshape_import.py` | Onshape | REST API (`/translations`), API-key basic auth; creates or reuses a document | Not tested (needs API keys) |

```powershell
# SolidWorks: open SolidWorks and log in first (the 3DEXPERIENCE edition cannot be started over COM)
.venv\Scripts\python integrations\solidworks\solidworks_import.py models\ge_e3_turbofan\STEP\ge_e3_turbofan.step [more.step ...] [--close] [--out DIR]

# SolidCraft: runs headless, the app need not be open
.venv\Scripts\python integrations\solidcraft\solidcraft_import.py ge_e3_turbofan [MODEL or .step ...] [--preview] [--force] [--out DIR]

# Onshape: keys from https://dev-portal.onshape.com/keys
$env:ONSHAPE_ACCESS_KEY = "..."; $env:ONSHAPE_SECRET_KEY = "..."
.venv\Scripts\python integrations\onshape\onshape_import.py models\ge_e3_turbofan\STEP\ge_e3_turbofan.step [--document <id>] [--flatten]
```

Fusion: Utilities > Scripts and Add-Ins > "+" > Script from my computer > pick
`integrations/fusion`, then Run.

Notes:
- SolidWorks loads STEP through 3D Interconnect (parts land in a temp folder); the script saves parts
  first, then the assembly, so references point into the output folder. Paths are made absolute
  because SolidWorks resolves relative paths against its own working directory.
- SolidCraft gets each part's finish (colour, metalness, roughness) from the GLB beside the STEP, so build
  both together. The script then exports the design back to STEP and compares every part's volume and
  centroid (`--no-verify` skips it). It will not replace an existing `.sc` without `--force`, which discards
  edits made in SolidCraft. The check takes under a minute on small models and about 15 on the turbofan.
- SolidCraft 0.27.1 writes some correctly imported parts wrongly when it exports STEP (nuclear
  turbojet, Tsirkon debris; the check prints a note naming them). Take STEP files from
  `models/<name>/STEP/`, not from SolidCraft. Masses shown there are not meaningful: bodies get SolidCraft's default density.
- Re-importing creates new documents; none of the platforms keeps downstream features on a dumb
  import across changes, so do detailing (drawings, fillets on imported bodies) only on a frozen model.
- `solidworks_import.py` uses `solidworks_api.py` (typed COM wrappers) and default import options; retested
  on the earlier 6-part ramjet (reopened assembly resolves every part from the output folder).

## Native parametric SolidWorks (no STEP)

`integrations/solidworks/solidworks_api.py` drives SolidWorks' own modeller over COM, so the result has a real feature
tree: fully defined sketches, named dimensions, circular patterns driven by global variables.
No MCP server is needed; plain Python + pywin32 talks to SolidWorks directly.

```powershell
# build a model as native parts + assembly -> models/<model>/SolidWorks/
.venv\Scripts\python integrations\solidworks\solidworks_build.py MODEL [--parts fan nacelle]   # MODEL = folder name in models/

# check the native parts against the model's STEP (needs models/<model>/STEP/<model>.step)
.venv\Scripts\python integrations\solidworks\solidworks_verify.py ge_e3_turbofan

# inspect and edit any .SLDPRT/.SLDASM (rebuilds, refuses to save on rebuild errors)
.venv\Scripts\python integrations\solidworks\solidworks_edit.py list models\lyulka_nuclear_turbojet\SolidWorks\nose_cone.SLDPRT
.venv\Scripts\python integrations\solidworks\solidworks_edit.py set  models\lyulka_nuclear_turbojet\SolidWorks\nose_cone.SLDPRT InletStruts_count=6 r2@NoseBodyProfile=250
.venv\Scripts\python integrations\solidworks\solidworks_edit.py suppress models\lyulka_nuclear_turbojet\SolidWorks\nose_cone.SLDPRT InletStruts
```

- Feature tree per recipe op: revolves/cuts/splines are `<Name>Profile` sketches with every
  vertex dimensioned `x<i>`/`r<i>` from the origin; blade/pin rows are `<Name>Plane` +
  `<Name>Sketch` + `<Name>Blade` (span `D1@<Name>Blade`) + pattern `<Name>` driven by global
  `<Name>_count`; the fan blade is a loft through eight closed-spline sections. Stage names follow the
  scripts: `HPC3Rotor`, `LPT2Nozzle`, `Comp1Stator`, `FanBlades`, ...
- Blade sections sit on reference planes (hidden) and are fixed geometry; change span and count
  by dimension/global, change airfoil shape in the Python recipe.
- Free-standing rows (stator vanes) are body patterns; rows on a disk are feature patterns.
- `solidworks_verify.py` exports each part to STEP and compares it with the cad part: volume and the
  overlap volume (fuzzy boolean), plus rebuild errors and fully defined sketches. Tolerance 0.1 %,
  0.2 % for lofted parts (see Known issues). When the overlap boolean fails (nothing or a partial overlap
  from cone tips, many nearly coincident faces or differently placed seams) it falls back to classifying
  600 random points in both solids.
- Build time (SOLIDWORKS 2026): the earlier 6-part ramjet ~1.5 min, turbojet ~4 min, turbofan ~30 min (the HPC stator
  part alone ~12 min: ten free-standing vane rows, each a body pattern).
- Files saved by a 3DEXPERIENCE Makers licence are flagged personal-use.
- pywin32 type wrappers: `solidworks_api` generates them on first use (`gencache.EnsureModule`); after a
  SolidWorks upgrade delete `%LOCALAPPDATA%\Temp\gen_py` to regenerate.

## Native parametric FreeCAD

`integrations/freecad/freecad_build.py` builds the same recipes as a parametric FreeCAD document
(`models/<model>/FreeCAD/<model>.FCStd`, git-ignored) and checks every part against the model's STEP:

```powershell
.venv\Scripts\python integrations\freecad\freecad_build.py tsirkon          # add --no-verify to skip the check
```

- The venv evaluates the model's `parts()` into JSON (FreeCAD's own Python has no cad), then
  `freecadcmd` runs `integrations/freecad/freecad_builder.py`. Default FreeCAD path is
  `%LOCALAPPDATA%\Programs\FreeCAD 1.1\bin\freecadcmd.exe`; override with `FREECADCMD`.
- Part workbench features, editable in FreeCAD: revolve and fin profiles are fully constrained
  sketches with dimensions `x<i>` / `r<i>`; blade, pin and cone rows are primitives
  (`Part::Box`/`Part::Cylinder`) in a Draft polar array (edit `NumberPolar`); lofts and ducts are
  `Part::Loft`; cuts are `Part::Cut` in recipe order.
- No colours yet (freecadcmd has no GUI to store them).
- Verified before the fidelity upgrade (part counts of that time; the Raptors' FreeCAD check is in the
  [verification notes](documentation/verification.md)): ramjet (9 parts, including the `pipe` fuel bars and angled `fins` gutters), f1 (12 parts, including
  the `pipe` ducts), tsirkon (17 parts), oreshnik (13 parts; the present 41 also match, 2026-12-25, as do the 57 of ss_27, 2026-12-26) match cadgen at 100.00 % for every part (the two
  missiles were last run before the torus fix below); the same two missiles also pass `solidworks_verify.py`.
  Turbojet (~80 min): every part matches in volume; `compressor_stators` passes by point sampling (99.62 %;
  the fuzzy boolean says 71.79 % on the 148 thin vanes); `rotor` is still flagged: the boolean returns
  nothing and point classification in the ~430-blade fused solid gives 46 %, while its volume, centroid,
  mass properties and blade slices match cadgen exactly (checked separately).

## Recommended workflow

1. **Develop in build123d** (`models/<model>/src/<model>.py`): layout, proportions, clearances, stage counts.
   Fast iteration, diffable in git, checked with the viewer and `read_step`. Get it ~90 % there.
2. **Freeze and hand over to SolidWorks natively** (`solidworks_build.py`) rather than as STEP, so the
   SolidWorks model has editable dimensions instead of dumb solids.
3. **Final tuning in SolidWorks**, by hand or with `solidworks_edit.py`: dimension tweaks, fillets,
   drawings, mates, materials, simulation.
4. **Decide once which side is master.** After detailing starts in SolidWorks, regenerating from
   Python overwrites that work. Carry big changes back into the Python data (and rebuild), keep
   small, detail-level changes in SolidWorks only.

STEP import (`solidworks_import.py`) remains the quick path for looking at a model or sharing it
with someone else.

## Visual check loop

`tools/render_check.py` renders a model from five views into one sheet (iso, rear 3/4, side, top,
section) so the whole assembly can be reviewed at a glance, and optionally scores the side
silhouette against a reference picture:

```powershell
.venv\Scripts\python tools\render_check.py models\tsirkon\STEP\tsirkon.step --hide launch_shroud `
    --ref models\tsirkon\profile\article\fig03.jpeg --ref-box 280,185,380,1055 --ref-rotate 90 --ref-tol 15 --length 8500
```

Outputs `tmp/check/<model>_sheet.png` and `<model>_overlay.png` (grey both, red model only, cyan
reference only) with the silhouette IoU and the worst radius mismatch in mm. The reference is
cropped to `--ref-box`, rotated/flipped to nose-left and fitted by length. Current scores: Tsirkon
0.958 vs the Luftlage side render, Oreshnik 0.983 and SS-27 0.985 vs the Luftlage reconstructions (settings in the [verification notes](documentation/verification.md)), F-1 0.839 vs R-3896-1 Fig 2-22
(misses are the drawing's dimension lines and insulation-cocoon corners), ramjet 0.898 vs RM E51C16 Figure 1
(misses are leader lines, the tunnel mounts and the schematic's ~9 % taller radial scale).

## Verification done

Current viewer/export-access checks and their scope are recorded separately in
[verification notes](documentation/verification.md). The checks below are historical
geometry and native-platform checks; rerun them after changing the relevant model.

Checks run with `read_step` on the saved STEP files (rerun with the snippet below after changing geometry):

- Every part of every model is a valid solid.
- Turbojet: envelope 965 × Ø292 mm (matches the source); no two parts intersect; rotor tip and stator hub
  clearances ≥ 1.0 mm by construction (`tip_radius`, `GAP`), 0.4 mm in the real engine.
- F-1: no two parts intersect (the turbine exhaust manifold was moved to the Fig 2-22 centre, x 141.5 / r 62.5,
  which also cleared an overlap with the exit flange).
- Turbofan (E3): nacelle x −1626…4640 mm, Ø2489 mm (Table I); 6306 mm long with the centre vent tube. Compressor blade
  tips clear the casing by 0.6 mm as drawn, and neither rotor touches a fixed part or the other spool outside the bearings
  (`documentation/verification.md`).
- Ramjet: no two parts intersect; exit area 74 % of the chamber area open, 51 % with the plug's Ø7.67 in
  section at the exit (the report's range); flame-holder blockage 54 % of the annulus (the report's value).
- Native SolidWorks vs cadgen (`solidworks_verify.py`): every part of the three engines has fully defined
  sketches and no rebuild errors; all non-lofted parts match in volume and overlap (100.00 %). The
  lofted fan matches in volume within the loft tolerance (the overlap boolean fails on lofted
  blades, so it is checked by volume and radial slices instead).

```python
from cad import step
from cad.build123d import leaves
parts = {c.label: c for c in leaves(step.read("models/nasa_lewis_small_turbojet/STEP/nasa_lewis_small_turbojet.step"))}
print(parts["rotor"].distance_to(parts["compressor_casing"]))   # clearance, mm
print(parts["rotor"] & parts["compressor_casing"])              # None = no interference
```

`distance_to` on large assemblies can take minutes and can report a false 0.00 on revolved seams;
confirm a zero with the intersection check above.

## Known issues

- The turbofan takes ~23 min to build cold and 6 to 9 min after an edit. Its STEP is 270 MB, its GLB 97 MB and its STL
  500 MB: STEP and GLB store a repeated blade once, STL cannot. Keep 10 GB of memory and 2 GB of disk free for the build.
- **Twisted lofts**: a loft between two ellipses has no defined start point, so with twist the
  kernels pair the wrong points (OpenCascade pinched the old fan blades to ~0.9 L, SolidWorks
  bulged them). Blade sections are now closed splines through matched points (`blade_section()`),
  eight stations root to tip. The sections are identical in both kernels, but OpenCascade's smooth
  loft overshoots ~12 % next to the end sections, so the recipe lofts ruled (straight between stations);
  that matches SolidWorks' smooth loft to 0.006 % in blade volume, slices within 0.5 % (1.8 % near
  the tip).
- **Volumes of spline solids**: build123d's `.volume` is ~10 % off on the lofted fan (132.9 vs
  146.7 L); use adaptive integration (`volume()` in `integrations/compare.py`) for such parts.
- **SolidWorks loft from an on-axis circle**: SOLIDWORKS 2026 refuses to loft from a full circle
  centred on the engine axis when the next section moves off-axis (1 mm off works). `solidworks_api`
  draws on-axis duct stations as two semicircles; arcs everywhere breaks other stations instead.
- Plain booleans between two nearly identical solids (e.g. SolidWorks export vs cad part) can
  return nothing; use a fuzzy boolean (`common_volume()` in `integrations/compare.py`). Even the fuzzy one
  fails on some very thin lofted vanes (turbojet stators), which `compare()` then reports as partial overlap.
- FreeCAD's MultiFuse silently leaves a `Part::Torus` unfused when the torus seam lies on a
  `Part::Revolution` seam (both in the XY plane); `op_torus` turns the torus seam 45° about the axis
  (same solid). Found on the ramjet cooling coil, where 60 rings came out as separate solids.
- The `pipe` op (F-1 ducts, ramjet fuel bars) and `fins` with an `angle` (ramjet connecting gutters) build in
  build123d and FreeCAD only; `solidworks_build.py` stops at them, so bring the F-1 and the ramjet into
  SolidWorks with `solidworks_import.py`.
