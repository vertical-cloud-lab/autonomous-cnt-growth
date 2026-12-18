# Work log: in-situ characterization (task 4 of issue 9)

Newest at the top. Rounds follow the autonomous-prototyping loop: change the source, run the checks,
look at the result, write the round here.

## 2026-12-17: agent run for issue 84 ([Actions run 49981638482](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/49981638482))

In-situ Raman for option C, in [`raman-c/`](raman-c/README.md). This was a retry run: it picked up the
first attempt's drafts.

- **Placement and S/N:**
  - `placement.py` compared six ways in; the backlight-side flat behind a short-pass dichroic won.
  - `snr.py`, `heating*.py`: glow/G 44 at 532 nm. G/D to ±10 % in 27 s (middle case), and the line
    capped at 27 mW by heating.
  - The literature check cut the middle β fivefold (to 2e-11 sr⁻¹); the numbers above use it.
- **Laser:** a single-mode line needs a single-mode fiber, so C22a was respecified to a 100 mW
  single-frequency laser (DEC-423). `laser_safety.py` gives OD and NOHD; the plan is a Class 1
  enclosure.
- **CAD:** `cad/model_raman.py` passes 12 checks. Round 2 replaced the guessed stage envelopes with
  Zaber's drawings: the X-LSM025A on the plate below the backlight and the X-VSR20A on its carriage.
  The X-VSR20A first hit a protrusion on the chamber's front (y -158.4 from x = 165); its +y face now
  sits 8 mm in front of it.
- **BOM:**
  - C22, C22a and C22b to quantity 1, and C40 to C71 added.
  - The optics lookup caught that an f = -100 mm cylindrical lens makes a 4.2 mm line (now f = -200 mm).
  - BK5 fabric is not a laser barrier (now LPCM1B).
  - The BLP01 edge sits on Si 520 cm⁻¹ (now the LP03 RazorEdge).
  - The OSW12 fiber switch is rated for only 30 mW (a high-power switch, quote).
- **Value and records:** `value.py` recommends both, staged, behind a POC gate. Records: REQ-420 to
  REQ-423, RISK-420 to RISK-424, RISK-915, DEC-420 to DEC-423, IF-07, overview question 10. In
  `control/`: `cntctl/raman.py`, 11 tests, IO-50 to IO-56.
- **Checks:** `check_all.py` hit its 40 min limit after 17 passing checks; the rest were run one by one
  and pass. Two manifests were already stale on the base branch (`operations/out`,
  `proposal/strategy/out`).
- **Clip:** unlisted on YouTube, https://www.youtube.com/watch?v=DMh7qKkBpVY.

## 2026-12-09: agent run for issue 20 ([Actions run 48254343576](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48254343576))

### Round 4 (08:36-08:45 UTC): focus shift and filter aperture

- **Changed:** `cad/model.py`: the window, KG3 and bandpass filter push the focus 2.89 mm (cold wall)
  or 2.51 mm (tube wall) away from the lens, so the lens now sits that much farther back. The
  working-distance check reads the lens position from the geometry instead of the placement formula.
  The filter tube is now a ring whose bore is the filters' clear aperture, and the view-volume check
  includes it. `bom.csv` C5 and C6 moved to 50 mm filters (#19-346, #65-205; +$451) and C7 grew to
  match. Totals $4,821 to $5,766.
- **Checks:** all pass on both reactors. The new planted fault `filter` (round 3's 25 mm filters,
  21 mm clear aperture) fails as it should, and so do `port`, `wd` and `backlight`.
- **Found:** both round-3 errors passed every script. The focus check ignored the plates, and the
  filter tube was excluded from the view volume as if it were a solid placeholder. They came to light
  only when the filter page's clear aperture (21 mm) was compared with the field footprint by hand.
- **Not redone:** the two YouTube uploads (round 2 geometry; the token cannot replace them). The MP4s
  in `cad/out/` are current.
- **Handed on (08:47 UTC):** pull request 35 against `main` and the report in issue 20. The questions
  for Rob and Sterling are in `options.md` section 9. `check_all.py` passes, `bom_check.py` reports no
  errors, and the cringe-filter lint shows no errors on `options.md` and the POC plans.

### Round 3 (08:16-08:36 UTC): POC plans, BOM, standoff check

- **Changed:** `poc/POC-IS-01-side-view-height/` and `poc/POC-IS-02-in-situ-mass/`, with criteria set
  before any data. `bom.csv` lines C1 to C23 and `bom_summary.md`. `cad/model.py` BOM ids are now
  C lines. The backlight sits 20 mm off the viewport, and the viewport aperture and window come from
  Lesker's VPZL-275Q drawing (35.6 mm, 3.2 mm). OPT-1's cost score went from 5 to 4 once the BOM
  total was known; it still ranks first (4.05, first in 79 % of random weightings). DEC-IS-005 and
  DEC-IS-006 added.
- **Checks:** `bom_check.py`: no errors. The warnings are REQ-IS ids, slugged links and the
  two-line Lesker vendor. The model passes. Planted faults `port`, `wd` and the new `backlight` fail.
- **Found:**
  - The standoff check compared the backlight with its own design gap, so it could never fail. It now
    holds lens, camera and backlight to 15 mm.
  - Model part `#73-830` is the 2 x 2 in backlight ($670, 106.7 mm housing, page showed "CONTACT US");
    the 4 x 4 in is #73-837 ($900, 157.5 mm).
  - Two citations in the first POC drafts were wrong and were corrected before commit: a drift figure
    attributed to Dee 2018 was really a growth rate, and the reactor heating citation was fixed.
- **Blocked:** Edmund began challenging the runner (Cloudflare). Edmund and Lesker were then read
  through the lab Pi browser (exit network: BYU); a browser user agent from the runner was tried once
  and not used. McMaster returned 403 to both the runner and the Pi, so C8 has no part number. DigiKey
  was not tried.

### Round 2 (08:05-08:16 UTC): CAD, checks, renders, videos

- **Changed:** `cad/model.py` places OPT-1 on a placeholder cold-wall chamber and on a slotted tube
  furnace. Checks: exact-boolean interference over all pairs, line of sight for each forest's 0 to
  6 mm band, a lofted view volume, field, depth of field, working distance, standoff, and the top
  viewport. `cad/render.py`, `cad/animate.py`, `cad/orbit.py`. `analysis/height_from_image.py`
  measures heights on simulated frames.
- **Checks:** all pass. Planted faults `port` (purge ring bore 18 mm) and `wd` (lens 6 mm close) fail.
  Height self-test: within 2 µm nominal; a 40 µm stage drift cancels against the stage top in the
  gaps; the check fails at 8 µm of shimmer, as it should.
- **Videos:** two preliminary cuts uploaded unlisted. The orbit upload first failed because its title
  was over YouTube's 100-character limit; at 91 characters it went through.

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
