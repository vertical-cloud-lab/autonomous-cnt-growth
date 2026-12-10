# Proof-of-concept tests: autonomy, control and data

Drafted by Claude for issue 24, 2026-12-09. **Nothing here has been run.** Each test's pass/fail
criteria are written before any data, as the proof-of-concept-tests skill requires. Every limit
marked agent-proposed is for Rob and Sterling to set, and the safety ones are for BYU EHS. Data and
analysis go in `poc/POC-A0n-<slug>/` when a test runs. The `A` keeps these ids clear of the other
tasks' POC numbers.

## Ranking

The software already runs on simulated devices (80 tests). What it cannot show is that real devices,
real signals and real wiring behave like the simulation. The tests below are ranked by the cost of
reversing the decision once hardware is bought or wired, and by how unsure we are.

| Id | Decision it de-risks | Cost to reverse | Uncertainty | Order |
|---|---|---|---|---|
| POC-A01 | Commercial indenter and furnace controller, or custom/open ones (REQ-101, RISK-103) | high: tens of thousands of dollars, and the closed loop depends on it | high: makers' remote interfaces are often closed or extra-cost | 1 (before quotes) |
| POC-A04 | Safety chain architecture: safety relay, two elements in series with feedback, watchdog (REQ-801, REQ-802) | medium to high once wired into the enclosure; EHS approval rests on it | medium: logic checked, wiring untested | 2 (before the enclosure's electrical design) |
| POC-A02 | Whether in-run decisions (capability A) are in the design at all (REQ-806, RISK-802) | high: sets the tube's optical access and the in-situ sensor | high | 3 (with the in-situ task) |
| POC-A03 | Purge volumes in the envelope, and end-cap dead volume (REQ-803) | medium: purge time per run, and the hydrogen safety margin | medium: well-mixed model only | 4 |
| POC-A05 | Robot transfer through the end cap, control side (REQ-808) | medium | medium | 5 (with the handling task) |
| POC-A06 | Whether the closed loop beats a designed grid, in silico (RISK-101 in PR 15) | low: software only | medium | any time; no hardware |

Gate: the control BOM ([`bom-control.csv`](bom-control.csv)) is not final until POC-A01 and POC-A04
pass. POC-A02 decides whether the steering code and its sensor stay in the design.

---

## POC-A01: remote command and data export, indenter and furnace controller

| | |
|---|---|
| Subsystem | control (with mechanical testing and growth) |
| Status | planned |
| Owner | to be named; plan drafted by Claude, 2026-12-09 |
| Traces to | REQ-101, REQ-103 (PR 15), RISK-103 (PR 15), REQ-801 |

**Decision.** Buy a commercial indenter, or build a custom tester (stage, load cell, tips) that is open
by construction. Reversing it after purchase costs the instrument's price, and a closed interface
breaks the closed loop. On pass: the device can be quoted. On fail: either the custom tester, or an
exception recorded as a DEC row by Rob and Sterling.

- Question: can a script, with no person at the maker's program, start an indent with the tip, depth,
  rate and site set, and get back the force-depth curve with units?
- Hypothesis: at least one candidate indenter does this through a documented interface (serial,
  Ethernet with published commands, or an SDK). Its curve arrives within 60 s of the test ending, in an
  open format.

| Criterion | Limit | Source of the limit |
|---|---|---|
| Test started by a script with tip, depth, rate and site set | yes, no GUI step | REQ-101 |
| Instrument state readable by a script (ready, busy, fault) | yes | instrument-control skill, section 5 |
| Curve returned in an open format with units, without vendor software | yes, within 60 s | REQ-102 (PR 15); 60 s agent-proposed |
| Command to motion start | ≤ 10 s | agent-proposed (keeps a 25-site map under an hour) |
| Furnace controller: setpoint written and process value read over Modbus or serial | yes, ≤ 1 s round trip | `devices/base.py` Furnace interface; 1 s agent-proposed |
| Furnace's over-temperature relay works with the controller powered off | yes | REQ-801 |

**Setup.** Each maker's manual or SDK documents first (a fake port answering as the manual says, as
`sim_maker_b.py` does), then a remote demonstration or an application-lab visit. The questions go into
the vendor drafts under `outreach/vendors/`, which Sterling sends. Parts: none. Cost: staff time; 2 to 4
hours a device.

**Questions for the makers.** These are for the vendor drafts. This task's allowed paths do not
include `outreach/`, so whoever drafts the vendor requests should copy them there. byu-vcl's rePowder
draft asked the same kind of thing.

1. Which remote interface is documented (serial command set, Ethernet commands, SDK, REST, Modbus,
   OPC UA, SiLA 2)? Is the documentation public?
2. Can a script start a test with every parameter set, and read the state (ready, busy, fault),
   without the maker's program running?
3. In what format and units are results exported, and can a script pull them as soon as a test ends?
4. Is the interface included, or a paid option or license?
5. What does the instrument do if the controlling computer disconnects mid-test?
6. Can firmware version, serial number and calibration date be read remotely?

**Method.** 1. Write the driver against the manual, and test it against a fake port. 2. At the
demonstration, run the driver's read-only calls (identity, state), then one indent, or one setpoint
change on a cold furnace. 3. Record the firmware, the interface and the round-trip times.

**Safety.** Indenter: pinch point at the tip (level I). Furnace: cold, no gas. No SOP is needed beyond
the host lab's.

**Data.** `poc/POC-A01-instrument-interfaces/data/<date>_<device>.json` holds each session's command
log. The analysis is a table of the results.

## POC-A02: in-situ height signal at growth temperature (control side)

| | |
|---|---|
| Subsystem | control, with in-situ characterization (that task owns the sensor) |
| Status | planned |
| Owner | to be named; plan drafted by Claude, 2026-12-09 |
| Traces to | REQ-806, REQ-104 (PR 15), RISK-802 |

**Decision.** Keep in-run decisions (ending growth at termination, changing the feed) in the design,
which sets the tube's optical access and the sensor. On fail, the loop chooses between runs only, and
the steering code stays as a fault path.

- Question: does a height signal through the hot tube meet what the supervisor's termination watcher
  needs?
- Hypothesis: a measurement of a static step target inside the tube at 750 °C under flowing Ar/H2 has
  σ ≤ 1 µm at 1 Hz, with less than 1 % dropped samples.
- Why 1 µm: the watcher ends growth when the rate over the last 60 s falls below 5 % of its initial
  rate. The baseline starts at about 24 µm/min, so the threshold is 1.2 µm/min. A least-squares slope
  over 60 samples at 1 Hz has a standard error of 0.45σ per minute: 0.45 µm/min at σ = 1 µm (2.7
  standard errors below the threshold), but 2.2 µm/min at σ = 5 µm. A noisier sensor needs a window of
  about 3 min, which delays every decision by that much.

| Criterion | Limit | Source of the limit |
|---|---|---|
| Noise on a static target at 750 °C, 1 Hz | σ ≤ 1 µm (or ≤ 5 µm with a 3 min window) | derived above from `TerminationWatcher` (60 s, 5 %) and the baseline's rate; agent-proposed |
| Drift over 30 min at temperature | ≤ 10 µm | agent-proposed |
| Dropped or flagged samples | < 1 % | agent-proposed (F14 fires on loss) |
| Measurement to supervisor latency | ≤ 1 s | REQ-806 leaves 9 s of the 10 s for the decision |

**Setup.** An existing tube furnace (Rob's group's CVD system, if he agrees), a machined step target of
known height, and the in-situ task's sensor. Inert or forming gas only.

**Method.** Heat in steps (25, 400, 650, 750 °C), holding 30 min at each, and log the reading at 1 Hz
on the cntctl record format (`insitu` stream). Repeat 3 times. Then do one growth run with the forest
measured after cooling as the reference.

**Safety.** Hot surfaces and a hot quartz tube (level II); hydrogen only if forming gas is used, under
the host lab's SOP. A person approves the SOP before the test.

**Data.** `poc/POC-A02-height-at-temperature/data/<date>_<run>.jsonl` (cntctl documents);
`analyze.py` reports σ, drift and dropouts.

## POC-A03: purge of the real tube

| | |
|---|---|
| Subsystem | gas handling and safety, control |
| Status | planned |
| Owner | to be named; plan drafted by Claude, 2026-12-09 |
| Traces to | REQ-803; envelope `purge.min_tube_volumes` and `flammable_requires.purge_done` |

**Decision.** The envelope's purge count (now 5 tube volumes, from a well-mixed estimate) and the
end-cap and loading design's dead volume. Purge time is paid on every run.

- Question: how many tube volumes of argon bring the exhaust oxygen down to the limit after an end-cap
  opening?
- Hypothesis: a well-mixed tube leaves e^(−n) of the starting air, so 5 volumes give 0.7 % of 21 %
  O2 (0.14 % O2). Dead ends will make the real tube slower.

| Criterion | Limit | Source of the limit |
|---|---|---|
| Exhaust O2 when the supervisor's count reaches the envelope's number | ≤ 1 % O2 before hydrogen | agent-proposed safety margin; EHS sets the number |
| Exhaust O2 before ethylene | ≤ 100 ppm | agent-proposed, for growth quality (the safety limit is the row above) |
| Measured volumes to reach each limit, against the count | measured ≤ envelope number | instrument-control skill, section 2 |

**Setup.** A trace O2 analyzer on the exhaust line (purchase or loan; added to the BOM with `notes =
poc`), the tube and end cap as designed, argon from the lab's supply, a cold furnace. Cost: the
analyzer, plus half a day.

**Method.** Open and close the end cap as the robot will. Purge at 500, 1000 and 2000 sccm and log O2
at 1 Hz against the supervisor's `tube_purged_volumes`. Repeat 3 times per flow.

**Safety.** Argon venting through the exhaust: an asphyxiation risk if the exhaust fails (level I with
the room's O2 monitor). No flammable gas.

**Data.** `poc/POC-A03-purge/data/<date>_<flow>.csv`; `analyze.py` fits the effective number of
volumes and proposes the envelope value as a DEC row.

## POC-A04: safety chain and watchdog on the bench

| | |
|---|---|
| Subsystem | gas handling and safety, control |
| Status | planned |
| Owner | to be named; plan drafted by Claude, 2026-12-09 |
| Traces to | REQ-801, REQ-802; `cntctl/interlocks.py` |

**Decision.** The chain's architecture, before the enclosure's electrical design: a safety relay with
feedback, two contactors and two valves in series, a non-latching end-cap permissive and the I/O node's
watchdog. EHS's review rests on it.

- Question: does the wired chain behave as `interlocks.chain()` says, including under single faults?
- Hypothesis: every tested input vector gives the outputs the function gives. A planted welded
  contactor stops the relay from re-arming. Killing the supervisor drops heat and flammable outputs
  within 5 s.

| Criterion | Limit | Source of the limit |
|---|---|---|
| Agreement with `chain()` on each single-input flip from idle, heating and growing (15 inputs × 3 states; 11 before the integration pass added `supply_ok`, `purge_supply_ok`, `cooling_ok` and `doors_closed`) | 45 of 45 | `interlocks.py` |
| Planted single faults (each contactor and valve welded, each feedback open) | relay refuses to re-arm, or hazard output stays off | `check_single_faults`; ISO/TR 24119 masking |
| Outputs re-energize without a reset press | never | REQ-801 |
| Heartbeat stopped to outputs off | ≤ 5.5 s (5 s plus relay time) | REQ-802 |
| Daily proof test: each trip device opened alone shows on the relay | every device | instrument-control skill, section 1, rule 7 |

**Setup.** BOM lines E801 to E811 in [`bom-control.csv`](bom-control.csv): safety controller, E-stop,
two contactors with mirror contacts, two 24 V valves (no gas connected), a 24 V supply, the I/O node.
Everything runs on 24 V DC, with the mains and the gas left disconnected. Cost: the BOM lines.

**Method.** Wire it from [`io-list.csv`](io-list.csv). Drive the inputs by hand (switches) and log the
outputs with the I/O node. Run `python -m cntctl interlocks` alongside and compare. Plant each fault
with a jumper.

**Safety.** 24 V only (level I). A qualified electrician reviews the mains side before any heater is
connected.

**Data.** `poc/POC-A04-chain-bench/data/<date>_vectors.csv` (inputs, expected, measured);
`analyze.py` diffs it against `chain()`.

## POC-A05: robot transfer through the end cap (control side)

| | |
|---|---|
| Subsystem | robotics (the handling task owns the mechanics), control |
| Status | planned |
| Owner | to be named; plan drafted by Claude, 2026-12-09 |
| Traces to | REQ-808, REQ-803 (`open-hot`, `pick-hot`, `purge-out` rules) |

**Decision.** That the transfer can be supervised as the simulation assumes: the end-cap switch, the
protective stop and the "tube opened, purge count reset" logic.

| Criterion | Limit | Source of the limit |
|---|---|---|
| Consecutive cold transfers of a dummy carrier, magazine to tube and back | 50 without a drop or collision | agent-proposed |
| End-cap switch reads closed after the cap closes | within 1 s, every transfer | agent-proposed |
| Robot protective stop seen by the supervisor | ≤ 100 ms | agent-proposed |
| Carrier position in the tube | ± 1 mm along the axis | agent-proposed (in-situ sensor's spot) |

**Setup.** A cobot (borrowed if possible), a printed end-cap and an acrylic tube mock-up, cold. TCP speed
≤ 250 mm/s (envelope `handling.robot_tcp_speed_mm_per_s`).

**Safety.** Robot motion near people (level II). Use the cobot's power and force limiting, and keep
people out of the cell while it runs. A person writes and approves the risk assessment.

**Data.** `poc/POC-A05-transfer/data/<date>.jsonl` (cntctl `robot` and `faults` streams).

## POC-A06: closed loop against a designed grid, in silico

| | |
|---|---|
| Subsystem | autonomy |
| Status | planned (software only; can run on the runner) |
| Owner | Claude can run it; Rob judges whether the model is fair |
| Traces to | REQ-104 (PR 15), RISK-101 (PR 15) |

- Question: on the growth-kinetics model, does the proposer reach a good forest in fewer runs than a
  10-point space-filling design?
- Hypothesis: within 10 runs, the proposer gets within 5 % of the best achievable height in at least
  80 % of 20 perturbed models, and the grid does so less often.

| Criterion | Limit | Source of the limit |
|---|---|---|
| Fraction of models where the proposer is within 5 % of the optimum by run 10 | ≥ 0.8 | agent-proposed |
| Same fraction for the 10-point design | lower than the proposer's | RISK-101's mitigation |

**Method.** `run_campaign` with `GPProposer` against a Latin hypercube, over 20 seeds with the
`GrowthTruth` parameters perturbed ±20 %. A refuted prediction still counts as information.

**Caveat.** The model is ours. A pass shows the loop's logic works, not that it beats a scientist on
real forests.
