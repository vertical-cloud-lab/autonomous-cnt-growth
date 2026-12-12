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

