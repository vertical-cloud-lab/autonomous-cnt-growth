# In-situ Raman precedents for option C (issue 84)

**Status (2026-12-17):** compiled by an agent from the literature and vendor pages; nothing here was
measured. Every DOI was checked against Crossref (one thesis DOI against DataCite). The "Read as" column
says what was actually read: `full text` (open copy, read in the parts cited), `abstract-only`, `title
only` or a vendor page. Unknowns are marked as such, not guessed. Entries are in
[`references.bib`](references.bib).

**Question.** Is in-situ Raman through a quartz window on a growing, millimeter-tall vertically aligned
CNT forest at 725 to 775 °C with a 532 nm laser realistic?

**Short answer from the precedents.** The G and D bands have been read with CW 532 nm lasers and CCD
detectors at 700 to 875 °C, but mostly on thin SWCNT films (rows R7, R15, R16) or on micrometer-scale
laser-heated spots (R2, R17), in setups where little besides the sample is hot and the objective sits
close (commercial cells allow 6 to 8 mm). At 725 °C in a mini hot-wall
cell the blackbody showed up only as a faint tail (R15); above about 875 °C it hid the G baseline (R16).
The one forest precedent with a probe looking through a reactor wall (R20, cold wall, 10 mm working
distance) stopped at 650 °C, because glow from the large hot heater saturated the detector. No precedent
was found for Raman on a forest's side wall during growth, or inside a full-size hot-wall tube furnace.
So 725 to 775 °C is realistic only if the collection optics see little more than the laser-lit strip,
frames are short and summed, and the laser power density stays low. Nobody has yet shown it in this
geometry.

## Precedent table

Abbreviations: T, temperature; WD, working distance; LWD, long working distance; NA, numerical aperture;
SW/MWCNT, single- and multi-walled CNT; VA, vertically aligned; RT, room temperature.

| # | Work | Year | What measured | T range | Laser and power | Time per spectrum | Geometry | Material | Limits reported | Read as |
|---|---|---|---|---|---|---|---|---|---|---|
| **A** | **ARES (AFRL, Maruyama group)** | | | | | | | | | |
| R1 | Nikolaev et al., ACS Nano | 2014 | Automated serial CVD with in situ Raman; SWCNT vs MWCNT selectivity mapped by linear regression in water-assisted CVD | not in abstract | not in abstract (ARES's 532 nm laser, as R2, by inference) | not in abstract | ARES (as R2) | SW/MWCNT | "over 100 experiments in a single day" vs about 1 per day by hand | abstract-only |
| R2 | Nikolaev et al., npj Comput. Mater. | 2016 | G- and D-band areas vs time. G area normalized by laser power, the Bose factor and a Si reference peak (200 mW, 30 s), fit to a growth curve; the maximum rate is the feedback signal for a random-forest planner. T from the Si Stokes and anti-Stokes shift | not stated in the main text (see R5, R6) | 532 nm CW (Verdi V6), 0 to 2 W; the same beam heats the pillar and excites Raman; about 5 µm spot | 5 s; about 300 s per experiment | Cold-wall chamber on a two-axis stage above an inverted Raman microscope; 50x extra-long-WD objective; top-down onto one pillar | SWCNT on 10 µm Si pillars (2 nm Co on 10 nm Al2O3) on SiO2 | T accuracy within about 10 to 20 °C (as estimated by the authors); up to 100 experiments per day | full text (OA) |
| R3 | Rao et al., Nat. Mater. | 2012 | In situ Raman growth rates of individual SWCNTs vs chiral angle | not in abstract | not in abstract | not in abstract | ARES | individual SWCNTs | none in abstract | abstract-only (publisher preview) |
| R4 | Rao et al., ACS Nano | 2013 | Catalyst lifetimes of individual SWCNTs (Fe, Ni) from in situ Raman; Fe lifetimes rise sharply near 1100 °C (solid to liquid) | 500 to 1400 °C | not in abstract | not in abstract | ARES | individual SWCNTs | none in abstract | abstract-only |
| R5 | Chang et al., Sci. Rep. | 2020 | Integrated G intensity vs time gives an S-shaped curve; sigmoid fit gives the maximum growth rate; G, D and RBM watched; Bayesian optimization | pillar at 800 to 1000 °C; 1 to about 750 Torr | 532 nm CW, 1 to 2 W | about 5 s, for about 5 min | High-vacuum cold-wall chamber; laser-heated pillar; T from the Si peak's red shift | SWCNT on Si pillars (2 nm Co on 10 nm Al2O3) | converged in about 100 experiments (about 8 h), 5x faster than R2's planner | full text (OA) |
| R6 | Rao et al., npj Comput. Mater. | 2021 | RBM intensities at 225 and 265 cm-1 as the objective (diameter control) | growth 500 to 900 °C, 2 to 50 Torr (pillars can reach 1200 °C) | 532 nm, 6 W Verdi | 3 s in situ; RBM fits from RT post-scans (0.2 mW, 30 s) | as R5 | SWCNT from 1 nm Co | RBMs were fitted after cooling, not at growth T | full text (OA) |
| **B** | **In-situ Raman during CNT growth** | | | | | | | | | |
| R7 | Chiashi et al., Chem. Phys. Lett. | 2004 | G band vs time (nearly linear after a fast initial rise); T from the Si peak shift | 850 °C | 488 nm, about 2 mW, 2 µm spot | 1 s | Cold wall: Joule-heated Si plate in a vacuum chamber; top quartz observation window | SWCNT from Fe/Co on zeolite powder, ethanol | G and Si signals fall with T; extra laser heating of nanotubes at higher power density | full text (author version, Maruyama lab site) |
| R8 | Kaminska et al., Nanotechnology | 2007 | Global Raman imaging and spectra; individual nanotubes seen during growth; nucleation and growth phases | up to 875 °C | not in abstract | not in abstract | NRC home-built imaging Raman system | individual SWCNTs and ensembles | none in abstract | abstract-only |
| R9 | Dittmer et al., Chem. Phys. Lett. 2008; Ek Weis PhD thesis 2011 | 2008, 2011 | D and G bands vs time during growth; T from the heater's blackbody spectrum | 630 to 670 °C | 514 nm chosen "since the blackbody intensity decreases for shorter wavelengths" (568, 647, 785 nm also used); about 3 µm spot, below 1 mW/µm² | not extracted | Micro-heater (Mo strip) in a small chamber under a microscope; cold wall | SW/MWCNT on the heater | no blackbody effect seen, because only the tiny heater is hot; amorphous carbon deposited where the laser spot sat (630 °C, 30 sccm C2H4) | thesis full text (Edinburgh ERA); CPL paper not read |
| R10 | Picher et al., Nano Lett. | 2009 | Growth kinetics and self-deactivation; initial rate and lifetime inversely correlated; activation energy of defect healing | not in abstract | not in abstract | not in abstract | Montpellier cell with a resistive crucible heater, thermocouple and silica window (from a search snippet of a 2012 MRS proceedings; not verified) | SWCNT | none in abstract | abstract-only |
| R11 | Picher, Anglaret, Jourdain, Diam. Relat. Mater. | 2010 | High-T activation and deactivation from in situ Raman | unknown | unknown | unknown | unknown | SWCNT | unknown | title only |
| R12 | Picher et al., ACS Nano | 2011 | RBMs at two laser wavelengths track the diameter distribution (abstract does not say whether at growth T) | not in abstract | two wavelengths, not named in abstract | not in abstract | not in abstract | SWCNT | none in abstract | abstract-only |
| R13 | Picher et al., Carbon | 2012 | Defect density vs growth conditions | unknown | unknown | unknown | unknown | SWCNT | unknown | title only (open HAL copy behind a bot check) |
| R14 | Navas et al., ACS Nano | 2017 | In situ and ex situ Raman of diameter populations during growth; Ostwald ripening | not in abstract | not in abstract | not in abstract | not in abstract | SWCNT | none in abstract | abstract-only |
| R15 | Finnie, Li-Pook-Than, Lefebvre, Nano Res. | 2009 | G, D and RBM vs time; spectra at T compared with RT | 725 and 875 °C | 532 nm, about 0.3 W defocused to about 100 µm (about 30 µW/µm²) | 15 s in the figures; "a few seconds" resolution | Linkam CCR1000 mini hot-wall reactor, optical access from the end of the heater; 20x objective, NA 0.60; 0.25 m spectrometer, TE-cooled CCD | SWCNT from about 1 nm Co, ethanol, on Si | "a faint blackbody tail" at 725 °C; at 875 °C blackbody "appreciable in the D and G band areas" but G still clear; RBMs much weaker at T; 12 mW/µm² is "enough to ignite nanotube forests in ambient air" | full text (OA) |
| R16 | Li-Pook-Than, Lefebvre, Finnie, J. Phys. Chem. C 2010; Li-Pook-Than MSc thesis 2010 | 2010 | G, D and RBM areas; four phases (incubation, acceleration, linear growth, termination) | 700 to 875 °C | 532 nm defocused, about 30 µW/µm²; 20x LWD objective, NA 0.6 | 5 s (Co), 0.7 s (Co on alumina, higher yield); 15 s snapshots | Linkam CCR1000 (about 80 cm3, lid with window) | SWCNT (or thin MWCNT) on Co and Co/alumina | background rises steeply with T; "Above 875°C the blackbody makes it very difficult to identify the G band baseline" | thesis full text (OA); JPCC paper not read |
| R17 | Bock et al., Appl. Phys. Lett. | 2012 | G, D, 2D and reflection vs time; three growth phases | optimum about 750 °C; hot spot above 700 °C | 532 nm CW, 1 µm spot; growth at 70 to 180 mW (threshold 70 mW); Raman at 10 mW | 2 s | Laser-induced CVD in a vacuum chamber with viewports; 50x LWD objective; top-down; cold wall | MWCNT forest rings on Fe/Al2O3 on fused silica | at 170 mW and above the Raman signal at the center "is saturated by black body radiation (>700 °C)" | full text (author copy) |
| R18 | Labbaye et al., Appl. Phys. Lett. | 2014 | In situ Raman of VA-MWCNT growth in PECVD; an "alternating" method; NEXAFS ex situ as a check | not in abstract ("high ... process temperature") | not in abstract ("portable and highly sensitive" setup) | not in abstract | PECVD reactor; "huge working distance" | VA-MWCNT | plasma conditions handled by the alternating method | abstract-only (OSTI record) |
| R19 | Reinhold-López et al., Procedia Eng. | 2015 | Solid-phase D, G and D/G plus gas-phase composition and temperature, all by Raman, vs time | not in abstract | not in abstract | not in abstract | Cold-wall CCVD reactor | CNT from Fe nanoparticles, acetylene | none in abstract | abstract-only (OA PDF returned 403) |
| R20 | Dee, MIT PhD thesis, chapter 5 | 2020 | G/D and loss of the Si peak vs time during forest growth | readable to 650 °C (675 °C with a smaller shield hole, at lower SNR); growths at 650 °C | 532 nm; B&W Tek custom probe (NA 0.22, about 100 µm spot); laser up to 495 mW, 60 to 80 % used | "a few seconds" | Cold wall: Si heater inside a flat rectangular borosilicate tube; probe outside at 10 mm WD, 2 mm above the tube; steel radiation shield with a hole; black PLA cap; two fans | CNT forests (Fe catalyst; C2H4 or C2H2) | above 600 °C the glow curves the spectra up and saturates the detector; probe rated to 80 °C; saturation 132 s into a growth; "the temperature limit with this radiation shield is 650 °C" | full text (OA, MIT DSpace) |
| R21 | Geohegan et al., Appl. Phys. Lett.; ORNL page | 2003 | Forest height from time-resolved reflectivity (not Raman) | 565 to 750 °C | HeNe | continuous | Hot-wall tube furnace; substrate vertical; beam in and out through the furnace's front window | VA-MWCNT | fringes cover only the first few µm of growth | abstract-only plus ORNL web page |
| R29 | Puretzky, Geohegan, Jesse, Ivanov, Eres, Appl. Phys. A | 2005 | Forest growth kinetics from time-resolved reflectivity (not Raman), fit with a rate-equation model (carbon formation and diffusion on the catalyst, growth, catalyst overcoating) | not read | HeNe | continuous | Hot-wall tube furnace, as R21 | VA-MWCNT arrays | none in the snippets read | search snippets only (added at Sterling's mention of Puretzky; no Puretzky in-situ Raman of forest growth turned up) |
| **C** | **High-temperature Raman beyond CNTs** | | | | | | | | | |
| R22 | Simon et al., J. Raman Spectrosc. | 2003 | Raman with thermal emission removed by pulsed excitation and gating (Pockels cell or ICCD) | spectra "in the 2000°C range" | pulsed; details not in abstract | not in abstract | not in abstract | alumina, zirconia | needs a pulsed laser and a gated detector | abstract-only |
| R23 | Osipov, Pure Appl. Chem. | 2019 | Review of high-T Raman of melts; emphasis on time-resolved filtering of thermal radiation | melts | not in abstract | not in abstract | not in abstract | oxide melts | none in abstract | abstract-only |
| R24 | Montagnac et al., Carbon | 2013 | UV Raman of graphite | to 2700 K (title) | UV; wavelength not read | unknown | unknown | graphite | unknown | bibliographic record only |
| R25 | Zhang et al., IEEE Trans. Instrum. Meas. 2023; J. Lightwave Technol. 2023 | 2023 | Fiber-optic Raman probe with an external telescope that extends its WD; glass, slag, mold flux | up to 1400 °C | not in abstract | not in abstract | remote probe outside the hot zone | oxide glasses and fluxes | none in abstract | abstract-only |
| **D** | **Commercial heated cells** | | | | | | | | | |
| R26 | Linkam CCR1000 catalyst cell reactor | current | Hot-wall crucible, gas flows through the sample | ambient to 1000 °C; up to 200 °C/min; 5 bar max | n/a | n/a | quartz window (thickness not stated); objective WD at least 8.0 mm; 1/16 in. gas connectors; water-cooled body | sample 5.9 mm diameter, 6 mm internal height | hydrogen allowed (the TS brochure sends hydrogen users to the CCR1000); the cell R15 and R16 used | vendor page |
| R27 | Linkam TS1000, TS1200, TS1500 | current | Heating stages | 1000, 1200, 1500 °C; 1 to 200 °C/min | n/a | n/a | large-diameter quartz lid window, water-cooled; objective WD at least 7.1 mm (TS1000), 8.6 mm (TS1200), 6.1 mm (TS1500; 9 mm with the 6 mm cup); 1.7 mm light aperture; inert-gas purge; vacuum option | cups 17 x 3 mm (TS1000), 10 x 5 mm (TS1200), 7 x 3 or 7 x 6 mm (TS1500) | "hydrogen gas cannot be used"; a filter or polarizer is advised "due to the light radiated from heating element at temperatures above 800°C" | vendor brochure (distributor copy) |
| R28 | Harrick Raman Microscope Reaction Chamber (Specac, HRHVC-MRA-XXX) | datasheet Nov 2025 | Reaction chamber for Raman microscopes | ambient to 910 °C (under vacuum) | n/a | n/a | 180° backscatter; flat 13 mm diameter x 2 mm SiO2 window (Al2O3 option); 8 mm optical aperture; 316 stainless steel; gas over or through the bed; WD not stated | powders | maximum T given only under vacuum; pressure printed as 10^-6 torr to 25.8 ktorr | vendor datasheet |

Not in the table: Instec (no datasheet for a 1000 °C-class stage was found), Kaiser, MarqMetrix and
other process Raman probes (no high-temperature rating found; R20's commercial probe was rated to 80 °C),
and HORIBA's environmental stages (seen only in a search summary).

## Lessons for our design

1. **At 725 to 775 °C the bands survive; glow, not Raman yield, sets the limit.** CW 532 nm with a CCD
   read G and D at 725 °C with only a faint blackbody tail (R15), across 700 to 875 °C (R16), and on
   forests near 750 °C (R17). The glow hid the G baseline above about 875 °C in a small hot-wall cell
   (R16), but already at 600 to 650 °C when a probe collected light from a large hot heater (R20). Our
   window is inside the demonstrated range for small-hot-area setups and outside it for the one
   probe-through-a-wall forest setup.
2. **The background scales with the hot area the collection optics see.** Weis saw no blackbody at 630
   to 670 °C because only a micrometer-wide heater was hot (R9). Dee's probe saw a large Si heater and
   saturated above 600 °C; a smaller shield hole cut the glow but also the signal (R20). Linkam warns of
   heater glow above 800 °C (R27). In option C everything in view (forest, carrier, tube wall) is at 725
   to 775 °C, so the collected field has to be matched to the laser-lit strip (slit- or fiber-matched
   imaging, a confocal stop, baffles). The line-focus placements in `params.yaml` (collected strip about
   twice the line width) follow this; the round-spot probe case (a 2.2 mm field around a 0.4 mm spot) is
   close to R20's failure mode.
3. **Short frames, summed in software.** Every row that reports timing used 0.7 to 15 s per spectrum
   (R2, R5, R6, R7, R15, R16, R17, R20). Dee found that longer exposures or more power saturated the
   detector on glow, and that averaging several spectra per point did not significantly improve the
   signal-to-noise while slowing each point (R20). Summing short frames is still how to stay below
   saturation, but its benefit has to be measured, not assumed. The detector's full well and the frame
   length, not read noise, decide what can be tracked at 750 °C.
4. **Keep the laser power density on the forest at or below tens of µW/µm².** Finnie defocused 0.3 W to
   about 100 µm (about 30 µW/µm²) because 12 mW/µm² ignites forests in air (R15). Weis saw amorphous
   carbon deposited under a spot below 1 mW/µm² during growth (R9); Bock grew forests with the laser
   alone above 70 mW in a 1 µm spot (R17); ARES uses the laser as its heater (R2). For scale, 50 mW
   spread over a 2 mm long line with a 30 µm half-width is below 1 µW/µm², tens of times under
   Finnie's level. Compare growth under and away from the beam, as
   Weis did along the heater (R9).
5. **ARES's growth-rate signal does not transfer to a millimeter forest as is.** ARES reads the G area
   growing with yield in a thin SWCNT film on a pillar top, normalized by laser power, the Bose factor
   and a Si reference (R2, R5). A forest becomes optically thick early: Dee used the disappearance of
   the Si peak as the sign of "substantial thickness" (R20). After that a top-down beam sees only the
   top surface (our inference; no row measured it). For a forest, rate should come from the camera's
   height, and Raman should report a fixed slice. A side view does this, sampling material of known age
   as it moves up through the line. No row did that.
6. **Plan for G, D and 2D at temperature; leave RBMs and diameter to post-growth Raman.** RBMs are much
   weaker at growth temperature (R15), and ARES itself fitted RBMs on room-temperature post-scans (R6).
   G/D, band widths and positions (temperature, strain) are what in-situ spectra have delivered (R2, R15
   to R17, R20).
7. **Window and probe hardware.** Every commercial cell views through quartz or fused silica at 6 to
   10 mm with water-cooled bodies (R26 to R28). Dee chose a flat tube face to avoid the lens effect of a
   round tube, and needed fans, a thermocouple and radiation shields because his probe, 2 mm from the hot
   wall, was rated to 80 °C (R20). Option C's flat fused windows and a head well back from the furnace
   avoid the heat problem. The cost is a lower collection NA than any row here, so the signal budget
   (`snr.py`) has to carry it.
8. **Fallbacks if glow still dominates:** pulsed excitation with gated detection (to about 2000 °C on
   ceramics, R22; reviewed in R23), UV excitation (graphite to 2700 K, R24), or a telescope-extended
   fiber probe outside the hot zone (1400 °C, R25). Each adds a pulsed laser and an ICCD, or a UV
   system. The CW precedents at 725 to 875 °C (R15 to R17) suggest spatial filtering is enough at our
   temperatures, so these stay as fallbacks.
9. **A cheap proof of concept before buying anything:** a Linkam CCR1000 (1000 °C, hydrogen allowed,
   quartz window, 6 mm internal height; R26) or a TS1000 (inert gas only; R27) under an ordinary Raman
   microscope can hold a piece of our forest at 725 to 775 °C. It would measure the forest's own glow, G/D
   at temperature and laser heating with no new hardware (draft any request for Sterling; contact no one).
10. **Side-view Raman during forest growth has no precedent in what we searched.** No in-situ Raman
    inside a full-size hot-wall tube furnace turned up either. The nearest are the CCR1000 mini hot-wall
    cell (R15, R16) and ORNL's reflectivity through a tube furnace's window (R21). Ex-situ Raman along a
    forest's side wall is routine (Dee measured G/D at mid-height ex situ, R20). The side view is both a
    risk (nobody has shown it) and a candidate answer to Rob's question. Claim it as "not found in the
    literature searched", never as "the first".

## How this was searched (2026-12-17, about 60 minutes)

- Crossref `works/<doi>` for every DOI below; Crossref `query.bibliographic` for Chiashi 2004, Picher
  2010 and 2012, Li-Pook-Than 2010, Dittmer 2008, Simon 2003, Montagnac 2013, Osipov 2019, Zhang 2023.
- OpenAlex `search=` for: in situ Raman vertically aligned carbon nanotube growth; in situ Raman carbon
  nanotube forest growth; operando Raman carbon nanotube chemical vapor deposition; real-time Raman
  carbon nanotube array growth kinetics; autonomous research system ARES carbon nanotube; in situ Raman
  spectroscopy carbon nanotube growth furnace. OpenAlex abstracts and open-access locations for each DOI;
  Semantic Scholar for missing abstracts and open copies.
- Web search: in situ Raman forest growth and G band; Labbaye 2014; Dee 2020 thesis; side-view, sidewall
  or cross-section in situ Raman of a forest (nothing found); in situ Raman in a hot-wall tube furnace
  (nothing found); Picher and Linkam; Linkam CCR1000, TS1500 and Instec specifications; Harrick Raman
  chamber; time-gated high-temperature Raman; high-temperature process Raman probes.
- Blocked (not retried through the lab Pi): HAL and theses.hal.science (bot check), the Montpellier lab's
  PDFs, DTIC ADA621204, ScienceDirect PDF (Reinhold-López), Wiley PDF (Simon), De Gruyter (Osipov). No
  Edison run; no Google Scholar. Downloads stayed in `/tmp`; nothing copyrighted is committed.

## Sources

R1 Nikolaev P. et al., ACS Nano 8, 10214 (2014), [10.1021/nn503347a](https://doi.org/10.1021/nn503347a).
R2 Nikolaev P. et al., npj Comput. Mater. 2, 16031 (2016), [10.1038/npjcompumats.2016.31](https://doi.org/10.1038/npjcompumats.2016.31).
R3 Rao R. et al., Nat. Mater. 11, 213 (2012), [10.1038/nmat3231](https://doi.org/10.1038/nmat3231).
R4 Rao R. et al., ACS Nano 7, 1100 (2013), [10.1021/nn304064u](https://doi.org/10.1021/nn304064u).
R5 Chang J. et al., Sci. Rep. 10, 9040 (2020), [10.1038/s41598-020-64397-3](https://doi.org/10.1038/s41598-020-64397-3).
R6 Rao R. et al., npj Comput. Mater. 7, 157 (2021), [10.1038/s41524-021-00629-y](https://doi.org/10.1038/s41524-021-00629-y).
R7 Chiashi S. et al., Chem. Phys. Lett. 386, 89 (2004), [10.1016/j.cplett.2003.12.126](https://doi.org/10.1016/j.cplett.2003.12.126).
R8 Kaminska K. et al., Nanotechnology 18, 165707 (2007), [10.1088/0957-4484/18/16/165707](https://doi.org/10.1088/0957-4484/18/16/165707).
R9 Dittmer S. et al., Chem. Phys. Lett. 457, 206 (2008), [10.1016/j.cplett.2008.04.008](https://doi.org/10.1016/j.cplett.2008.04.008); Ek Weis J., PhD thesis, University of Edinburgh (2011), [hdl 1842/5786](https://era.ed.ac.uk/handle/1842/5786).
R10 Picher M. et al., Nano Lett. 9, 542 (2009), [10.1021/nl802661z](https://doi.org/10.1021/nl802661z).
R11 Picher M., Anglaret E., Jourdain V., Diam. Relat. Mater. 19, 581 (2010), [10.1016/j.diamond.2009.12.003](https://doi.org/10.1016/j.diamond.2009.12.003).
R12 Picher M. et al., ACS Nano 5, 2118 (2011), [10.1021/nn1033086](https://doi.org/10.1021/nn1033086).
R13 Picher M. et al., Carbon 50, 2407 (2012), [10.1016/j.carbon.2012.01.055](https://doi.org/10.1016/j.carbon.2012.01.055).
R14 Navas H. et al., ACS Nano 11, 3081 (2017), [10.1021/acsnano.7b00077](https://doi.org/10.1021/acsnano.7b00077).
R15 Finnie P., Li-Pook-Than A., Lefebvre J., Nano Res. 2, 783 (2009), [10.1007/s12274-009-9076-x](https://doi.org/10.1007/s12274-009-9076-x).
R16 Li-Pook-Than A., Lefebvre J., Finnie P., J. Phys. Chem. C 114, 11018 (2010), [10.1021/jp912056x](https://doi.org/10.1021/jp912056x); Li-Pook-Than A., MSc thesis, University of Ottawa (2010), [10.20381/ruor-19300](https://doi.org/10.20381/ruor-19300).
R17 Bock M. C. D. et al., Appl. Phys. Lett. 100, 013112 (2012), [10.1063/1.3670328](https://doi.org/10.1063/1.3670328).
R18 Labbaye T. et al., Appl. Phys. Lett. 105, 213109 (2014), [10.1063/1.4902915](https://doi.org/10.1063/1.4902915).
R19 Reinhold-López K. et al., Procedia Eng. 102, 190 (2015), [10.1016/j.proeng.2015.01.126](https://doi.org/10.1016/j.proeng.2015.01.126).
R20 Dee N. T., PhD thesis, MIT (2020), [hdl 1721.1/125479](https://hdl.handle.net/1721.1/125479).
R21 Geohegan D. B. et al., Appl. Phys. Lett. 83, 1851 (2003), [10.1063/1.1605793](https://doi.org/10.1063/1.1605793); [ORNL page](https://web.ornl.gov/~geohegandb/insitucvd.html).
R22 Simon P. et al., J. Raman Spectrosc. 34, 497 (2003), [10.1002/jrs.1020](https://doi.org/10.1002/jrs.1020).
R23 Osipov A. A., Pure Appl. Chem. 91, 1749 (2019), [10.1515/pac-2019-0115](https://doi.org/10.1515/pac-2019-0115).
R24 Montagnac G. et al., Carbon 54, 68 (2013), [10.1016/j.carbon.2012.11.004](https://doi.org/10.1016/j.carbon.2012.11.004).
R25 Zhang B. et al., IEEE Trans. Instrum. Meas. 72 (2023), [10.1109/TIM.2023.3244238](https://doi.org/10.1109/TIM.2023.3244238); Zhang B. et al., J. Lightwave Technol. 41, 4419 (2023), [10.1109/JLT.2023.3239428](https://doi.org/10.1109/JLT.2023.3239428).
R26 Linkam, [CCR1000 specifications](https://linkamscientific.squarespace.com/ccr1000-specifications) (read 2026-12-17).
R27 Linkam, TS1500, TS1200 and TS1000 systems brochure, [distributor copy](https://spegroup.ru/upload/wikifiles/370365.pdf) (read 2026-12-17).
R28 Specac, [Raman Microscope Reaction Chamber datasheet](https://specac.com/wp-content/uploads/2026/05/Raman-Microscope-Reaction-Chamber_.pdf) (read 2026-12-17).
