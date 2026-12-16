# Catalyst and surface kinetics over a run (option C transients, part 3)

Agent-built and agent-run (issue 84). Every number below is a model output or a literature value read from the
twin's datasets; nothing here was measured for option C. The model is fitted on other groups' reactors and carried
to option C through BYU's reactor offsets.

## What the model is

`catalyst.py` follows one catalyst film (Fe on Al2O3) and its forest through a run, minute by minute. Its states:

| State | What it stands for | Equation (t in minutes) |
|---|---|---|
| phi | reduced (metallic) share of the Fe | reduced by H2 (and the hydrocarbon at half H2's strength) with time constant tau_red; bulk oxidation only if X_H2O / X_H2 exceeds the Fe/FeO equilibrium ratio |
| n | particle number, relative to the fresh film | dn/dt = -k_n W n^2 (ripening and subsurface loss), slowed by water, W = 1 / (1 + ppm / w_rip) |
| theta | incubation (carbon saturation, cap nucleation) | dtheta/dt = (1 - theta) / tau_inc, tau_inc = tau_inc0 (10 kPa / J) Arr(-E_v) |
| E_i | carbon layer on particle class i (16 classes, log-normal spread sig_m) | dE_i/dt = m_i kappa, kappa = [k_cl (J / 10 kPa)^nu_J + k_tar p_tar / 0.1 kPa] Arr(E_cl) Pi + kill |
| H | forest height | dH/dt = v_ref Arr(E_v) S(J) F_H2 F_w theta phi sum_i w_i exp(-E_i / R_v), until n sum_i w_i exp(-E_i) falls to f_c |

- **Carbon supply,** in kPa of ethylene equivalent: J = p_C2H4 + b_C2H2 p_C2H2 + b_act p_(C3H4, C4H2, C4H4, C4H6) + p_C3H6.
  - Methane and ethane feed nothing.
  - Tar (benzene, naphthalene, cyclopentadiene, fulvene, methylcyclopentadiene) feeds nothing and poisons through k_tar.
- **Saturation:** S(J) = (J / 10) / (1 + J / J_sat) (1 + 10 / J_sat), a Langmuir-type saturation of the supply.
- **Etching:** Pi = 1 / (1 + eps_H2 X_H2 + eps_w ppm / 100) is the share of new carbon layer that hardens before H2 and
  H2O etch it.
- **Too much water:** kill = k_ox (r / r_kill)^3, where r is water per hydrocarbon in per mille; it oxidizes the catalyst.
- **Rate factors:** F_H2 = exp(1.2 X_H2 - 2.5 X_H2^2) is the twin's H2 factor, kept so the models share it.
  F_w = 1 + w_amp (1 - exp(-ppm / w_half)) is a phenomenological water gain on the rate.
- **Backbone:** the encapsulation step follows Puretzky 2005's rate equations as Einarsson 2008 restates them. The
  initial rate goes as J exp(-Ea / kT), and the lifetime as k_sb / (k_cl J), so layer formation competes with carbon
  uptake.
- **Particle spread:** the log-normal spread of the particles' layer rates gives the slow decay and then the
  collective stop, as Bedewy 2009 describes. The per-tube rate decays R_v times more slowly than the live count, as
  in the twin.

Two forms give the same answer (`python catalyst.py check`: 305.78 against 305.78 µm on one constant condition):

- `curve_const()` and `terminal()`, closed form for constant conditions (used by the fit);
- `simulate()`, a stepper for any time series (anneal, reduce and growth in one record).

**Input for `python catalyst.py run <series.csv> [--draws N]`.** One row per time, linear between rows:

- `t_s`: time, s;
- `T_C`: coupon temperature, °C;
- `X_C2H4`, `X_C2H2`, `X_ACT_other` (C3H4-P + C3H4-A + C4H2 + C4H4 + C4H6), `X_TAR` (C6H6 + C10H8 + C5H6 + fulvene +
  MCPTD), `X_H2`, `X_H2O`: mole fractions at the catalyst;
- optional: `X_C3H6`, `P_kPa`.

Everything else is inert. Growth runs wherever J > 0, and BYU's reactor offsets are applied (`--reactor none` drops
them). The run writes `<series>_growth.csv` (t_s, rate_um_min, height_um, live_fraction, phi, n, theta, J) and a JSON
summary. `examples.py` writes example series for the four points in `series/`.

## Constants

Fitted constants: the value and the 68 % range from the Laplace covariance (`out/fit.json`). "Prior" is the
starting value and its spread (log-scaled unless marked "lin").

| Constant | Fitted | 68 % range | Prior | Source of the prior or the value |
|---|---|---|---|---|
| v_ref, µm/min at 750 °C, J = 10 kPa, dry, no H2 | 9.1 | 6.8 to 12.2 | 40, ×4.5 | fitted |
| E_v, eV (rate) | 1.41 | 1.30 to 1.52 | 1.5 ± 0.3 (lin) | Einarsson 2008 (arXiv:0708.1682, p. 6): 1.5 eV; Puretzky 2005's overall 2 eV and 1.6 eV for carbon bulk diffusion, both as cited there. Hart 2006 thesis: 1.4 eV (twin's compiled table, PDF pp. 109-112) |
| J_sat, kPa | 549 | 266 to 1132 | 300, ×2.7 | twin's p_sat (299 kPa) |
| b_C2H2, per molecule against ethylene | 29 | 25 to 35 | 30, ×4.5 | fitted, mostly on the SabreTube and Plata preheat series |
| b_act (C3H4, C4H2, C4H4, C4H6) | 1.9 | 0.2 to 16 | 30, ×4.5 | fitted; poorly set |
| tau_inc0, min at 750 °C and J = 10 kPa | 2.2 | 1.4 to 3.4 | 0.3, ×2.7 | fitted; an effective delay that includes each reactor's gas switching |
| k_cl, 1/min | 0.082 | 0.031 to 0.22 | 0.1, ×4.5 | fitted |
| nu_J (lifetime against supply) | 1.43 | 1.29 to 1.58 | 1.0 ± 0.3 (lin) | Puretzky 2005: lifetime ∝ 1/J (Einarsson 2008, Eq. 4, p. 5) |
| E_cl, eV (lifetime against temperature) | -0.05 | -0.27 to 0.16 | 1.0 ± 0.5 (lin) | fitted; the twin's E_tau is 0.42 ± 0.22 |
| k_tar, 1/min per 0.1 kPa of tar | 0.0066 | 0.0003 to 0.14 | 0.5, ×7.4 | fitted; tar barely needed |
| eps_H2 | 1.5 | 0.3 to 6.5 | 1, ×2.7 | prior-dominated (each reactor has one H2 fraction) |
| eps_w, per 100 ppm | 0.063 | 0.007 to 0.55 | 0.3, ×4.5 | fitted on Li 2016, which saw no lifetime change with water |
| w_amp | 1.28 | 0.77 to 2.14 | 1.6, ×1.6 | twin (Li 2016) |
| w_half, ppm | 27 | 15 to 48 | 20, ×2.0 | twin (28.5 ppm) |
| sig_m (log spread of particle layer rates) | 1.48 | 1.09 to 2.02 | 0.8, ×2.0 | fitted |
| R_v | 5.7 | 2.7 to 12.2 | 2, ×2.7 | twin, Bedewy 2009 |
| f_c (live fraction at the stop) | 0.12 | 0.07 to 0.22 | 0.12, ×1.5 | twin, Bedewy 2009 |
| k_n, 1/min at 750 °C, dry | 0.015 | 0.007 to 0.033 | 0.02, ×2.7 | fitted, weakly |
| t0_li, min (Li 2016's coupon heat-up after insertion) | 0.86 | 0.49 to 1.23 | 1 ± 1 (lin) | a reactor delay, not a catalyst constant |
| E_n, eV (ripening) | 2.0 | fixed | | assumed; no number found in the time box |
| w_rip, ppm (water that halves ripening) | 50 | fixed | | assumed; water slows ripening per Amama 2009 (Nano Lett. 9, 44), not read in full |
| tau_red0, min; E_red, eV | 0.5; 0.7 | fixed | | assumed (the catalyst is reduced within a minute at 700 to 780 °C, so they do not matter for the four points) |
| r_kill, per mille; k_ox, 1/min | 6; 0.5 | fixed | | assumed; r_kill is the twin's prior |
| Fe/FeO equilibrium X_H2O / X_H2 | 0.167 at 700 °C, 0.189 at 750 °C, 0.200 at 775 °C | computed | | NASA Glenn data in Cantera's `nasa_condensed.yaml` and `nasa_gas.yaml` (`fe_feo_ratio()`). At 200 ppm of water in 40 % H2 the ratio is 5e-4, about 380 times below it, so ppm-level water cannot oxidize bulk Fe here |

Reactor offsets, as log factors on rate (lv) and lifetime (lt), with SabreTube as the reference:

| Reactor | lv | lt |
|---|---|---|
| Plata | 2.47 ± 0.15 | -1.68 ± 0.24 |
| Hart | 0.08 ± 0.12 | 0.35 ± 0.40 |
| Li | 0.77 ± 0.22 | -1.25 ± 0.48 |
| BYU | 0.30 ± 0.47 | -0.01 ± 0.71 |

Plata's large lv absorbs the unstated platform temperature (750 °C assumed).

**Not read in full:**

- Puretzky 2005 (Appl. Phys. A 81, 223; doi 10.1007/s00339-005-3256-7): its forms are taken from Einarsson 2008's
  restatement (arXiv:0708.1682, Eqs. 2 to 5, pp. 4 to 6).
- Futaba 2005 (PRL 95, 056104): not reached, so none of its numbers is used.
- Sakurai 2012 and Kim 2010: not read.

## Fit

`fit.py` (scipy `least_squares`) fits 27 constants and offsets on 278 observations from 46 conditions. The gas at each
literature catalyst comes from CRECK (`chem_inputs.py`): isothermal plug flow through each source's preheater or hot
zone.

- **Residuals and weights:** residuals are log heights (with a 10 µm floor), log rates or log times. Each digitized
  curve is thinned to at most 12 points and weighted to count as 4 independent readings at 0.15 log units.
- **Priors:** they enter as extra residuals.
- **Uncertainty:** Laplace approximation, cov = s² (JᵀJ)⁻¹, with s² = 2.43 (the reduced chi-square of the data
  residuals).
- **Convergence:** two starts end at the same optimum (cost 319.1, `ftol` met), and no constant sits at a bound.

| Dataset (twin's file) | What was fitted | Conditions | Observations | RMS log residual | As a factor |
|---|---|---|---|---|---|
| Meshot 2008, Fig. 2 (doi 10.1063/1.2889497) | height curves, Ts 825 °C, Tp 1010 to 1120 °C | 4 | 48 | 0.18 | 1.20 |
| Bedewy 2009, Fig. 2b (doi 10.1021/jp904152v) | self-terminating curve | 1 | 12 | 0.07 | 1.07 |
| Meshot 2009, Fig. 8 (doi 10.1021/nn900446a) | rate, terminal height, lifetime, Ts 675 to 875 °C, Tp 900 to 1120 °C | 26 | 73 | 0.72 | 2.04 |
| Plata 2009 thesis, Fig. 4a, b (doi 10.1575/1912/2970) | curves (t ≥ 1 min, H ≥ 50 µm) and terminal thickness | 5 | 53 | 0.27 | 1.31 |
| Hart 2006 thesis, Ch. 7 (hdl 1721.1/38257) | fresh bx101 and heated-pipe bx106, bx107, bx109, bx116 | 5 | 60 | 0.29 | 1.33 |
| Li 2016, Fig. 8b, c (doi 10.1021/acs.jpcc.6b02878) | curves and 20 min rates at <15 (10 assumed), 40, 120, 450 ppm | 4 | 28 | 0.14 | 1.15 |
| BYU, 311/338 sccm at 750 °C | Syme 2019, 190 µm at 3 min; Fagergren 2018, 224 to 633 µm at 5.5 min; Olsen 2024, 1 mm at 30 min; Kane 2018, 1.3 mm at 50 min (BYU ScholarsArchive etd 7376, 8817, 10940, 7124) | 1 | 4 | 0.10 | 1.11 |

**Datasets held out or not used:**

- **Held out:** Hart 2006's tube-furnace runs (bx115, bx112, bx111, bx110, bx102, bx097, bx100), kept for the link
  test below.
- **Not used:**
  - Nessim 2009 (thesis Ch. 8): growth at a 414 to 519 °C substrate on Ta/Cu underlayers, far below this model's
    range, and its substrate warmed 95 K as the preheat rose, which confounds the preheat effect.
  - Bedewy 2009's gas- and temperature-induced stops.
  - Futaba 2005: no data reached.
- **Assumed:** 10 ppm of water wherever a source gives none, and 2 min (Hart: 5 min) of anneal at temperature.

## Which chemistry-to-growth link holds

`links.py` runs the three links on Hart 2006's tube-furnace series. No link was fitted on these runs: the twin did
not use them, and `fit.py` held them out.

- **The runs:** a platform at 810 °C, C2H4/H2 100/500 sccm, and the gas pretreated for about 3 s at 720 to 800 °C
  (22 mm tube, 30 cm heated zone).
- **The three links:**
  - this model (M3);
  - PR 89's species link (M2);
  - the twin's first-order law (M1).
- **How each is scored:** each link takes its rate and lifetime offsets from the fresh run alone (fit RMS 0.07 log),
  then predicts the pretreated runs at 3 s, with 1.5 and 4.5 s as the bracket.

| Pretreatment | Measured rate, 1 to 4 min (µm/min) | Measured height at 10 min (µm) | M3 rate / height | M2 rate / height | M1 rate / height (3 s) | M1 rate / height (1.5 s) |
|---|---|---|---|---|---|---|
| fresh (bx101) | 33 | 278 | 30 / 274 | 27 / 265 | 27 / 265 | 27 / 265 |
| 720 °C (bx115) | 75 | 675 | 25 / 231 | 21 / 207 | 63 / 616 | 31 / 308 |
| 740 °C (bx112) | 74 | 731 | 22 / 204 | 17 / 171 | 105 / 1012 | 40 / 397 |
| 760 °C (bx111) | 101 | 889 | 20 / 189 | 15 / 148 | 151 / 936 | 62 / 614 |
| 780 °C (bx110) | 98 | 860 | 21 / 201 | 15 / 145 | 168 / 690 (stopped) | 101 / 989 |
| 800 °C (bx102) | 96 | 932 | 25 / 230 | 15 / 152 | 86 / 459 (stopped) | 144 / 965 |

**What the measured runs show:**

- **The rate gain:** pretreated gas grew 2.3 to 3.1 times faster than fresh gas.
- **The gain saturates:** it was 75 µm/min at 720 to 740 °C and 96 to 101 µm/min at 760 to 800 °C.
- **No early stop:** every pretreated forest at 810 °C was still growing when the sensor lost it, at 1.1 to 1.6 mm.
  From 4 to 8 min the rate held at 82 to 99 % of its 1 to 4 min value, against 87 % for fresh gas.

**The twin's law (M1):**

- **Gain:** about right at 720 °C (3 s), but far too steep with temperature. At 1.5 s it climbs 4.6-fold from 720 to
  800 °C, and at 3 s 2.7-fold by 780 °C, where the measured rate rose 1.3-fold.
- **Lifetime:** at 3 s its tar penalty (L_pah 0.28, 0.17 and 0.11 at 760, 780 and 800 °C) stops growth after 6.3,
  3.8 and 2.3 min. Hart's forests kept growing past 10 min.
- **Scores:** rms log error 0.32 on the 1 to 4 min rate and 0.31 on the 5 min height.

**The species links (M2 and M3):**

- **Rate:** both predict 0.56 to 0.83 times the fresh rate. At 810 °C that is 3 to 5 times (M3) and 3.6 to 6.7 times
  (M2) below the measured rate (mean log error over all seven runs: -1.7 and -1.9).
- **Why:** CRECK turns 25 to 47 % of the carbon into ethane and methane in Hart's 83 % H2 tube. It leaves only 0.02 to
  0.11 % acetylene and 0.08 to 0.2 % C3 to C4 unsaturates. With the acetylene weight that the SabreTube and Plata
  preheat series allow (b_C2H2 = 29), that cannot make up the lost ethylene.
- **Lifetime:** both predict that growth continues, as measured.

**Verdict:**

- **Neither link holds as is.** On Hart's held-out tube-furnace series, the twin's first-order law gets the size of
  the rate gain only at 720 °C and wrongly stops growth within about 5 min at 780 to 800 °C. The species links, PR 89's
  and this kinetic model, get the continued growth right but miss the 2.3- to 3.1-fold rate gain entirely.
- **For option C:** the evidence sides with the species link on lifetime (no tar cliff for seconds at 720 to 800 °C),
  so the window's preheat and low-flow edges are probably set too tightly by the twin's law. Any rate gain from hot gas
  is probably underpredicted by both species links.

**What would decide it** (cheap, in Rob's tube):

1. **The gas at the coupon, during POC-301's preheat sweep.** Measure ethane, ethylene, acetylene and C4 by GC-MS or a
   residual gas analyzer, and water with a ppm hygrometer, at a fixed flow with the preheat off, at 650, 700 and
   750 °C. CRECK predicts ethane at 25 to 47 % of the carbon and acetylene under 0.1 %.
   - If acetylene or C4 run 10 times higher, the chemistry mechanism is the error.
   - If water rises with the preheat, the gain is water released by the hot quartz. This model's own water law gives
     1.5 to 1.6 times the rate going from 10 ppm to 50 or 100 ppm (2.1 to 2.3 times from dry).
2. **The same sweep with heights at 2, 5 and 10 min** (in-situ or interrupted). The twin's law predicts a lifetime
   cliff above 650 °C; Hart's data and the species links predict none.

## Option C's four points (dry, BYU's offsets)

The coupon temperatures are PR 89's 1D values: 737.1, 737.8, 712.1 and 762.1 °C. The gas at the catalyst is CRECK
along PR 89's 1D tube (`chem_inputs.py`, `optc_*`).

- **Uncertainty bands:** 16 to 84 % over 100 draws.
  - M3: draws of the Laplace covariance.
  - M1 and M2: draws of the twin's covariance, recomputed with PR 89's own functions (parameter draws only).
- **Lifetime:** t_c is the time at which growth stops, and tau_e the time for the live count to fall to 1/e.

| Point | Link | Peak rate, µm/min | tau_e, min | t_c, min | Height at 10 min, µm | Terminal height, µm |
|---|---|---|---|---|---|---|
| center: 1,500 sccm, 750 °C, preheat off | M3 | 49 (32 to 74) | 4.8 | 18.1 (10.6 to 40) | 406 (257 to 586) | 655 (397 to 1216) |
| | M2 | 32 (27 to 37) | 6.0 | 14.7 | 271 | 383 (274 to 474) |
| | M1 | 14 (12 to 16) | 8.9 | 22.0 | 126 | 257 (192 to 318) |
| low: 1,000 sccm, preheat 650 °C | M3 | 49 (32 to 75) | 4.8 | 18.3 (8.6 to 34) | 407 (256 to 585) | 662 (352 to 1101) |
| | M2 | 30 (26 to 36) | 5.6 | 13.7 | 258 | 343 (243 to 429) |
| | M1 | 43 (36 to 47) | 1.9 | 4.6 | 163 | 163 (85 to 186) |
| high725: 1,700 sccm, 725 °C | M3 | 31 (20 to 44) | 4.9 | 19.7 (12.5 to 48) | 260 (167 to 364) | 451 (276 to 894) |
| | M2 | 21 (18 to 24) | 6.9 | 22.1 | 168 | 339 (235 to 464) |
| | M1 | 7.9 (6.6 to 8.9) | 11.4 | 36.7 | 66 | 211 (152 to 263) |
| high775: 1,700 sccm, 775 °C | M3 | 76 (49 to 116) | 4.6 | 16.0 (9.3 to 33) | 616 (382 to 884) | 899 (555 to 1550) |
| | M2 | 47 (39 to 54) | 5.3 | 11.0 | 417 | 455 (328 to 553) |
| | M1 | 23 (19 to 26) | 7.7 | 15.9 | 207 | 319 (227 to 394) |

**How M3 differs from the twin's links:**

- **Heights:** M3's terminal heights are 1.3 to 2.0 times M2's and 2.1 to 4.1 times M1's.
- **The low corner:** M3 puts it level with the center (the 650 °C preheat costs nothing). M2 puts it 10 % lower, and
  M1 37 % lower (its tar penalty stops growth at 4.6 min).
- **Time to steady growth** (`examples.py`, the recipe's run with an assumed 60 s coupon heat-up and the gas switched
  as a step), measured from gas-on to 90 % of the peak rate:

  | Point | Time to 90 % of peak rate |
  |---|---|
  | center | 45 s (33 to 73) |
  | high725 | 65 s (49 to 119) |
  | high775 | 32 s (23 to 54) |

  This is the catalyst's incubation. It adds to the gas's own arrival time, which comes from the transient chemistry.
- **Before growth:** the catalyst is fully reduced (phi = 1.00) before gas-on, and ripening during the 8.5 min heat
  and reduce takes 5 % of the particles (with E_n assumed).
- **During the step:** growth does not stop within the 10 min growth step at any point. The live fraction is 0.19 to
  0.22 at gas-off, against the stop at 0.12.

## Water at the center (0, 10, 50, 100, 200 ppm)

10 ppm is added as a realistic "dry" for cylinder gas.

| Water, ppm | M3 rate, µm/min | M3 t_c, min | M3 height in the 10 min step, µm | M3 terminal height, µm | M2 terminal height, µm | M1 terminal height, µm |
|---|---|---|---|---|---|---|
| 0 | 49 | 18.1 | 407 (263 to 609) | 655 (397 to 1216) | 383 | 257 |
| 10 | 68 | 18.8 | 567 (448 to 904) | 940 (697 to 2159) | 739 | 497 |
| 50 | 102 | 20.6 | 848 (656 to 1319) | 1506 (1142 to 3980) | 1946 | 1307 |
| 100 | 111 | 21.9 | 922 (698 to 1457) | 1715 (1241 to 4811) | 2615 | 1757 |
| 200 | 113 | 23.5 | 942 (711 to 1507) | 1855 (1403 to 5866) | 3040 | 2042 |

**Water at 100 ppm, compared with dry:**

| | M3 | Twin's links (M2, M1) |
|---|---|---|
| Rate | 2.3 times | 2.6 times |
| Lifetime | 1.2 times | 2.6 times (M2: 14.7 to 38.7 min) |
| Height against 0 ppm | 2.6 times | 6.8 times |
| Height against 10 ppm | 1.8 times | 3.5 times |

So "about 7 times taller with 100 ppm water" (PR 89) rests on the twin's water lifetime gain.

**The one water dataset this model saw** is Li 2016 (775 °C hot-wall tube, 17 % C2H4). Li reports no change in lifetime
with moisture, and the fit follows it.

**M3 against Li's rate steps** (`out/li2016_check.csv`):

| Step, ppm | M3 | Li 2016 |
|---|---|---|
| 10 to 40 | 1.57 times | 1.30 times |
| 40 to 120 | 1.15 times | 1.086 times |
| 120 to 450 | 0.93 times | 1.056 times |

The dry end (0 to 10 ppm) is an extrapolation of the assumed exponential form; no fitted dataset sits below "<15 ppm".

**Settling it:** a water series at the center recipe in Rob's tube, at 0, 50, 100 and 200 ppm with a hygrometer, with
heights at 5, 10 and 20 min to separate rate from lifetime.

## Limits

- **Single literature numbers:** b_C2H2, nu_J and E_v are fitted on decoupled preheat series. The gas at those
  catalysts is CRECK's, which PR 89 found underpredicts benzene 2.5 to 17 times below 800 °C. A uniform bias of that
  kind folds into k_tar, which ends near zero.
- **Option C is beyond the fitted range:**
  - Its ethylene (58 % at 1 atm) lies above every fitted source except BYU (46 %).
  - Its heights rest on BYU's offsets, which four heights set (lv ± 0.47, lt ± 0.71: 1.6 times on rate and 2.0 times
    on lifetime at one standard deviation).
- **The incubation:**
  - tau_inc0 (2.2 min) is an effective delay. Its temperature dependence is tied to E_v.
  - The model misses Hart's 695 °C run badly (1 against 28 µm/min), and its incubation is not valid below about 700 °C.
- **Meshot 2009's summary:** fits only to a factor of 2.0. Its lifetimes vary non-monotonically with substrate
  temperature.
- **Uncertainty is probably understated:** the Laplace bands assume the curve weighting (4 readings per curve). A
  bootstrap over datasets was not run.
- **Not modeled:**
  - the catalyst's thickness and support;
  - Ostwald ripening's own activation energy (assumed 2 eV);
  - water's oxidation of the catalyst beyond the twin's r_kill form;
  - anything below 690 °C or above 875 °C at the catalyst.

## Files

| File | What it is |
|---|---|
| `catalyst.py` | the model, its stepper and the `run` and `check` CLI |
| `chem_inputs.py` → `out/chem_inputs.json` | CRECK gas at the catalyst for every literature condition and the four option C points |
| `fit.py` → `out/fit.json`, `out/fit_table.csv`, `out/fit_table.md`, `out/fit_points.csv` | the fit |
| `links.py` → `out/links_hart.csv`, `out/hart_measured.csv`, `out/links_points.csv`, `out/water.csv`, `out/li2016_check.csv`, `out/links.json` | the link test, the four points, the water series |
| `examples.py` → `series/*.csv`, `out/examples.csv`, `out/examples_curves.json` | example runs through the recipe |
| `figures.py` → `out/figures/kinetics_link_test.png`, `out/figures/kinetics_center_run.png` (and their JSON, checks pass) | the two figures |

**To rebuild:** set `OPENBLAS_NUM_THREADS`, `OMP_NUM_THREADS` and `MKL_NUM_THREADS` to 1, and set `TWIN_ROOT` to a
checkout of the twin-truth branch. Then run, in order:

```
python chem_inputs.py
python fit.py
python links.py
python examples.py
python figures.py
```
