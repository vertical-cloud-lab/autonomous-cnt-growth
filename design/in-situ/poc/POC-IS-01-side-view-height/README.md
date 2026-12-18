# POC-IS-01: side-view forest height imaging at growth temperature

| | |
|---|---|
| Subsystem | in-situ characterization |
| Status | planned (plan written 2026-12-09, before any data); dry run on simulated frames done; stage T (Rob's tube furnace) added 2026-12-15 |
| Owner | to be named (Rob's group or Sterling); plan drafted by the agent run for issue 20, 2026-12-09 |
| Traces to | IS-Q1, IS-Q2 (candidate questions, [`../../options.md`](../../options.md) section 1); REQ-401, REQ-402, REQ-403; RISK-401, RISK-402, RISK-341; DEC-401, DEC-403, DEC-340 |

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
| 1 | Height noise on a static step target (a 1.000 mm gauge block or a cleaved Si step), stage at 800 °C, gas flowing, 60 s at 1 Hz | ≤ 2 µm rms | REQ-401, agent-proposed |
| 2 | Final in-situ height against the same forest measured after cooling (optical profilometer or SEM side view) | within 2 % or 10 µm, whichever is larger | agent-proposed |
| 3 | Glow: heater at 800 °C, backlight off, filters in | mean signal < 1 % of the backlight-on level | DEC-403; analysis section 2 |
| 4 | Window fouling: transmission of the empty image area after one standard growth | ≥ 80 % of the starting level | RISK-401, agent-proposed |
| 5 | Three substrates in one frame, traces extracted by the script with no manual edits | 3 of 3 substrates in 3 of 3 runs | REQ-402 |
| 6 | Stage drift cancels: static step height while the stage heats from 25 to 800 °C | within ± 2 µm of its room-temperature value | REQ-401; agent-proposed (the stage and mounts expand by tens of µm when heated, which the in-frame reference must cancel) |

## Setup

- **Equipment (existing first):** stage A needs no growth gas: a ceramic or resistive heater able to
  reach 800 °C in argon under a small quartz or steel enclosure with two windows (Rob's lab or a
  BYU shared facility; to be asked). Stage B is a growth run in a reactor that has, or can be given,
  side optical access: Rob's existing CVD setup if it can (open question for Rob), otherwise the first
  growth test waits for the instrument's reactor.
- **Parts to get:** [`../../bom.csv`](../../bom.csv) lines C1 to C9 (lens, camera, backlight and
  supply, filters, KG3, filter adapters, rail and mounts). All are reused in the instrument.
- **Estimated cost and time:** $3.7k to $4.1k for lines C1 to C9 (list prices plus estimates; the viewports, C10, come only if the test enclosure needs them); 2 days of setup,
  1 day for stage A, 3 growth runs for stage B, 1 day of analysis.

### Stage T: in Rob's tube furnace, now (added 2026-12-15, issue 84)

The cold-wall study ([`research/edison/2026-12-15-cold-vs-hot-wall/README.md`](../../../../research/edison/2026-12-15-cold-vs-hot-wall/README.md),
section 5, point 4) and DEC-340 (agent-proposed: a hot-wall tube as the baseline) make the hot-wall case the one
to test first. Stage T runs in the furnace BYU already grows forests in, so it gives the hot-wall height
precision, glow and fouling numbers without buying a reactor. It replaces stage B's "a reactor with side access"
for the first growth runs. Option C's design (`design/growth/options/imaging-and-fouling.md`) uses these numbers
for its slot, flat window and burn-out interval.

- **T1, axial view, no change to the furnace (first):** put a fused-silica window on the tube's downstream end,
  on the run of a tee, so the exhaust leaves through the branch. The camera looks along the tube axis at the
  coupon's downstream edge, and the backlight shines through a second window on the upstream end, with the gas
  inlet moved to a side port. The forest's side face then shows as a shadow, as in Robofurnace (2 Hz, 635 mm
  working distance, 20 um resolution). C1's 173 mm working distance does not reach the middle of a 1 ft heated
  zone from the tube end, so T1 needs a borrowed long-distance lens. Its first bar is Robofurnace's 20 um, not
  REQ-401's 2 um.
- **T2, side view at the end of the zone (if Rob agrees):** cut a 16 mm notch in the furnace's removable end plug
  (a ceramic-fiber consumable, not the furnace body) and set the coupon just inside the heated zone, where C1 can
  see it through the tube wall. A thermocouple beside the coupon records how much cooler it is there. This tests
  REQ-401's 2 um through a curved quartz wall at a lower temperature.
- **T3, a slot (only with Rob's and the maker's approval):** the In 2011 arrangement. If the furnace is a split
  type, a gap at the split plane would be reversible. Exposed insulation and higher shell temperatures need a
  safety review first. Not planned until T1 and T2 report.

| No. | Criterion (stage T) | Limit | Source of the limit |
|---|---|---|---|
| T-a | Height noise on a static target in the hot tube, 60 s at 1 Hz | T1: 20 um rms or better; T2: 2 um rms or better | Robofurnace (T1); REQ-401 (T2) |
| T-b | Glow, backlight off, filters in, zone at 750 C | under 1 % of the backlight-on signal | criterion 3 |
| T-c | Hot-wall fouling: backlight transmission through the tube (or end window) after one standard growth | 80 % or more of its starting value | criterion 4, RISK-341 |
| T-d | Burn-out recovery: transmission after 10 min of dry air at 800 C, empty tube, purged before and after | 95 % or more of the clean value | agent-proposed (`imaging-and-fouling.md`) |
| T-e | Number of growths before T-c's 80 % is reached, with no burn-out | recorded; sets option C's burn-out interval | RISK-341 |

**Extra parts for T1:** two KF25 or KF40 fused-silica viewports and a tee to match Rob's tube fittings (Lesker,
about $300 to $600, agent estimate), and a borrowed long-distance lens. T2 needs only a spare end plug. **Time:**
1 day to fit T1, then the same three growths as stage B. **Safety:** Rob's existing furnace SOP. The end window
sits on the tee's run, 150 mm or more from the heated zone. The exhaust leaves through the branch. The fittings
are leak-checked after mounting. A burn-out (T-d) needs an air valve interlocked against hydrogen and ethylene,
with an argon purge before and after, approved in the SOP before it is run.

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

| Hazard (BYU checklist category) | Consequence | Probability (A to E) | BYU level (I/II/III) | Control |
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
roughness are assumptions; this POC measures them.

## Results (after running)

**What we learned:** not run yet.

| Criterion | Limit | Result | Pass/fail |
|---|---|---|---|
| 1 to 6 | as above | | |

Updated in the same pull request: (after the run) DEC-401, REQ-401 source, RISK-401 and
RISK-402 status, `cad/model.py` if the window or purge changes.
