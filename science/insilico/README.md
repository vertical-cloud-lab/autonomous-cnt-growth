# In-silico check: what in-situ height and mass can tell apart

**Simulation, not validated.** Status 2026-12-09.

- **Question:** can in-situ height alone tell whether a forest slows down because each nanotube grows more
  slowly, or because fewer nanotubes are still growing; and what height and mass resolution do the
  science questions need? Traces to SQ-01 and SQ-02 in [`requirements/questions.yaml`](../../requirements/questions.yaml).
- **Decision it informs:** the `measurements` entries of those questions (height and mass noise, sampling
  rate, sample area). The in-situ characterization task (issue 20) chooses how to measure.
- **Run:** `python science/insilico/measurement_needs.py` (about 1 s; numpy, matplotlib). Writes
  [`out/output.json`](out/output.json) (deciding numbers, inputs with sources, input hash, versions) and
  [`out/density_from_height_and_mass.png`](out/density_from_height_and_mass.png).

![Simulation: two scenarios with identical height curves](out/density_from_height_and_mass.png)

## Answer

1. **Height alone cannot decide it** (analytic, checked in the script). For base growth the forest rises
   at the rate each tube grows, whether or not every tube is still growing: tubes that stop are carried
   up by their neighbors (the collective picture of Bedewy et al. 2009). Scenario A (every tube slows,
   density of new material constant) and scenario B (tubes stop one by one, density halves by the end)
   give identical height curves. Deposited mass differs, and height plus mass gives the density of each
   newly grown slice: rho_new = (dm/dt) / (A dH/dt).
2. **Mass resolution** (hand calculation, confirmed by 300-trial Monte Carlo per level): to resolve a 20 %
   change between 50 um slices at 3 sigma for a forest of 0.03 g/cm3, one 1 Hz mass sample needs a noise
   of about 20 ug or better on a 10 x 10 mm substrate, and about 6 ug on 5 x 5 mm. In the Monte Carlo,
   10 ug noise on 1 cm2 recovers each slice's density to 3.5 % (median RMS) and detects the decay in
   every trial; 30 ug detects it in 90 % of trials; 100 ug in 6 %. On 0.25 cm2, 3 ug is needed.
3. **Height resolution:** to see a 10 % change in growth rate within a 10 s window at 1 Hz (the response
   time proposed in REQ-104 on PR 15's branch), height noise must be about 0.3 um for a forest growing at
   1 um/s, 0.03 um at 0.1 um/s and 3 um at 10 um/s. Density slices alone need only about 1 um.

## What is not modeled

Balance drift from buoyancy and gas drag as temperature and gas composition change (likely the real
limit; it needs a proof-of-concept measurement with a blank substrate), carbon deposited on the holder
and substrate outside the forest, tip growth, and tortuosity: mass per volume is what porosity needs, but
turning it into a number density of growing tubes needs the tube diameter, wall number and waviness from
post-growth microscopy or Raman. Input values are agent-proposed within the ranges in the bibliography.
