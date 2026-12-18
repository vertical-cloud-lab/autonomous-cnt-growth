# Edison literature queries: catalyst-thickness metrology (not run: login refused)

Two Edison Scientific literature tasks for the catalyst-thickness metrology survey of the autonomous
CNT forest growth instrument. Task ids would be written to `task-ids.json` at
submission; each task's answer and fetched artifacts go in its `<label>-<task id>/` folder.
Status and file list: [`README.md`](README.md).

| Field | Value |
|---|---|
| Date | 2026-12-12 |
| Job | `JobNames.LITERATURE` = `job-futurehouse-paperqa3` (PaperQA3 literature review) |
| Client | `edison-client` 0.19.0, Python 3.12.16 |
| Endpoint | `https://api.platform.edisonscientific.com` (the client's default PROD stage) |
| Script | [`edison_tasks.py`](edison_tasks.py): `submit`, then `wait` (which also fetches) |

The query texts below are verbatim. The same strings are in `QUERIES` in the script and in
each task's `task.json` (`query`).

## `catalyst-thickness`

> How do research groups that grow vertically aligned carbon nanotube (CNT) forests from thin-film catalysts (Fe about 0.5 to 3 nm on Al2O3 about 5 to 30 nm, on silicon) measure the catalyst and support film thicknesses, including thickness gradients across one substrate (for example combinatorial masked deposition, wedge or gradient catalyst libraries)? Which methods have been used (quartz crystal microbalance during evaporation or sputtering, spectroscopic ellipsometry, X-ray reflectivity, X-ray fluorescence, Rutherford backscattering, AFM step height, stylus profilometry, XPS), with what reported precision or uncertainty in nm, what calibration chain, and how was the oxidation of ultrathin Fe in air handled? How large is the run-to-run or across-wafer variation of catalyst thickness, and how strongly does it change forest height, density and catalyst lifetime? Give the key papers with DOIs.

## `ultrathin-metrology`

> For measuring the thickness of ultrathin films (0.5 to 20 nm) of Fe or iron oxide and of Al2O3 on silicon, compare spectroscopic ellipsometry (including in-situ, mapping and imaging ellipsometry), X-ray reflectivity, X-ray fluorescence, quartz crystal microbalance, in-situ optical reflectance or transmittance monitoring, stylus profilometry, white-light or laser interferometry, and AFM step height. For each give the reported precision and accuracy in nm with the sample measured, the thinnest film measured reliably, the sensitivity to optical constants, island growth and oxidation, whether a step edge is needed, the lateral resolution for mapping thickness gradients, measurement time, and known systematic errors (for example phase change on reflection in interferometric step heights across dissimilar materials, tooling factor and Z-ratio errors in QCM). Give key papers and standards with DOIs.
