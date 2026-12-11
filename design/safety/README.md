# Safety: hazard analysis, interlocks and safety hardware

Status (2026-12-09, round 3): **agent-proposed, not reviewed.**

- No person has reviewed any of this yet. BYU Environmental Health and Safety (EHS), the Fire
  Marshal and the Laser Safety Officer (LSO) decide which codes apply and set the trip points.
  Rob and Sterling set the remaining numbers.
- Every level II hazard needs a stronger assessment and a person's review before anything is built
  or any gas is turned on (BYU risk matrix v2).
- The outreach draft asking EHS for a pre-review is [`outreach/byu-ehs-safety-prereview.txt`](../../outreach/byu-ehs-safety-prereview.txt),
  ready for Sterling to send.

## Short answer

1. **Growth runs at 750 to 775 °C, above the autoignition temperatures of both hydrogen (500 °C) and
   ethylene (450 °C).** A leak into the hot zone is a fire, not a cloud waiting for a spark. Air
   leaking into a hot tube that holds either gas is the same hazard. So the design keeps flammable
   gas and air apart (purge, check valve, pressure-decay test). It also makes sure any leak meets
   enough exhaust that it can never reach 25 % of the lower flammable limit (LFL).
2. **Keep the flammable inventory under 200 cu ft.** Option B (small cylinders, 168 cu ft) or
   option C (a hydrogen generator plus a small ethylene cylinder, 108 cu ft) needs no operational
   permit under the Utah-adopted IFC 2024 (105.5.9). Two full-size cylinders (option A, 694 cu ft)
   would need one. All three options sit well under the 1,000 cu ft base maximum allowable quantity
   (MAQ). At 10 runs a day of the highest 2009 BYU flows:
   - a small hydrogen cylinder lasts about 15 days;
   - a size 300 hydrogen cylinder lasts about 65 days;
   - a size 300 ethylene cylinder lasts about two years.
3. **Exhausted gas cabinet, at least 300 cfm, with 0.004 in. (hydrogen) and 0.006 in. (ethylene)
   restrictive flow orifices in the cylinder valves.** A full release through either orifice stays
   at 14.3 % and 11.3 % of LFL in the cabinet exhaust. Round 1 used 0.006 in. for hydrogen, gave
   31.9 % and failed the margin, so round 2 changed it.
4. **A hardwired safety controller trips everything** (flammable valves closed in 1 s or less,
   heater off, inert purge on, laser shutter closed, robot stopped, alarm). It trips on:
   - gas at 25 % LFL;
   - loss of exhaust;
   - over-temperature;
   - low supply or purge pressure;
   - an enclosure door opened while flammable gas flows;
   - loss of cooling;
   - an O2 alarm;
   - E-stop.

   Software can only drop permits. It can never reset a trip, and a person resets it at the
   instrument ([`interlocks.md`](interlocks.md)).
5. **The safety hardware costs $29,742 to $44,553** (36 BOM lines with qty > 0, 14 named vendors, at the
   integration pass of 2026-12-10; [`bom.csv`](bom.csv), [`out/bom-summary.md`](out/bom-summary.md)).
   The gas cabinet is now a list price ($7,014, the Matheson 1179F); most of the range is the HEPA
   enclosure ($2,793 to $11,021), the field evaluation and the qualified-person review (estimates). The
   building work is BYU's: about 750 cfm of exhaust, six 120 V 20 A circuits, and the room. MRI does
   not fund it
   ([`facility/requirements.md`](../../facility/requirements.md)).
6. **Six proof-of-concept tests, none with flammable gas**, check the parts the design rests on
   ([`poc-plan.md`](poc-plan.md)):
   - detector response to ethylene on the hydrogen setting;
   - interlock timing;
   - purge to 1 % O2;
   - pressure-decay sensitivity;
   - enclosure capture;
   - nanotube exposure.

![Render, not a photo: concept layout of the lab with the gas cabinet, exhaust, detectors, enclosure, HEPA station and robot path](out/cad/safety_layout_still.png)

*Render, not a photo. Concept layout with agent-proposed sizes, made by [`cad/model.py`](cad/model.py); all eight layout checks pass ([`out/cad/checks.md`](out/cad/checks.md)).*

## Why the safety system belongs to Rob's question

Rob asked what this instrument can answer that a commercial CVD system cannot. The answers the other
tasks are building on all need things a furnace bought as an attended tool is not set up for:
- a robot opens the reactor and moves samples between growth, in-situ measurement and mechanical
  testing;
- an AI planner picks the next recipe from the last result;
- campaigns run long enough to need nights and weekends.

Each of these adds a hazard path, and each has a control here:

| Capability the science needs | New hazard path | Control (requirement) |
|---|---|---|
| Robot loads and unloads the hot zone | arm near a hot tube, gas lines and people | permissive from the safety controller, risk assessment, safety-rated limits (REQ-916); RISK-917, RISK-919 |
| Closed-loop recipes from an AI planner or a remote user | a recipe outside safe limits | operating envelope checked before every step, in software (control task) and in hardware (limit relay, fixed orifices, MFC full scale); RISK-921 |
| Unattended campaigns | a fault nobody sees | hardwired trips, 24 h self-test, alarms to an on-call person within 5 min (REQ-920); RISK-920 |
| In-situ optics (height, Raman) | lasers up to Class 3B | Class 1 enclosure with shutter interlock, LSO registration (REQ-915) |

Without these controls, BYU will likely allow the instrument to run only attended, one sample at a
time. That is what a commercial system already offers.

## Top hazards (BYU risk matrix v2, before → after controls)

From [`risks.csv`](../../requirements/risks.csv): 23 safety rows and 6 project rows, all `open`. The rows below are the
level II hazards. No hazard is rated level III before controls, and every residual level is I. The
residual levels are agent-proposed; EHS reviews them.

| Risk | Hazard | Before | After | Main controls |
|---|---|---|---|---|
| RISK-901 | Flammable leak into the room from a cylinder, regulator or line | 1-3 deaths, B: **II** | serious, A: I | inventory limit, exhausted cabinet, orifices, NC valves at source and point of use, detectors, sprinklers |
| RISK-907 | Inert gas lowers room O2 | 1-3 deaths, A: **II** | slight, A: I | O2 monitor (whole argon cylinder leaves 19.38 % in the closed room), ventilation, cylinders restrained |
| RISK-902 | Line break inside the enclosure near the hot zone | serious, C: **II** | serious, A: I | enclosure exhaust 150 cfm, metal tubing, pressure-decay test, door interlock |
| RISK-903 | Air into the hot reactor holding flammable gas | serious, C: **II** | serious, A: I | purge to 1 % O2, check valve on the exhaust, O2 reading before flammable flow |
| RISK-908 | Airborne nanotubes during unloading, cutting and cleaning | serious, C: **II** | serious, A: I | HEPA enclosure, robot unloading, EHS air sampling against the NIOSH REL |
| RISK-911 | Burns from the furnace and hot samples | moderate, D: **II** | moderate, B: I | guards, 60 °C touch limit, hand-off temperature |
| RISK-913 | Runaway heating | serious, B: **II** | moderate, A: I | independent limit relay with its own thermocouple, two contactors |
| RISK-905 | Cylinder falls or valve shears | serious, B: **II** | serious, A: I | cabinet, restraints, caps |
| RISK-914 | Shock or arc flash from heater wiring | serious, B: **II** | serious, A: I | NFPA 79 / UL 508A panel, lockable disconnect, field evaluation |
| RISK-915 | Class 3B laser eye injury | serious, C: **II** | serious, A: I | Class 1 enclosure, interlocked shutter, LSO |
| RISK-917 | Arm strikes a person | serious, C: **II** | moderate, A: I | risk assessment, speed and force limits, zones |
| RISK-919 | Robot hits gas lines or the tube | serious, B: **II** | serious, A: I | safety-rated zones, guarded lines, permissive |
| RISK-920 | Unnoticed fault in an unattended run | serious, B: **II** | serious, A: I | hardwired trips, self-test, paging |
| RISK-921 | Unsafe recipe from the planner, a bug or a remote user | serious, C: **II** | serious, A: I | envelope check, hardware limits |

Project risks with severity 4 (RISK-951 to RISK-954):
- EHS review timing;
- building work the MRI cannot fund;
- unattended flammable runs not allowed;
- detector drift or ethylene cross-sensitivity.

Each has a control in `risks.csv`. The first three are questions for Rob and BYU now, not after the
award.

## Codes and what they ask of this instrument

EHS decides which editions apply. The clauses were read in the public copies listed in
[`sources.md`](sources.md).

| Code | Clause | What it means here |
|---|---|---|
| IFC 2024 (Utah) | 105.5.9 | Operational permit above 200 cu ft of flammable gas: options B and C stay under it |
| | Table 5003.1.1(1), notes d and e | Flammable gas MAQ of 1,000 cu ft per control area, doubled with sprinklers and doubled again in gas cabinets |
| | 5003.8.6.1 to 5003.8.6.3 | Gas cabinet: 12-gauge steel, self-closing doors and windows, negative pressure, at most 3 cylinders |
| | 5003.8.5.3 | Exhausted enclosures with flammables need fire extinguishing (cabinet sprinkler head) |
| | 5803.1.3 to 5803.1.3.2 | Fail-safe automatic shutoff at the source and at the point of use |
| NFPA 55 | via IFC 5801.1 | Compressed gas storage and use |
| NFPA 45 (2024) | 10.1.2 | Only cylinders in use stay in the lab |
| | 10.1.5 | Cylinders secured |
| | 10.2.3 | Manual shutoff within 6 ft of the point of use |
| | 7.3.1, 7.4.1 | Lab exhaust is not recirculated |
| | 3.3.61, 11.2.1.6 | Unattended operation needs regular surveillance |
| | 11.3.3.4 | Independent high-temperature alarm and shutdown, manual reset |
| | 11.3.3.6 | Interlock on cooling loss |
| | 11.3.3.8 | The furnace meets NFPA 86, is listed, or is approved by a qualified person |
| NFPA 86 | — | Furnaces with special atmospheres; see the NFPA 45 11.3.3.8 entry above |
| NFPA 70, NFPA 79, UL 508A; OSHA 1910.399 | — | The custom panel is "approved", which in practice means listed or field evaluated (XS1) |
| ANSI Z136.1 | — | Class 3B and 4 lasers in a controlled area, with BYU's LSO; FDA label on every laser |
| ISO 10218-1/-2 (2025), ANSI/A3 R15.08, ISO/TS 15066 | — | Robot and mobile-robot risk assessment, safety-rated limits |
| ISO 13850 | — | E-stop function |
| NIOSH CIB 65 | — | Recommended exposure limit of 1 µg/m3 respirable elemental carbon, 8 h TWA, for carbon nanotubes |
| OSHA 1910.134 | — | Oxygen-deficient atmosphere is below 19.5 % |

## BYU's review steps, in order

From the Fulton College *Laboratory & Shop Safety Plan* (March 26, 2024; copy in byu-vcl, see
[`sources.md`](sources.md)) and the Risk Management and Safety site. People are named by role only.

1. **Job hazard analysis (JHA)** by a review team: someone who does the work, a safety professional,
   a subject-matter expert, and someone who can commit funds (plan, p. 5). `risks.csv` is the draft
   for that team. JHAs are reviewed at least every other year (p. 7).
2. **Risk level** on the college's matrix. Level II and III hazards get a what-if analysis, HAZOP or
   fault tree and a person's review. The what-if is the next step after this draft. The cause and
   effect matrix in [`interlocks.md`](interlocks.md) is its starting point.
3. **Written SOP** with an emergency section, reviewed every other year (pp. 7 to 8). It covers
   start-up, purge, leak test, growth, unloading, cleaning, alarms and emergency shutdown. The
   assembly-instructions and instrument-control skills produce its parts.
4. **Fire Marshal (Risk Management and Safety):**
   - control area and MAQ;
   - whether a permit is needed (option A only);
   - gas cabinet and sprinklers;
   - hydrogen generator, if option C.
5. **Laser Safety Officer:** registration of any Class 3B laser before first light, and whether the
   Class 1 enclosure removes the need for a controlled area (plan, p. 12).
6. **Industrial hygiene (exposure controls):** air sampling during unloading and cleaning (POC-906).
7. **Electrical safety:** whether BYU accepts its own inspection of the custom panel or wants a field
   evaluation by a testing laboratory (plan, p. 11, on "Approved" and "Accepted" per OSHA 1910.399).
8. **Pressure vessels:** a 47 mm quartz tube is under the State of Utah's 6 in. inspection threshold.
   A cold-wall chamber of 6 in. inside diameter or more, which the growth task may choose, is not.
   The plan lists vacuum chambers among its examples (pp. 13 to 14), so ask before choosing one.
9. **Physical Facilities:** exhaust, circuits, sprinkler head in the cabinet, signage, card access
   ([`facility/requirements.md`](../../facility/requirements.md)).

## The design, by hazard

### Flammable gas (hydrogen, ethylene)

- **Inventory.** The options are computed in [`safety_calcs.py`](safety_calcs.py) and the numbers
  are in [`out/safety_calcs.md`](out/safety_calcs.md). REQ-901 targets 200 cu ft or less. The choice
  between B and C is for Rob and EHS:
  - B: small hydrogen cylinders, changed about every two weeks at 10 runs a day;
  - C: a hydrogen generator, $15,000 to $28,000 (SF27, an option, not in the total).
- **Cabinet and orifices.**
  - One exhausted cabinet of at least 300 cfm for both flammable cylinders (REQ-902).
  - Restrictive flow orifices of 0.004 in. (hydrogen, 48.8 slpm worst-case release) and 0.006 in.
    (ethylene, 25.9 slpm). The same releases into a 126 m3 room at 6 air changes an hour, without a
    cabinet, would reach 9.7 % and 7.6 % of LFL.
  - Unventilated, a whole size 300 hydrogen cylinder in that room would reach 147 % of LFL, and a
    size 300 ethylene cylinder 361 %. A small hydrogen cylinder would reach 34 %.
  - Excess-flow valves do not suit flows this small. The orifice and the MFC full scales (hydrogen
    1 slpm, ethylene 0.5 slpm) are the flow limits.
- **Valves.**
  - Normally closed, spring-return valves at the source and at the point of use, closing within 1 s
    on any trip, on power loss, and without the computer (REQ-903, IFC 5803.1.3).
  - Two safety contactors in series feed them (SF10).
- **Detection.**
  - Three catalytic detectors set to hydrogen: in the cabinet exhaust, at the enclosure's high point,
    and near the ceiling. Hydrogen rises; ethylene is close to air's density.
  - Warn at 10 % LFL, trip at 25 % LFL; bump test monthly, replace at 5 years (REQ-906).
  - The ethylene response on the hydrogen setting is unknown, so POC-901 measures it before the trip
    point is fixed.
- **Small leaks.** At 150 cfm, an exhaust-stream detector sees only hydrogen leaks above about
  17 slpm (warn) and 42.5 slpm (trip). Leaks smaller than that are caught before every run, not by
  the detectors: an automated pressure-decay test with inert gas must lose no more than 1 % in 15 min
  (REQ-907), which is about 1 sccm for a 0.5 L manifold at 30 psig (POC-904).
- **Process exhaust.** If both MFCs fail fully open, the flammable flow in the 150 cfm enclosure
  exhaust reaches only 2.0 % of LFL. At least 12.3 cfm is needed to stay under 25 %. A check valve or
  bubbler stops backflow into the tube (REQ-908).
- **Purge.**
  - At least 5 reactor volumes, and an O2 reading of 1 % or less at the reactor exhaust before any
    flammable valve is enabled (REQ-905).
  - The calculation gives 4.56 volume changes (with a 1.5 mixing factor), or 19.7 min at 1 slpm, for
    4.31 L, which covers the growth module's 2.95 L with its lines (DEC-983, IF-12). POC-903 measures it.

### Inert gas and oxygen

A whole size 300 argon cylinder released into a closed 126 m3 room leaves 19.38 % O2. That is below
OSHA's 19.5 %. Helium leaves 19.58 %. Hence the room O2 monitor (SF16, REQ-922) and its row in
the interlock matrix. On an O2 alarm, the purge also stops, so the instrument stops adding argon
to the room. That exception is for EHS to confirm ([`interlocks.md`](interlocks.md), note 2).

### Heat

- An independent over-temperature limit with its own thermocouple and a latching, manual-reset relay
  opens two heater contactors in series (REQ-911, NFPA 45 11.3.3.4).
- Loss of cooling to any seal, window or sensor cuts heat (REQ-912).
- Touchable surfaces stay at 60 °C or below, and fluoroelastomer seals at 200 °C or below (REQ-913).
- The furnace meets NFPA 86, is listed, or is reviewed by a qualified person (REQ-914, XS2).
- The robot hands off only below a temperature that EHS and the robotics task agree on (REQ-916).

### Lasers

The in-situ task chooses the sources. Screening numbers for two representative lasers:
- **A 532 nm, 100 mW Raman laser** is Class 3B. Its nominal ocular hazard distance (NOHD) is about
  70 m, and eyewear needs OD 2.0 (0.25 s exposure) to OD 2.4 (10 s). It goes in a Class 1 enclosure
  whose cover switch closes the shutter within 0.1 s, and the LSO registers it (REQ-915).
- **A 405 nm, 0.9 mW triangulation sensor** is Class 2. It has no NOHD and needs only the maker's
  instructions.

The cheapest control is choosing Class 1 or 2 sources where the measurement allows it.

### Robot motion

The arm and mobile base get an application risk assessment before first motion (ISO 10218-2, R15.08)
with safety-rated speed, force and zone limits (REQ-916). The safety controller gives the robot one
stop output and reads one "clear of the reactor" input. The robot opens or reaches into the reactor
only when:
- the flammable valves are closed;
- the purge is complete;
- the hot zone is below the hand-off temperature.

The robotics task (issue 23) owns the arm, base and their safety configuration.

### Electrical

The panel is built to NFPA 79 / UL 508A and field evaluated (XS1), unless BYU's electrical safety
team accepts its own inspection (REQ-918). It needs a lockable disconnect and its own 24 V safety
supply (SF11), with a 30 min UPS for the detectors, controller and alarms (SF12).

### Nanotube exposure

Unloading, harvesting, cutting and cleaning happen in an exhausted or HEPA-filtered enclosure
(REQ-919, SF28). EHS confirms by air sampling that exposure stays under the NIOSH REL (POC-906). A
robot that unloads is itself an exposure control, since it takes people out of the task they do by
hand today.

### Unattended runs and safe state

- **Safe state:** flammable valves closed, heaters off, flow-limited inert purge on, robot stopped.
  It is reached on loss of power, network or the controlling process, and held until a person
  resets it on site (REQ-921).
- **Unattended runs** (REQ-920) need all of:
  - a person-approved operating envelope;
  - every hardwired trip active;
  - a self-test passed within the last 24 h;
  - alarms that reach an on-call person within 5 min.

Whether BYU allows unattended flammable runs at all is RISK-953. Ask before the proposal promises
them.

## Files

| File | What it is | Check |
|---|---|---|
| [`requirements.yaml`](../../requirements/requirements.yaml) | REQ-901 to REQ-941 (27 requirements, all enabling) | `trace_check.py --dir requirements --bom design/safety/bom.csv` (0 errors, 0 warnings) |
| [`risks.csv`](../../requirements/risks.csv) | RISK-901 to RISK-923 (safety), RISK-951 to RISK-956 (project) | same |
| [`questions.yaml`](../../requirements/questions.yaml) | empty: the science questions are in `requirements/` | same |
| [`safety_calcs.py`](safety_calcs.py) | every number above, from tagged inputs; 6 margins; `--plant-fault` must exit 1 | `python design/safety/safety_calcs.py` |
| [`out/`](out/) | generated: `safety_calcs.md/json`, `bom-summary.md`, `trace.md` | regenerate, never edit |
| [`bom.csv`](bom.csv) | 41 lines of safety hardware and services (SF1 to SF39, plus services XS1 and XS2), each line naming its model parts in `cad_part` | `bom_check.py` (0 errors); `--model-parts` against `out/cad/parts.txt` and `panel_parts.txt` |
| [`interlocks.md`](interlocks.md) | cause and effect matrix for the safety controller | the control task's exhaustive chain check, once its inputs are added |
| [`poc-plan.md`](poc-plan.md) | POC-901 to POC-906 | criteria set before running |
| [`dfx-review.md`](dfx-review.md) | design-for-X review table | — |
| [`sources.md`](sources.md) | every source, how it was read, and the date | — |
| [`worklog.md`](worklog.md), [`decisions.csv`](../../decisions/decisions.csv) | rounds 1 to 3, decisions DEC-970 onward | — |
| [`edison/`](edison/) | literature queries; the Edison API returned 403, not run | — |
| [`cad/model.py`](cad/model.py), [`out/cad/`](out/cad/) | room layout rev B: the library's gas cabinet, cylinder valves, detectors, flow switches, E-stops, signs, HEPA enclosure and canopy, placed by their datums, plus the panel; 11 checks (interference, robot path, cylinder-change zone, detector height, exhaust total, area, cabinet at the wall, service gap, NEC 110.26 working space, reach to E-stops, O2 monitor height); still, turntable, STEP | `model.py` exits 1 on a failed check; `--plant-fault` must exit 1; `MANIFEST.json` |
| [`cad/panel.py`](cad/panel.py) | safety and control panel rev A: SCE-30H2408LP enclosure and SCE-30P24 subpanel, three DN-R35S1 rails with every DIN device from the control and safety BOMs, T1 duct, Thorlabs SH6MS10 screws threaded into the subpanel, the battery tray; 9 checks (door depth, outline, exact interference with 79 listed joints, rail seat, rail fill and screws, duct room, batteries, heat rise, screw heads) | `panel.py` exits 1 on a failed check; `out/cad/panel_checks.md` |
| [`cad/library_parts.py`](cad/library_parts.py), [`cad/vendor_parts.json`](cad/vendor_parts.json) | the 43 library folders of this hardware (`cad/library/<vendor>/<part>/`): generates the 18 reconstructions measured from the makers' STEP files, renders every `render.png`, and compares each reconstruction with the maker's STEP and drawing | `library_parts.py --check` exits 1 above 2 % unless the part's `part.yaml` explains it (`fidelity_note`, as `cad/library/check_fidelity.py` reads it); `out/cad/library_fidelity.md` |

## How to regenerate

From a clean checkout (Python 3.10 or later, standard library only for the calculation; PyYAML for
the trace check):

```bash
python design/safety/safety_calcs.py                       # writes out/safety_calcs.md and .json; exit 1 on a failed margin
python design/safety/safety_calcs.py --plant-fault --out /tmp/pf   # must exit 1
python .claude/skills/bom-and-sourcing/scripts/bom_check.py design/safety/bom.csv --md design/safety/out/bom-summary.md
python .claude/skills/requirements-and-risks/scripts/trace_check.py --dir requirements \
    --bom design/safety/bom.csv --md design/safety/out/trace.md
/tmp/cadvenv/bin/python design/safety/cad/model.py                  # layout checks (CadQuery venv)
xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python design/safety/cad/model.py --render
/tmp/cadvenv/bin/python design/safety/cad/panel.py                  # panel checks
xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python design/safety/cad/panel.py --render
python cad/library/fetch_vendor_cad.py                              # optional: the makers' STEP files into cad/vendor-cache/
CNT_VENDOR_CAD=off /tmp/cadvenv/bin/python design/safety/cad/library_parts.py --check --sheet  # committed sheet, no vendor numbers
/tmp/cadvenv/bin/python design/safety/cad/library_parts.py --check --out /tmp/lib-check  # vs the cached makers' files
```

Checks that must pass: all six margins in `safety_calcs.py`, the planted fault failing, 0 errors from
`bom_check.py` and `trace_check.py`. The integration pass moves `requirements.yaml` and `risks.csv`
into `requirements/` and `bom.csv` into `bom/bom.csv` unchanged, after which `check_all.py` runs them.

## Open questions

For Rob and Sterling:
1. Inventory option B (small cylinders, swapped every two weeks) or C (a hydrogen generator, $15,000
   to $28,000)? Option A needs a permit.
2. Should the proposal promise unattended or overnight runs before EHS has said yes (RISK-953)?
3. Which room? Facility needs are in [`facility/requirements.md`](../../facility/requirements.md).
4. Who is the instrument manager who keeps the self-tests, bump tests and training current
   (RISK-956)?

For the other tasks:
5. In-situ: is a Class 3B laser needed, or can a Class 1 or 2 source do the job?
6. Robotics: what is the hand-off temperature, or is a load lock needed (REQ-916)?
7. Growth: furnace current (it sizes SF9), the zone count (SF7), cooled seals (REQ-912), and is the
   chamber under 6 in. ID?
8. Control: add the new chain inputs listed in [`interlocks.md`](interlocks.md).

For BYU EHS (in the outreach draft):
9. Code editions and control area.
10. Gas cabinet and sprinkler.
11. Unattended runs.
12. Field evaluation or BYU inspection.
13. Pressure-vessel threshold for a cold-wall chamber.
14. The O2-alarm purge exception.
