# Reactor options B and C (issue 84, child 1)

Rob's comment on the v4 video at 2:14 ("Cold wall reactors are pretty tricky compared to hot wall furnaces")
and the cold- versus hot-wall study ([`research/edison/2026-12-15-cold-vs-hot-wall/README.md`](../../../research/edison/2026-12-15-cold-vs-hot-wall/README.md))
recommend **option C**, a hot-wall tube with in-situ imaging and automated transfer, as the baseline for the first
build, and **option B**, today's cell heated from both sides, as the challenger. This folder develops both to the
depth of today's cell (option A, [`../cad/model.py`](../cad/model.py)). Everything here is agent-proposed:
[DEC-340](../../../decisions/decisions.csv) records the proposal, and DEC-301 stays with Rob and Sterling.

| | A: today's cell (DEC-301) | B: today's cell heated from both sides | C: hot-wall tube, load lock, transfer arms |
|---|---|---|---|
| What it is | MTI 1 in. preheater, then a 1 in. HeatWave button under a quartz carrier in a water-cooled 4.5 in. CF cross | A plus a second HeatWave button 8 mm above the coupon, on the cross's top port (de Villoria 2009) | one 50 mm quartz tube through two MTI 2 in. furnaces (preheat and growth); the coupon rides a quartz sled into the hot zone from a 6 in. CF load lock (In 2011, Robofurnace, Li 2016) |
| Model and checks | [`../cad/model.py`](../cad/model.py) | [`cad/model_b.py`](cad/model_b.py), [7 pass, 1 known cost](cad/out/report_b.md) | [`cad/model_c.py`](cad/model_c.py), [17 pass](cad/out/report_c.md) |
| Footprint | 1.47 x 0.64 m deck | as A | 3.13 x 1.40 m with the shelf and arms ([`info_c.json`](cad/out/info_c.json); RISK-343) |
| Robot hand-off | fork through a 2.5 in. gate, no BOM line (IF-02, IF-03 open) | as A | fixed PEEK shelf at ping A's pose, 1059 mm, 75 mm out of the face; checked in ping A's planner ([`robot_check_c.py`](robot_check_c.py)) |
| Side view | camera through a purged 4.5 in. viewport, no backlight window (IF-04) | as A, with the top heater's glow in the field | shadow image through two furnace slots and a flat quartz wall (closes IF-04) |
| Top port | free (probe, balance, Raman) | taken by the top heater | none at the growth zone |
| Preheat residence at 1200 sccm (REQ-302: 1 s) | 0.88 s at 750 C | as A | 4.1 s at 750 C (304 cm3 heated) |
| Run time, place to pick at 60 C (REQ-310: 45 min) | 65.3 min | 69 to 77 min | 32 to 53 min ([`cycle-time.md`](cycle-time.md)) |
| Parts cost against A | | +5,646 to +9,354 USD | +11,875 to +43,272 USD, of which 18,300 to 44,400 are quote placeholders ([`bom-delta.md`](bom-delta.md)) |
| Window fouling | purged cold viewport; tars settle on it | as A, more gas heated near the coupon | carbon on hot flats; air burn-out with the tube empty (RISK-341, RISK-346) |
| Heat flow (coupled model) | 12.1 K across a 15 mm coupon; coupon 171 K below the heater thermocouple; viewport 7.9 MPa | being run: `simulation/coupled-cht/options/` | being run: `simulation/coupled-cht/options/` |

## Files

| File | What it is |
|---|---|
| [`params.yaml`](params.yaml) | numbers shared by the CAD, the heat-flow cases and the checks; `model_c.py`'s `Params` overrides it where the checks moved a value |
| [`cad/model_c.py`](cad/model_c.py) | option C as named parts with BOM lines; checks: interference (run, park, hand-off), sled clearance along both moves, lines of sight, lens distance, O-ring distances, valve bores, arm strokes, rod sag |
| [`cad/model_b.py`](cad/model_b.py) | today's cell (unchanged) with the top stage added; checks: interference, the top arm's bore, the load path under the top heater, the camera's view, the glass and gate distances |
| [`cad/out/`](cad/out/) | reports, `info_*.json`, STEP files (`option_c_revA.step.gz`, `option_b_top_stage_revA.step.gz`; mm) |
| [`robot_check_c.py`](robot_check_c.py) | ping A's planner (UR12e on the MiR250) re-run on option C's hand-off hardware |
| [`bom_delta.py`](bom_delta.py), [`bom-delta.md`](bom-delta.md) | what B and C add to and take from today's BOM; the option lines are `GB01`-`GB21` and `GC01`-`GC29` in [`../bom.csv`](../bom.csv) at qty 0 |
| [`cycle_time.py`](cycle_time.py), [`cycle-time.md`](cycle-time.md) | run time of A, B and C, with the basis of every step; [`img/cycle_time.png`](img/cycle_time.png) |
| [`imaging-and-fouling.md`](imaging-and-fouling.md) | the imaging path of B and C and the window fouling and burn-out plan |
| [`twin-ops-cost.md`](twin-ops-cost.md) | what changes in the digital twin (issue 72), in operations and in cost |
| [`cad/render_opts.py`](cad/render_opts.py), [`cad/img/`](cad/img/) | stills and clips for the v5 re-cut ([`V5-HANDOFF.md`](V5-HANDOFF.md)) |

Run them in the CAD venv (cad-and-visualization skill): `model_c.py` takes about 10 min, `model_b.py` 7 min,
`robot_check_c.py` 2.5 min.

## What the checks changed

- **Option C, valves and load lock.** The sled does not pass a 2.5 in. gate valve or the 4.5 in. cross, so C uses
  4 in. gate valves (Lesker AGV0400PVIF) and a 6 in. six-way cross (C6-0600).
- **Option C, sled and tube.** The sled's foot narrows in steps to clear the round tube by 1.56 mm, and its
  runners sit at +-3 mm so the step onto the square section's flat floor is 0.37 mm.
- **Option C, layout.** The preheat furnace moved 30 mm upstream, because its terminal box hit the growth
  furnace's base.
- **Option C, robot hand-off.** Ping A's planner found two clashes. As the robot lowered the carrier, its corner
  caught the y arm's key, so the key now unlocks and backs off 8 mm before the robot reaches in. The carrier also
  had 0.3 mm to the sled's post, so it now has 2.0 mm at each end (ping A's 1.5 mm pocket rule plus 0.5 mm
  placement error), with a sled 4 mm longer.
- **Option B.** The top stage mirrors today's bottom stage with posts 13.9 mm longer. It passes the top arm with
  3.1 mm radial clearance and leaves 4.0 mm above the coupon on the robot's load path.

## Measured against assumed

| Number | Value | Source |
|---|---|---|
| MTI OTF-1200X-S 2 in.: heated length, uniform zone, body | 200 mm; 60 mm (+-2 C at 600 C); 350 mm | MTI product page, read 2026-12-15 (GC01) |
| Lesker valve, cross, adapter, reducer, fittings | part numbers and prices | Lesker part pages, read 2026-12-15 (GC06 to GC29) |
| Transfer arms, drives, controller | stroke and mount from the PP40 datasheet; price a placeholder | Lesker datasheet; agent-proposed price |
| Custom tube, sled, furnace slots | shapes from the model; price a placeholder | agent-proposed; quotes needed |
| Hand-off pose | 1059 mm, 75 mm out of the face | ping A's `design/robotics/cad/model.py` |
| Cool-down of C's sled to 60 C | 7.4 to 17.2 min | lumped estimate in `cycle_time.py`, unmeasured |
| Window fouling interval | unknown | POC-IS-01 stage T measures it |
| Coupon temperature against heater thermocouple | unmeasured | POC-301 extension measures it (REQ-344) |

## Open for Rob and Sterling

1. DEC-301 against DEC-340: settle after POC-301's stage C, using its decision rule
   ([`../poc/POC-301-decoupled-growth/README.md`](../poc/POC-301-decoupled-growth/README.md)).
2. Option C's footprint (RISK-343): can the growth enclosure take 3.1 x 1.4 m, or should the load lock move closer?
3. Air for burn-outs (RISK-346): a new gas for the safety task (IF-14).
4. Option C's top approach is gone (REQ-308): is at-line top-down measurement enough, with SQ-05 left to option D?
5. Rob's group's cold-wall experience: the questions in [`../../../outreach/rob-cold-wall-reply.md`](../../../outreach/rob-cold-wall-reply.md).

![Option C overview](cad/img/c_overview.png)

![Option B cutaway](cad/img/b_closeup.png)
