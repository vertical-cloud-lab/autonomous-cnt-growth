# Hand-offs from run 1 (thermal FEA of the reaction cell)

This run edited only `simulation/thermal-fea/`. Below are the changes it proposes elsewhere: target file, the exact
change, and why. Nothing here is decided. The numbers are simulation results (README, sections 1 and 5), not
measurements.

## 1. `docs/overview.md`, section 7a: three new conflicts

Append as items 8 to 10. Renumber if other runs add items first.

> 8. **The substrate runs far below the heater's thermocouple (REQ-301).** The thermal model of the cell
>    (`simulation/thermal-fea/`, run 1) puts the coupon center 171 K below the 102746's thermocouple at a 950 C
>    set point (779 C), 112 K at 750 C and 63 K at 550 C, with the 44 x 32 x 1.6 mm quartz carrier in 60/40 H2/Ar.
>    The forest footprint spans 21 K at 950 C, against REQ-301's 5 C. A 950 C substrate needs the heater at about
>    1190 C, 10 K under its 1200 C rating. Most of the drop is across the 1.35 mm gas gap of the button's recess: the floor is at 945 C, the
>    carrier's underside above it at 809 C. Two assumptions behind it are unmeasured: the
>    element fills only the recess radius, and the contacts are perfect. Options:
>    - a molybdenum carrier: the model gives 812 C and a 5 K spread, still 138 K low (no price yet);
>    - a carrier or insert that fills the recess so it touches the heated floor: the model gives 870 C with quartz
>      and 889 C with Mo (custom part, no price yet);
>    - a larger heater (a 2 in. button) for the 44 x 32 mm carrier (no price yet);
>    - accept the offset, run the heater hotter, and calibrate with a substrate-side measurement as REQ-301
>      already allows. There is no margin at a 950 C substrate.
>
>    POC-302 should measure the offset first, with thermocouples on the carrier center and edge. **Rob** (whether
>    950 C at the substrate is needed) **and Sterling** (hardware).
> 9. **The viewport against its maker's rules (REQ-308).** Lesker says no viewport should see direct thermal
>    radiation or ramp faster than 2 to 3 C/min. In the model, the VPZL-450's glass sees the stage and carrier,
>    reaches 90 C with 44 K across it at 950 C, and ramps at 8.0 C/min heating and 7.6 C/min cooling during a
>    REQ-301 run (100 C/min). That is within Accu-Glass's 10 C/min for the same 7056 glass. The glass's rim tension is
>    8.3 MPa at steady state and 9.3 MPa during the heat-up, against a generic long-term allowable of 4 to 6 MPa
>    (run 1 README, section 6). At a 1200 C set point (a 955 C substrate; a 950 C substrate needs about 1190 C) it is 13.3 MPa. Letting the glass's clear band (0.35 to 2.1 um) pass instead of heating it lowers
>    the steady value only to 7.6 MPa (6.6 MPa if the band reached 2.8 um). The glass is heated by the stage's
>    long-wave radiation, which no glass thickness passes. Options:
>    - a shutter in front of the glass, opened only to image: it cuts the glass's heat load, but REQ-308 asks for the
>      side view during growth, when the stage is hottest, and it needs a motion feedthrough or a solenoid;
>    - **a loose fused-silica disc in front of the glass (modeled):** clear in the visible, so the side view stays.
>      With the disc's own clear band (to about 3.5 um) passing to the glass, it halves the glass's peak to 3.9 MPa
>      (4.4 MPa if the disc is clear to 4 um): the allowable's low edge, with no margin, so on its own it does not
>      clear the glass; at a 1200 C set point it scales to 6 to 7 MPa. A disc that stopped all the light would give
>      2.5 MPa, but would then carry that heat itself;
>    - **a sapphire viewport (modeled in the same mount):** the window runs at 54 C with a 4.1 K max-min (treated as
>      gray), and its rim hoop is 1.0 to 6.2 MPa (peak 8 MPa at most), under 3 % of its 300 MPa strength
>      (about 5 % at a 1200 C set point). It heats at most
>      1.9 C/min during the 100 C/min ramp, inside the 2 to 3 C/min rule, and 3.0 C/min on the ramp to a 1200 C
>      set point, the rule's top (gray, so on the high side; slow the ramp's last stretch if that matters). It transmits 0.17 to 5.5 um. Sapphire CF
>      viewports are catalog items (Accu-Glass, 350 C bake); the 4.5 in. size and price are not checked. This
>      fixes the stress and the ramp without moving parts. Search results list sapphire viewports on 4.50 in. CF
>      with 1.44 to 2.00 in. view or lens diameters: Accu-Glass (1.44 and 1.94 in.), MDC 9712003 and 9712004, and MPF
>      A8007-4-CF. Those pages were not opened (the MDC pages returned 404), so none of these is verified or priced.
>      Their windows are smaller than the modeled 2.5 in. disc and may be thinner, which move the stress in opposite
>      directions; the margin (under 5 % of strength) leaves room, but check the chosen part's size;
>    - accept it with a rim thermocouple and slower ramps near the end of the heat-up: not advised, the margin is
>      negative.
>
>    **Sterling.**
> 10. **The PEEK stage connector near its glass transition.** The Accu-Glass 100970 (PEEK, rated 250 C) reaches
>    110 C at a 950 C set point, 129 C with no coil or in Ar, and 144 C with the heater at 1200 C (a 950 C
>    substrate). PEEK's glass transition starts at 143 C. The stage arm is the only arm without a coil turn.
>    Options:
>    - **coil turns on the stage arm (modeled):** two turns at 40 and 48 mm, as on the other arms, give 85 C at 950 C
>      and 111 C with the heater at 1200 C. Two more at 72 and 80 mm give 71 and 93 C. They add 12 to 24 W to
>      the coil, and change little else: the substrate and heater power move under 1 %, and the glass is 1 K cooler. That is the cheapest
>      fix: about 0.5 m more of the same tube (G50), if nothing else needs the outside of that arm;
>    - a radiation shield between the stage plate and the connector;
>    - a ceramic-bodied connector.
>
>    **Sterling.**

## 2. `docs/interfaces.md`, IF-13 (cooling water)

Add to IF-13's numbers:

> Heat to the coil (run 1, simulation): 28 W at 550 C, 46 W at 750 C and 68 W at 950 C with the copper tube
> wound bare. That is 82 W if bonded with epoxy or solder, 94 W with sooted walls and 105 W with the heater at
> 1200 C. Turns on the stage arm (for the PEEK connector) add 12 to 24 W, to 129 W at most. At 1 L/min of 20 C water
> the rise is 1.9 K or less. A supply rated 150 W at 1 L/min covers every case.
> Without the coil the cell still keeps every seal inside its rating; the coil lowers the PEEK connector by 20 K
> and the glass by 17 K.

## 3. `requirements/requirements.yaml`

- **REQ-301:** add a note to its rationale or verification. "Run 1's thermal model puts the substrate 63 to 171 K
  below the heater's thermocouple at 550 to 950 C with the quartz carrier. Calibration needs a substrate-side
  measurement (a thermocouple on a dummy carrier or a pyrometer), and a 950 C substrate needs the heater at about
  1190 C. Footprint spread 21 K at 950 C (quartz) or 5 K (Mo carrier)."
- **REQ-310:** add "Cool-down in Ar with the heater off: substrate below 200 C at 10 min, 150 C at 15 min and
  100 C at 24 min (run 1). The unload temperature the robot and carrier allow sets this part of the 45 min
  budget; it is not yet a number." Also add a question for section 7 of the overview: what temperature may the
  gripper pick the carrier at?
- **REQ-308:** link run 1's viewport results (README, sections 6 and 7).

## 4. `requirements/risks.csv`

Add three rows, each with the next free id in the growth block:

- **Substrate offset.** The substrate cannot reach 950 C with the 1 in. button and the quartz carrier, or reaches
  it only at the heater's rating. Likelihood: likely (simulation; unmeasured). Mitigation: POC-302 offset
  measurement; Mo or recess-filling carrier; larger heater.
- **Viewport thermal shock.** Glass ramps at 8 C/min against Lesker's 2 to 3 C/min, and sees the heater.
  Mitigation: sapphire window (modeled: passes); a fused-silica shield disc (modeled: halves the stress, to the
  allowable's low edge); rim thermocouple.
- **PEEK connector softening** at heater set points above about 1100 C (144 C at 1200 C against Tg 143 C).
  Mitigation: cool the stage arm, shield the connector, or use a ceramic connector.

## 5. `design/growth/README.md` and the growth BOM

- Add a "Thermal model (run 1)" paragraph linking `simulation/thermal-fea/README.md`. Cover:
  - heater power 50, 82 and 124 W at 550, 750 and 950 C, peaking at 144 W during the 100 C/min ramp, and about
    190 W for a 950 C substrate;
  - the substrate offset (item 1, number 8);
  - seal and window temperatures against ratings (README, section 7).
- **G11 (HeatWave 102746):** note "about 10 K of margin at a 950 C substrate (run 1)". Ask HeatWave's maximum
  continuous power for the 101/102746 driver; the outreach draft is Sterling's call, nothing sent.
- **G50 (coil):** a bare wound tube is enough: bonding raises its capture by 14 W and lowers the glass by 4 K.
  Two turns on the stage arm (about 0.5 m more tube) keep the PEEK connector at 111 C or less (item 1, number 10).

## 6. Other runs in the wave

- **Run 2 (CFD):** wall and stage temperatures for its boundary conditions are in `out/cell/coarse/*.json`:
  per-part max, min and mean, glass, seals and substrate. Full fields can be rebuilt (`_T.npz`, README section 10).
  The substrate is 779 C at a 950 C set point. The glass's vacuum face is 90 C (for window-purge studies).
- **Run 5 (power and utilities):**
  - heater 50 to 194 W steady (124 W at 950 C), with a 144 W peak during the ramp;
  - coil water 28 to 105 W (129 W with four turns on the stage arm);
  - heat to the room from the cell's outside 21 to 88 W (convection plus radiation), 122 W with no coil.
- **Run 7 (infiltration):** at a 900 C set point in Ar/C2H4 the substrate is 742 C (742 to 755 C over the
  footprint). The heater must run about 150 K hotter than the CVI temperature asked for.
- **Run 9 (growth models):** with the forest's conductivity at 0.5 W/m K, a 1 mm forest's top runs 95 K below its
  base at 950 C. The base temperature is what the substrate numbers give.
- **Run 10 (validation data):** a measured substrate-versus-heater offset for a button heater with a carrier, if
  one exists, would test the largest number here.

## 7. `.claude/skills/simulation/SKILL.md`, section 3C (pitfalls)

Add four bullets:

> - CalculiX's cavity view factors can fall well short of 1 in concave cavities: 11 % on average on the growth
>   cell, so 26 % of the heat went to the sink. Check closure with `simulation/thermal-fea/cell/vf_diag.py`.
>   Ray-traced, reciprocal and closed view factors written as a `.vwf` (`simulation/thermal-fea/fea/viewfactors.py`,
>   validated in V6) fix it. CalculiX's own scaling to 1 (a negative sink temperature) is close but breaks
>   reciprocity.
> - Name a mesh include file by the mesh's hash. Run 1 reused a stale `mesh_coarse.inp` after the mesh changed, and
>   the loads landed on the wrong elements without any error.
> - A gray cavity model makes a window absorb at every wavelength. For Kodial at a 950 C set point that overstates
>   the glass's max-min by 8 % (21 % at most), because the hot parts emit little in its clear band. For a sapphire
>   window it matters more (clear to 5.5 um). `simulation/thermal-fea/cell/glass_sw.py` corrects it with a band
>   radiosity on the converged field. A gray shield in front of a window errs the other way: it stops light a real
>   one passes. A fused-silica disc modeled gray gave the Kodial glass 2.5 MPa; with its clear band passing
>   (`cell/shield_band.py`), 3.9 to 4.4 MPa.
> - A switch that changes the mesh but not the case name (run 1's `--heat-shield`, `--fill-recess`) can overwrite
>   another case's results, and a flux file made on one mesh lands on the wrong elements of another. Run 1's
>   `cell/run.py` refuses both.

## 8. `simulation/worklog.md`

Add a line: "2026-12-11, run 1 (thermal FEA): steady cases at 550 to 950 C with variants, mesh and time-step
studies, heat-up and cool-down transients, viewport stress, V1 to V6 validations; ray-traced view factors replace
CalculiX's. Design variants: Mo carrier, filled recess, coil turns on the stage arm, the glass's clear band, a
sapphire window and a fused-silica heat-shield disc. Results: `simulation/thermal-fea/README.md`."

## 9. `.claude/skills/provenance/scripts/manifest.py`

`manifest.py write` hashes every file in a folder, including gitignored ones. Run 1's `out/` holds 6.8 GB of
gitignored fields (`.frd`, `.vwf`, `_T.npz`) next to its committed results. A MANIFEST.json there would list files a
fresh clone does not have, and `check_all.py` would fail for everyone. So run 1 wrote none: each case's JSON records
its inputs, mesh hash, view-factor file and run time, and README section 10 records the versions.

Proposal: have `files()` skip what `git check-ignore` reports (or list `git ls-files` plus untracked files that are
not ignored). Then mixed folders can carry a manifest.
