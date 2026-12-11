# Edison literature queries: run 6 (forest mechanics)

Four Edison Scientific literature tasks for simulation run 6 (forest mechanics FEA) of the autonomous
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

## `forest-compression-data`

> Collect quantitative uniaxial compression and flat-punch data for vertically aligned carbon nanotube (VACNT) forests, also called arrays, turfs or bundles, grown by thermal CVD (ethylene or acetylene on Fe/Al2O3). For each study give: forest height, mass density or areal tube density and its profile along the height, tube diameter and wall number; specimen geometry (micropillar, patterned pillar, continuous film) and punch size; loading modulus, unloading modulus, the stress and strain at the onset of buckling, the plateau stress, the densification strain, the buckle wavelength and where buckles first form (base or top), strain recovery, hysteresis or energy dissipated per cycle, and rate dependence. Include Hutchens, Hall and Greer 2010; Hutchens, Needleman and Greer 2011; Pathak et al. 2012 and 2013 (local relative density); Cao et al. 2005 (Science, super-compressible films); Suhr et al. 2007 (fatigue); Raney, Misra and Daraio 2011; Zbib et al. 2008; Maschmann et al. 2011 to 2014; Abadi et al. 2012; Brieland-Shoultz et al. 2014; Yaglioglu et al. 2012; Tong et al. 2008. Give DOIs and the figure or table each number comes from.

## `forest-constitutive-models`

> Which continuum constitutive models have been used for homogenized finite-element analysis of vertically aligned carbon nanotube forests under compression and indentation, and with what parameters? Include the plastically compressible hardening-softening-hardening viscoplastic solid of Hutchens, Needleman and Greer (2011) and Needleman et al. (2012), the density-graded version of Pathak et al. (2013, ACS Nano, local relative density), anisotropic (transversely isotropic) elastic constants of forests (axial and transverse moduli, shear modulus, Poisson ratios, for example Maschmann et al. 2014 Carbon continuum analysis of buckling with anisotropic elastic measurements), bistable spring-chain models (Fraternali, Blesgen, Daraio), crushable or hyperfoam models, and any model of hysteresis and partial strain recovery under cyclic loading. Give the elastic constants, flow-strength curves, rate sensitivity, density scaling exponents (modulus and strength against density), and how each was validated, with DOIs.

## `forest-indentation-size-effects`

> How does the force-displacement response of a vertically aligned carbon nanotube forest under a flat punch, spherical tip or Berkovich tip depend on the punch size relative to the forest height and lateral extent? Report studies of large-displacement flat-punch indentation of continuous forests (for example Lu et al. 2012 Experimental Mechanics; Cao, Kukta, Korach and co-workers on buckling initiation and displacement dependence; Maschmann et al. 2011 on column-like and foam-like indentation; Qiu, Bahr, Mesarovic and co-workers on local and non-local behavior of CNT turfs; Zhang, Lu et al. on viscoelastic creep), including the edge (perimeter) shear contribution, the indentation modulus against the compression modulus, the transverse and shear stiffness of forests, and the effect of anisotropy on the contact stiffness. Give numbers and DOIs.

## `infiltrated-forest-on-foil`

> What are the mechanical properties of carbon-infiltrated carbon nanotube forests (CI-CNT, carbon nanotube templated microfabrication, Brigham Young University: Hutchison, Song, Fazio, Hanna, Jensen, Davis, Vanfleet, Sypherd, Roberts) and of vertically aligned CNT forests grown on stainless steel or other metal foils: elastic modulus parallel and transverse to the tubes, strength, fracture strain, density against infiltration time and temperature, coefficient of thermal expansion, residual stress or curvature of coated foils, adhesion and delamination of forests from metal substrates, and any bending, cantilever or vibrating-reed test of a forest-coated foil that separated the forest layer's stiffness from the substrate? Give numbers and DOIs.
