# Forest growth-termination models: equations, published parameters, data (run 9 literature)

Literature support for run 9 of the simulation wave: fit population and collective termination
models to published growth data with parameter uncertainty, and decide which in-situ measurements
tell the models apart. Compiled 2026-12-11. Queries, engines and access routes are in
[`sources-termination.md`](sources-termination.md); the digitized data are in
[`../data/growth_curves/`](../data/growth_curves/README.md); the in-situ methods table is
[`../data/insitu_methods.csv`](../data/insitu_methods.csv).

**Status tags.** `verified-full-text`: equation or number read in the full text (publisher PDF on
the university network, or an open accepted manuscript or preprint), with page. `abstract-only`:
from the abstract (OpenAlex); the equations of those papers are **not** reproduced here because they
could not be read. `secondary`: restated in another paper that was read in full (named).

Symbols: H or L = forest height (array length), t = growth time, N = areal number density of growing
CNTs (cm^-2), m = areal mass (g cm^-2), rho = forest mass density, d = CNT outer diameter.


> **Labels.** This review numbers the published *mechanisms* L1 to L8. The hypotheses fitted in
> [`../termination/models.py`](../termination/models.py) are M1 to M5, and they map as follows:
> L1 (single lifetime) and L2 (Puretzky's catalyst rate equations, in their long-time form) are M1, every
> tube slowing; L4 (abrupt stop) is M1s; L5 (collective population, Bedewy and Hart) is M2 (fewer tubes,
> dead tubes carried, collective stop) or M4 (fewer tubes, each anchored where it stopped), and M3 adds
> slowing to M2; L6 (mechanical coupling) is what separates M2 (carried) from M4 (anchored); L3
> (diffusion through the forest) and L8 (carbon-starved supply) are M5, supply limited by height.
> L7 (catalyst ripening) has no kinetic law and would act through M1 or M4.

## 1. Summary

| ID | Model (source) | Termination mechanism | H(t) shape | Key published parameters | Status |
|---|---|---|---|---|---|
| L1 | Single-lifetime ("radioactive decay") catalyst deactivation (Futaba 2005; Einarsson 2008) | every catalyst loses activity at the same first-order rate | H = beta tau (1 - e^(-t/tau)), smooth saturation | supergrowth: beta = 207 um/min, tau = 4.74 min; ACCVD: tau = 4.5 +/- 2.5 min | verified-full-text |
| L2 | Catalyst rate-equation model: carbon flux, surface-bulk penetration, bulk diffusion, poisoning by a carbonaceous layer (Puretzky 2005) | carbonaceous layer covers the particle; high-T deactivation term | three exponentials; long-time = L1 with tau_term = alpha S0 n_m k_sb / (F_c1 k_cl) | E_sb = 2.2 eV, E_cl = 0, E_a1 = 0.6 eV, k_cl = 3e-3 s^-1, ... (Sect. 2.2) | verified-full-text |
| L3 | Feedstock diffusion through the forest (Grove-Deal form; Puretzky 2008; Xiang 2008; Louchev 2003; Zhu 2006) | supply falls as 1/H; no termination by itself | linear, then H ~ t^(1/2) | D = 0.36 cm^2 s^-1 fitted vs 0.16 Knudsen (Puretzky 2008); phi = 0.054 for 30 um ACCVD forests (Xiang) | verified-full-text (Puretzky 2008, Xiang preprint) |
| L4 | Abrupt self-termination as a separate event (Meshot & Hart 2008; Vinten 2010; Stadermann 2009) | a distinct event ends growth before the decay model saturates | L1 or linear, then a kink to dH/dt = 0 | Vinten: H_t from ~700 to ~200 um over 720-900 C, E = -1.0 +/- 0.5 eV (H_t) vs -2.0 +/- 0.5 eV (H_f = beta tau); ordinary least squares on the digitized Fig. 4 points gives -0.61 +/- 0.07 and -1.07 +/- 0.24 eV (sect. 2.4) | verified-full-text (Vinten); abstract-only (Meshot & Hart, Stadermann) |
| L5 | Collective population mechanism (Bedewy 2009, 2011, 2012, 2016) | number density N(t) rises (activation), plateaus, decays (deactivation); forest stops when N falls below the self-supporting density | H nearly linear; m(t) S-shaped (Gompertz) | threshold about 1e9 CNT cm^-2 (restated in Bedewy 2016); ETEM: logistic nucleation alpha ~ 229, tau_p ~ 3.2 s, k ~ 0.96; EELS tau_c ~ 6.1 min | secondary + verified-full-text (2016); abstract-only (2009, 2011, 2012) |
| L6 | Mechanical coupling and mechanochemistry (Han 2008; Bedewy & Hart 2013; Hart & Slocum 2006; Dee 2019; Maschmann 2015 FE) | forces between coupled CNTs of unequal rates load the catalysts; collapse when stress exceeds sigma_c(phi) | rate reduced by load; collapse at a height set by density decay | 0.16 nN per CNT output (Hart & Slocum); 10 pN to 1 nN per CNT, 100x force -> ~4x slower lengthening (Dee 2019) | verified-full-text (Dee 2019); abstract-only (others) |
| L7 | Catalyst morphology: Ostwald ripening and subsurface diffusion (Amama 2009; Kim 2010) | particles coarsen or sink into the support | gradual decay (no explicit kinetic law) | none quantitative in abstracts | abstract-only |
| L8 | Carbon-starved supply limit (Meshot 2020) | none; mass rate fixed by delivered carbon, so height rate rises as N decays | linear with late acceleration, then abrupt stop | eq. (1): dh/dt = SSA_G m_CNT_dot / (pi d), epsilon = 47.7 % | verified-full-text |

## 2. Models and equations

### 2.1 L1: single-lifetime decay (Futaba 2005; Einarsson 2008; also used by Vinten 2010 and Bedewy 2016)

Futaba et al., Phys. Rev. Lett. 95, 056104 (2005), doi:10.1103/PhysRevLett.95.056104,
p. 056104-2 (`verified-full-text`, APS PDF on the university network). Assumptions: identical
catalysts; height increase proportional to the number of active catalysts; the number that decays
proportional to the number active. Then

    dH/dt ∝ exp(-t/tau0)              (in-line, p. 056104-2; no equation number)
    H(t) = beta tau0 (1 - exp(-t/tau0)),   H_max = beta tau0

beta = initial growth rate (IGR), tau0 = characteristic catalyst lifetime. Fig. 1 (water-assisted
C2H4 CVD, one fixed condition): beta = 207 um/min, tau0 = 4.74 min, R^2 = 0.9940, H_max = 980 um
vs 970 um measured. Trends (p. 056104-2 and -3): with ethylene 25-300 sccm at 100 ppm water, IGR
rises and lifetime falls (curves cross); with water 50-290 ppm at 100 sccm ethylene, IGR, lifetime
and H_max rise together, peak near 140 ppm, then fall; H_max over all runs peaks at a
water/ethylene ratio of about 1/1000 (Fig. 5). Data: `futaba2005_fig1.csv`.

Einarsson et al., Carbon 46, 923 (2008), doi:10.1016/j.carbon.2008.02.021; preprint
arXiv:0708.1682v2, pp. 5-6 (`verified-full-text`, preprint). In-situ absorbance, alcohol CVD:

    (1) d gamma/dt = -gamma/tau        (2) gamma(t) = gamma0 exp(-t/tau)
    (3) L(t) = gamma0 tau (1 - exp(-t/tau))
    (4) tau ∝ (k_sb / k_cl)(1/J)        (5) gamma0 ∝ J exp(-E_a / k_B T)
    (6) gamma(t) = gamma0 - L(t)/tau   (rate falls linearly with thickness)

Eq. (4) is Puretzky's simplified model (Sect. 2.2) with J the carbon flux to the catalyst. Many fits
give tau ≈ 4.5 +/- 2.5 min while gamma0 spans an order of magnitude (p. 5). Data: 25 curves already
in the repo (`simulation/growth-kinetics/data/einarsson2008_fig3.csv`). Eq. (6) is the paper's
argument against diffusion limitation: L1 predicts dL/dt linear in L, L3 predicts dL/dt ∝ 1/L.

### 2.2 L2: Puretzky 2005 catalyst rate-equation model

Puretzky, Geohegan, Jesse, Ivanov, Eres, Appl. Phys. A 81, 223 (2005),
doi:10.1007/s00339-005-3256-7, Sect. 7, pp. 233-237 (`verified-full-text`, Springer PDF on the
university network). Per catalyst particle (radius R, surface S0 = 4 pi R^2):

    (5a) dN_C/dt  = F~_c1 n (1 - N_L/(alpha S0 n_m)) - (k_sb + k_cl) N_C
    (5b) dN_L1/dt = F~_c2 n_p (1 - N_L/(alpha S0 n_m)) + k_cl N_C - k_d1 N_L1
    (5c) dN_L2/dt = K_r (1 - N_L/(alpha S0 n_m)) - k_d2 N_L2
    (5d) dN_B/dt  = k_sb N_C - k_t N_B + k_d1 N_L1
    (5e) dN_T/dt  = k_t N_B
    (5f) dn_p/dt  = k_1p n^2 - k_2p n_p,   n + 2 n_p = n~0 = g(t) n0
    (5g) N_L = N_L1 + N_L2

N_C: C atoms on the particle surface from feedstock decomposition; N_L1: atoms in the carbonaceous
(poisoning) layer; N_L2: inactive catalyst surface atoms; N_B: C dissolved in the particle; N_T: C
precipitated into the nanotube; n, n_p: C2H2 and pyrolysis-product (dimer C4H4) densities;
n_m = 1e15 atoms cm^-2 (one monolayer); alpha = number of monolayers that stops growth;
F~_c1 = F_c1/n, F~_c2 = F_c2/n_p; g(t) = 1 - exp(-kappa t) is the arrival of the gas front (p. 236).

    (6) F_c1 = F_b1 p1 exp(-E_a1/k_B T),  F_c2 = F_b2 p2 exp(-E_a2/k_B T)
    (7) F_b1 = (1/4) S0 n (k_B T / 2 pi m)^(1/2),  F_b2 = (1/4) S0 n_p (k_B T / 2 pi M)^(1/2)
    (8) k_sb = B exp(-E_sb/k_B T),  k_cl = A exp(-E_cl/k_B T)
    (9) k_t = (D0 / R^2) exp(-E_b/k_B T),  D0 ~ 0.1-0.5 cm^2 s^-1, E_b ~ 1.4-1.6 eV

High-temperature deactivation, two alternatives (p. 235): K_r = L1 exp(-E_r1/k_B T) (oxygen
desorption) or K_r = F~_H2 n_H2 k_r2 with k_r2 = L2 exp(-E_r2/k_B T) (H2 reduction). Wall number:
N_w = max(N_C)/(alpha~ S0 n_m) if > 1, else 1.

Simplified analytic solution (no pyrolysis, no 5c, g = 1, k_d1 negligible), L = N_T/z with
z ~ 7e6 atoms per um for a 10-wall, R = 5 nm tube (p. 235): eq. (10) (sum of three exponentials;
K = F_c1 k_sb / 2Dz, gamma_1,2 = m1/2 -/+ D, D = (m1^2/4 - m2)^(1/2), m1 = k_cl + k_sb,
m2 = F_c1 k_cl / (alpha S0 n_m)); for k_sb << k_cl:

    (11) L(t) ≈ (F_c1/z)(k_sb alpha S0 n_m/(k_cl F_c1)) [1 - exp(-F_c1 k_cl t/(alpha S0 n_m k_sb))
                - k_sb exp(-k_t t)/(k_t (k_t - k_sb)) + k_t exp(-k_sb t)/(k_sb (k_t - k_sb))]
    (12) tau_term ≈ alpha S0 n_m k_sb / (F_c1 k_cl),   L_term ≈ alpha S0 n_m k_sb / (z k_cl)

So L_term ∝ exp[-(E_sb - E_cl)/k_B T] at low T, and the long-time form is L1 with tau = tau_term.
The fast terms have tau_t = 1/k_t ≈ 6e-5 s and tau_sb = 1/k_sb ≈ 1.2e-3 s at 700 C (D0 = 0.25
cm^2 s^-1, E_sb = 2.2 eV), far below the reflectivity system's ~0.14 s resolution (p. 235).

Parameter values used for Fig. 18 (p. 236): p = 1, alpha = 1, R = 5 nm, n0 = 6.6e16 cm^-3,
E_a1 = E_a2 = 0.6 eV, E_b = 1.5 eV, E_sb = 2.2 eV, k_sb = 17 s^-1 at 575 C, E_cl = 0,
k_cl = 3e-3 s^-1, k_t = 491 s^-1 at 575 C, E_p = 2.6 eV (gas-phase decomposition), kappa = 0.02 s^-1.
Example fluxes (p. 234): R = 5 nm, 575 C, 2 Torr C2H2: F_b1 ≈ 1.1e9 molecules s^-1, F_c1 ≈ 3e5
atoms s^-1. Deactivation alternative (Sect. 7.5, p. 237): M = 1.2e8, E_r = 2.4 eV, alpha~ = 0.3 (fits
N_w ≈ 10 at 575 C). Pyrolysis poisoning (Sect. 7.4) was judged not to be the main high-T mechanism:
it predicts the wrong flow dependence of the terminal length (p. 237).

Measured (Sect. 5, pp. 230-232): at 575 C growth runs ~175 s at 0.012 um/s and saturates at 1.6 um;
600 C: 0.035 um/s to 9 um at 518 s; peak growth rate ~0.2 um/s at 700 C; terminal thickness 5.0 um
at 800 C and 2.6 um at 850 C; an effective activation energy of ~2 eV from the low-T tail of the rate.
At 575-600 C the maximum rate is reached in < 20 s, at 650-700 C in ~50 s. Length calibration:
first reflectivity minimum at 150 +/- 20 nm, then every 300 +/- 30 nm (pp. 228-229); effective
index n_b = 1.075 + 0.045i, porosity ~0.92 (Looyenga, eq. 4). Data: `puretzky2005_fig12a.csv`,
`puretzky2005_fig12b.csv`.

### 2.3 L3: diffusion of feedstock through the forest

Puretzky et al., Nanotechnology 19, 055605 (2008), doi:10.1088/0957-4484/19/05/055605, p. 5
(`verified-full-text`, IOP PDF on the university network). Fluxes F_dif = -D(n_i - n0)/R and
F_tube = k n_i, equal at steady state, k constant (Deal-Grove):

    (1) R(t) = 0.5 A {[1 + 4 B (t - t0)/A^2]^(1/2) - 1},   A = 2D/k,  B = 2 D n0 / n_s

Fit to a 1.2 sccm C2H2 run (730 C, 750 Torr total, 0.4 Torr C2H2), 5-150 min: A = 0.14 cm,
B = 5.5e-6 cm^2 s^-1, t0 = 328.3 s, giving D = 0.36 cm^2 s^-1 (n0 = 3.85e15 cm^-3, n_s ≈ 0.02
g cm^-3, initial rate v = k n0/n_s = 4.1e-5 cm s^-1). Knudsen estimate D = (2 eps / 3 tau) r v_bar
= 0.16 cm^2 s^-1 (r ~ 30 nm, v_bar = 8e4 cm s^-1, eps ~ 0.98, tau ~ 1). Regime number
alpha = 2 n_s v^2 t_gr / (D n0): growth is diffusion limited for alpha >> 1, linear for alpha << 1;
alpha = 0.8 and 0.6 for t_gr = 1200 and 2400 s (2.4 sccm, linear) and ≈ 5.5 for t_gr = 9000 s
(1.2 sccm, diffusion limited). The same paper reports pauses, retraction, "catching up" of lagging
regions and sudden termination in videos (pp. 3-4). Data: `puretzky2008_fig3a.csv` (Fig. 3a, 2.4 sccm,
58 points: 0.52 um/s over 2-20 min by our fit vs 0.5 um/s in the text, stop at 28 min at 674 um, down
to 645 um at 41 min, 776 um at 59 min), `puretzky2008_fig3b.csv` (three repeat runs at the same
conditions: one stops at 835 um near 55 min, the others pause near 640 and 510 um and regrow; a direct
measure of run-to-run spread) and `puretzky2008_fig4b.csv` (Fig. 4b, the 1.2 sccm run fitted
above: 88 points to 180 min; the dots scatter 23 um (sd) about the drawn fit, which lies 15 um above
eq. 1 with the caption's rounded A, B, t0; growth stops near 1.65 mm at about 155 min and the
length then falls to 1.42 mm by 180 min, which eq. 1 cannot produce).

Xiang et al., J. Phys. Chem. C 112, 4892 (2008), doi:10.1021/jp710730x; preprint arXiv:0708.0661,
pp. 6-10 (`verified-full-text`, preprint):

    (1) D_e S dC/dL|_(L+dL) - D_e S dC/dL|_L = 0                (inside the forest)
    (2) D_e S dC/dL|_(L+dL) = k_s S C*^m = a S dL/dt           (at the root)
    (3) D_e S (C0 - C*)/L = k_s S C*^m      (4) D_e S (C0 - C*)/L = a S dL/dt
    (5) L = [(D_e/k_s)^2 + 2 D_e C0 t / a]^(1/2) - D_e/k_s      (m = 1, k_s constant)
    (6) phi = k_s L / D_e      (7) eta = C*/C0 = 1/(1 + phi)
    (8) C*_B = (M_B/M_A) C0 phi/(phi + 1)                      (by-product, e.g. H2O, at the root)

m ≈ 1 from the pressure dependence of the initial rate (Fig. S2). phi = 0.054 for 30 um ACCVD SWNT
forests (eta ≈ 0.95: kinetically, not diffusion, controlled; p. 8); Table 1 (p. 10) puts mm-scale
SWNT forests (supergrowth, plasma CVD) at eta < 10 % and mm MWNT forests near 0.96-0.99. Data:
`xiang2007_figS1a.csv` (in-situ ACCVD trace), `xiang2007_figS1b.csv` (floating-catalyst MWNT).

Also: Louchev, Laude, Sato, Kanda, J. Chem. Phys. 118, 7622 (2003), doi:10.1063/1.1562195 and Zhu
et al., J. Phys. Chem. B 110, 5445 (2006), doi:10.1021/jp060027q (diffusion-controlled kinetics;
title and listing only, not read). Han et al. 2008 (Sect. 2.6) computed the Thiele modulus for
several reported systems and found them **not** diffusion limited (`abstract-only`), which
disagrees with Xiang's Table 1 for mm-scale SWNT forests; the difference is the assumed D_e and k_s.

### 2.4 L4: abrupt self-termination as a separate event

Meshot & Hart, Appl. Phys. Lett. 92, 113107 (2008), doi:10.1063/1.2889497 (`abstract-only`; AIP
page behind a human-verification check). Real-time height of mm-tall forests: a steady decay in
growth rate, then abrupt termination with a loss of alignment (SAXS). The abstract says
diffusion-limited and decay-limited models fit the growth period "yet fail to capture the
termination behavior" and predict growth for much longer than observed.

Vinten, Marshall, Lefebvre, Finnie, Nanotechnology 21, 035603 (2010), doi:10.1088/0957-4484/21/3/035603,
pp. 1-5 (`verified-full-text`, IOP PDF on the university network). Co/Al2O3, water-assisted C2H2,
atmospheric pressure, in-situ video through a window, ~50 growths at 720-900 C. Up to the stop, H
fits H = beta tau (1 - e^(-t/tau)); then growth stops at H_t (Fig. 3a, 900 C: exponential for
t < 220 s, flat after). Fitted over temperature (Fig. 4, p. 5): ln H_t has a characteristic energy
of -1.0 +/- 0.5 eV, the projected height H_f = beta tau -2.0 +/- 0.5 eV, beta -200 +/- 200 meV;
for cracked forests H_t = beta tau_t. Different energies for H_t and H_f: the authors conclude the
stop "is not just a runaway process of gradual termination" (p. 4). Three termination morphologies:
uniform, delamination (base peels), cracking (p. 3). They note linear and exponential growth before
the stop differ little and "can easily be missed if sampling rates are too low" (p. 4). Data:
`vinten2010_fig3a.csv`, `vinten2010_fig3b_uniform.csv`, and `vinten2010_fig4.csv` (every Fig. 4
point: 53 H_t, 37 H_f, 52 beta, 60 tau_t, 39 tau, with morphology; vector, < 1 % except triangles).
Refit of the digitized points (ordinary least squares in ln Y, all morphologies): H_t
-0.61 +/- 0.07 eV, H_f -1.07 +/- 0.24 eV, beta -0.10 +/- 0.09 eV. The lines drawn in Fig. 4 have
the caption's slopes exactly; the paper's H_t and H_f values lie between the ordinary and inverse
regressions, so the fit method (not stated) moves the H_f energy by about 1 eV. Treat -2.0 eV as
method-dependent; by ordinary least squares the H_t vs H_f difference shrinks to 0.46 +/- 0.25 eV
(under 2 sigma), so the separate-mechanism argument rests on the morphology and the abrupt stop more
than on the two energies.
Digitized cracked-forest points reproduce H_t = beta tau_t within 0.6 %.

Stadermann et al., Nano Lett. 9, 738 (2009), doi:10.1021/nl803277g (`abstract-only`; ACS blocked).
C2H4/H2/H2O/Ar MWCNT arrays: rate peaks near 750 Torr total; water above 3000 ppm lowers it; up to
~30 um/min and 1 mm with < 8 % run-to-run SD over 8 months; rate essentially constant until an
"abrupt and irreversible termination", modeled by accumulation of amorphous carbon patches on the
catalyst plus carbon diffusion to the growing perimeter. Equations not read.

### 2.5 L5: collective population mechanism (Bedewy, Meshot, Hart and coworkers)

Bedewy, Meshot, Guo, Verploegen, Lu, Hart, J. Phys. Chem. C 113, 20576 (2009),
doi:10.1021/jp904152v (`abstract-only`; ACS blocked). Mass and height vs time plus SAXS alignment
maps. Stages (abstract): (I) self-organization, (II) steady growth at constant N, (III) decay with
falling N, (IV) abrupt self-termination with loss of alignment at the base. Termination is "caused
by loss of the self-supporting structure", triggered by accumulating termination of individual
CNTs; a finite element model predicts the critical N. The critical density is restated as
"≈10^9 CNTs/cm2 for self-alignment" by Bedewy et al. 2016 (OSTI manuscript p. 15,
`secondary`); the 2009 paper's own value (the brief's 1.7e9 cm^-2) could **not** be checked. Dee's
thesis (MIT 2015, hdl:1721.1/101328, p. 16, `secondary`) restates the stages as crust formation and
lift-off, density increase, steady growth, density decay, termination when the forest is "no longer
self-supporting".

Bedewy, Meshot, Reinker, Hart, ACS Nano 5, 8974 (2011), doi:10.1021/nn203144f (`abstract-only`).
SAXS and X-ray attenuation maps plus real-time height give N(t) and rho(t); mass kinetics follow the
S-shaped Gompertz model while height and CNT length kinetics are "essentially linear"; competition
between catalyst activation and deactivation sets the rise and slow decay of N; the maximum density
is limited by gas-phase and catalyst-surface reactions with autocatalytic behavior. The fitted
Gompertz parameters and the exact parameterization were not readable here; the standard form
m(t) = m_inf exp[-exp(-k (t - t_i))] is a placeholder, **not** a transcription.

Bedewy, Meshot, Hart, Carbon 50, 5106 (2012), doi:10.1016/j.carbon.2012.06.051, "Diameter-dependent
kinetics of activation and deactivation in carbon nanotube population growth": title only (no
abstract in OpenAlex or Semantic Scholar; Elsevier page behind a captcha).

Bedewy, Balakrishnan, Meshot, Zakharov, Stach, Hart, Chem. Mater. 28, 3804 (2016),
doi:10.1021/acs.chemmater.6b00798, OSTI 1336127 accepted manuscript, pp. 10-15
(`verified-full-text`). Environmental TEM of Fe/Al2O3 in C2H2: nanoparticle "popping" follows a
logistic curve

    n_p(t) = alpha / (1 + exp(-k (t - tau_p))),   alpha ≈ 229, tau_p ≈ 3.2 s, k ≈ 0.96 (s^-1), R^2 = 0.999

(~3e11 particles cm^-2 at 6 s). The EELS carbon K-edge (pi*) area, a proxy for collective carbon
uptake, fits an L1 form m(t) = beta tau_c (1 - exp(-t/tau_c)) with tau_c ≈ 6.1 min at low pressure;
"atmospheric pressure CNT growth with the same catalyst system ... typically gives a lifetime (i.e.,
time of collective termination of forest growth) of 15-30 minutes" (p. 14). At 9 s, 8 CNTs in a
260 nm x 260 nm field already exceed the ≈1e9 cm^-2 threshold.

Li, Bedewy, White, Polsen, Tawfick, Hart, J. Phys. Chem. C 120, 11277 (2016),
doi:10.1021/acs.jpcc.6b02878, MIT DSpace hdl:1721.1/119379 (`verified-full-text`): height and
average density of the same tube-furnace growths vs time (Fig. 8b,d): height quasi-linear and
abrupt termination at 20-30 min; average density falls from ~60-70 ug/mm^3 at 3 min to ~12-25
ug/mm^3 at 15-40 min. Moisture during growth (<15 to 450 ppm) raises the rate (52 to 78 um/min,
Fig. 8c). This is the only dataset found with height and density for the same forests vs time.
Data: `li2016_fig8bd.csv`; also `li2016_fig3a.csv` (Fig. 3a, decoupled recipe, 1-30 min with the stop
between 20 and 30 min, 1934 um at 30 min vs 1.93 mm in the text, p. D; inset 10-60 s, nonlinear
start: 0 um at 10 s, 6 um at 30 s, 29 um at 60 s).

### 2.6 L6: mechanical coupling and mechanochemistry

Han, Graff, Welch, Marsh, Franks, Strano, ACS Nano 2, 53 (2008), doi:10.1021/nn700200c
(`abstract-only`). Thiele-modulus check: several reported systems are not diffusion limited;
termination spatially correlated among CNTs (random poisoning unlikely); mechanical coupling of the
top surface creates an energy barrier to relative displacement; Monte Carlo reproduces edge and
corner deflections; threshold force F_max = 34-51 nN (SWNT), 25-27 nN (DWNT); elastic constant
k = 384-547 N/m (SWNT), 157-167 N/m (DWNT); coupling limited by the enthalpy of the carbon-forming
reaction. Dee 2019 summarizes it as "a catastrophic termination of forest growth once intrinsic
stresses reach a critical limit" (OSTI manuscript p. 7, `secondary`).

Hart & Slocum, Nano Lett. 6, 1254 (2006), doi:10.1021/nl0524041 (`abstract-only`): a growing MWCNT
film lifts a weight; average force output ~0.16 nN per CNT (9 nm outer diameter, 5 walls); thickness
and alignment fall with applied pressure.

Bedewy & Hart, Nanoscale 5, 2928 (2013), doi:10.1039/c3nr34067h (`abstract-only`; RSC blocked).
Forces on catalyst particles arise from the mismatch between the collective lengthening rate of the
forest and the diameter-dependent growth rates of individual CNTs; they peak with the maximum
density and scale with CNT diameter, limiting density, alignment and quality. Equations not read.

Dee, Bedewy, Rao, Beroz, Lee, Meshot, Chazot, Kidambi, ..., Hart, Chem. Mater. 31, 407 (2019),
doi:10.1021/acs.chemmater.8b03627, OSTI 1498100 accepted manuscript (`verified-full-text`).
Cold-wall CVD with a force-controlled probe on mm-scale pillars, 0.1-10 g (1.2-125 kPa); regimes:
1.2-7.5 kPa (aligned throughout), 8.7-50 kPa (densified collapse after a period of aligned growth),
64-125 kPa (tangled, slow). Termination defined as rate < 10 % of maximum. Forest as an open-cell
foam with SAXS-measured volume fraction phi_i in slices (pp. 5-6):

    (1) E* = E_CNT phi^2                (E_CNT = 1000 GPa)
    (2) sigma_c*(phi) = sigma_c,measured E*(phi) / E_l,measured
    (3) eps_i = sigma_applied / E_i*                          if sigma_applied < sigma_c(phi_i)
        eps_i = 1 - (1 + sigma_applied/(k E_CNT phi_i^3))^(-1/3)   if sigma_applied >= sigma_c(phi_i)  (van Wyk/Toll, k = 1)
    (4) H = sum_i h (1 - eps_i)
    (5) f = (3 <cos^2 theta> - 1)/2      (6) <cos^2 theta> from the azimuthal SAXS intensity
    (7) Q = (1/2 pi^2) ∫_0^inf q^2 I(q) dq    (8) Q = phi (1 - phi) (Delta rho)^2,  Delta rho = 1.86e15 m^-2

(Eq. 7's prefactor reads "1/2 pi" in the manuscript's text layer; 1/(2 pi^2) is the standard Porod
normalization that makes eq. 8 hold. Check the published version before use.)
Findings: collapse under load is mechanical (predicted by eqs. 1-4); after correcting for
tortuosity the CNT lengthening rate still falls with load, "a 100x increase in force causes a ~4x
decrease in average CNT lengthening rate" (abstract, p. 1); estimated force per CNT 10 pN to 1 nN
over N = 7e8 to 2e10 cm^-2; local mass density rises during self-organization, decays, then rises
abruptly at collapse. SAXS: 15 um beam, 20 um steps (p. 9). Dee's thesis (2015, eq. 2.3) gives the
mechanochemical rate form k = k0 exp[-(E_A - (stress term))/RT] (symbol garbled in the text layer).

Maschmann, Carbon 86, 26 (2015), doi:10.1016/j.carbon.2015.01.013, "Integrated simulation of active
carbon nanotube forest growth and mechanical compression": title only (Elsevier captcha, no
abstract via APIs). Its method as used by Hajilounezhad et al. (AIPR 2019,
doi:10.1109/aipr47015.2019.9316542, engrXiv preprint, `secondary`): 2D finite-element base growth,
new elements added at the substrate each step, linearized van der Waals contacts, Gaussian
distributions of growth rate (mean 50 nm per step, 5 % SD), orientation (5 deg SD), N from 0.25e10
to 1e10 cm^-2 and above, outer diameters 5-20 nm; ~2.5 h to grow a 55 um forest at 100 nm pitch.

### 2.7 L7: catalyst morphology (no kinetic law found)

Amama et al., Nano Lett. 9, 44 (2009), doi:10.1021/nl801876h and Kim et al., J. Phys. Chem. Lett. 1,
918 (2010), doi:10.1021/jz9004762 (`abstract-only`): Ostwald ripening of Fe on alumina during
growth, plus subsurface diffusion of Fe into the support, removes catalyst and correlates with
termination; water slows ripening. No rate law in the abstracts; in a population model this enters
as a deactivation rate that depends on particle size (cf. Bedewy 2012 title).

### 2.8 L8: carbon-starved supply (Meshot 2020)

Meshot et al., Carbon 159, 236 (2020), doi:10.1016/j.carbon.2019.12.023, OSTI 1642502 accepted
manuscript, p. 23 (`verified-full-text`). Low-pressure cold-wall C2H2 growth on 4-6 in. wafers:

    (1) dh/dt = (SSA_G / (pi d)) m_dot_CNT,   SSA_G = 1315 m^2/g
        d ∝ N^(-a), a = 1/3.7 (from N = 3.6e13 d^-3.7, Fig. 5a);  m_dot_CNT = eps m_dot_C2H2 / (A N)

so dh/dt ∝ N^(a-1) at fixed eps/A (the text layer prints the exponent as "1 - a"; the inverse
correlation in their Fig. 6d needs the negative sign). eps = 47.7 % mean conversion (4 in.); mass
rate ~0.16 mg cm^-2 min^-1, independent of catalyst; N = 2.26 +/- 0.27e12 cm^-2 (Fe/Mo). Prediction
(p. 22): the "density decay characteristic of the end of growth ... should manifest as an
acceleration in height kinetics immediately preceding self-termination", which their Fig. 6b inset
and Fig. S14 show. Data: `meshot2020_fig6b.csv` (Fe: 1676 um, Fe/Mo: 768 um terminal heights at
~210 min).

## 3. What the models predict for each observable

| Observable | L1 single lifetime | L2 Puretzky | L3 diffusion | L4 abrupt event | L5 collective | L6 mechanical | L8 carbon-starved |
|---|---|---|---|---|---|---|---|
| H(t) | exponential approach to beta tau | same at long t, plus sub-second transients | linear then t^(1/2) | kink to zero rate before beta tau | quasi-linear, then decay, then abrupt stop | slower under load; stop at collapse | linear; rate rises as N decays; abrupt stop |
| dH/dt vs H | linear decrease (Einarsson eq. 6) | same | ∝ 1/H at long t | drops to zero within a sample | not a function of H alone | depends on applied stress | rises near the end |
| m(t) or rho_bar = m/(A H) | m ∝ H, constant rho_bar if N constant | same | m ∝ H | m ∝ H until stop | m S-shaped (Gompertz) while H linear; rho_bar falls | rho_bar rises at collapse (Dee) | dm/dt constant |
| N(z) after growth | uniform | uniform | uniform | uniform | rises, plateaus, decays toward the base | densified base under load | decays toward the base |
| Termination height vs T | L_term ∝ exp[-(E_sb - E_cl)/kT] at low T | same | none | separate energy (H_t vs H_f, Vinten) | set by N(t) crossing N_c | set by sigma_c(phi) | set by catalyst death |

**Discriminating measurements** (details and best resolutions in `../data/insitu_methods.csv`):
height alone at 1-10 Hz and about 1 um separates L3 (t^(1/2), dH/dt ∝ 1/H) from L1/L2 (dH/dt
linear in H) and resolves the L4 kink (Vinten: sampling every 10 s barely separates linear from
exponential). It cannot separate per-CNT slowing (L1/L2) from loss of active CNTs (L5): both give
saturating H(t). That needs **mass with height on the same forest** (rho_bar(t) constant for L1,
falling for L5; Li 2016 is the only published pair, ex situ), or density vs height after growth
(SAXS, X-ray or optical attenuation; Bedewy 2011, Park 2013) mapped back to time through H(t). L8
predicts a late rise in dH/dt with constant dm/dt, testable with the same height-plus-mass pair. L6
needs force: a known load during growth (Dee 2019: 1.2-125 kPa) changes the lengthening rate and
the collapse height.

## 4. Gaps

- Equations of Bedewy 2009/2011/2012/2013, Meshot & Hart 2008, Stadermann 2009, Han 2008, Hart &
  Slocum 2006 and Maschmann 2015: publisher pages behind human-verification checks (ACS, RSC, AIP,
  Elsevier) and the open copy of Bedewy's thesis (Deep Blue, hdl:2027.42/107179, which contains the
  2009-2013 work) behind the same check. A person on a campus network can fetch these in minutes;
  list in `sources-termination.md`.
- The Bedewy 2009 critical density (brief: ~1.7e9 cm^-2) is unverified; ~1e9 cm^-2 is the restated
  value.
- No published dataset found with in-situ height **and** in-situ mass on the same forest; Li 2016
  (ex situ, separate growths per time point) is the closest. Muroga, Tsuji, Sakurai, Futaba,
  arXiv:2611.00739 (2026, `verified-full-text`) pair in-situ height curves with the final height,
  mass and density of each forest, but the data are "available from the corresponding author upon
  reasonable request" (Data availability). Asking would be a message for Sterling to send (not
  drafted here).
