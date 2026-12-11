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
- Run 6 (`simulation/forest-mechanics/`): `forest-mechanics/`.
- Run 7 (`simulation/infiltration/`): `infiltration/`, especially the Sypherd matrix and its
  label-transposition note.

`check_datasets.py` and `SCHEMA.md` could become the shared format for every run's validation data.
