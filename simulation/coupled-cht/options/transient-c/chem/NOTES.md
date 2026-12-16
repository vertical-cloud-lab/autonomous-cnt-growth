# Option C over time: the gas the catalyst sees after the switch

**SIMULATED, agent-run, nothing measured.** Part 2 of the transient study on issue 84: time-dependent gas chemistry
at the catalyst (x = 0) for option C, the proposed hot-wall tube (DEC-340, agent-proposed). It builds on PR 89's 1D
tube model (`../c_gas1d.py`) and its CRECK plug-flow march (`../sweep-c/run1d.py`) without changing them, at the four
points of `../cases.py`. Script: `transient_chem.py`; figures and tables: `figures.py`; results in `out/`.

## What it answers

1. After the mass flow controllers switch from the pre-growth gas to the growth gas, how long until the catalyst sees
   ethylene, acetylene and benzene within 5 % and 1 % of their steady levels?
2. What do the first minutes deliver (ethylene, acetylene, methane, the other unsaturated species, benzene and the
   other tar species, water)?
3. With water in the growth gas (0, 50, 100, 200 ppm at the center), how long until the catalyst sees the set water
   within 10 %?

## The results in plain words

- **About 50 s from the valve switch to steady gas.** At the center (1,500 sccm, 750 °C, preheat off) the first
  ethylene reaches the catalyst 27 s after the switch, and ethylene is within 5 % of steady at 50 s and within 1 % at
  55 s. Across the four points and both ways of switching, "within 5 %" falls between 43 and 50 s, and "within 1 %"
  between 47 and 55 s. Benzene reaches steady 2 to 3 s after ethylene; acetylene follows ethylene within about 2 s.
- **Most of the delay is the cold inlet.** At the center the gas crosses about 0.6 m of tube near room temperature at
  1.8 cm/s, which takes about 31 s of the 38 s from the inlet to the coupon. The 2 m feed line adds 1.1 to 1.8 s. The
  front spreads by about 5 s (one standard deviation) on the way.
- **The first minutes deliver less than steady gas, and slightly cleaner gas.** At the center the first 60 s carry as
  much ethylene as 21 s of steady flow, and the first 120 s as much as 81 s. Tar lags a little more: the first 60 s
  carry 17 s worth. Over a run the switch costs the equivalent of 39 s of steady ethylene and 43 s of tar. The twin
  should start the growth clock at the switch plus about 40 s (the mean arrival), not at the switch.
- **Switching H2 first changes little.** Starting from H2 alone and then adding the ethylene (the BYU way) moves the
  times by 3.2 s or less.
- **Mixing at the inlet adds about 8 s.** If the 1/4 in. jet mixes the first 88 mm of the tube (two diameters),
  ethylene is within 5 % at 58 s instead of 50 s.
- **Layering is the largest unknown.** The model mixes the two gases only by dispersion. But argon (with the same H2)
  is 40 % denser (a 34 % density contrast) than the growth gas, so in the horizontal tube the growth gas can run along the top of the cold
  inlet as a thin layer 7 to 11 times faster than the mean flow, and reach the hot zone in 3 to 4 s instead of about
  31 s. Then the first ethylene could reach the catalyst at about 10 s, and the last of the argon would have to be
  swept out from under the layer, so "within 5 %" could come later than 50 s; this model cannot say how much. Switching
  H2 first is worse: the growth gas is 8.5 times denser than H2 and would run along the bottom of the tube. A purge of the same density does not layer: 2 parts argon to 1 part helium in place of the ethylene
  (both controllers are on the BOM) matches ethylene's molar mass within 0.5 %.
- **Fed as water, the walls hold the water back for seconds, not minutes.** The steel feed line and the cold quartz
  inlet take up water until they hold what their isotherm asks for. At the center, with the walls' capacity from low
  to high, the water front lags the gas by 4 to 34 s at 50 ppm, 2.5 to 26 s at 100 ppm and 1.6 to 20 s at 200 ppm.
  The catalyst sees the set water within 10 % at 51 to 81 s (50 ppm), 50 to 73 s (100 ppm) and 49 to 67 s (200 ppm),
  against 47 s for the gas itself. The central case is 58, 55 and 52 s.
- **Made from O2, as DEC-303 plans, most of the oxygen does not become water.** DEC-303 burns 1 % O2 in Ar with the
  H2, sized for two waters per O2. With the growth gas's 58 % ethylene present, the model turns only 21 % of the
  target into water at the center (21 ppm of 100), leaves 40 % of the oxygen as O2 at the catalyst (20 ppm), and puts
  the rest into CO (21 ppm), formaldehyde (10 ppm) and other aldehydes. Even PR 89's recipe A with the preheat at
  750 °C (today's DEC-303 setting) gives 40 ppm of 100, with CO taking the rest. The O2 also raises the tar at the
  catalyst by 25 to 62 % (50 to 200 ppm targets). Water made this way does arrive with the gas (within 10 % of its
  own level at 48 s), since O2 does not stick to cold walls.
- **The walls' memory after a wet run is short.** When the water is turned off, the walls bleed it back: at the
  center about 0.4 ppm after 5 min and 0.1 ppm after 10 min (central case; 2.2 and 0.4 ppm at high capacity). That is
  below REQ-305's 10 ppm dry baseline within a minute in the central case, and within 5 minutes at high capacity.

## Tables

### Table 1. Timing at the catalyst, by point and switch (dry)

Time is from the valve switch at the controllers. "Argon first": argon in place of the ethylene, the same H2 and the
same total flow (`../cases.py`). "H2 first": H2 alone at its growth flow, then the ethylene added.

| Point | Switch | Feed line, s | Inlet to coupon, s | Spread (1 SD), s | First ethylene (1 %), s | Ethylene within 5 % / 1 %, s | Acetylene within 5 % / 1 %, s | Benzene within 5 % / 1 %, s |
|---|---|---|---|---|---|---|---|---|
| center, 1,500 sccm, 750 °C, preheat off | argon first | 1.22 | 38.1 | 5.4 | 27.0 | 49.7 / 54.7 | 49.5 / 54.5 | 52.9 / 57.4 |
| center | H2 first | 1.22 | 38.1 | 5.1 | 27.8 | 48.9 / 53.4 | 47.1 / 51.8 | 51.3 / 55.4 |
| low, 1,000 sccm, 750 °C, preheat 650 °C | argon first | 1.82 | 33.5 | 4.8 | 24.7 | 44.4 / 48.7 | 43.9 / 48.2 | 47.1 / 51.0 |
| low | H2 first | 1.82 | 33.5 | 5.7 | 22.8 | 46.6 / 51.9 | 44.4 / 50.0 | 49.2 / 54.1 |
| high725, 1,700 sccm, 725 °C, preheat off | argon first | 1.07 | 33.9 | 5.0 | 23.6 | 44.6 / 49.2 | 44.7 / 49.3 | 47.6 / 51.8 |
| high725 | H2 first | 1.07 | 33.9 | 4.5 | 24.8 | 43.4 / 47.3 | 41.9 / 46.1 | 45.8 / 49.4 |
| high775, 1,700 sccm, 775 °C, preheat off | argon first | 1.07 | 33.6 | 4.9 | 23.4 | 44.3 / 48.9 | 44.2 / 48.8 | 47.1 / 51.3 |
| high775 | H2 first | 1.07 | 33.6 | 4.5 | 24.6 | 43.2 / 47.1 | 41.5 / 45.7 | 45.2 / 48.8 |
| center, 88 mm mixed at the inlet | argon first | 1.22 | 38.1 plus 4.9 | 5.4 | 29.4 | 58.1 / 66.3 | 57.9 / 66.0 | 63.2 / 71.2 |

The low point's inlet-to-coupon time is shorter than the center's despite less flow, because its preheat warms and
speeds up the gas upstream.

### Table 2. Steady gas at the catalyst (PR 89's plug-flow chemistry along the 1D history)

| Point | Coupon, °C | Ethylene, % | Acetylene, ppm | Methane, ppm | Other unsaturated, ppm | Tar, ppm | Benzene, ppm |
|---|---|---|---|---|---|---|---|
| center | 737.1 | 57.0 | 268 | 746 | 2,619 | 109 | 5.1 |
| low | 737.8 | 52.4 | 664 | 9,073 | 12,869 | 1,627 | 197 |
| high725 | 711.6 | 58.1 | 79 | 69 | 332 | 6 | 0.2 |
| high775 | 761.6 | 56.3 | 396 | 1,405 | 4,282 | 220 | 11.4 |

"Other unsaturated" is `common.ACTIVE` without acetylene (C2H3, C3H4-P, C3H4-A, C3H3, C3H2, C4H2, C4H3, C4H4, C4H5,
C4H6, C3H6, C3H5-A, C3H5-S, C3H5-T); "tar" is `common.TAR` (C6H6, C6H5, C10H8, C5H6, C5H5, fulvene, MCPTD). The
coupon temperature is PR 89's 3D-fitted steady value (`../sweep-c/coupon.py`), not a transient.

### Table 3. What the first minutes deliver at the center (argon first, dry)

Each entry is the time integral at the catalyst from the switch, given as the seconds of steady gas it equals.

| Window | Ethylene | Acetylene | Methane | Other unsaturated | Tar | Benzene |
|---|---|---|---|---|---|---|
| first 60 s | 20.7 | 20.9 | 17.4 | 18.0 | 17.1 | 15.9 |
| first 120 s | 80.7 | 80.9 | 77.4 | 78.0 | 77.1 | 75.9 |
| first 300 s | 260.7 | 260.9 | 257.4 | 258.0 | 257.1 | 255.9 |

The integrals in ppm·s for 60, 120, 180 and 300 s, for every point and switch, are in `out/cat_*.json` under
`delivered`.

### Table 4. Water fed as water at the center (1,500 sccm), with the walls' uptake

Wall capacity low, central, high: Freundlich exponent 1/n of 0.3, 0.45, 0.6, and cold quartz holding 0.5, 1 and 2 times
the steel's water per area.

| Set water | Water held by the walls at that level, µmol | Lag behind the gas, s | Within 10 % of the set water, s | Within 5 %, s |
|---|---|---|---|---|
| 50 ppm | 0.23 / 0.63 / 1.91 | 4.1 / 11.3 / 34.3 | 51.3 / 58.4 / 81.4 | 53.8 / 60.9 / 83.9 |
| 100 ppm | 0.28 / 0.86 / 2.90 | 2.5 / 7.7 / 26.0 | 49.7 / 54.8 / 73.1 | 52.2 / 57.4 / 75.6 |
| 200 ppm | 0.35 / 1.17 / 4.39 | 1.6 / 5.3 / 19.7 | 48.7 / 52.4 / 66.8 | 51.2 / 54.9 / 69.3 |
| gas itself (ethylene) | | | 47.1 | 49.7 |

Water the walls bleed back after the water is turned off (the same at any set level of 50 ppm or more), ppm at the
catalyst, low / central / high: 1 min 1.5 / 7.6 / still at the set level; 5 min 0.15 / 0.41 / 2.2; 10 min 0.06 /
0.12 / 0.39; 20 min 0.02 / 0.03 / 0.07; 30 min 0.012 / 0.016 / 0.025.

Water in the gas does not change the gas chemistry: at 200 ppm the steady acetylene, benzene and methane at the
catalyst move by 0.1 % or less.

### Table 5. Water made from O2 (DEC-303's method), for a 100 ppm target

O2 from 1 % O2 in Ar at half the water target, mixed into the growth gas. "Hot" is the gas's time above 500 °C before
the coupon in the 1D history.

| Case | Gas above 500 °C, s | Water at the catalyst, ppm of 100 | O2 left, ppm | CO, ppm | Formaldehyde, ppm |
|---|---|---|---|---|---|
| center (preheat off) | 1.95 | 20.7 | 19.9 | 20.6 | 10.3 |
| low (preheat 650 °C) | 10.8 | 37.9 | 0.9 | 57.5 | 4.5 |
| high725 (preheat off) | 1.70 | 8.4 | 36.7 | 7.0 | 5.8 |
| high775 (preheat off) | 1.70 | 23.1 | 16.3 | 26.8 | 10.1 |
| PR 89 recipe A, 1,200 sccm, preheat off | 2.63 | 29.7 | 8.3 | 37.4 | 9.8 |
| recipe A, preheat 650 °C | 8.96 | 35.2 | 3.1 | 46.9 | 7.6 |
| recipe A, preheat 750 °C (today's DEC-303 setting) | 9.10 | 39.7 | 0.0 | 76.5 | 0.2 |
| recipe A, preheat 850 °C | 9.17 | 32.8 | 0.0 | 81.6 | 0.0 |

At the center, targets of 50 and 200 ppm give 9.7 and 45.4 ppm. With the preheat at 750 or 850 °C the cracking and
hydrogenation shrink the gas's total moles by 13 to 14 %, so the oxygen species' mole fractions add up to more
than the 100 ppm of oxygen atoms fed; as a share of the oxygen, water is 34 % at 750 °C and 29 % at 850 °C. With the
O2 in, the tar at the center rises from 109 ppm (dry) to 136, 152 and 177 ppm, and benzene from 5.1 to 6.8, 7.8 and
9.4 ppm, for 50, 100 and 200 ppm targets.

### Table 6. Layering at the switch (order of magnitude)

Density contrast across the front in the cold inlet, and the speed of the gravity current it would drive along the
tube's top or bottom, two ways: a full-depth lock exchange, 0.5 (g' H)^0.5 with H the 44 mm bore (Benjamin 1968;
Shin, Dalziel and Linden 2004), and a current fed at the inflow rate, (g' q)^(1/3) with q the flow per unit width
(dimensional analysis, coefficient of order one). At the center the mean speed in the cold inlet is 1.78 cm/s, and
the mean flow alone crosses 0.55 m of cold tube in 31 s.

| Pre-growth gas (center) | Growth gas is | Density contrast | Current, m/s | Times the mean speed | Crosses 0.55 m in, s |
|---|---|---|---|---|---|
| argon, same H2 | lighter | 34 % | 0.13 to 0.19 | 7 to 11 | 2.6 to 3.8 |
| H2 alone | heavier | 158 % | 0.21 to 0.41 | 12 to 23 | 1.3 to 2.4 |
| same density (N2, or 2 Ar : 1 He) | (matched) | 0.1 % | 0.012 to 0.020 | 0.7 to 1.1 | about 31 (no layering) |

At the low point (1.18 cm/s) the argon current is 9 to 16 times the mean speed; at high flow (2.0 cm/s), 6.5 to 9.5
times. The argon layer would be about 4 to 5 mm thick.

## The model

1. **Transport, without chemistry.** The tube from the inlet coupling (x = -800 mm) to the coupon is a chain of
   stirred tanks in series. The gas's speed and temperature come from PR 89's steady 1D history of the growth gas at
   the point's flow and set points (5 mm rings). Each tank holds as many rings as make its variance, tau^2, equal to
   the rings' Taylor-Aris dispersion variance, 2 D_eff dx / u^3 (open-open dispersion model at large Péclet number,
   Levenspiel 1999, ch. 13; tanks in series, ch. 14), with D_eff = D_m + u^2 R^2 / (48 D_m) (Taylor 1953; Aris 1956).
   D_m is the mole-based mixture-averaged diffusivity of ethylene in the front's middle (half growth gas, half
   pre-growth gas) at the local gas temperature (Cantera `mix_diff_coeffs_mole`, CRECK transport). That gives 32 to
   51 tanks, 5 to 20 mm long. The chain's step response is integrated exactly (matrix exponential). The feed line adds
   a plug-flow delay and its own Taylor-Aris spread. The inlet-mixing case adds one well-mixed tank of 88 mm.
2. **Chemistry: mix, then react.** The gas entering at time t is a fraction f of growth gas and 1 - f of pre-growth
   gas. For f on a grid (0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3 to 0.9 in steps of 0.1, 0.95, 1), the mixture is marched
   through the steady 1D history with PR 89's CRECK plug-flow march, giving every species at the coupon. The species
   at the catalyst at time t are those of the f the transport chain delivers then (linear in f between grid points).
   This holds because the gas reacts for only 1 to 10 s (above 500 °C) while the front takes about 20 s to pass, so
   a parcel's f barely changes while it reacts. `check_split()` tests it (below).
3. **Water fed as water.** Water arrives with the growth gas, and the walls take it up first. On a favorable isotherm
   the uptake front stays sharp, so the water lags the gas by the walls' inventory at the set level divided by the
   water feed rate (local equilibrium). The walls are the steel feed line (bore plus 100 cm² of controller, valve and
   fitting internals) and the quartz inlet where the 1D wall temperature is below 100 °C, fading to none at 200 °C
   (590 mm of tube at the center, 0.082 m²). The isotherm is Freundlich, q = q(0.95 ppm) (c / 0.95 ppm)^(1/n),
   calibrated on the breakthrough of US 5,479,727 (below). After the water is turned off, the walls' bleed follows the
   local-equilibrium desorption wave, slowed by the factor (4.2) by which the patent's measured dry-down is slower
   than local equilibrium predicts.
4. **Water made from O2.** The same as 2, with O2 from 1 % O2 in Ar at half the water target added to the growth gas.
   The O2 meets the walls only where they are cold, and O2 does not adsorb there, so there is no wall lag.
5. **Layering.** Not in the model: Table 6 gives the order-of-magnitude estimate that shows when it matters.

## Constants and their sources

| Quantity | Value | Source |
|---|---|---|
| Tube bore, inlet, coupon | 44 mm (50 mm outside), x = -800 mm, x = 0 | option C (DEC-340), `../c_gas1d.py` |
| Gas temperatures and ring residence times | steady 1D history of the growth gas, 5 mm rings | PR 89's model, `../c_gas1d.py solve()` |
| Gas chemistry | CRECK C1-C3 HT (2003 release), 114 species | `../../chem/mechanisms.py`; PR 89's `run1d.march` |
| Four points and pre-growth gases | 1,000 to 1,700 sccm, recipe A's ratio (C2H4:H2 1.4) | `../cases.py` (from PR 89's window) |
| Room temperature, pressure | 22 °C, 1 atm | `../cases.py`, `../sweep-c/common.py` |
| sccm reference | 0 °C, 1 atm | repo convention |
| Feed line | 2.0 m of 1/4 in. OD x 0.035 in. wall electropolished 316L, 4.57 mm bore | agent-assumed; nothing in the repo fixes it |
| Extra wetted steel | 100 cm² (controllers, valves, fittings) | agent-assumed |
| Inlet mixing (sensitivity) | 88 mm well mixed (two tube diameters) | agent-assumed |
| Ethylene's diffusivity in the front's middle | 3.1e-5 m²/s cold, 2.7e-4 m²/s at the coupon (center) | Cantera 3.2 `mix_diff_coeffs_mole`, CRECK transport |
| Taylor-Aris dispersion | D_eff = D_m + u²R²/(48 D_m): 1.3e-4 m²/s cold, 4.1e-4 m²/s at the coupon (center) | Taylor 1953, doi:10.1098/rspa.1953.0139; Aris 1956, doi:10.1098/rspa.1956.0065 |
| Dispersion variance; tanks in series | 2 D_eff L / u³; tau² per tank | Levenspiel, Chemical Reaction Engineering, 3rd ed. (Wiley, 1999), ch. 13 and 14 |
| Water on electropolished 316L at 0.95 ppm | 8.8e-7 mol/m² (5.3e13 molecules/cm², about 0.05 monolayer) | from US 5,479,727 Example 3: 12 m of 1/4 in. tubing, 950 ppb in N2, 500 sccm, "a delay of 7.5 min. until the moisture front is detected at the tube outlet" (mass balance: t_front = tau (1 + 4q / (d c))) |
| Dry-down calibration | 100 ppb in 48 min at 500 sccm and 14.7 psia, from equilibrium at 950 ppb | US 5,479,727 Example 2 ("The untreated tubing dries down to 100 ppb in 48 min.") |
| Freundlich exponent 1/n | 0.3, 0.45, 0.6 | agent-chosen range; Freundlich fits water on stainless steel best, with under one monolayer at 8e-5 to 1e-2 mbar (Sefa, Šetina and Erjavec, Mater. Tehnol. 48(1), 119-124, 2014; abstract read) |
| Cold quartz per area, against steel | 0.5, 1, 2 | agent-chosen; a full first water layer on quartz holds 11.8 molecules/nm² (OSTI 1843705, J. Phys. Chem. C 2022; excerpt read); the central isotherm puts 4.3 molecules/nm² on the walls at 100 ppm, and the high case puts more than a full first layer on the quartz, so it is an upper bound |
| Which quartz is cold | full below 100 °C, none above 200 °C (1D wall temperature) | agent-chosen |
| Slow desorption | dry-down 4.2 times slower than local equilibrium | US 5,479,727 Example 2 against the isotherm; slow desorption of strongly held water (Haider and Shadman, IEEE Trans. CHMT 14(3), 507-511, 1991, doi:10.1109/33.83935; abstract only) |
| O2 source | 1 % O2 in Ar, two H2O per O2 | DEC-303; BOM G62; `design/growth/analysis/sizing.py` S3; Robofurnace (Oliver et al., Rev. Sci. Instrum. 84, 115105, 2013, doi:10.1063/1.4826275) |
| Gravity current speed | 0.5 (g' H)^0.5 | Benjamin, J. Fluid Mech. 31, 209-248 (1968), doi:10.1017/S0022112068000133; Shin, Dalziel and Linden, J. Fluid Mech. 521, 1-34 (2004), doi:10.1017/S002211200400165X |

## Checks

- **This path reproduces PR 89.** Marching recipe A (1,200 sccm, 750 °C) through this script's path gives 455.57 ppm
  acetylene at the coupon with the preheat off and 951.66 ppm with it at 750 °C, against PR 89's 455.6 and 951.7
  (`out/check_recipe_a.json`).
- **The tank chain matches the dispersion model's analytic step response.** Against the inverse Gaussian with the
  same mean and variance, the largest difference in the delivered fraction is 0.020 to 0.031 at every point (0.027 at
  the center); against a Gaussian, 0.032 at the center (`transport` in each `out/cat_*.json`). The inlet-mixing case
  is not a pure dispersion model (0.29).
- **Mix, then react, against a chain of reacting tanks.** At the center, the 8 tanks above 500 °C (the last 110 mm)
  were run as Cantera constant-pressure reactors with the transport split around the chemistry (Strang splitting,
  0.1 s steps, 15 to 75 s), the colder tanks carrying the front only (`out/check_split_center.json`, 312 s of
  computing). The times to within 5 % agree within 0.7 s (ethylene 49.7 and 49.7 s, acetylene 49.7 and 49.5 s,
  benzene 53.6 and 52.9 s, methane 52.4 and 51.9 s), and the normalized curves within 0.01 for ethylene and acetylene,
  0.03 for methane and 0.06 for benzene. The steady levels differ for the minor products: with back-mixing in the hot zone,
  benzene is 2.3 times and methane 1.45 times the plug-flow value, while ethylene and acetylene are within 4.4 %. So
  the shortcut is good for when the gas arrives; for how much benzene, plug flow (this study's and PR 89's) may read
  about 2 times low at the center, on top of CRECK's own benzene under-prediction noted in PR 89.
- **The figures** pass the style checks (`out/figures/*.json`, `checks: pass`).

## Limits

- **Layering is not modeled** (Table 6). With plain argon or the H2-first switch, the first ethylene likely reaches
  the catalyst much earlier (about 10 s) and the approach to steady is not predicted here. Settle it with a 3D
  transient whose density follows the composition, or measure it: sample the gas at the coupon position (a capillary
  to a mass spectrometer or a thermal conductivity detector) while switching, cold, in Rob's tube furnace.
- **Taylor-Aris is marginal in the cold inlet.** The gas spends about 31 s there against a radial mixing time
  (R²/D_m) of 16 s, so the real front is more skewed (an earlier first trace and a longer tail) than the chain gives.
  As a bound: with half the Taylor-Aris dispersion, the first ethylene comes at 30 s and ethylene is within 5 % at
  47 s (1 %: 51 s); with double, at 23 s and 54 s (1 %: 61 s), against 27 and 50 s (`out/cat_center_argon_w0_disp*`).
  The first-minute integrals do not change (they follow the mean arrival).
- **Mix, then react** is checked for timing only; see the back-mixing result above for steady minor products.
- **Fixed temperatures.** The gas follows the steady 1D history of the growth gas at the growth flow. The coupon
  temperature in the CSVs is PR 89's steady value; the coupon's own transient after loading comes from the two-way
  runs. For the H2-first switch the total flow jumps (625 to 1,500 sccm at the center) and the gas temperatures take
  a few seconds to settle, which is not modeled.
- **Water: one data point.** The isotherm rests on one published breakthrough, taken at its first appearance (so it
  reads low), at 0.95 ppm, extrapolated 50 to 200 times in concentration. The breakthrough's pressure is not restated
  in the patent; if it was the 25 psia of the equilibration, the water held at our pressure is about 20 % lower,
  inside the band. The dry-down factor also contains the analyzer's response. Uptake is taken as fast (local
  equilibrium); if it were as slow as the dry-down, the lag would be up to about 4 times longer (central case at
  50 ppm: 47 s instead of 11 s). Water released by the carrier, sled and load lock after loading, and by heated parts
  during heat-up, is not included. The growth BOM's hygrometer (G44) sits on the exhaust, so it reads later than the
  catalyst sees.
- **O2 path: gas-phase chemistry only.** Hot quartz, and any steel in the hot zone, could help H2 and O2 make water
  on the surface; the CRECK mechanism's oxidation of ethylene at ppm-level O2 near 700 °C is not checked against data
  here; and the result depends on the gas's thermal history, which rests on the unmeasured furnace wall profile.
- **Agent-assumed plumbing.** The feed line's length and internals are assumptions. The line's delay (1 to 2 s)
  hardly matters; its wetted area is about a third of the water-holding area in the central case.
- **Mechanism.** CRECK's limits below 800 °C (PR 89: mechanisms differ 10 to 100 times on minor species; benzene
  under-predicted 2.5 to 17 times) apply to every tar and benzene number here.

## What this suggests (for the main thread and Rob and Sterling; no record changed here)

- **In the model, DEC-303's water source does not work as sized in option C.** Burned in ethylene-rich gas, the O2 gives a fifth
  of the planned water at the center and leaves O2 and CO at the catalyst. Either burn the O2 with H2 alone before the
  ethylene joins (on a heated catalyst, or in the preheat furnace with only the H2 stream through it), or feed water
  directly (a bubbler or a permeation source) and accept the walls' lag of seconds. POC-304 should measure water, O2
  and CO downstream with ethylene flowing, not with H2 alone.
- **Use a purge of the growth gas's density** (2 Ar : 1 He in place of the ethylene, same H2), or measure the switch
  once, so the start of growth is known.
- **Start the twin's growth clock at the switch plus about 40 s** (the mean arrival at the catalyst), and treat the
  first 50 s as a ramp with the CSVs here.

## For fork A (catalyst kinetics)

- `out/cat_<point>_<argon|byu>_w0.csv`: all four points, both switches, dry. Columns `t_s,T_C,f_growth,X_C2H4,X_C2H2,
  X_ACT_other,X_TAR,X_H2,X_H2O,X_CH4,X_C2H6,X_C6H6`: mole fractions at the catalyst, t = 0 at the valve switch, 0.05 s
  steps to 300 s. `T_C` is the coupon's steady temperature (PR 89's fits). `f_growth` is the delivered growth-gas
  fraction.
- `out/cat_<case>_species.csv`: every species above 1 ppb at steady, plus H2O and Ar, every 0.5 s.
- `out/cat_center_argon_w{50,100,200}.csv`: water fed as water; `X_H2O` is the central wall case;
  `out/water_center_argon_w{50,100,200}.csv` has the low, central and high cases in ppm.
- `out/cat_center_argon_w{50,100,200}_o2.csv`: water made from O2; `X_H2O` is the water the O2 makes; O2, CO and the
  aldehydes are in the `_species` file.
- `out/cat_center_argon_w0_mix88mm.csv`: the inlet-mixing sensitivity.
- Each `out/cat_*.json` holds the settings, transport numbers, steady values, settle times, first-minute integrals
  and lost seconds.

## Files

| File | What |
|---|---|
| `transient_chem.py` | the model and every run below |
| `figures.py` | `out/summary.csv`, `out/summary.md` and the two figures |
| `out/cat_*.csv`, `out/cat_*_species.csv`, `out/cat_*.json` | time series and summaries per case (17 cases, including the dispersion bounds `_disp0.5x` and `_disp2x`) |
| `out/water_center.json`, `out/water_center_argon_w*.csv` | water fed as water: calibration, wall areas, lags, bleed |
| `out/o2_water_center.json`, `out/o2_recipe_a.json` | water made from O2 at the four points and at recipe A against the preheat |
| `out/check_recipe_a.json`, `out/check_split_center.json`, `out/check_split_center.csv` | the checks |
| `out/stratification.json` | layering estimates (Table 6) |
| `out/figures/chem_switch.png`, `chem_water.png` (+ `.json`) | Doumont figures with their sources, numbers and checks |
| `out/cache/` | per-case chemistry tables (`pfr_*.npz`) and coupon temperatures; rebuilt if missing |
| `out/log_*.txt` | run logs |

![The switch](out/figures/chem_switch.png)

![Water](out/figures/chem_water.png)

## Rerun

With the repo's Cantera environment (Cantera 3.2), from this folder, one process at a time:

    python transient_chem.py check_recipe_a
    for p in center low high725 high775; do python transient_chem.py $p --style argon; python transient_chem.py $p --style byu; done
    python transient_chem.py center --mix 0.088
    python transient_chem.py center --refine 2; python transient_chem.py center --refine 0.5
    python transient_chem.py water
    python transient_chem.py o2
    python transient_chem.py o2_recipe_a
    python transient_chem.py check_split
    python transient_chem.py strat
    python figures.py

Each point takes 1 to 8 minutes on a loaded runner (the chemistry tables are cached in `out/cache/`); `check_split`
took 5 minutes.
