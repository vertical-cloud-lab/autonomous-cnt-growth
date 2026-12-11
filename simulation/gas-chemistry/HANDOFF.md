# Hand-off from run 3 (gas-phase chemistry)

This run edited only `simulation/gas-chemistry/`. The changes below are for files owned by others or
shared across runs. Each gives the target file, the exact change and the reason. All numbers are
simulations (see [`README.md`](README.md)); all requirement wording is a proposal for its owner.

## 1. `requirements/requirements.yaml`, REQ-302 (owner: Rob for the number, Sterling for the hardware)

Append to `result_note`:

> Chemistry (simulation, run 3, simulation/gas-chemistry): SQ-31 needs a known gas treatment, which
> the preheat setting can supply at any of these residence times. With the parts as specified, the preheater gives the BYU feed at 1200 sccm the
> same treatment as BYU's 750 C hot-wall recipe (gas 1.7 to 3.4 s old) at a setting of 768 to 809 C
> (CRECK, AramcoMech 3.0 and Norinaga-Deutschmann agree within about 10 C). It reaches the full range of Plata's published
> thermal treatment (860 to 1040 C in a 4 mm preheater, growth rate 1.7 to 9.1 um/s) at 744 to 870 C.

Proposed restatement, for Rob (replaces the 1 s clause):

> Heat the incoming gas in a preheat zone whose temperature is set independently of the substrate,
> from off (room temperature) to 1000 C, held within ±2 C. At 1200 sccm and a setting of 850 C or less,
> it shall deliver to the substrate at least the gas treatment of BYU's 750 C hot-wall recipe, judged
> by the measured gas composition (POC-301).

Reason: with this preheater, the whole published effect falls in a 50 to 80 C window of setting. A
10 C error moves methane 1.6 to 2 times, so set-point control matters more than 1 s of residence.
Docs: [`README.md`](README.md), "The published thermal-treatment range" and "Hot-wall equivalence".

## 2. `requirements/requirements.yaml`, REQ-305, and `docs/interfaces.md`, IF-14 (owners: gas handling, safety)

- **REQ-305**, append to the statement or its `result_note`:

  > Water at the substrate is not set by the O2 flow when the O2 burns in the preheater with ethylene
  > present. Above about 750 C, 39 to 77 % of the dosed oxygen reaches the substrate as CO and 28 to
  > 35 % as water (simulation, run 3). Dose water directly, or burn the O2 in H2 (and inert) before the
  > ethylene joins, and measure the water after the preheater.

- **IF-14**, after "the last burned with H2 in the preheater to make water (the Robofurnace method)",
  add:

  > With ethylene in the same stream, most of the O2 becomes CO, not water, above about 750 C
  > (simulation, simulation/gas-chemistry): burn it in H2 before the ethylene joins, or dose water
  > directly. The hazard review should list CO as a product (tens to about 1,500 ppm at 25 to
  > 1000 ppm O2).

- Reason: sweep S4_o2, [`out/figures/oxygen_fate.png`](out/figures/oxygen_fate.png). Robofurnace
  (Oliver et al. 2013) dosed O2 in He, and Nessim et al. (2012) measured about 50 % of the O2 converted
  to water, with Ar replacing the ethylene.
- Bonaparte's thesis optimum (MIT 2009, 34 ppm O2 with ethylene at 770 C) gave about 22 to 26 ppm water
  and 33 to 44 ppm CO at the sample in this model, not the "about 70 ppm" water assumed there
  (`out/bonaparte_o2.csv`). REQ-305's 5 ppm lower end matters for reproducing it.

## 3. `requirements/requirements.yaml`, new requirement (gas handling; id to be assigned)

> Sample the gas between the preheater and the substrate (or at the cell exhaust) and report, at least
> once per recipe step: methane, ethane, acetylene, propene, propyne, 1-butene, 1,3-butadiene,
> vinylacetylene and benzene from 10 ppm, plus H2O, CO and CO2 when O2 or water is dosed. Traces to
> SQ-31 (which species matter), REQ-302 (verification) and REQ-305.

Reason: at 750 C the kinetic mechanisms disagree 20 to 40 times on methane and up to 3,300 times on
benzene, and that uncertainty dominates every other input. The disagreement traces to the ethyl +
ethylene channel (`out/sensitivity/`), so 1-butene, n-butane, propene and methane pin it down.

Measurement notes:

- Acetylene co-elutes with ethylene on common GC columns, and m/z 26 is an ethylene fragment in a mass
  spectrometer. It needs FTIR, laser absorption or a resolving GC column.
- CO cannot be separated from C2H4 at m/z 28.
- Hygrometers foul with hydrocarbons.

## 4. `design/growth/poc/POC-301-decoupled-growth/README.md` (owner: growth)

Add to the measurements:

> Exit-gas sampling (gas bag or syringe after the tube outlet, analyzed off-site by GC-FID/TCD) at
> preheat 700, 750, 800 and 850 C and 1200 and 600 sccm of the BYU feed, and from the hot-wall
> furnace at 750 C, with 1-butene, n-butane and propene in the GC method. It picks the kinetic
> mechanism and sets the dose scale for SQ-31. Predictions, written before the measurement
> (simulation/gas-chemistry/out/poc301/predictions.csv): at preheat 750 C and 1200 sccm, methane
> 1,000 to 2,300 ppm with CRECK (wall bracket) against 44 to 55 ppm with AramcoMech 3.0 and
> Norinaga-Deutschmann; a reading above about 250 ppm favors CRECK. Sample the whole outlet flow
> (from the exhaust line or a small mixing volume), not a thin probe at one radius: single molecules
> leave the tube with 0.3 to 2.8 times the mean treatment's methane (run 2's parcel spread), while the
> mixed gas is within 13 % of it.

Reason: one afternoon of sampling removes the largest uncertainty in the preheater model.

## 5. `docs/overview.md`, section 7a, item 1 (owner: Sterling)

Add a bullet:

> - simulation (run 3, simulation/gas-chemistry): the chemistry favors the revised-requirement option.
>   The present tube and furnace reach BYU's hot-wall gas treatment at 1200 sccm with a setting of 768
>   to 809 C, and Plata's whole published range at 744 to 870 C, so a longer furnace is not needed for
>   the gas chemistry. The "<200 SCCM" limit is unaffected. With run 2's 3-D cell field, the cell
>   itself barely treats the gas (at a 750 C preheat the catalyst sees 3 to 18 % more methane than
>   the tube exit; with the preheater off, under 4 ppm), so the preheater alone sets the treatment
>   and the substrate temperature stays free: the decoupling SQ-31 asks for.

## 6. `simulation/cfd/` (run 2)

- Done on run 2's side: version 1.1 of `profiles.csv` uses MTI's published wall-profile shape. On it,
  run 2's bulk gas at 750 C gives 0.78 to 0.86 times this folder's methane and 0.68 to 0.81 times its
  benzene (version 0: 0.4 to 0.6), and the time bases agree within 1 to 11 % (`out/cfd_rerun/`). For
  comparison, this folder's digitization is `wall_c(s_mm, t_set_c, bracket)` in
  [`scripts/profiles.py`](scripts/profiles.py) (chart `Temp._Distribution_OTF-1200X-S.jpg`, SHA-256
  starting `9bec23c9`).
- Run 2's cell hand-off (its HANDOFF item 9) is used: `scripts/cell_exposure.py` holds the tube's exit
  gas through the cell's mean time in each temperature band (base and 200 sccm purge cases;
  `out/cell/`). Parcel-by-parcel time-temperature histories through the cell, if run 2 can export
  them, would test the stirred-cell reading.
- Run 2's tube sensitivity runs (1200 sccm, 750 C) are carried through the chemistry
  (`scripts/cfd_variants.py`, `out/cfd_rerun/tube_variants.csv`), three mechanisms: its mesh moves
  the species at the catalyst by 0.3 % or less; gravity in the 3-D tube adds 2 to 3 % to methane and 3
  to 4 % to benzene (under 6 and 10 % with its 1.5 % longer hot time from the age field); its wall
  bracket beyond MTI's chart gives 0.60 to 1.19 times the methane and 0.52 to 1.25 times the benzene,
  matching this folder's own wall bracket. Nothing for run 2 to change.
- Run 2's parcel statistics (`tube/out/exposure_*-medium.json`) are used in `scripts/tube_rtd.py`:
  with diffusion, the mixed gas at the substrate carries at most 1.06 times the plug-flow methane and
  1.23 times its benzene at 1200 sccm and 750 C (CRECK), so the centerline reading (3 times less
  methane) no longer counts as an uncertainty. The estimate stretches run 2's bulk profile per
  molecule. If run 2 can export a few hundred per-molecule time-temperature histories for the
  1200 sccm, 750 C case, the chemistry can run on each one directly.
- When run 2 publishes a new version of `profiles.csv`, the cell summaries, the tube sensitivity
  profiles or the parcel statistics, rerun `scripts/cfd_rerun.py`, `scripts/cell_exposure.py`,
  `scripts/cfd_variants.py`, `scripts/tube_rtd.py` and `scripts/figures.py` here, or ask the next
  gas-chemistry run to.
- Neither model includes the thermal blocks inside the tube (19.5 mm diameter at ±140 mm,
  `cad/library/mti/OTF-1200X-S/part.yaml`). Please say whether the 3-D model will.

## 7. `simulation/plan.md` (shared)

In the model C row (gas-phase chemistry), set the status to:

> done in silico (run 3, 2026-12-11; simulation/gas-chemistry): CRECK C1-C3 HT chosen and validated
> against four published data sets, sweeps, run 2 field, uncertainty, sensitivity. Validation on the
> instrument: POC-301 gas sampling.

## 8. `requirements/risks.csv` (owner: safety)

New hazard line:

> RISK-3xx, hazard, chemical, "CO formed in the preheater when O2 is dosed with ethylene", O2 dosed
> for water while C2H4 flows through the hot preheater, "tens to about 1,500 ppm CO in the cell and
> exhaust (simulation, run 3)", controls: dose water directly or burn O2 in H2 before mixing; CO in the
> gas analysis; exhaust to the house vent; CO monitor at the instrument.

## 9. `simulation/worklog.md` (shared)

Entry to append (the provenance skill's format):

> ### 2026-12-11, run 3: gas-phase chemistry (simulation/gas-chemistry)
> - **Did:**
>   - Chose CRECK C1-C3 HT and validated it, with AramcoMech 3.0, ABF, GRI-Mech 3.0 and the
>     Norinaga-Deutschmann carbon-CVD mechanism (converted from DETCHEM here), against four published
>     data sets: Norinaga 2008 with its measured profile, Plata 2009, Nessim 2009 and Nakashio 1972.
>   - Ran plug-flow chemistry with wall heat transfer along the CAD gas path (MTI chart wall profile),
>     with convergence, sweeps (preheat, flow, H2, water, O2, substrate zone, MFC reference, recipes),
>     run 2's field (versions 0 and 1.1), its mesh, wall-shape and gravity variants and its parcel
>     statistics, an uncertainty budget and a sensitivity analysis.
>   - Mapped Plata's measured preheater output onto this instrument's settings.
> - **Found:**
>   - The published thermal treatment (Plata 860 to 1040 C) lies in a 50 to 80 C window of this
>     preheater's setting (744 to 870 C at 1200 sccm).
>   - BYU's hot-wall treatment needs 768 to 809 C.
>   - The cell barely treats the gas (run 2's 3-D field): the preheater alone sets the treatment.
>   - Below 800 C the mechanisms disagree 20 times or more on methane. Two steps carry most of it:
>     ethyl + ethylene to 1-butene + H, and 1-butene to allyl + methyl (swap test: 69 to 92 % of the
>     log gap). Norinaga-Deutschmann lacks the first step.
>   - Dosed O2 mostly becomes CO with ethylene present.
> - **Decided (working):** CRECK as the base mechanism (agent-proposed).
> - **Unsure / blocked:**
>   - Edison returned 403.
>   - Google Scholar showed a captcha through the Pi.
>   - Norinaga-Deutschmann as published cannot be integrated; five reactions were dropped (checked).
>   - Not validated on this instrument.
> - **Next:** POC-301 gas sampling (with 1-butene, n-butane and propene); run 2's next field.
> - **Time:** agent about 3 h 45 min (05:21 to 09:05 UTC), with two literature helpers and one Pi
>   full-text helper; person hands-on 0 h.

## 10. Follow-up runs (no file outside this folder)

- **Norinaga-Deutschmann mechanism** (DETCHEM, 2005): converted and run in this session
  (`scripts/detchem2ck.py`; changes and checks in the README, "Mechanisms"). Still open:
  - the 50 reactions whose parameters differ from the 2007 supporting information, including the
    ethylene initiation step (Ea 299.3 in the paper, 270.7 kJ/mol in the file);
  - its terms of use. Only the converter is committed; the files are downloaded at run time and not
    redistributed.
- **Edison:** the four queries in `edison/queries.md`, once the API key works.
- **Google Scholar:** the queries in `literature/sources.md`, from a session where it does not show a
  captcha.
