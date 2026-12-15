# Work log: reactor options B and C in the coupled heat-flow model

All times UTC, 2026-12-15. Runner: 4 vCPU, OpenFOAM at 3 processes (one core kept free), solver image
`cnt-cht:2412-ob` built from `docker/Dockerfile` on this runner (about 3 min). Python 3.12 venv with Cantera 3.2.0,
gmsh 4.15.2, SciPy 1.18, Matplotlib 3.11; CalculiX 2.21 from Ubuntu's `calculix-ccx`.

| Time | What | Result |
|---|---|---|
| 19:46 | Docker build started in the background; read params.yaml, the cold- versus hot-wall study, the model's README and code | image built by 19:52 |
| 19:49 | CRECK C1-C3 fetched and converted (`chem/mechanisms.py creck`; hashes match the registry) | 114 species, 1999 reactions |
| 19:53 | Option B geometry: `geometry.build(top_heater=...)`, `make_mesh.py` entries, `case.py` and `post.py` handle a second heater layer (`element_top`, its own set point) | additive; see the check below |
| 19:56 | Mesh `coarse_bare_sub15_topB` | 350,055 tets, 7 s |
| 19:56 | B2 started (top 950 °C, preheater off, 3,000 iterations from a uniform start, 3 processes) | 0.44 s per iteration |
| 19:58 | Option C 1D gas history (`c_gas1d.py`): 248 rings, ring-to-ring view factors (closure 1 to 4e-16), Newton on the wall | 2.3 s per setting |
| 20:00 | Cantera plug flow along the 1D history (`c_chem1d.py`) | 36 s for four settings; method check against `chem/loop.py`'s preheat tube: 561.3 against 561.4 ppm C₂H₂ |
| 20:01 | Option C mesh, first try: a gas face left open at the square section's ends (its bore's corners lie outside the round tube) | fixed: 3 mm end walls with the round bore through them |
| 20:02 | Option C mesh `c_coarse`, half model | 110,645 tets, 4 s |
| 20:03 | Option C case set up (`c_case.py --setup-only`): 31 outside patches, banded furnace profile | first try put the taper bands' channel temperature in the wrong unit (°C passed as K); fixed before any run |
| 20:09 | Gas-history figure: title too long and labels off the frame, then a label over the curves | fixed in three renders |
| 20:12 | Check that option B's edit leaves the default model alone: the original and edited `geometry.py` give the same parts and bounding boxes, and the original and edited `make_mesh.py` the same mesh (hash e9f678162983, 311,294 tets for the 15 mm coupon) | unchanged |
| 20:11 | Queue started: after B2, B2's post-processing, then C (coarse, 3,000 iterations), C's post-processing, B3 (2,000 iterations from B2's field), B1 (1,500 from B2's field), each followed by its post-processing; one OpenFOAM job at a time | |
| 20:15 | Option C medium mesh `c_medium` (248,223 cells), queued after the main queue as a mesh check | |
| 20:18 | B2 finished (3,000 iterations, 22 min) and post-processed | coupon center 865.0 °C, spread 33.6 K; coupon probes settled (-0.01 K over the last 200 iterations), but the top stage's posts, plate and shield and the top flange still warming 4 to 14 K between iterations 2,500 and 3,000 |
| 20:18 | C (half model) failed 6 s into its first iteration: floating-point exception in fvDOM's ray solve (GAMG, symGaussSeidel) | cause: with no absorbing gas, a ray entering through the symmetryPlane patch leaves the cell's equation without a diagonal; the queue went on to B3 |
| 20:18 | B3 started (top 950 °C, preheater 750 °C with the exhaust back-flow at 315 K, 2,000 iterations from B2's field) | |
| 20:20 | Queue stopped after B3 so B1 and the broken C medium case would not run; C changed to the whole cross-section (`c_mesh.py` `HALF = False`; `c_case.py` and `c_post.py` read the mesh's `half_model` flag) | |
| 20:23 | C mesh `c_coarse`, whole tube | 213,810 tets, 7 s; slot patch on both sides, no symmetry patch |
| 20:26 | `cht/case.py` takes an optional `purgeWrite` (default unchanged) so B2's continuation keeps every save for the settling fit (`b_settling.py`, the model of `cht/settling.py`) | |
| 20:27 | Second queue: B3 post, C coarse (3,000 iterations) with its post and window stress, chemistry for B3 and B2, B1 (1,500 iterations from B2), B2 continued 2,000 iterations with every save and the settling fit, then C medium | |
| 20:34 | B3 finished (2,000 iterations from B2's field, 15 min) and post-processed | coupon center 865.0 °C, spread 34.4 K, probe -0.15 K over the last 200 iterations; top stage flat over its last 500 iterations (flange +0.2 K, PEEK connector +0.3 K), inlet hardware still warming (KF40 ring +20 K, coupling +18 K), as the parent model's preheated inlet does |
| 20:34 | C (whole tube) started: 213,810 cells, 3 processes | 0.2 s per iteration; no floating-point exception |
| 20:46 | C finished (3,000 iterations, 12.4 min at 0.25 s per iteration) and post-processed | coupon center 737.7 °C (12.3 K below the furnace's 750 °C), spread 1.9 K over 15 mm, 1.7 K over 13 mm; coupon probes -0.02 K and tube probes -0.02 K over the last 200 iterations |
| 20:47 | C window stress (CalculiX C3D10, 25 s) | peak tension 2.85 MPa at the slot's center (the outside face's cold spot, 615 °C); analytic bounds 2.6 MPa (cold spot in a large plate) and 6.2 MPa (fully restrained) |
| 20:47 | Chemistry for B3 and B2 (`chem/loop.py`'s model, `b_chem.py`) | C₂H₂ at the catalyst 1,389 ppm (B3, preheater on) and 852 ppm (B2, off), against A's 576 and 29 |
| 20:48 | C chemistry cross-check on the 3D growth-zone history (`c_chem3d.py`) | 889 ppm C₂H₂ against the 1D history's 952; 1.51 s above 700 °C before the coupon in the growth zone against 1.35 s |
| 20:50 | Coupon and window figures rendered; two label overlaps fixed | style checks pass |
| 20:47 | B1 started (top 850 °C, 1,500 iterations from B2's field) | |
| 21:00 | B1 finished (1,500 iterations from B2's field, 12 min), post-processed and its chemistry run | coupon center 846.8 °C, spread 27.6 K, probe -0.16 K over the last 200 iterations; top heater 69.3 W; C₂H₂ 200 ppm; the PEEK connector still cooling (-16 K over the last 500 iterations) toward the lower top set point |
| 21:00 | B2 continued (`optB2c`, 2,000 iterations from B2's 3,000, every save kept) | |
| 21:01 | Results table (`summary.py` writes `out/options_summary.{csv,json,md}`) and README results drafted | |
| 21:15 | B2 continuation finished (2,000 iterations, 15 min); saves 500 and 1,000 reconstructed; settling fit (`b_settling.py`) over B2's 2,500 to 5,000 | top flange 104 °C settled (98.6 at 3,000), plate 405 °C, shield 441 °C, coupon within 0.4 K of 865 °C; the PEEK connector wanders (178, 181, 167, 168 °C at 3,500 to 5,000) with the plume in the top port (gas probe 60 mm above the coupon: 205 to 255 °C) |
| 21:16 | C medium mesh `c_medium`, whole tube | 487,465 tets, 10 s |
| 21:16 | C medium run started (3,000 iterations from a uniform start, 3 processes) | |
| 21:48 | C medium finished (3,000 iterations, 32 min at 0.65 s per iteration) and post-processed; its window stress run | coupon 737.6 °C, spread 2.0 K, window cold spot 616.2 °C, peak tension 2.86 MPa: within 0.1 K, 0.1 K, 1.0 K and 0.01 MPa of the coarse mesh |
| 21:50 | Table, figures (all three re-rendered from the final data, style checks pass), README and work log finished | |
