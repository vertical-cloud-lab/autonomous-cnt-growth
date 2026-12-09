# Work log: in-situ characterization (task 4 of issue 9)

Newest at the top. Rounds follow the autonomous-prototyping loop: change the source, run the checks,
look at the result, write the round here.

## 2026-12-09: agent run for issue 20 ([Actions run 48254343576](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48254343576))

### Round 1 (07:43-08:05 UTC): survey, numbers, ranking

- **Asked for:** in-situ characterization options with a ranked shortlist, a POC plan for the top
  option, a design-for-X review, CAD renders of its integration, BOM rows (issue 20, from the issue 9
  kickoff).
- **Changed:** `options.md` (survey, ranking, top option, DFX, requirements, risks, questions);
  `analysis/insitu_numbers.py` and `out/numbers.md`; `analysis/options.csv`, `rank.py`,
  `out/ranking.md`; `literature/` (sources, references, Edison script); `decisions.csv`.
- **Found:**
  - Muroga, Tsuji, Sakurai and Futaba (arXiv 2611.00739, 2026-10-31): growth curves predict height,
    lifetime and yield mid-run, but not density or G/D, "which forest height does not record". This
    is the strongest current argument for an in-situ mass channel.
  - Yasuda et al. (APL 2008, AIST) already controlled forest height automatically from a telecentric
    monitor (1 µm), so closed-loop height control is not new; the instrument's case has to rest on
    density, mechanics and the robot, not height alone.
  - Dee et al. (2018): forests "too small for the mass to be obtained with a microbalance"; their
    cold-wall reactor had a force probe and a side camera.
  - Abdulhafez and Bedewy (2020): laser triangulation on forests needs a cap; CVD Equipment built
    their custom RTP reactor with a camera port.
  - TEOM follows CNT growth below 1 µg (Švrček 2006), on powders and Si, not forests.
  - Thermal glow: unfiltered, an 800 °C stage is about as bright as a blue backlight; a 470/10 nm
    filter makes the backlight about 1e6 times brighter.
- **Decided (working):** DEC-IS-003 (blue light, filters); DEC-IS-004 (provenance files here).
  Proposed for Rob and Sterling: DEC-IS-001 (OPT-1 first), DEC-IS-002 (POC before mass).
- **Unsure / blocked:** Edison login returns 403 (no tasks ran). Thorlabs pages need JavaScript (no
  prices). Scores in `options.csv` are agent judgments.
- **Next:** CAD of OPT-1 on a cold-wall chamber and a slotted tube furnace with checks; renders; POC
  plans; BOM; check_all.
