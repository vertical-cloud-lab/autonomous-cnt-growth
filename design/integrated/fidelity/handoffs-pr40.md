# Hand-offs from the 18 reconstruction runs (PR 40), and what the integration pass did with each

Source: the 18 reports on [PR 40](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/40)
("Reconstruction 1 of 10" to "10 of 10", "11 of 18" to "18 of 18"; runs 10, 12 and 13 report in their
retries' comments). Integration pass started 2026-12-10 23:21 UTC. Status: `todo`, `done` (with the
commit), `deferred` (with the reason), `for Rob/Sterling` (a decision, not ours).

Owner key: **G** growth CAD (`design/growth/`), **M** in-situ and mechanical CAD (`design/in-situ/`,
`design/mechanical/`), **R** robotics and safety CAD (`design/robotics/`, `design/safety/`), **S** shared
records (BOM CSVs, `requirements/`, `decisions/`, `docs/interfaces.md`, `cad/library/MANUAL_DOWNLOADS.md`,
`design/integrated/fidelity/geometry_sources.py`, `outreach/`, `worklog.md`), **A** animation and stills
(`design/integrated/`).

## Joints first (growth cell, CF and KF/ISO)

| # | From | Hand-off | Owner | Status |
|---|---|---|---|---|
| J1 | R11 | `design/growth/cad/model.py`: `cross_c2f` 104.648 -> 104.775; nipple 125.197; `gv_adapter_len` 109.601; `exh_adapter_len` and the inlet adapter 49.657 (stage flange overlaps the cross by 499 mm3 until then) | G | done (e846a7f): Params match the library parts, new check |
| J2 | R11 | `design/growth/cad/groups/cell.py`: bolt grip 19.05 through the rotatable rings on -x, -y, -z, 17.272 through fixed flanges (each hardware group overlaps 1298 mm3 until then); gasket kinds ('rotatable','fixed') and ('fixed','VPZL-450'); Lesker's 0.813 mm washers instead of `F.washer_t`; stud engaged part at the 5.367 tap drill | G | done (e846a7f): grip with the mating flange and washers; 7.30 / 9.07 mm past the nut |
| J3 | R11 | C6-0450 rotatable ports are -x, -y, -z (earlier model: -z and +x) | G | done (e846a7f): rotatable -x, -y, -z |
| J4 | R11 | `cad/library/standards/vacuum_flanges.py` should build its CF flanges from `kurt-j-lesker/_cf.py` (one knife profile, 2.720 / 4.470 in. OD) | G | done (e846a7f): `vacuum_flanges.py` builds CF from `_cf.py` |
| J5 | R12 | `vacuum_flanges.py`: ISO63 gap 8.0 -> 3.914 (QF63-SAVR web; claw heel 4.64 mm off the valve face otherwise) | G | done (e846a7f): ISO63 gap 3.914 |
| J6 | R12 | `vacuum_flanges.py`: KF gap 4.0 -> 3.937 and counterbore 2.0 -> 2.667 together with `_kf.JOINT_GAP` | G | done (e846a7f): KF gap 3.937 and counterbore 2.667 from `_kf.py`; ring fillet 0.10; KF part.yaml regenerated (76b654f) |
| J7 | R12 | `cell.py` can use QF40-150-SRV for the KF40 joints (40.895 lip fits the 41.402 counterbore) | G | done (e846a7f) |
| J8 | R12 | `groups/exhaust.py`: check `info["bellows"]["min_bend_r"]` against `MH-QF-B24.MIN_BEND_R` (81.0 single, 121.0 repeated); the route bends to 59.6 mm (take up 64 mm by compression, 10.6 %, or widen the offset) | G | done (e846a7f): pump moved, S-routed bellows at 104.1 mm radius; DEC-327 (proposed) |
| J9 | R13 | MH-QF-B24 is 103 convolutions; each Boolean with it takes about 55 s and the growth all-pairs check no longer finishes in 28 min: add an envelope build option for the checks | G | done (e846a7f): envelope option for checks |
| J10 | R11 | `cad/library/heatwave-labs/102746/stage.py` and `design/integrated/check_interfaces.py` use the cross lengths | G | done (e846a7f): `z_flange` -104.775 |
| J11 | R11 | `design/in-situ/cad/model.py`: `VP.JOINT_GAP` 0.711 is the hand-tight gap (made-up joint 0); viewport bolt engagement 21.5; purge spacer still draws the old generic knife (`RECESS_H` 1.0, `KNIFE_H` 0.25, `JOINT_GAP` 0.55) | M | done (e846a7f): joints made up, 35 % gasket crush, studs and bolts engaged 22.0 / 21.4 mm |
| J12 | R11 | VPZL-450 glass sits 4.801 behind the knife face, 63.48 across: camera standoff and field-of-view checks should use these | M | done (e846a7f): `g17_window()` and `g17_limits()` with checks; IF-05 reads the Kodial index |
| J13 | R11 | IF-05 "needs 145.9 (flange face 118.0)", IF-06 aperture radius 31.7 (was 35.5): regenerate `design/integrated/out/interfaces.json` | S | todo |

## Growth (other)

| # | From | Hand-off | Owner | Status |
|---|---|---|---|---|
| G1 | R17 | `design/growth/cad/model.py` lines 95-97: `pump_l/w/h` 358.0/140.0/181.0 -> 357.91/139.70/181.12 (or read from the library part) | G | done (e846a7f) |
| G2 | R17 | exhaust hose routing takes `datums("agilent")["exhaust"]` (tip at Y -15.84; old model 4 mm) | G | done (e846a7f); barb root and lead-in from the maker STEP (f7546bb) |
| G3 | R18 | `groups/gas.py` line 526: "aluminum body, 316 wetted" -> stainless flow body; MFC mass 544 g each; DB-9 hood and bend need about 60 mm (room exists) | G | done (e846a7f) |
| G4 | R14 | regenerate `design/growth/cad/out` (cut list M7 243 -> 255; wrench CSV, four wider arcs) and renders | G | done (e846a7f) |
| G5 | R13 | exhaust notes: ASVQF25-24DC datums unchanged, new `seat`; C41411000 and CV0150SVQF necks 41.0 default; CV0150SVQF hangs six-pad (inlet) end up; AGV0250PVIF `build(part="full")` adds switch holders, cables, plugs (check within 155 mm of -x near y 182-194, 348-360); KJL275808 display toward the operator, DE-9 needs 45 mm; AA01A `rear` datum 115.1 -> 117.6 | G | done (e846a7f) |
| G6 | R1 | furnace: re-run the growth model (feet on 4.80 shims; platform 338 x 378) | G | confirmed: shims 4.80 mm, platform 338.0 x 378.0 |
| G7 | R2 | `stage.py` builds the heater `detail="light"`; `stage.py --full-heater` check | G | done (e846a7f): 37 pass |
| G8 | R14 | -CM-2 switches on V1 and V2: keep about 60 mm plus the cable bend clear above | G | done (e846a7f): 96 mm clear |
| G9 | R15 | Z+ 89.5 tall on legs, 388 deep overall, 55 mm rear keep-out; E5CC 59.0 behind the door without its cover, 72.1 with | G | done (e846a7f); the E5CC adapter is now its own part, fitted from behind (f7546bb) |

## In-situ and mechanical

| # | From | Hand-off | Owner | Status |
|---|---|---|---|---|
| M1 | R7 | `design/mechanical/cad/model.py`: the punch bears on `load_seat_top` (z 13.72, 2.29 below the top) inside the 6.35 mm U-notch: load nose <= 5.24 mm dia (`LOAD_NOSE_MAX_D_MM`), >= 2.29 mm long (`LOAD_NOSE_MIN_LEN_MM`); same for the in-situ overload cartridge face | M | done (e846a7f): fault `fat-nose` |
| M2 | R7 | `bolt_down_seat` z 10.16 -> 12.95: a 6-32 x 3/4 SHCS leaves about 6.1 mm of thread below the mount face; check the tapped depth in the 8 mm plate | M | done (e846a7f): 6.10 mm engaged (needs 5.26) |
| M3 | R8 | thermocouple route: first bend starts 4.1 mm from the tip at r 4.72 (3 x D); at WIKA's 5 x D (7.87) it starts 0.9 mm from the tip: lengthen the first leg to 18 mm or more; use `bent_route()` / `check_route()` from the part's build.py | M | done (e846a7f): first bend 15.3 mm from the junction |
| M4 | R8 | add the mated SMPW-K-F jack (`parts(path)["jack"]`) and its leads to the module and the moving-probe sweep | M | done (e846a7f): jack and leads drawn; M26b maps them |
| M5 | R12 | QF50XQF40 is 43.18 (drawing) or 39.878 (Lesker CAD): the probe stack shortens 3.30 mm if the part matches the CAD | M | option `--qf50x cad` added (e846a7f); it fails as drawn: measure the reducers before the hub is machined (for Rob/Sterling) |
| M6 | R8, R9, R10 | `design/in-situ/cad/FIDELITY.md` lines 81-82 (Raman probe, MK2-M5), `design/mechanical/cad/out/library_fidelity.md` (KMQIN envelope 19.00 x 8.00 x 654.60 -> 17.02 x 8.28 x 644.55) | M | done (e846a7f) |
| M7 | R10 | MK2-M5 at IF-07: two S35 sockets 80 mm apart under the mounting face (sample X 39.65, counterweight X -40.35, Y -18.29, seat Z -43.55); NW10 purge inlet at `vacuum_port`; allow 80 mm on -X for the plugs | M, S | done (e846a7f): IF-07 numbers |

## Robotics and safety

| # | From | Hand-off | Owner | Status |
|---|---|---|---|---|
| R1 | R16 | `design/robotics/cad/model.py` PARAMS: `arm_mount_x` +258 -> -247 +- 6; `module_mass` 81.5 -> 95 +- 3; `module_com_x, module_com_z` (98, 490) -> (-145 +- 36, 486 +- 43); tower 297.5 mm at the rear | R | done (ddf279b): arm mount at the rear, 95 kg; stow pose and route hub moved |
| R2 | R16 | transport pod: `POD_XY` (-250, 0) is inside the tower; move into the load area (x -92 to +390), e.g. x 150; deck grid 100 mm, so the pod's 50 mm bolt pattern changes | R | done (ddf279b): pod at x 235 (150 failed the forearm check), bolts (+/-100, +/-100), lid on +y |
| R3 | R16 | tip-over (REQ-707): negative margins at 0.3 g reaching back 600 mm with 12.5 kg (-51) and 1000 mm sideways (-68): speed or payload limits | R, S | done (ddf279b): limits in REQ-707 note (proposed), RISK-706 |
| R4 | R6, R15 | `design/safety/cad/library_parts.py`: honor `fidelity_note` (as `check_fidelity.py` does); read `drawing_mm` or `published_mm`; accept `fidelity` as a mapping (waveshare); regenerate `design/safety/out/cad` (`panel.py --render`, `model.py --render`, `library_parts.py --check --sheet`; never `--render` on the IDEC parts) | R | done (ddf279b) |
| R5 | R15 | safety C10 measures the reset button at the `panel_hole` datum, not the bounding-box center (1200 -> 1202 artifact) | R | done (ddf279b): 1200 mm |

## Shared records

| # | From | Hand-off | Owner | Status |
|---|---|---|---|---|
| S1 | R13 | BOM G39 (C41411000): Edwards PV40PKA; air inlet Rp 1/8 (BSP), so the pilot line needs an Rp 1/8 male adapter; microswitch 24 V 1.5 A closes fully open: position input in the I/O list | S | done (9300cd5): manufacturer Edwards PV40PKA, Rp 1/8 adapter and IO-43 position input |
| S2 | R13 | BOM G112 (CV0150SVQF): "flow arrow away from the vent valve" | S | done (9300cd5) |
| S3 | R7 | BOM M02, M03: per-model pages (GSO-100, GSO-1K), 745.00 USD each (read 2026-12-10), anodized aluminum body | S | done (9300cd5) |
| S4 | R8 | BOM M26 description (molded miniature male, 16.66 x 7.92 x 19.6 mm body, 7.5 mm boss, mates SMPW-K-F); add SMPW-K-F jack and SMCL clip lines (PCLM-SMP only if needed) | S | done (9300cd5): M26 description; M26b note (SMCL and PCLM-SMP sold separately). SMCL line deferred: page and price not read |
| S5 | R9 | BOM C22b description (body 54.0 x 23.24 x 14.74, LWD-47 barrel, 5.0 mm BX armor) | S | done (9300cd5) |
| S6 | R10 | BOM C20 note points to the reconstruction | S | done (9300cd5) |
| S7 | R15 | BOM G83: one E53-COV17 terminal cover per E5CC (100-240 VAC terminals exposed otherwise); Z+ cord set is C15 (IEC C16 inlet) | S | done (9300cd5) as notes on G83 and G84; an E53-COV17 line is deferred until its page and price are read (DigiKey blocks the runner) |
| S8 | R18 | BOM G24-G28: valve can height varies by build (56 or 69 mm); a 50 SCCM G28 is a smaller body the model does not cover | S | done (9300cd5) |
| S9 | R5 | BOM M92: reconstruction link, 600 x 600 footprint, 687 closed and 937 raised, keep-clear zones, H2Secure box 269 x 296 of bench; ask for SiC furnace with H2Secure | S | done (9300cd5) |
| S10 | R6 | BOM SF13, SF16: 4S box 2 1/8 in. deep with knockouts (contractor-supplied); the detector plate is the cover | S | done (9300cd5) |
| S11 | R1 | BOM G1/G2: FL25 ships with G1; FL25 seals 25-26 mm OD, TQ25D1000 is 25 +- 0.5 | S | done (9300cd5) |
| S12 | R14 | consider MS-IG-468 gap inspection gauge among the assembly tools | S | not needed: already in the BOM as G75 |
| S13 | R16 | BOM R11 note: IDEC's size listing for the charger (237 x 622 x 287) disagrees with MiR's images (179 x 622 x 345) | S | done (9300cd5); DEC-710 |
| S14 | R11 | BOM: VZCUA38 and VPZL-275Q link their own part pages | S | not needed: C10 and C13 already link their own pages |
| S15 | R1 | IF-19: 573.9 mm above the floor during the swing; at rest 442.7 to 500.5 from the base's front edge, up to 110.5 behind the base | S | done (9300cd5): IF-19 |
| S16 | R3 | IF-18 (indenter loading): opening x +-338.7 from z 887.0 to 1943.8 at y 17.5; tray load position (-8.5, 375.6, 1169.3) along +y from y -400 with the lid up; 22 mm headroom over the tray | S | done (9300cd5): IF-18 |
| S17 | R3, R4 | REQ-930: G200X lid 2671 mm at the assumed 110 deg (2339 at 80); DMA 850 headroom 686 -> 710 mm (peak during the tilt) | S | done (9300cd5): REQ-930 note |
| S18 | R4, R5 | RISK-519 and REQ-510: DMA furnace opening is two moves (unlatch, lift 65, tilt 82.9) with a spring mechanism; TMA lift motorized, swivel by hand, loading needs a 33 deg turn or more lift; REQ-511 command access unconfirmed | S | done (9300cd5): RISK-519 cause, REQ-510 and REQ-511 notes |
| S19 | R5 | interface for the robot and the TMA's sample position (sample axis, deck, holder rim z 497.5, loading corridor, swing envelope as keep-out); gas interface (rear H2 inlet, left-side KF25 outlet to the H2/O2 sensor) | S | done (9300cd5): IF-21 |
| S20 | R7 | requirement (mechanical block) and hazard row: at-line overload stop set by force at <= 150 % R.O. (1.47 N GSO-100, 14.7 N GSO-1K), not by datasheet travel | S | done (9300cd5): REQ-514, RISK-523, DEC-523 |
| S21 | R8 | requirement and risk: plug and jack <= 180 C at the tee; glass-filled nylon outgassing in the tee | S | done (9300cd5): REQ-515, RISK-524, IF-22 |
| S22 | R2 | IF-01: a 20 x 20 coupon's corners (28.3 across) fall outside the Ø21.3 element field (Ø18.3 on a 2000-style unit) | S | done (9300cd5): IF-01 note |
| S23 | R6 | REQ-906 / DEC-973: GD-6's printed listing is UL 2075 "Methane (NG) Only"; hydrogen listing needs Macurco's confirmation or another detector (decision for Rob, Sterling and EHS) | S | for Rob/Sterling: REQ-906 note and the Macurco draft (outreach/safety/), not sent |
| S24 | R1 | hazard register: MTI forbids flammable gas in the furnace and its FL25 flanges; the H2/C2H4 recipe's design-for-x review must cite these | S | done (9300cd5): RISK-311 |
| S25 | R14, R18 | control: -CM-2 switch is SPST NC, 1/4 A at 115 V (dry contact input); MFC DB9M pinout (S3 p. 60) for the MFC cable interface | S | done (9300cd5): IO-09, IO-25 notes, IO-43; IF-23 |
| S26 | all | `design/integrated/fidelity/geometry_sources.py`: rows for every reconstructed part | S | done (fc78acc): every library part classed, 210 distinct parts; `sources_pr40.csv` per part |
| S27 | all | `cad/library/MANUAL_DOWNLOADS.md`: what is cached now, what is reconstructed and at what confidence, Lesker's public viewer (`/inline3d/<pn>.iv3d`), LWD-47 drawing public, Agilent zip cached | S | done (fc78acc): status section, cached files, reconstructions with confidence, the public Lesker viewer, LWD-47 and the Agilent zip |
| S28 | R2, R5, R6, R3, R16 | outreach drafts (not sent): HeatWave five questions, NETZSCH five, Macurco listing, KLA isolator, MiR/Enabled payload envelope | S | done (9300cd5): HeatWave, NETZSCH, Macurco, KLA, Enabled Robotics drafts (not sent) |
| S29 | R6, R7, R16, R11 | decisions (proposed): GD-6 plate at measured 104.0; GSO rebuilt and datum moves; at-line overload stop by force; charger 179 x 622 x 345 from MiR's images; Lesker viewer meshes used as check references | S | done (9300cd5): DEC-910, 522, 523, 710, 984, 985 (proposed) |
| S30 | R17 | `cad/library/swagelok/_write_yaml.py` KASW025025 entry (old 34.0 stop): drop it so a rerun cannot overwrite the part.yaml | S | done (9300cd5) |
