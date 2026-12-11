# Thermal FEA of the reaction cell (simulation wave, run 1)

**Status: done for this run (2026-12-11).** Every number here is a simulation result. None has been checked
against a measurement on the instrument; POC-302 and the commissioning thermocouples are the planned checks
(section 9). Figures carry the label "simulation".

Scope: the growth cell of `design/growth/`. It covers the 6-way DN63CF cross, the DN63CF viewport (VPZL-450), the
ISO63 gate valve with its nipple, the top 2.75 in. port, and the KF40 inlet with the quartz tube and its coupling.
It also covers the KF40 exhaust tee, the HeatWave 102746 button stage on its posts, plate and Mo shield, the
Accu-Glass feedthrough flange with its PEEK connector, the 44 x 32 mm carrier with a 20 x 20 mm silicon coupon
and a 16 x 16 x 1 mm forest, and the water coil on the cross's arms.

## 1. Questions and answers

| Id | Question | Answer (simulation, coarse mesh unless noted) | Decides / traces to |
|---|---|---|---|
| T1 | Heater power at 550 to 950 C, 1 atm, against HeatWave's vacuum figures | **50, 82 and 124 W** at 550, 750 and 950 C set points in 60/40 H2/Ar. The range at 950 C is 109 W (Ar) to 153 W (sooted walls). The heat-up ramp peaks at **144 W**. Reaching **950 C at the substrate** takes a set point of about **1190 C** and about **190 W** (interpolated between the 1100 and 1200 C cases). The model overpredicts HeatWave's bare-button vacuum power (96 W against 64.1 W at 1000 C) unless the alumina emissivity is about 0.24 instead of 0.45. Power figures here are therefore upper bounds within about 10 %. | G11, POC-302; REQ-301, REQ-312 |
| T1a | (found on the way) How far below the thermocouple does the substrate run? | **171 K at 950 C** (779 C at the coupon center), 112 K at 750 C and 63 K at 550 C, with the quartz carrier. The footprint spread is 21 K at 950 C. Most of the drop is across the 1.35 mm gas gap of the button's recess. The recess floor is at 945 C; the carrier's underside above it is at 809 C. A Mo carrier brings the coupon to 812 C with a 5 K spread. Filling the recess (a flat button top, medium mesh) brings it to 870 C, and **889 C with a Mo carrier**. The offset rests on two unmeasured assumptions: the element spans only the recess radius (9.15 mm), and contacts are perfect. See section 8. | REQ-301 (5 C at the substrate after calibration), G11, carrier material |
| T2 | Do the seals, windows and feedthroughs stay inside their makers' limits? | **Every seal and the feedthrough stay inside their ratings at 950 C, coil or no coil.** CF copper joints reach 70 C (rating 450 C), FKM O-rings 25 to 34 C (204 C) and the gate 25 C (120 C seat). The feedthrough flange reaches 74 C (250 C) and the PEEK connector **110 C** (250 C rating, but its glass transition starts at **143 C**). The connector is the tightest: 129 C with no coil or in Ar, and **144 C** with the heater at 1200 C. **Two coil turns on the stage arm**, which the design leaves bare, bring it to 85 C at 950 C and **111 C** with the heater at 1200 C. Four turns give 71 and 93 C. The **viewport breaks its maker's rules**: the glass sees the heater directly, which Lesker says to avoid, and it ramps at up to 8 C/min against a 2 to 3 C/min limit (T4). Its stress is in T5. | REQ-308, REQ-313, IF-13; G50; shields |
| T3 | What must the coil remove? | **68 W at 950 C** with the copper tube wound bare (46 W at 750 C, 28 W at 550 C). That is 82 W if the coil is bonded with epoxy or solder, 94 W with sooted walls and 105 W with the heater at 1200 C. At 1 L/min the water warms 1.0 to 1.5 K. Two or four coil turns on the stage arm (for the PEEK connector, T2) add 12 to 24 W: 129 W at most, with the water 1.9 K warmer. A chiller or tap supply rated **150 W at 1 L/min** covers every case, with 16 % margin in the worst. Without the coil the walls shed the heat to the room, and every seal still stays inside its rating. The coil mainly buys margin at the PEEK connector (-20 K) and at the glass (-17 K). | IF-13 (chiller), utilities (run 5), REQ-310 |
| T4 | Heat-up and cool-down | **Heat-up** at 100 C/min: the substrate heats at up to 92 C/min and is within 5 K of its steady value at the first output after the ramp ends (600 s; the ramp ends at 557 s). The walls lag: at 30 min the glass has made 90 % of its steady rise, the PEEK connector 65 % and the feedthrough flange 36 %. **Cool-down**, heater off in Ar: the substrate is below 400 C at 4 min, 200 C at 10 min, 150 C at 15 min and 100 C at 24 min. The glass ramps at **8.0 C/min** heating and **7.6 C/min** cooling. That is above Lesker's 2 to 3 C/min for 8 and 7 min, and below Accu-Glass's 10 C/min for the same glass. A sapphire window in the same mount heats at 1.9 C/min at most (section 6). | REQ-301, REQ-310 (45 min run), recipe limits |
| T5 | Thermal stress in the viewport | Glass rim tension **8.3 MPa** at steady 950 C and **9.3 MPa** 20 min into the heat-up, with the glass treated as opaque; **13.3 MPa** at a 1200 C set point (a 955 C substrate; a 950 C substrate needs about 1190 C). The generic long-term allowable is **4 to 6 MPa** (SCHOTT). The analytic free-disc rim hoop is 6.7 and 7.6 MPa. The glass's clear band (0.35 to 2.1 um) passing instead of heating the glass lowers the steady peak to **7.6 MPa** (6.6 MPa if the band reached 2.8 um), so the verdict holds. The cool-down is benign. **The window needs another rating or a shield.** **A sapphire window in the same mount (modeled) passes**: 54 C max with a 4.1 K max-min treated as gray, and a rim hoop of 1.0 to 6.2 MPa (peak 8 MPa at most), under 3 % of its 300 MPa strength (about 5 % at 1200 C). It heats at most 1.9 C/min during the ramp, and 3.0 C/min on the ramp to 1200 C, the top of the 2 to 3 C/min rule (gray, so on the high side). A loose fused-silica disc in front of the glass (modeled) halves the peak to 3.9 to 4.4 MPa, the allowable's low edge, because it passes the 2.1 to 3.5 um light that Kodial absorbs; at 1200 C that scales to 6 to 7 MPa (section 6). | REQ-308, window choice |

**Conclusions (simulation, not yet validated).**

- **Needs another rating or shielding: the Kodial viewport.**
  - Its glass's rim tension is 7.6 to 8.3 MPa at steady 950 C, 9.3 MPa during the heat-up, and 13.3 MPa at a 1200 C
    set point (a 955 C substrate). The generic long-term allowable is 4 to 6 MPa.
  - It ramps at 8 C/min, against Lesker's 2 to 3 C/min, and it sees the heater.
  - A sapphire window in the same mount passes both: under 3 % of its strength and 1.9 C/min at 950 C. At a 1200 C
    set point it reaches about 5 % and 3.0 C/min, the top of the 2 to 3 C/min rule (gray, so on the high side).
  - A loose fused-silica disc in front of the glass halves the peak, to 3.9 to 4.4 MPa: the allowable's low edge,
    so on its own it does not clear the glass; at 1200 C it scales to 6 to 7 MPa. It passes the 2.1 to 3.5 um light
    that Kodial absorbs (section 6). A shutter would have to stay open during growth for REQ-308's side view.
- **Needs cooling: the PEEK stage connector.** It has 33 K to its glass transition at 950 C and none with the heater
  at 1200 C. Two coil turns on the stage arm (about 0.5 m of tube) give 85 C at 950 C and 111 C with the heater at 1200 C.
- **The coil must remove 68 W at 950 C** (28 to 105 W over the modeled cases, 129 W with four stage-arm turns). A
  150 W supply at 1 L/min covers all of them.
- **No change needed:** the CF copper gaskets, the FKM O-rings and the feedthrough flange run at least 150 K below
  their ratings, with or without the coil. The gate valve (28 C) stays 30 K below its actuator's 60 C.
- **Tight: the HeatWave stage for a 950 C substrate.** It needs about 1190 C against its 1200 C rating. A Mo carrier
  (812 C at a 950 C set point) or a filled recess (870 to 889 C) recovers margin.

## 2. Model

- **Geometry.** Built with gmsh's OpenCASCADE kernel from the dimensions in the growth model and the reconstructed
  CAD (`cad/library/kurt-j-lesker/*`, `cad/library/heatwave-labs/102746`): `cell/geometry.py`, which lists every
  simplification (`DEFEATURING`). The parts are fused into one conformal mesh, so contacts are perfect.
  Coordinates: origin at the cross center, gas flow along +X, viewport at +Y, gate valve at -Y, top port at +Z and
  stage at -Z.
- **Mesh.** Quadratic tetrahedra (C3D10, straight-sided), with sizes graded from the stage outward
  (`cell/cellmesh.py`). Meshing runs on one thread so each level repeats exactly. Three levels: coarse (60,271
  nodes), medium (86,968) and fine (139,939).
- **Heat transfer** (CalculiX 2.21, `cell/run.py`):
  - Conduction in every solid. Properties are temperature-dependent tables from
    [`literature/properties.yaml`](literature/properties.yaml), each with its source.
  - The gas is a meshed, conducting, radiatively transparent solid. Its k(T), cp(T) and rho(T) come from Cantera
    (`cell/gas_tables.py`). The variant cases multiply k by the Raithby–Hollands ratio for natural convection between
    concentric spheres (Ra* 35 to 71 here, ratio 1.35 to 1.62).
  - Gray diffuse radiation between all 7,796 faces around the gas (coarse mesh), including the channels to the
    tube, tee and top blank. The cavity is closed: every edge of its surface is shared by two faces.
  - Outside: natural convection at 6 W/m2 K (Churchill–Chu for a 64 mm cylinder 30 K above the room), and radiation
    to a 22 C room.
  - The **coil** is a film on the cross's outside under each turn: two turns at 40 and 48 mm on each of five arms;
    the stage arm has none. Its coefficient is the series conductance of the tube-to-wall contact (2 W/m K bare,
    40 epoxy, 300 solder) and the water side (Gnielinski, about 70 W/m K at 1 L/min, 20 C water), spread over the
    turn's footprint (`handcalc.py`, section 4).
  - The **heater** is a 0.5 mm alumina layer 1.0 mm under the recess floor (r < 9.15 mm), at the thermocouple's
    depth. It is held at the set point, and its power is the reaction heat flow.
- **View factors.** These are ray traced (`fea/viewfactors.py`, Embree through trimesh, 2,000 rays per face). They
  are made reciprocal and closed (a minimum-variance symmetric fit, then symmetric scaling to row sums of 1), then
  written in CalculiX's `.vwf` format, which it reads with `*VIEWFACTOR, READ`. Why: CalculiX's own view factors on
  this mesh sum to 0.89 on average (area-weighted; 0.81 at the 95th percentile, mostly on the concave walls). It
  sends the shortfall to a sink, so 26 % of the heater's power vanished
  ([`vf_diag_ccx_open.json`](out/cell/coarse/vf_diag_ccx_open.json)). With the ray-traced factors, the energy
  balance (heater power = coil + outside convection + outside radiation) closes within 0.3 % in the clean cases with
  gas, 0.8 % in vacuum and 1 % with sooted walls.
- **Emissivities** (inside, clean): 304 stainless 0.25, Kodial 0.90, Kovar 0.30, aluminum 0.10, alumina 0.45, Mo
  0.12, quartz 0.75, silicon 0.65, PEEK 0.90, forest 0.98. "Sooted" variant: every surface at least 0.85, for the
  carbon film that grows on the walls with use. Sources are in `literature/properties.yaml` (`radiative`).
- **Boundary values marked agent-proposed:** room 22 C, water 20 C, 1 L/min, the forest's k (0.5 W/m K) and
  Kodial's k(T) above 300 K.

## 3. Validation (all pass)

| Case | What it checks | Result |
|---|---|---|
| V1 | transient slab, step change, CalculiX DIRECT steps 0.5 to 4 s | error falls linearly with the step (backward Euler); [`out/validation/v134`](out/validation/v134/result.json) |
| V2 | concentric spheres: gas conduction plus gray cavity radiation, CalculiX's own view factors | hot-body heat flow within 0.4 % of the analytical value; [`out/validation/v2`](out/validation/v2/result.json) |
| V3 | radiating fin | within 1.25 % |
| V4 | thermoelastic disc, parabolic T(r) | stresses within 0.03 % |
| V5 | radiation between two squares, with and without a blocker between them | 17.986 W against 17.982 W analytical; blocked case near 0; [`out/validation/v5`](out/validation/v5/result.json) |
| V6 | ray-traced view factors inside a cube (Howell C-11, C-14) | adjacent and opposite faces within 0.7 % (192 triangles, 2,000 rays), 0.16 % (768, 8,000); [`out/validation/v6`](out/validation/v6/result.json) |
| balance | cell: heater = coil + convection + radiation | within 0.3 % (clean, with gas), 0.8 % (vacuum), 1 % (sooted) |
| band | glass band correction ([`cell/glass_sw.py`](cell/glass_sw.py)): Planck fractions against tables; energy balance of the band radiosity | within 2e-4; 1.5e-8 of the band's emission ([`out/cell/coarse/glass_sw_h2ar60_950_bare_l21.json`](out/cell/coarse/glass_sw_h2ar60_950_bare_l21.json)) |
| shield band | heat-shield disc band correction ([`cell/shield_band.py`](cell/shield_band.py)): the open arm's 0.35 to 2.1 um irradiation of the glass against `glass_sw.py`; glass faces mapped between meshes; energy balance | 0.494 W against 0.49 W (coarse mesh); 0.0 mm; residual 0.13 W, as in the gray case |

## 4. Convergence

| Check | Change | Heater power | Substrate | Glass max / max-min | PEEK |
|---|---|---|---|---|---|
| mesh coarse, medium, fine (950 C) | 60k, 87k, 140k nodes | 124.0, 123.5, 123.0 W (0.9 %) | 778.6, 776.4, 775.7 C | 90.0/44.2, 89.5/44.1, 90.1/44.0 | 109.9, 110.9, 110.8 C |
| rays per face | 500, 2,000, 8,000 | 124.1, 124.0, 124.0 W | 778.6 C | 90.0/44.3, 90.0/44.2, 89.8/44.0 | 110.1, 109.9, 109.9 C |
| view-factor method | ray-traced vs CalculiX's own scaled to 1 | 124.0 vs 127.2 W | 778.6 vs 771.7 C | 90.0 vs 93.5 C | 109.9 vs 115.6 C |
| time step, heat-up | 20 s vs 10 s (to 720 s) | 0.7 W | 0.6 K | 0.3 K / 0.2 K | 0.2 K |
| time step, cool-down | 30 s vs 15 s (to 600 s) | n/a | 10.9 K at 2 min (2 %), then less | 0.6 K / 0.5 K | 0.2 K |

The coarse mesh carries the variants and transients. Its discretization error is about 1 % in power and 3 K in
temperature. The difference between the two view-factor methods (3 % in power, 3.5 K at the glass) is a fair
measure of the radiation model's own uncertainty.

## 5. Results

### Steady cases (coarse mesh; the full table, with the variants, is [`out/cell/summary.md`](out/cell/summary.md))

| Case | Heater W | Substrate center C (footprint) | Glass max C (max-min K) | PEEK C | Feedthrough flange C | Hottest CF joint C | KF / ISO FKM C | Coil W (water K) |
|---|---|---|---|---|---|---|---|---|
| 60/40 H2/Ar, 950 C | 124.0 | 778.6 (765-786) | 90.0 (44.2) | 109.9 | 74.4 | 70.3 (stage flange) | 33.6 / 25.4 | 68.4 (0.98) |
| 60/40 H2/Ar, 750 C | 82.4 | 638.1 (634-646) | 64.1 (27.6) | 87.6 | 62.3 | 59.0 | 29.0 / 24.1 | 46.2 (0.66) |
| 60/40 H2/Ar, 550 C | 49.7 | 486.6 (486-492) | 43.9 (14.4) | 68.3 | 51.3 | 48.8 | 25.6 / 23.0 | 28.4 (0.41) |
| BYU growth A (H2/C2H4), 750 C | 82.7 | 640.1 | 65.5 (28.8) | 91.1 | 63.3 | 59.6 | 29.1 / 24.1 | 46.1 |
| infiltration Ar/C2H4, 900 C | 100.7 | 741.8 | 90.7 (47.2) | 121.0 | 72.4 | 65.6 | 32.6 / 25.2 | 52.5 |
| Ar, 950 C | 108.7 | 772.5 | 98.6 (52.6) | 129.0 | 75.2 | 67.7 | 33.8 / 25.6 | 56.0 |
| 950 C, with natural convection (Raithby–Hollands) | 130.4 | 780.7 | 87.1 (41.2) | 108.1 | 75.5 | 72.2 | 33.6 / 25.4 | 73.3 |
| 950 C, sooted walls | 152.9 | 778.6 | 55.2 (15.3) | 118.2 | 89.6 | 86.1 | 30.7 / 24.2 | 93.9 |
| 950 C, no coil | 122.2 | 780.3 | 107.1 (39.6) | 129.3 | 88.7 | 84.4 | 44.0 / 26.9 | 0 |
| 950 C, coil bonded (epoxy / solder) | 124.6 | 778.3 | 86.5 / 86.2 (45.4) | 103.0 / 102.1 | 69.0 / 68.3 | 65.1 / 64.4 | 31.4 / 25.2 | 81.7 / 82.8 |
| 950 C, alumina k -25 % (96 % grade) | 114.8 | 764.5 | 85.4 (41.3) | 101.2 | 69.6 | 65.9 | 32.7 / 25.2 | 63.7 |
| 950 C, alumina emissivity 0.30 | 115.2 | 774.9 | 82.9 (39.6) | 105.5 | 72.2 | 68.3 | 32.4 / 25.0 | 63.9 |
| 950 C, **Mo carrier** | 131.4 | **811.5 (810-814)** | 88.0 (42.5) | 114.3 | 77.2 | 73.0 | 33.8 / 25.4 | 74.8 |
| 950 C, recess filled (flat button top), quartz carrier, *medium mesh* | 130.9 | **869.5** | 94.0 (47.0) | 112.4 | 74.9 | - | 34.4 / 25.7 | 72.3 |
| 950 C, recess filled, Mo carrier, *medium mesh* | 144.9 | **888.7** | 95.8 (47.7) | 119.6 | 79.2 | - | 35.3 / 25.9 | 82.6 |
| 950 C, glass's clear band 0.35-2.1 um passing (best estimate) | 124.0 | 778.6 | 85.5 (40.7) | 109.9 | 74.3 | 70.3 | 33.6 / 25.4 | 68.3 |
| 950 C, clear band to 2.8 um (bound) | 124.0 | 778.6 | 78.3 (35.0) | 109.9 | 74.3 | 70.3 | 33.6 / 25.4 | 68.2 |
| heater 1100 C | 163.2 | 884.5 | 113.6 (59.0) | 129.5 | 84.8 | 80.1 | 38.0 / 26.8 | 89.1 |
| heater 1200 C | 193.7 | **955.4** | 131.2 (69.8) | **144.1** | 92.5 | 87.4 | 41.5 / 27.9 | 105.0 (1.51) |
| 950 C, **2 coil turns on the stage arm** | 125.0 | 778.4 | 88.8 (43.9) | **85.4** | 54.2 | 50.3 | 33.2 / 25.4 | 80.6 (1.16) |
| 950 C, 4 turns on the stage arm | 125.2 | 778.4 | 88.7 (43.9) | **71.4** | 39.0 | 43.2 | 33.1 / 25.4 | 85.5 (1.23) |
| heater 1200 C, **2 turns on the stage arm** | 194.8 | 955.1 | 129.6 (69.5) | **111.1** | 65.3 | 60.5 | 40.9 / 27.8 | 122.0 (1.75) |
| heater 1200 C, 4 turns on the stage arm | 195.0 | 955.1 | 129.4 (69.4) | **93.1** | 45.2 | 57.3 | 40.9 / 27.8 | 128.7 (1.85) |
| 950 C, **sapphire window** (gray) | 124.0 | 778.6 | 53.9 (4.1) | 109.9 | 74.4 | 70.3 | 33.6 / 25.4 | 68.5 (0.98) |
| heater 1200 C, sapphire window (gray) | 193.7 | 955.3 | 75.5 (7.2) | 144.1 | 92.5 | 87.4 | 41.5 / 27.9 | 105.2 (1.51) |
| 950 C, sapphire window, its 0.17-5 um band passing | 124.0 | 778.6 | 41.8 (1.5) | 109.9 | 74.3 | 70.3 | 33.6 / 25.4 | 67.9 (0.97) |
| 950 C, **fused-silica heat-shield disc** in the viewport arm, gray, *medium mesh* (baseline 89.5 C, 44.1 K) | 123.4 | 776.8 | 53.9 (13.6) | 111.1 | 74.3 | 70.2 | 33.6 / 25.5 | 69.5 (1.00) |
| 950 C, heat-shield disc clear to 3.5 / 4.0 um, its band passing to the glass, *medium mesh* | 123.5 | 776.7 | 60.9 (21.0) / 63.9 (23.9) | 111.0 | 74.2 | 70.2 | 33.6 / 25.5 | 68.8 (0.99) |
| bare button in vacuum, 800 / 1000 / 1200 C | 57.1 / 96.2 / 152.6 (HeatWave: 49.8 / 64.1 / 88.4) | - | 67.1 / 98.9 / 139.7 | 114.5 / 142.0 / 174.1 | - | - | - | - |
| bare button, 1000 C, alumina emissivity 0.30 / 0.20 | 74.1 / 57.2 | - | - | - | - | - | - | - |

![Half cut at 950 C](out/figures/cut_h2ar60_950_bare.png)

*Simulation. Half cut through the cell at x = 0, at a 950 C heater set point in 60/40 H2/Ar with the bare coil.
Left: full range. Right: 20 to 150 C; white is above 150 C. The stage arm has no coil and is the warmest wall.
The PEEK connector and feedthrough flange sit at its bottom.*

### Transients ([`out/cell/transients.md`](out/cell/transients.md))

![Heat-up](out/figures/heatup_950.png)
![Cool-down](out/figures/cooldown_950_ar.png)
![Glass rate](out/figures/glass_rate.png)

Animation of both (simulation, unlisted): <https://www.youtube.com/watch?v=9llcqAjKY5E> (video ID `9llcqAjKY5E`).

## 6. Thermal stress in the viewport (T5)

Submodel: [`stress/viewport_stress.py`](stress/viewport_stress.py). It was written by a helper agent in this run
and reviewed here; each JSON in [`out/stress/`](out/stress/) records its inputs, sources and checks.
- **Geometry:** the VPZL-450's Kodial (7056) disc, its Kovar sleeve and the 304L flange. The sleeve profile is from
  the library reconstruction; the weld ring's shape is assumed.
- **Mesh:** a finer mesh of its own (median 6.5 elements through the glass, 11 in the rim band), with temperatures
  interpolated from the cell model.
- **Model and loads:** linear elastic, stress-free at 22 C. The seal's residual stress from manufacture is not
  included. The flange's mating face is held flat and is free to expand radially. 1 atm on both sides, so no
  pressure load.
- **Glass properties:** E 64 GPa, Poisson 0.21, CTE 5.15e-6/K (alpha E = 0.33 MPa/K), from
  `literature/properties.yaml`.
- **Allowable:** **4 to 6 MPa** long-term tension for glass with an as-used surface (SCHOTT TIE-33, 2015, p. 6). It is
  generic, not specific to 7056.

| Temperature field | Mount | Glass peak tension (MPa), where | 0.5 mm or more from the seal (MPa) | Rim hoop, thickness mean (MPa) | Free thin disc, analytic (MPa) |
|---|---|---|---|---|---|
| steady, 950 C set point | Kovar sleeve (reconstructed) | **8.3**, rim at the vacuum face, where the Kovar bond ends | 7.1 | 6.2 | 6.7 |
| steady, 950 C set point | free disc | 8.5, rim at the vacuum face | - | 6.7 | 6.7 (FE/analytic 1.001) |
| heat-up, 20 min (largest glass max-min, 50.5 K) | Kovar sleeve | **9.3**, same place | 8.2 | 7.1 | 7.6 |
| heat-up, 20 min | free disc | 9.6 | - | 7.6 | 7.6 |
| steady, 1100 C set point (substrate 885 C) | Kovar sleeve | 11.1 | 9.6 | 8.4 | 9.0 |
| steady, 1200 C set point (substrate 955 C) | Kovar sleeve | **13.3** | 11.4 | 10.0 | 10.7 |

- **Mesh refinement:** +4.1 % at the seal corner (a near-singular point), +0.9 % 0.5 mm from it, +1.2 % for the free
  disc.
- **Sanity checks:** a uniform 100 C gives zero stress in the free disc. The rim expands by alpha R dT to 0.5 %. The
  sleeve's own CTE mismatch adds 4.5 MPa at the seal and 1.3 MPa 2 mm inside it.
- **Kovar's Poisson ratio** (0.317, from a distributor sheet seen only in search results): 0.28 and 0.35 move the glass
  peak by +1.3 and -1.3 % (8.38 and 8.17 MPa) and the rim hoop by 0.1 %.
- **Metal parts:** at steady 950 C the peak von Mises is 43 to 49 MPa in the Kovar and 20 to 54 MPa in the flange.
  Both sit at sharp corners of the reconstructed weld and change with the mesh, so they are not resolved. The same
  corners reach about 200 MPa at a uniform 100 C. That shows the reconstructed sleeve and weld are stiffer and
  sharper than the real, thin sleeve, which the maker rates for a 350 C bake. The glass stress 0.5 mm or more from
  the seal moves under 1 % with the mesh, so the glass result does not depend on those corners.
- **Why not the thermal model's mount:** the thermal model's simplified 1 mm Kovar annulus would give 33 MPa. That is
  an artifact (it pushes the flange's expansion straight into the glass), so the stress model uses the sleeve's reconstructed profile.

**Verdict: the window exceeds the generic long-term allowable.** The glass's rim runs at 6.2 to 7.6 MPa mean hoop
tension, with peaks of 7.1 to 9.3 MPa at the vacuum face. That is 1.2 to 2.3 times the allowable, for hours per run
and 25 runs a day (REQ-310). Getting inside the allowable would need the glass's center-to-rim difference cut to 0.43 to
0.72 of today's.

**Higher set points make it worse.** A 950 C substrate needs the heater near 1190 C (section 5).
- At a 1100 C set point (substrate 885 C) the glass runs at 114 C with a 59 K max-min, and the sleeve peak is
  11.1 MPa.
- At 1200 C (substrate 955 C) it is 131 C, 70 K and **13.3 MPa**, 2.2 to 3.3 times the allowable
  ([`out/stress/h2ar60_1200_bare.json`](out/stress/h2ar60_1200_bare.json)).
- The peak tracks the glass's max-min, at 0.19 MPa per K for all three set points. The heat-shield disc below is
  scaled to 1200 C by the same ratio, 1.6, as an estimate; the sapphire window was run at 1200 C.

**Glass transparency** ([`cell/glass_sw.py`](cell/glass_sw.py)). The cell model makes the glass absorb 90 % of
every wavelength. In fact, 1 mm of 7056 passes about 92 % from about 0.35 to 2.1 um, then 27 to 54 % up to 2.8 um, and about
11 % or less beyond (Accu-Glass catalog, p. 140).

How the correction was computed:
- A band radiosity was solved on the converged 950 C field, with the same view factors and emissivities. In it, the
  glass reflects 7.5 % (n_d 1.4864, Corning), absorbs 3 % and passes the rest.
- 0.49 W in the band reaches the glass. Two thirds of it is the stage's light reflected off the stainless walls.
- The model had put 0.43 W of that into the glass. Removing it as a flux on the glass faces and re-running the cell
  and the stress gives:

| Glass treatment (steady, 950 C) | Glass max-min (K) | Peak, Kovar sleeve (MPa) | 0.5 mm or more from the seal (MPa) | Rim hoop (MPa) | Free disc, analytic (MPa) |
|---|---|---|---|---|---|
| opaque, emissivity 0.90 (as above) | 44.2 | 8.3 | 7.1 | 6.2 | 6.7 |
| clear 0.35 to 2.1 um (best estimate) | 40.7 | **7.6** | 6.6 | 5.7 | 6.1 |
| clear 0.35 to 2.8 um (upper bound on what passes) | 35.0 | 6.6 | 5.6 | 4.9 | 5.3 |

**Why the band matters so little:**
- **The hot parts emit little in the clear band.** At 680 to 950 C they emit only 4 to 14 % of their energy below
  2.1 um: the button 14 %, the coupon 10 %, the forest 7 % and the quartz carrier 4 %.
- **Long-wave radiation heats the glass, and no thickness passes it.** The gas is a net cooling path: in Ar the glass
  runs hotter (98.6 C, 52.6 K max-min) than in H2/Ar.
- **The heat-up scales the same way.** Scaled by the same ratio, the heat-up's 9.3 MPa becomes about 8.5 MPa. That
  is an estimate, not a run.

**The cool-down is benign.** The glass's max-min difference falls from 40 K to 1 K in 11 min, then reverses to under
4 K, with the center colder. By the free-disc relations that is under 1 MPa.

**The thermal mesh doesn't matter.** Mapping the fine cell mesh's field instead gives the same stress. That mesh
has 140,000 nodes and 3.4 mm glass elements, against 6.0 mm on the coarse one. The sleeve peak is 8.32 MPa and the
rim hoop 6.26 MPa: +0.5 % and +0.2 % on the coarse field
([`out/stress/h2ar60_950_bare_fine.json`](out/stress/h2ar60_950_bare_fine.json)).

One assumption still makes these numbers high: the thermal model joins the glass rim (49 C) to the flange (44 C)
through a 1 mm Kovar annulus. The real thin sleeve is likely a weaker heat path, which would leave the rim warmer
and the difference smaller.

Even so, the margin is negative or nil in every case. At the seal the stress is 6.6 to 8.3 MPa; 0.5 mm away it is
5.6 to 7.1 MPa. That agrees with Lesker's rule against direct radiation: shield the glass (a shutter or a reflective
shield opened only to image), or use a sapphire window. The next two subsections model a shield that stays in place
during growth (a fused-silica disc) and a sapphire window.

### Heat-shield disc (design variant)

A loose, standard 2 in. fused-silica window, 3 mm thick, sits in the viewport arm 34.6 mm in front of the Kodial
glass ([`cell/geometry.py`](cell/geometry.py) `HS_*`, `--heat-shield`). It is held by tabs that are not drawn, so it
floats. Its rim clears the bore by 4.7 mm. It is clear in the visible, so the side view of REQ-308 stays open; a
shutter would have to open during growth, when the stage is hottest.

The disc meshes only at the medium level, like the filled recess. Results at a steady 950 C:

| | Glass max C | Glass max-min K | Peak, Kovar sleeve (MPa) | Rim hoop (MPa) | Disc C |
|---|---|---|---|---|---|
| no disc (temperatures: medium mesh; stress: coarse and fine fields, which agree within 0.5 %) | 89.5 | 44.1 | 8.3 | 6.25 | - |
| disc, gray (stops all the light) | 53.9 | 13.6 | 2.46 | 1.85 | 112 to 145 |
| **disc clear to 3.5 um** (best estimate) | **60.9** | **21.0** | **3.87** | 2.94 | 91 to 116 |
| disc clear to 4.0 um (high side) | 63.9 | 23.9 | 4.41 | 3.34 | 86 to 108 |

![Kodial glass with and without the heat-shield disc](out/figures/window_shield_disc.png)

*Simulation, steady, medium cell mesh ([`viz/shield_figure.py`](viz/shield_figure.py)). Left: the glass's radial
temperature profile. Right: its sleeve FE peak tension over SCHOTT's generic 4 to 6 MPa; each bar spans that range.*

**The disc's clear band** ([`cell/shield_band.py`](cell/shield_band.py)). Clear fused quartz transmits from the UV to
about 3.5 to 4 um (Momentive, in [`literature/properties.yaml`](literature/properties.yaml)), and Kodial absorbs above
about 2.1 um. So a real disc passes 2.1 to 3.5 um light to the glass: 35 % of a 950 C surface's emission and 32 % of a
777 C one's. The gray disc stops it. The script runs the band radiosity of `glass_sw.py` on both steady fields, with and
without the disc, in two bands: 0.35 to 2.1 um, where both are clear, and 2.1 um to the disc's edge, where only the
disc is.
- What reaches the glass through the disc is the open arm's irradiation, less what comes around the disc through the
  4.7 mm gap, times the disc's transmittance (0.905; reflectance 0.065 and absorptance 0.03, agent-proposed).
- The gray model's excess absorption comes out of the disc.
- Both go into the cell model as fluxes, as for `glass_sw.py` (cases `heatshield_sw`).

Results ([`out/cell/medium/shield_band_h2ar60_950_bare_hshield_l35.json`](out/cell/medium/shield_band_h2ar60_950_bare_hshield_l35.json)):
- The open arm sends 2.1 W onto the glass in the two bands: 1.7 W through the disc and 0.28 W (13 %) around it.
- The glass gains 1.1 W (1.5 W with the disc clear to 4.0 um). The disc loses 2.2 W and runs 25 K cooler.
- Checks:
  - the open arm's 0.35 to 2.1 um irradiation of the glass, 0.494 W, matches the coarse mesh's 0.49 W from
    `glass_sw.py`;
  - the glass is meshed alike in both meshes (0.0 mm mapping distance);
  - the energy balance closes to 0.13 W, as in the gray case.

What it means:

- **The disc halves the glass's stress, to the allowable's low edge, with no margin:** 3.9 MPa with the disc clear
  to 3.5 um and 4.4 MPa to 4.0 um, against 4 to 6 MPa
  ([`out/stress/h2ar60_950_bare_hshield_sw35_medium.json`](out/stress/h2ar60_950_bare_hshield_sw35_medium.json)).
  Two things left out would push it up:
  - the heat-up, which raised the bare glass's peak by 12 %, was not run with the disc (scaled by the same 12 %:
    4.3 to 4.9 MPa);
  - metals emit more at short wavelengths than their total emissivity (the same lean as in `glass_sw.py`).

  One pushes it down: the rim's heat path through the Kovar annulus (above), which applies to every row.
  So on its own the disc does not clear the glass. The sapphire window does, by a wide margin.
- **At a 1200 C set point**, scaled by the bare glass's 1.6, the disc gives about 6.2 to 7.1 MPa: over the
  allowable.
- **A disc that also absorbed 2.1 to 3.5 um** would land near the gray row (2.5 MPa), but it would carry that heat
  itself, as the gray disc does (112 to 145 C). Its own stress was not checked.
- **The disc itself is no concern.** Fused silica's alpha E is about 0.04 MPa/K (0.55e-6/K and 72.5 GPa in
  [`literature/properties.yaml`](literature/properties.yaml)). Even the fully constrained bound on the gray disc's
  33 K spread, alpha E dT/(1 - nu), is 1.6 MPa, against the 48 MPa design tensile strength Momentive gives for fused
  quartz.
- **Nothing else moves:** heater power 123.4 to 123.5 W against 123.5 W, and the substrate 776.7 to 776.8 C against
  776.4 C.
- **What it costs:** soot or carbon on the disc will need cleaning, but the disc is a loose part, easy to swap. As a
  flat 3 mm plate in the imaging path, it moves the camera's focus by t (1 - 1/n), about 0.9 mm.

### Sapphire window (design variant)

The same mount and cell, with the window in sapphire.

Properties ([`cell/run.py`](cell/run.py), [`stress/viewport_stress.py`](stress/viewport_stress.py) `ALT_WINDOWS`):
- **Conductivity:** 27.2 W/m K at 300 K (Crystran). Kyocera gives 42 W/m K at 20 C; the lower value is used.
- **Emissivity:** gray 0.85 (agent-proposed), with its clear band (0.17 to 5 um, Crystran 0.17 to 5.5 um) corrected
  as for the glass: two faces reflect 0.14 (n 1.75), and it absorbs 0.02.
- **Stress inputs:** E 335 GPa (Crystran) to 470 GPa (Kyocera). CTE 5.0e-6/K (Crystran, near room temperature) to
  7.7e-6/K (Kyocera, mean 40 to 400 C, parallel to the c axis: an upper bound here). So alpha E is 1.7 to 3.6 MPa/K,
  against 0.33 for Kodial.
- **Strength:** an apparent elastic limit of 300 MPa (Crystran) and a flexural strength of 690 MPa (Kyocera). No
  maker gives a long-term design allowable.
- **Stress method:** the analytic free disc only. A sapphire viewport is brazed, not sealed like the Kodial modeled
  here, so the sleeve FE does not apply. The Kodial sleeve FE put its peak at 1.24 to 1.32 times the free disc's rim
  hoop.

| Window, steady 950 C | Max C | Max-min K | Rim hoop, free disc (MPa) | Share of 300 MPa |
|---|---|---|---|---|
| Kodial, opaque (as above) | 90.0 | 44.2 | 6.7 | - |
| sapphire, gray | 53.9 | 4.1 | 2.9 to 6.2 | 2.1 % |
| sapphire, clear band passing | 41.8 | 1.5 | 1.0 to 2.2 | 0.7 % |
| sapphire, gray, **1200 C set point** | 75.5 | 7.2 | 5.0 to 10.8 | 3.6 % |

With the Kodial sleeve's peak-to-rim-hoop factor (1.32), the peak would be 1.4 to 8.2 MPa, under 3 % of 300 MPa. At a
1200 C set point it would be 6.6 to 14.2 MPa, under 5 % of 300 MPa (about 15 MPa, 5 %, at the heat-up's largest
max-min, scaled)
([`out/stress/analytic/h2ar60_1200_bare_sapphire_sapphire.json`](out/stress/analytic/h2ar60_1200_bare_sapphire_sapphire.json)).

![Kodial against sapphire](out/figures/window_kodial_sapphire.png)

*Simulation, steady 950 C set point. Left: the window's radial temperature profile, thickness mean. Right: peak
tension over the allowable (Kodial: sleeve FE against SCHOTT's generic 4 to 6 MPa; sapphire: free disc times 1.32
against 300 MPa, since no maker gives an allowable). The sapphire bars span the makers' range of alpha E.*

**Heat-up** ([`out/cell/coarse/heatup_950_dt20_sapphire.json`](out/cell/coarse/heatup_950_dt20_sapphire.json); gray,
so an upper bound; first 15 min):
- the window's vacuum face heats at most **1.9 C/min** (at 540 s), against 8.0 C/min for Kodial;
- its max-min stays at 4.5 K or less.

That is under even Lesker's 2 to 3 C/min for Kodial. On the 100 C/min ramp to a **1200 C set point**
([`out/cell/coarse/heatup_1200_dt20_sapphire.json`](out/cell/coarse/heatup_1200_dt20_sapphire.json), 16 min) the
window heats at most **3.0 C/min** (2.95, at 660 s) and its max-min reaches 7.8 K: the top of that rule. Its clear
band passing, which cut the steady max-min from 4.1 to 1.5 K at 950 C, would lower it; slowing the ramp's last
stretch would too. Search snippets of Vacgen's sheet give 3 C/min for its
sapphire zero-length viewports; the page itself was blocked (403) and was not read.

**Why it is cooler:** sapphire carries the absorbed heat to the cooled rim about 20 times better than Kodial. Kodial's
center is an insulated hot spot.

**Caveats:**
- The window-to-flange path is the Kodial model's 1 mm Kovar annulus. A brazed sapphire mount differs, which moves
  the window's temperature level more than its gradient.
- Sapphire CF viewports are catalog items (Accu-Glass: baked repeatedly to 350 C). A 4.5 in. size, its view
  diameter and its price were not checked.

## 7. Against the makers' ratings ([`literature/ratings.csv`](literature/ratings.csv))

| Part | Rating (source) | Worst case here | Margin | Verdict |
|---|---|---|---|---|
| CF copper gaskets (GA-0450/0275) | 450 C (Lesker) | 87 C (stage flange joint, heater 1200 C) | > 360 K | fine |
| FKM O-rings: KF40 rings, ISO63 ring | 204 C continuous (Chemours, Viton) | 44 C (no coil) | > 160 K | fine |
| Tube coupling O-ring (O-V120) | 210 C (Lesker) | 42 C (no coil, preheater off) | > 160 K | fine here; **light piped down the quartz tube from a hot preheater is not modeled** (MTI warns of it) |
| Gate valve seat / actuator | 120 C / 60 C (Lesker manual) | 28 C | > 30 K | fine |
| Feedthrough flange (Accu-Glass 100800) | 250 C | 93 C (heater 1200 C) | 157 K | fine |
| PEEK connector (Accu-Glass 100970) | 250 C rating; Tg onset 143 C (Victrex 450G) | 110 C at 950 C; 129 C with no coil or in Ar; **144 C** with the heater at 1200 C | 33 K to Tg at 950 C; none at 1200 C | **tight**: two coil turns on the stage arm give 111 C at the 1200 C heater (32 K to Tg), four give 93 C |
| Viewport glass, temperature | 350 C bake (Lesker); 250 C (Accu-Glass, 7056) | 140 C (bare button, 1200 C) | > 100 K | fine |
| Viewport glass, ramp | 2 to 3 C/min (Lesker); 10 C/min (Accu-Glass) | 8.0 C/min heating, 7.6 C/min cooling | -5 C/min against Lesker | **breaks Lesker's rule** for 7 to 8 min per run |
| Viewport glass, thermal stress | 4 to 6 MPa long-term tension (SCHOTT TIE-33, generic glass) | 8.3 MPa steady (7.6 with the glass's clear band passing), 9.3 MPa during the heat-up; 13.3 MPa at a 1200 C set point | -1.6 to -9.3 MPa | **exceeds**: use sapphire; a fused-silica disc in front reaches 3.9 to 4.4 MPa, the allowable's low edge (6 to 7 MPa at 1200 C, scaled; section 6) |
| Sapphire window (variant), thermal stress and ramp | 300 MPa apparent elastic limit (Crystran); 2 to 3 C/min (Lesker, for Kodial) | peak 8.2 MPa at most (rim hoop 6.2); 1.9 C/min (gray). At a 1200 C set point: 14.2 MPa, 3.0 C/min | about 37 times; 0.1 to 1.1 C/min. At 1200 C: about 21 times; -0.95 to +0.05 C/min | **passes**; at the rule's top at 1200 C (section 6) |
| Viewport glass, "no direct thermal radiation" | Lesker | the glass sees the heater, carrier and forest | - | **breaks the rule**; a shield or a different window is a design choice for the growth model |
| HeatWave 102746 | 1200 C | 1190 C needed for a 950 C substrate | 10 K | **no margin**: the carrier and recess limit the substrate |

## 8. Not modeled, and what the numbers rest on

- **The heater element's extent.** The element is assumed to fill the recess radius (r < 9.15 mm) at the
  thermocouple's depth. If the real element spreads under the whole face, the annulus that carries the carrier runs
  hotter and the substrate offset shrinks. This assumption, and perfect contacts (real contacts add resistance and
  raise the offset), dominate the substrate numbers. Neither was varied.
- Window transmission: the Kodial glass is modeled as opaque and absorbing (emissivity 0.90). The band correction of
  section 6 shows this matters little: the glass's max-min falls from 44.2 K to 40.7 K (35.0 K at most). The
  correction holds the other surfaces gray. Metals emit more at short wavelengths than their total emissivity
  suggests, so it slightly understates what passes.
- Gas flow and forced convection are not modeled. BYU's 1,200 sccm through a 60 mm bore gives Re of about 10, so
  natural convection dominates; the Raithby–Hollands variant brackets it (+5 % power).
- The forest's conductivity (0.5 W/m K) sets the top-to-base drop (95 K at 950 C). Published values span 0.1 to
  more than 10 W/m K, so the forest-top temperature is uncertain. The base, where the catalyst is, is not affected.
- Bolted-joint contact resistance, gasket temperature gradients inside the gasket, the KF clamps, and light piped
  down the quartz tube from a hot preheater.
- The gas property tables stop at 1,400 K and the solid tables at 1,200 K. Above that the last value holds, which
  affects only the heater-1200 C case near the button.

## 9. What would validate it

1. POC-302 (stage heater in the cell): thermocouples on the carrier center and edge, the coupon, the PEEK connector
   and the stage flange, the glass rim and center (air side), and the coil inlet and outlet. Compare with the
   950 C case: substrate offset, footprint spread, heater power, connector and glass temperatures, coil heat
   (flow times water rise).
2. Heat-up and cool-down with the same thermocouples, logged at 1 Hz, against section 5's transients.
3. The vacuum check at 800 to 1200 C on the bare button pins down the alumina emissivity (section 5, last rows).

## 10. Rerun

From the repository root (CalculiX 2.21 from apt; Python 3.14 system for gmsh and CalculiX driving; a Python 3.12
venv for Cantera, trimesh/embreex and pyvista):

```bash
export PIP_TIMEOUT=600 PIP_RETRIES=2
uv venv /tmp/venv312 --python 3.12
uv pip install --python /tmp/venv312/bin/python cantera==3.2.0 trimesh==5.2.4 embreex==4.4.0.post1 \
    pyvista==0.49.3 matplotlib numpy scipy
sudo apt-get install -y calculix-ccx gmsh python3-gmsh xvfb ffmpeg      # system python3 with gmsh 4.14

/tmp/venv312/bin/python simulation/thermal-fea/handcalc.py --out simulation/thermal-fea/out/handcalc
/tmp/venv312/bin/python simulation/thermal-fea/cell/gas_tables.py                 # out/cell/gas_tables.json
python3 simulation/thermal-fea/validation/v2_spheres_gas_radiation.py
python3 simulation/thermal-fea/validation/v134_slab_fin_disc.py
python3 simulation/thermal-fea/validation/v5_shadowing.py
/tmp/venv312/bin/python simulation/thermal-fea/fea/viewfactors.py --validate --json simulation/thermal-fea/out/validation/v6/result.json

# cell cases (RUN1_PY312 points at the venv that traces the view factors); about 2 min each on 4 cores
python3 simulation/thermal-fea/cell/run.py --level coarse --cases baseline,coil,gas,conv,soot,alumina96,eps,carrier,hot
python3 simulation/thermal-fea/cell/run.py --level coarse --cases vacuum,vacuum_eps --no-carrier
python3 simulation/thermal-fea/cell/run.py --level medium --cases baseline --only h2ar60_950_bare
python3 simulation/thermal-fea/cell/run.py --level fine --cases baseline --only h2ar60_950_bare
python3 simulation/thermal-fea/cell/run.py --level medium --cases boss --fill-recess     # the coarse sizes fail to mesh this variant
python3 simulation/thermal-fea/cell/run.py --level coarse --cases rays,ccxvf
python3 simulation/thermal-fea/cell/run.py --level coarse --cases stagecoil --threads 1      # 3.5 min each
python3 simulation/thermal-fea/cell/run.py --level coarse --cases sapphire --only h2ar60_950_bare_sapphire
python3 simulation/thermal-fea/cell/glass_sw.py --case h2ar60_950_bare_sapphire --lam1 0.17 --lam2 5.0 --rho 0.14 --absorbed 0.02
python3 simulation/thermal-fea/cell/run.py --level coarse --cases sapphire --only h2ar60_950_bare_sapphire_sw
python3 simulation/thermal-fea/cell/run.py --level coarse --cases heatup_sapphire --threads 4     # 10 min
python3 simulation/thermal-fea/cell/run.py --level medium --cases heatshield --heat-shield --threads 4     # the coarse sizes fail to mesh it
python3 simulation/thermal-fea/stress/viewport_stress.py --field simulation/thermal-fea/out/cell/medium/h2ar60_950_bare_hshield_T.npz \
    --heat-shield --mounts sleeve,free --levels "sleeve=2;free=2" --no-sanity
python3 simulation/thermal-fea/cell/shield_band.py --lam-d 3.5     # needs the medium h2ar60_950_bare and hshield fields
python3 simulation/thermal-fea/cell/shield_band.py --lam-d 4.0
python3 simulation/thermal-fea/cell/run.py --level medium --cases heatshield_sw --heat-shield --threads 4     # 10 min
for c in sw35 sw40; do python3 simulation/thermal-fea/stress/viewport_stress.py \
    --field simulation/thermal-fea/out/cell/medium/h2ar60_950_bare_hshield_${c}_T.npz \
    --heat-shield --mounts sleeve,free --levels "sleeve=2;free=2" --no-sanity; done
python3 simulation/thermal-fea/viz/shield_figure.py     # out/figures/window_shield_disc.png
for c in h2ar60_1100_bare h2ar60_1200_bare; do python3 simulation/thermal-fea/stress/viewport_stress.py \
    --field simulation/thermal-fea/out/cell/coarse/${c}_T.npz --mounts sleeve,free --levels "sleeve=2;free=2" --no-sanity; done
python3 simulation/thermal-fea/cell/run.py --level coarse --cases sapphire1200 --threads 4     # 2 min
python3 simulation/thermal-fea/cell/run.py --level coarse --cases heatup_sapphire1200 --threads 4     # 10 min
for c in h2ar60_950_bare_sapphire h2ar60_950_bare_sapphire_sw h2ar60_1200_bare_sapphire; do python3 simulation/thermal-fea/stress/viewport_stress.py \
    --field simulation/thermal-fea/out/cell/coarse/${c}_T.npz --analytic-only sapphire; done
python3 simulation/thermal-fea/cell/run.py --level coarse --cases heatup,cooldown --threads 1     # 15 to 25 min each
python3 simulation/thermal-fea/cell/vf_diag.py --level coarse --vwf simulation/thermal-fea/out/cell/coarse/vf_72bb4f7991a2_ccx_open.vwf \
    --json simulation/thermal-fea/out/cell/coarse/vf_diag_ccx_open.json
python3 simulation/thermal-fea/cell/summarize.py
python3 simulation/thermal-fea/cell/transients.py
python3 simulation/thermal-fea/stress/viewport_stress.py --field simulation/thermal-fea/out/cell/coarse/h2ar60_950_bare_T.npz
python3 simulation/thermal-fea/stress/viewport_stress.py --frd simulation/thermal-fea/out/cell/coarse/heatup_950_dt20.frd --time 1200 \
    --mounts sleeve,free --levels "sleeve=2;free=2" --no-sanity
python3 simulation/thermal-fea/stress/viewport_stress.py --field simulation/thermal-fea/out/cell/fine/h2ar60_950_bare_T.npz \
    --mounts sleeve,free --levels "sleeve=2;free=2" --no-sanity          # thermal-mesh check: writes h2ar60_950_bare_fine.json
for nu in 0.28 0.35; do python3 simulation/thermal-fea/stress/viewport_stress.py --field simulation/thermal-fea/out/cell/coarse/h2ar60_950_bare_T.npz \
    --mounts sleeve --levels "sleeve=2" --no-sanity --kovar-nu $nu --tag _kovarnu${nu/./}; done          # Kovar Poisson ratio
# glass band correction (needs h2ar60_950_bare and its vf_*_mc2000.vwf), then the corrected cell and stress
python3 simulation/thermal-fea/cell/glass_sw.py --case h2ar60_950_bare --lam2 2.1
python3 simulation/thermal-fea/cell/glass_sw.py --case h2ar60_950_bare --lam2 2.8
python3 simulation/thermal-fea/cell/run.py --level coarse --cases glass_sw
for c in gsw21 gsw28; do python3 simulation/thermal-fea/stress/viewport_stress.py \
    --field simulation/thermal-fea/out/cell/coarse/h2ar60_950_bare_${c}_T.npz --mounts sleeve,free --levels "sleeve=2;free=2" --no-sanity; done
python3 simulation/thermal-fea/viz/export_mesh.py --level coarse
xvfb-run -a /tmp/venv312/bin/python simulation/thermal-fea/viz/render.py --still h2ar60_950_bare
xvfb-run -a /tmp/venv312/bin/python simulation/thermal-fea/viz/render.py --movie heatup_950_dt20,cooldown_950_ar_dt30
python3 simulation/thermal-fea/viz/window_figure.py          # out/figures/window_kodial_sapphire.png
```

Large files are not committed and are rebuilt by the commands above: meshes, `.frd` fields, `.vwf` view factors
(0.5 to 1.6 GB each) and `_T.npz` fields. Each case's JSON records its inputs, mesh hash, view-factor file,
CalculiX run time and warnings.

**Versions (2026-12-11):**
- CalculiX 2.21 (apt);
- system Python 3.14.4 with gmsh 4.14.0, numpy 2.3.5, scipy 1.16.3, matplotlib 3.10.7;
- venv Python 3.12.16 with Cantera 3.2.0, numpy 2.5.5, trimesh 5.2.4, embreex 4.4.0.post1, pyvista 0.49.3, VTK
  9.6.2, matplotlib 3.11.2;
- ffmpeg 8.0.1.

Run times are on the 4-core runner.

## 11. Files

- `handcalc.py`, `out/handcalc/`: hand calculations (gas properties, HeatWave's vacuum figures, stage loss bounds,
  coil).
- `literature/`: ratings, properties, references, sources and notes. Edison refused the key
  (`literature/edison/README.md`).
- `fea/ccx.py` (CalculiX input and output), `fea/viewfactors.py` (ray-traced view factors, V6).
- `validation/`: V1 to V5. `out/validation/`: their results.
- `cell/`:
  - `geometry.py`, `cellmesh.py`, `gas_tables.py`;
  - `run.py` (all cases);
  - `vf_diag.py`, `summarize.py`, `transients.py`;
  - `glass_sw.py` (the glass's clear band, as a flux correction);
  - `shield_band.py` (the heat-shield disc's clear band: the light it passes to the glass).
- `out/cell/<level>/*.json`: one per case.
- `stress/viewport_stress.py`, `out/stress/`: the viewport submodel; `out/stress/analytic/`: the sapphire window's
  free-disc checks.
- `viz/`: renders, the animation and the window figures (`window_figure.py`, `shield_figure.py`).
- `out/figures/`: the figures.
- [`HANDOFF.md`](HANDOFF.md): changes this run proposes outside its folder.
