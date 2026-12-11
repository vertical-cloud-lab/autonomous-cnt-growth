# Needs full text: infiltration (pyrolytic carbon kinetics, CVI of CNT assemblies)

Papers that matter for Run 7 but that the runner could not read in full (closed journal versions, or
an open copy behind a bot check). Each item says exactly what to take. Run 10 helper (infiltration 2),
2026-12-11.

## High

Items 1-3 are Elsevier papers. On 2026-12-11 at 07:54 UTC, ScienceDirect showed a Cloudflare captcha to
the lab browser too, so I stopped without solving it (main thread). Items 1-3 need Sterling's local
session on the BYU library's access.

1. **Becker A, Huettinger KJ**, "Chemistry and kinetics of chemical vapor deposition of pyrocarbon - II.
   Pyrocarbon deposition from ethylene, acetylene and 1,3-butadiene in the low temperature regime",
   Carbon 36, 177-199 (1998), https://doi.org/10.1016/S0008-6223(97)00175-9.
   Lacroix 2009 (thesis, p. 22; secondary) says these runs were at 1000 C and that the rate rose with
   residence time. Needed, for ethylene only: (a) the temperature range, pressures, residence times and A/V values
   of the experiments (and whether A/V is per free volume); (b) the figures or tables of deposition
   rate against residence time at each temperature and ethylene pressure (digitize, keep the units);
   (c) the activation energy and the reaction order the paper states, and the "zero residence time"
   rates that Li et al. 2008 fitted (`pyc_deposition_rate_ethylene_compiled.csv`, rows Li2008:
   A = 72.4 m/s, EA = 155 kJ/mol). This is the primary source of the ethylene surface kinetics.
   Norinaga and Deutschmann 2007 (Ind. Eng. Chem. Res. 46, 3547, p. 3547) describe the Becker-Huettinger
   model as lumped C2, C4 and C6 species with first-order deposition and seven parameters (five
   adjustable rate constants) fitted to deposition rate against residence time; take those constants too.
2. **Norinaga K, Huettinger KJ**, "Kinetics of surface reactions in carbon deposition from light
   hydrocarbons", Carbon 41, 1509-1514 (2003), https://doi.org/10.1016/S0008-6223(03)00097-6.
   Needed: the measured deposition rates (deposit weights) from ethylene at 900 C, 2-15 kPa,
   residence time 0.1-1.6 s, on the honeycomb with A/V = 3.2 /mm, as a figure or table; any rate law
   fitted (order, Langmuir-Hinshelwood constants); the A/V definition. Norinaga et al. 2006 computed
   its PyC yields from these data; our rates in the compiled CSV (rows Norinaga2006) are derived from
   those yields and should be checked against the directly measured rates.
3. **Becker A, Hu Z, Huettinger KJ**, "A hydrogen inhibition model of carbon deposition from light
   hydrocarbons", Fuel 79, 1573-1580 (2000), https://doi.org/10.1016/S0016-2361(00)00030-2.
   Needed: deposition rate from ethylene against added H2 partial pressure (figure or table) with
   T, p(C2H4), residence time and A/V; the fitted inhibition constant for ethylene (Li et al. give
   1.104 at 1273 K) and whether it was measured at other temperatures. BYU infiltrates with
   H2/C2H4 about 0.9-1.5, so this sets the H2 penalty in Run 7.

## Run 7's requests (its HANDOFF H8)

Run 7 asked for three items that decide whether the forest's tortuosity is near 0.5 or near 4.4. What
the open sources give, read by Run 10's main thread on 2026-12-11:

- **Kane 2018's site density and sticking coefficient** (thesis open; answered, no full text needed):
  - The diffusion fit used a nucleation-site density on the tubes of Gamma_CNT = 600 um^-2 (p. 21).
    The same thesis counted 10^4 um^-2 on STEM images (Sec. 2.5, p. 13), 17 times more, and does not
    explain the difference.
  - Kane's model sets L^2/D equal to gamma t, where gamma is set by the ratio of dose molecules to
    adsorption sites (pp. 17-18). So for the same measured step depths, the fitted D rises with the
    assumed site density.
  - The other fit inputs (p. 21) are Gamma_Al2O3 = 3.7 nm^-2 (from the literature), sigma = 120 um^-2,
    d = 11 nm and a TMA pressure of 36 Pa. The growth per cycle is printed as 0.8 nm/cycle.
  - The sticking coefficient is 0.003, with a range of 2e-4 to 5e-2 (p. 27).
  - All are now rows of `kane2018_knudsen_diffusion_in_forest.csv`. What remains is Run 7's own refit
    with Gamma_CNT = 10^4 um^-2.
- **Song 2011's tube count against Noyce 2019's FIB counts** (open thesis; partly answered):
  - Song gives no count. He states an average spacing of about 100-150 nm (p. 30, PDF p. 41) for the
    standard catalyst of 2 nm Fe on 30 nm alumina (p. 18).
  - With hexagonal packing, that is 51 to 115 tubes per um^2 (agent-derived), against Noyce's FIB
    counts of 89-152 (4 nm Fe) and 70-139 (7 nm Fe) per um^2.
  - Run 7's survey cites Fazio 2012 for thinner Fe giving denser BYU forests, so Song's forest may sit
    at the dense end.
  - Still open: a measured count for Song's forest.
- **The temperature range of Li 2008's C2H4 fit** (open; needs item 1 below):
  - Li 2008 says only that the zero-residence-time constants were fitted to CVD experiments (p. 1098,
    refs. 19-21, all Becker and Huettinger).
  - Li and Deutschmann 2007 (Chem. Eng. Sci. 62, p. 4978) add that the constants came from CVD
    experiments (Brueggert et al. 1999; Becker and Huettinger 1998a, b). They give the hydrogen
    inhibition functions "at given temperatures" only, because there were not enough data.
  - Neither states the temperature range, so it needs Becker and Huettinger 1998 (item 1).

## Medium

4. **Faraji S**, "Pyrolytic Carbon Coatings on Aligned Carbon Nanotube Assemblies and Fabrication of
   Advanced Carbon Nanotube/Carbon Composites", PhD dissertation, North Carolina State University
   (2015), https://www.lib.ncsu.edu/resolver/1840.16/10928 (etd.pdf, 107 MB; the NC State
   repository returns a bot check to the runner, and the Internet Archive has only the 2019 item
   page). Needed: CVI conditions (precursor, T, p, flow) and every table or figure of coating
   thickness, CNT diameter, mass gain or density against infiltration time and temperature, for
   sheets and for vertically aligned arrays; any ethylene runs.
   **Resolved (Run 10, infiltration helper 3, 2026-12-11):** read from the etd.pdf the lab browser
   downloaded (key Faraji2015PhD in `references.md`); extracted into
   `faraji2015phd_cnt_diameter_density_vs_cvi_time.csv`, `faraji2015phd_cyclic_cvi_density_diameter.csv`,
   `faraji2015phd_foam_properties.csv` and `faraji2015phd_compression_cycles.csv`. Every CVI run in it
   is acetylene 600 sccm at 30 Torr and 800 C on drawn sheets or sheet stacks: there are no ethylene
   runs, no other temperature, no vertically aligned arrays infiltrated as grown, and no depth
   profiles.
5. **Faraji S, Stano KL, Rost CM, Maria J-P, Zhu YT, Bradford PD**, "Structural annealing of carbon
   coated aligned multi-walled carbon nanotube sheets", Carbon 79, 113-122 (2014),
   https://doi.org/10.1016/j.carbon.2014.07.049 (likely the "Stano et al. 2014" Run 7 asked for).
   Needed: CVI recipe and the PyC coating thickness (or CNT diameter) against CVI time, with spread.
   Covered by chapter 4 of Faraji2015PhD (same title and authors; the dissertation cites it as
   ref. 223): recipe, Table 4.1 diameters with SD and Fig. 4.3 densities are in
   `faraji2015phd_cnt_diameter_density_vs_cvi_time.csv`. Only a check that the journal version
   prints the same numbers remains (low).
6. **Bradford PD, Wang X, Zhao H, Zhu YT**, "Tuning the compressive mechanical properties of carbon
   nanotube foam", Carbon 49, 2834-2841 (2011), https://doi.org/10.1016/j.carbon.2011.03.012.
   Needed: carbon deposition recipe on the CNT arrays and density or mass gain against deposition
   time (vertically aligned arrays, i.e. closest to a forest). Faraji2015PhD's review (pp. 21-22,
   secondary) says only that the treated arrays were up to 35x stronger in compression and that
   the gain came from radial growth and rougher tubes; still needed.

## Low

7. **Faraji S, Yildiz O, Rost C, et al.**, "Radial growth of multi-walled carbon nanotubes in aligned
   sheets through cyclic carbon deposition and graphitization", Carbon 111, 411-418 (2017),
   https://doi.org/10.1016/j.carbon.2016.10.012 (CityU Scholars record behind a bot check).
   Needed: CNT diameter against the number of CVI cycles and the CVI time per cycle.
   Covered by chapter 5 of Faraji2015PhD (same title): 20 min per cycle, density and diameter
   against cycles in `faraji2015phd_cyclic_cvi_density_diameter.csv`; the journal version may
   differ and was not read.
8. **Neuschuetz D, Zimdahl S, Zimmermann E**, "Kinetics of carbon deposition by CVD from
   ethylene-hydrogen-argon mixtures at 1000-1100 C and 1 bar total pressure", Proc. 12th Int. Conf.
   on CVD, Electrochemical Society (1993) (no DOI found; cited as ref. 87 in Norinaga et al. 2006).
   The only ethylene + H2 + Ar deposition kinetics at 1 bar found; needed: rate against p(C2H4),
   p(H2) and T, and the stated order and activation energy. Check the BYU library for the volume.
9. **Zhang WG, Huettinger KJ**, "Chemical vapor infiltration of carbon fiber felt: optimization of
   densification and carbon microstructure", Carbon 40, 2529-2545 (2002),
   https://doi.org/10.1016/S0008-6223(02)00206-3. Needed: confirm that the felt densities against
   time in `li2008_methane_cvi_felt_density_vs_time.csv` are these experiments, and add the
   measured density profiles (layer densities) if tabulated. Li2008 Fig. 7 and Li2007 Fig. 7 reproduce
   some of them (`li2008_methane_cvi_felt_density_profiles.csv`,
   `li2007_methane_h2_cvi_felt_density_profiles.csv`); check whether the runs used 20 kPa CH4 with a
   0.1 s residence time (Li2007) or 22.5 kPa with 0.45 m/s inlet velocity (Li2008), the piece sizes,
   and the 30 h second-layer value that Li2008 Fig. 7 omits.

## Added late (Run 10 helper, 07:00 UTC)

10. **Li X, Ci L, Kar S, Soldano C, Kilpatrick SJ, Ajayan PM**, "Densified aligned carbon nanotube films
    via vapor phase infiltration of carbon", Carbon 45, 847-851 (2007),
    https://doi.org/10.1016/j.carbon.2006.11.010 (priority high for Run 7: carbon CVI of vertically
    aligned CNT films, the closest precedent to infiltrating a forest; no open copy found). Same group:
    Kilpatrick S, Cao A, Li X, Renna N, Ajayan P, "Densified vertically-aligned carbon nanotube arrays
    by chemical vapor infiltration", 2005 International Semiconductor Device Research Symposium,
    pp. 352-353, https://doi.org/10.1109/ISDRS.2005.1596131. Needed: precursor, temperature, pressure
    and flows; film height and initial density; density, mass gain or CNT diameter against
    infiltration time (and temperature if varied), with any depth profile across the film height.
    The abstract (read on the Harbin Institute of Technology research portal record) says growth and
    infiltration ran in one CVD/CVI step, and that SEM and microbalance measurements showed the CNT
    diameter and the film bulk density rising by an order of magnitude, with conformal, partially
    graphitized pyrolytic carbon and a compressive modulus three orders of magnitude higher.
