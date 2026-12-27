# CAD Viewer

CAD Viewer is text-to-cad's browser application, served by the cad server (text-to-cad 0.11.13; the `cad`
command, not the project `.venv`). The server runs on the computer it was started on; a localhost link works
there while it runs. Each document has its own page, `/<id>`.

There are two kinds of page:

- **A model's page**, printed by every `cad run` (`view:`). It shows the model as the server holds it and
  updates on every run of the script. A picked face or edge names the code that made it (`made_by`).
- **A file's page**, for a saved STEP, GLB or STL. It follows the file on disk and updates when a build rewrites
  the file. This is what `tools/start_viewer.py` opens.

## Open and select models

Run from the project root, in PowerShell on Windows or a shell on Ubuntu.

```powershell
.venv\Scripts\python tools\start_viewer.py ge_e3_turbofan --open
.venv\Scripts\python tools\start_viewer.py naca_lewis_16in_ramjet --format GLB --open
.venv\Scripts\python tools\start_viewer.py --open          # the viewer's home
```

```bash
.venv/bin/python tools/start_viewer.py ge_e3_turbofan --open
```

The launcher starts the cad server when none is running, registers the model's export with `cad viewer
--json` (and the STEP of every built model, so they are listed on the home) and prints the page. `--open`
opens the system browser. No model build is run by this launcher.

The same from the command line: `cad server start`, then `cad viewer models\ge_e3_turbofan\STEP\ge_e3_turbofan.step`.

| Model source stem | STEP file under `models/` |
|---|---|
| `rocketdyne_f1` | `rocketdyne_f1/STEP/rocketdyne_f1.step` |
| `naca_lewis_16in_ramjet` | `naca_lewis_16in_ramjet/STEP/naca_lewis_16in_ramjet.step` |
| `lyulka_nuclear_turbojet` | `lyulka_nuclear_turbojet/STEP/lyulka_nuclear_turbojet.step` |
| `oreshnik` | `oreshnik/STEP/oreshnik.step` |
| `ss_27` | `ss_27/STEP/ss_27.step` |
| `dnepr_slv`, `dnepr_slv_cutaway` | `dnepr_slv/STEP/dnepr_slv.step`, `dnepr_slv/STEP/dnepr_slv_cutaway.step` |
| `rockot_slv`, `rockot_slv_cutaway` | `rockot_slv/STEP/rockot_slv.step`, `rockot_slv/STEP/rockot_slv_cutaway.step` |
| `ss_n_32_bulava`, `ss_n_32_bulava_flight_test` | `ss_n_32_bulava/STEP/ss_n_32_bulava.step`, `ss_n_32_bulava/STEP/ss_n_32_bulava_flight_test.step` |
| `ss_x_29_sarmat` | `ss_x_29_sarmat/STEP/ss_x_29_sarmat.step` |
| `ss_26_iskander` | `ss_26_iskander/STEP/ss_26_iskander.step` |
| `df_zf_hgv`, `df_zf_hgv_parade` | `df_zf_hgv/STEP/df_zf_hgv.step`, `df_zf_hgv/STEP/df_zf_hgv_parade.step` |
| `jet_wing` | `jet_wing/STEP/jet_wing.step` |
| `jetcat_p400`, `jetcat_p400_cutaway` | `jet_wing/engine_jetcat_p400/STEP/jetcat_p400.step`, `jet_wing/engine_jetcat_p400/STEP/jetcat_p400_cutaway.step` |
| `shtil_1_slv`, `shtil_1_slv_cutaway`, `shtil_1_slv_loaded` | `shtil_1_slv/STEP/shtil_1_slv.step`, `shtil_1_slv/STEP/shtil_1_slv_cutaway.step`, `shtil_1_slv/STEP/shtil_1_slv_loaded.step` |
| `tsirkon` | `tsirkon/STEP/tsirkon.step` |
| `ge_e3_turbofan` | `ge_e3_turbofan/STEP/ge_e3_turbofan.step` |
| `nasa_lewis_small_turbojet` | `nasa_lewis_small_turbojet/STEP/nasa_lewis_small_turbojet.step` |
| `spacex_raptor_1` | `spacex_raptor_1/STEP/spacex_raptor_1.step` |
| `spacex_raptor_2` | `spacex_raptor_2/STEP/spacex_raptor_2.step` |
| `spacex_raptor_3` | `spacex_raptor_3/STEP/spacex_raptor_3.step` |

STEP supports component selection and topology measurements; GLB and STL are mesh views. The turbofan and
turbojet hold thousands of airfoil faces and take longer to open.

## Lifecycle and ports

The server listens on 3245 unless that port is taken; use the printed URL. The launcher records the
server, the model links and optional checks in ignored `tmp/viewer/session.json`, a session record and not
a permanently valid endpoint.

```powershell
cad server start      # start it
cad server status     # its workers and the documents it holds
cad server stop       # stop it
```

The server keeps running after the launcher exits; a restart of the computer needs `cad server start`
again. It reopens every model document from its cache as last built, so model pages work again without a
rebuild. After a cad update, restart the server and reload the page.

## Diagnose opening failures

```powershell
.venv\Scripts\python tools\start_viewer.py --check-all
```

This reads every model's STEP and GLB with `cad <type> inspect`, as the viewer does, and counts its parts,
and checks that each STL is non-empty. It prints individual failures, writes the results to
`tmp/viewer/session.json`, and exits nonzero if any check fails. Browser appearance still needs a visual
check.

- **Site cannot be reached / connection refused:** run the launcher (or `cad server start`) and use the
  link it prints.
- **Missing export:** `cad run models\<model>\src\<model>.py`. Outputs are ignored by Git and must be
  rebuilt after a fresh clone.
- **Old browser state after an update:** reload the page, or a hard reload with Ctrl+Shift+R.
- **Slow STEP opening:** allow geometry loading to finish. The saved GLB is a faster visual check.
