# POC-IS-01: side-view forest height imaging at growth temperature

| | |
|---|---|
| Subsystem | in-situ characterization |
| Status | planned (plan written 2026-12-09, before any data); dry run on simulated frames done |
| Owner | to be named (Rob's group or Sterling); plan drafted by the agent run for issue 20, 2026-12-09 |
| Traces to | IS-Q1, IS-Q2 (candidate questions, [`../../options.md`](../../options.md) section 1); REQ-IS-01, REQ-IS-02, REQ-IS-03; RISK-IS-01, RISK-IS-02; DEC-IS-001, DEC-IS-003 |

## Decision this de-risks

Whether side-view telecentric imaging (OPT-1) is the instrument's height channel, and therefore
whether the growth reactor must have **two opposed side windows level with the substrate tops**
(a cold-wall chamber, or a hot-wall furnace with a viewing slot). Ports are welded or machined into
the reactor, so the choice is expensive to reverse once the reactor is ordered.

- **Pass:** OPT-1 goes into the instrument as drawn in [`../../cad/model.py`](../../cad/model.py); the
  reactor task gets the window and purge requirements; the POC parts are reused in the instrument.
- **Fail on precision (criterion 1 or 6):** try averaging and a 1.0X lens first; if still failing,
  switch to the through-beam micrometer (OPT-6, Yasuda et al. 2008 reached 1 µm) and keep the camera
  for morphology only.
- **Fail on glow or fouling (3 or 4):** change filters or purge; if fouling stays fast, add a
  shuttered window or a heated window and re-test before the reactor design freezes.

## Question and hypothesis

- **Question:** can a 0.5X telecentric camera with a 470 nm backlight, looking through a window,
  measure the height of three forests at once to 2 µm rms at 1 Hz or faster while the stage is at
  750 to 800 °C, and how quickly does the window foul?
- **Hypothesis:** height noise is 1 to 2 µm rms (simulated frames give 0.6 to 1.1 µm with 1 µm of
  shimmer, [`../../analysis/out/height_selftest.json`](../../analysis/out/height_selftest.json)); the
  470/10 nm filter and KG3 cut the glow at 800 °C to below 1 % of the backlight; with a purge, window
  transmission falls by less than 20 % per run.

## Pass/fail criteria (set before running)

| No. | Criterion | Limit | Source of the limit |
|---|---|---|---|
| 1 | Height noise on a static step target (a 1.000 mm gauge block or a cleaved Si step), stage at 800 °C, gas flowing, 60 s at 1 Hz | ≤ 2 µm rms | REQ-IS-01, agent-proposed |
| 2 | Final in-situ height against the same forest measured after cooling (optical profilometer or SEM side view) | within 2 % or 10 µm, whichever is larger | agent-proposed |
| 3 | Glow: heater at 800 °C, backlight off, filters in | mean signal < 1 % of the backlight-on level | DEC-IS-003; analysis section 2 |
| 4 | Window fouling: transmission of the empty image area after one standard growth | ≥ 80 % of the starting level | RISK-IS-01, agent-proposed |
| 5 | Three substrates in one frame, traces extracted by the script with no manual edits | 3 of 3 substrates in 3 of 3 runs | REQ-IS-02 |
| 6 | Stage drift cancels: static step height while the stage heats from 25 to 800 °C | within ± 2 µm of its room-temperature value | REQ-IS-01; agent-proposed (the stage and mounts expand by tens of µm when heated, which the in-frame reference must cancel) |

## Setup

- **Equipment (existing first):** stage A needs no growth gas: a ceramic or resistive heater able to
  reach 800 °C in argon under a small quartz or steel enclosure with two windows (Rob's lab or a
  BYU shared facility; to be asked). Stage B is a growth run in a reactor that has, or can be given,
  side optical access: Rob's existing CVD setup if it can (open question for Rob), otherwise the first
  growth test waits for the instrument's reactor.
- **Parts to get:** [`../../bom.csv`](../../bom.csv) lines C1 to C9 (lens, camera, backlight and
  supply, filters, KG3, filter adapters, rail and mounts). All are reused in the instrument.
- **Estimated cost and time:** $3.2k to $3.6k for lines C1 to C9 (list prices plus estimates; the viewports, C10, come only if the test enclosure needs them); 2 days of setup,
  1 day for stage A, 3 growth runs for stage B, 1 day of analysis.

## Method

1. Stage A, room temperature: image the step target through the window; calibrate the pixel scale
   with a stage micrometer (Edmund or Thorlabs graticule, borrowed); record 60 s at 1 Hz.
2. Stage A, hot: heat the stage to 500, 650 and 800 °C in argon; at each, 60 s at 1 Hz with the
   backlight on, then 10 s with it off (criterion 3). Record the step height through the whole ramp
   (criterion 6).
3. Stage B: three substrates with the same catalyst but different thickness (Rob's choice), one
   standard growth; frames at 1 Hz for the whole run, full frames every 10 s.
4. After cooling: measure each forest's height ex situ (criterion 2); log the window transmission
   from the empty image area before and after (criterion 4).

Repeats: 3 runs in stage B. Held constant: lens aperture (f/8), exposure, backlight current, purge flow,
camera position (locked on the rail).

## Safety

| Hazard (BYU checklist category) | Consequence | Probability (A–E) | BYU level (I/II/III) | Control |
|---|---|---|---|---|
| Hot surfaces (heater at 800 °C; windows and flanges warm) | burns | C | II | enclosure; thermocouple interlock on the heater supply; signage; gloves; optics mounted off the enclosure (standoff checked in CAD) |
| Flammable gas, stage B only (ethylene, hydrogen) | fire or explosion | D | III | only in a reactor that already has an approved SOP and interlocks; the camera parts stay outside the gas boundary; leak check after mounting any window |
| Light (470 nm LED backlight) | glare | D | I | no laser in this test; do not look into the collimated beam |
| Electrical (24 V supply, heater supply) | shock | D | I to II | heater supply per the lab's existing setup; 24 V class 2 supply for the backlight |

A person approves the lab SOP before stage A (hot surfaces) and before stage B (flammable gas):
not yet approved; to be recorded here with the name, date and link.

## Data and analysis

- Raw data: `data/<YYYY-MM-DD>_<run>/frames/*.png` (16-bit), `meta.yaml` (stage temperature, flows,
  exposure, lens aperture, backlight current, timestamps on the instrument's clock).
- Analysis: [`../../analysis/height_from_image.py`](../../analysis/height_from_image.py) (`measure()`),
  the same code the self-test runs on simulated frames; a short `analyze.py` will compute criteria 1
  to 6 from the real frames and write `results.md` and plots.

## Dry run (simulated frames, not evidence)

`python ../../analysis/height_from_image.py selftest` draws frames with known heights (0, 1.2345 and
4.5678 mm), forest-top roughness of 3 µm, 1 µm of shimmer and 1 µm of vibration, and measures them:
rms error 0.6 to 1.1 µm; a 40 µm stage drift cancels against the stage top in the gaps; with 8 µm
of shimmer the error rises to 2.7 to 4.5 µm and the test fails, as it should. The shimmer and
roughness are assumptions, which is what this POC measures.

## Results (after running)

**What we learned:** not run yet.

| Criterion | Limit | Result | Pass/fail |
|---|---|---|---|
| 1 to 6 | as above | | |

Updated in the same pull request: (after the run) DEC-IS-001, REQ-IS-01 source, RISK-IS-01 and
RISK-IS-02 status, `cad/model.py` if the window or purge changes.
