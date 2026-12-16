# Proposed CAD and parameter changes for option C (geometry run, issue 84)

**Status: proposed, not applied** (agent-proposed, 2026-12-16; DEC-380 to DEC-382). The tube-section run on this
issue is changing option C's CAD at the same time (the growth section's shape), and every change below touches the
integrated model's interfaces (the tube's outlet end, the exhaust tee, the load lock's dead leg). Apply them in one
pass after that run lands, then rerun `design/integrated/check_interfaces.py` and the assembly animation's motion
checks.

The numbers behind each change are in [`README.md`](README.md); the parts are in [`bom_delta.csv`](bom_delta.csv).

## 1. A heated outlet end and tee (DEC-382, REQ-380): apply

| What | Where | Proposed geometry | Check after applying |
|---|---|---|---|
| Heating tape 1 (GCG1) | on the quartz tube from the growth furnace body's face (x = 220 mm) to the outlet KF50 coupling (x = 440 mm) | 25 mm wide tape spiraled at about 50 % overlap over 220 mm of the 50 mm OD tube; envelope OD about 58 mm | clears the furnace's end plate by at least 10 mm (the tape is rated to 482 °C exposure; the wall at x = 220 mm runs about 200 °C during growth and 180 °C during the burn-out) |
| Heating tape 2 (GCG1) | on the KF50 coupling and the exhaust tee (GC06, QF50-200-T), clamps excluded | wrapped on the tee's run and the first 30 mm of its branch | the clamps stay reachable; the tee's branch clamp still opens |
| Insulation wrap (GCG5) | over both tapes | 3 mm silica or fiberglass, two layers; envelope OD about 70 mm on the tube | no contact with the sled's rail or the load-lock frame; leaves the KF50 wing nuts free |
| Thermocouple 1 (GCG4) | under tape 1 at x = 330 mm, against the quartz | 1/8 in. sheathed type K, held with high-temperature tape | the controller's input (GCG2) |
| Thermocouple 2 (GCG4) | at the outlet KF50 seal (x = 440 mm) | the same, against the coupling's collar | read by the supervisor; trip at 150 °C (PR 89's seal limit) |
| Controller and SSR (GCG2, GCG3) | in the controls enclosure, next to G83 | DIN-rail SSR on a heat sink | its own fuse; G83 stays the independent over-temperature limit for the furnaces |

Set point 150 °C during growth (at least 10 K above the heavy tar's dew point at every setting in the window; 115 °C
would do at the starting recipe). Off during transfers only if the deposit check (REQ-380) shows it can be.

Power (hand estimate): through 6 mm of wrap (k about 0.05 W/m/K) and natural convection outside (about
10 W/m²/K), the 0.37 m of tube end and tee lose about 120 W/m at 150 °C, so about 45 W, plus 20 to 40 W from the
bare KF50 clamps and the tee's branch: about 100 W against 840 W of tape (two tapes at 3.5 A on one 25 A SSR), so the
controller runs at 10 to 15 % duty. The gas arrives hotter than 150 °C (about 330 °C at x = 220 mm) and adds heat.

## 2. The trap position: hand to the gas-ends run

The trap goes on the tee's exhaust branch, right after the tee and before the KF40 cross (G22), cooled (10 to 25 °C),
with a coalescing element after its cold section (polyester or stainless, never copper: acetylene forms copper
acetylide). The gas-ends run owns the trap's design and decides its part numbers and position; this folder only sets
where the gas must be hot (up to the tee) and where it should cool (in the trap).

## 3. The exhaust hygrometer (G44): move

The Vaisala DMT153 now on the exhaust would sit in tar-laden gas and, past a cold trap, in fog. Move it to the inlet
side, or put it behind the trap and a particle filter. For the gas-ends run to decide (RISK-381).

## 4. Argon into the dead leg to the inner gate: parameter

During growth, 200 sccm of argon from the load-lock side keeps light-tar vapor out of the 120 mm dead leg between the
tee and the inner gate (GC08): 0.002 mg a run against 0.19 mg with no flow. If the load lock's argon purge can run
at that rate during growth, no new part is needed; otherwise a metering valve on the load lock's purge line.

## 5. The narrow preheat insert (DEC-380): optional kit, do not apply to the first build

| What | Proposed geometry |
|---|---|
| Insert (GCG6, qty 0) | fused quartz, 10.0 mm OD × 8.0 mm ID, 560 mm long: from the inlet flange (x = −800 mm) to the preheat furnace body's downstream end (x = −260 mm), on the tube's axis |
| Supports | two open quartz centering rings (44 mm OD, with gaps for flow) at x = −700 and −300 mm |
| Inlet | the feed enters the insert through a KF50 inlet cap like GC05 but with a 10 mm compression fitting (Ultra-Torr type) for the insert in place of its 1/4 in. one, plus a 1/4 in. port that sweeps the annulus |
| Annulus | open at the insert's outlet end and swept by 20 to 50 sccm of argon from the inlet cap, so cracked gas does not diffuse back into the hot, stagnant annulus (it would reach about 0.25 m in a 10 min run) and the annulus pumps down and purges with the tube; the sweep joins the feed after the insert (2 to 4 % dilution at 1,300 sccm) |
| Furnace | unchanged: today's preheat furnace with its 200 mm heated zone |

Checks before building it: the insert's outlet end is in the cool part of the tube (at x = −260 mm, the preheat
body's face, the wall runs about 290 °C and the gas about 440 °C at an 850 to 900 °C set point), so the rings see no
thermal shock; a thermocouple inside the insert at the heated zone's center measures what the model predicts (the
model treats the insert as a tube on its own in the furnace's channel); rerun the window with the sweep's dilution.

## Not proposed

- No change to the gap: keep today's two furnaces 40 mm apart (DEC-381).
- No narrower tube after the preheat or in the exhaust: it would not change the growth and would move the
  condensation closer to the furnace.
