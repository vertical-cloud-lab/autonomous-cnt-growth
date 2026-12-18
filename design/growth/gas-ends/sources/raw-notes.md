# Raw notes on codes, labs and vendors (2026-12-16, agent research; quotes verbatim)
## UKY SOP https://researchsafety.uky.edu/sites/default/files/2026-07/tube-furnace-guidance-and-sop.pdf
p2: "These tubes can be filled with compressed gas to hundreds of psi (rather than being designed to flow gas through them at essentially ambient pressure or a few psi above)."
p3: "Furnace tubes should not be pressurized."
p3: "an implosion risk exists, especially if there are flaws in the furnace tube or if it is struck by some object during the procedure."
p4: "In processes where more than one gas or gas-mixing is desired, appropriate check valves should be used to minimize consequences of operator error and to ensure intended gas flow direction."
p7: "The laboratory should have a dedicated exhaust system to remove exhaust gases from the furnace tube."
p7: "It is often desirable to use a 'bubbler' in the exhaust-end of the gas stream to monitor gas flow and to 'scrub' the exhaust before it leaves via the exhaust line."
## MTI (curl text, 2026-12-16)
OTF-1200X-S https://mtixtl.com/en-internon/products/OTF-1200X-S : row "Pressure" / "< 3 psig"; "Standard diaphragm pressure gauge with a pressure range of -0.1 to 0.15MPa"; "2" and 60 mm tube flange with 1/4'' barb fittings as gas inlet and outlet, 1/4'' quick-connect for 1/4" O.D thermocouple feedthrough, and a KF25 vacuum port"; tubes "50mm OD x 44mm ID x 600 L mm"
OTF-1200X-VT-V-100 https://mtixtl.com/en-euea/products/otf-1200x-vt-v-100 : "Warning: The tube furnaces with quartz tube are designed for using under vacuum and low pressure <0.2 bars / 3 psi / 0.02 MPa" ; "The flow rate for gasses should be limited to<200 SCCM (or 200ml/min) for reducing thermal shocks to the tube" ; "Attention: A two-stage pressure regulator must be installed on the gas cylinder to limit the pressure to below 3 PSI for safe operation."
OTF-1200X-VT-80 https://mtixtl.com/products/otf-1200x-vt-80 : "The tube furnaces with quartz tubes are designed for use under vacuum and low pressure <0.2 bars / 3 psi / 0.02 MPa"
OTF-1200X-III-HP80-H2 https://mtixtl.com/products/otf-1200x-iii-h2 : "One 1000 ml/min floating meter is installed on the gas-outlet end for adjusting gas flow rate" ; "1/4" Dia stainless steel tube is installed for burning hydrogen gas during gas flow" ; "One long lighter is included in the standard package for igniting hydrogen gas manually"; "The flow rate for gases should be limited to < 200 SCCM for reducing thermal shocks to the tube"; "Vacuum limit definition for all quartz tube furnaces: up to 1000°"; "once it reaches 100 ppm, it will shut off the inlet valve to the H2 automatically"
## Lesker (curl 2026-12-16)
Part page https://www.lesker.com/valves/exhaust-check-valves-kf-flanged/part/cv0150svqf : title "CHECK VALVE, INLINE, SS, KF40 FLANGE, FKM SEAL, SPRING ACTUATION, 7 MBAR RELIEF PRESSURE"; "Minimum Relief Pressure 7.00 mbar 5.25 Torr"; Leak Rate 1.00x10-5 mbar*L/s; Bakeable 100 ºC; body 316L SS; seal Viton; Orientation Any; $328.00; weight 1.65 lb
Family page https://www.lesker.com/newweb/valves/exhaust-check-valves-kf-flanged.cfm?pgid=0 : "These simple check valves help prevent air in rush into a system after powering down the rough pump. Typically installed on the exhaust side of the roughing pump they can prevent oil back streaming upon pump shut down or failure. Uses either a gravity sealed elastomer ball for traditional vertical installations or a spring-loaded O-ring sealed disc for installation in any orientation." Features: "316 Stainless Steel body with FKM Seals"; "Minimum relief pressure of 7mbar"; "Leak rate: 1x10-5 mbar-L/sec"; "Reduces oil back streaming from wet pumps"
Family page more features: "Recommended in operating conditions where air in rush could pull particulates back into the system"; "Temperature Range: -5°C to 100°C (approx.)"; sibling CV0150BVQF ball actuation, vertical, $270.00
## BYU senior thesis C. Davis 2025 (Vanfleet adv.) https://physics.byu.edu/docs/thesis/1769
PDF p11 (printed p5): "We tried to have a flow comparable to the other gases when looking through a bubbler(a beaker of liquid used to show gas flow from the furnace visually)."; "This orifice reduces the pressure from 70 psi to a safe flow usable and seen through the bubbler."
PDF p15 (printed 9): "Then it has them check the bubblers as it runs each gas in order: argon, then hydrogen gas, then ethylene. Then it requires the user to leak check while it runs hydrogen gas and ethylene using a flammable gas checker on all the joints."
PDF p19 (printed 13): "the program enforces safety protocols by preventing the simultaneous flow of air and hydrogen gas, which could otherwise lead to combustion."
## Glasgow CNT CVD process info v2.1 https://www.gla.ac.uk/media/Media_393324_smxx.pdf
p10: "The exhaust end is situated in a separate chamber which has an independent extraction system providing a high flow of air extraction, designed to rapidly cool and dilute the exhaust."
p10: "The hydrogen and oxygen lines are fitted with flash-back arrestors."
p10: "The hydrogen composition is kept below the combustion limit (<4.1 %) in the process tube by operator training and by hardware."
p10: "The mass flow controllers always fail to "shut" on loss of electrical power."
p10: "In the unlikely event of an Argon supply failure coinciding with failure of the inlet endcap seal, air might enter the process tube. This gas mixture could explode and perhaps shatter the quartzware and process tube."
p4: total flow 2000 sccm example ("a growth scheme with a total flow of 2000 sccm with an Ar/EtOH flow rate of 200 sccm. Hydrogen concentration is kept at 4% throughout the run.")
p3: "*** The valves MUST be opened in this order to prevent pressure build up in the glass bubbler***" (bubbler = ethanol feed, not exhaust)
## Unattributed tube-furnace SOP (Google Docs export; org unknown) https://docs.google.com/document/d/1qoCwPcECmMitvYmIst77noA68FRfaB4y/export?format=pdf
p2: "Gas flows from left to right and through the bubbler. Ensure that there are no kinks or snags in the exhaust line and that the exhaust is running before opening the gas."
p2: "Bubbler (behind the furnace) should be producing 1-5 bubbles/sec (if bubbler is too aggressive, reduce flow rate) (if bubbler is too slow increase flow rate or oil will get sucked into the gas line)."
p3: "allow the furnace to cool back to room temperature while the gas is flowing. If the gas flow through the bubbler seems to become much slower, increase the flow rate to prevent oil suction."
## Wikipedia Gas bubbler https://en.wikipedia.org/wiki/Gas_bubbler
"A gas bubbler acts as a one-way valve."; "some fluid is sucked into a sump to equalize the pressure, instead of air."; "enough oil may be sucked through the sump into the inert gas system to contaminate it."; "the pressure within the inert gas system will always remain close to atmospheric."
## NFPA 45 2024 (law.resource.org copy, IBR) https://law.resource.org/pub/us/cfr/ibr/inc/nfpa/nfpa.45.2024.pdf  (PDF page N = printed 45-(N-4))
7.3.1* (p45-14): "Laboratory ventilation systems shall be designed to ensure that chemical fumes, vapors, or gases originating from the laboratory shall not be recirculated."
7.4.1* (p45-14): "Air exhausted from chemical fume hoods and other special local exhaust systems shall not be recirculated."
7.7.4* (p45-16): "Where flammable gases, flammable vapors, or combustible dusts are passed through the fans, the rotating element shall be of nonferrous or spark-resistant construction; alternatively, the casing shall be constructed of or lined with such material."
10.2.4.1* (p45-23): "Every portion of a piping system shall be rated for a pressure equal to or greater than the maximum system pressure that can develop or shall have uninterruptible and adequately sized pressure relief."
10.2.4.2* (p45-23): "A pressure relief system shall be designed to provide a discharge rate sufficient to avoid further pressure increase and shall vent to a safe location."
A.10.2.4.1 (p45-38): "Providing pressure relief by use of a loosely attached plastic laboratory tubing, by leaving glass stoppers in a flask to pop off, or by other similar methods do not meet the requirements of this section." ; "Relying on proper operation of a control device such as a regulator setting is not satisfactory for downstream pressure protection."
A.10.2.4.2 (p45-38): "A safe location per 10.2.4.2 is into an exhaust duct, into the plenum of a laboratory hood, or into a vent that exits outside the building."
11.2.1.6 (p45-24?) "Unattended or automatic laboratory operations involving hazardous chemicals shall be provided with regular surveillance for abnormal conditions."
11.2.8.4 (p45-25): "Flammable gases or vapors evolved during drying operations shall be condensed, trapped, or vented to avoid ignition."
11.3.1.1* (p45-25): "Laboratory apparatus shall have a hazard analysis and risk assessment of the potential for hazards, including stored energy, before use."
11.3.3.1 (p45-26): "All heating of Class I liquids ..., Class II and III liquids ..., or flammable gases shall be conducted so as to minimize fire hazards."
A.9.5.3(2) (p45-38): "Providing mechanical exhaust ventilation that discharges to a safe location to keep the concentration of flammable gas or vapor below 25 percent of the lower flammable limit (The ventilation equipment should be interlocked with the heating system so that heating cannot take place unless the ventilation system is operating.)"
## NFPA 1 2024 (Fire Code; extracts NFPA 55 2023 with [55:x] tags) https://law.resource.org/pub/us/cfr/ibr/inc/nfpa/nfpa.1.2024.pdf
63.3.4.1.3.2 (PDF p385): "Backflow Prevention. Backflow prevention or check valves shall be provided where the backflow of hazardous materials could create a hazardous condition or cause the unauthorized discharge of hazardous materials. [55:7.4.1.3.2]"
63.3.4.1.5.1 (PDF p385): "Venting of gases shall be directed to an approved location. [55:7.4.1.5.1]"
63.2.15 (PDF p376-377, printed 1-373 on p377): "The termination point for piped vent systems serving cylinders, containers, tanks, and gas systems used for the purpose of operational or emergency venting shall be located to prevent impingement exposure on the system served and to minimize the effects of high temperature thermal radiation or the effects of contact with the gas from the escaping plume to the supply system, personnel, adjacent structures, and ignition sources. [55:6.16]"
63.3.4.1.3.1: "Piping, tubing, pressure regulators, valves, and other apparatus shall be kept gastight to prevent leakage. [55:7.4.1.3.1]"
63.3.7.1.2: "Storage, use, and handling of gaseous hydrogen shall be in accordance with 63.3.7.1 and Chapter 10 of NFPA 55. [55:7.7.1.2]"
## IFC 2024 as adopted by Utah (UpCodes viewer)
ch50 https://up.codes/viewer/utah/ifc-2024/chapter/50/hazardous-materials-general-provisions
5003.2.2.1 item: "Backflow prevention or check valves shall be provided where the backflow of hazardous materials could create a hazardous condition or cause the unauthorized discharge of hazardous materials." Exceptions incl. "Piping for inlet connections designed to prevent backflow."
5003.3 : "Hazardous materials in any quantity shall not be released into a sewer, storm drain, ditch, drainage canal, creek, stream, river, lake or tidal waterway or on the ground, sidewalk, street, highway or into the atmosphere." (Exception 1: release allowed where in compliance with federal, state or local governmental agencies, regulations or permits)
ch58 https://up.codes/viewer/utah/ifc-2024/chapter/58/flammable-gases-and-flammable-cryogenic-fluids
5801.1: "The storage and use of flammable gases and flammable cryogenic fluids shall be in accordance with this chapter, NFPA 2 and NFPA 55."
5803.1.4: "Ignition sources in areas containing flammable gases in storage or in use shall be controlled in accordance with Section 5003.7."
## LFL
CAMEO hydrogen https://cameochemicals.noaa.gov/chemical/8729 : "Lower Explosive Limit (LEL): 4 % (USCG, 1999)"; "Upper Explosive Limit (UEL): 75 % (USCG, 1999)"; "Autoignition Temperature: 1065°F (USCG, 1999)"
Coward & Jones 1952 USBM Bulletin 503 (OSTI scan https://www.osti.gov/servlets/purl/7355338) - OCR poor; hydrogen section PDF p28-29 ("Complete combustion of a layer of the limit mixture, 4.1 percent hydrogen" - OCR garbled)
CAMEO ethylene https://cameochemicals.noaa.gov/chemical/8655 : "Lower Explosive Limit (LEL): 2.75 % (USCG, 1999)"; "Upper Explosive Limit (UEL): 28.6 % (USCG, 1999)"; "Autoignition Temperature: 842°F (USCG, 1999)"
Matheson hydrogen data sheet https://www.mathesongas.com/pdfs/puregas/Hydrogen.pdf : "LFL/UFL (air) 4/74%"
Matheson ethylene data sheet https://www.mathesongas.com/pdfs/puregas/Ethylene-Pure-Gas.pdf p1: "LFL in Air: 2.7%"
## NASA NSS 1740.16 (1997, cancelled 2005; NASA-TM-112540) https://ntrs.nasa.gov/api/citations/19970033338/downloads/19970033338.pdf
PDF p28 (printed 2-6): "Vent and exhaust system accidents are attributed to inadequate ventilation and the inadvertent entry of air into the vent. Backflow of air can be prevented with suitable vent stack designs, provision of makeup air (or adequate supply of inert gas as the situation demands), check valves, or molecular seals."
PDF p36 (printed 2-14): "The minimum spark energies of hydrogen in air are 0.017 mJ (1.6x10-8 Btu) at 101.3 kPa (14.7 psia)"; "The quenching gap for hydrogen in normal temperature and pressure (NTP) air is 0.6 mm (0.024 in.)."; "Faster burning gases generally have smaller quenching gaps, and flame arresters for faster burning gases require smaller apertures."; "The lowest reported quenching distance for hydrogen is 0.076 mm (0.003 in.) (Wionsky 1972)."
PDF p73 (printed 4-11): "Only flame arrestors specifically designed for hydrogen applications shall be used. Flame arrestors designed for hydrocarbon flames will not stop hydrogen flames."; "The small quenching distance of 0.06 cm (0.024 in.) for hydrogen makes it difficult to develop flame arrestors and explosion-proof equipment for hydrogen. Sintered-bronze flame arrestors may be effective in stopping hydrogen flames. Sintered stainless steel is not as effective as sintered bronze."
PDF p134 (printed 5-32) sec 505a: "Hydrogen shall be disposed of by venting unused-unburned hydrogen and/or by using suitable burning systems."
PDF p205 (printed A-16) Table A1.1 rows (labels and values in separate text columns; paired by order): Limits of flammability in NTP air 4.0 to 75.0 vol %; Minimum energy for ignition in air 0.017 mJ; Maximum experimental safe gap in NTP air 0.008 cm (0.003 in.); Quenching gap in NTP air 0.064 cm (0.025 in.); Autoignition 858 K
## Strobl & Rajab 2023, Processes 11(6) 1585, doi:10.3390/pr11061585 https://www.mdpi.com/2227-9717/11/6/1585  (FirstNano EasyTube 2000/3000, atmospheric VACNT, C2H4/H2)
"To minimize air back diffusion through the atmospheric exhaust line, a constant flow of 8 SLPM of N2 was used during the VACNT process run until the process temperature was cooled to below 200 °C."
"A mixture of inert and H2 was flown above 2 SLPM into the process tube until the process temperature reached 400 °C to prevent any oxygen back diffusion from the exhaust line. Thereafter only inert gas at the same flow rate was flown until the process temperature was below 200 °C, after which 0.5 SLPM of inert gas was flown through the process tube."
"This was due to an accidental air leak caused by a degrading O-ring that was used to seal the quartz paddle shaft to the endcap."
"In addition, each system was equipped with an air pump and a 500 mL H2O bubbler." (H2O bubbler = water vapor source)
flows: "»6 SLPM Ar, »2 SLPM H2, »1.5 SLPM (UHP) C2H4" in 5" tube
## CVD Equipment Corp exhaust page https://cvdequipment.com/systems/exhaust-gas-systems/
"Depending on the type of gases and maximum flow rate, we can provide a burn box, a wet scrubber, or a pyrolizer + wet scrubber two-stage treatment system to treat the waste gases properly before sending it to exhaust."
"Pyrolizer Burn Box: Thermally decompose explosive and flammable exhaust gases." Features: "Furnace operating temperature up to 900 °C"; "Integrated airflow switch"; gases list incl "Hydrogen/Dihydrogen (H2)", "Ethylene/Ethene (C2H4)"
EasyTube 101 brochure https://www.cvdequipment.com/DOCs/Systems/firstnano/EasyTube-101-System.pdf : "Optional EasyExhaust Burn Box"
EasyTube 3000EXT https://cvdequipment.com/systems/easytube-3000ext/ : "EasyExhaust™ exhaust gas conditioning system (scrubber/pyrolyzer)"; "Run/vent: stabilizes gas flows (bypassing the process tube) before flowing into the process tube."
## Arjmandi, Sasanpour, Rashidian arXiv:1207.3555 https://arxiv.org/pdf/1207.3555 p3:
"The most important parts for this are; flash back arrestors that prevent the flash back of gases to the cylinders and prevent the spreading of explosion to them. Also a water bubbler and a paraffin trap are used at the exhaust to cool and neutralize the exhaust gases."
## Williams-Godwin et al. (Boise State) arXiv:1807.03660 https://arxiv.org/pdf/1807.03660 (open-source automated CVD, 2D materials)
PDF p4: "The exhaust side (Fig 1C) is divided into the following subsystems: (1) exhaust manifold, (2) overpressure relief, (3) vent valve, (4) exhaust line, (5) butterfly valve, (6) vacuum pump, and (7) snorkel manifold."
PDF p6: "The reaction tube is a 609.6 mm long, 25.4 mm outer diameter sintered quartz tube that is coupled to the intake manifold via a KF25 to 25.4 mm quick disconnect and the exhaust manifold via a 25.4 mm quick disconnect to a KF40"
## Li, Bedewy, Orbaek White, Polsen, Tawfick, Hart 2016 J Phys Chem C doi:10.1021/acs.jpcc.6b02878 (MIT OA https://dspace.mit.edu/entities/publication/52d3c7de-d235-4000-8f09-4fff24296c3a)
PDF p4: "A three-way valve is installed between the air MFC and other MFCs, so the oxidizer (air) is never delivered together with flammable gases (H2 and C2H4)." ; main text has no exhaust description (bubbler = moisture source)
## BYU Risk Management and Safety, Laboratory and Chemical Safety Program (issued Jan 2013, reviewed Dec 2020) https://risk.byu.edu/00000177-ac92-d076-ab7f-aed6c1b00001/laboratory-and-chemical-safety-program
PDF p18: "Laboratory air should not be recirculated but exhausted directly outdoors."; "Local exhaust ventilation devices should be appropriate to the materials and operations in the laboratory."
PDF p63 (printed 62): "Cylinders of compressed gases must be handled as high energy sources."
PDF p64: "When work with toxic, corrosive, or reactive gases is planned, Risk Management should be contacted for information concerning specific handling requirements for the gas involved. Generally, these gases will need to be used and stored with local exhaust ventilation such as a lab hood or a gas cabinet designed for that purpose."
No hydrogen- or flammable-gas-specific venting text found (grep hydrogen/flammable gas: only a list of particularly hazardous substances).
Older 2013 rev 0.0 copy: https://chem.byu.edu/documents/1767/byu_chemical_hygiene_plan.pdf (same text: "(e) Laboratory air should not be recirculated but exhausted directly outdoors.")
## Bristol (School of Chemistry) Tube Furnace risk assessment 2025 https://www.chemistry.bristol.ac.uk/pt/diamond/localonly/TubeFurnace-risk-assessment-2025.docx (docx, no pages)
"The risk of explosion due to vacuum failure and consequent ingress of air into the reactor while operating (i.e. while containing hydrogen) is low in ordinary circumstances, but could be significant in case of severe failure of vacuum components." ; "The tube is designed so that over pressurising cannot occur, but care must be taken to ensure it does not exceed atmospheric pressures."
"Exhaust gases pumped out of the reactor must be not be exhausted into the laboratory air, but rather directed via tubing into the air extraction system, which must be verified to operate at a sufficiently high inlet flow rate to rapidly dilute and remove hazardous gases."
## Bristol Tube Furnace SOP (June 2026) https://www.chm.bris.ac.uk/pt/diamond/localonly/Tube%20Furnace%20SOP%201.docx  (bubbler here is a vapor feed bubbler, open-end tube)
"This flow needs to be sufficient to prevent back-flow of air into the furnace, but not so great the bubbler is splashing too violently."
## MTI OTF-1200X-S50-LVT Operational Manual (UCR MSE copy) https://www.mse.ucr.edu/media/466/download  PDF p13:
"Notice: MTI never suggest you put any noxious, explosive or flammable gas into the tube. Please remember that the inside air pressure ≤ 0.05 Mpa and over pressure use is forbidden when applying quartz tube or corundum tube at high temperature> 1000C."
(same notice in MTI GSL-1100 manual https://www.mse.ucr.edu/media/261/download)
## UCR MSE Furnace B training notebook rev 2 (2017) https://www.mse.ucr.edu/media/296/download PDF p11: "3. Check regulator is set to 2 psi" ; "5. Check rotameter or bubbles emerging from the DI Water Scrubber for desired flowrate"
## Robofurnace: Oliver et al. 2013 Rev Sci Instrum 84 115105 doi:10.1063/1.4826275, PMC full text https://pmc.ncbi.nlm.nih.gov/articles/PMC3838427/  (HTML, no page numbers; section "Pressure control system")
"Robofurnace can be configured for atmospheric pressure or vacuum operation by switching the reactor exhaust between a bubbler and a vacuum system."
"The butterfly valve is located between the outlet of the reactor tube and the vacuum pump."
"A pneumatic gate valve (Kurt J. Lesker SG0150PVQF) separates the reactor tube and sample load/lock that is only opened during loading and unloading of the reactor."
"All vacuum connections are based on industry standardized ISO 40 vacuum compatible connections."
Safety: "A hydrogen sensor (Neodym HydroKnowz) mounted outside the door of the load/lock activates a relay that cuts power to the furnace and stops the gas flows upstream by closing solenoids."; "the second alarm is a high level alarm (20 000 ppm) that turns off furnace power, stops all motion, and closes MFC solenoids for each gas except the purging gas."
## Wikipedia MESG https://en.wikipedia.org/wiki/Maximum_experimental_safe_gap
"a standardized measurement of how easily a gas flame will pass through a narrow gap bordered by heat-absorbing metal."; table rows: "Group B | ≤0.45 mm (Except acetylene) | Hydrogen"; "Group C | 0.45 mm < x ≤ 0.75 mm | Ethylene"
## NFPA 1 2024 annex note: bulk H2 system "vent system designed per CGA G-5.5, Hydrogen Vent Systems" (PDF ~p? line 80679, figure note)
## HIAD (EU Clean Hydrogen Partnership) incident "explosion hydrogen furnace" https://knowledge.clean-hydrogen.europa.eu/hiad/incidents/explosion-hydrogen-furnace (industrial electric furnace, 1998, US)
"The furnace had not been purged for 10 hours, as required by the manufacturer."; "In particular, in presence of hydrogen in the system, effective purging is a critical step."
## Chemglass high capacity check valve bubbler https://chemglass.com/bubblers-high-capacity-check-valves-
"High capacity check valve bubbler keeps oil and air from being drawn into a system when negative pressure is developed. It is most often used when evacuating and purging apparatus with an inert gas."; "Under negative pressure, the float is drawn up to seal the outlet and prevent back flow."
## MTI flanges
FL50 (Sealing Flange Assembly for 50mm dia. Tube) https://mtixtl.com/products/fl50 : "four high-temperature silicone O-rings (300oC Max.)"; vacuum "10E-2 torr by a mechanical pump"; (no pressure rating, no gas warning found)
FL60KF50 https://mtixtl.com/products/fl60kf50 : "For liability considerations, MTI does not recommend or endorse the use of any toxic, flammable, or corrosive gases with our flange assemblies. Please contact us with any concerns."; "Must put a refractory tube block in front of the flange ... to avoid the heat radiation melt the silicone O-ring."; "Please do not over-tighten the three hex screws on the flanges to avoid overpressure incidents."
fl50kf50 and fl50kf25 product URLs return 404 (2026-12-16)
FL50 page also: "For liability considerations, MTI does not recommend or endorse the use of any toxic, flammable or corrosive gases with our flange assemblies."
