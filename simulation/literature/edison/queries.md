# Edison literature queries: simulation feasibility plan

Two Edison Scientific literature tasks for the simulation feasibility plan of the autonomous
CNT forest growth instrument. Task ids are written to [`task-ids.json`](task-ids.json) at
submission; each task's answer and fetched artifacts go in its `<label>-<task id>/` folder.
Status and file list: [`README.md`](README.md).

| Field | Value |
|---|---|
| Date | 2026-12-09 |
| Job | `JobNames.LITERATURE` = `job-futurehouse-paperqa3` (PaperQA3 literature review) |
| Client | `edison-client` 0.19.0, Python 3.12.16 |
| Endpoint | `https://api.platform.edisonscientific.com` (the client's default PROD stage) |
| Script | [`edison_tasks.py`](edison_tasks.py): `submit`, then `wait` (which also fetches) |

The query texts below are verbatim. The same strings are in `QUERIES` in the script and in
each task's `task.json` (`query`).

## `growth`

> For vertically aligned carbon nanotube (CNT) forests grown by thermal CVD (Fe on Al2O3 catalyst films, ethylene or acetylene with H2, about 650 to 850 C), which simulation and modeling approaches have been used AND compared quantitatively with experiments for: (1) forest growth kinetics and termination (catalyst lifetime models, abrupt versus gradual self-termination, collective or population-based mechanisms, Arrhenius parameters for growth rate and catalyst deactivation); (2) reactive molecular dynamics (ReaxFF, DFTB or tight-binding, machine-learned interatomic potentials) of CNT nucleation, growth and catalyst deactivation on Fe, Co or Ni particles, giving the force fields used, system sizes, simulated time spans and compute cost; (3) reactor-scale gas-phase chemistry and heat and flow models of CNT CVD (ethylene thermal decomposition, gas residence time and preheating effects); and (4) use of any of these as priors, surrogate models or inside active-learning or Bayesian-optimization loops for autonomous CNT synthesis (for example AFRL's ARES). For each, give the key papers with DOIs, what was validated against measurement, and the open gaps that in-situ, time-resolved measurements of forest height, mass and density during growth could close.

## `mechanics`

> For vertically aligned carbon nanotube (CNT) forests and carbon-infiltrated CNT forests, which simulation and modeling approaches predict mechanical response and have been compared quantitatively with experiments: (1) mesoscale models of forest structure and mechanics (for example Maschmann's finite-element frame models of growing CNT forests, Volkov and Zhigilei's mesoscopic CNT model and LAMMPS MESONT or mesocnt, bead-spring or coarse-grained models, Hart and Bedewy's collective growth and mechanical coupling work), including how growth conditions map to morphology (density, tortuosity, alignment) and then to stiffness and buckling; (2) continuum and finite-element models of forest compression, nanoindentation (flat punch, Berkovich, spherical) and bending, including viscoelastic or cyclic loading and density gradients along the height; (3) models of carbon infiltration (chemical vapor infiltration of pyrolytic carbon into the forest: reaction-diffusion, Thiele modulus, uniformity) and the mechanics of infiltrated forests; and (4) machine-learning surrogates trained on such simulations. For each, give key papers with DOIs, the validation against measurement, typical compute cost, and the open gaps that mechanical testing during or right after growth, on the same forests whose growth was measured in situ, could close.
