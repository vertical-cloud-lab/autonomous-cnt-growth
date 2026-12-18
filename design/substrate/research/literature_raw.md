# Substrate and catalyst: raw literature notes

Collected 2026-12-12 by Claude (agent) for the substrate and catalyst work. Manual searches only (web
search, WebFetch, curl of open full texts, the OpenAlex, Crossref, Semantic Scholar and Europe PMC APIs);
no Edison, no sign-ins, nobody contacted. Raw notes, not a synthesis: each bullet gives the source, how
it was read and the facts with short quotes and page numbers. "Printed p." is the page number printed on
the page; "PDF p." is the page index in the file when no number is printed.

Tags: **full text** (the passage quoted was read in the paper or thesis), **abstract-only** (only the
abstract was available; no key claim should rest on it alone), **page-read** (a vendor or facility page).

**Access notes.** BYU ScholarsArchive (`scholarsarchive.byu.edu`), RSC, AIP and some Wiley pages
returned a Cloudflare "Just a moment..." challenge to the runner, and Optica returned a captcha; those
were not retried. The BYU Department of Physics and Astronomy hosts senior, honors, MS and PhD theses at
`https://physics.byu.edu/docs/thesis/<n>` (list at <https://physics.byu.edu/department/theses>) with no
challenge, and that is where most of the BYU process detail below comes from. `www.cleanroom.byu.edu`
timed out; its equipment list was read from the Wayback Machine copy of 2025-12-11.

## Q1. What BYU's CNT group does now for catalyst preparation

### Summary of what the sources say (agent's reading; details and quotes below)

| Period, source | Substrate | Al2O3 (barrier) | Fe (catalyst) | Patterning | Growth |
|---|---|---|---|---|---|
| 2008, Hutchison; Turner; Hurd (senior theses) | Si, SiO2 or Si3N4 wafers; 4 in. Si | 20 to 30 nm, e-beam ("Denton Vacuum E-beam Evaporator"), at 30 uTorr or lower | 2 to 7 nm (4 nm standard), thermal evaporation at 4 uTorr or lower | AZ3312 or AZ3330, Karl Suss aligner, AZ 300 MIF, lift-off in Microposit 1165 | 1 in. quartz tube (Lindberg Blue M EW-33850), 750 C, H2 + C2H4 |
| 2009 to 2016 (Black, Wood, Hansen, Barrett, Barton, Boyer, A. Davis) | 4 in. Si | 30 nm e-beam (1e-5 Torr, 60 to 90 nm/min) | 4, 6 or 7 nm (0.3 to 0.5 nm in one ethylene-purity study), thermal evaporation, "alumina (Al2O3) coated tungsten wire basket" | AZ3312/3330/3030, MA 150 CC aligner, lift-off in 1165 or NMP | 750 to 770 C |
| 2018 to 2019 (Kane, Dodson) | (100) Si | 50 nm e-beam, "Denton Integrity 20 Coating System Vacuum E-beam Evaporator", crystal-monitor controlled | 4 nm, "resistive thermal evaporation (cryopumped system)", the group's "in-house thermal evaporator, JIM" | AZ3330, NMP lift-off | 750 C |
| 2020 to 2023 (Roberts, DeFord) | Si | "approximately 30 to 40 nm" by "e-beam evaporation or sputtering"; 50 nm sputtered (DeFord) | 2 nm (neural probes, chosen by a DOE) or 4 nm, thermal evaporation | AZ3030/3330, NMP lift-off | 750 to 760 C |
| 2024 to 2026 (Olsen; Brady; Kemper; Hampson) | n-type (100) Si, fused silica | 50 to 70 nm, (reactive) sputtering ("UHV sputtering") | 4 nm, "custom built thermal evaporator" / "resistive thermal evaporation" | HMDS + AZ3330 (Laurell spinner, MA 150 CC), protective resist coat before cleaving or dicing, NMP lift-off with sonication | 1 in. quartz tube (Lindberg/Blue TF55030COMA-1), 750 C, 311 sccm H2, 338 sccm C2H4, Ar 300 sccm cool-down |
| CI-CNT on metal (Jensen and A. Bowden groups, 2023 to 2025) | Ti6Al4V 9 mm squares | 200 nm e-beam | 6 nm thermal | none (blanket) | 750 C growth, 900 C infiltration |

How sure: high for the 2008 to 2019 e-beam Al2O3 plus thermal Fe process (many theses, consistent
wording and tool names). Medium for "now" (2024 to 2026): four recent theses say the Al2O3 is sputtered
(50 to 70 nm, "reactive" or "UHV" sputtering), but none names the sputter tool, and one 2026 thesis
still used e-beam Al2O3 on titanium. No source says whether Al2O3 and Fe are deposited without breaking
vacuum; the process as written breaks vacuum (Al2O3 on the blank wafer, then lithography, then Fe in a
separate thermal evaporator), so the Al2O3 surface sees developer, resist and air before Fe goes on.

### Sources

- **Hutchison, D. N. (2008).** "Vertically aligned carbon nanotubes as a framework for microfabrication
  of high aspect ratio MEMS." BYU senior thesis (B.S.), advisor R. C. Davis, Aug 2008.
  <https://physics.byu.edu/docs/thesis/95>. **Full text.**
  - Printed p. 7: "Beginning with a Si, SiO2, or Si3N4 wafer, 30 nm of alumina (Al2O3) is deposited by
    electron-beam evaporation onto the substrate at a pressure of 30 uTorr or lower."
  - Printed p. 7: "AZ3330 photoresist is then spun onto the sample to a thickness of about 1 um, exposed
    in the desired pattern, and developed. Note that the developer etches alumina so the developing
    process (35 seconds in AZ 300 MIF developer) results in a reduction in the alumina thickness of
    about 3 nm at the places where the resist is developed".
  - Printed p. 7: "Next, 4 nm of iron is deposited by thermal evaporation at a pressure of 4 uTorr or
    lower. The sample is then immersed in a resist stripper (Microposit 1165, MicroChem) and sonicated
    for 15 minutes." (Fig. 2.1 caption, printed p. 6, says 7 nm Fe; the methods text says 4 nm.)
  - Printed p. 8, a BYU library by shadow masking and shutter stepping: "a single Si wafer was coated
    with different thicknesses of alumina from 0.8 to 71 nm, by shadow-masking 1 cm2 regions and doing
    many alumina evaporations." and "Several Fe thicknesses were deposited on different samples in the
    same run, by incrementally opening the shutter."
  - Printed p. 8 to 10, results: alumina "appears to have little effect on the height of the forest as
    long as there are at least 20 nm of alumina present"; "Below an alumina thickness of about 4 nm,
    there is no vertically-aligned growth observed". For Fe: "there is a cutoff thickness of iron below
    which no forest growth is observed"; "The range of thicknesses from about 3-5 nm seem to yield the
    most uniform growth"; no forest above about 20 nm.
  - Printed p. 10 to 11, growth: "The sample is placed on a quartz boat in a 1-inch quartz tube furnace
    (Lindberg Blue M EW-33850) and heated from room temperature to 750 C flowing 500 sccm of H2."
    C2H4 700 sccm at temperature; Ar 350 sccm cool-down. Printed p. 9: tube cleaned by passing air at
    950 C; "this nonuniformity seems to be more controllable when the tube is frequently cleaned."
- **Hutchison, D. N., Morrill, N. B., Aten, Q., Turner, B. W., Jensen, B. D., Howell, L. L., Vanfleet,
  R. R., Davis, R. C. (2010).** "Carbon nanotubes as a framework for high-aspect-ratio MEMS
  fabrication." J. Microelectromech. Syst. 19(1), 75-82. doi:10.1109/JMEMS.2009.2035639.
  **Abstract-only** (paywalled; not OA in OpenAlex). Abstract: patterned forests "rendered mechanically
  robust by chemical vapor infiltration and released by etching an underlying sacrificial layer"; Si and
  SiN fillers. The catalyst recipe is presumably the one in Hutchison's 2008 thesis above (same author,
  same process figure); not verified in the paper.
- **Turner, B. W. (2008).** "Effect of catalyst thickness and barrier layers on patterned
  vertically-aligned carbon nanotube growth." BYU senior thesis, advisor R. C. Davis, Apr 2008.
  <https://physics.byu.edu/docs/thesis/100>. **Full text.**
  - Printed p. 5: "Alumina (20 nm) and titanium (34 nm) were deposited with a Denton Vacuum E-beam
    Evaporator."
  - Printed p. 5 to 6: "A 1 um layer of AZ3312 photoresist was spun onto the wafers and then baked at
    90 C for 1 min." Exposed "using a Karl Suss Mask Aligner"; "a 2 nm Fe film was deposited on the
    samples using a thermal evaporator"; "For the Fe catalyst thickness experiment, 1 nm to 15 nm of Fe
    was deposited on the samples also using a thermal evaporator. The remaining resist was lifted off
    with 1165 Microposit Remover".
  - Printed p. 6: 1 in. tube furnace; heat to 750 C in 500 sccm H2 + 125 sccm Ar; 620 sccm C2H4; "The
    C2H4 flow was controlled with a LabView program and solenoid valves", 2 s growths.
  - Printed p. 4 and 13: "Alumina was found to be the most effective barrier layer"; native SiO2 and Ti
    "showed significant Fe loss through diffusion and Fe-Silicide formation"; "a combination of alumina
    and 2 nm of Fe were the ideal combination for the structures we desire."
- **Hurd, K. B. (2008).** "Process for aggregation of micron-sized patterns of vertically aligned carbon
  nanotube forests." BYU senior thesis, advisor R. C. Davis, Aug 2008.
  <https://physics.byu.edu/docs/thesis/90>. **Full text.** Printed p. 7: "A 4-inch silicon wafer was
  coated with 30 nm of alumina using an Denton Vacuum E-beam Evaporator." AZ3312 at 3000 rpm; Karl Suss
  aligner; AZ300MIF 40 s; "A 2 nm iron layer was deposited onto the wafer with the WHAT TYPE??????
  evaporator" (an unfilled placeholder in the thesis itself); lift-off in 1165 with 15 min sonication.
- **Black, S. W. (2009).** "Maximizing carbon nanotube forest growth with 99.5% pure ethylene." BYU
  Physics 492R capstone report, advisors R. Davis and R. Vanfleet, Jul 2009.
  <https://physics.byu.edu/docs/thesis/170>. **Full text.**
  - Printed p. 3: "A 30 nm layer of alumina was deposited onto 4 silicon wafers with an E-beam
    evaporator." (Probably 4 in. wafers; the inch mark may be lost.) Resist AZ-3330 "spun at 5500 rpm
    for 60 seconds to approximately 2 um"; "Although the developer etches alumina, the exposure for 35
    seconds does not etch enough alumina to affect CNT growth".
  - Printed p. 3: "iron was deposited onto the wafers with a thermal evaporator. Iron was deposited on
    three wafers at a rate according to the crystal monitor to be 1.0 A/sec. for 3 seconds for the first
    wafer, 4 seconds for the second wafer, and 5 seconds for the third wafer as timed by a stopwatch."
    Lift-off by sonication in Microposit 1165 for 15 min.
  - Printed p. 3: AFM of the patterned Fe gave 5.23, 8.02 and 11.80 nm, "very different" from the
    monitor, because "As the developer removed the exposed photo resist, it etched away at the alumina
    layer"; "No witness sample was placed in the thermal evaporator".
  - Printed p. 5 to 6, QCM calibration: Fe evaporated at 1.0 A/s for several times on unpatterned
    Si/alumina, edge made with "An abruptor", step measured by AFM; fit "y = 1.0128x R2 = 0.979" over 0 to
    3 nm (AFM vs crystal monitor); "the crystal monitor measures the iron deposited to be very similar to
    the actual thickness of the iron layer."
  - Printed p. 2 and 13: Fe 0.30 to 0.51 nm (calibrated), 770 C, 10 min; best "0.304 nm thick iron
    catalyst, a 190 sccm hydrogen flow-rate, and a 174 sccm ethylene flow-rate at 770 C. This recipe
    yields an average growth of 1146 um in 10 minutes".
- **Wood, T. S. (2011).** "Mechanical properties of a-carbon infiltrated carbon nanotube templated
  materials." BYU honors thesis, advisor R. Davis, Aug 2011.
  <https://physics.byu.edu/docs/thesis/282>. **Full text.**
  - Printed p. 17: "Wafer preparation began by depositing 30 nm of alumina (Al2O3) onto a four-inch Si
    wafer through electron beam (E-Beam) evaporation at a pressure below 10 Torr." (exponent lost in the
    PDF text; presumably 10^-x Torr.)
  - Printed p. 18: "AZ3312 photoresist was then spin-coated at 4000 rpm for 1 minute"; "(Karl Suss Mask
    Aligner, MA 150 CC used for photolithographic procedure)"; AZ300MIF ~35 s. "Roughly half of the
    samples were coated with 4 nm of Fe and the other half were coated with 7 nm of Fe. The deposition
    of both thicknesses occurred through thermal evaporation at a pressure below 5 Torr at a rate of 0.1
    nm /second." (exponent lost again.) Lift-off in "Shipley Microposit 1165 resist stripper".
  - Printed p. 19: "Patterned wafers were then cut into individual samples with a diamond scribe and
    placed in a one-inch diameter tube furnace"; 750 C, 6 min, 193 sccm H2 + 129 sccm C2H4;
    infiltration at 900 C with 199.5 sccm Ar + 189.9 sccm C2H4.
- **Song, J. (2011).** "Fabrication and application of vertically aligned carbon nanotube templated
  silicon nanomaterials." BYU PhD dissertation, advisor R. Davis, Oct 2011.
  <https://physics.byu.edu/docs/thesis/847> (also ScholarsArchive etd 4085, blocked). **Full text.**
  PDF p. 27: "A thin film of alumina is deposited on patterned substrates using an e-beam evaporator, and
  then a thin film of iron is deposited on patterned substrates with alumina using a thermal
  evaporator." Fig. 2.2 (PDF p. 28): AFM of 10 vs 30 nm alumina with 0.6 nm Fe; "the VACNT growth is
  good in either speed or orientation when the alumina film thickness was over 10 nm." PDF p. 47: "a
  catalyst stack consisting of 30 nm of Al2O3 and 3 nm of Fe"; 1 in. furnace, 750 C, 400 sccm H2,
  700 sccm C2H4.
- **Song, J., Jensen, D. S., Hutchison, D. N., Turner, B., Wood, T., Dadson, A., Vail, M. A., Linford,
  M. R., Vanfleet, R. R., Davis, R. C. (2011).** "Carbon-nanotube-templated microfabrication of porous
  silicon-carbon materials with application to chemical separations." Adv. Funct. Mater. 21(6),
  1132-1139. doi:10.1002/adfm.201001851. **Abstract-only.** "the microscale dimensions are controlled by
  the lithographic patterning of the CNT growth catalyst". Catalyst details not read.
- **Fazio, W. C., Lund, J. M., Wood, T. S., Jensen, B. D., Davis, R. C., Vanfleet, R. R. (2011).**
  "Material properties of carbon-infiltrated carbon nanotube-templated structures for microfabrication
  of compliant mechanisms." Proc. ASME IMECE 2011, 481-490. doi:10.1115/IMECE2011-64168.
  **Abstract-only.** Two factors varied, "iron layer thickness and infiltration time"; "The highest
  fracture strain observed was 2.48% ... obtained using an iron layer thickness of 10 nm and an
  infiltration time of 30 minutes."
- **Moulton, K., Morrill, N. B., Konneker, A. M., Jensen, B. D., Vanfleet, R. R., Allred, D. D., Davis,
  R. C. (2012).** "Effect of iron catalyst thickness on vertically aligned carbon nanotube forest
  straightness for CNT-MEMS." J. Micromech. Microeng. 22(5), 055004.
  doi:10.1088/0960-1317/22/5/055004. **Abstract-only.** "both straight sidewalls and good edge
  definition are achieved using an iron thickness between 7 and 8 nm. Below this thickness, individual
  CNTs are well aligned, but the sidewalls ... are not always straight. Above this thickness ... edge
  definition is poor"; "The proximity of a device or feature to other regions of iron catalyst also
  affects CNT growth." (Moulton's 2010 BYU MS thesis "Straightness of growth for carbon nanotube
  microelectromechanical systems" is on ScholarsArchive, blocked.)
- **Hansen, R. (2012).** "Mechanical and electrical properties of carbon-nanotube-templated metallic
  microstructures." BYU honors thesis, advisor D. Allred, Jul 2012.
  <https://physics.byu.edu/docs/thesis/317>. **Full text.** Printed p. 8 (Fig. 2.1): "30 nm of Al2O3 is
  deposited on substrate by E-beam evaporation" and "6 nm of Fe is thermally evaporated". Printed p. 9:
  "we deposited 6 nm of iron on the substrate through thermal evaporation, and we verified the thickness
  indicated by the thermal evaporator's crystal monitor using atomic force microscopy."
- **Zufelt, K. (2012)**, <https://physics.byu.edu/docs/thesis/331>; **Brown, C. (2014)**,
  <https://physics.byu.edu/docs/thesis/464>; **Barrett, L. (2014)**,
  <https://physics.byu.edu/docs/thesis/649>. BYU senior theses. **Full text** (method passages only).
  All: 30 nm Al2O3 by e-beam; Fe 6 nm (Brown) or 7 nm (Zufelt, Barrett) by thermal evaporation; lift-off.
- **Barton, D. (2015).** "Nickel and copper electroplating of patterned carbon-coated carbon nanotube
  forests..." BYU senior thesis, advisor R. Vanfleet, Aug 2015.
  <https://physics.byu.edu/docs/thesis/695>. **Full text.** Appendix A (printed p. 39): "Deposit 30nm
  of alumina on the silicon wafer by electron beam evaporation under 50 utorr." "Spin AZ-3030 postive
  photoresist." "Pattern the photoresist with a Karl Suss Mask Aligner MA 150 CC." "Deposit 7nm of iron
  by thermal evaporation under 100 utorr." "Place sample in a 1-in quartz tube furnace (Lindberg Blue M
  EW-33850)".
- **Barrett, L. K. (2015).** "Silicon carbon nanotube lithium ion batteries." BYU MS thesis, advisor
  R. Davis, Dec 2015. <https://physics.byu.edu/docs/thesis/1324>. **Full text.** Printed p. 6: "First,
  30 nm of Al2O3 is coated onto a silicon wafer by electron beam deposition. Then a patterned layer of
  4 nm of Fe is deposited using a lift off process and thermal evaporation."
- **Boyer, N. E. (2016).** "Microfabrication with smooth, thin CNT/polymer composite sheets." BYU MS
  thesis, advisor R. Davis, Jun 2016. <https://physics.byu.edu/docs/thesis/1308>. **Full text.**
  - Printed p. 7: "For thermal evaporators, the material to be deposited is in an alumina (Al2O3) coated
    tungsten wire basket and is heated by resistive heating of the tungsten wire basket with a high
    voltage." "In both evaporators, a quartz crystal monitor is used to measure the thickness of the film
    being deposited."
  - Printed p. 13: "The patterned bilayer catalyst for CNT growth consisted of 4 nm of patterned iron on
    30 nm of alumina (Al2O3)". "The thin film of alumina was deposited on a silicon wafer using an
    electron beam evaporator at a pressure of 1x10-5 torr and at a rate of 60 to 90 nm/min". Resist
    "AZ 3330-F ... spin cast onto the wafer at 5000 rpm for 60 s", contact aligner, 100 mJ/cm2.
  - Printed p. 14: "A 4 nm thick iron film was then deposited on the wafer in a thermal evaporation at a
    pressure of 1x10-5 torr and at a rate of approximately 2.4 nm/min". NMP lift-off; 1 in. tube,
    750 C, 170 sccm H2, then +470 sccm C2H4 for about 12 min; 20 sccm Ar cool-down to 200 C.
- **Davis, A. (2016).** "Carbon nanotube templated manufacturing of hierarchically structured fluid
  filters." BYU senior thesis, advisor R. Vanfleet, Apr 2016. <https://physics.byu.edu/docs/thesis/736>.
  **Full text.** Printed p. 6: "Fabrication is done on a 4 inch diameter silicon wafer substrate. A 30
  nm barrier layer of alumina is deposited onto a silicon wafer using a Denton Vacuum E-beam
  Evaporator." Printed p. 7: "a 4-7 nm thick iron film is deposited on top of the photoresist using
  thermal evaporation"; lift-off in "Microposit 1165 or NMP", sonicated about 20 min.
- **Kane, D. A. (2018).** "Penetration depth variation in atomic layer deposition on multiwalled carbon
  nanotube forests." BYU MS thesis, advisor R. Vanfleet, Dec 2018.
  <https://physics.byu.edu/docs/thesis/1364>. **Full text.** Printed p. 5: "50 nm of Al2O3 were
  deposited on a (100) silicon wafer by e-beam evaporation (Denton Vacuum). Depositing the Al2O3 by
  other methods is a possibility. Amama et. al. reported that the nanotube growth rate on sputtered
  Al2O3 was slightly greater than the growth rate on e-beam deposited Al2O3, but ALD deposited Al2O3 had
  a much lower CNT growth rate." Printed p. 6: AZ3330 "with 1 cm2 circular holes. 4 nm of iron were
  then deposited by resistive thermal evaporation (cryopumped system)." NMP lift-off, 15 min sonication.
- **Dodson, B. D. (2019).** "Electrical conductivity of the aluminum oxide diffusion barrier following
  catalytic carbon nanotube growth." BYU MS thesis, advisor R. Vanfleet, Dec 2019.
  <https://physics.byu.edu/docs/thesis/1418> (ScholarsArchive copy). **Full text.**
  - Printed p. 6: "Silicon wafers were initially coated with 50 nm of aluminum oxide which was deposited
    on the wafers using a Denton Integrity 20 Coating System Vacuum E-beam Evaporator while the
    thickness was controlled using a crystal monitor." W (100 nm) in "a Kurt J. Lesker PVD 75 sputtering
    system".
  - Printed p. 7: Fe "was accomplished with our in-house thermal evaporator, JIM. The thickness of the
    iron thin film was monitored via crystal monitor, which reported 4 nm of iron had been deposited."
  - XPS finding (PDF p. 32): "carbon is being incorporated in the e-beam deposited aluminum oxide during
    deposition".
- **Dodson, B. (2017).** "Feasibility of an electrical interconnect in carbon-nanotube-templated
  microfabrication." BYU senior thesis, advisor R. Vanfleet, May 2017.
  <https://physics.byu.edu/docs/thesis/774>. **Full text.** Fig. 1.4: alumina "deposited by electron
  beam physical vapor deposition"; iron "deposited by thermal evaporation".
- **Roberts, S. (2020).** "Mechanical characterization of carbon nanotube based neural probes." BYU
  senior thesis, advisor R. Davis, Aug 2020. <https://physics.byu.edu/docs/thesis/1451>. **Full text.**
  - Printed p. 10 to 11: "A thin film of alumina ... approximately 40 nm thick is deposited on the
    silicon surface in a cleanroom setting via electron beam (e-beam) evaporation or sputtering."
    "Even though each method produces different thin film morphologies, both produce alumina layers
    suitable for carbon nanotube growth." Resist "AZ3030"; lift-off in NMP; growth at 760 C.
  - Printed p. 12: sensitivity list: "water content in growth chamber, gas flow rate, gas ratio,
    temperature, iron thickness, thin films stacking order, substrate material, alumina morphology,
    annealing time, temperature ramp rate, growth temperature".
  - Printed p. 15 (Table 1): two-level fractional factorial, Fe 2 vs 4 nm, 740 vs 760 C, 500 vs 800
    sccm, H2:C2H4 0.9 vs 1.1; 8 runs x 3 repeats on "square blanket growth samples".
  - Printed p. 33: best "760 C, 500 sccm, a H2:C2H4 ratio of 1.1, and an iron thickness of 2 nm";
    "the CNT growth is dominated by the iron thickness, the gas flow rate, and the second order
    interaction between temperature and flow rate."
- **Roberts, S. M. (2023).** "Mechanical characterization of vertically aligned carbon nanotube forest
  microelectrodes for neural interfacing." BYU MS thesis, advisor R. Davis, Dec 2023.
  <https://physics.byu.edu/docs/thesis/1671>. **Full text.** Printed p. 13: "In our method, we used 2
  nm of iron". Printed p. 14: "Approximately 30 to 40 nm of alumina is deposited on the silicon via
  electron beam (e-beam) evaporation or sputtering." "With 2 nm of iron, CNT structures up to one mm
  height can be grown in 15 minutes."
- **Roberts, S. M., Carter, J. S., Jensen, B. D., Vanfleet, R. R., Davis, R. C. (2026).** "Mechanical
  characterization of vertically aligned carbon nanotube forest microelectrodes for neural
  interfacing." Front. Neurosci. 20, 1864874. doi:10.3389/fnins.2026.1864874. **Full text** (OA).
  Sec. 2.1 (p. 3): fabrication "adapted from Chen et al. (2018)" (catalyst stack not restated);
  infiltration "using a '1' quartz tube CVD furnace at 900 C, with ethylene and hydrogen flow rates of
  337 and 310 sccm". p. 9: forest morphology "is sensitive to growth conditions, including temperature,
  iron thickness, catalyst pattern, gas flow rates, and local gas composition ... which can lead to
  significant CNT forest sample-to-sample variation even under quite similar growth conditions."
- **DeFord, M. (2023).** "The development and characterization of tunable alumina-carbon nanotube
  composite structures." BYU senior thesis, advisor R. Vanfleet, Aug 2023.
  <https://physics.byu.edu/docs/thesis/1656>. **Full text.** Printed p. 8: "The substrate we use is a
  silicon wafer coated with a thin film of sputtered alumina with a nominal thickness of 50 nm." "4 nm
  thin films of iron were used in this work. These thin films of iron are deposited on the substrate via
  thermal evaporation." Printed p. 9 to 10: ALD in "a Lesker ALD-150LX deposition system" (so BYU has an
  ALD Al2O3 tool, used here for coating forests, not for the barrier).
- **Olsen, S. C. (2024).** "Extreme ultraviolet and X-ray applications of carbon nanotube devices." BYU
  PhD dissertation, advisor R. Vanfleet, Aug 2024. <https://physics.byu.edu/docs/thesis/1712>.
  **Full text.**
  - Printed p. 26: "Substrate preparation started with sputtering 70 nm of alumina onto a n-doped Si
    (100) wafer. Hexamethyldisilazane (HMDS) and photoresist AZ3330 were spin coated onto the wafer using
    a Laurell spinner (model number WS-400A-6NPP-LITE) at 6000 rpm for 60 seconds." "Karl Suss Aligner
    (MA 150 CC)". "Four nm of iron was deposited using a thermal evaporator. The wafer was then diced
    into individual die, sonicated in N-methyl-2-pyrrolidone (NMP) for 20 minutes".
  - Printed p. 52: "Substrate preparation started with reactive sputtering 70 nm of alumina onto an
    n-doped Si (100) wafer." "A 1 inch diameter quartz tube furnace (Lindberg/Blue, model number
    TF55030COMA-1) was used to grow VACNTs." H2 311 sccm during heating "to reduce the iron"; 750 C with
    338 sccm C2H4 for 30 min; Ar 300 sccm to 200 C.
  - Appendix (PDF p. 92): shim-stock substrates "roughly 0.3 x 1.0 x 3.0 mm" "coated with 50 nm of
    Al2O3. After photolithography, 4 nm of iron were deposited via thermal evaporation."
- **Brady, T. (2025).** "Deposition of silica onto carbon nanotubes." BYU senior thesis, advisor R.
  Vanfleet, Aug 2025. <https://physics.byu.edu/docs/thesis/1775>. **Full text.** Printed p. 6: "The
  method for growing MWCNTs begins with depositing 50 nm of Al2O3 onto a (100) silicon wafer via
  sputtering. We then used photolithography to pattern the wafer with a positive photoresist, AZ3330.
  Next, we used resistive thermal evaporation to deposit 4 nm of iron onto the wafer. After this, a
  protective coating of photoresist was applied. The wafer was then scored with a diamond scribe to etch
  lines, enabling the wafer to be snapped into 3-cm by 3-cm squares." NMP sonication 15 min. Printed
  p. 7: heated to 750 C in H2; "338 sccm for ethylene and 311 sccm for hydrogen" for 15 min; cool to
  200 C.
- **Davis, C. (2025).** "Computer controlled carbon nanotube growth furnace." BYU capstone, advisor R.
  Vanfleet, Jun 2025. <https://physics.byu.edu/docs/thesis/1769>. **Full text.** Printed p. 1: "At BYU
  the CNT growth process used is inconsistent, giving different growth lengths for each student and even
  for different samples for the same student." Four MFCs (Ar, H2, C2H4, one as meter) on RS-485, a
  Eurotherm controller, LabVIEW recipes and logs; the program "enforces safety protocols by preventing the
  simultaneous flow of air and hydrogen gas". Printed p. 8 to 11: the user inserts "a Carbon
  Nanotube(CNT) sample"; air clean after each run; first test "on three samples", 5 min growth at 750 C.
- **Kemper, B. (2026).** "Characterizing miniaturized CNT collimators for a wearable spectrometer." BYU
  senior thesis, advisor R. Davis, Jul 2026. <https://physics.byu.edu/docs/thesis/1845>. **Full text.**
  Printed p. 3: "Silicon and fused silica wafers were sputtered with 50nm of Al203 at UHV sputtering. A
  AZ3330 photoresist layered out a hexagonal pattern ... Four nm of iron was then deposited by a custom
  built thermal evaporator. For protection additional layer of AZ3330 photo resist was then spun on."
  Lift-off "in NMP (N-Methyl-2-pyrrolidone), and agitated in a sonicator for 15 minutes". Printed p. 4:
  H2 311 sccm to 750 C, C2H4 338 sccm, Ar 300 sccm cool-down; floor-layer removal in "a Technics Planar
  Etch II".
- **Hampson, Z. (2026).** "Characterization of adhesive strength of carbon nanotubes to various
  substrates." BYU senior thesis, advisor R. Vanfleet, Aug 2026.
  <https://physics.byu.edu/docs/thesis/1849>. **Full text.** Printed p. 6: "200nm of alumina were e-beam
  deposited onto the surface of the titanium along with 4nm of iron nanoparticles. The same is true of
  the silicon samples, except the alumina was deposited by reactive sputtering." Printed p. 5: 316L
  chips "a few centimeters on each side", oxidized in air in the furnace 2 or 4 min, no deposited
  catalyst.
- **Bowden, L. C., Evans, J. G. W., Miller, K. M., Bowden, A. E., Jensen, B. D., et al. (2023).**
  "Carbon-infiltrated carbon nanotubes inhibit the development of Staphylococcus aureus biofilms." Sci.
  Rep. 13, 19398. doi:10.1038/s41598-023-46748-y (the DOI is 46748-y, not 46560). **Full text** (OA).
  p. 8: "0.5 mm sheet stock of medical grade Ti6Al4V was cut into 9 mm squares." "A 200 nm Al2O3 thin
  film was deposited on the surface of each square using electron-beam deposition, which was followed by
  the deposition of 6 nm of iron using a thermal evaporator." 750 C with H2 331 sccm, C2H4 338 sccm,
  1 min growth; infiltration at 900 C.
- **Bowden, L. C., Sithole, S. T., Bowden, A. E., Jensen, B. D., Berges, B. K. (2025).** "Carbon-infiltrated
  carbon nanotube topography reduces the growth of Staphylococcus aureus biofilms." Nanomaterials 15(7),
  510. doi:10.3390/nano15070510 (PMC11990413). **Full text** (Europe PMC XML). Sec. 2.1: Ti6Al4V 9 mm
  squares; "200 nm of Al2O3 ... using electron-beam deposition"; "a 6 nm thin film of iron ... using a
  thermal evaporator"; 10 nm ALD Al2O3 overcoat in an "ALD150LX, Lesker".
- **Morco, S. R., Jensen, B. D., Bowden, A. E. (2022).** "Curvature-induced defects on
  carbon-infiltrated carbon nanotube forests." RSC Adv. 12(4), 2115-2122. doi:10.1039/D1RA07243A (PMC8979125).
  **Full text** (Europe PMC XML). Methods: quartz tubes cut lengthwise; "a layer of Al2O3 as the
  diffusion barrier (30-40 nm thick, applied through electron beam evaporation) followed by a layer of Fe
  as the CNT catalyst (4 nm thick, applied through thermal evaporation). These evaporation processes
  produce an even coating on flat substrates, but there are shielding effects that the concave
  substrates would be subject to." 1 in. tube; H2 235.5, C2H4 249.3, Ar 220.6 sccm; 750 C.
- **Noyce, S. G., Vanfleet, R. R., Craighead, H. G., Davis, R. C. (2019).** "High surface-area carbon
  microcantilevers." Nanoscale Adv. 1(3), 1148-1154. doi:10.1039/C8NA00101D (PMC9418787). **Full text** (Europe
  PMC XML). Experimental: "30 nm of alumina was deposited onto a silicon wafer by electron beam
  evaporation, then a 4 nm thick micropatterned iron film was applied by contact photolithography,
  thermal evaporation, and liftoff." 1 in. furnace, 230 sccm H2, then +230 sccm C2H4 at 750 C.
- **Tanner, J. D., Jensen, B. D. (2013).** "Power-free bistable threshold accelerometer made from a
  carbon nanotube framework." Mech. Sci. 4, 397-405. doi:10.5194/ms-4-397-2013. **Full text** (OA).
  p. 400 Fig. 4: "Alumina is deposited (30 nm) via PECVD" (the only BYU source found that says PECVD);
  "Iron is deposited by thermal evaporation to a thickness of 4 nm." p. 399 to 400: H2 232 sccm during
  ramp "to reduce the iron oxide that forms between photolithography and growth steps".
- **Hanna, B. H., Fazio, W. C., Tanner, J. D., Lund, J. M., Wood, T. S., Davis, R. C., Vanfleet, R. R., Jensen, B. D. (2014).** "Mechanical property
  measurement of carbon infiltrated carbon nanotube structures for compliant micromechanisms."
  J. Microelectromech. Syst. 23(6), 1330-1339. doi:10.1109/JMEMS.2014.2312847. **Abstract-only.** No
  catalyst details in the abstract.
- **Not read (blocked by the ScholarsArchive challenge):** Sypherd, S. D. (2019) MS thesis, "Effects of
  infiltration temperature, time, and gas flow rate on material properties of carbon infiltration carbon
  nanotubes", <https://scholarsarchive.byu.edu/etd/7733> (the brief's guess etd/7716 is wrong); Snow,
  D. O. (2020), <https://scholarsarchive.byu.edu/etd/9216>; Fazio, W. C. (2012) MS thesis; Lund, J. M.
  (2019) "Advanced techniques for carbon nanotube templated microfabrication"; Moulton, K. (2010) MS
  thesis; Jensen, D. S. (2012) and Kanyal, S. S. (2014) PhD dissertations (TLC plates); Stevens et al.
  (2018) Appl. Phys. Lett. 112, 211602, doi:10.1063/1.5034471 (CI-CNT on Si and 316L; AIP page also
  challenged); Westover et al. (2022) Opt. Express 30, 22679, doi:10.1364/OE.458656 (Optica captcha).
- **BYU Integrated Microfabrication Lab equipment list** (ECE cleanroom),
  <https://www.cleanroom.byu.edu/equipment_list>, read from
  <http://web.archive.org/web/20251211083221/https://www.cleanroom.byu.edu/equipment_list>.
  **Page-read.** Lists "Denton E-beam Evaporator: High temperature deposition of most metals."; "Denton
  Sputtering Machine: Sputtered deposition of various materials including Tungsten, Silicon Nitride,
  Silicon Dioxide, and Chrome."; "Thermal Evaporator: Multi-boat metal deposition of gold and
  aluminum."; "MA150 Karl Suss Aligner"; Headway, Laurell and Solitec spinners; ellipsometer,
  profilometer, Filmetrics F20. No Al2O3 sputter target or Fe source is listed, which fits the theses:
  Fe goes in the group's own thermal evaporator ("JIM", cryopumped), and the "UHV" or "reactive"
  Al2O3 sputter tool is not named anywhere read.


## Q2. Catalyst thickness gradients and libraries without lithography

### Summary (agent's reading; details and quotes below)

| Method | Source | How the gradient is made | Range and length | Substrate | Thickness calibration | What it showed |
|---|---|---|---|---|---|---|
| Combinatorial masked deposition (CMD), hole mask | Noda et al. 2004 (method); Noda et al. 2005 (Co) | Sputter through holes in a Si mask held 1 to 2 mm above the substrate; gas-phase collisions randomize the flight direction, so each hole gives a radial profile whose peak flux and width are set by the hole size | Co nominal 0.001 to 1 nm over a set of patterns made in one run | SiO2/Si | Calculated from the solid angle each point sees through the hole | Submonolayer Co grows SWNTs; optimum near 0.1 nm Co |
| CMD, slit mask, orthogonal binary | Noda et al. 2006 (Mo/Co) | RF magnetron sputtering at 0.80 Pa through a 2 mm slit in a 0.5 mm metal sheet held 3.6 mm above the substrate; second metal after a 90 degree rotation (in air) | Mo 4 to 0.2 nm and Co 8 to 0.2 nm across 20 mm, falling exponentially from the slit | 20 mm square Si with 50 nm thermal oxide | Each metal grown 1 h, profile measured with a stylus profilometer (Alpha-Step 500), scaled by time | Mo/Co library mapped by Raman; vertically aligned SWNT regions found in one run (alcohol CVD) |
| CMD Fe on Al2O3 or air-oxidized Al, for forests | Noda et al. 2007; Hasegawa et al. 2008; Kakehi et al. 2008 (Co); Noda et al. 2010; Hasegawa and Noda 2010 | Same CMD method | Fe 0.2 to 3 nm per library | Si with 50 nm oxide, quartz | Nominal (from the deposition-rate profiles) | Forest height vs Fe thickness in one CVD run: forests from 0.4 nm Fe, peak 1.2 mm at 0.5 nm; Fe of 0.6 nm or less grew thick forests only on air-oxidized Al |
| Pulsed laser deposition (PLD), orthogonal gradients | Christen, Puretzky et al. 2004 and 2005 (ORNL) | Substrate translated behind a fixed slit, synchronized with the laser pulses; overlapping orthogonal Mo, Fe and Al gradients | not given in the abstracts | "conventional sample sizes" | not given in the abstracts | Fe/Mo atomic ratio 16:1 best; forests grew faster than 1 mm/h (acetylene) |
| Orthogonal Fe and C gradients on a micropillar chip | Rao et al. 2020 (AFRL ARES, with Hart) | Fe gradient (0 to 1 nm) in a South Bay Technology system, rotate 90 degrees, C gradient (0 to 1.4 nm) in a Gatan coater | Fe 0 to 1 nm, C 0 to 1.4 nm across the chip | ARES Si micropillar chip | Electron probe microanalysis (Cameca SX-100), mapped to pillars | Over 750 growths on one double-gradient chip; growth rate and yield peak at 0.7 to 0.8 nm Fe |
| Shutter stepping and shadow masks in an evaporator | Hutchison 2008 (BYU, Davis group) | Fe: shutter opened in steps so samples in the same run get different thicknesses; alumina: 1 cm2 regions shadow-masked over many evaporations | Al2O3 0.8 to 71 nm on one wafer; Fe in steps | Si wafer and pieces | Crystal monitor (BYU's AFM check: Black 2009, slope 1.01 over 0 to 3 nm, in Q1) | Alumina of 20 nm or more makes little difference; under 4 nm no aligned growth; Fe 3 to 5 nm most uniform |
| Particles instead of films | Chen et al. 2014 (AIST, arc plasma deposition); Polsen et al. 2013 (Hart, convective assembly) | Arc plasma: particle size set by arc voltage, areal density by pulse count; convective assembly: blade-pinned meniscus, substrate speed | SWCNT forest diameter 1.3 to 3.0 nm (APD) | 1 x 1 cm Si (APD) | AFM of particles | Size and density set independently, which a dewetted film cannot do |

Slope of the Noda 2006 slit gradients (agent's arithmetic from the stated end points; the paper gives
only the end points and "decreased exponentially"): Mo falls by a factor of 20 and Co by 40 over 20 mm,
so the 1/e lengths are about 6.7 mm (Mo) and 5.4 mm (Co). The local slope is then about 0.03 to 0.04 nm
per mm at the 0.2 nm end and about 0.6 (Mo) to 1.5 (Co) nm per mm at the thick end. Because the
profile is exponential, the relative change across a measurement spot of width w is w divided by the 1/e
length everywhere on the coupon: 15 to 30 percent for a 1 to 2 mm spot (Mo), 18 to 37 percent (Co). A
growth or Raman measurement on such a gradient needs a spot well under 1 mm, or a shallower gradient
(for example a larger mask height).

Which method fits this project (agent's reading, to check with Rob):

1. **Slit-mask CMD sputtering** (Noda) needs only a slotted plate and a spacer in a sputter tool and
   gives a smooth one-axis gradient across a 20 mm coupon, calibrated once by a thick-film profile. It
   relies on gas-phase scattering: Noda's condition (i) is "mask-source distance >> mean free path", which
   holds in sputtering at about 1 Pa (mean free path of the order of 10 mm) but not in high-vacuum
   evaporation, where the mean free path is tens of meters and a mask casts a sharp shadow (agent's
   estimate from kinetic theory, not from the paper). Fe is magnetic and needs a magnetron made for it (Lesker, Q3c).
2. **Shutter stepping (or a slow-moving shutter) in BYU's existing Fe thermal evaporator**, as Hutchison
   (2008) did, gives discrete steps (or, with constant shutter speed, a linear wedge: the agent's
   inference, not tested in any source read) with no new tool. Calibration is the crystal monitor plus an
   AFM step on a witness piece, which BYU has done before (Black 2009).
3. **Orthogonal gradients with a 2D thickness map** (ORNL PLD; ARES with EPMA) are the most informative
   (Fe against a second variable on one chip) but need a mapping method. EPMA or XRF mapping would replace
   the "nominal" thickness that CMD papers report.

### Sources

- **Noda, S., Kajikawa, Y., Komiyama, H. (2004).** "Combinatorial masked deposition: simple method to
  control deposition flux and its spatial distribution." Appl. Surf. Sci. 225(1-4), 372-379.
  doi:10.1016/j.apsusc.2003.10.027. **Full text** (author manuscript,
  <https://repository.dl.itc.u-tokyo.ac.jp/record/589/files/2004ASS_noda.pdf>; manuscript page numbers).
  - p. 5: "by setting a mask with holes of different sizes just above a substrate, both the maximum
    deposition flux and the spatial distribution for each hole can be systematically controlled. We call
    this simple method, combinatorial masked deposition, or CMD."
  - p. 6: "The CMD method can be effective when the following three conditions are satisfied: (i)
    mask-source distance >> mean free path of the deposition species, (ii) mask-substrate distance <<
    mean free path of the deposition species, and (iii) sticking probability ~ 1."
  - p. 7: "If the above-mentioned three conditions are satisfied, the CMD method can also be applied to
    deposition methods other than sputter-deposition." Masks: "Patterns for a hole array were made on
    (100) Si wafers by photolithography and then the wafers were wet-etched by hydrazine." (The mask is
    made once by lithography; the catalyst substrate never sees resist.) Example geometry (Fig. 4): hole
    h = 1.0 and 0.050 mm, mask thickness t = 0.32 mm, gap g = 1.0 mm; peak relative flux 0.13 and 0.00040.
- **Noda, S., Tsuji, Y., Murakami, Y., Maruyama, S. (2005).** "Combinatorial method to prepare metal
  nanoparticles that catalyze the growth of single-walled carbon nanotubes." Appl. Phys. Lett. 86,
  173106. doi:10.1063/1.1920417. **Full text** (author manuscript,
  <https://www.photon.t.u-tokyo.ac.jp/~maruyama/papers/04/NodaAPL.pdf>).
  - Manuscript p. 2: "Co was sputter-deposited through holes in a mask set 2 mm above the substrate";
    each pattern's radial profile was "estimated as shown in Fig. 1 according to our previous work"
    (that is, calculated, not measured); "A wide range of nominal Co thickness (tCo) between 0.001 and 1
    nm could thus be examined"; "the optimum tCo was around 0.1 nm" (alcohol CVD, SWNTs).
- **Noda, S., Sugime, H., Osawa, T., Tsuji, Y., Chiashi, S., Murakami, Y., Maruyama, S. (2006).** "A
  simple combinatorial method to discover Co-Mo binary catalysts that grow vertically aligned
  single-walled carbon nanotubes." Carbon 44(8), 1414-1419. doi:10.1016/j.carbon.2005.11.026. **Full
  text** (author manuscript, <https://www.photon.t.u-tokyo.ac.jp/~maruyama/papers/05/NodaCoMo.pdf>).
  - Manuscript p. 3: "The substrate was a 20-mm-square Si wafer that had a 50-nm-thick thermal oxide
    layer"; "The mask was a 0.5-mm-thick metal sheet with a 2-mm-wide slit and placed 3.6 mm above the
    substrate."
  - Manuscript p. 4: deposition at 0.80 Pa by r.f. magnetron sputtering "with 4 inch targets. In this
    layout, gas-phase collisions of deposition species during their flight from the slit to the wafer
    are not negligible, and thus the calculation of solid angle [12] is no longer effective"; "the
    deposition rate profiles of Mo and Co (Fig. 1b) were derived by growing each metal film for 1 h and
    measuring the thickness profile by using a surface profiler (KLA Tencor, Alpha-Step 500). The
    deposition rates decreased exponentially with increasing distances from the slit. Then, the catalyst
    library with nominal thickness profiles of Mo (0.2- 4 nm) and Co (0.2- 8 nm) was prepared by
    depositing Mo for 18 s, rotating the substrate by 90 ° under air, and depositing Co for 150 s."
  - Manuscript p. 5: "The library had a physical dimension of 20 mm square, and it had orthogonal
    thickness profiles." By XPS, "about 30-40 % of Mo and 70-80 % of Co proved to be in the oxidized
    state", which they attribute to air exposure during preparation and transfer. Growth was alcohol CVD
    ("pure ethanol vapor at 2.7 kPa for 10 min"), not ethylene.
- **Noda, S., Hasegawa, K., Sugime, H., Kakehi, K., Zhang, Z., Maruyama, S., Yamaguchi, Y. (2007).**
  "Millimeter-thick single-walled carbon nanotube forests: hidden role of catalyst support." Jpn. J.
  Appl. Phys. 46(5L), L399. doi:10.1143/JJAP.46.L399. **Full text** (arXiv:0704.0915v1, PDF pages).
  - PDF p. 2: "Fe/ SiO2, Fe/Al2Ox, and Fe/Al2O3 catalysts were prepared by sputter deposition on them. An
    Al2Ox layer was formed by depositing 15-nm-thick Al on the substrates, and then exposing the layer to
    air. A 20-nm-thick Al2O3 layer was formed by sputtering an Al2O3 target." "gradient-thickness
    profiles were formed for Fe by using the combinatorial method previously described." Hot-wall tube
    "22-mm inner diameter and 300-mm length", typically 1093 K; standard growth 8.0 kPa C2H4, 27 kPa H2,
    0.010 kPa H2O, 67 kPa Ar.
  - PDF p. 3: "Nanotubes formed forests that were about 2.5 mm thick" (30 min).
  - PDF p. 4: "When Fe was thinner (≤ 0.6 nm), however, nanotube forests grew thick only by using the
    Fe/ Al2Ox catalyst"; MWNTs became the main product at thicker Fe; "the catalyst Fe layer needs to be
    thin (< 1 nm for the CVD condition studied here) to grow SWNTs. An Al2Ox catalyst support was more
    suitable than Al2O3 to grow SWNTs".
  - PDF p. 8 (Fig. 2 caption): libraries "had a nominal Fe thickness profile ranging from 0.2 nm (at
    left on each sample) to 3 nm (right)".
- **Hasegawa, K., Noda, S., Sugime, H., Kakehi, K., Maruyama, S., Yamaguchi, Y. (2008).** "Growth window
  and possible mechanism of millimeter-thick single-walled carbon nanotube forests." J. Nanosci.
  Nanotechnol. 8(11), 6123-6128. doi:10.1166/jnn.2008.SW17. **Full text** (arXiv:0704.1903, PDF pages).
  - PDF p. 1: "Catalysts were prepared on SiO2 substrates by sputter-deposition. An Al2O3 layer was
    formed by depositing 15-nm-thick Al on a substrate and then exposing the layer to ambient air."
  - PDF p. 2: "gradient-thickness profiles of Fe were formed by using combinatorial masked deposition
    (CMD)"; "Millimeter-thick vertically aligned CNTs (VA-CNTs) were grown at regions where the Fe
    thickness was 0.4 nm or more. The maximum thickness of VA-CNTs was 1.2 mm at a Fe thickness of 0.5
    nm."
  - PDF p. 3: oxidizing the Al at 973 K in air gave the same growth, "indicating that the surface of the
    Al layer was oxidized by just being exposed to air, and that the layer acted as an Al2O3 support."
    Fig. 1 and 3 photographs carry 2 mm scale bars with 0.5, 0.8 and 1.0 nm Fe marks.
- **Kakehi, K., Noda, S., Maruyama, S., Yamaguchi, Y. (2008).** "Growth valley dividing single- and
  multi-walled carbon nanotubes: combinatorial study of nominal thickness of Co catalyst." Jpn. J. Appl.
  Phys. 47(4R), 1961. doi:10.1143/JJAP.47.1961. **Abstract-only** (IOP page challenged). "A gradient
  thickness profile of Co was prepared using a combinatorial method"; "SWNTs grown at a Co thickness of
  about 0.1 nm, and MWNTs grown at a Co thickness of about 1.5 nm"; neither grew well at about 0.4 nm.
- **Noda, S., Sugime, H., Hasegawa, K., Kakehi, K., Shiratori, Y. (2010).** "A simple combinatorial
  method aiding research on single-walled carbon nanotube growth on substrates." Jpn. J. Appl. Phys.
  49(2S), 02BA02. doi:10.1143/JJAP.49.02BA02. **Abstract-only** (OA PDF on IOP, challenged). CMD forms
  catalysts "by annealing gradient catalyst layers formed by sputtering through a mask. CMD enables
  preparation of hundreds of catalysts on a wafer, growth of single-walled CNTs (SWCNTs), and evaluation
  of SWCNT diameter distributions by automated Raman mapping in a single day."
- **Hasegawa, K., Noda, S. (2010).** "Real-time monitoring of millimeter-tall vertically aligned
  single-walled carbon nanotube growth on combinatorial catalyst library." Jpn. J. Appl. Phys. 49(8R),
  085104. doi:10.1143/JJAP.49.085104. **Abstract-only.** "By using combinatorial catalyst libraries,
  VA-SWCNT growth curves under various catalyst conditions were obtained in a single chemical vapor
  deposition (CVD) run." (A gradient coupon plus an in-situ height camera gives many growth curves per
  run, which is directly relevant to this instrument.)
- **Christen, H. M., Puretzky, A. A., Cui, H., Belay, K., Fleming, P. H., Geohegan, D. B., Lowndes, D. H.
  (2004).** "Rapid growth of long, vertically aligned carbon nanotubes through efficient catalyst
  optimization using metal film gradients." Nano Lett. 4(10), 1939-1942. doi:10.1021/nl048856f.
  **Abstract-only.** "Pulsed laser deposited, orthogonally overlapping metal film gradients are
  introduced as a versatile method to optimize desired nanomaterial characteristics simultaneously as a
  function of catalyst composition and film thickness"; Mo/Fe/Al multilayers on Si, acetylene CVD; "An
  Fe/Mo atomic ratio of 16:1 was discovered to be optimal for the rapid growth of nanotubes to long
  lengths, at rates exceeding 1 mm/hr."
- **Christen, H. M., Ohkubo, I., Rouleau, C. M., Jellison, G. E., Puretzky, A. A., Geohegan, D. B.,
  Lowndes, D. H. (2005).** "A laser-deposition approach to compositional-spread discovery of materials
  on conventional sample sizes." Meas. Sci. Technol. 16(1), 21-31. doi:10.1088/0957-0233/16/1/004.
  **Abstract-only** (OSTI record 1003487 description): "synchronization between laser firing and
  substrate translation (behind a fixed slit aperture) yields the desired variations of composition and
  thickness"; applied to CNT forest catalysts among other examples.
- **Rao, R., Carpena-Núñez, J., Dee, N. T., Zakharov, D. N., Boscoboinik, J. A., Stach, E. A., Hart, A.
  J., Maruyama, B. (2020).** "Maximization of carbon nanotube yield by solid carbon-assisted dewetting of
  iron catalyst films." Carbon 165, 251-258. doi:10.1016/j.carbon.2020.04.064. **Full text** (accepted
  manuscript, <https://www.osti.gov/servlets/purl/1649992>, PDF pages).
  - PDF p. 7: "The growth substrate consisted of 5x5 arrays of silicon micropillars (10 µm tall and 10 µm
    in diameter) spaced 50 µm apart on a thermally insulating SiO2 sublayer."; "we deposited thickness
    gradients of Fe catalyst and C, which were deposited sequentially and orthogonal to each other, where
    Fe deposition (0 – 1 nm) proceeded first (South Bay Technology Inc.), followed by rotation of the
    substrate by 90º and transfer to the C coater (Gatan) and C deposition (0 – 1.4 nm). The thickness
    profiles of the deposited Fe and C films were measured by Electron Probe Microanalysis (Cameca
    SX-100) and mapped with respect to the corresponding micropillars on the ARES substrate"; 20 Torr
    (13.5 Torr C2H4, 6.5 Torr H2), about 750 ± 15 C; "Over 750 growth experiments were performed within
    the C and Fe thickness gradient." (The Fe deposition technique is not named in this passage.)
  - PDF p. 8: for the XPS samples, "the Fe films were exposed to ambient conditions prior to carbon
    deposition and as such had become oxidized".
  - PDF p. 11: earlier gradient studies (Co, Ni, Fe, CoMo) "have shown that, when growth is performed on
    a thickness gradient, a peak in the SWCNT yield is typically observed for catalyst thicknesses
    between 0.5-0.8 nm."
  - PDF p. 30 (Fig. S3 caption): "Both growth rate and yield are maximum between 0.7-0.8 nm Fe."
- **Hutchison, D. N. (2008)**, BYU senior thesis: shutter-stepped Fe and shadow-masked alumina library.
  See Q1 (printed p. 8 to 10).
- **Chen, G., Seki, Y., Kimura, H., Sakurai, S., Yumura, M., Hata, K., Futaba, D. N. (2014).** "Diameter
  control of single-walled carbon nanotube forests from 1.3-3.0 nm by arc plasma deposition." Sci. Rep.
  4, 3804. doi:10.1038/srep03804. **Full text** (OA, article pages).
  - p. 2: with arc plasma deposition (APD) "the size of nanoparticles can be easily controlled by
    adjusting the arcing voltage" and "the number (i.e. density) of nanoparticles of a given size can be
    easily controlled by adjusting the pulse number".
  - p. 6 (Methods): "Catalyst nanoparticles were deposited by APD in a high vacuum chamber (~4 x 10^-4
    Pa) onto silicon substrates with a 40 nm thick sputtered Al2O3 buffer layer"; pulses 100 to 170 at a
    fixed 720 µF capacitance; growth in a 1 in. tube furnace, "the 1 x 1 cm silicon substrate was
    inserted into a preheated CVD system (750 °C)", 1 min reduction then 6 min growth.
- **Chen, G., Davis, R. C., Kimura, H., Sakurai, S., Yumura, M., Futaba, D. N., Hata, K. (2015).** "The
  relationship between the growth rate and the lifetime in carbon nanotube synthesis." Nanoscale 7(19),
  8873-8878. doi:10.1039/C5NR01125F. And **Chen, G., Davis, R. C., Futaba, D. N., Sakurai, S., Kobashi,
  K., Yumura, M., Hata, K. (2016).** "A sweet spot for highly efficient growth of vertically aligned
  single-walled carbon nanotube forests enabling their unique structures and properties." Nanoscale
  8(1), 162-171. doi:10.1039/C5NR05537G. **Abstract-only** (RSC challenged). Robert C. Davis (BYU) is
  the second author on both AIST papers. 2015: growth kinetics "for ∼330 CNT forests" against feedstock,
  carbon concentration and temperature. 2016: "∼340 CNT forests spanning diameters from 1.3 to 8.0 nm
  and average spacing from 5 to 80 nm". How the catalyst was varied (films, APD or gradients) could not
  be confirmed from the abstracts; Rob will know.
- **Chiang, W.-H., Futaba, D. N., Yumura, M., Hata, K. (2011).** "Growth control of single-walled,
  double-walled, and triple-walled carbon nanotube forests by a priori electrical resistance measurement
  of catalyst films." Carbon 49(13), 4368-4375. doi:10.1016/j.carbon.2011.06.015. **Metadata only** (no
  abstract in OpenAlex or Semantic Scholar; ScienceDirect blocked). Per the title, AIST controlled the wall
  number by measuring each catalyst film's electrical resistance before growth, the same idea as the UT
  Dallas patent in Q3(d).
- **Polsen, E. S., Bedewy, M., Hart, A. J. (2013).** "Decoupled control of carbon nanotube forest
  density and diameter by continuous-feed convective assembly of catalyst particles." Small 9(15),
  2564-2575. doi:10.1002/smll.201202878. **Abstract-only.** Iron oxide particles from solution, "by
  pinning the meniscus between a blade edge and the substrate. The substrate is translated at constant
  velocity under the blade"; "a priori control of CNT diameter and packing density is demonstrated."
  No vacuum; a speed ramp would give a density gradient (agent's inference).
- **Gwac, Moon, Kim, Hyeon, Kim (2026).** "Combinatorial Fe-thickness screening for optimized synthesis
  of spinnable carbon nanotube forests." Mater. Today Chem. 58, 104124. doi:10.1016/j.mtchem.2026.104124.
  **Metadata only** (no abstract available; ScienceDirect blocked). Recent and on point; worth getting
  through the lab Pi or BYU access.
- **Not found:** no Fe thickness-gradient paper by the Hart group itself (Rao 2020, with Hart as
  co-author, is the closest); no gradient paper by Amama (his support study is in Q3b). "Wang 2005
  thickness gradient" could not be identified: Crossref and Semantic Scholar searches for 2004 to 2006
  gave Hofmann et al. 2005 (J. Appl. Phys. 98, 034308, doi:10.1063/1.1989432, catalyst film thickness in
  PECVD, uniform films) and Y. Y. Wang's 2005 NCSU dissertation (Nemanich group; Fe 0.3 to 0.5 nm gave
  single- and double-walled tubes, from a search snippet; the NCSU repository returned a bot check and
  was not retried). Neither confirmed as a gradient method.

## Q3. Thermal vs e-beam vs sputter for about 1 nm Fe and 10 nm Al2O3

### Short answers (agent's reading of the sources below)

- **(a) Can Al2O3 be thermally evaporated?** The vendor tables list tungsten boats and baskets for
  Al2O3, but it needs about 1,550 C for 10^-4 Torr vapor pressure, and both tables single out e-beam
  ("Sapphire excellent in E-beam; forms smooth, hard films"). No CNT forest paper read used resistively
  evaporated Al2O3 as the support. The supports in the forest literature are e-beam, sputtered (RF from
  an Al2O3 target, or reactive from Al), ALD, or an Al metal film oxidized in air. The last one is the
  route a thermal evaporator can do (Al is a standard thermal source, though it "Alloys W/Mo/Ta"), and
  Noda's group found air-oxidized Al (their "Al2Ox") better than sputtered Al2O3 for Fe of 0.6 nm or
  less.
- **(b) Does the Al2O3 method change growth?** Yes, strongly, but the ranking depends on the study, so
  it is the film (porosity, roughness, stoichiometry, carbon content) that matters, not the method's
  name. Amama et al. (2010, water-assisted SWNT carpets) ranked sputtered best and e-beam next, with ALD
  and sapphire worse. Li et al. (2019, low-pressure C2H2, 1 nm e-beam Fe) found the thickest forests on
  e-beam Al2O3 and "almost no VACNTs" on sputtered Al2O3, which was the smoothest (0.68 nm RMS). BYU
  has grown forests on both e-beam and sputtered alumina (Roberts 2020 called both suitable), and
  Dodson (2019) found carbon incorporated in BYU's e-beam alumina.
- **(c) Fe by thermal evaporation vs e-beam:** both work and both are common. Fe "Attacks W" (Lesker,
  R.D. Mathis), so thermal Fe should come from an alumina-coated W basket or an Al2O3 crucible, which
  is what BYU uses (Boyer 2016, Q1). E-beam Fe is rated "Excellent". Sputtering Fe needs a magnetron
  built for magnetic targets. In the papers read: e-beam Fe (Li 2019; Najaf Tomaraei 2025; Meshot 2020;
  Co by e-beam on ARES in Nikolaev 2016), sputtered Fe (Noda; Li et al. 2016 at Michigan; Najaf
  Tomaraei 2025), ion-beam sputtered Co (Chang 2020), thermal Fe (BYU). No source read compared thermal
  and e-beam Fe directly for forest growth, and none measured W in thermally evaporated Fe.
- **(d) Crystal monitor at sub-nm:** resolution is not the limit. An INFICON SQM-160 resolves 0.37 Å
  (0.037 Å with the high-resolution option) per reading. Accuracy comes from the tooling factor,
  density and Z-ratio and from where the sample sits relative to the crystal. Lesker's Z-factor procedure
  deposits 1000 to 5000 Å and adjusts the monitor until it matches a profilometer reading. Direct tests
  disagree: BYU (Black 2009) found crystal monitor and AFM agreed (slope 1.013, R2 0.979) over 0 to 3 nm
  Fe on unpatterned alumina. A UT Dallas patent found the crystal monitor in its e-beam evaporator
  "not generally consistent enough due to both poor within-wafer uniformity and relatively large
  wafer-to-wafer variations": a nominal 4 to 6 nm was 5.0 to 7.8 nm by a sheet-resistance and AFM
  calibration. They then used sheet resistance as the run-to-run check. The gradient papers report
  "nominal" thicknesses from thick-film profiles (Noda) or map them by EPMA (ARES).
- **(e) Breaking vacuum between Al2O3 and Fe:** no controlled study was found. The indirect evidence
  says an air break is compatible with forest growth: BYU's own process breaks vacuum and puts the
  alumina through resist and developer before Fe; Noda forms the support by air-oxidizing Al on purpose
  and rotates libraries "under air" between metals; Fe and Co are largely oxidized after air exposure
  (Noda 2006 XPS; Rao 2020) and are reduced in H2 during the ramp (Tanner and Jensen 2013). Meshot et al.
  (2020) got reproducible wafer-scale growth with Fe/Mo/Al2O3 "during the same electron-beam
  evaporation run", but did not compare against an air break. Whether an air break or lithography adds
  run-to-run variance is open; it is a cheap proof-of-concept test (same Fe run on blanket coupons with
  and without resist exposure).

### Sources

**(a) Al2O3 by thermal evaporation**

- **Kurt J. Lesker, Material Deposition Chart.**
  <https://www.lesker.com/newweb/deposition_materials/materialdepositionchart.cfm?pgid=0>. **Page-read**
  2026-12-12 (fetched with certificate check off; public page). Row "Aluminum Oxide Al2O3": MP 2,072 C,
  density 3.97, Z-ratio 0.336, 10^-4 Torr at 1,550 C, E-beam "Excellent" (liner FABMATE or tungsten),
  thermal boat W, basket W, sputter "RF-R"; comment "Sapphire excellent in E-beam; forms smooth, hard
  films." Row "Aluminum Al": "Alloys W/Mo/Ta. Flash evap or use BN crucible."
- **R.D. Mathis Company (2025).** "Thin Film Evaporation Guide" (vendor table).
  <https://rdmathis.com/wp-content/uploads/2025/05/Thin-Film-Evaporation-2025-Complete.pdf>.
  **Page-read**, PDF p. 2: "Aluminum Oxide (a) (alumina) Al₂O₃ 2045 3.97 — — 1550 Xlnt. — — W Sapphire
  xlnt. in EB, forms smooth, hard films."
- **Noda et al. (2007)** and **Hasegawa et al. (2008)**, Q2: 15 nm sputtered Al exposed to air works as
  the Al2O3 support ("the layer acted as an Al2O3 support"), and for Fe of 0.6 nm or less it grew thick
  forests where 20 nm sputtered Al2O3 did not. Here the Al was sputtered, not evaporated.
- Searches (OpenAlex, Semantic Scholar, web; 2026-12-12) for thermally or resistively evaporated Al2O3
  as a CNT support found nothing usable; a search snippet (not opened) said e-beam Al2O3 deposited in O2
  is oxygen deficient. Not relied on.

**(b) How the Al2O3 method changes growth**

- **Amama, P. B., Pint, C. L., Kim, S. M., McJilton, L., Eyink, K. G., Stach, E. A., Hauge, R. H.,
  Maruyama, B. (2010).** "Influence of alumina type on the evolution and activity of alumina-supported
  Fe catalysts in single-walled carbon nanotube carpet growth." ACS Nano 4(2), 895-904.
  doi:10.1021/nn901700u. **Abstract-only.** Supports: sputtered, e-beam, annealed e-beam, ALD, c-cut
  sapphire. "The catalytic activity increases in the following order: sapphire/Fe < annealed e-beam/Fe
  < ALD/Fe < e-beam/Fe < sputtered/Fe"; carpet growth "is maximized by very low Ostwald ripening rates,
  mild subsurface diffusion rates, and high porosity, which is best achieved in the sputtered/Fe
  catalyst." (Water-assisted SWNT growth; BYU's Kane 2018 thesis summarizes this paper, Q1.)
- **Li, H., Yuan, G., Shan, B., Zhang, X., Ma, H., Tian, Y., Lu, H., Liu, J. (2019).** "Chemical vapor
  deposition of vertically aligned carbon nanotube arrays: critical effects of oxide buffer layers."
  Nanoscale Res. Lett. 14, 106. doi:10.1186/s11671-019-2938-6. **Full text** (OA, CC BY; article
  pages).
  - p. 2: 20 nm Al2O3 by ALD (TMA and H2O at 200 C), e-beam and sputtering; "A 1-nm-thick Fe film was
    deposited onto all of them by EB evaporation"; growth in an AIXTRON Black Magic II at 0.2 mbar,
    anneal at 550 C, C2H2/H2.
  - p. 4: "almost no VACNTs were present on sputtered Al2O3"; RMS roughness (Table 1) ALD 0.83 nm, EB
    2.53 nm, sputtered 0.68 nm; density 2.69, 2.59, 2.56; C content 0.37, 0.02, 0.14 percent; "the rough
    surface of EB Al2O3 favored a small diameter and high density of catalyst nanoparticles" (p. 7).
  - p. 6: activation energies for nucleation and initial growth "on ALD and EB Al2O3 were 39.1 and 66.5
    kJ mol−1, respectively."
- **Najaf Tomaraei, G., Abdulhafez, M., Ghosh, S., Lee, J., Bedewy, M. (2025).** "Improving geometric
  uniformity in dynamic chemical vapor deposition of carbon nanotube forests." Ind. Eng. Chem. Res.
  64(23), 11327-11339. doi:10.1021/acs.iecr.4c03787 (PMC12164265). **Full text** (NCBI PMC XML, Sec. 2.1
  and 3). Two catalysts, both 10 nm Al2O3 + 1 nm Fe on Si with 300 nm SiO2: "Catalyst1, was prepared
  using atomic layer deposition (ALD) for alumina and e-beam evaporation for iron deposition. In
  contrast, the second type, referred to as Catalyst2, was fabricated by sputtering both the alumina and
  iron layers." Both grew forests; they note their earlier finding that "densifying the alumina support
  layer via increasing the temperature in our rapid thermal pretreatment step significantly enhances the
  catalytic lifetime."
- **Noda et al. (2007)**, Q2: air-oxidized Al better than sputtered Al2O3 for thin Fe.
- **BYU:** Roberts (2020) "e-beam evaporation or sputtering" both suitable; Dodson (2019) carbon in
  e-beam Al2O3; Kane (2018) reviews Amama 2010. All in Q1.

**(c) Fe: thermal (W) vs e-beam vs sputter**

- **Kurt J. Lesker, deposition notes for iron.**
  <https://www.lesker.com/newweb/deposition_materials/deposition-materials-notes.cfm?pgid=fe1>, and the
  chart above. **Page-read** 2026-12-12. Fe: MP 1,535 C, density 7.86, Z-ratio 0.349, 10^-4 Torr at
  1,180 C; "E-Beam Excellent"; thermal "Boat: W Coil: W Basket: W Crucible: Al2O3"; sputter DC, marked
  "Magnetic material (requires special sputter source)"; "Attacks W. Films hard, smooth. Preheat gently
  to outgas."
- **R.D. Mathis guide (2025)**, PDF p. 5: "Iron Fe 1535 7.86 858 998 1180 Xlnt. Al₂O₃ BeO W W Attacks
  W. Films hard, smooth. Use gentle preheat to outgas." **Page-read.**
- **BYU practice:** Fe from an "alumina (Al2O3) coated tungsten wire basket" (Boyer 2016, Q1), in the
  group's own cryopumped thermal evaporator "JIM" (Dodson 2019, Kane 2018, Q1).
- **E-beam and sputter examples:** Li et al. 2019 (above, e-beam Fe); Najaf Tomaraei 2025 (above, e-beam
  or sputtered Fe); Meshot et al. 2020 (Q4, e-beam Fe/Mo/Al2O3 in one run); Li et al. 2016 (Q4,
  sputtered Al2O3 and Fe in a Lesker Lab18); Nikolaev et al. 2016 (Q4, 2 nm Co by e-beam on 10 nm ALD
  alumina); Chang et al. 2020 (Q4, 2 nm Co "deposited (by ion beam sputtering)" on 10 nm ALD alumina).

**(d) Crystal monitor resolution and accuracy at sub-nm thickness**

- **INFICON SQM-160 thin film deposition monitor, product page.**
  <https://www.inficon.com/en/products/thin-film-technology/sqm-160>. **Page-read** 2026-12-12.
  Thickness and rate resolution "± 0.37 Å" (standard) and "± 0.037 Å" (high-resolution option), footnoted
  "0.10 s measurement interval" and "Tooling/density = 100/1"; "High resolution option: 0.03Hz at 10
  readings/sec."; crystal 1.0 MHz minimum, 6.5 MHz maximum. No accuracy specification.
- **Lesker iron notes** (above), Z-factor section: set density and "Tooling to 100%", "Deposit
  approximately 1000 to 5000 A of material on the substrate. Use a profilometer or interferometer to
  measure the actual substrate film thickness" and adjust until the monitor agrees. (A thick-film
  calibration; its transfer to a 1 nm film assumes a constant rate ratio between crystal and substrate.)
- **Black (2009), BYU**, Q1: crystal monitor vs AFM step on unpatterned Si/alumina, "y = 1.0128x R2 =
  0.979" over 0 to 3 nm. The same thesis found AFM step heights of 5.23, 8.02 and 11.80 nm on patterned
  samples where 0.3, 0.4 and 0.5 nm of Fe had been deposited by the monitor, because the developer had
  etched the alumina next to the Fe and "No witness sample was placed in the thermal evaporator". (Those
  0.3 to 0.5 nm Fe coupons grew forests about 1 mm tall in 10 min at 770 C, printed p. 6 to 7 and 13.) Hansen (2012) also checked the monitor
  by AFM (Q1).
- **Kim, J. H., Lee, G. S., Lee, K. H., Overzet, L. J. (2013).** "Tuning of Fe catalysts for growth of
  spin-capable carbon nanotubes." US Patent 8,409,768 B2, assigned to the University of Texas System;
  filed 2010-10-12, granted 2013-04-02. <https://patents.google.com/patent/US8409768B2/en>. **Full
  text** (Google Patents page, first 100,000 characters). Fe "was varied in the range of 3˜7 nm",
  "deposited on Si substrates with an oxidized layer of thickness 400 nm by electron-beam evaporation";
  the in-chamber crystal monitor reading is "not generally consistent enough due to both poor
  within-wafer uniformity and relatively large wafer-to-wafer variations"; "all of the MWCNT forests
  grown using Fe films having an Rs between 162 and 18.7 kΩ/sq were spin-capable"; that Rs range "was 4
  ˜6 nm by quartz crystal monitor. However the thickness was 5.0 ˜7.8 nm when estimated from the fitting
  curve between Rs and the AFM thickness".
- **Kim, J.-H., Jang, H.-S., Lee, K. H., Overzet, L. J., Lee, G. S. (2010).** "Tuning of Fe catalysts for
  growth of spin-capable carbon nanotubes." Carbon 48(2), 538-547. doi:10.1016/j.carbon.2009.09.075.
  **Metadata only** (no abstract available); the journal version of the patent's work.
- **Calibration in the gradient papers:** Noda 2006, thick-film stylus profiles scaled by time
  ("nominal" thicknesses); Rao 2020, EPMA maps; Meshot 2020 used RBS to map forest areal density, not
  catalyst thickness (Q2, Q4).
- **Not checked:** Telemark or other monitor vendors' specifications.

**(e) Breaking vacuum between Al2O3 and Fe**

- No paper was found that compares the same Al2O3/Fe stack with and without an air break.
- **Hutchison (2008)** and **Black (2009)**, BYU, Q1: AZ 300 MIF developer removes about 3 nm of alumina
  where Fe will go; growth still works.
- **Tanner, J. D., Jensen, B. D. (2013)**, Q1: H2 during the ramp "to reduce the iron oxide that forms
  between photolithography and growth steps".
- **Noda et al. (2006)**, Q2: substrate rotated "under air" between Mo and Co; XPS showed 70 to 80
  percent of Co oxidized. **Hasegawa et al. (2008)**: the Al support is oxidized by air exposure on
  purpose.
- **Rao et al. (2020)**, Q2: air-exposed Fe "had become oxidized".
- **Meshot et al. (2020)**, Q4: Fe/Mo/Al2O3 "during the same electron-beam evaporation run"; five
  sequential 4 in. wafer growths with forest height CV of 7 to 12 percent across each wafer (no air-break
  comparison).

## Q4. Coupon sizes and samples per run

### Summary (agent's reading; details and quotes below)

| System | Coupon | Samples per run | Heater | Throughput stated | Source |
|---|---|---|---|---|---|
| BYU now (Davis, Vanfleet groups) | 3 cm x 3 cm cleaved squares or diced dies on Si; Ti 9 mm squares | one per run in the new computer-controlled furnace | 1 in. quartz tube, Lindberg/Blue hot-wall | not stated; air clean after each run | Q1 (Brady 2025, C. Davis 2025, Bowden 2023) |
| Robofurnace (Hart group, Michigan) | not captured (PMC page now behind a reCAPTCHA) | one at a time from a 10-sample magazine with load lock and transfer arm | Mini-Mite tube furnace with a 1 in. tube; the furnace moves for fast heating and cooling | 16 runs in 24 h | Oliver et al. 2013 |
| Michigan/MIT decoupled hot-wall | 4 x 8 mm diced pieces | one, on an 18 x 75 mm quartz boat on a magnetic transfer arm | Mini-Mite FT55035 COMA-1, 25 mm OD / 22 mm ID quartz tube | tube baked in air 30 min at 875 C between runs | Li et al. 2016 |
| AIST (Hata, Futaba) | 1 x 1 cm Si | one, inserted into a tube preheated to 750 C | 1 in. tube furnace | not stated | Chen et al. 2014; Hata et al. 2004 abstract-only |
| U. Tokyo (Noda) | 20 mm square gradient libraries | one library, hundreds of catalyst conditions | 22 mm ID x 300 mm hot-wall tube | "hundreds of catalysts on a wafer ... in a single day" | Noda 2006, 2007, 2010 |
| AFRL ARES | Si micropillar chip: 10 µm pillars in 5 x 5 arrays at 50 µm on SiO2, "thousands of pillars" | hundreds of experiments per chip, one pillar each, no substrate exchange | cold-wall chamber; 532 nm laser heats one pillar (0 to 2 W), also the Raman source | up to 100 experiments per day; about 100 in 8 h; about 5 min each | Nikolaev 2016; Chang 2020; Rao 2020 |
| Bedewy group | about 100 mm2 chips; 10 x 10 mm recess in a 2 in. Si wafer holder | not stated | custom IR multizone rapid-thermal furnace (CVD Equipment) with gas preheater | not stated | Najaf Tomaraei et al. 2025 |
| LLNL wafer scale | 4 and 6 in. wafers | one wafer per run, five runs in series | AIXTRON Black Magic cold-wall, low-pressure | not stated | Meshot et al. 2020 |
| Hart group, decoupled preheat (2009) | not in abstract | not in abstract | separate gas preheat (Tp) and substrate temperature (Ts) | not in abstract | Meshot et al. 2009, abstract-only |

What this says for the instrument (agent's reading): in tube and cold-wall reactors the norm is one
coupon of 4 x 8 mm to 20 mm square per run, and the field calls about 1 cm2 the usual chip (Meshot
2020). Many conditions per run come either from gradients on one coupon (Noda) or from heating
micro-sites one at a time (ARES). Coupon size interacts with heater uniformity: Najaf Tomaraei et al.
saw dome-shaped forests and poor edges on 10 mm chips from a temperature gradient set by the holder, and
the Michigan statistics work lists "sample position in the reactor" as a variance source. Holding
coupons in a fixed, repeatable position is a recurring fix (Robofurnace's transfer arm, Li 2016's boat).

### Sources

- **Oliver, C. R., Westrick, W., Koehler, J., Brieland-Shoultz, A., Anagnostopoulos-Politis, I.,
  Cruz-Gonzalez, T., Hart, A. J. (2013).** "Robofurnace: a semi-automated laboratory chemical vapor
  deposition system for high-throughput nanomaterial synthesis and process discovery." Rev. Sci.
  Instrum. 84, 115105. doi:10.1063/1.4826275 (PMC3838427). **Abstract read today** (Europe PMC); "The
  system has a 10-sample magazine and motorized transfer arm, which isolates the samples from the lab
  atmosphere and enables highly repeatable placement of the sample within the tube"; it "uses motion of
  the furnace to achieve rapid heating and cooling." The "16 runs in 24 h" and the Mini-Mite furnace
  with a 1 in. tube come from this repo's earlier full-text reading (`design/growth/sources.md`), not
  re-checked today: the PMC page returned a reCAPTCHA, Europe PMC's full-text service returned an error,
  and its PDF render returned 403. Coupon size was not captured.
- **Li, J., Bedewy, M., Orbaek White, A., Polsen, E. S., Tawfick, S., Hart, A. J. (2016).** "Highly
  consistent atmospheric pressure synthesis of carbon nanotube forests by mitigation of moisture
  transients." J. Phys. Chem. C 120(20), 11277-11287. doi:10.1021/acs.jpcc.6b02878. **Full text**
  (accepted manuscript, MIT DSpace <http://hdl.handle.net/1721.1/119379>, fetched through the DSpace REST
  content link because the download page showed a captcha; PDF pages).
  - PDF p. 3 (Sec. 2.1): "Supported catalyst thin films were deposited by sputtering (Lab18, Kurt Lesker)
    Al2O3 (10 nm) followed by Fe (1 nm) on thermally oxidized (100) silicon wafers. The silicon wafers
    coated with the catalyst were then cut into rectangular pieces (4 × 8 mm) using an automatic dicing
    saw". Pieces cleaned by sonication in acetone, methanol and 2-propanol.
  - PDF p. 3 to 4 (Sec. 2.2): "a horizontal tube furnace (Thermo Scientific Lindberg/Blue M Mini-Mite,
    FT55035 COMA-1), fitted with a quartz tube (25 mm OD, 22 mm ID), and a custom-built sample loading
    system"; a magnetically coupled transfer arm "fitted with a custom quartz boat (18 × 75 mm ...), which
    holds the catalyst-coated sample"; the carbon deposit on the tube "is removed between each
    experiment, by oxidation at 875 °C for 30 min in air".
  - PDF p. 7: decoupled recipe gave height CV "only 4.0% with the decoupled recipe, compared to 20% for
    reference forests" (ten and six samples). Catalyst was deposited at the University of Michigan Lurie
    Nanofabrication Facility (PDF p. 11).
- **Chen et al. (2014)**, AIST, Q2: "the 1 x 1 cm silicon substrate was inserted into a preheated CVD
  system (750 °C)", 1 in. tube furnace, 40 nm sputtered Al2O3 (p. 6, Methods).
- **Hata, K., Futaba, D. N., Mizuno, K., Namai, T., Yumura, M., Iijima, S. (2004).** "Water-assisted
  highly efficient synthesis of impurity-free single-walled carbon nanotubes." Science 306(5700),
  1362-1364. doi:10.1126/science.1104962. **Abstract-only**: forests "with heights up to 2.5
  millimeters"; coupon size, catalyst deposition and reactor are not in the abstract and were not
  checked.
- **Nikolaev, P., Hooper, D., Webber, F., Rao, R., Decker, K., Krein, M., Poleski, J., Barto, R.,
  Maruyama, B. (2016).** "Autonomy in materials research: a case study in carbon nanotube growth." npj
  Comput. Mater. 2, 16031. doi:10.1038/npjcompumats.2016.31. **Full text** (OA, nature.com; sections
  named because the article has no page numbers).
  - Results: "the use of a laser to individually heat small (10 μm) pillars of silicon pre-seeded with
    catalyst"; "cobalt as the growth catalyst (2 nm film on a 10 nm thick alumina support), which was
    deposited uniformly onto the micro-pillars. Each pillar was thermally isolated on a wafer of
    thousands of pillars, making it in effect an independent micro-reactor. This enabled hundreds of
    experiments to be conducted in series by moving from one pillar to the next"; "without the need to
    exchange substrates from the growth chamber"; earlier work reached "rates of up to 100 experiments
    per day (compared to 1 per day for conventional methods)".
  - Materials and methods: "a cold-wall CVD chamber installed on a two-axis motion stage above an
    inverted Raman microscope"; "The growth wafer consisted of 5×5 arrays of silicon pillars spaced 50 μm
    apart on a thermally insulating SiO2 sublayer, which were 10 μm tall and 10 μm in diameter"; "coated
    with a 10 nm ALD (atomic layer deposition) alumina support layer, on which a 2 nm Co catalyst film
    was deposited by electron beam evaporation"; laser power 0 to 2 W; "Upon experiment completion (300
    s typical time)"; "up to 25 experiments in autonomous mode (without human intervention)". These are
    SWCNT films and mats on pillars, not mm-tall forests.
- **Chang, J., Nikolaev, P., Carpena-Núñez, J., Rao, R., Decker, K., Islam, A. E., Kim, J., Pitt, M.
  A., Myung, J. I., Maruyama, B. (2020).** "Efficient closed-loop maximization of carbon nanotube growth
  rate using Bayesian optimization." Sci. Rep. 10, 9040. doi:10.1038/s41598-020-64397-3. **Full text**
  (OA, nature.com, Methods, "Experimental setup"): "custom sample substrates containing hundreds of
  silicon micro-pillars (fabricated by reactive ion etching)"; a 532 nm laser "(between 1–2 W output)"
  heats a pillar "up to very high temperatures (800–1000 °C)"; "a 2 nm-thick Co film as the catalyst,
  deposited (by ion beam sputtering) on to a barrier layer of 10 nm alumina (deposited by atomic layer
  deposition)"; spectra "every \~5 seconds for a duration of \~5 minutes"; abstract: about 100
  experiments in "\~8 experimental hours".
- **Rao et al. (2020)**, Q2: the ARES gradient chip, over 750 growths on one chip.
- **Waelder, R., Park, C., Sloan, A. W. N., Carpena-Núñez, J., Yoho, J., Gorsse, S., Rao, R., Maruyama,
  B. (2024).** "Improved understanding of carbon nanotube growth via autonomous jump regression
  targeting of catalyst activity." Carbon 228, 119356. doi:10.1016/j.carbon.2024.119356. **Metadata
  only** (no abstract in OpenAlex or Semantic Scholar; the ScienceDirect accepted-manuscript link returned
  403). Preprint record: doi:10.2139/ssrn.4700253 (not opened).
- **Waelder, R., Kim, W., Pitt, M. A., Myung, J. I., Maruyama, B. (2025).** "Multi-objective Bayesian
  optimization of carbon nanotube yield and diameter control at synthesis." APL Mach. Learn. 3(2),
  026114. doi:10.1063/5.0267704. **Abstract-only** (AIP page challenged): ARES starts "with a disordered
  film of oxidized cobalt on a defective alumina support" and controls diameter through the growth
  atmosphere rather than catalyst engineering.
- **Najaf Tomaraei et al. (2025)**, Q3(b). **Full text** (Sec. 2.1, 3.1, 3.3). "Both types were cut into
  various sizes, and the catalyst chips were subsequently loaded into the custom-designed CVD reactor
  (CVD Equipment, Central Islip, NY)"; "Holder1 ... consists of two pieces of a 3 in. Si wafer, and
  Holder2 ... comprises a 2 in. Si wafer with a 50 μm deep recessed area measuring 10 mm × 10 mm at the
  center"; "forests grown on Holder2 exhibit a dome-shaped nonuniform geometry with limited or poor
  growth at the edges"; abstract: "uniform geometry on chips of approximately 100 mm2 area"; they
  attribute the nonuniformity to "a steep temperature profile across the catalyst chip".
- **Meshot, E. R., Park, S. J., Buchsbaum, S. F., Jue, M. L., Kuykendall, T. R., Schaible, E., Aji, L. B.
  B., Kucheyev, S. O., Wu, K. J. J., Fornasiero, F. (2020; online 2019).** "High-yield growth kinetics and spatial
  mapping of single-walled carbon nanotube forests at wafer scale." Carbon 159, 236-246.
  doi:10.1016/j.carbon.2019.12.023. **Full text** (LLNL accepted manuscript LLNL-JRNL-778865 via OSTI,
  <https://www.osti.gov/biblio/1642502>, PDF pages).
  - PDF p. 7: "These benchmark forest features have only been demonstrated on ~1 cm2 chips".
  - PDF p. 8: "we performed five growths in series on 4-in. wafers ... in an AIXTRON® Black Magic
    cold-wall, low-pressure CVD system. For these consecutive growths, we deposited thin films of
    Fe/Mo/Al2O3 (5.5/0.5/400 Å) multilayer catalysts during the same electron-beam evaporation run."
  - PDF p. 10: forest height kinetics rose from 2.4 to 3.8 µm/min over the five runs, "coefficient of
    variance, CV, across each wafer = 7-12%". RBS mapped forest areal density (PDF p. 17), not the
    catalyst.
- **Meshot, E. R., Plata, D. L., Tawfick, S., Zhang, Y., Verploegen, E. A., Hart, A. J. (2009).**
  "Engineering vertically aligned carbon nanotube growth by decoupled thermal treatment of precursor and
  catalyst." ACS Nano 3(9), 2477-2486. doi:10.1021/nn900446a. **Abstract-only**: "The growth substrate
  temperature (T(s)) primarily determines the CNT diameter, whereas independent and rapid thermal
  treatment (T(p)) of the C(2)H(4)/H(2) reactant mixture significantly changes the growth rate and
  terminal forest height"; synchrotron SAXS measured diameter "in large numbers of samples". Coupon
  size and heater details not in the abstract.
- **Polsen, E. S. (2013).** "Robust synthesis and continuous manufacturing of carbon nanotube forests and
  graphene films." University of Michigan PhD dissertation. <https://hdl.handle.net/2027.42/97837>.
  **Abstract-only**: "Statistical analysis identified factors that contribute to variation in forest
  height and density including ambient humidity, sample position in the reactor, and barometric
  pressure. Implementation of system modifications and user procedures reduced the variation in height
  and density by 50% and 54% respectively."
- **BYU**, Q1: Brady (2025) cleaves wafers into "3-cm by 3-cm squares"; Olsen (2024) dices into dies;
  C. Davis (2025) inserts one sample per run and air-cleans after each; Bowden et al. (2023) use 9 mm Ti
  squares.
- **Not read:** Hart, A. J. et al. (2007) desktop growth reactor with in-situ imaging (Small); Oliver et
  al. (2013) ACS Nano 7, 3565 statistical study (doi:10.1021/nn400507y), metadata only.

## Search log (2026-12-12, manual only)

Engines and services: OpenAlex works API (title and keyword searches, DOI lookups, `open_access`
locations), Crossref works API (`query.bibliographic`, `query.author`), Semantic Scholar graph API (one
search hit the 429 rate limit and was not retried), Europe PMC REST (search and full-text XML), NCBI
E-utilities (PMC XML), arXiv, OSTI, MIT DSpace REST, Google Patents (WebFetch), WebSearch, and direct
fetches of BYU physics theses, vendor pages and open-access articles. Main query themes: BYU CNT-M and
CI-CNT theses and papers by advisor and keyword (alumina, iron, thermal evaporation, sputter);
"combinatorial masked deposition" and Noda; catalyst thickness gradient or library for CNT forests;
Christen and Puretzky metal film gradients; ARES (Nikolaev, Rao, Chang, Waelder); alumina support type
(Amama; "oxide buffer layer"); thermally evaporated alumina; Fe evaporation sources (Lesker, R.D.
Mathis); crystal monitor resolution (INFICON); sheet resistance of Fe catalyst films (UT Dallas; AIST);
Robofurnace and Hart-group consistency work; coupon sizes in automated CNT growth. Counts per query
were not kept.

Blocked or stopped: BYU ScholarsArchive, RSC, AIP, IOP (JJAP) and some Wiley pages (Cloudflare
challenge); ScienceDirect (403, including open accepted manuscripts); PMC article pages (reCAPTCHA, new
since the repo's earlier reading); Europe PMC PDF render (403) and one full-text call (server error);
MIT DSpace download page (captcha; the REST content link worked); Optica (captcha); NCSU repository (bot
check); `www.cleanroom.byu.edu` (timeout; Wayback copy used). None was retried in a loop, and no captcha
was attempted. The lab Pi browser (blocked-site-search skill) was not used; Gwac et al. 2026, Waelder et
al. 2024, Chiang et al. 2011, Amama et al. 2010, Meshot et al. 2009 and the Robofurnace full text are
the ones worth getting that way.

## What to ask Rob

1. **Which tool and recipe make the current 50 to 70 nm Al2O3?** The 2024 to 2026 theses say "reactive
   sputtering" or "UHV sputtering" without naming the system. Dodson (2019) sputtered W in "a Kurt J.
   Lesker PVD 75 sputtering system": is that the Al2O3 tool too? Reactive from Al or RF from an Al2O3
   target, O2 flow, rate, substrate temperature? When did the group switch from e-beam (Denton) to sputtering, and did forest
   height or consistency change?
2. **Is Fe still deposited in "JIM" from an alumina-coated W basket?** Base pressure, rate, source to
   substrate distance, crystal monitor tooling factor, density and Z-ratio settings, and when the
   monitor was last checked against AFM (Black 2009's slope of 1.013 over 0 to 3 nm is the last record
   found).
3. **How large is the run-to-run Fe spread, and is it measured?** Is a witness piece or an AFM or
   sheet-resistance check made per evaporation? C. Davis (2025) says growth differs "for each student
   and even for different samples for the same student": how much of that does Rob attribute to the
   catalyst rather than the furnace?
4. **Does the lithography step still matter?** Hutchison (2008) measured about 3 nm of alumina lost in
   AZ 300 MIF, and Black (2009) found AFM step heights of 5 to 12 nm where 0.3 to 0.5 nm Fe was deposited. For
   the instrument's science questions, would blanket (unpatterned) coupons be acceptable, so Al2O3 and Fe
   could be laid down without resist (and possibly in one pump-down)?
5. **Would a thickness library on one coupon be useful, and in what form?** A stepped or moving shutter in
   JIM (as Hutchison did in 2008), a slit-mask sputter gradient (Noda), or only uniform coupons? Which Fe
   range matters most (2 to 4 nm in the Roberts DOE, 0.3 to 0.5 nm in Black 2009, 7 to 8 nm in Moulton
   2012)?
6. **What coupon size and how many per run?** Today: 3 cm squares or diced dies, one sample per run.
   What size would Rob want the instrument to take (the literature norm is about 1 cm2; Li 2016 used
   4 x 8 mm), and does the wafer type matter (n-type (100) Si, thermal oxide or not, fused silica)?
7. **Has the Lesker ALD-150LX been tried for the barrier?** DeFord (2023) used it to coat forests; ALD
   alumina is the ARES and Bedewy-group standard, and the literature disagrees on sputtered vs e-beam vs
   ALD (Amama 2010 vs Li 2019).
8. **How was the catalyst varied in the AIST forest studies Rob co-authored** (Chen et al. 2015 and
   2016, about 330 and 340 forests): films of different thickness, arc plasma deposition, or gradients?
   And how long do BYU coupons sit in air between Fe deposition and growth, and has aging mattered?
