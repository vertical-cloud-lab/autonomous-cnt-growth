# Edison literature queries: run 3 (gas-phase chemistry)

Four Edison Scientific literature tasks for simulation run 3 (gas-phase chemistry of the preheater) of the autonomous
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

## `ethylene-pyrolysis-mechanisms`

> Which detailed gas-phase kinetic mechanisms have been validated against ethylene (C2H4) pyrolysis, with and without H2 dilution, in flow reactors, jet-stirred reactors or shock tubes near 1 atm and 900 to 1400 K (residence times 0.05 to 5 s), with measured species for C2H2, CH4, C2H6, C3H6, propyne and allene, vinylacetylene, 1,3-butadiene, benzene and PAH? For each mechanism (Norinaga and Deutschmann, CRECK, ABF, USC Mech II, AramcoMech, KAUST KM2, Caltech or Blanquart, NUIGMech, San Diego and others) give the experimental data sets it was tested against (conditions and DOIs), how well it agreed (which species it over- or under-predicts, and by how much), and where its files can be downloaded and under what terms. Which mechanism is best for ethylene and hydrogen at 600 to 1000 C, 1 atm and 0.5 to 5 s, as used in carbon nanotube chemical vapor deposition?

## `cnt-thermal-treatment`

> What do studies of carbon nanotube forest growth with a separately heated (preheated or thermally treated) hydrocarbon feed find about which gas-phase species form from C2H4 and H2 and which ones control growth rate, catalyst lifetime and terminal height? Include Meshot et al. 2009 (ACS Nano), Plata et al. 2009 (Environ. Sci. Technol.) and 2010 (ACS Nano), Nessim et al. 2008 to 2011, Hart and Slocum 2006, van Laake et al. 2007, Zhong et al. 2009 (acetylene as a key precursor), Hasegawa and Noda, Eres et al., Giannetto et al. 2023 and later work. Give the conditions (preheat and substrate temperatures, residence times, compositions, pressure), the measured species concentrations against preheat temperature, any kinetic model used and its mechanism, and DOIs.

## `in-situ-gas-analysis`

> Which in-situ or online gas analysis methods (quadrupole mass spectrometry, FTIR, gas chromatography, laser absorption, residual gas analyzers with capillary sampling) have been used during carbon nanotube or graphene chemical vapor deposition from ethylene or acetylene with hydrogen and water at atmospheric or reduced pressure? For each: which species were detectable and at what detection limits (ppm), the time resolution, the sampling configuration, mass-spectral interferences (for example C2H4 and CO at m/z 28, N2), and what the measurements revealed about growth (correlations of growth rate or lifetime with C2H2, vinylacetylene, 1,3-butadiene, benzene, methane, water or hydrogen). Give DOIs.

## `water-oxygen-preheat`

> In carbon nanotube CVD from C2H4 and H2, what happens when a small amount of O2 is added to the feed and passed through a preheater to make water in situ (for example Nessim et al. 2009 Nano Letters and the Robofurnace of Oliver et al. 2013)? What does gas-phase kinetics predict, and what was measured, for the conversion of ppm-level O2 to H2O versus CO, CO2, formaldehyde and other oxygenates at 600 to 1000 C and 1 atm in excess H2 and ethylene? Separately: does ppm-level water react with C2H4 or H2 in the gas phase at these conditions, and how does H2 dilution change ethylene conversion and acetylene formation in the gas phase? Give DOIs.
