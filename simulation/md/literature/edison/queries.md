# Edison literature queries: run 8 (reactive MD, ReaxFF)

Four Edison Scientific literature tasks for simulation run 8 (reactive MD with ReaxFF) of the autonomous
CNT forest growth instrument. Task ids are written to [`task-ids.json`](task-ids.json) at
submission; each task's answer and fetched artifacts go in its `<label>-<task id>/` folder.
Status and file list: [`README.md`](README.md).

| Field | Value |
|---|---|
| Date | 2026-12-11 |
| Job | `JobNames.LITERATURE` = `job-futurehouse-paperqa3` (PaperQA3 literature review) |
| Client | `edison-client` 0.19.0, Python 3.12.16 |
| Endpoint | `https://api.platform.edisonscientific.com` (the client's default PROD stage) |
| Script | [`edison_tasks.py`](edison_tasks.py): `submit`, then `wait` (which also fetches) |

The query texts below are verbatim. The same strings are in `QUERIES` in the script and in
each task's `task.json` (`query`).

## `reaxff-fe-c-h`

> Which ReaxFF reactive force fields contain iron, carbon and hydrogen (Fe/C/H, Fe/C/H/O and related sets), and what was each trained and validated on? Include at least Aryanpour, van Duin and Kubicki 2010 (Fe/O/H), Zou, van Duin and Sorescu 2012 (C/H/Fe for Fischer-Tropsch), Islam, Zou, van Duin and Raman 2016 (Fe/C/H for hydrogen in iron and iron carbide), Lu et al. 2018 (Fe-C carburization of iron), and any Fe/C/H set used for carbon nanotube or graphene growth, hydrocarbon decomposition, coking or carburization on iron. For each give: the training set (equations of state of Fe, Fe3C, Fe5C2, carbon solution and diffusion in bcc and fcc Fe, adsorption of C, H and hydrocarbons on Fe surfaces, reaction barriers), the reported errors against DFT or experiment with numbers, whether the parameter file is published (supporting information, LAMMPS distribution, OpenKIM, SCM AMS library), and later studies that tested or criticized it. Give DOIs.

## `reaxff-cnt-growth-fe`

> Which reactive molecular dynamics studies (ReaxFF, or empirical bond-order potentials such as Tersoff, Brenner, AIREBO or the Shibuta-Maruyama Fe-C potential, with or without force-biased or time-stamped Monte Carlo) have simulated hydrocarbon (ethylene, acetylene, methane, ethanol) decomposition, carbon dissolution, carbide formation, graphitic cap nucleation, carbon nanotube growth or catalyst encapsulation and deactivation on iron nanoparticles or iron surfaces? For each give: the catalyst size and phase, the precursor and its partial pressure or number of molecules, temperature range, time step, thermostat, simulated time, accelerated sampling, the observed rates and their temperature dependence (apparent activation energies), the role of hydrogen, and any comparison with experiment. Give DOIs.

## `fe-c-h-reference`

> Give DFT and experimental reference values, with functional and DOI, that a ReaxFF Fe/C/H force field for ethylene decomposition on iron catalysts can be tested against: (1) carbon adsorption energies on Fe(110) and Fe(100) (hollow sites) relative to gas-phase C atoms and to graphite; (2) the solution energy of carbon at the octahedral interstitial site of bcc Fe relative to graphite, and the carbon migration barrier in bcc Fe (DFT and the experimental 0.87 eV); (3) the formation energy and lattice constants of Fe3C cementite; (4) H2 dissociative adsorption energy on Fe(110) and H solution and diffusion in bcc Fe; (5) adsorption energies of C2H4, C2H2 and CH3 on Fe(110) and Fe(100) and the barriers for C2H4 dehydrogenation and C-C scission on iron; and (6) the cohesive energy, lattice constant, bulk modulus and vacancy formation energy of bcc Fe.

## `md-to-measurement`

> What can reactive molecular dynamics of hydrocarbon decomposition on an iron nanoparticle (nanoseconds, a few hundred to a few thousand atoms) actually predict that a carbon nanotube forest growth experiment can test, given the timescale gap: for example the temperature dependence of carbon uptake (apparent activation energy) compared with forest growth-rate activation energies (about 1 to 2 eV in thermal CVD from ethylene), the ratio of carbon supply to carbon diffusion that leads to encapsulation, the effect of hydrogen partial pressure on surface carbon and catalyst poisoning, and the formation of amorphous carbon that would raise the Raman D/G ratio? Which papers compared ReaxFF or MD rates with experiment, how large were the discrepancies, and which acceleration methods (force-biased Monte Carlo, collective variables, hyperdynamics, high-pressure or high-temperature scaling) were used to close the gap? Give DOIs.
