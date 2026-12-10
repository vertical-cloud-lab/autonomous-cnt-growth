# Proof-of-concept plan: safety system (POC-901 to POC-906)

Status (2026-12-09): **planned; nothing run.** Plans drafted by the agent (issue 25). Every
criterion is `agent-proposed` until Sterling, Rob or BYU EHS accepts it.

**No POC here uses flammable gas.** Each one tests a safety function with inert gas, a non-flammable
test mixture or smoke. These are the hazards the functions exist to control. This file follows the
skill's template (`.claude/skills/proof-of-concept-tests/templates/poc-plan.md`). The integration
pass can split it into `poc/POC-9nn-<slug>/` folders; it lives here so the parallel branches merge
cleanly.

## Ranking: which decisions need a test

| Decision | Cost to reverse | Uncertainty | Test |
|---|---|---|---|
| One catalytic detector type (hydrogen setting) covers both hydrogen and ethylene | medium (detectors, mounts, wiring, set points) | high: ethylene response on the hydrogen setting not found in a public datasheet | **POC-901** |
| Hardwired chain closes the flammable valves within 1 s, and planted single faults block reset | medium to high once the panel is built and listed | medium: datasheet times exist, but not for the whole chain with real tubing | **POC-902** |
| Purge length (5 volumes, about 22 min at 1 slpm) reaches 1 % O2 | low in hardware, but it sets every run's length (two purges a run) | medium: the 1.5 mixing factor is a guess | **POC-903** |
| An automated pressure-decay test closes the gap below what the exhaust detectors can see (17 slpm hydrogen warn at 150 cfm) | low | high: no data for this manifold | **POC-904** |
| 150 cfm enclosure exhaust captures a leak and keeps the enclosure negative | high: sets duct size and the request to BYU facilities | medium | **POC-905** |
| Unloading and tube cleaning need the HEPA enclosure (SF28); which PPE | medium | high: no exposure data for this process | **POC-906** |
| Orifice sizes (0.004 in. hydrogen, 0.006 in. ethylene) | low (supplier option) | low: choked-flow physics, a checked method (`safety_calcs.py`) | none; calculation |
| Gas cabinet, E-stops, safety controller, contactors | low to medium | low: listed products used as listed | none; datasheets and listing |

## POC-901: detector response to hydrogen and ethylene

| | |
|---|---|
| Subsystem | gas handling and safety |
| Status | planned |
| Owner | to be named (a trained student with Rob's group); plan drafted by the agent, 2026-12-09 |
| Traces to | REQ-906, REQ-904, RISK-901, RISK-902 |

**Decision.** Does one detector model on its hydrogen setting (SF13) cover both flammable gases?
- On pass: keep three of SF13 and set the trip so that it fires at 25 % of the LFL of whichever gas
  the detector reads less sensitively.
- On fail: add an ethylene-set detector at the enclosure and the cabinet (about $1,200), or move to
  an infrared or multi-gas head.

**Question.** What does the detector read for 50 % LFL hydrogen and 50 % LFL ethylene?
**Hypothesis.** The ethylene response factor *r* (reading divided by true % LFL) on the hydrogen
setting lies between 0.5 and 2.

| Criterion | Limit | Source |
|---|---|---|
| 2 % H2 in N2 (50 % LFL): both relays close | within 30 s, 3 of 3 | agent-proposed; confirm against the GD-6 manual |
| 1.35 % C2H4 (50 % LFL): response factor *r* | 0.5 ≤ *r* ≤ 2 | agent-proposed |
| Zero after exposure | back within 3 % LFL in 5 min | agent-proposed |

**Setup.** One SF13 detector, the maker's calibration cup and regulator, SF14 and SF15 test gases, a
24 V supply and a multimeter on the 4-20 mA output. About $1,000 in parts that the build reuses; one
day.

**Method.**
1. Warm the detector up per the manual.
2. Apply clean air and record zero.
3. Apply each gas at the manual's flow for 2 min and record the 4-20 mA output once a second.
4. Return to air.

Three repeats per gas, alternating the order.

**Safety.** Both mixtures are below their LFL. Small cylinders under pressure: pressure hazard,
slight, A, level I. Hand-tight regulator.

**Data.** `data/<date>_<gas>_<run>.csv`. The analysis computes *r*, T90 and the zero offset.

## POC-902: interlock timing and single faults on the bench

| | |
|---|---|
| Subsystem | gas handling and safety, control |
| Status | planned |
| Owner | to be named; plan drafted by the agent, 2026-12-09 |
| Traces to | REQ-903, REQ-904, REQ-921, RISK-901, RISK-920 |

**Decision.** The controller, contactors and valve choice (SF1 to SF4, SF9, SF10, SF24) before the
panel is built and field evaluated.
- On fail: change the valve, or drive it from its own safety output.

**Hypothesis.** Any trip input lost → both flammable valves closed in 0.3 s or less:
- controller response 10 to 50 ms;
- contactor drop-out 20 to 50 ms;
- valve closing 50 to 150 ms;

all to confirm against the datasheets.

| Criterion | Limit | Source |
|---|---|---|
| Input lost to valve closed (downstream pressure falling), each trip input | ≤ 1 s, 10 of 10 | REQ-903 |
| Planted faults: welded contactor (mirror contact jumpered), one E-stop channel shorted, detector relay wire cut | each detected, reset refused, 3 of 3 | agent-proposed |
| Power cut mid-"run" | valves closed, purge valve open, reset needed | REQ-921 |

**Setup.**
- The panel parts from the BOM.
- Two SF24 valves on nitrogen at 30 psig, with a pressure transducer downstream.
- A small fan box for the SF19 switch.
- A USB DAQ logging inputs, mirror contacts and pressure at 1 kHz.

About $3,500 in parts the build reuses; two days. Nitrogen only; no heat.

**Method.**
1. Drop each input in turn, 10 times each, and log the timing.
2. Plant each fault and try to reset.
3. Cut mains mid-sequence.

Run the control task's chain model (`control/cntctl/interlocks.py`) on the same input sequence and
compare its predicted outputs with the logged ones.

**Safety.** 24 VDC, plus 120 VAC on the supply input: shock, serious, A, level I with an enclosed
panel. Nitrogen at 30 psig: pressure, slight, A, level I.

**Data.** `data/<date>_<input>_<n>.csv`. The analysis gives timing statistics and pass/fail per
input.

## POC-903: purge to 1 % oxygen in a real tube

| | |
|---|---|
| Subsystem | growth, gas handling and safety |
| Status | planned |
| Owner | to be named, in Rob's lab; plan drafted by the agent, 2026-12-09 |
| Traces to | REQ-905, RISK-903 |

**Decision.** The purge volume count and time in every recipe, and whether an inline O2 sensor at
the reactor exhaust is needed for every run (or only at commissioning).

**Hypothesis.** In the 4.31 L the purge calculation now uses (a 60.2 mm ID, 1.41 m equivalent tube at the
growth cell's CF cross bore plus 0.3 L of lines, which covers the growth module's 2.95 L; DEC-983, IF-12),
O2 at the exhaust falls below 1 % after about 4.6 volume changes. That is ln(20.9/1) = 3.04 ideal changes
times a mixing factor of 1.5, which takes 19.7 min at 1 slpm argon (`safety_calcs.py`). REQ-905's 5
volumes (21.6 min) adds a small margin. It was 10.9 min for the 2.38 L hot-wall tube first assumed.

| Criterion | Limit | Source |
|---|---|---|
| O2 at the exhaust at the recipe's purge time | ≤ 1 % at 19.7 min, room temperature and at 775 °C, 3 of 3 each | REQ-905 |
| Time to 1 % against the calculation | within ±50 % of 19.7 min | agent-proposed |

**Setup.**
- An existing tube furnace in Rob's group, running argon only.
- A borrowed or bought flow-through O2 sensor at the exhaust (0 to 25 %, resolution 0.1 %).
- A stopwatch, or the sensor's log.

Under $600 if the sensor is bought; half a day.

**Method.**
1. Fill the tube with air.
2. Start the argon at 1 slpm.
3. Log O2 every second to below 0.5 %.

Three repeats cold and three at 775 °C.

**Safety.** Hot surfaces (elevated temperature, moderate, C, level I with guards and gloves). Argon
vents through the existing exhaust (O2 deficiency, serious, A, level I). No flammable gas.

## POC-904: pressure-decay leak test sensitivity

| | |
|---|---|
| Subsystem | gas handling and safety |
| Status | planned |
| Owner | to be named; plan drafted by the agent, 2026-12-09 |
| Traces to | REQ-907, RISK-901, RISK-902 |

**Decision.** Does the automated pressure-decay test (≤ 1 % drop in 15 min) find the small leaks
that the exhaust-stream detectors cannot?
- At 150 cfm, the detectors see hydrogen leaks only from 17 slpm (warn) and 42.5 slpm (trip).
- On fail: switch the start-up check to a helium sniff test, or test at a higher pressure.

**Hypothesis.** A 0.5 L manifold at 30 psig holds about 1.5 standard L, so a 1 % drop in 15 min
corresponds to about 1 sccm. The test should flag a 1 sccm leak and pass a sealed manifold.

| Criterion | Limit | Source |
|---|---|---|
| Planted 1 sccm leak (needle valve, set with a flow meter) | flagged, 3 of 3 | agent-proposed |
| Sealed manifold | passes, 3 of 3, with temperature correction | agent-proposed |

**Setup.**
- A stainless manifold mock-up with the gas task's fittings.
- A 0.1 % FS pressure transducer and a needle valve.
- A thermocouple on the manifold for temperature correction.

About $500; one day. Nitrogen only.

## POC-905: enclosure capture and face velocity

| | |
|---|---|
| Subsystem | gas handling and safety, facility |
| Status | planned |
| Owner | to be named; plan drafted by the agent, 2026-12-09 |
| Traces to | REQ-931, REQ-902, RISK-901, RISK-902 |

**Decision.** The enclosure exhaust rate (150 cfm), the size of the openings, and therefore the duct
request to BYU facilities.

**Hypothesis.** At 150 cfm, the closed enclosure stays negative and captures a release at the
manifold. With a service door open, the face velocity is at least 100 fpm.

| Criterion | Limit | Source |
|---|---|---|
| Smoke released at 3 leak points (manifold, MFC block, tube end) | no visible escape into the room | agent-proposed (ANSI/ASSP Z9.5 practice) |
| Face velocity at an open service door | ≥ 100 fpm average | agent-proposed |
| Closed enclosure | negative to the room | agent-proposed |

**Setup.**
- A full-size cardboard or plywood mock-up of the enclosure from the CAD, with the real openings.
- An inline duct fan and a flow hood or pitot traverse.
- A smoke pencil and a vane anemometer.

About $400; one day.

## POC-906: nanotube exposure during unloading and cleaning

| | |
|---|---|
| Subsystem | robotics, safety |
| Status | planned |
| Owner | BYU EHS industrial hygiene, with Rob's group; plan drafted by the agent, 2026-12-09 |
| Traces to | REQ-919, RISK-908 |

**Decision.** Does the instrument need the HEPA enclosure (SF28) for unloading and tube cleaning, or
is the robot plus the exhausted instrument enclosure enough? And what PPE do people wear?

**Question.** What is the breathing-zone elemental carbon during today's manual unloading, harvesting
and tube cleaning in Rob's lab? This is the worst case the robot replaces.

| Criterion | Limit | Source |
|---|---|---|
| Personal breathing-zone respirable elemental carbon, 8 h TWA | < 1 µg/m3 | NIOSH CIB 65 REL |
| Task-based real-time particle count during unloading | no rise above background that EHS judges significant | EHS judgment |

**Setup.** EHS's sampling pumps and filters (NIOSH Method 5040), a real-time particle counter, and
today's process. Cost to EHS's standard practice; one day.

**Note.** A short task sample may sit below 5040's quantification limit. EHS decides the sampling
time.

**Safety.** This POC measures the hazard. Run it with today's controls plus the PPE EHS sets.
