# Simulation and analysis wave (2026-12-11)

**Status (2026-12-11, integration pass):** runs 1 to 10 done and integrated into the shared records
([`integration/`](integration/README.md), overview section 3a). Run 11 (machine-learned potentials,
`simulation/mlip/`), added to the wave later, was still running during the integration pass.

Ten parallel `@claude` runs on this PR, each with its own folder, so their pushes don't collide.
Each run's literature pass uses Edison **and** manual searches (Google Scholar, publisher full text
and vendor data through the lab Pi with headed Chrome and plain OS-level mouse automation; OpenAlex,
Semantic Scholar, Crossref and arXiv over their APIs). See the literature-search and
blocked-site-search skills.

| Run | Analysis | Folder |
|---|---|---|
| 1 | Thermal FEA of the reaction cell (windows, seals, stage, feedthroughs; steady and transient; thermal stress) | `simulation/thermal-fea/` |
| 2 | Reactor CFD (preheat to substrate: flow, heat, residence time, uniformity, window purge) | `simulation/cfd/` |
| 3 | Gas-phase chemistry (Cantera plug flow on the CFD temperature profile, validated ethylene pyrolysis mechanism) | `simulation/gas-chemistry/` |
| 4 | Structural FEA and modal analysis (frame, deck, mounts, furnace platform, robot hand-off loads) | `simulation/structural/` |
| 5 | System power, heat and utilities budget (electrical, cooling water, exhaust, HVAC load) | `simulation/power-utilities/` |
| 6 | Forest mechanics FEA (indentation, cyclic loading, three-point bend; load-cell sizing) | `simulation/forest-mechanics/` |
| 7 | Carbon infiltration (CVI) model | `simulation/infiltration/` |
| 8 | Reactive MD (ReaxFF): force-field choice and validation, runner-scale production, supercomputer jobs | `simulation/md/` |
| 9 | Mesoscale forest and population growth models | `simulation/mesoscale/` |
| 10 | Validation data from the literature for runs 1 to 9 | `simulation/validation-data/` |

An integration pass afterwards connects the results to the requirements, the designs and the overview.
