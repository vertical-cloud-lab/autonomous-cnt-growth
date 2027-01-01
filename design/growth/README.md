# Growth module: architecture, CAD and BOM

For [issue 19](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/19), task 3 of the
issue 9 kickoff. Drafted by Claude (agent) on 2026-12-09. **Status: concept, round 3 (integration pass, 2026-12-10).** Nothing here has
been accepted by Rob or Sterling: every science question is `proposed`, every limit marked
`agent-proposed` waits for a person, and no part has been quoted or ordered.

| Round | Date | What changed | Checks |
|---|---|---|---|
| 1 | 2026-12-09 | Parametric model from agent-proposed envelopes. Fixed in the round: cell stands overlapped the bottom flanges; robot fork tines hit a 50 mm heater, which led to a 1 in. button heater and an overhanging carrier | 12 of 12 pass |
| 2 | 2026-12-09 | Vendor dimensions read from Lesker, MTI, Alicat and Agilent pages: cross center-to-face 104.6 mm (not 76.2), 2.5 in. gate valve with a CF-to-ISO63 nipple (Lesker has no CF pneumatic gate valve), 130 mm KF40 tee, MTI furnace and 25 mm tube (the Mini-Mite is discontinued), IDP-3 pump; deck lengthened 70 mm | 12 of 12 pass ([report](cad/out/report.md)) |
| 3 | 2026-12-10 | Fidelity runs and their integration (PR 38): the cell, exhaust, gas panel, bench and controls built from library parts; at integration the MTI OTF-1200X-S reconstruction (tube axis 282.8 mm above its feet, 26 mm liner channel) and its 25 mm tube, and the HeatWave 102746-01 stage on the Accu-Glass 100800 flange with the CF joint drawn, replace the stand-ins. The deck comes down 40 mm to z = -300 (legs 710 mm; floor, shelf and cell height unchanged) and the furnace stands on a flat 12.7 mm platform with 4.5 mm shims (DEC-324, agent-proposed); the controls enclosure drops 20 mm (DEC-325); the gas panel plate reaches z = 280 and the interim extension is gone | 19 of 19 model checks; assembly replay 0 failures; 80 of 80 tube nuts take a standard wrench ([report](cad/out/report.md)) |

![Growth module overview](cad/img/overview.png)

## 1. Short answers

- **Reactor: a hybrid.** A hot-wall tube furnace preheats the gas only; its 1 in. quartz tube ends
  10 mm upstream of a substrate held on its own 1 in. radiative heater inside a water-cooled 4.5 in. CF
  six-way cross (the cold-wall cell). The two temperatures are separate set points, the cell has a side
  viewport and a top port for in-situ sensors and the indenter, and a gate valve lets a robot load it.
  A plain hot-wall tube (Robofurnace style) is the fallback if POC-301 fails.
- **Pressure: atmospheric by default,** in a vacuum-tight cell with a small dry scroll pump for
  pump-and-backfill purges and rate-of-rise leak checks. Low-pressure growth (10 to 800 Torr) is an
  option at $2k to $5k (capacitance gauge and throttle valve, qty 0 in the BOM) until a question needs it.
- **Gas handling:** five Alicat MC mass flow controllers (C2H4, H2, Ar, He, 1 % O2 in Ar), 316
  compression tubing, a normally closed shutoff and a check valve per line, and a run/vent valve so a
  composition step reaches the substrate in seconds (REQ-304). Cylinders, regulators, detection and
  the cabinet belong to the safety task (issue 25).
- **Water:** made in the preheater by burning the 1 % O2 mix with excess H2 (Robofurnace's method,
  Oliver et al. 2013) and measured by a low-dew-point hygrometer on the exhaust. No liquid, no drift
  with room temperature; a bubbler stays an option.
- **Catalyst: prepared off the instrument** in BYU's cleanroom, as now (e-beam Al2O3 then Fe), with
  thickness-gradient libraries possible there. *Changed 2026-12-31 (DEC-210): the cleanroom makes the Al2O3 and
  the instrument's sputter module adds each coupon's Fe ([`design/substrate/sputter-module/`](../substrate/sputter-module/README.md)).* **ALD fits as the barrier on stainless foil** (a
  conformal, dense Al2O3 over a rolled surface) if BYU has access; it does not belong inside the growth
  cell. POC-303 compares e-beam, sputtered and ALD barriers on foil. (Agent's reasoning; Rob saw the
  ALD work at AVS and can say which tool and recipe.)
- **Substrates:** Si coupons (20 x 20 mm), 316 foil 25 and 50 um (McMaster shim rolls), fused quartz,
  all on one 44 x 32 x 1.6 mm fused quartz carrier that the robot handles.
- **Sample transfer:** the robot's fork carries the carrier through a 2.5 in. pneumatic gate valve
  on the front arm and sets it on the heater; the model replays the path with 3.6 mm minimum clearance
  (limit 3 mm) and checks the gate clears the bore.
- **Commercial core or build:** build the cell, buy everything inside it. The furnace, MFCs, vacuum
  hardware, pump, heater and instruments are catalog parts; only the deck, stands, carrier and gas
  panel plate are made. No commercial CVD core checked offers separate preheat and substrate set
  points, a side view and top access at growth temperature, and a robot load port (section 3).
- **Cost:** $53.0k to $68.4k for 141 BOM lines with qty > 0 on 13 vendors ([`bom-summary.md`](bom-summary.md),
  2026-12-10, integration pass); the heater (HeatWave 102746-01) and its thermocouple, connectors and beads
  are placeholders until quoted, and the stage flange (Accu-Glass 100800) needs a quote for its three
  added holes.

## 2. Why this instrument (Rob's question)

The science questions this module proposes ([`requirements/questions.yaml`](../../requirements/questions.yaml),
all `proposed`, none accepted):

| Id | Question | What only this instrument gives |
|---|---|---|
| SQ-31 | How do gas preheat and substrate temperature separately set growth rate, density and termination for BYU's catalyst? | two independent set points, with the forest's height watched while either changes |
| SQ-32 | Can mid-run gas steps delay termination or write density gradients into one forest? | composition steps at the substrate within 5 s, triggered by the in-situ height signal |
| SQ-33 | How do forests on thin stainless foil bend, against forests on Si (Rob's foil idea, debrief [02:24])? | growth on foil watched in situ, then the same specimen moved by the robot to a bend test |
| SQ-34 | How do growth and carbon infiltration in one run set porosity and mechanics? | growth then infiltration without unloading, with height, mass and indentation between steps |
| SQ-35 | What water window gives the tallest, densest forests? | fails Rob's test alone (a commercial furnace with a hygrometer could answer it); kept as a capability |

Each traces to requirements REQ-301 to REQ-313 ([`requirements/requirements.yaml`](../../requirements/requirements.yaml)),
the BOM lines that serve them, and the tests that will verify them ([`requirements/trace.md`](../../requirements/trace.md),
0 errors).

## 3. What exists

| System | What it has | What it lacks for SQ-31 to SQ-34 |
|---|---|---|
| CVD Equipment EasyTube 3000EXT ([page](https://cvdequipment.com/?p=11930), price on request) | tube-furnace CVD for CNT and graphene, multi-gas, recipe control | not listed: preheat set separately from a cold-wall stage; in-situ height |
| MTI OTF-1200X-HVC3 ([page](https://mtixtl.com/products/tube-furnace-w-hi-vacuum-1e-4-torr-3-channel-gas-flow-station-for-cvd-otf-1200x-hvc3-series), price on request) | tube furnace, 3-channel digital MFC station, vacuum | not listed: in-situ growth signal; recipe changes driven by a measurement within a run |
| Moorfield nanoCVD-8G ([brochure](https://qdusa.com/siteDocs/productBrochures/Moorfield_Nanotechnology_nanoCVD-8G_Graphene_Brochure.pdf)) | cold-wall benchtop CVD, resistively heated foil stage | not listed: in-situ height, a side view, robot transfer to a bend fixture |
| Robofurnace (Oliver et al. 2013, [doi:10.1063/1.4826275](https://doi.org/10.1063/1.4826275), full text read) | automated hot-wall tube with a moving furnace, sample loading, dynamic recipes, 16 runs in 24 h | one temperature for gas and substrate; no in-situ height or mechanics |
| MIT cold-wall reactor (Giannetto et al. 2023, [doi:10.1021/acsnanoscienceau.2c00052](https://doi.org/10.1021/acsnanoscienceau.2c00052), full text read) | resistively heated substrate, laser height sensor | no robot loading or mechanical testing |

Commercial prices are on request; the vendor task (issue 26) collects bands. Robofurnace and the MIT
reactor are the closest precedent for the two halves of this design.

## 4. Concept

![Cutaway of the reaction cell](cad/img/cutaway.png)

### 4.1 Reactor options

| Option | Description | SQ-31 (separate temperatures) | SQ-32 (fast steps, in-situ) | Robot load | Cost and risk |
|---|---|---|---|---|---|
| A | Commercial hot-wall core (MTI or EasyTube) plus add-ons | no | slow steps (tube volume); side view through a hot tube only | hard (tube ends) | lowest hardware cost; fails Rob's test |
| B | Custom hot-wall tube, Robofurnace style | no | as A | through an end cap | low; the fallback |
| **C** | **Hybrid: hot-wall preheater feeding a cold-wall CF cell with its own heater** | **yes** | **yes (10 mm gap, run/vent valve, viewport and top port)** | **gate valve** | **medium; POC-301 and POC-302 gate it** |
| D | Commercial cold-wall core (Moorfield) plus add-ons | only with an added preheater | closed controls; no side view | no | quote-only; vendor software |
| E | Laser-heated micro-reactor (ARES style) | partly | yes | yes | spot too small for indentation and bending |

Chosen: **C** (DEC-301 in [`decisions.csv`](../../decisions/decisions.csv)), with B as the fallback if POC-301 fails.

### 4.2 Parts of the module

- **Preheater:** MTI OTF-1200X-S split furnace with the 1 in. option (1100 C continuous, 200 mm heated
  zone, 1.2 kW at 120 V) and a 25 x 20.5 mm fused quartz tube cut to 750 mm. Gas spends about 1.5 s at
  750 C at BYU's 1200 sccm and reaches the substrate about 2 s later (sizing S2).
- **Cell:** Lesker 4.5 in. CF six-way cross (C6-0450). Ports: -X tube inlet (CF to KF25 adapter and an
  O-ring tube coupling, kept 100 mm from the furnace body); +X exhaust (CF to KF40, KF40 tee with the
  gauge); +Y zero-length viewport (side camera); -Y gate valve; +Z reducer to 2.75 in. CF for the probe
  or a top-down sensor; -Z stage flange with the heater. A copper water coil on five arms keeps the walls
  cool (sizing S5: walls would otherwise rise several hundred kelvin).
- **Stage:** 1 in. radiative button heater (HeatWave 102746 class, rated 1200 C in O2) under a fused
  quartz carrier that overhangs it in X, so the fork tines pass beside the button. Sizing S5 puts the
  load at a few hundred watts at 900 C in 1 atm H2, most of it lost to the gas, so the heater's rating
  in H2 is POC-302's first question.
- **Exhaust and vacuum:** KF40 tee, pneumatic normally closed angle valve, bellows, Agilent IDP-3 dry
  scroll pump; a vent branch with a check valve to the building exhaust for atmospheric runs.
- **Bench:** 30 mm T-slot frame, 1/2 in. aluminum deck with a 150 mm hole under the stage for heater
  service, lower shelf for the pump and the controls box, gas panel at the back.

### 4.3 Interfaces to the other tasks

| Task | Interface | Fixed here | Theirs to set |
|---|---|---|---|
| In-situ characterization (issue 20) | +Y viewport (65 mm clear, Kodial, 92 mm from the heater), +Z 2.75 in. port, camera envelope checked for line of sight | ports, distances | sensor, window material (fused silica or sapphire for UV or IR), purge or shutter |
| Mechanical testing (issue 21) | +Z port above the forest; 8 mm probe envelope checked | port and reach | probe, load cell, whether indentation happens hot |
| Simulation (issue 22) | the 10 mm tube-to-carrier gap and cold walls | geometry in `cad/model.py` | flow and heat model of the outlet (does the cold wall quench the preheated gas?) |
| Robotics (issue 23) | 44 x 32 x 1.6 mm carrier, fork envelope, gate valve bore 63.5 mm, deck height | carrier and path | arm, gripper, fiducials, approach |
| Control and data (issue 24) | Alicat RS-232/Modbus, LabJack T7, gate position indicators, limit controllers | device list | supervisor, recipe format, logging |
| Safety (issue 25) | hazard list and hand-offs in [`dfx-review.md`](dfx-review.md) | design controls | gas cabinet, valves, detection, exhaust treatment, SOPs |
| Vendors (issue 26) | quote needs: heater (G11), hygrometer (G44), stage flange (G12), Moorfield and EasyTube price bands | BOM lines | requests (drafts only) |

## 5. Requirements and how they are met

| Requirement | Design | Verified by |
|---|---|---|
| REQ-301 substrate 550 to 950 C, +-5 C, 100 C/min | 1 in. button heater, limit controller | POC-302 |
| REQ-302 preheat off to 1000 C, 1 s or more at 1200 sccm | MTI furnace, 200 mm zone | sizing S2; POC-301 |
| REQ-303 MFC ranges, digital interface | Alicat MC, 1 to 2 SLPM and 100 sccm | inspection; calibration certificates |
| REQ-304 composition step 5 s or less at 600 sccm or more | run/vent valve, short line | POC-304 |
| REQ-305 water 5 to 2000 ppm, baseline below 10 ppm | O2 mix MFC, hygrometer | POC-304 |
| REQ-306 760 Torr default, purge to 10 ppm O2 in 3 min, rate of rise below 4 mTorr/min | CF cell, pump, gauge | sizing S4; POC-304 |
| REQ-307 substrates | Si, 316 foil, fused quartz on one carrier | POC-303 |
| REQ-308 side view and top approach | viewport, top port | model line-of-sight checks |
| REQ-309 robot loading, bore 60 mm or more, 3 mm clearance | 2.5 in. gate valve, carrier | model load-path checks (3.6 mm) |
| REQ-310 45 min or less per run | hot preheater, small cell, fast stage | sizing S8 (about 41 runs a day if the robot keeps up); the simulation wave's cross-check gives 51.8 to 71.4 min a run with run 1's cool-down (20 to 28 a day), so not met as designed (RISK-315, overview section 7a item 16) |
| REQ-311 reproduce BYU's forests (height +-25 %, G/D +-20 %) | whole module | POC-301 |
| REQ-312 carbon infiltration 800 to 900 C | heater range, C2H4 and Ar | POC-302 (heater), later test |
| REQ-313 normally closed valves, hardware over-temperature limits | G32, G39, G83, G85 | interlock test (issues 24, 25) |

## 6. Build or buy, and the order of work

**Build the cell from catalog parts.** The commercial cores fail at least one of SQ-31, SQ-32 and
robot loading, and their control software is the vendor's. M-26-16 asks for instruments with "open
interfaces, standardized data formats, and cross-vendor interoperability" (p. 6); a module built from
parts with documented serial and Modbus interfaces meets that by construction.

| Phase | Work | Spend | Go/no-go |
|---|---|---|---|
| 0, now to January 2027 | POC-301 and POC-303 in Rob's furnace | under $1.5k | POC-301 passes: keep the hybrid; fails: fallback B |
| 1, after award | gas panel, furnace, pump, gauges, hygrometer; POC-304 | about $25k to $32k | gas and purge numbers met |
| 2 | heater (after POC-302), cell, gate valve, frame, controls | about $11k to $18k | heater holds 950 C in H2 |
| 3 | robot, in-situ and mechanics integration (issues 20, 21, 23) | their BOMs | first robot-loaded growth |

Long-lead and quote-only items (heater, hygrometer) are on the critical path; BYU purchasing time adds
to their lead (DAL's record notes a purchase order above $3,500, to confirm with BYU purchasing).

## 7. CAD, checks and renders

- Model: [`cad/model.py`](cad/model.py) (CadQuery, every dimension in `Params` with its source:
  vendor page and date, or `agent-proposed`). Run
  `python design/growth/cad/model.py --out design/growth/cad/out`; it writes the STEP
  ([`cad/out/growth_module.step.gz`](cad/out/growth_module.step.gz), gzipped), STLs (not committed), the parts list and
  [`cad/out/report.md`](cad/out/report.md).
- Checks (all pass in round 2): interference over all 903 part pairs; robot load path at 41 positions;
  minimum transit clearance 3.6 mm; gate clears the bore; fork retracts with 3.3 mm; tube outlet 10 mm
  from the carrier; O-ring 100 mm from the furnace; viewport glass 92 mm and gate seal 223 mm from the
  heater; heater passes the cross bore with 8.1 mm; side camera and top probe have line of sight.
- Check limits and why (all agent-proposed until a person sets them):

  | Check | Limit | Why |
  |---|---|---|
  | fork and carrier to anything fixed, in transit | 3.0 mm | mobile-base placement error, to be replaced by issue 23's measured repeatability |
  | tube outlet to carrier | 5.0 mm | room for thermal growth of the tube and the carrier's placement error |
  | tube O-ring coupling to furnace body | 80 mm | keeps the FKM O-ring in the cool part of the tube (FKM is typically rated near 200 C) |
  | viewport glass to heater | 50 mm | limits radiant heating of the glass-to-metal seal |
  | gate seal to heater | 60 mm | the valve is bakeable only to 60 C (Lesker page), so it stays far from the heater and on the water-cooled arm |
  | heater to cross bore, radial | 3.0 mm | the stage slides up through the bottom port without touching |

- Renders: [`cad/render.py`](cad/render.py) writes the overview, cutaway and exploded view and the
  load-and-grow animation ([`cad/img/load-grow.mp4`](cad/img/load-grow.mp4); on YouTube, unlisted as a
  preliminary cut: [youtu.be/irP3TIo13ns](https://www.youtube.com/watch?v=irP3TIo13ns)). All are renders, not
  photos ([`cad/img/SOURCES.md`](cad/img/SOURCES.md)).

![Exploded view](cad/img/exploded.png)

## 8. BOM

[`bom.csv`](bom.csv), in the DAL LPBF columns (bom-and-sourcing skill), checked by `bom_check.py`:
0 errors, every CAD part covered. Summary in [`bom-summary.md`](bom-summary.md).

- **Measured vs assumed:** 30 lines carry a price read from the vendor's page on 2026-12-09 (Lesker,
  Alicat, MTI, DigiKey, Ideal Vacuum). 39 are estimates: McMaster blocks both the runner and the lab Pi's
  browser, so its four lines have part numbers and specs but no price, and a person should read them.
  The heater is a quote placeholder.
- **Found while sourcing:** the Lindberg/Blue M Mini-Mite (BYU's and Robofurnace's furnace) is
  discontinued; McMaster sells quartz tube only in 12 in. lengths; McMaster's 24 V solenoids do not list
  hydrogen or ethylene; Lesker's pneumatic gate valves have ISO or KF flanges, not CF; Vaisala's DMT152
  hygrometer is being discontinued.
- **Vendors:** Kurt J. Lesker 19 lines (all vacuum hardware), Alicat 5, McMaster 4, DigiKey 3, MTI 2,
  and one each from HeatWave, Ideal Vacuum and Vaisala, where nothing else sells the part.
- **For the vendor task (issue 26):** quotes needed for the heater with its flange (G11, G12), the
  hygrometer (G44, successor to the DMT152), and price bands for the Moorfield and EasyTube cores for
  the build-or-buy comparison.

## 9. Proof of concept, design for X, assembly

- [`poc/`](poc/README.md): POC-301 decoupled growth, POC-302 heater in H2, POC-303 foil barriers,
  POC-304 gas, water and purge. Pass criteria are agent-proposed; the long-lead lines wait for
  POC-301 and POC-302.
- [`dfx-review.md`](dfx-review.md): safety table with BYU levels and the hand-offs to issue 25,
  in-situ access, automation, manufacture, assembly, test, service and what was not checked.
- [`build/`](build/): draft assembly steps replayed against the model by `check_assembly.py`.

## 10. National priorities (M-26-16)

The FY2028 R&D priorities memo ([`reference/policy/`](../../reference/policy/README.md)) fits this module
in two places, quoted from page 6:

- "Agencies should build on the Genesis Mission by proposing investments in robotics, automated
  laboratories, modernization of user facilities to operate within closed-loop AI scientific
  workflows, and autonomous control of large-scale experiments in which AI systems generate
  hypotheses, conduct experiments, interpret results, and iterate in real time" (p. 6). The growth
  module is the part of the automated laboratory where the closed loop acts: a measured forest height
  can change the gas at the substrate within seconds (SQ-32, REQ-304), and a robot loads it.
- "... drive the redesign of these instruments with open interfaces, standardized data formats, and
  cross-vendor interoperability, making it easier for researchers to connect instruments and use the
  software tools best suited to their work" (p. 6). This supports building the cell from parts with
  documented interfaces over a closed commercial core (section 6). It does not by itself justify the
  custom hardware; SQ-31 to SQ-34 do.

## 11. Open questions for Rob

1. Do SQ-31 to SQ-34 say what you want this instrument to answer? Which would you drop or add?
2. What tolerance on forest height and G/D counts as "reproducing" your forests (REQ-311 uses +-25 %
   and +-20 %)?
3. Which BYU tools deposit your Al2O3 and Fe (e-beam, sputter), and is there ALD access, and which
   group's ALD work did you see at AVS?
4. Can POC-301 and POC-303 run in your furnace in December and January, and is there a second furnace
   or a two-zone furnace for POC-301 stage A?
5. Is carbon infiltration in the same run (SQ-34) in scope for the first build?
6. Do you use water or helium in your recipes now? Which foil alloy and thickness did you have in mind?
7. How many runs a day does the science need (sizing S8 allows about 41 if the robot keeps up; the simulation wave's cross-check gives 20 to 28 unless the robot picks the carrier hot)?
8. Coupon sizes: is 20 x 20 mm right, and does the carrier need to hold more than one?
9. Does low-pressure growth matter for any question? If not, the two option lines stay at qty 0.
10. For Sterling: when should `design/growth/bom.csv` merge into the instrument's `bom/bom.csv`, and
    is the G and X id range free there?

## 12. Files

| Path | What |
|---|---|
| [`analysis/sizing.py`](analysis/sizing.py), [`analysis/out/sizing.md`](analysis/out/sizing.md) | hand estimates S1 to S8 (gas, residence, water, purge, heat, foil, mass, throughput) |
| [`requirements/`](../../requirements/) | questions, requirements, risks, trace summary |
| [`cad/`](cad/) | model, renders, exports |
| [`bom.csv`](bom.csv), [`bom-summary.md`](bom-summary.md) | BOM and its check |
| [`poc/`](poc/README.md) | proof-of-concept plans |
| [`dfx-review.md`](dfx-review.md), [`decisions.csv`](../../decisions/decisions.csv) | review and decision log |
| [`build/`](build/) | assembly steps and their check |
| [`sources.md`](sources.md), [`worklog.md`](worklog.md), `cad/out`, `cad/img` and `build/img` `MANIFEST.json` | provenance: sources, work log, hashes and versions of generated files |
| [`edison/`](edison/README.md) | why no Edison job ran, and the prepared queries |
| [`check.py`](check.py) | runs every check on this folder |

## 13. How to regenerate

From a clean runner (CadQuery needs Python 3.12; see the cad-and-visualization skill):

```bash
pip install -r design/growth/cad/requirements.txt          # plus xvfb and gifsicle from apt
python design/growth/analysis/sizing.py --md design/growth/analysis/out/sizing.md
python design/growth/cad/model.py --out design/growth/cad/out && rm design/growth/cad/out/*.stl
(cd design/growth/cad && xvfb-run -a python render.py --out img --only all)
xvfb-run -a python design/growth/build/make_build_doc.py
python design/growth/check.py                               # every check below; exit 1 on a failure
```

**Checks that must pass:** `bom_check.py` (0 errors, every CAD part covered), `trace_check.py` (0 errors;
its 8 warnings are the safety hazard classes owned by issue 25), the 12 model checks, the assembly replay
(0 failures), and `manifest.py check` on `cad/out`, `cad/img` and `build/img`. The repo-wide
`check_all.py` also runs the model checks; it does not yet see this folder's BOM and steps, which is
why `check.py` exists.
