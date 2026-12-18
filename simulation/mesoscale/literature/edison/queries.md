# Edison literature queries: run 9 (mesoscale forest mechanics and growth-termination models)

Four Edison Scientific literature tasks for simulation run 9 (mesoscale forest and population growth models) of the autonomous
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

## `mesoscale-forest-mechanics`

> Which mesoscale or coarse-grained simulations have modeled the structure and uniaxial compression or indentation of vertically aligned carbon nanotube (CNT) forests (arrays, turfs, carpets)? Include the Volkov-Zhigilei mesoscopic model and its LAMMPS implementations (pair_style mesocnt by Kloza and Elliott, mesont/tpm), Wittmaack, Volkov and Zhigilei 2018 and 2019, finite-element growth models of Maschmann (2015) and Hajilounezhad et al. (2019 to 2021), and bead-spring or coarse-grained models (Cranford and Buehler, others). For each: the CNT type and diameter, number density or relative density, waviness or tortuosity, forest height and system size, strain rate, boundary conditions, the predicted compressive modulus and buckling or plateau stress and how they scale with density and waviness, whether bundling by van der Waals adhesion matters, the comparison with experiments, and the compute cost. Give DOIs.

## `forest-modulus-data`

> Give measured values of the compressive (uniaxial or flat-punch) elastic modulus, buckling or plateau stress and recovery of vertically aligned carbon nanotube forests, together with each forest's mass density (g/cm3), areal number density (CNTs per cm2), CNT outer diameter and number of walls, height, waviness or tortuosity (if measured), test method (flat punch, micropillar compression, nanoindentation, macroscopic compression), punch size and strain rate. Include Cao et al. 2005, Hutchens et al. 2010 and 2011, Pathak et al. 2009, 2012 and 2013, Abadi et al. 2012, Zbib et al. 2008, Tong et al. 2008, Mesarovic et al. 2007, McCarter et al. 2006, Qi et al. 2003, Raney, Misra and Daraio 2011, Maschmann et al. 2011, Brieland-Shoultz et al. 2014, Poelma et al. 2014 and later work. State how modulus scales with density (exponent) and the spread between studies. Give DOIs and the figure or table each number comes from.

## `termination-models`

> What kinetic models describe how vertically aligned carbon nanotube forest growth slows and stops, and what are their equations and fitted parameters? Cover the Puretzky et al. (2005, 2008) catalyst model with carbon flux, diffusion and poisoning by an amorphous carbon layer; the radioactive-decay (single lifetime) model of Futaba et al. 2005 and Einarsson et al. 2008; the abrupt self-termination of Meshot and Hart 2008; the collective mechanism and population growth dynamics of Bedewy, Meshot, Hart and coworkers (2009, 2011, 2012) with CNT number density measured by small-angle X-ray scattering and mass, the self-supporting density threshold, activation and deactivation time distributions, and the mechanical coupling model of Bedewy and Hart 2013; Stadermann et al. 2009; Park, Bedewy, Hart; and growth under applied load (Hart and Slocum 2006, Dee et al. 2019). Which data sets (growth curves, density versus height, diameter versus height) were published, and with what time resolution? Give DOIs.

## `insitu-discrimination`

> Which in-situ measurements during carbon nanotube forest chemical vapor deposition can tell apart catalyst deactivation (each CNT slows), loss of active CNTs (number density decays, collective termination) and carbon-supply or diffusion limitation through the forest? Give the techniques that have been used (laser displacement or triangulation, telecentric shadow imaging, optical reflectivity and interference, optical absorbance, synchrotron X-ray scattering (SAXS, WAXS) and X-ray attenuation for density, in-situ Raman D/G and RBM, quartz crystal or oscillating microbalance and thermogravimetric mass, environmental TEM), the height, mass, density or spectral resolution and sampling rate each achieved, the forest heights and growth rates, and what each found about termination. Also: how forest density along the height has been measured after growth (X-ray attenuation, SAXS mapping, optical attenuation, SEM image analysis). Give DOIs.
