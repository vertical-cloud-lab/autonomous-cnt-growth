# Work log: coupled heat, flow, chemistry and stress model (ping J, PR 70)

Times are UTC, 2026-12-12, to the nearest few minutes. Branch `claude/video-v3-j-coupled`, rebased onto and pushed to `claude/video-v3`.

| Time | What | Result |
|---|---|---|
| 20:45 | Read PR 42's thermal FEA (run 1), CFD (run 2) and chemistry (run 3), ping C's figures, the doumont-figures skill, the v3 script | plan posted |
| 20:50 | Literature search agent (cold-wall uniformity); Edison refused the key for literature jobs ("Permission denied"), as on 2026-12-09 | 33 sources, `literature/` |
| 20:55 | Solver image: OpenFOAM v2412, preCICE 3.5.0, OpenFOAM adapter 1.4.0, CalculiX adapter 2.20.2, then rebuilt with OpenBLAS | `docker/Dockerfile`, `cnt-cht:2412-ob` |
| 21:15 | 3D CHT case from run 1's geometry module: 13 or 14 regions, fvDOM, Cantera property fits | `cht/case.py` |
| 21:45 | First converged case, BYU A at 950 °C: coupon 778.6 °C, range 59.7 K, ±5 K square 8 mm; table pushed early for ping I | 9ce3d21 |
| 21:50 | Validation case, run 1's recipe: 773.0 °C against run 1's 778.6, 120.6 W against 124.0 W | `out/cht/h2ar60_950_coarse.json` |
| 21:30 to 22:15 | preCICE: fluid participant (gas only, `buoyantSimpleFoam`), solid participant (CalculiX, C3D10, cavity radiation with traced view factors), serial-implicit with IQN-ILS; smoke test, then the heat-up | d6f2d93 |
| 22:00 | SLURM jobs, Apptainer definition and brief for ORC; about 110 core-hours | `orc/`, d6f2d93 |
| 22:02 to 22:35 | Two-way heat-up to 900 s: 45 windows, 2.2 iterations each on average, 32 min of wall time | `out/coupled/heatup_h2ar60.json` |
| 22:17 | Steady two-way variant (steady CalculiX per exchange, explicit): diverged in the second exchange (1,800 K Newton corrections under the unsettled first gas fluxes); stopped at 22:30 | dropped; the 30 min transient goes to ORC |
| 22:20 | SiC carrier: 41.0 K; 2 in. alumina button with the 1 in. heated field and SiC: 32.0 K | 749a2a7 |
| 22:25 | One-way map of the OpenFOAM model's temperatures into run 1's viewport stress model: 4.6 MPa | `out/stress/h2ar60_950_coarse_oneway.json` |
| 22:35 | Stress on the two-way frames at 5, 10, 15 min: 0.9, 5.4, 7.9 MPa | cb45e74 |
| 22:38 | Heat-up clip, first version: whole-cell view, tag ran off the frame (style check), and a missing-node crash (CalculiX writes only nodes in elements) | fixed: close-up, nodes filtered |
| 22:42 | Found the 2 in. button kept the 1 in. heated field (element radius tied to the recess); added `elem_r` and started the corrected case | `byua_950_btn2e_sic` |
| 22:45 | Medium mesh baseline from scratch: 9 iterations a minute under the load, stopped | replaced by a mapped start (22:55) |
| 22:47 | Found helium broke the inlet mass flow (gri30 has no He); four DOE cases would have failed at setup; fixed, recipe A's flow unchanged | `props.py` |
| 22:50 | Clip uploaded unlisted | OHe7TkZMkos |
| 22:53 | DOE split into four serial queues (2 cases each) to keep the runner full; chemistry step added to each case | `doe/` |
| 22:55 | `splice_map`: coarse-to-medium mapped start (15 fields); medium baseline restarted, 1,500 iterations, serial | `cht/case.py` |
| 23:00 | 10 mm coupon stopped at 2,000 iterations (range steady within 0.5 K since 1,500): 7.5 K across it, against 59.7 K for 20 mm | 07b1222 |
| 23:08 | 15 mm coupon case started, to check the substrate run's proposed format (DEC-201) with the gas flowing | `byua_950_sub15` |
| 23:10 | Docker gives each container an equal CPU share, so `renice` did nothing; `docker update --cpu-shares` gave the mesh study a full core | 2 s an iteration |
| 23:12 | Medium mesh diverged at iteration 120 (gas temperature clamped at 285 K from iteration 60, then negative). Mesh quality matches the coarse mesh (non-orthogonality 72.7° against 71.8°), so the mapped velocity and pressure start was the likely trigger | restarted from mapped temperatures only, lower under-relaxation |
| 23:15 | Extra-coarse mesh added as a second mesh check; the 2 in. heater case stopped (16 iterations a minute, past the time box), and a 20-case coupon list added to the ORC campaign | `mesh/make_mesh.py`, `orc/specs.py` |
| 23:20 | Chemistry loop with the preheater on stopped at the tube step (`dict()` of a mass-fraction array); the four preheated DOE cases would have hit it too. Fixed before their chemistry step ran | `chem/loop.py` |
| 23:27 | Heat source rejected: v2412 names the coded source `scalarCodedSource` (not `coded`), and wants `codeCorrect` and `codeConstrain` blocks. Fixed; the source compiles and the loop runs | `chem/loop.py` |
| 23:30 | Chemistry response changed from "carbon in every hydrocarbon but ethylene" (ethane dominates it with the preheater on) to acetylene and the alkynes, with ethane and methane reported apart | `doe/fit.py` |
| 23:35 | Medium mesh, second try, diverged near iteration 260. A rerun from iteration 250 that wrote every iteration found the runaway in a few gas cells beside a stage post below the heater, at about (−19, −19, −42) mm, at 68 to 1,334 m/s; the converged gas peaks at 0.8 m/s | third try with velocity damping above 2 m/s (`UMax`), started 23:42 |
| 23:44 | Extra-coarse mesh done (136k cells, 2,000 iterations): coupon range 58.9 K against 59.7 K on the coarse mesh (313k), ±5 K square 8 mm on both, center 8.8 K lower | `out/mesh_study.csv` |
| 23:46 | Chemistry loop's second pass read the first pass's field: the continuation never wrote its last iteration (write interval 500 for a 300-iteration continuation), so the summary compared iteration 0 with itself. Fixed; then a stale decomposition's partial time folders made the restart start from the wrong time, fixed by clearing them | `chem/loop.py` |
| 23:55 | Outlet bug: the outlet carries a buoyant exchange flow (34 of its 57 faces flow inward, twice the inlet's mass flow), and the gas flowing in took the inlet's temperature. Harmless with the preheater off (42 °C), but with it on, 750 °C gas came in at the exhaust and heated the exhaust tee to 463 °C. Fixed: gas drawn back from the unheated exhaust line enters at 315 K | `cht/case.py`, `precice/fluid.py`; the five preheated cases (`byua_950_pre`, doe02, 03, 05, 08) rerun from the start |
