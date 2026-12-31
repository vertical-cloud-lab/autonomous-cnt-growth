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
| Preheat residence at 1200 sccm (REQ-302: 1 s) | 0.88 s at 750 C | as A | 4.1 s at 750 C (304 cm3 heated, gas at the set point); 4.2 s in the coupled 1D model, whose gas is cooler near the inlet |
| Run time, place to pick at 60 C (REQ-310: 45 min) | 65.3 min | 69 to 77 min | 32 to 53 min ([`cycle-time.md`](cycle-time.md)) |
| Parts cost against A | | +5,646 to +9,354 USD | +11,875 to +43,272 USD, of which 18,300 to 44,400 are quote placeholders ([`bom-delta.md`](bom-delta.md)) |
| Window fouling | purged cold viewport; tars settle on it | as A, more gas heated near the coupon | carbon on hot flats; air burn-out with the tube empty (RISK-341, RISK-346) |
| Coupon in the coupled heat-flow model (15 mm, recipe A) | 780.5 C at a 950 C heater, 12.1 K across it, ±5 K square 10 mm | 865.0 C with both heaters at 950 C, 33.6 K across it, ±5 K square 5 mm | 737.7 C at a 750 C furnace, 1.9 K across it, the whole coupon within ±5 K |
| Window in the same model | viewport glass 7.9 MPa against 4 to 6 MPa allowed | 14.1 to 15.4 MPa (scaled from A) | square section's flat 615 to 747 C, 2.9 MPa against fused quartz's 7 |
| Acetylene at the catalyst, preheater off / at 750 C | 29 / 576 ppm | 852 / 1,389 ppm (both heaters at 950 C) | 456 / 952 ppm; 850 and 950 C over-crack the feed (below) |
| Seals | inlet coupling 299 C with the preheater on, past FKM's 204 C (RISK-312) | as A, plus the top heater's PEEK connector at 160 to 181 C (past PEEK's 143 C glass transition) | quartz at the KF50 couplings 22 to 44 C (inlet) and 32 C (outlet): cold O-rings |

## Files

| File | What it is |
|---|---|
| [`params.yaml`](params.yaml) | numbers shared by the CAD, the heat-flow cases and the checks; `model_c.py`'s `Params` overrides it where the checks moved a value |
| [`cad/model_c.py`](cad/model_c.py) | option C as named parts with BOM lines; checks: interference (run, park, hand-off), sled clearance along both moves, lines of sight, lens distance, O-ring distances, valve bores, arm strokes, rod sag |
| [`cad/model_b.py`](cad/model_b.py) | today's cell (unchanged) with the top stage added; checks: interference, the top arm's bore, the load path under the top heater, the camera's view, the glass and gate distances |
| [`cad/out/`](cad/out/) | reports, `info_*.json`, STEP files (`option_c_revA.step.gz`, `option_b_top_stage_revA.step.gz`; mm) |
| [`robot_check_c.py`](robot_check_c.py) | ping A's planner (UR12e on the MiR250) re-run on option C's hand-off hardware |
| [`bom_delta.py`](bom_delta.py), [`bom-delta.md`](bom-delta.md) | what B and C add to and take from today's BOM; the option lines are `GB01`-`GB21` and `GC01`-`GC29` in [`../bom.csv`](../bom.csv) at qty 0. Their notes name their parts in `model_b.py` or `model_c.py`; their `cad_part` column stays empty, because `bom_check.py` matches that column against the growth cell's own model |
| [`cycle_time.py`](cycle_time.py), [`cycle-time.md`](cycle-time.md) | run time of A, B and C, with the basis of every step; [`img/cycle_time.png`](img/cycle_time.png) |
| [`imaging-and-fouling.md`](imaging-and-fouling.md) | the imaging path of B and C and the window fouling and burn-out plan |
| [`twin-ops-cost.md`](twin-ops-cost.md) | what changes in the digital twin (issue 72), in operations and in cost |
| [`cad/render_opts.py`](cad/render_opts.py), [`cad/img/`](cad/img/) | stills for the v5 re-cut ([`V5-HANDOFF.md`](V5-HANDOFF.md)) |
| [`cad/anim_opts.py`](cad/anim_opts.py), [`cad/clips/`](cad/clips/) | clips for the v5 re-cut: C's loading (every frame's motion replayed against the fixed parts first, [`cad/out/anim_c_loading_check.md`](cad/out/anim_c_loading_check.md)), C's imaging section, B's cutaway, and the heat-flow results |
| [`cad/results_clip.py`](cad/results_clip.py) | the heat-flow results clip, made from the model's three figures |
| [`card_q12.py`](card_q12.py), [`img/q12_cold_wall.png`](img/q12_cold_wall.png) | a twelfth question card for Rob, made with v4's own card code |
| [`V5-HANDOFF.md`](V5-HANDOFF.md), [`clips.json`](clips.json), [`clips-checks.json`](clips-checks.json) | where each clip and still goes in v5 against v4's timestamps, their unlisted YouTube ids, and v4's frame and flicker checks on every clip |
| [`../../../simulation/coupled-cht/options/`](../../../simulation/coupled-cht/options/README.md) | the coupled heat-flow model run on B and C, with the mesh checks packaged for ORC |

Run them in the CAD venv (cad-and-visualization skill): `model_c.py` takes about 10 min, `model_b.py` 7 min,
`robot_check_c.py` 2.5 min.

## What the checks changed

- **Option C, valves and load lock.** The sled does not pass a 2.5 in. gate valve or the 4.5 in. cross, so C uses
  4 in. gate valves (Lesker AGV0400PVIF) and a 6 in. six-way cross (C6-0600).
- **Option C, sled and tube.** The sled's foot narrows in steps to clear the round tube by 1.56 mm, and its
  runners sit at +-3 mm so the step onto the square section's flat floor is 0.37 mm. The tube-section study
  ([`tube-section/`](tube-section/README.md), issue 84, DEC-390 proposed) replaced the square section in the CAD
  with a polished flat window fused into each side of the round tube: the floor stays round (no step), the tube
  stays inside its 50 mm OD, and under vacuum the windows carry 4.7 MPa where the square's corners reach 7.8.
- **Option C, layout.** The preheat furnace moved 30 mm upstream, because its terminal box hit the growth
  furnace's base.
- **Option C, robot hand-off.** Ping A's planner found two clashes. As the robot lowered the carrier, its corner
  caught the y arm's key, so the key now unlocks and backs off 8 mm before the robot reaches in. The carrier also
  had 0.3 mm to the sled's post, so it now has 2.0 mm at each end (ping A's 1.5 mm pocket rule plus 0.5 mm
  placement error), with a sled 4 mm longer.
- **Option B.** The top stage mirrors today's bottom stage with posts 13.9 mm longer. It passes the top arm with
  3.1 mm radial clearance and leaves 4.0 mm above the coupon on the robot's load path.

## What the heat-flow model found

Ping J's coupled model, run on both layouts ([`simulation/coupled-cht/options/README.md`](../../../simulation/coupled-cht/options/README.md):
OpenFOAM for the gas and solids, Cantera with the CRECK mechanism for the chemistry, CalculiX for C's window). All
numbers are simulated on the coarse mesh (C also on the medium mesh, within 0.1 K), for recipe A at 1200 sccm and
a 15 mm coupon.

- **C holds the coupon evenly.** 737.7 C, 12.3 K under the furnace's set point, with 1.9 K across the coupon. The
  little spread there is runs toward the two cold slots.
- **B heats the coupon but not evenly.** With both buttons at 950 C the coupon reaches 865 C, 85 K under the
  heaters instead of A's 170 K, but its spread nearly triples to 33.6 K: the top button's 25.4 mm face fills less
  of the view from the coupon's corners than from its center. Turning the top button down to 850 C leaves 27.6 K.
- **B overheats its glass and its top connector.** The second button doubles the viewport glass's hot-to-cold
  difference, which scales A's two-way 7.9 MPa to 14.1 to 15.4 MPa, against 4 to 6 MPa allowed for glass. The top
  stage's PEEK connector reads 160 to 181 C. B needs a shield in the viewport arm and a ceramic connector before
  anything else (RISK-348).
- **C's preheat range is off to 750 C.** Its 2 in. tube holds the gas 3.5 to 4.2 s in the preheater, so at 850
  and 950 C the model has it over-cracked: ethylene falls to 23 % and 5 % of the gas (58 % enters), and benzene,
  the start of tar and soot, reaches 3.6 % and 11 % (RISK-349). At 750 C it gives 952 ppm of acetylene at the
  catalyst against A's 576.
- **C's window flat stays well inside its rating.** The slot cools the flat to 615 C in a 744 C wall, which peaks
  at 2.85 MPa; fused quartz's low expansion forgives a 129 K difference.
- **The furnace channel.** The heat-flow model wraps the tube in a round 60 mm channel for its radiation and gap
  coefficients, which a 50 x 50 mm square section (70.7 mm across its corners) could not pass. The CAD uses MTI's
  heating cavity instead (85 mm wide, 35 mm deep in each half, from MTI's module photo in
  `cad/library/mti/OTF-1200X-S/`), which takes the square section with 17.5 mm to spare at the sides and 10 mm
  top and bottom, and its interference checks pass. MTI's quote for the slotted furnace should confirm the 2 in.
  module's cavity; if it is smaller, the square section needs corner radii of 13 mm or more. (The inset windows
  of the tube-section study keep the round tube's 50 mm outline, so the cavity question goes away with them.)

![Coupon temperature in A, B and C](../../../simulation/coupled-cht/options/out/figures/options_coupons.png)

![Gas temperature history in option C](../../../simulation/coupled-cht/options/out/figures/options_gas_history.png)

![Window stress in A, B and C](../../../simulation/coupled-cht/options/out/figures/options_window.png)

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
| Option C's furnace wall profile (flat over the heated 200 mm, cos² to room temperature at the body's end) | agent-proposed; no measured profile of this furnace family found | a thermocouple traverse of the real furnace |
| Option C's heating cavity, 85 mm wide and 70 mm tall | MTI module photo, read for the library model; unconfirmed for the 2 in. module | MTI's answer with the slotted-furnace quote |
| Heat-flow numbers for B and C | coarse mesh (C's medium mesh agrees within 0.1 K); B has no mesh check yet | ORC jobs in `simulation/coupled-cht/options/orc/`, not run |

## Open for Rob and Sterling

1. DEC-301 against DEC-340: settle after POC-301's stage C, using its decision rule
   ([`../poc/POC-301-decoupled-growth/README.md`](../poc/POC-301-decoupled-growth/README.md)).
2. Option C's footprint (RISK-343): can the growth enclosure take 3.1 x 1.4 m, or should the load lock move closer?
3. Air for burn-outs (RISK-346): a new gas for the safety task (IF-14).
4. Option C's top approach is gone (REQ-308): is at-line top-down measurement enough, with SQ-05 left to option D?
5. Rob's group's cold-wall experience: the questions in [`../../../outreach/rob-cold-wall-reply.md`](../../../outreach/rob-cold-wall-reply.md).
6. Option C's preheat cap (RISK-349): the model says 850 and 950 C over-crack the feed in a 2 in. tube. Keep C's
   preheat at 750 C or below, or give the preheat zone a narrower tube (a joint in the quartz), until POC-301's
   stage A shows what Rob's furnace does at those set points?
7. What can't the group's present furnaces do that option C needs? Sterling (2026-12-31, after a call with Rob): the
   two furnaces with the preheat controlled on its own will probably stay, and that is another reason for a custom
   system. The repo knows only the furnace in BYU's published recipe, a single 1 in. Lindberg/Blue M tube furnace
   (Hutchison 2008; [`../analysis/out/sizing.md`](../analysis/out/sizing.md)). Does any present furnace set a
   preheat apart from the growth zone, change it during a run, image the forest, or take a coupon without a person?
   **Rob.**

![Option C overview](cad/img/c_overview.png)

![Option B cutaway](cad/img/b_closeup.png)
