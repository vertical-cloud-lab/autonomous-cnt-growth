# Option C: carbon on the tube and the camera's flats over many runs, and a bake schedule

**Status:** simulated and agent-proposed. Nothing here is measured. Issue 84, part 4 of the transient study
(`transient-c/`), 2026-12-16.

This note answers three questions:

- how much carbon lands on option C's hot tube wall and on the two flat imaging windows per run, and after 100 runs;
- what that carbon does to the camera's backlight, to the coupon's temperature and to the gas;
- when to bake it off, what a bake costs in time, and what drift the twin should carry between bakes.

It covers the four points of `../cases.py`, all at recipe A's ratio (C2H4:H2 = 1.4), dry, with 10 min of growth gas
per run (`TIMING_MIN["grow"]`):

| Point | Flow | Growth furnace | Preheat | Why it was picked |
|---|---|---|---|---|
| center | 1,500 sccm | 750 °C | off | PR 89's starting recipe |
| low | 1,000 sccm | 750 °C | 650 °C | the low-flow edge; the gas stays hot longest |
| high725 | 1,700 sccm | 725 °C | off | the high-flow corner, cool end |
| high775 | 1,700 sccm | 775 °C | off | the high-flow corner, hot end: the hottest wall |

## In short

- **Per run, the hot tube gains 2.7 to 27 nm of carbon at the center point.** That is 0.13 to 1.3 mg over the whole
  tube. The peak sits within 30 mm of the coupon, where the wall is hottest. At 775 °C it is 4.0 to 40 nm; at 725 °C,
  1.8 to 18 nm. The two numbers are the low and high bounds of the rate, a factor of 10 apart (see "How it is
  computed").
- **After 100 runs with no bake**, the wall's peak would carry 0.27 to 2.7 µm at the center point (13 to 133 mg in
  all), and 0.40 to 4.0 µm at 775 °C. The deposit covers the growth furnace's heated length: it stays above half its
  peak over 215 to 225 mm.
- **The flats get about a quarter of the wall's peak, 0.64 to 6.4 nm per run.** The slots let heat out, so over the
  camera's footprint the flats' inner faces sit at about 665 °C when the furnace is at 750 °C.
- **The backlight fades fast.** A 10 % drop through both flats needs only 0.7 to 1.6 nm on each flat, so at the
  center point PR 87's 10 % trigger comes after 1 to 3 runs. A 50 % drop needs 4.9 to 11 nm per flat, which comes
  after 1 to 2 runs at the high bound and 8 to 18 runs at the low bound.
- **The coupon's temperature barely moves.**
  - At a 10 % trigger the coupon runs 0.04 K warmer, and at a 50 % trigger 0.28 K warmer. The film blocks part of
    the short-wave light that leaves through the slots. If the flats went fully black it would be 2.2 K warmer.
  - Darkening the tube's bore (emissivity 0.75 to 0.95) warms the gas at the coupon by 0.13 K or less and the wall
    by 0.18 K or less, and cools the seals by 0.4 K or less.
- **The gas loses almost nothing to the walls.** The deposit takes 82 to 250 ppm of the carbon fed. Ethylene
  supplies 94 to 100 % of the deposit. Naphthalene supplies the rest, up to 5.9 % at the low point, where the 650 °C
  preheat also lays down up to 4.3 nm per run of its own.
- **Bake schedule (proposed):**
  - Bake when the backlight through the empty section has fallen 50 % (PR 87 used 10 %). Check first, with
    neutral-density filters in POC-IS-01, that the edge finder still works at half the light.
  - Bake at 850 °C, with an argon purge of six tube volumes at 2 slm before and after the air.
  - End the air step when the backlight is back within 2 % of its clean value, capped at 30 min. Plan on 10 min.
  - A bake then takes 36.5 min at the center point. Averaged over the runs between bakes, that is 4.6 to 36.5 min
    per run (8, 3 or 1 runs between bakes at the low, mid and high rate).
  - PR 87's plan (800 °C, argon at 1 slm, 10 % trigger) would take 40.4 min per bake and need one every 1 to 2
    runs: 20 to 40 min per run. PR 87 assumed a bake every 10 runs and about 2 min per run.
- **The twin should carry a runs-since-bake counter** and the backlight's gray level as covariates. Per-run carbon
  and the transmission against film thickness are in `out/twin_fouling.json`.
- **The worst case is catalyst carried onto the wall.** A 1 cm² flake of forest carrying its iron onto the hot wall
  would grow about 1 mg of nanotubes every run. That matches the tube's whole pyrolytic deposit at the high bound.
  An air bake does not remove iron, so the tube would need a wet clean or a swap.

## How it is computed

1. **Gas along the whole tube** (`along_tube.py`). The 1D tube model (`../../c_gas1d.solve`, imported unchanged)
   gives the wall and gas temperature from x = −800 to +440 mm at each point. A Cantera plug-flow march with the CRECK
   mechanism (`../../../chem/mech-cache/creck.yaml`) along the same gas gives the mole fractions everywhere.
   Results: `out/along_<point>.csv`.
2. **Deposition rate** (`deposition.py`). Pyrolytic carbon forms on a hot surface at a rate first order in each
   precursor. For each precursor, the carbon flux is n_C × k × c_i × I, where:
   - k = A exp(−Ea/RT) at the wall temperature, in m/s;
   - c_i is the precursor's concentration at the wall temperature;
   - I is the hydrogen inhibition, K/(K + c_H2/c_i).

   Thickness per run is that flux × 12.011 g/mol ÷ the deposit's density × 600 s.
   - The tube wall uses the 1D wall temperature.
   - The flats use the inner-face temperature map of PR 89's 3D case `c3_00` (`../../sweep-c/out/3d/c3_00_*_window.npz`,
     at 750 °C). For other set points it is shifted by the 3D cases' trend at the slot's center: 599.2, 640.6 and
     681.7 °C at 700, 750 and 800 °C.
   - The "flats" numbers average the slot's footprint on the flat: |x| ≤ 12 mm, −12 ≤ z ≤ 4 mm (the 24 × 16 mm slot
     in `design/growth/options/params.yaml`).
3. **Bounds on the rate.**
   - **High:** the published constants as they are.
   - **Low:** one tenth of them. That factor brings Li 2008 down to BYU's own measured carbon coating rates on
     nanotubes. Fagergren 2018 (pp. 29 to 30) grew coatings of 20 nm in 70 min at 800 °C and 58.5 nm in 25 min at
     900 °C, starting from about 8 nm tubes: 0.29 and 2.35 nm/min. Li 2008's ethylene constant predicts 3.3 and
     21.4 nm/min in those gases, 9 to 11 times more.
   - **Mid:** the geometric mean of the two (×0.32), the median of a log-uniform prior between them. The twin should
     sample that prior.
   - Wood 2011 (p. 13) also says amorphous carbon deposition "begins at a temperature of approximately 800 C" in
     BYU's furnace, which favors the low bound at 725 to 775 °C.
4. **Optics.** The backlight is blue, so the transmission is taken at 460 nm. It uses a thin absorbing film on
   quartz at normal incidence (the standard single-film formula), with the light passing two flats in series.
   Two film indices bracket what the deposit could be:
   - soot-like, 1.95 + 0.79i;
   - graphite-like, 2.62 + 1.32i.

   The bake plan uses whichever film needs fewer runs to reach the trigger.
5. **The coupon's temperature.**
   - PR 89's 3D model treats quartz as opaque. Clean quartz, though, passes the coupon's short-wave radiation out
     through the two slots: about 0.2 to 3.5 µm, 39 % of its emission at 1010 K. A film blocks part of it.
   - The largest possible warming is 2 F τ f T / 8, with F the view factor from the coupon to one slot, τ the
     quartz's transmission and f that 39 % share: the loss through both slots over the coupon's radiative
     conductance on two faces.
   - The share actually blocked at each trigger comes from the film's transmission averaged over the coupon's
     spectrum (the film's index held at its 460 nm value).
   - The tube's bore darkening is a rerun of the 1D model with only the inner emissivity changed (0.85 and 0.95
     against 0.75).
6. **Oxidation in the bake.** Smith 1982's intrinsic rate for impure carbons in oxygen (Fig. 9, p. 1056) is
   305 exp(−42.8 kcal/mol / RT) g/cm²/s at 1 atm O2. It is taken first order in oxygen, so air is 0.21 of it.
   Converted with the deposit's density, it gives 15, 41 and 100 nm/min at 750, 800 and 850 °C. Pyrolytic carbon is
   more ordered than the chars Smith fitted, and his data scatter by 2 to 3 orders of magnitude, so the clearing
   times are also given 10 and 100 times slower.
7. **Bake time.** One bake is:
   - an argon purge of six tube volumes (1.91 L each);
   - a ramp from the set point to the bake temperature at 20 °C/min (the recipe's heat rate);
   - the air step;
   - a second argon purge;
   - cooling back at an assumed 10 °C/min.

   Runs between bakes come from the film's growth per run and the trigger.

## Constants and sources

The Li, Vignoles, Norinaga, Snow, Fagergren and Wood numbers are taken from the repo's infiltration references
(`simulation/validation-data/infiltration/references.md`, commit a725c13 on `claude/simulation-wave`), where each was
transcribed from the full text with its page. They were not re-read in this run.

| Constant | Value | Source |
|---|---|---|
| C2H4 → carbon | A = 72.4 m/s, Ea = 155.0 kJ/mol, inhibition K = 1.104 | Li et al. 2008, Table 1, p. 1099 (fitted to Becker and Hüttinger's CVD data) [doi:10.1016/j.compscitech.2007.07.007](https://doi.org/10.1016/j.compscitech.2007.07.007) |
| C2H2 → carbon | 13.5 m/s, 126.0 kJ/mol, K = 3.269 | same table |
| C6H6 → carbon | 4.71 × 10⁵ m/s, 217.0 kJ/mol, K = 0.5887 | same table |
| Hydrogen inhibition form | I = K/(K + c_H2/c_i) | Li and Deutschmann 2007, Eqs. 12 and 13 [doi:10.1016/j.ces.2007.01.069](https://doi.org/10.1016/j.ces.2007.01.069) |
| PAH (naphthalene here) → carbon | 7 × 10⁷ m/s, 230 kJ/mol, first order, no inhibition | Vignoles et al. 2004, the lumped PAH (C14H10) of a propane model [doi:10.1016/j.surfcoat.2004.08.036](https://doi.org/10.1016/j.surfcoat.2004.08.036) |
| Check of Li 2008 at 900 °C | 9.1 × 10⁻⁶ m/s, inside 4.4 × 10⁻⁶ to 2.0 × 10⁻⁵ m/s from Norinaga 2006's yields | the repo's `simulation/validation-data/infiltration/README.md` (commit a725c13, branch `claude/simulation-wave`); Norinaga et al. 2006 [doi:10.1016/j.carbon.2005.12.050](https://doi.org/10.1016/j.carbon.2005.12.050) |
| Deposit density | 1,800 kg/m³ | Snow 2020, p. 11 (BYU's own assumption for infiltrated carbon), [ScholarsArchive etd/9216](https://scholarsarchive.byu.edu/etd/9216) |
| Low bound | rates × 0.1 | Fagergren 2018, pp. 29 to 30: 48 nm at 800 °C after 70 min, 125 nm at 900 °C after 25 min, [ScholarsArchive etd/8817](https://scholarsarchive.byu.edu/etd/8817); agent arithmetic against Li 2008 |
| Where amorphous carbon starts | "approximately 800 C" | Wood 2011, p. 13, [BYU Physics thesis 282](https://physics.byu.edu/docs/thesis/282) |
| Fused quartz index at 460 nm | 1.465 | Malitson 1965 [doi:10.1364/JOSA.55.001205](https://doi.org/10.1364/JOSA.55.001205) |
| Soot-like film | 1.95 + 0.79i (at 550 nm) | Bond and Bergstrom 2006 [doi:10.1080/02786820500421521](https://doi.org/10.1080/02786820500421521); recalled from memory and not re-read in this run |
| Graphite-like film | 2.62 + 1.32i (ordinary ray, 460 nm) | Djurišić and Li 1999 [doi:10.1063/1.369370](https://doi.org/10.1063/1.369370), read from refractiveindex.info's CC0 database (`data/main/C/nk/Djurisic-o.yml`) |
| Quartz transmission, 0.3 to 2.5 µm | 0.90 for 3 mm | agent value for clear fused quartz, leaving out the OH band near 2.7 µm |
| View factor, coupon to one slot | 0.0245 | agent estimate from option C's geometry |
| Coupon temperature for the band | 1,010 K | about the center point's coupon (PR 89) |
| Oxidation in O2 | 305 exp(−42.8 kcal/mol / RT) g/cm²/s at 1 atm | Smith 1982, Fig. 9, p. 1056 [doi:10.1016/S0082-0784(82)80281-6](https://doi.org/10.1016/S0082-0784(82)80281-6) |
| Tube volume | 1.91 L | 44 mm bore × 1,240 mm, plus the square section's corners (`params.yaml`) |
| Purge | six tube volumes of argon before and after air | PR 87, `design/growth/options/imaging-and-fouling.md`, step 3 |
| PR 87's bake | 800 °C, 10 min air, 10 % trigger | same file, steps 1 and 2 |
| Bake precedents | 850 °C in air for 10 min before each run (In 2011 thesis); a 30 min, 850 °C air clean in Robofurnace's example recipe (Oliver et al. 2013) | the cold-versus-hot-wall synthesis, `research/edison/2026-12-15-cold-vs-hot-wall/` (In 2011 thesis [eScholarship 2ng22957](https://escholarship.org/uc/item/2ng22957), verified-full-text there; Oliver 2013 [doi:10.1063/1.4826275](https://doi.org/10.1063/1.4826275)) |
| Wall deposits matter at low flow | below about 500 sccm, carbon on the quartz wall made In's height signal too noisy for initial rates | In 2011 thesis, as quoted in the same synthesis (q3 answer) and not re-read in this run |
| Heat rate | 20 °C/min | `control/recipes/baseline-grow-and-indent.yaml` (`../cases.py`) |
| Forest density for the catalyst case | 22 kg/m³ | Fagergren 2018, Table 4.1, p. 41 (the low end of the range, taken as an as-grown forest) |
| Forest height for the catalyst case | 450 µm | about the tallest dry terminal height at the four points (`../profile/out/profile_prior.json`) |

## Results

**Per run and after 100 runs (no bake).** Each cell gives the high bound, then the low bound.

| Point | Wall peak, nm per run | Where (wall) | Wall peak after 100 runs, µm | Carbon per run, mg | After 100 runs, mg | Flats (slot), nm per run | Flats' inner face | Share of the carbon fed |
|---|---|---|---|---|---|---|---|---|
| center | 26.7 / 2.7 | x = −7.5 mm (745 °C) | 2.67 / 0.27 | 1.33 / 0.13 | 133 / 13 | 6.4 / 0.64 | 665 °C | 141 ppm |
| low | 25.3 / 2.5 | x = −27.5 mm (744 °C) | 2.53 / 0.25 | 1.56 / 0.16 | 156 / 16 | 5.9 / 0.59 | 665 °C | 250 ppm |
| high725 | 17.5 / 1.8 | x = +12.5 mm (720 °C) | 1.75 / 0.18 | 0.87 / 0.09 | 87 / 9 | 4.3 / 0.43 | 644 °C | 82 ppm |
| high775 | 39.6 / 4.0 | x = −12.5 mm (769 °C) | 3.96 / 0.40 | 1.98 / 0.20 | 198 / 20 | 9.4 / 0.94 | 686 °C | 187 ppm |

The slot's hottest spot on the flats gets about twice the slot average (12.7 nm per run at the center point, high
bound). The whole flat, away from the slot, averages 17 nm, because the slot is where heat escapes. Per-x profiles
by route are in `out/deposition_<point>.csv`.

**Film per flat that dims the backlight** (two flats, 460 nm):

| Film | 10 % drop | 50 % drop |
|---|---|---|
| soot-like | 1.56 nm | 11.0 nm |
| graphite-like | 0.70 nm | 4.87 nm |

**Runs until the trigger** (fewer of the two films; high / mid / low rate):

| Point | 10 % drop | 50 % drop |
|---|---|---|
| center | 1 / 1 / 2 | 1 / 3 / 8 |
| low | 1 / 1 / 2 | 1 / 3 / 9 |
| high725 | 1 / 1 / 2 | 2 / 4 / 12 |
| high775 | 1 / 1 / 1 | 1 / 2 / 6 |

![The backlight against run count](out/figures/flats_transmission.png)

![Carbon per run along the tube](out/figures/deposition_per_run.png)

**The coupon.**

| Trigger | Share of the slots' short-wave loss blocked | Coupon warmer by |
|---|---|---|
| 10 % drop | 2.0 % | 0.04 K |
| 50 % drop | 13 % | 0.28 K |
| flats fully black | 100 % | 2.2 K |

These are small next to the coupon's 11 to 16 K offset below the set point (PR 89). The other side of the same
number is that **PR 89's 3D coupon temperatures may run up to about 2 K warm with clean flats**, because that model
lets no light out through the quartz.

**The tube's bore darkening** (1D model, center point; the other points move by similar amounts, listed in
`out/deposition.json`):

| Bore emissivity | Gas at the coupon | Wall at the coupon | Outlet seal | Gas above 700 °C before the coupon |
|---|---|---|---|---|
| 0.75 (clean, the model's value) | 735.40 °C | 744.85 °C | 35.4 °C | 0.84 s |
| 0.85 | 735.44 °C | 744.94 °C | 35.3 °C | 0.84 s |
| 0.95 | 735.48 °C | 745.02 °C | 35.2 °C | 0.84 s |

**What a bake has to remove, and how long air takes** (Smith's rate, then 10 and 100 times slower):

| Bake at | Flats' inner face | Flats (11 nm, the 50 % film) | Wall peak (30 nm, a bake interval's worth) |
|---|---|---|---|
| 750 °C | 665 °C | 4.8 / 48 / 480 min | 2.2 / 22 / 216 min |
| 800 °C | 706 °C | 1.8 / 18 / 183 min | 0.8 / 8.0 / 80 min |
| 850 °C | 747 °C | 0.75 / 7.5 / 75 min | 0.33 / 3.3 / 33 min |

The flats, not the wall, set the bake: they sit 85 to 105 K below the furnace. Baking at 850 °C rather than 800 °C
cuts their clearing time by about 2.4 times for the cost of 7.5 min more ramping and cooling.

## Bake schedule (proposed for POC-301 and the twin)

**Bake recipes compared** (minutes per bake at the center point):

| Recipe | Argon purges | Ramp and cooling | Air | Total |
|---|---|---|---|---|
| PR 87: 800 °C, argon at 1 slm | 2 × 11.5 | 2.5 + 5.0 | 10 | 40.4 |
| proposed: 850 °C, argon at 2 slm | 2 × 5.7 | 5.0 + 10.0 | 10 | 36.5 |
| fast: at the set point, 5 min of air, argon at 2 slm | 2 × 5.7 | 0 | 5 | 16.5 |

The fast recipe only works if the flats clear at Smith's rate, since they sit at 665 °C during it (4.8 min, against
48 min at a tenth of his rate). Try it after POC-IS-01 has measured how fast the flats actually clear.

**Time per run with the proposed recipe**, averaged over the runs between bakes (high / mid / low rate):

| Point | 10 % trigger | 50 % trigger |
|---|---|---|
| center | 36.5 / 36.5 / 18.2 min | 36.5 / 12.2 / 4.6 min |
| low | 36.5 / 36.5 / 18.2 min | 36.5 / 12.2 / 4.1 min |
| high725 | 40.2 / 40.2 / 20.1 min | 20.1 / 10.1 / 3.4 min |
| high775 | 32.7 / 32.7 / 32.7 min | 32.7 / 16.4 / 5.5 min |

**The proposal:**

1. **Trigger at a 50 % drop.** At 10 % the flats need a bake after every run or every second run, which adds 18 to
   40 min to each of PR 87's 32 to 53 min runs. First show that the edge finder still meets its precision at half the light: put
   neutral-density filters in front of the backlight in POC-IS-01's dry run.
2. **Bake at 850 °C:** argon purge of six tube volumes at 2 slm, 10 min of dry air, the same purge again, then back
   to the set point.
3. **End the air step on the camera's signal:** stop when the backlight is back within 2 % of its clean value,
   capped at 30 min. The bake then lasts as long as the chemistry needs, whichever bound holds.
4. **Log every bake** (time, temperature, air minutes, the backlight before and after). The first ten bakes in
   POC-IS-01 stage T or POC-301 measure the two numbers this note can only bracket: nanometers per run on the flats
   (from the backlight's fall) and how fast air clears them (from its recovery).
5. **Keep the safety preconditions from PR 87:** air only after the argon purge, its own normally closed valve in
   the safety chain, and a dew-point limit so a bake adds no water to the next run (RISK-346). Water is the biggest
   lever on height in PR 89 (about seven times taller with 100 ppm), so a wet bake would show up in growth.
6. **Hide what can be hidden:** if the bake runs while the last sample cools in the load lock and the next one is
   purged there, part of its time disappears from the cycle. `cycle-time.md` would need that overlap checked.

**What the twin should carry** (`out/twin_fouling.json`):

- the flats' nanometers per run at each point (low, mid, high), sampled log-uniformly between low and high;
- the transmission table (film thickness → backlight through both flats, and the share of the coupon's short-wave
  loss blocked), for both films;
- the coupon's drift: max 2.2 K × the blocked share, so at most 0.28 K before a 50 % trigger;
- the bake: trigger, recipes, minutes per run, and the end rule;
- runs-since-bake as a covariate on growth, because the first run after a bake is not modeled (see the limits).

## Limits

- **The rate constants are extrapolated.** Li 2008 fitted them near 1000 °C (the CVI case runs at 1,368 K). Here
  the wall is 720 to 770 °C, 230 to 350 K cooler. The factor-of-10 band is the main uncertainty, and the BYU anchor
  for the low end is carbon coating *inside* a forest, where the gas is depleted by the forest itself. So the low
  bound may be too low for an open wall. Plan on the mid or high bound until the camera has measured it.
- **Naphthalene uses a PAH constant built for C14H10 from propane at 900 to 1200 °C,** with its threshold left out.
  It matters only at the low point (5.9 % of the deposit). CRECK carries no larger PAH, and PR 89 found CRECK
  underpredicts benzene 2.5 to 17 times below 800 °C. So the PAH share is probably low.
- **No soot particles.** Only surface growth from gas is modeled. Soot formed in the gas and carried to the walls
  is not.
- **The flats' temperature comes from one 3D case,** recipe A at 1,200 sccm with the 750 °C preheat. It was shifted
  with the set point alone; the flow and the preheat stayed at that case's values. The low point therefore gets the center point's 665 °C.
- **Deposition was run on the modeled furnace profile only.** The profile study (`../profile/`) shows the profile
  moves the gas's time above 700 °C by up to two times. A steeper profile would also cool the wall's shoulders and
  cut the deposit there; the peak, at the set point, would move less.
- **The optics are simple:** normal incidence, a uniform film, one wavelength for the backlight, and indices that
  bracket rather than measure the deposit. The soot-like index is recalled from Bond and Bergstrom 2006 and
  was not re-read. Real deposits are patchy, and a patchy film dims less for the same mass.
- **The coupon's drift is an upper estimate** from a radiation balance. The quartz's transmission is an agent
  value. The film's index over 0.2 to 3.5 µm is held at its 460 nm value.
- **Oxidation:** Smith's correlation is for impure chars, with 2 to 3 orders of scatter. Order one in oxygen is
  assumed. The closed-loop end rule is there because of this.
- **Not modeled:** the first run after a bake (oxygen and water left on the quartz, a clean wall that takes up
  carbon differently); deposits on the sled, the carrier and the load lock; and quartz devitrification from repeated
  bakes (the second tube in PR 87's plan is the check).
- **The catalyst case is an upper bound.** The 1 cm² area is assumed. How often a flake lands is
  unknown. The camera would see it as a forest growing on a flat, and as a backlight that a bake no longer restores
  (agent reasoning: iron oxide also absorbs blue light).

## Files

| File | What it is |
|---|---|
| `along_tube.py` | 1D model and CRECK along the whole tube at the four points → `out/along_<point>.csv`, `out/along_summary.json` |
| `deposition.py` | deposition, optics, coupon drift, bore emissivity, oxidation, bakes, catalyst case → `out/deposition.json`, `out/twin_fouling.json`, `out/transmission_curves.json`, `out/deposition_<point>.csv`, `out/deposition.log` |
| `figures.py` | the two figures → `out/figures/deposition_per_run.png`, `out/figures/flats_transmission.png` (each with a `.json` of its numbers and sources; both pass the style checks) |

Rerun, from `simulation/coupled-cht/options/` (Python 3.12 with Cantera 3.2; one thread is enough):

```
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python transient-c/deposition/along_tube.py      # a few minutes: four CRECK marches along the tube
python transient-c/deposition/deposition.py      # a few minutes: needs ../sweep-c/out/3d/ and coupon_fits.json
python transient-c/deposition/figures.py
```
