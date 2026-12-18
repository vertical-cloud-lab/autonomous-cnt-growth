# Exhaust-end practice for a hot-wall CNT CVD tube furnace: sources and quotes

Compiled 2026-12-16 for the exhaust-end design (KF40 cross with a pump branch and a vent branch, today
ending in a Lesker CV0150SVQF check valve). Every fact has a URL and a short verbatim quote. Page numbers
are given as "PDF p" (page in the PDF file) and, where the document prints its own page number, "printed".
Quotes from scanned PDFs (NFPA 45 copy, NASA NSS 1740.16) had obvious OCR errors corrected (for example
"tl1e" to "the"); nothing else was changed. Lines marked **[arithmetic]** or **[inference]** are mine,
not the source's.

---

## 1. What CNT CVD tube-furnace setups use at the exhaust end, and why

### 1a. Published CNT and CVD instruments

| Source | What the exhaust end is | Verbatim quote |
|---|---|---|
| Oliver et al. 2013, "Robofurnace", Rev. Sci. Instrum. 84, 115105, doi:10.1063/1.4826275; open full text at https://pmc.ncbi.nlm.nih.gov/articles/PMC3838427/ (HTML, section "Pressure control system") | Bubbler for atmospheric runs, switched to a pump branch for vacuum; ISO 40 hardware; a Lesker gate valve to the load lock | "Robofurnace can be configured for atmospheric pressure or vacuum operation by switching the reactor exhaust between a bubbler and a vacuum system." / "The butterfly valve is located between the outlet of the reactor tube and the vacuum pump." / "All vacuum connections are based on industry standardized ISO 40 vacuum compatible connections." |
| Same (section "Safety interlocks and gas detection system") | H2 sensor trips furnace and gas | "A hydrogen sensor (Neodym HydroKnowz) mounted outside the door of the load/lock activates a relay that cuts power to the furnace and stops the gas flows upstream by closing solenoids." / "the second alarm is a high level alarm (20 000 ppm) that turns off furnace power, stops all motion, and closes MFC solenoids for each gas except the purging gas." |
| Strobl & Rajab 2023, Processes 11(6), 1585, doi:10.3390/pr11061585, https://www.mdpi.com/2227-9717/11/6/1585 (FirstNano EasyTube 2000/3000, atmospheric VACNT growth from C2H4/H2; HTML, Methods) | Atmospheric exhaust line; back-diffusion of air prevented by keeping a large inert purge on through cool-down | "To minimize air back diffusion through the atmospheric exhaust line, a constant flow of 8 SLPM of N2 was used during the VACNT process run until the process temperature was cooled to below 200 °C." / "A mixture of inert and H2 was flown above 2 SLPM into the process tube until the process temperature reached 400 °C to prevent any oxygen back diffusion from the exhaust line. Thereafter only inert gas at the same flow rate was flown until the process temperature was below 200 °C, after which 0.5 SLPM of inert gas was flown through the process tube." |
| Same | Air leak at a dynamic O-ring seal | "This was due to an accidental air leak caused by a degrading O-ring that was used to seal the quartz paddle shaft to the endcap." |
| Williams-Godwin et al. (Boise State), arXiv:1807.03660, open-source automated CVD (2D materials), https://arxiv.org/pdf/1807.03660 , PDF p4 and p6 | Exhaust manifold with overpressure relief, vent valve and pump branch: the same topology as this project | "The exhaust side (Fig 1C) is divided into the following subsystems: (1) exhaust manifold, (2) overpressure relief, (3) vent valve, (4) exhaust line, (5) butterfly valve, (6) vacuum pump, and (7) snorkel manifold." / (p6) "...coupled to the intake manifold via a KF25 to 25.4 mm quick disconnect and the exhaust manifold via a 25.4 mm quick disconnect to a KF40" |
| Arjmandi, Sasanpour, Rashidian, arXiv:1207.3555 (SWCNT CVD), https://arxiv.org/pdf/1207.3555 , PDF p3 | Water bubbler plus paraffin trap at the exhaust; flashback arrestors at the cylinders | "The most important parts for this are; flash back arrestors that prevent the flash back of gases to the cylinders and prevent the spreading of explosion to them. Also a water bubbler and a paraffin trap are used at the exhaust to cool and neutralize the exhaust gases." |
| C. Davis 2025, BYU senior thesis (adviser R. Vanfleet), "Computer Controlled Carbon Nanotube Growth Furnace", https://physics.byu.edu/docs/thesis/1769 | BYU's current CNT furnace uses a liquid bubbler as the visual flow indicator | PDF p11 (printed 5): "We tried to have a flow comparable to the other gases when looking through a bubbler(a beaker of liquid used to show gas flow from the furnace visually)." / PDF p15 (printed 9): "Then it has them check the bubblers as it runs each gas in order: argon, then hydrogen gas, then ethylene. Then it requires the user to leak check while it runs hydrogen gas and ethylene using a flammable gas checker on all the joints." / PDF p19 (printed 13): "the program enforces safety protocols by preventing the simultaneous flow of air and hydrogen gas, which could otherwise lead to combustion." |
| Li, Bedewy, Orbaek White, Polsen, Tawfick, Hart 2016, J. Phys. Chem. C, doi:10.1021/acs.jpcc.6b02878 (MIT open access: https://dspace.mit.edu/entities/publication/52d3c7de-d235-4000-8f09-4fff24296c3a), PDF p4 | Main text does not describe the exhaust (its bubbler is a moisture source); it does separate air from flammables | "A three-way valve is installed between the air MFC and other MFCs, so the oxidizer (air) is never delivered together with flammable gases (H2 and C2H4)." |

### 1b. Commercial systems

| Source | Quote |
|---|---|
| CVD Equipment Corp. (FirstNano) exhaust page, https://cvdequipment.com/systems/exhaust-gas-systems/ | "Depending on the type of gases and maximum flow rate, we can provide a burn box, a wet scrubber, or a pyrolizer + wet scrubber two-stage treatment system to treat the waste gases properly before sending it to exhaust." Pyrolizer burn box: "Thermally decompose explosive and flammable exhaust gases."; features "Furnace operating temperature up to 900 °C", "Integrated airflow switch"; gases listed include "Hydrogen/Dihydrogen (H2)" and "Ethylene/Ethene (C2H4)". |
| EasyTube 101 brochure, https://www.cvdequipment.com/DOCs/Systems/firstnano/EasyTube-101-System.pdf | "Optional EasyExhaust Burn Box" |
| EasyTube 3000EXT page, https://cvdequipment.com/systems/easytube-3000ext/ | Options: "EasyExhaust™ exhaust gas conditioning system (scrubber/pyrolyzer)"; "Run/vent: stabilizes gas flows (bypassing the process tube) before flowing into the process tube." |
| MTI hydrogen tube furnace OTF-1200X-III-HP80-H2, https://mtixtl.com/products/otf-1200x-iii-h2 | Burn-off at the outlet, not a bubbler: "One 1000 ml/min floating meter is installed on the gas-outlet end for adjusting gas flow rate" / "1/4" Dia stainless steel tube is installed for burning hydrogen gas during gas flow" / "One long lighter is included in the standard package for igniting hydrogen gas manually"; detector: "once it reaches 100 ppm, it will shut off the inlet valve to the H2 automatically" |
| MTI FL50 flange set (the 50 mm flange), https://mtixtl.com/products/fl50 | "For liability considerations, MTI does not recommend or endorse the use of any toxic, flammable or corrosive gases with our flange assemblies." / O-rings: "four high-temperature silicone O-rings (300oC Max.)" / "Must put a refractory tube block in front of the flange ( see picture below ) to avoid heat radiation melt silicone O-ring." |
| MTI OTF-1200X-S50-LVT manual (UC Riverside copy), https://www.mse.ucr.edu/media/466/download , PDF p13 | "Notice: MTI never suggest you put any noxious, explosive or flammable gas into the tube. Please remember that the inside air pressure ≤ 0.05 Mpa and over pressure use is forbidden when applying quartz tube or corundum tube at high temperature> 1000C." |
| UC Riverside MSE Furnace B training notebook (2017), https://www.mse.ucr.edu/media/296/download , PDF p11 | Water scrubber on the outlet as flow indicator: "Check regulator is set to 2 psi" / "Check rotameter or bubbles emerging from the DI Water Scrubber for desired flowrate" |

### 1c. University SOPs and risk assessments (bubbler, suck-back, near-atmospheric pressure)

| Source | Quote |
|---|---|
| Univ. of Kentucky Research Safety, Tube Furnace guidance and SOP, https://researchsafety.uky.edu/sites/default/files/2026-07/tube-furnace-guidance-and-sop.pdf | p2: ordinary tubes are "designed to flow gas through them at essentially ambient pressure or a few psi above"; p3: "Furnace tubes should not be pressurized."; p7: "The laboratory should have a dedicated exhaust system to remove exhaust gases from the furnace tube." / "It is often desirable to use a 'bubbler' in the exhaust-end of the gas stream to monitor gas flow and to 'scrub' the exhaust before it leaves via the exhaust line."; p4: "appropriate check valves should be used to minimize consequences of operator error and to ensure intended gas flow direction."; p9: "Inspect exhaust-handling system for damage, leaks, proper function - verify flow!" |
| Univ. of Glasgow, Carbon Nanotube Catalysed CVD process information v2.1, https://www.gla.ac.uk/media/Media_393324_smxx.pdf , p10 | Exhaust end in a separately extracted box for dilution: "The exhaust end is situated in a separate chamber which has an independent extraction system providing a high flow of air extraction, designed to rapidly cool and dilute the exhaust." / "The hydrogen and oxygen lines are fitted with flash-back arrestors." / "The hydrogen composition is kept below the combustion limit (<4.1 %) in the process tube by operator training and by hardware." / "The mass flow controllers always fail to "shut" on loss of electrical power." / "In the unlikely event of an Argon supply failure coinciding with failure of the inlet endcap seal, air might enter the process tube. This gas mixture could explode and perhaps shatter the quartzware and process tube." (p4: "a total flow of 2000 sccm with an Ar/EtOH flow rate of 200 sccm.") |
| Univ. of Bristol School of Chemistry, Tube Furnace risk assessment 2025 (docx, no page numbers), https://www.chemistry.bristol.ac.uk/pt/diamond/localonly/TubeFurnace-risk-assessment-2025.docx | "The tube is designed so that over pressurising cannot occur, but care must be taken to ensure it does not exceed atmospheric pressures." / "Exhaust gases pumped out of the reactor must be not be exhausted into the laboratory air, but rather directed via tubing into the air extraction system, which must be verified to operate at a sufficiently high inlet flow rate to rapidly dilute and remove hazardous gases." / "The risk of explosion due to vacuum failure and consequent ingress of air into the reactor while operating (i.e. while containing hydrogen) is low in ordinary circumstances, but could be significant in case of severe failure of vacuum components." |
| Univ. of Bristol Tube Furnace SOP (June 2026), https://www.chm.bris.ac.uk/pt/diamond/localonly/Tube%20Furnace%20SOP%201.docx (its bubbler is a vapor feed; the quote is about the open outlet) | "This flow needs to be sufficient to prevent back-flow of air into the furnace, but not so great the bubbler is splashing too violently." |
| Unattributed university tube-furnace SOP (Google Docs export; institution not named), https://docs.google.com/document/d/1qoCwPcECmMitvYmIst77noA68FRfaB4y/export?format=pdf | PDF p2: "Bubbler (behind the furnace) should be producing 1-5 bubbles/sec (if bubbler is too aggressive, reduce flow rate) (if bubbler is too slow increase flow rate or oil will get sucked into the gas line)." / PDF p3: "allow the furnace to cool back to room temperature while the gas is flowing. If the gas flow through the bubbler seems to become much slower, increase the flow rate to prevent oil suction." |
| Wikipedia, "Gas bubbler", https://en.wikipedia.org/wiki/Gas_bubbler | "A gas bubbler acts as a one-way valve." / "enough oil may be sucked through the sump into the inert gas system to contaminate it." / "the pressure within the inert gas system will always remain close to atmospheric." |
| Chemglass high-capacity check-valve bubbler (anti-suck-back design), https://chemglass.com/bubblers-high-capacity-check-valves- | "High capacity check valve bubbler keeps oil and air from being drawn into a system when negative pressure is developed." / "Under negative pressure, the float is drawn up to seal the outlet and prevent back flow." |
| NASA NSS 1740.16 (1997; cancelled 2005), https://ntrs.nasa.gov/api/citations/19970033338/downloads/19970033338.pdf , PDF p28 (printed 2-6) | "Vent and exhaust system accidents are attributed to inadequate ventilation and the inadvertent entry of air into the vent. Backflow of air can be prevented with suitable vent stack designs, provision of makeup air (or adequate supply of inert gas as the situation demands), check valves, or molecular seals." |

### 1d. Accident reports

| Source | Quote |
|---|---|
| EU Clean Hydrogen Partnership HIAD, "explosion hydrogen furnace" (US industrial electric furnace, 1998), https://knowledge.clean-hydrogen.europa.eu/hiad/incidents/explosion-hydrogen-furnace | "The furnace had not been purged for 10 hours, as required by the manufacturer." / "In particular, in presence of hydrogen in the system, effective purging is a critical step." |

No published report was found of oil sucked back into a hot quartz tube, a tube cracked by suck-back, or a
tube-furnace exhaust fire (searched in standard and extended mode). The suck-back hazard is documented only
generically (Wikipedia, Chemglass, the unattributed SOP above).

**Summary of practice [inference from the sources above]:** groups that run hot-wall CNT CVD at 1 atm send
the outlet either through a liquid bubbler (Robofurnace; BYU's current furnace; UKY, UCR SOPs) or, in
commercial systems, through a burn box or scrubber (CVD Equipment) or a pilot flame (MTI's H2 furnace), and
then into building exhaust. Air back-diffusion and oil suck-back are handled by keeping an inert or
inert-plus-H2 purge flowing until the tube is below about 200 to 400 °C (Strobl & Rajab; unattributed SOP),
by anti-suck-back bubblers (float check valve, reservoir head), or by check valves (NASA). Tubes are kept at
or near atmospheric pressure (UKY, Bristol, MTI).

---

## 2. MTI's stated pressure limit for quartz tubes, and flow limits

| Source | Quote |
|---|---|
| OTF-1200X-S product page (the furnace this project uses), https://mtixtl.com/en-internon/products/OTF-1200X-S | Specification row "Pressure": "< 3 psig". Gauge: "Standard diaphragm pressure gauge with a pressure range of -0.1 to 0.15MPa". Tube: "50mm OD x 44mm ID x 600 L mm". Flanges: "2" and 60 mm tube flange with 1/4'' barb fittings as gas inlet and outlet, 1/4'' quick-connect for 1/4" O.D thermocouple feedthrough, and a KF25 vacuum port". (No flow limit is stated on this page.) |
| OTF-1200X-VT-V-100 page, https://mtixtl.com/en-euea/products/otf-1200x-vt-v-100 | "Warning: The tube furnaces with quartz tube are designed for using under vacuum and low pressure <0.2 bars / 3 psi / 0.02 MPa" / "The flow rate for gasses should be limited to<200 SCCM (or 200ml/min) for reducing thermal shocks to the tube" / "Attention: A two-stage pressure regulator must be installed on the gas cylinder to limit the pressure to below 3 PSI for safe operation." |
| OTF-1200X-VT-80 page, https://mtixtl.com/products/otf-1200x-vt-80 | "The tube furnaces with quartz tubes are designed for use under vacuum and low pressure <0.2 bars / 3 psi / 0.02 MPa" |
| OTF-1200X-III-HP80-H2 page, https://mtixtl.com/products/otf-1200x-iii-h2 | "The flow rate for gases should be limited to < 200 SCCM for reducing thermal shocks to the tube" / "Vacuum limit definition for all quartz tube furnaces: up to 1000°" |
| MTI OTF-1200X-S50-LVT manual, https://www.mse.ucr.edu/media/466/download , PDF p13 | "the inside air pressure ≤ 0.05 Mpa and over pressure use is forbidden when applying quartz tube or corundum tube at high temperature> 1000C." |

- **[arithmetic]** 3 psi = 207 mbar = 0.02 MPa gauge. The design's 1,000 to 1,700 sccm is 5 to 8.5 times
  MTI's generic "< 200 SCCM" quartz-tube guidance. MTI gives thermal shock as the reason, so this is a
  vendor caution rather than a pressure limit; Glasgow (2,000 sccm) and Strobl & Rajab (several slpm in a
  5 in. tube) run well above it. It should still be flagged in the risk register (gas preheat, flow ramps).
- MTI's FL50KF50 and FL50KF25 product URLs (mtixtl.com/products/fl50kf50, /fl50kf25) return 404 as of
  2026-12-16; the FL50 page (above) gives no pressure rating.

---

## 3. Kurt J. Lesker CV0150SVQF (KF40 exhaust check valve)

| Source | Quote |
|---|---|
| Part page, https://www.lesker.com/valves/exhaust-check-valves-kf-flanged/part/cv0150svqf | Title: "CHECK VALVE, INLINE, SS, KF40 FLANGE, FKM SEAL, SPRING ACTUATION, 7 MBAR RELIEF PRESSURE". Spec table: "Minimum Relief Pressure 7.00 mbar 5.25 Torr"; "Leak Rate 1.00×10-5 mbar*L/s"; "Bakeable 100 ºC"; "Valve Body Material 316L SS"; "Valve Seal Material Viton"; "Orientation Any"; "Unit Price: $328.00". (A "Pressure" row reads "7.50×10-5 Torr / 1.00×10-4 mbar" with no label saying what it is.) |
| Family page, https://www.lesker.com/newweb/valves/exhaust-check-valves-kf-flanged.cfm?pgid=0 | "These simple check valves help prevent air in rush into a system after powering down the rough pump. Typically installed on the exhaust side of the roughing pump they can prevent oil back streaming upon pump shut down or failure. Uses either a gravity sealed elastomer ball for traditional vertical installations or a spring-loaded O-ring sealed disc for installation in any orientation." Features: "Minimum relief pressure of 7mbar"; "Reduces oil back streaming from wet pumps"; "Temperature Range: -5°C to 100°C (approx.)". Sibling: CV0150BVQF (ball, vertical only), $270.00. |

- **[arithmetic]** 7 mbar = 0.10 psi, about 3 % of MTI's 3 psi limit, so the valve alone does not
  pressurize the tube. **[inference]** Lesker markets it for roughing-pump exhausts (air in-rush, oil
  back-streaming); neither page says anything about flammable gas, flame arresting or relief capacity, and
  the 100 °C limit means the exhaust must be cool where it sits. No separate PDF datasheet was found.

---

## 4. Codes and BYU pages

### NFPA 45 (2024), free read-only copy incorporated by reference: https://law.resource.org/pub/us/cfr/ibr/inc/nfpa/nfpa.45.2024.pdf

| Section (printed page; PDF page = printed + 4) | Quote |
|---|---|
| 7.3.1* (45-14) | "Laboratory ventilation systems shall be designed to ensure that chemical fumes, vapors, or gases originating from the laboratory shall not be recirculated." |
| 7.4.1* (45-14) | "Air exhausted from chemical fume hoods and other special local exhaust systems shall not be recirculated." |
| 7.7.4* (45-16) | "Where flammable gases, flammable vapors, or combustible dusts are passed through the fans, the rotating element shall be of nonferrous or spark-resistant construction; alternatively, the casing shall be constructed of or lined with such material." |
| 10.2.4.1* (45-23) | "Every portion of a piping system shall be rated for a pressure equal to or greater than the maximum system pressure that can develop or shall have uninterruptible and adequately sized pressure relief." |
| 10.2.4.2* (45-23) | "A pressure relief system shall be designed to provide a discharge rate sufficient to avoid further pressure increase and shall vent to a safe location." |
| A.10.2.4.1 (45-38) | "Providing pressure relief by use of a loosely attached plastic laboratory tubing, by leaving glass stoppers in a flask to pop off, or by other similar methods do not meet the requirements of this section." / "Relying on proper operation of a control device such as a regulator setting is not satisfactory for downstream pressure protection." |
| A.10.2.4.2 (45-38) | "A safe location per 10.2.4.2 is into an exhaust duct, into the plenum of a laboratory hood, or into a vent that exits outside the building." |
| 11.2.1.6 (45-24) | "Unattended or automatic laboratory operations involving hazardous chemicals shall be provided with regular surveillance for abnormal conditions." |
| 11.2.8.4 (45-25) | "Flammable gases or vapors evolved during drying operations shall be condensed, trapped, or vented to avoid ignition." |
| 11.3.1.1* (45-25) | "Laboratory apparatus shall have a hazard analysis and risk assessment of the potential for hazards, including stored energy, before use." |
| 11.3.3.1 (45-26) | "All heating of Class I liquids ..., Class II and III liquids ..., or flammable gases shall be conducted so as to minimize fire hazards." |
| A.9.5.3(2) (45-38; annex, advisory, written for heated enclosures with flammable liquids or aerosols) | "Providing mechanical exhaust ventilation that discharges to a safe location to keep the concentration of flammable gas or vapor below 25 percent of the lower flammable limit (The ventilation equipment should be interlocked with the heating system so that heating cannot take place unless the ventilation system is operating.)" |

NFPA 45 has no clause written for venting a flowing flammable process gas from apparatus; the 25 % LFL
figure appears only in annex A.9.5.3 and A.9.3.1(2) (dispensing). Applying it to the furnace exhaust is
an analogy, and should be presented as one.

### NFPA 55 (2023), quoted through its extracts in NFPA 1 Fire Code (2024), https://law.resource.org/pub/us/cfr/ibr/inc/nfpa/nfpa.1.2024.pdf (Chapter 63; bracket = NFPA 55 section)

| NFPA 1 section (PDF page) | Quote |
|---|---|
| 63.3.4.1.3.2 (PDF p385, printed 1-381) | "Backflow prevention or check valves shall be provided where the backflow of hazardous materials could create a hazardous condition or cause the unauthorized discharge of hazardous materials. [55:7.4.1.3.2]" |
| 63.3.4.1.5.1 (PDF p385) | "Venting of gases shall be directed to an approved location. [55:7.4.1.5.1]" |
| 63.2.15 (PDF p376 to 377) | "The termination point for piped vent systems serving cylinders, containers, tanks, and gas systems used for the purpose of operational or emergency venting shall be located to prevent impingement exposure on the system served and to minimize the effects of high temperature thermal radiation or the effects of contact with the gas from the escaping plume to the supply system, personnel, adjacent structures, and ignition sources. [55:6.16]" |
| 63.3.4.1.3.1 (PDF p385) | "Piping, tubing, pressure regulators, valves, and other apparatus shall be kept gastight to prevent leakage. [55:7.4.1.3.1]" |
| 63.3.7.1.2 | "Storage, use, and handling of gaseous hydrogen shall be in accordance with 63.3.7.1 and Chapter 10 of NFPA 55. [55:7.7.1.2]" |

### IFC 2024 as adopted by Utah (UpCodes viewer)

| Section | Quote |
|---|---|
| 5801.1, https://up.codes/viewer/utah/ifc-2024/chapter/58/flammable-gases-and-flammable-cryogenic-fluids | "The storage and use of flammable gases and flammable cryogenic fluids shall be in accordance with this chapter, NFPA 2 and NFPA 55." |
| 5803.1.4 (same page) | "Ignition sources in areas containing flammable gases in storage or in use shall be controlled in accordance with Section 5003.7." |
| 5003.2.2.1, https://up.codes/viewer/utah/ifc-2024/chapter/50/hazardous-materials-general-provisions | "Backflow prevention or check valves shall be provided where the backflow of hazardous materials could create a hazardous condition or cause the unauthorized discharge of hazardous materials." (exceptions include "Piping for inlet connections designed to prevent backflow.") |
| 5003.3 (same page) | "Hazardous materials in any quantity shall not be released into a sewer, storm drain, ditch, drainage canal, creek, stream, river, lake or tidal waterway or on the ground, sidewalk, street, highway or into the atmosphere." (Exception: "The release or emission of hazardous materials is allowed where in compliance with federal, state or local governmental agencies, regulations or permits.") |
| 5003.7.2 (same page) | "Open flames and high-temperature devices shall not be used in a manner that creates a hazardous condition and shall be listed for use with the hazardous materials stored or used." |

### Hydrogen venting and flame arresters (NASA NSS 1740.16, https://ntrs.nasa.gov/api/citations/19970033338/downloads/19970033338.pdf)

- PDF p134 (printed 5-32), 505a: "Hydrogen shall be disposed of by venting unused-unburned hydrogen and/or by using suitable burning systems."
- PDF p73 (printed 4-11): "Only flame arrestors specifically designed for hydrogen applications shall be used. Flame arrestors designed for hydrocarbon flames will not stop hydrogen flames." / "The small quenching distance of 0.06 cm (0.024 in.) for hydrogen makes it difficult to develop flame arrestors and explosion-proof equipment for hydrogen. Sintered-bronze flame arrestors may be effective in stopping hydrogen flames. Sintered stainless steel is not as effective as sintered bronze."
- NFPA 1 (2024), Annex A figure of a typical bulk hydrogen system (extracted from NFPA 55), PDF p540, note 2: "To vent stack, vent system designed per CGA G-5.5, Hydrogen Vent Systems." (CGA G-5.5 itself not consulted.)

### BYU Risk Management and Safety, Laboratory and Chemical Safety Program (issued Jan 2013, reviewed Dec 2020), https://risk.byu.edu/00000177-ac92-d076-ab7f-aed6c1b00001/laboratory-and-chemical-safety-program

- PDF p18 (printed 17): "Laboratory air should not be recirculated but exhausted directly outdoors." / "Local exhaust ventilation devices should be appropriate to the materials and operations in the laboratory."
- PDF p63 (printed 62): "Cylinders of compressed gases must be handled as high energy sources."
- PDF p64 (printed 63): "When work with toxic, corrosive, or reactive gases is planned, Risk Management should be contacted for information concerning specific handling requirements for the gas involved. Generally, these gases will need to be used and stored with local exhaust ventilation such as a lab hood or a gas cabinet designed for that purpose."
- No BYU text on hydrogen, flammable-gas venting, LFL dilution or flashback arrestors was found (searched
  this program and the 2013 copy at https://chem.byu.edu/documents/1767/byu_chemical_hygiene_plan.pdf).

---

## 5. LFL, minimum ignition energy, MESG

| Quantity | Source | Quote |
|---|---|---|
| H2 LFL | NOAA CAMEO Chemicals, hydrogen, https://cameochemicals.noaa.gov/chemical/8729 | "Lower Explosive Limit (LEL): 4 % (USCG, 1999)"; "Upper Explosive Limit (UEL): 75 % (USCG, 1999)"; "Autoignition Temperature: 1065°F (USCG, 1999)" |
| H2 LFL | Matheson hydrogen data sheet, https://www.mathesongas.com/pdfs/puregas/Hydrogen.pdf | "LFL/UFL (air) 4/74%" |
| H2 LFL, MIE, MESG, quenching gap | NASA NSS 1740.16, Table A1.1, PDF p205 (printed A-16); labels and values sit in separate text columns and were paired by order, so check against the page image | "Limits of flammability in NTP air: 4.0 to 75.0 vol %"; "Minimum energy for ignition in air: 0.017 mJ"; "Maximum experimental safe gap in NTP air: 0.008 cm (0.003 in.)"; "Quenching gap in NTP air: 0.064 cm (0.025 in.)" |
| H2 MIE and quenching | NASA NSS 1740.16, PDF p36 (printed 2-14) | "The minimum spark energies of hydrogen in air are 0.017 mJ (1.6x10-8 Btu) at 101.3 kPa (14.7 psia)" / "The quenching gap for hydrogen in normal temperature and pressure (NTP) air is 0.6 mm (0.024 in.)." / "Faster burning gases generally have smaller quenching gaps, and flame arresters for faster burning gases require smaller apertures." / "The lowest reported quenching distance for hydrogen is 0.076 mm (0.003 in.) (Wionsky 1972)." |
| C2H4 LFL | NOAA CAMEO Chemicals, ethylene, https://cameochemicals.noaa.gov/chemical/8655 | "Lower Explosive Limit (LEL): 2.75 % (USCG, 1999)"; "Upper Explosive Limit (UEL): 28.6 % (USCG, 1999)"; "Autoignition Temperature: 842°F (USCG, 1999)" |
| C2H4 LFL | Matheson ethylene data sheet, https://www.mathesongas.com/pdfs/puregas/Ethylene-Pure-Gas.pdf , p1 | "LFL in Air: 2.7%" |
| Gas groups by MESG | Wikipedia, https://en.wikipedia.org/wiki/Maximum_experimental_safe_gap | MESG is "a standardized measurement of how easily a gas flame will pass through a narrow gap bordered by heat-absorbing metal."; table rows "Group B / ≤0.45 mm (Except acetylene) / Hydrogen" and "Group C / 0.45 mm < x ≤ 0.75 mm / Ethylene" |

- Coward & Jones (1952), USBM Bulletin 503, is on OSTI (https://www.osti.gov/servlets/purl/7355338) but
  the scan's OCR is too poor to quote; the hydrogen section is at PDF p28 to 29.
- **[arithmetic, dilution to 25 % LFL]** H2 at 1 slpm needs at least 100 slpm of total exhaust flow (1 %).
  C2H4 at 1 slpm needs at least 148 slpm (0.675 %, from 2.7 %). Both at 1 slpm (the MFC full scales):
  Le Chatelier mixture LFL 3.22 %, 25 % of it is 0.81 %, so at least 248 slpm, about 8.8 cfm, before any
  safety margin. A fume hood or a dedicated exhaust drop moves far more; the issue is ensuring the furnace
  outlet is actually inside that flow and that the flow is proven (airflow switch interlock, as in NFPA 45
  A.9.5.3(2) and the CVD Equipment burn box).
- **[arithmetic]** A mineral-oil bubbler with 3 cm of liquid above the dip tube holds about 2.5 mbar, and the
  Lesker valve cracks at 7 mbar; both are far below MTI's 207 mbar (3 psi).

---

## Not found or not verified

- Hata et al. 2004 (Science 306, 1362) supporting material: not retrieved; exhaust handling unknown.
  Hart's 2006 thesis and Meshot's work were not read.
- Any published incident of oil sucked back into a hot quartz tube, a tube cracked that way, or a CNT
  tube-furnace exhaust fire.
- NFPA 55 and NFPA 2 primary texts (no free copy found; NFPA 55 quoted via NFPA 1 extracts). Nothing found
  in NFPA 2 on laboratory vent lines. IFC Chapter 38 (higher-education laboratories) not checked.
- IEC 60079-20-1 MESG values (commonly cited as about 0.29 mm for H2, 0.65 mm for C2H4) were not verified
  in a primary source; NASA's table gives 0.008 cm (0.08 mm), which disagrees and should be checked on the
  page image before use.
- A Lesker datasheet PDF for CV0150SVQF beyond the web spec table; any Lesker statement about flammable
  gas service.
- MTI FL50KF50 product page (404), and any MTI statement of a flow limit specific to the OTF-1200X-S.
- A UT Austin page stating its EasyTube 3000EXT uses an "EasyExhaust EE400 burn box" appeared only in a
  search snippet and could not be opened; not used.
