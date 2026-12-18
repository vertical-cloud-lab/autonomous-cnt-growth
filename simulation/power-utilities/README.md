# Power, heat and utilities budget (simulation wave, run 5)

**Status (2026-12-11): simulation, not validated by measurement.** Every number below comes from the
scripts in [`model/`](model/) and the inventory in [`data/devices.csv`](data/devices.csv); the full
generated tables are in [`out/summary.md`](out/summary.md) and the deciding numbers in
[`out/output.json`](out/output.json). What BYU must provide is in [`facilities.md`](facilities.md);
proposed changes to files outside this folder are in [`HANDOFF.md`](HANDOFF.md).

## Questions and the decisions they feed

| Question | Decides | Traces to |
|---|---|---|
| What does every powered device draw over one run and over a campaign day (peak and mean)? | Branch circuits, breakers and receptacles; the lockable disconnect | REQ-932, IF-16 |
| Can the stage supply in the BOM drive the REQ-310 cycle, and how long does the cycle take? | Stage supply G84; the cool and purge-out flow | REQ-301, REQ-310, IF-12 |
| How much heat goes to the cooling water? | Chiller or building process water; flow-switch setting | IF-13, REQ-912 |
| How much heat goes to the room and to the exhaust, and what does conditioning 750 cfm of make-up air cost? | The make-up air and HVAC request to BYU Facilities; operating cost in the budget justification | REQ-931, REQ-930, overview section 8 questions 44 and 45 |
| What must stay powered through an outage, and for how long? | UPS SF12 and its 24 V bus | REQ-920, REQ-921, REQ-932 |

## Answer in brief

Values are nominal, with Monte Carlo P50 (P5 to P95) over 1000 Latin hypercube samples where given.

- **One REQ-310 run** (S8 steps: pump-and-backfill purge, 150 C/min ramp, 5 min reduce, 10 min growth,
  cool to 50 C) occupies the cell for **41.9 min**; Monte Carlo 41.9 (41.9 to 45.9) min, with
  **10.5 % of samples over REQ-310's 45 min**. The cool step is set by purging 6 cell volumes
  (IF-12's 2.92 L) at 1000 sccm Ar, 14.1 min, not by the stage cooling (13.5 min to 50 C). At
  2000 sccm (G26's full scale) the run takes 40.7 min and 4.7 % of samples exceed 45 min. With the
  safety calculation's 4.31 L the run takes 48.7 min at 1000 sccm and 40.7 min at 2000 sccm.
- **Energy:** 1.09 kWh per REQ-310 run (Monte Carlo 1.14, 1.00 to 1.29); 2.02 kWh for the baseline
  recipe as written (20 C/min, 15 min growth); 3.61 kWh with 60 min of REQ-312 infiltration at 900 C.
  A running campaign day (34 REQ-310 runs in 24 h) uses **28.8 kWh** (Monte Carlo 29.6, 26.2 to 33.3).
- **Power:** mean 1.20 kW (1.23, 1.09 to 1.39); peak 2.44 kW (2.47, 2.28 to 2.65); 3.02 kW with every
  device at its high value, the preheater at 1000 C and a 0.6 kW chiller.
- **Circuits:** eight 120 V 20 A circuits (seven dedicated) all stay under the 16 A continuous limit
  (NEC 210.19(A)(1) and 210.20(A)); the largest is the robot charger at 11.1 A. REQ-932's six
  dedicated circuits plus one for the chiller (or none if building process water is used) are enough.
- **Stage supply:** holding 750 C in growth gas takes 124 W DC at **12.9 A** (button 855 C); the
  150 C/min ramp peaks at 186 W (163 to 213 W). The BOM's Z20-10-U (10 A) stalls at 480 C on this
  recipe. A 20 V 20 A (400 W) supply was used for every other result.
- **Cooling water:** 51 W mean (41 to 60), 105 W peak (87 to 126); 127 W during infiltration at 900 C.
  At 1 L/min the water warms 1.8 K at the peak; the coil drops 26 to 41 kPa.
- **Room and exhaust:** 0.87 kW to the room on average (0.90, 0.74 to 1.06), 1.66 kW as a 15 min peak
  (1.30 to 1.89), 2.03 kW instantaneous; 334 W leaves with the enclosure exhaust (237 to 435 W). That
  is 1.9 W/ft2 mean and 3.7 W/ft2 peak over the 42 m2 safety layout, below the 5 to 25 W/ft2 ASHRAE
  range for labs (Frenze et al. 2005).
- **Make-up air for 750 cfm** at Provo's altitude dominates the facility cost: design heating
  13.4 kW (NOAA's 99.6 % temperature, -15.0 C), sensible cooling 8.0 kW (35.0 C outside to a 12.8 C
  supply), and **$1,650 to $3,000 a year** to condition and move it (ERA5 2015 to 2024 shifted to
  NOAA's annual mean; $1,720 to $3,120 unshifted; $1,900 to $3,250 with reheat control).
- **UPS:** two Power-Sonic PS-1270 in series on the DRC-100B hold the safety loads (24.5 W in the alarm
  state) for **3.6 h at end of life** with IEEE 485 factors; adding the supervisor Pi, SSD and switch
  (40.7 W) gives 1.9 h, and the PLC as well (54.7 W) 1.3 h. All beat REQ-932's 30 min. The stage cools
  below 60 C in 12 min with the heater off; the preheat furnace takes 4.9 h to reach 100 C.

![One REQ-310 run](figures/fig_run_fast.png)

| Figure | What it shows |
|---|---|
| [`fig_run_fast.png`](figures/fig_run_fast.png) | One REQ-310 run: power by load (stacked), stage temperature and where the heat goes |
| [`fig_run_infiltration.png`](figures/fig_run_infiltration.png) | Baseline recipe with 60 min of REQ-312 infiltration at 900 C |
| [`fig_day1_fast.png`](figures/fig_day1_fast.png) | Day 1 of a campaign from a cold start: power, heat split, robot battery |
| [`fig_energy_by_load.png`](figures/fig_energy_by_load.png) | kWh per day by load for the REQ-310 cycle and the recipe as written |
| [`fig_circuits.png`](figures/fig_circuits.png) | Peak current per circuit against the 16 A continuous limit |
| [`fig_monte_carlo.png`](figures/fig_monte_carlo.png) | Monte Carlo spread of cycle time, kWh per day, room heat and water heat |
| [`fig_hvac_monthly.png`](figures/fig_hvac_monthly.png) | Make-up air heating and cooling by month, with and without the instrument's heat |
| [`anim_run_fast.mp4`](figures/anim_run_fast.mp4) | 24 s animation of one REQ-310 run (power, stage temperature, heat split) |

## How it works

1. **Inventory** ([`model/inventory_scan.py`](model/inventory_scan.py) writes
   [`out/inventory_scan.md`](out/inventory_scan.md)). Scans `bom/bom.csv` and every subsystem BOM for powered lines
   and checks each one has a row in [`data/devices.csv`](data/devices.csv) (44 devices) or is marked as
   powered through another line. Each row carries the nameplate, idle and active power ranges, the
   source of each number (maker's datasheet or manual where one was read, otherwise an estimate marked
   as such), the supply it hangs on and its circuit. Nameplate notes are in [`data/nameplates/`](data/nameplates/).
   Options with quantity 0 are in [`data/options.csv`](data/options.csv) and are kept out of the totals.
2. **Stage heater** ([`model/stage_heater.py`](model/stage_heater.py)). The HeatWave 102746-01 button on
   its quartz carrier in 1 atm (88 kPa at Provo) of the recipe gases: radiation, gas conduction across
   the button-to-carrier gap (Cantera 3.2 mixture-averaged transport, Kirchhoff transform), convection
   to the flowing gas (Churchill and Whitaker correlations) and the carrier's overhang as a radiating
   annular fin. The lumped run model uses its steady loss tables with a heat capacity of 20 to 35 J/K
   and an ideal ramp controller limited by the supply's current and voltage.
   [`model/stage_heater_mc.py`](model/stage_heater_mc.py) samples its uncertain inputs (emissivities, gap,
   lead conduction) and gives the loss factor the run model's Monte Carlo uses.
3. **Preheat furnace** ([`model/furnace.py`](model/furnace.py)). The MTI OTF-1200X-S as a 1-D radial
   finite-volume model (tube, fiber insulation, shell) with temperature-dependent conductivity, end
   losses as a factor, heat-up, holding power and cool-down.
4. **Run and day model** ([`model/run_model.py`](model/run_model.py)). Steps every device through the
   recipe at 5 s: the cell steps of the baseline recipe (`control/recipes/baseline-grow-and-indent.yaml`)
   or the S8 fast cycle, and the post-run steps (weigh, transfer, indent, store), which overlap the next
   run's cell steps. 24 V loads go through their supply's efficiency and no-load draw; USB devices
   through the host computer. Branch currents use each supply's power factor. The MiR250 battery is
   charged by opportunity at half power (1.2 kW on 120 V). Every watt is booked to the room, the cooling
   water, the exhaust or stage heat storage, and the script checks that the books balance.
5. **Cooling water, UPS, make-up air and room** (also in `run_model.py`). Darcy-Weisbach through the G50
   coil with Run 10's water properties
   ([`simulation/validation-data/thermal/materials_water.csv`](../validation-data/thermal/materials_water.csv));
   VRLA constant-power runtime with IEEE 485 aging, temperature and design factors (via TSEWG TP-4);
   hourly make-up air loads from ERA5 for Provo 2015 to 2024 (Open-Meteo archive, [`model/fetch_weather.py`](model/fetch_weather.py)),
   at the station's pressure, for two supply-air strategies; an open-loop room response.

Sources for every number are in [`literature/sources.md`](literature/sources.md) (each tagged by whether
its full text was read) and the 287 queries in [`literature/search-log.csv`](literature/search-log.csv).
The Edison queries were written but not run: the key was refused at login (HTTP 403), recorded in
[`literature/edison/`](literature/edison/README.md).

## Checks

| Check | Result |
|---|---|
| Stage model against HeatWave's in-vacuum operating points (drawing 102746 rev A1, note 1) | largest deviation 3.0 % |
| Kirchhoff conduction against a finite-difference k(T) solution | 0.0001 % |
| Nonlinear fin against the Bessel-function fin (constant properties) | 3e-10 % |
| Furnace model against the constant-k analytic case | 1e-11 % |
| Furnace mesh (10 to 80 cells) and time step (20 to 1 s) | heat-up energy within 0.1 % |
| Run model time step (20, 10, 5, 2 s against 1 s; 5 s used) | at 5 s: cycle time 0.00 %, energy 0.01 %, stage peak power 1.5 % low |
| Stage loss table spacing: cool-down 750 to 50 C in 1000 sccm Ar, the model's table against a 5 C table | 13.6 and 13.6 min (converged). `stage_heater.py`'s own 18-point transient gives 12.7 min (recorded in `out/stage_heater_mc.json`; `run_model.py` does not use it) |
| Energy books: stage integrator, circuit sums, heat split | balance to 3e-15 relative |
| Monte Carlo surrogate (scaled loss tables) against recomputed tables, 8 samples | stage energy within 0.7 %, cycle time within 1.2 % |
| Monte Carlo sample size: P95 from 250 samples against 1000 | within 4 % for every deciding output (water peak 131 vs 126 W) |
| Ar to Ar/H2 at 1 atm, relative power (Hart 2006 thesis, Fig. 6-14 and 6-15, read off the plots) | model +18 %, Hart about +15 %: agrees within the plot reading |
| He/H2 against Ar (same source) | model +58 %, Hart about +25 %: **disagrees** (see below) |
| Independent estimate: nameplates x 0.25 to 0.5 diversity | 1.67 to 3.35 kW; model mean 1.20 kW (18 % of nameplate) |
| Independent estimate: top-down kWh per day by load | 17.2 to 43.1 kWh; model 28.8 kWh |
| Preheat furnace holding 750 C against Carbolite's holding ratios scaled to the MTI | model 189 W; Carbolite-based 162 to 324 W |
| Stage holding 750 C against HeatWave's vacuum figure x 1.5 to 2.0 for the gas | model 124 W; scaled vacuum figure 80 to 107 W (the model adds the carrier) |

The He/H2 disagreement: Hart's heated silicon platform also loses heat by conduction to its clamped
electrodes, his H2 fractions are not stated, and his numbers are read off a plot, so his percentages are
indicative. The model's He/H2 penalty rests on Cantera's transport properties and the button-to-carrier
gap (0.02 to 0.5 mm, the most uncertain input). It matters only if helium replaces argon as the carrier;
the budget uses Ar/H2/C2H4.

Validation by measurement (none yet): the Z+ supply reads back its own voltage and current, so the first
hot run of POC-302 checks the stage model directly; a logging plug-in power meter on the furnace at
750 C checks the holding power; the flow switch and two thermocouples on the coil check the water heat.
These are listed in [`HANDOFF.md`](HANDOFF.md) for the proof-of-concept plans.

## Uncertainty

The Monte Carlo varies each device's idle and active power across its range in `devices.csv`, every
24 V and USB supply's efficiency, and these model inputs (uniform unless stated):

| Input | Range | Basis |
|---|---|---|
| Stage loss factor | lognormal, sigma 0.09 (P5 to P95 0.86 to 1.16) | `stage_heater_mc.py`, 300 samples |
| Stage heat capacity | 20 to 35 J/K | button, carrier and clamp masses (agent-proposed) |
| Furnace holding power factor | 0.67 to 1.33 | Carbolite's holding ratios of 0.20 to 0.40 |
| Furnace controller and fan | 10 to 30 W | estimate |
| Stage supply efficiency; standby | 0.78 to 0.86; 12 to 25 W | Z+ datasheet (82 % for the 200 W model at 100 VAC); estimate |
| Share of stage power into the water | 0.75 to 0.95 | stage model's split, widened |
| Chiller base load; COP | 80 to 300 W; 1.0 to 2.5 | small air-cooled chillers (estimate; none in a BOM) |
| Share of enclosure heat leaving with its exhaust | 0.5 to 0.9 | estimate |
| Robot charger input; efficiency | 1.1 to 1.3 kW; 0.85 to 0.93 | MiR Charge 48V at half power on 120 V (estimate) |

Which inputs drive the spread ([`model/sensitivity.py`](model/sensitivity.py), Spearman rank correlation
over the same 1000 samples, [`out/sensitivity.md`](out/sensitivity.md)):

| Output | Inputs with \|rho\| of 0.1 or more |
|---|---|
| REQ-310 cell time | stage heat capacity +0.80; stage loss factor -0.39 |
| kWh per campaign day | chiller base load +0.73; furnace holding factor +0.44; robot draw +0.40; scroll pump +0.19; workstation +0.18 |
| Heat to the room, 15 min peak | robot draw +0.53; chiller base load +0.37; share of enclosure heat to the exhaust -0.33; charger efficiency -0.22 |
| Heat to the water, peak | stage loss factor +0.77; share of stage power to the water +0.60 |
| Stage supply peak | stage heat capacity +0.72; stage loss factor +0.68 |

The 105 samples over 45 min have, on average, a stage heat capacity 39 % of its range above the rest:
a heavier stage cools more slowly than the 14.1 min purge-out. Its 20 to 35 J/K is agent-proposed, so
weighing the carrier and clamp, or timing the cool-down in POC-302, settles most of the REQ-310 risk.
The energy total turns on the chiller, which is not chosen (4.4 kWh a day as modeled; 10.8 to 22.8 kWh
for the compressor and thermoelectric candidates in `options.csv`).

## Not modeled

- Inrush currents (scroll pump and chiller compressor starts, supply inrush). The breakers are
  inverse-time and every simulated steady peak leaves at least 8.9 A below the 20 A rating, but starting
  currents were not modeled; the scroll pump shares C2 with the stage supply.
- Thermostat and HVAC control: the room model is open loop, an upper bound on the temperature swing.
- Gas consumption and cylinder costs (run 3 has the gas chemistry), compressed air or nitrogen for
  pneumatic valves, and the heat released by burning or venting process gas.
- The robot's real charging curve (constant current, then constant voltage); the model charges at a
  constant 1.2 kW between 85 and 95 % state of charge.
- Days with fewer runs, weekends and standby nights; the make-up air runs 8,760 h a year regardless.
- Options with quantity 0 (hydrogen generator, commercial DMA and TMA, nanoindenter, Raman, chillers);
  their power is tabled in [`out/summary.md`](out/summary.md), section 10.

## Implications (details and exact edits in [`HANDOFF.md`](HANDOFF.md))

1. **G84, the stage supply, is too small.** Replace the Z20-10-U (10 A, 200 W) with a 20 V 20 A (400 W)
   supply of the same family, and ask HeatWave (draft only) whether the button takes 13 to 16 A in 1 atm
   gas; its drawing lists 9.5 A at 1200 C in vacuum (POC-302).
2. **REQ-310's 45 min is met only on average.** The purge-out sets the cool step; cool and purge at
   2000 sccm Ar, or settle IF-12's cell volume (2.92 L or 4.31 L), before the cycle time goes into the
   proposal.
3. **REQ-932:** seven dedicated 120 V 20 A circuits (add one for the chiller) plus a general-purpose
   outlet for the HEPA enclosure, or six if building process water cools the coil. 208/240 V is not needed;
   the robot charger at 120 V keeps the battery above 82 % state of charge.
4. **IF-13:** a chiller of at least 200 W at 20 C covers the 127 W peak with margin, or building process
   water at 0.5 to 1 L/min.
5. **UPS (SF12):** put the supervisor Pi, its SSD and the network switch on the UPS bus, so the outage is
   logged and the computer shuts down cleanly (1.9 h at end of life).
6. **REQ-931:** the 750 cfm exhaust is 100 % outside air; its make-up air (13.4 kW heating, 8.0 kW
   cooling, $1,650 to $3,000 a year) is the largest facility load the instrument creates, far above
   the instrument's own 1.2 kW.

## How to regenerate

From the repository root, in a Python 3.12 environment
(`PIP_TIMEOUT=600 PIP_RETRIES=2 pip install -r simulation/power-utilities/requirements.txt`):

```bash
python simulation/power-utilities/model/inventory_scan.py             # inventory check, out/inventory_scan.md (1 s)
python simulation/power-utilities/model/stage_heater.py --check --table   # stage checks and tables (1 s)
python simulation/power-utilities/model/stage_heater_mc.py --n 300    # stage loss factor spread (15 s)
python simulation/power-utilities/model/furnace.py --check --table    # furnace checks and tables (5 s)
python simulation/power-utilities/model/run_model.py                  # runs, days, circuits, water, UPS, HVAC, Monte Carlo (42 s)
python simulation/power-utilities/model/report.py                     # out/summary.md and out/output.json (1 s)
python simulation/power-utilities/model/sensitivity.py                # rank correlations, out/sensitivity.md (2 s)
python simulation/power-utilities/model/plots.py --anim               # figures and the animation (2 min)
python simulation/power-utilities/model/check_outputs.py              # the checks below; exit 1 on any failure
python simulation/power-utilities/model/fetch_weather.py              # only to refresh the weather file (network)
```

After regenerating, commit, then record the outputs (`MANIFEST.json` in `out/` and `figures/`, checked by
`check_all.py`):

```bash
python .claude/skills/provenance/scripts/manifest.py write simulation/power-utilities/out --cmd "<the out/ commands above>" \
    --packages numpy,scipy,cantera --sources simulation/power-utilities/model simulation/power-utilities/data \
    simulation/validation-data/thermal/materials_water.csv bom/bom.csv
python .claude/skills/provenance/scripts/manifest.py write simulation/power-utilities/figures \
    --cmd "python simulation/power-utilities/model/plots.py --anim" --packages numpy,matplotlib,imageio-ffmpeg \
    --sources simulation/power-utilities/model simulation/power-utilities/data
```

Ran on the GitHub runner (4 vCPU), 2026-12-11: Python 3.12.16, numpy 2.5.5, scipy 1.18.1, Cantera 3.2.0,
matplotlib 3.11.2, imageio-ffmpeg 0.8.2. `out/run_model.json` records the input hash, versions, commit
and run time; `run_model.py --skip-mc` skips the Monte Carlo. A full rerun at b812712 reproduced every
result in `out/run_model.json` and `out/stage_heater_mc.json` exactly, and the figures byte for byte.

## Checks that must pass

- `model/check_outputs.py`: 19 checks, all passing at this commit: the inventory scan has no
  unbudgeted, stale or mismatched rows; the known answers and the Hart 2006 Ar/H2 comparison in the
  "Checks" table are within their tolerances; every energy, circuit and heat book balances to 1e-9; the
  5 s step is within 2 % of 1 s; the Monte Carlo surrogate is within 2 % and its P95 values are stable
  to 5 %; every circuit stays under 16 A; the UPS meets 30 min.
- `manifest.py check` on `out/` and `figures/` (run by `check_all.py`): every output matches its hash
  and no source has changed since. Changing `bom/bom.csv` marks `out/` stale on purpose: rerun
  `inventory_scan.py` to see whether `data/devices.csv` still covers every powered line.

**Videos** (BYU Vertical Cloud Lab channel, unlisted; for the playlist "Autonomous CNT growth
instrument: design progression"): [nUaNSfll3oI](https://www.youtube.com/watch?v=nUaNSfll3oI), the run
animation as committed at 5210804 (cell volume 2.92 L). An earlier render at ef99dc9 (1.2 L cell,
superseded) is YDsBi3JEnCk.

## Files

| Path | What |
|---|---|
| [`facilities.md`](facilities.md) | what BYU must provide: circuits, receptacles, disconnect, water, exhaust and make-up air, room heat, UPS |
| [`HANDOFF.md`](HANDOFF.md) | proposed changes outside this folder (target file, exact change, reason) |
| [`data/devices.csv`](data/devices.csv), [`data/options.csv`](data/options.csv) | every powered device and option, with sources |
| [`data/nameplates/`](data/nameplates/) | nameplate notes per subsystem |
| [`data/provo_hourly_2015-2024.csv.gz`](data/provo_hourly_2015-2024.csv.gz) | hourly ERA5 temperature, humidity and pressure for Provo (Open-Meteo, CC BY 4.0; Hersbach et al. 2020, doi:10.1002/qj.3803) |
| [`model/`](model/) | the scripts above, plus `gasprops.py` (Cantera gas properties) and `check_outputs.py` (the checks) |
| [`out/`](out/) | JSON and CSV results, time series at 10 s (runs) and 30 s (day 1), the generated summary |
| [`figures/`](figures/) | figures and the animation (each labeled "Simulation, not measured") |
| [`literature/`](literature/) | sources, search log and the Edison attempt |
| [`requirements.txt`](requirements.txt) | pinned packages (Python 3.12) |
| [`worklog.md`](worklog.md) | this run's work-log entry (to merge into `simulation/worklog.md`) |
| [`figures/SOURCES.md`](figures/SOURCES.md), `out/MANIFEST.json`, `figures/MANIFEST.json` | what each figure shows, and the hashes, command, versions and commit behind the outputs |
