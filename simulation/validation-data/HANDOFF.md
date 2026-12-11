# Hand-offs from Run 10 (validation data) to the integration pass

Run 10 edits only `simulation/validation-data/`. Changes elsewhere are listed here for the integration
pass, each with the target file, the exact change and the reason. All are agent-proposed until Rob or
Sterling decides. Each reason points to a dataset in this folder and to the line in
[`VERIFICATION.md`](VERIFICATION.md) where the value was re-read.

## H1. Viewport (G17): the maker's ramp and radiation limits

- **Targets:**
  - `requirements/requirements.yaml`: a new requirement after REQ-913 (or a clause in REQ-401).
  - `requirements/risks.csv`: a new risk next to RISK-303 and RISK-401.
  - `design/growth/bom.csv`: G17 notes.
- **Change:**
  - New requirement: "The CF Kodial viewport (G17) stays at or below 350 C, its temperature changes
    by no more than 2 C/min (Lesker: 2-3 C/min), and no hot surface views it directly without a
    shield or shutter, in every growth recipe, in the thermal model and then in a measured run."
  - G17 notes: add "Lesker: bake to 350 C at no more than 2-3 C/min; no direct thermal radiation".
  - New risk: "thermal shock cracks the viewport during a 100 C/min stage ramp", with the shield or
    shutter as the mitigation and Run 1 as the check.
- **Reason:** Lesker's VPZL-450 part page says "Bakeout to 350°C (heating rate should not exceed 2-3°
  per minute)". Its CF Kodial page says "no viewport is exposed to a temperature ramp of greater than
  2-3°C per minute, and ... no viewport be exposed to direct thermal radiation" (read 2026-12-11; see
  `thermal/part_ratings_compiled.csv`).
  - REQ-301 asks for 100 C/min or faster at the substrate.
  - The model puts the window 92 mm from the heater, and the height camera (REQ-401) looks through it
    at the forest beside the heater.
  - What matters is the glass's own temperature history, not the heater's. That is a Run 1 output.
    No requirement or risk carries the limit yet.
- **Other makers (cross-check, read 2026-12-11):** the limits differ by maker and glass, so the
  requirement should name the part that is bought.

  | Maker, sheet | Window | Maximum bake | Ramp limit | Where |
  |---|---|---|---|---|
  | Lesker, VPZL-450 part page and CF Kodial page | Kodial (borosilicate) | 350 C | 2-3 C/min; no direct thermal radiation | part page Notes |
  | Accu-Glass, viewport precautions (2022-02-01) | Corning 7056 | 250 C (200 C fused silica, 350 C sapphire) | 10 C/min | 1 p. |
  | INFICON, DN 16 to DN 160 CF-F datasheet | kodial glass | 400 C; 1 bar maximum at 400 C | none stated | Specifications table, p. 2 |
  | MDC, Zero Profile 7056 page | Corning 7056 | not given on the page | not given | drawings need an account |

  The Lesker limit (2-3 C/min) is the strictest and belongs to the part in the BOM, so it stays the
  design value. A window that tolerates a faster ramp (Accu-Glass's 10 C/min) would ease the shutter
  requirement but would not remove it, because a 100 C/min stage ramp is still ten times faster.

## H2. Stage feedthrough flange (G12): 250 C

- **Target:** none beyond a check. `design/growth/bom.csv` G12 already says "250 C max".
- **Reason:** Accu-Glass's page for 15D-4TC2P-450 says "Max. Bake Temperature: 250ºC" and "Max.
  Operating Temperature: 250ºC". The "-450" is the 4.50 in. flange size.
  - The flange carries the stage posts at r = 23 mm, so Run 1's model should report the flange's peak
    temperature against 250 C at 950 C on the heater.
  - That limit would belong in REQ-913's list of rated parts.

## H3. REQ-515: the SMPW connector's 180 C, and the 260 C HMPW alternative

- **Target:**
  - `requirements/requirements.yaml` REQ-515.
  - The BOM line that carries SMPW-K-F.
  - Change these only if Run 1 puts the plug within about 20 C of 180 C.
- **Change:** SMPW-K-F becomes HMPW-K-F (same family, liquid crystal polymer body), and REQ-515's
  180 C becomes 260 C.
- **Reason:** Omega's spec sheet (p. 1) rates SMPW (glass-filled nylon) at -29 to 180 C, with "Minor
  discoloration ... between 150°C (302°F) and 180°C" and electrical properties unaffected. It rates
  HMPW (liquid crystal polymer) at -29 to 260 C. See `thermal/lab-browser-values.md`.

## H4. REQ-302 and overview 7a conflict 1: the furnace is not 200 mm at the set point

- **Targets:**
  - `docs/overview.md` section 7a, item 1.
  - `requirements/requirements.yaml` REQ-302 (its verification text).
- **Change:** in 7a item 1, after "heats 200 mm of the 20.5 mm ID TQ25D1000 tube", add: "MTI's own
  profile (digitized, `simulation/validation-data/furnace/`) is within +/-2 C of the center over only
  60 mm at 600 C, and 3.5 to 5.4 % below the center at the ends of the 200 mm zone. So the residence
  at the set point is shorter than the 0.71 to 0.88 s computed over 200 mm."
  - Add to REQ-302's verification: "with the gas temperature measured in the tube, since the control
    thermocouple can read about 35 C away from the gas (Hart 2006)".
- **Reason:**
  - `furnace/mti_otf1200xs_temperature_profile.csv` gives MTI's measured profile at about 600 and
    445 C.
  - `furnace/furnace_setpoint_offsets.csv` gives Hart's in-tube temperature against the control
    thermocouple: about 35 C in a 22 mm tube and 70 C in a 45 mm tube (thesis p. 234), and "750 C on
    the furnace controller is more exactly 785 C at the sample" (p. 236).
  - Run 2 and Run 3 should use the profile shape, scaled to the set point, rather than a flat 200 mm.
    The scaling is an assumption: MTI gives the profile at 600 C and below only.

## H5. REQ-301: calibrate the substrate temperature with the preheat on

- **Target:** `requirements/requirements.yaml` REQ-301 (verification) and POC-301's README.
- **Change:** "The substrate calibration is repeated at each preheat set point (off, and 650 to 1000
  C), because gas from the preheater heats the substrate."
- **Reason:** Nessim's thesis (MIT 2009, Fig. 8.1, p. 190; re-read in `VERIFICATION.md`) varied the
  preheat zones from off to 770 C with the growth zone held at 475 C. The thermocouple behind the
  samples rose from 414 to 511 C.
  - That furnace was one tube, so the effect there is an upper bound.
  - Meshot et al. (ACS Nano 2009) cooled the gas to near room temperature before their cold-wall
    chamber (wall at most 70 C).
  - This instrument's cell sits between those two cases, so the size of the effect is an open number
    for Run 2.

## H6. Vibration criteria for the imaging and mechanical stations

- **Targets:**
  - `docs/interfaces.md`: IF-08 (the room), as an added line.
  - Or a new requirement for the site floor.
- **Change:** "The floor under the at-line compression station meets VC-C (12.5 um/s rms, one-third
  octave bands from 1 to 80 Hz) or better, or the station carries isolation that reaches it. The
  growth bench's height camera needs VC-A (50 um/s)."
- **Reason:** `vibration/amick2005_vibration_criteria.csv` (Amick et al. 2005, Tables 1 to 3).
  - Mapping each requirement's resolution to a curve's "detail size" is agent-derived, and Run 4
    should check it with the frame's transfer functions:
    - REQ-401's 2 um falls between VC-A (8 um detail size) and VC-B (3 um).
    - REQ-505's 0.2 um falls between VC-C (1-3 um) and VC-D (0.1-0.3 um).
  - BYU has no site survey in this repo, so the room question (overview 7a item 5) should ask for one.

## H7. Where other runs should read from

No file outside this folder needs changing for this. The runs that write their own validation data
should cite or reuse these files rather than re-digitize the same figures:

- Run 3 (`simulation/gas-chemistry/`): `gas-chemistry/Norinaga2008_*`, `Norinaga2007_*`,
  `Viteri2025_*`, `Meshot2009_growth_vs_preheat.csv` and `Nessim2009thesis_*`.
  Run 3's own digitizations of Meshot 2009 Fig. 8 and Norinaga 2008 Figs. 2 and 5 agree with these
  within two combined reading uncertainties (224 pairs; `verification/cross_check_other_runs.md`).
- Run 6 (`simulation/forest-mechanics/`): `forest-mechanics/`.
- Run 7 (`simulation/infiltration/`): `infiltration/`, especially the Sypherd matrix and its
  label-transposition note.
- Run 9 (`simulation/mesoscale/`): `growth/` adds in-situ curves that Run 9's own set lacks (Hart
  2006: 20 runs; Plata 2009; Meshot 2008; Bedewy 2009) and BYU's baseline growth. Where both runs
  digitized the same figure (Li 2016 Figs. 3a and 8, Meshot 2020 Fig. 6b), the values agree within
  the reading uncertainty: [`verification/cross_check_other_runs.md`](verification/cross_check_other_runs.md).
  Pathak 2013's recovery is reported two ways: Run 9's file gives the plateau value and this
  folder the post-densification value.

- Run 1 (`simulation/thermal-fea/`): `thermal/`. Where both runs transcribed the same source (Kim
  1975, NIST alumina, Heraeus, SCHOTT and Corning glass, CoorsTek AD-96, Ho 1972 and JANAF copper,
  CDA C10100, the NIST 6061 fits), all 64 values agree within 1 %
  ([`verification/cross_check_run1_properties.md`](verification/cross_check_run1_properties.md));
  see H12 for the inputs that do not.
- Runs 2, 4 and 5: their own readings of the MTI chart, Amick 2005 and the HeatWave 102746 drawing
  agree with `furnace/mti_otf1200xs_temperature_profile.csv`, `vibration/amick2005_vibration_criteria.csv`
  and `thermal/part_ratings_compiled.csv` (all values identical, or within 1.2 C for the traced
  furnace curve; `verification/cross_check_other_runs.md`).

`check_datasets.py` and `SCHEMA.md` could become the shared format for every run's validation data.

## H8. REQ-401: 1 Hz covers every published growth curve, with little margin on the fastest stops

- **Targets:** `requirements/requirements.yaml`, REQ-401 `source` (no change to the statement).
- **Change:** add "Checked against 36 published in-situ height curves and Meshot 2009's table
  (`simulation/validation-data/synthesis/out/requirement_checks.md`, table A)", with the numbers below.
- **Reason:** from [`synthesis/out/requirement_checks.md`](synthesis/out/requirement_checks.md), table A
  (agent-derived arithmetic on the digitized curves):
  - The shortest published growth is about 24 s (Meshot 2009, Ts/Tp 875/1120 C: 18.9 um/s to
    0.45 mm). At 1 Hz that is 24 frames, above REQ-401's floor of 10 samples per catalyst lifetime.
  - The fastest natural stop (80 to 98 % of the terminal height) takes 16 s (Meshot 2008, Tp
    1120 C), so 16 frames at 1 Hz. Stops forced by cutting the gas or cooling the substrate take 12
    to 27 s (Bedewy 2009). The digitized traces are sampled every 2 to 3 s, so a sharper true stop
    would not show in them.
  - The fastest rate in any digitized curve is 13.2 um/s (Plata 2009, preheat 1200 C), and the
    fastest tabulated average is 18.9 um/s (Meshot 2009, 875/1120 C), so the top moves at most about
    20 um between frames. (An earlier 19.9 um/s for the Meshot 2008 Tp 1120 C trace came from
    the trace following the edge of an overlapping curve; it was removed after the batch 4 recheck.)
  - 2 um is under 1 % of every published terminal height except the shortest Hart 2006 forest
    (109 um: 1.8 %). For forests under 200 um, the 2 um floor is coarser than the "1 % of final
    height" basis in REQ-401's source.
- **Suggestion (for Rob):** keep 1 Hz as the requirement. If the camera can log at 5 Hz or more at
  no extra cost, do so during the last minutes of growth, because the termination question (SQ-01)
  and the lifetime question (SQ-03) are decided by the shape of the stop.

## H9. REQ-302: the published preheat effects used about 0.1 s, not 1 s, of residence

- **Targets:** `requirements/requirements.yaml`, REQ-302 (statement and `result_note`); Run 3's plan.
- **Change:**
  - Replace "with at least 1 s residence at the BYU flow of 1200 sccm" with a clause that the preheat
    set point must span the published optimum for the residence the chosen tube gives. Run 3 checks
    it with its mechanism: the MTI tube's 0.71 to 0.88 s must reach, inside off to 1000 C, the
    ethylene conversion that the heated-pipe studies got at 920 to 1020 C in about 0.1 s.
  - Add a control tolerance: hold the preheat within 5 C of set point.
- **Reason:** [`synthesis/out/requirement_checks.md`](synthesis/out/requirement_checks.md), table B,
  and [`synthesis/out/preheat_effect.png`](synthesis/out/preheat_effect.png):
  - The tallest forests in the heated-pipe studies came at Tp 920 C (Plata 2009, about 130 ms
    transit) and 980 to 1020 C (Meshot 2009, under 0.1 s; Meshot 2008 at its lowest tested Tp,
    1010 C). Hart 2006's heated pipe reached about 1000 C in about 0.1 s.
  - Nessim 2009's three-zone furnace, with a longer residence (not stated; about 0.8 s per 10 cm of
    heated length, agent-derived), peaked at 750 C.
  - So 0.7 to 0.9 s at up to 1000 C is more thermal treatment than the heated-pipe studies used,
    not less. REQ-302's "not met on paper" result rests on a 1 s floor that the literature does not
    need. Whether it over-treats near 1000 C is Run 3's question.
  - Above the optimum the terminal height falls by 0.5 to 1.2 % per C (Meshot 2008, Ts 825 C: 1.53 mm
    at 1010 C to 0.55 mm at 1120 C). Holding the preheat within 5 C keeps that under about 6 %, well
    inside the 15 % run-to-run height spread of the best automated system (Oliver 2013, n = 26).
  - The growth rate changes 1.8 to 22 times across each study's preheat range.

## H10. Forces in REQ-501 and REQ-505 against published buckling stresses: which punch where

- **Targets:** `requirements/requirements.yaml`, REQ-504 `result_note` and REQ-501 `source`; Run 6's
  plan.
- **Change:**
  - REQ-504 note: "In situ (1 N), use the 0.1 to 1 mm punches. The 2 mm punch reaches only 0.32 MPa
    at 1 N, below most published first-buckle stresses, so it is for the at-line station (10 N)."
  - REQ-501 source: add the published stress range below and the punch it implies.
- **Reason:** [`synthesis/out/requirement_checks.md`](synthesis/out/requirement_checks.md), table C:
  - Published first-buckle, plateau and peak stresses of as-grown forests here are 0.225 to 1.3 MPa
    (Pathak 2013, Abadi 2012 and 2013, Poelma 2014). At 1 N a 1 mm punch reaches 1.27 MPa, a 0.5 mm
    punch 5.1 MPa, and a 2 mm punch 0.32 MPa.
  - A dense forest (0.225 g/cm3, Bhowmick 2018) first buckles at 27.2 MPa at 25 C and 6.3 MPa at
    750 C. In situ at 1 N that needs the 0.1 mm punch at room temperature (0.21 N) and 0.25 mm or
    smaller at 750 C (0.31 N). At-line, 10 N with the 0.5 mm punch reaches 51 MPa.
  - At the low end, the softest published forest (1.7 MPa, Cebeci 2014, 1 vol. %) gives 0.13 mN at
    1 % strain under the 0.1 mm punch: under three times REQ-501's 0.05 mN resolution. Moduli of the
    softest forests need the 0.25 mm punch or larger (0.83 mN or more).
  - These stresses come from five sources, mostly micropillars tested in an SEM. Run 6 should treat
    them as a range to cover, not as this instrument's forests.

## H11. REQ-404: 10 ug holds at the growth peak; the stop and the first minute need more

- **Targets:** `requirements/requirements.yaml`, REQ-404 (statement conditions and `source`), RISK-403,
  and the POC-IS-02 plan.
- **Change:**
  - REQ-404: add "at constant total flow and gas composition, with the balance tared at the full
    flow and a blank run (no catalyst, same gas program) subtracted".
  - Add a note or a sub-requirement for the gas-switch transient: the offset when ethylene goes in at
    constant total flow, and the time it takes to settle.
  - POC-IS-02: measure three things with a dummy substrate at 750 C and about 650 sccm:
    (a) the 1-sigma noise of 10 s averages over 10 min;
    (b) the drift;
    (c) the amplitude and settling time of the ethylene switch.
- **Reason:** from [`growth/gravimetric_README.md`](growth/gravimetric_README.md) and its six
  datasets (the gravimetric helper's extraction; the arithmetic below is agent-derived from the
  digitized Bedewy 2011 Gompertz curve):
  - Signal on 1 cm2, from the cold-wall forest of Bedewy 2011 (Fe/Al2O3, 775 C, C2H4/H2/He
    120/310/180 sccm, the recipe closest to this instrument's):
    - the largest 10 s gain is 133 ug, so 10 ug (1 sigma) gives a signal-to-noise ratio of about 13
      at the peak rate;
    - in the last 50 to 100 s before the plateau the gain is 4.5 to 7.7 ug per 10 s, below the noise.
      The rate decay into termination (SQ-01) is then readable only from fits over 100 s or more:
      with white noise, ten 10 s averages fix a slope to about 0.11 ug/s, against end rates of 0.45 to
      0.77 ug/s;
    - the first 30 s add only 51 ug and the first 60 s 227 ug.
  - Noise evidence, all at lower flows than 650 sccm:
    - laboratory thermobalances resolve 0.1 to 1 ug, with repeatability under 1 ug (Mettler XP1U
      under 0.8 ug);
    - Mettler states a blank-curve reproducibility better than +/-10 ug over a whole temperature
      program at purge flows up to 200 mL/min;
    - a hanging-sample thermobalance at 700 C in 200 N mL/min stayed within one 9.2 ug plot level
      for 47 min, with a drift of about 0.2 ug/min (Martinez Hansen 2021, Fig. II-13).

    No open source states a 1-sigma noise for 10 s averages near 650 sccm over a flat substrate,
    which is why POC-IS-02 has to measure it.
  - Offsets from gas and flow changes are 10 to 180 times the target:
    - +1.77 mg going from 200 to 600 N mL/min of N2;
    - +0.56 mg heating from 700 to 800 C at constant flow;
    - dips of 0.1 to 0.8 mg when the reaction gas goes in at the same total flow, recovering in 0.5
      to 1.2 min (Martinez Hansen 2021, Fig. II-13, Fig. IV-26, Table IV-17).

    Both groups that report these tare at the full reaction flow before every run, and Chen 2013
    subtracts a blank run. Such a dip would hide the first minute of growth, which in Bedewy's forest
    is 0.23 mg/cm2.
- **Suggestion (for Rob):**
  - Keep 10 ug, but state the flow conditions above.
  - Decide how the termination question will read the mass record: a fit over the last 100 s or
    more, a larger sample (2 cm2 doubles the signal), or a 3 ug target.
  - Treat the first minute after the ethylene switch as height-only (REQ-401 and REQ-405) unless
    POC-IS-02 shows the switch transient settles below 10 ug within 10 s.

## H12. Run 1's cell model: two inputs that differ from their named source, and two sensitivity runs

- **Targets:** `simulation/thermal-fea/cell/run.py`, `MAT` and `EPS_CLEAN` (Run 1's folder).
- **Change:**
  - `ss304` cp at 300 K: use 510 J/(kg K) from Kim 1975, the source the comment names, instead of
    477. Or say where 477 comes from: it lies within the 457-510 spread of the sources Run 1 lists.
  - `peek` k: use 0.29 W/(m K) instead of 0.25. That is the current Victrex 450G datasheet (average,
    ISO 22007-4; 0.32 along flow). Or name the edition or method the 0.25 comes from.
  - One run with Run 1's own `alumina_96` conductivity for STEM, BUTTON and ELEMENT. HeatWave's
    drawing says only "all-alumina construction", and the fish-spine beads are 95 %. If the heater
    ceramic is 94-96 %, k is about 25 % below the 99.5 % values used now (24.7 against 32.7 W/(m K)
    at room temperature).
  - One run with alumina emissivity 0.6 instead of 0.45. The only alumina data here, Wade 1959's
    flame-sprayed coating, give 0.57 at 750 C by interpolation; dense ceramic may differ.
- **Reason:** [`verification/cross_check_run1_properties.md`](verification/cross_check_run1_properties.md).
  - All 64 same-source values agree within 1 %, so these two inputs are the only ones that differ
    from the source their comment names.
  - Spreads between different sources, for context: 304 k is -9 % to +7 % (Hust 1984 against Kim
    1975); 6061 k at 20 C is 152 (MIL-HDBK-5J) against 167 W/(m K).
- **Effect:** the cp only changes the warm-up transient. The PEEK k scales the connector's heat leak
  (16 % more). The alumina grade and emissivity set how much heat the heater loses through its stem
  and by radiation, so they move the heater power needed for 750 C.

## H13. REQ-405: the first 5 um need 10 to 20 frames/s on the fast recipes; REQ-403's 6 mm has margin

- **Targets:** `requirements/requirements.yaml`, REQ-405 (statement or a note) and REQ-403 (no change).
- **Change:** REQ-405 states a height resolution but no frame rate, and REQ-401's 1 Hz is too slow for
  the onset on the recipes this instrument is built to study. Either:
  - add a frame rate for the onset, for example "at 20 frames/s or faster from the carbon-source
    switch until the forest is 10 um tall" (only the region of interest at the substrate needs it); or
  - say that REQ-405 resolves height only, and that the onset is timed at 1 Hz.
- **Reason:** [`synthesis/out/requirement_checks.md`](synthesis/out/requirement_checks.md), section D.
  - The early growth rate of the 33 published curves here (mean rate between 2 % and 10 % of the
    terminal height) is 0.05 to 11.1 um/s, median 1.69.
  - At 1 Hz the first 5 um fall in 0.5 to 98 frames, median 3.0; 17 of 33 curves give fewer than 3.
  - The preheated recipes reach 6.6 to 11.1 um/s early: Plata 2009 at 970-1200 C preheat, Meshot 2008
    and Bedewy 2009. Ten frames over their first 5 um need 13 to 22 frames/s.
  - Caveat: the digitized curves cannot resolve 5 um themselves (reading uncertainty 10 to 40 um).
    The early rate is averaged over roughly the first 30 to 370 um, and the estimate assumes growth
    starts at that rate. A slower start gives more frames, so 13 to 22 frames/s is an upper bound.
  - REQ-403: the tallest forest in these datasets is 3.67 mm (Meshot 2009's table; Plata 2009's
    summary gives 3.60 mm), 61 % of the 6 mm range. So 6 mm covers every published forest here with
    a margin of 1.6.

## H14. REQ-311: a 25 % height match needs about 8 runs on each side; G/D needs 1 to 6

- **Targets:** `requirements/requirements.yaml`, REQ-311 (statement or verification method), and the
  plan for the acceptance test that uses it.
- **Change:** state the comparison as the means of n runs on each side, with n given. Eight runs each
  give a 95 % chance of passing when the instrument reproduces BYU's process exactly. Or keep fewer
  runs and widen the tolerance, or use an equivalence test (two one-sided tests) with n stated.
- **Reason:** [`synthesis/out/requirement_checks.md`](synthesis/out/requirement_checks.md), section E.
  - Published run-to-run spread of forest height for one recipe: CV 31 % in a manual tube furnace,
    15 % in an automated one (Oliver 2013, Hart group; [`growth/run_to_run_variation.csv`](growth/run_to_run_variation.csv)).
  - BYU's own manual furnace gave sample-average heights from 224 to 633 um for one recipe
    (Fagergren 2018), a ratio of 2.8.
  - With CVs of 31 % (BYU) and 15 % (instrument), two equal processes pass a 25 % match with this
    probability (normal approximation):

    | Runs on each side | Chance of passing |
    |---|---|
    | 1 | 53 % |
    | 3 | 79 % |
    | 5 | 90 % |
    | 10 | 98 % |

    If both sides spread like the manual furnace, the chances drop to 43 %, 68 %, 80 % and 93 %, and
    a 95 % chance takes 12 runs.
  - **G/D (20 %):** the only published run-to-run G/D spread found is Meshot 2020 Fig. 2e: five
    consecutive wafer runs in an automated cold-wall reactor, with wafer-map means of 12.5, 18.2, 19.3,
    16.9 and 20.0 ([`growth/meshot2020_fig2_serial_wafer_runs.csv`](growth/meshot2020_fig2_serial_wafer_runs.csv),
    vector-extracted; the read-back matches the text).
    - Runs 2 to 5 spread 7 %, so with that spread on both sides one run each passes 95 % of the time.
    - With the first run's drift included (17 %), one run each passes 59 % of the time and a 95 %
      chance takes 6 runs.
    - No manual-furnace G/D spread is published. If BYU's is twice the automated one, as Oliver's
      heights were (my assumption: 15 % against 7 %), one run each passes 77 % of the time and 3
      runs give 95 %.
    - Across each wafer the G/D CV was 14-18 %, so the test should average G/D over a map of spots
      rather than read one spot. A 1 cm2 coupon will vary less than a 4 in. wafer.
    - Add to the acceptance plan: discard or report the first run after a reactor change, since
      Meshot's largest G/D step (12.5 to 18.2) came between runs 1 and 2.

## H15. Run 7's H8 (the forest diffusivity conflict): what the open sources say

- **Targets:** `simulation/infiltration/` (Run 7): `diffusivity_check.py` and its inputs.
- **Change:** refit Kane 2018's diffusivity with the nucleation-site density counted in the same
  thesis, or say why 600 um^-2 is right.
  - Kane's fit used Gamma_CNT = 600 um^-2 (p. 21), but Sec. 2.5 counted 10^4 um^-2 on STEM images
    (p. 13): 17 times more.
  - In Kane's model L^2/D = gamma t, with gamma set by the ratio of dose molecules to adsorption
    sites (pp. 17-18). So the fitted D rises with the assumed site density, and the tortuosity Run 7
    infers from it falls accordingly.
- **Reason:** the three items Run 7 asked for, answered in
  [`infiltration/needs-full-text.md`](infiltration/needs-full-text.md) ("Run 7's requests"):
  - Kane's fit inputs are now rows of
    [`infiltration/kane2018_knudsen_diffusion_in_forest.csv`](infiltration/kane2018_knudsen_diffusion_in_forest.csv):
    Gamma_CNT, the counted density, Gamma_Al2O3 = 3.7 nm^-2, sigma, d, the TMA pressure and the
    printed growth per cycle. The sticking coefficient was already there: 0.003, range 2e-4 to 5e-2.
  - Song 2011 gives no tube count, only an average spacing of about 100-150 nm (p. 30) for 2 nm Fe on
    30 nm alumina. That is 51 to 115 tubes per um^2 with hexagonal packing, which overlaps Noyce's FIB
    counts (70 to 152).
  - Neither Li 2008 (p. 1098) nor Li and Deutschmann 2007 (p. 4978) states the temperature range of
    the C2H4 constants. That needs Becker and Huettinger 1998, behind an Elsevier captcha.


## H16. Run 1's CNT forest layer: cp is 16-21 % low above 800 K; k and emissivity hold

- **Targets:** `simulation/thermal-fea/cell/run.py`, `MAT["forest"]` and `EPS_CLEAN["forest"]` (Run 1's
  folder). None of the three values names a source now.
- **Change:**
  - cp: use graphite's NIST-JANAF values, 714, 1651 and 1895 J/(kg K) at 300, 800 and 1200 K, instead
    of 700, 1300 and 1600 (2 %, 21 % and 16 % low). No open measurement of CNT or forest cp above
    400 K was found; above about 100 K a forest's cp follows graphite's, since the same carbon
    phonons set both.
  - k: keep 0.5 W/(m K) along the tubes and run 0.2 and 1.5 W/(m K) as sensitivity cases. If the
    model can take k by direction, use about 0.05 W/(m K) (0.02-0.15) across the tubes. That number
    is the helper's estimate from a CNT mat (0.11-0.14 W/(m K) through its thickness) and gas
    conduction; no open forest measurement exists.
  - Emissivity: keep 0.98, with 0.95 and 0.995 as sensitivity cases. For a top crushed by the punch,
    use 0.6-0.9: Mizuno 2009's pressed sheets and buckypaper measured 0.62-0.76 and a sprayed film
    0.92, against 0.98 for the forest.
- **Reason:**
  - [`thermal/graphite_cp_janaf.csv`](thermal/graphite_cp_janaf.csv): I re-read all 16 rows against
    the NIST table.
  - [`thermal/forest_thermal_conductivity_compiled.csv`](thermal/forest_thermal_conductivity_compiled.csv):
    - Laser flash on coated forests gives a diffusivity of 29-62 mm2/s, so k = alpha x density x cp
      = 0.2-1.3 W/(m K) at 0.01-0.03 g/cm3 (0.35-1.3 from Gu's 49-62 mm2/s, 0.2-0.7 from Lin's
      29-34 mm2/s; corrected in the integration pass from 0.35-1.3). Gu 2011's diffusivities and fill factors give 0.41 and 1.15 W/(m K)
      at 0.012 and 0.026 g/cm3 (agent-derived: he measured alpha, not the layer's k); I re-read his
      Table 4.3.
    - Several papers quote 27-76 W/(m K) for "VACNT". That is alpha times the tubes' own density
      (1.3 g/cm3), so it describes the tube material, about 100 times the layer's value. Don't use it
      for the forest.
  - [`thermal/forest_emissivity_compiled.csv`](thermal/forest_emissivity_compiled.csv): six SWCNT
    forests measured 0.980-0.987 at 100 C (Mizuno 2009). No open measurement exists above 100 C.
- **Effect:**
  - cp barely matters: a 1 mm forest at 0.02 g/cm3 holds about 1/30 of the heat of a 0.5 mm Si
    coupon.
  - k sets how much cooler the top is than the base. My one-dimensional estimate for a 1 mm forest
    on a 750 C coupon, its top radiating at 0.98 to 300 K walls: about 85 K cooler at 0.5 W/(m K),
    35 K at 1.5 and 155 K at 0.2.
  - Hotter surroundings (the quartz tube, a shield) shrink that drop.
  - Growth at the base doesn't see it, but anything read at the top does: a pyrometer, the
    thermal-treatment temperature, a mechanical test at temperature.
