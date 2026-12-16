# Sources for option C's gas ends

The sources behind each choice, with the quote that matters and where it is. The raw research notes, with
more quotes and every URL tried, are in [`sources/`](sources/): exhaust practice and codes
([`exhaust-practice.md`](sources/exhaust-practice.md), [`raw-notes.md`](sources/raw-notes.md)), exhaust parts
([`exhaust-parts.md`](sources/exhaust-parts.md)), water delivery and the hygrometer
([`water-delivery.md`](sources/water-delivery.md)) and water parts ([`water-parts.md`](sources/water-parts.md)).
They were compiled by agents on 2026-12-16; where they differ from the design files, the design files are
newer (for example, the notes still call the Dwyer 1950 a candidate for PS-1, and part IDs changed).
Publisher PDFs are linked, never committed.

## What labs put at the exhaust end, and why

| Source | What it shows | Quote |
|---|---|---|
| Oliver et al. 2013, Robofurnace, Rev. Sci. Instrum. 84, 115105, [doi:10.1063/1.4826275](https://doi.org/10.1063/1.4826275) ([open text](https://pmc.ncbi.nlm.nih.gov/articles/PMC3838427/)) | A CNT CVD instrument with a bubbler at 1 atm and a pump branch for vacuum, ISO 40 (KF40) hardware | "Robofurnace can be configured for atmospheric pressure or vacuum operation by switching the reactor exhaust between a bubbler and a vacuum system." |
| C. Davis 2025, BYU senior thesis (adviser R. Vanfleet), [physics.byu.edu/docs/thesis/1769](https://physics.byu.edu/docs/thesis/1769), PDF p11 and p15 | BYU's current CNT furnace uses liquid bubblers as flow indicators and checks them at start | "a bubbler(a beaker of liquid used to show gas flow from the furnace visually)"; "Then it has them check the bubblers as it runs each gas in order" |
| Strobl and Rajab 2023, Processes 11, 1585, [doi:10.3390/pr11061585](https://doi.org/10.3390/pr11061585) | Atmospheric VACNT growth in a FirstNano EasyTube: a large inert purge through cool-down stops air back-diffusion | "To minimize air back diffusion through the atmospheric exhaust line, a constant flow of 8 SLPM of N2 was used during the VACNT process run until the process temperature was cooled to below 200 °C." |
| University of Glasgow, Carbon Nanotube Catalysed CVD process information v2.1, [PDF p10](https://www.gla.ac.uk/media/Media_393324_smxx.pdf) | Dilution of the exhaust in a separately extracted box, flashback arrestors on the gas lines | "The exhaust end is situated in a separate chamber which has an independent extraction system providing a high flow of air extraction, designed to rapidly cool and dilute the exhaust." |
| University of Kentucky Research Safety, [tube furnace guidance and SOP](https://researchsafety.uky.edu/sites/default/files/2026-07/tube-furnace-guidance-and-sop.pdf), p3 and p7 | Tubes run near atmosphere; a bubbler at the exhaust end; a dedicated exhaust | "Furnace tubes should not be pressurized."; "It is often desirable to use a 'bubbler' in the exhaust-end of the gas stream to monitor gas flow" |
| MTI OTF-1200X-III-HP80-H2 [product page](https://mtixtl.com/products/otf-1200x-iii-h2) | MTI's hydrogen furnace burns its exhaust instead | "1/4" Dia stainless steel tube is installed for burning hydrogen gas during gas flow"; "One long lighter is included in the standard package for igniting hydrogen gas manually" |
| CVD Equipment [exhaust gas systems](https://cvdequipment.com/systems/exhaust-gas-systems/) | Commercial systems burn or scrub | "we can provide a burn box, a wet scrubber, or a pyrolizer + wet scrubber two-stage treatment system" |
| Chemglass [check-valve bubblers](https://chemglass.com/bubblers-high-capacity-check-valves-) | The float check that stops suck-back (GE07) | "Under negative pressure, the float is drawn up to seal the outlet and prevent back flow." |
| NASA NSS 1740.16 (1997, cancelled 2005), [PDF p28](https://ntrs.nasa.gov/api/citations/19970033338/downloads/19970033338.pdf) | Hydrogen vent accidents come from air entering the vent | "Backflow of air can be prevented with suitable vent stack designs, provision of makeup air (or adequate supply of inert gas as the situation demands), check valves, or molecular seals." |

No published report was found of oil sucked into a hot quartz tube or of a tube-furnace exhaust fire
([`exhaust-practice.md`](sources/exhaust-practice.md) section 1d); the suck-back hazard is documented only in
general terms.

## Limits the design is held to

| Source | Number | Quote |
|---|---|---|
| MTI OTF-1200X-S [product page](https://mtixtl.com/en-internon/products/OTF-1200X-S) | 3 psig (20.7 kPa) | Specification row "Pressure": "< 3 psig" |
| MTI OTF-1200X-VT-V-100 [product page](https://mtixtl.com/en-euea/products/otf-1200x-vt-v-100) | 200 sccm caution (RISK-376) | "The tube furnaces with quartz tube are designed for using under vacuum and low pressure <0.2 bars / 3 psi / 0.02 MPa"; "The flow rate for gasses should be limited to<200 SCCM (or 200ml/min) for reducing thermal shocks to the tube" |
| NFPA 45 (2024), [law.resource.org copy](https://law.resource.org/pub/us/cfr/ibr/inc/nfpa/nfpa.45.2024.pdf), 11.3.3.1 | heating flammable gases | "All heating of Class I liquids ..., Class II and III liquids ..., or flammable gases shall be conducted so as to minimize fire hazards." |
| LFL of hydrogen 4.0 % and ethylene 2.7 % | `params.yaml` `gas.lfl_vol_pct` | typical SDS values (design-for-x skill, section 1); check the supplier's SDS |
| Class I groups, from [`raw-notes.md`](sources/raw-notes.md) | hydrogen Group B, ethylene Group C | "Group B ... Hydrogen"; "Group C ... Ethylene" (RISK-375) |

## Parts and their data sheets

The fully specified part pages are the `link` column of [`../bom.csv`](../bom.csv) (GE01 to GE18, GW01 to GW16),
with price, basis and date. The data-sheet numbers the models use:

| Part | Number used | Where it is from |
|---|---|---|
| Lesker CV0150SVQF (CV-E1, G112) | 7 mbar relief, any orientation | [part page](https://www.lesker.com/valves/exhaust-check-valves-kf-flanged/part/cv0150svqf): "CHECK VALVE, INLINE, SS, KF40 FLANGE, FKM SEAL, SPRING ACTUATION, 7 MBAR RELIEF PRESSURE" |
| WITT 85-10 ES without NV, 143-149 (FA-1, GE05) | 0.376 kPa per slpm of air | read from the data sheet's flow chart (about 0.8 Nm3/h of air at 50 mbar); WITT's note that models without the non-return valve are "for lower working pressures with low pressure drop"; quote requested ([`../../../outreach/gas-ends/`](../../../outreach/gas-ends/)) |
| Generant VRVI series at 0.5 psig (RV-1a and RV-1b, GE10) | 3.44 slpm of N2 each at 110 % of set | the data sheet's rated flow, 7.7 SCFH; a flow curve is requested |
| Dwyer 1950-20-2F (first choice for PS-1, GE18) | 1.0 to 5.0 kPa set range | listed for Class I Division 1 Groups C and D only, so not for hydrogen (RISK-375) |
| Vaisala DMT153 (G44) | +-2 C frost point from -80 to -40 C, +-3 C from -40 to -20 C | [data sheet B212905EN-B](https://docs.vaisala.com/access/sources/ud/document?aton_code=B212905EN) p2; gases listed: "For air, nitrogen, argon, helium, oxygen, and vacuum" |
| Alicat MC-50SCCM (MFC-W, GW01) | +-(0.5 % of reading + 0.1 % of full scale) | the repo's MFC spec (growth G24 to G28) |
| TE Technology CP-031HT and TC-720 (GW08, GW09) | cold plate and controller | the part pages in the BOM |

## Water: what supergrowth and later work did

| Source | What it shows | Quote |
|---|---|---|
| Hata et al. 2004, Science 306, 1362, [doi:10.1126/science.1104962](https://doi.org/10.1126/science.1104962) | water raises catalyst activity and lifetime | abstract ([PubMed 15550668](https://pubmed.ncbi.nlm.nih.gov/15550668/)): "the activity and lifetime of the catalysts are enhanced by water" |
| Maruyama lab summary slide of Hata 2004, [U. Tokyo](https://www.photon.t.u-tokyo.ac.jp/~maruyama/NanoJapan/NanoJapan.files/slide0174.htm) (secondary) | the conditions | "Buffer: Ar (99.9999%) or He (99.9999%)", "with 40% H2", "Water:175 ppm", "Source: 100 sccm ethylene (99.999%)", "CVD Temp.: 750 C x 10 min" |
| Hata 2004's water delivery | not verified | the Science full text returned 403 to the runner; how Hata added and measured the water is open |
| Futaba et al. 2005, Phys. Rev. Lett. 95, 056104, [doi:10.1103/PhysRevLett.95.056104](https://doi.org/10.1103/PhysRevLett.95.056104), as quoted in AIST's later work | the water-to-ethylene ratio | "∼1/1000th the molecular number of the carbon feedstock (ethylene)" ([`water-delivery.md`](sources/water-delivery.md) section 1.2) |
| AIST, [Sci. Rep. 3, 3334 (2013)](https://www.nature.com/articles/srep03334), p2 | an automated CVD with water in its recipe | "water (50 to 500 ppm)" |
| Li, Bedewy, Orbaek White, Polsen, Tawfick, Hart 2016, J. Phys. Chem. C, [doi:10.1021/acs.jpcc.6b02878](https://doi.org/10.1021/acs.jpcc.6b02878) ([MIT open access](https://dspace.mit.edu/handle/1721.1/119379)) | a wet H2 tank, a certified moisture cylinder and a bubbler, measured with a Kahn Cermet II; water near 100 ppm since Hata | "∼100 ppm levels of moisture in the CVD system" |
| Oliver et al. 2013, Robofurnace (above) | water made from dilute O2 in the hot zone | "0.5% O2 in He", reacting "with H2 in the heated zone of the reactor" |
| Kamphorst et al. 2026, J. Vac. Sci. Technol. A 44, 043411 | stainless water bubblers saturate across flows and fill levels | the 1 % saturation term in `params.yaml` `water.accuracy` |
| NIST and LNE-Cnam 2022 generator ([`water-delivery.md`](sources/water-delivery.md) section 2B) | saturate-then-dilute agrees with a chilled mirror | "to within 1 %" from 50 to 5000 ppm |

BYU's own practice: the furnace in C. Davis's 2025 thesis runs argon, then hydrogen, then ethylene, with
bubblers only as flow indicators. Whether Rob's recipes add water is still a question for him
([`../README.md`](../README.md), question 6). DEC-303 proposed dilute O2 burned in a preheater, as
Robofurnace did; [`out/o2_water.md`](out/o2_water.md) shows that in option C only 7 to 50 % of that oxygen
arrives as water, which is why DEC-371 chooses a saturator.
