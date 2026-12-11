# What the MLIP simulations can tell the instrument: Q-S1 and SQ-01

**Status (2026-12-11):** run 11's reading, for Rob and Sterling; nothing here is decided. Q-S1 is in
[`../plan.md`](../plan.md) (section 2): how a forest stops growing (one catalyst lifetime, a spread of lifetimes,
or a collective stop). The science case's SQ-01 asks the same question, with the perturbations the
instrument can time to the forest's own state (stop the carbon feed; step the hydrogen, water or ethylene).
SQ-03 and SQ-32 ask whether changing the gas during growth extends catalyst life.
SQ-01, SQ-03 and SQ-32 are in [`../../requirements/questions.yaml`](../../requirements/questions.yaml).

Molecular dynamics follows one catalyst particle for nanoseconds to microseconds, so it can say *why one
particle dies* and how that depends on carbon supply, temperature and hydrogen. It cannot give a forest's
height. What it adds to Q-S1 is a prediction for each candidate mechanism of *one* particle's death. Each
prediction leaves its own mark on the signals only this instrument records on the same forest: the
height curve, the mass gain, and the Raman D/G ratio.

## Four ways a particle stops, and their marks

| Mechanism (per particle) | What the MD predicts | Height curve (in situ) | Mass gain (in situ, with height gives density) | Raman D/G | Can run 11's potentials simulate it? |
|---|---|---|---|---|---|
| **M1. Carbon encapsulation**: carbon arrives faster than the particle dissolves it or builds it into the tube, so surface carbon networks cover the particle | a threshold feed rate per particle, k*(T), above which surface carbon forms networks instead of dissolving; k* rises with T (faster bulk and surface diffusion) and, if H etches surface carbon, with H2 | lifetime τ falls as the initial rate β rises **when β is raised by supply** (C2H4 partial pressure or preheat), so the final height βτ peaks at an intermediate supply. A step down in C2H4 when growth slows (SQ-32) extends τ, but only if made before the particle is covered | mass rises faster than height late in growth (amorphous carbon on particles and walls), so the density of the newest slices rises as growth ends | rises with supply and with time near termination | **yes, now**: carbon supply on Fe55 with DeepCNT-22 (runner trend below; J1 on ORC for rates near experiment) |
| **M2. Catalyst loss** (Ostwald ripening, Fe diffusing into the Al2O3) | needs Fe on alumina: not in any potential tested here (survey, section 2.4) | τ independent of carbon supply, Arrhenius in T with an Fe-diffusion barrier; H2O changes it (Amama et al., Nano Lett. 9, 44 (2009), doi:10.1021/nl801876h; abstract-level, found through Crossref) | mass rate per unit height falls as tubes drop out (density of the newest slices falls) | unchanged | **no**: needs new DFT data for Fe/Al2O3 (fine-tuning plan, stage 3) |
| **M3. Phase change of the particle** (solid Fe3C vs liquid-like Fe-C) | the particle's state at 973 to 1173 K with 0 to 17 at% carbon (melting runs); a solid carbide carries carbon by surface diffusion only | a break in the Arrhenius plot of β where the particle changes state | none directly | none directly | **partly**: melting and C diffusion with DeepCNT-22 and the foundation potentials (runner, J3 on ORC) |
| **M4. Collective stop** (Bedewy et al. 2009; Bedewy and Hart 2013) | none: a mesoscale question (run 9) | abrupt stop once too few tubes grow | areal density decays before the stop | none | no (mesoscale) |

The kinetic fits ([`../growth-kinetics/`](../growth-kinetics/), plan section 6.2) found a falling hazard
(Weibull shape k = 0.44 to 0.97) on Einarsson et al.'s curves. That suits a spread of lifetimes better
than wear-out. M1 with a spread of particle sizes gives exactly that: small particles have low k*
and die early, and large ones live long. So M1 is a candidate the instrument can test, not an assumption.

## The discriminating experiment the simulations point to

Run 11's runner MD and the planned J1 runs make M1 quantitative. The test the instrument can do
and a commercial system cannot:

1. **A supply sweep at fixed substrate temperature.** Vary the C2H4 partial pressure, or the preheat
   at fixed substrate temperature (SQ-31, Q-S5), over at least six levels. Fit β and τ for each run from
   the in-situ height (model A). M1 predicts τ to fall once β passes a supply threshold; M2 predicts τ flat
   against β. The MD's k*(T) sets where the threshold should sit and how it moves with temperature
   (a sweep at two or three substrate temperatures). The supply is measured in carbon atoms per particle
   per second (from β, the forest's areal density and the particle density). That conversion needs
   in-situ mass as well as height (density), so the measurement is the instrument's.
2. **A timed perturbation (SQ-01).** When the measured rate falls to half its initial value, cut C2H4 for
   a minute and restore it. Under M1, particles already covered stay dead: β after restoring is lower
   than before the cut. Under supply-limited growth (diffusion through the forest), β recovers. The H2
   step (J2 tests whether H removes surface carbon) separates encapsulation with H etching from M2.
3. **Mass against height near termination.** M1 predicts that the density of the newest slices rises
   (non-tube carbon). M2 and M4 predict that it falls (fewer tubes). That takes the mass noise in SQ-01's
   measurement list (about 10 µg per 1 Hz sample on 10 x 10 mm). The size of the effect needs J1's
   carbon partition at realistic rates.
4. **D/G along the height** (ex situ, or in situ if Raman is added): higher at the base (last grown)
   under M1.

## What run 11's runner MD shows so far (a trend, not a rate)

Carbon fed to Fe55 with DeepCNT-22 (`md/csupply.py`, Nose-Hoover chain), one atom every 0.25, 0.5 or 1 ps
(4, 2 or 1 C per ps) up to 60 atoms, at 1100 and 1300 K. Seed 11 is complete and seed 12 repeats it. The
table and figure are in [`README.md`](README.md), section 4, and [`results/csupply_grid.md`](results/csupply_grid.md).

- The particle takes up a limited amount of carbon at every feed: 18 to 26 atoms dissolved at the peak,
  13 to 19 at the end (19 to 26 at%). After that, new carbon stays on the surface in C-C bonds.
- At 1100 K the feed sets when surface networks of five or more C form: at 37 C at 4 C per ps, at 52 C at
  2 C per ps, and not by 60 C at 1 C per ps. At 1300 K they form at 53 to 56 C at every feed and stay
  small, as if the particle keeps up with even the fastest feed until it is saturated.
- That is what M1 predicts: a threshold feed k*(T) that rises with temperature. On this time scale it lies
  between 1 and 4 C per ps at 1100 K, and above 4 at 1300 K.

The feeds are 10^5 to 10^7 times the experimental carbon flux per particle, so only the comparison between
feeds and temperatures means anything. On ORC, J1 brings the feed to within a factor of 1 to 20 of Hedman
et al.'s 0.5 per ns and maps k*(T) across 1000 to 1300 K. J1x repeats two of the runner's conditions with
two foundation potentials.

## What would change this reading

- If J1 finds no encapsulation even at the highest feed rate at 1000 to 1100 K (carbon always dissolves
  or forms a cap), M1 is unlikely at growth temperatures and the supply sweep becomes a test of M2 and M4.
- If the melting runs show Fe55 with 10 to 17 at% carbon is liquid-like at 973 K in every potential, M3 is
  unlikely within the growth window for particles this small. Larger particles (J3) may differ.
- DeepCNT-22 has no hydrogen and gets bulk Fe-C wrong (benchmark table). Its C migration barrier in bcc
  Fe is 0.40 eV against 0.86 eV in DFT, and its C solution energy is 1.80 eV against 0.74 eV. Carbon on
  Fe clusters is in its training distribution: its energy error on its own DFT test set is the lowest
  of all candidates (13.9 meV/atom, same-composition configurations). Its force error there (0.32 eV/Å)
  is beaten by three ORB v3 models (0.26 to 0.27 eV/Å), which also get bulk Fe-C closer. A k* from
  DeepCNT-22 is therefore a cluster-scale number. It needs a cross-check with other potentials on two
  J1 conditions (J1x), an H-capable potential (J2), and eventually a fine-tuned one.
- The H-capable potentials disagree on the step that turns adsorbed hydrocarbon into carbon. The C2H2
  C-C scission barrier on Fe(100) runs from 0.68 eV (ORB-v3-c-inf-MPA) to 1.62 eV (GRACE-2L-OAM) against
  1.25 eV in DFT, a factor of about 25,000 in rate at 1073 K. J2's carbon delivery per ns is only as good
  as this barrier, which is why GRACE-2L-OMAT (1.32 eV) is the proposed J2 potential.
