# Mechanical testing of CNT forests: literature review for the in-situ mechanics module

Prepared 2026-12-09 for the autonomous CNT growth instrument (NSF MRI). Manual searches only: Edison
was unavailable this session (the API key returned 403), and Google Scholar was not used (it needs
the lab Pi). Queries, engines, dates and hit counts are in [`sources.md`](sources.md); every key below
is in [`references.bib`](references.bib) with a resolved DOI.

**Tags.** `verified-full-text`: an open-access copy (repository, OSTI, arXiv, PMC) was read for the
stated claim. `abstract-only`: only the abstract was read (OpenAlex, PubMed, Semantic Scholar, arXiv
or an abstract listing). `metadata-only`: neither was reachable, so the paper is cited for its title
claim and no numbers are taken from it. Theses without DOIs are cited by repository link and are not
in the bib. Numbers marked "(our arithmetic)" are computed here from the cited values for sizing and
are not in the papers.

## Short answers

1. **In-reactor force on a growing forest has precedent; in-reactor indentation does not, as far as
   these searches reach.** Dee et al. built a cold-wall CVD reactor with a quartz-rod probe on a load
   cell and an electromagnetic actuator under force feedback, and held 0.1 to 10 g (1.2 to 125 kPa)
   on 1 mm forests from the start of growth to termination [Dee2019, verified-full-text]. Hart and
   Slocum grew forests under dead weights [HartSlocum2006, abstract-only]. No report was found of a
   tip smaller than the forest indenting it, or of stiffness or damping being measured, during growth.
2. As-grown CVD forests are soft: about 0.25 MPa in compression [Tong2008, abstract-only] to tens
   of MPa effective modulus in pull-off tests [Kaiser2021, abstract-only]; dense non-catalytic brushes reach
   about 17 GPa [Pathak2009, verified-full-text].
3. Buckling starts early and at the base: about 2% strain near the bottom of a 600 um array
   [Maschmann2011sem, abstract-only]; 5% local principal strain in DIC maps [Maschmann2012dic,
   abstract-only]; sequence set by the density gradient [Pathak2013density, abstract-only].
4. Recovery and dissipation depend on rate and morphology: near 100% recovery at 0.04/s and less at
   slow rates [Pathak2012, abstract-only]; 22 to 40% versus about 80% between morphologies
   [Pathak2013morph, verified-full-text]; no fatigue failure in 500,000 cycles [Suhr2007,
   abstract-only].
5. Growth conditions shown to change mechanics: hydrogen fraction [Raney2011, abstract-only], fixed
   versus floating catalyst [Yaglioglu2012, abstract-only], load during growth [Dee2019,
   verified-full-text], a constraining film during growth (6.6x modulus) [Su2017, abstract-only] and
   post-growth hold in hydrocarbon (array modulus 6 to 47 MPa in 10 min) [Kaiser2021, abstract-only].
6. Forces at the catalyst are estimated at about 10 nN per particle [BedewyHart2013, as
   summarized in Dee2019, verified-full-text], 25 to 51 nN per tube [Han2008, abstract-only] and up
   to hundreds of nN in simulations [Hajilounezhad2019, abstract-only]; measured
   collective force output is about 0.16 nN per CNT [HartSlocum2006, abstract-only].
7. Infiltration moves modulus across three to four decades: BYU CI-CNT from about 20 MPa to 168 MPa
   with 0 to 30 s of infiltration [Roberts2026, verified-full-text] up to 4 to 20 GPa for long
   infiltrations (BYU theses); ALD alumina 14 MPa to 20 GPa [BrielandShoultz2014, abstract-only];
   a-SiC to 125 GPa [Poelma2014, verified-full-text].
8. Forests grow on stainless steel with or without added catalyst [Masarapu2007; Stevens2018, both
   abstract-only; Roumeli2019, verified-full-text], but CI-CNT growth carburizes 316L [Bowden2023,
   abstract-only], so the substrate changes too.
9. No bending or vibrating-reed test was found that separated a forest layer's modulus or loss factor
   from its metal substrate; the 2023 review of forests on metal foils covers only tribology under
   "Mechanical" [Moyer2023, verified-full-text].
10. Environment matters but is thinly measured: adsorbed water can exceed 200% of the dry array mass
   in ambient air [Stein2014, abstract-only]; liquids densify forests [Futaba2006; Tawfick2013,
   abstract-only]; heating lowers the modulus of one interconnected CNT material from 640 MPa at room
   temperature to 150 MPa at 750 C in vacuum [Bhowmick2019, verified-full-text], while a random
   network of long CNTs is temperature-invariant [Xu2010, abstract-only]. No study compared the same forest in
   the reactor, after cooling and after air exposure.

## Measured forest mechanics

| Paper | Forest | Test and tip | Force and displacement | Result | Instrument | Tag |
|---|---|---|---|---|---|---|
| [Tong2008] | MWCNT, 15 to 500 um tall, "dense" | uniaxial compression | not in abstract | E about 0.25 MPa, height-independent | optically probed precision-loading platform | abstract-only |
| [Pathak2009] | non-catalytic brush from SiC, 200 nm thick, about 0.95 g/cm3 | spherical indentation, radii 1, 5, 13.5 um; nanoDMA | buckling at about 0.02 mN | E about 17 GPa; buckling stress about 0.3 GPa; viscoelastic | MTS nanoindenter with nanoDMA | verified-full-text |
| [Maschmann2011sem] | 7.5 um and 600 um arrays | nanoindentation | not in abstract | short array buckles as Euler column; tall array buckles at base near 2% strain, at top above 5% | in situ SEM indenter | abstract-only |
| [Maschmann2012dic] | columns of varied aspect ratio | compression plus DIC | not in abstract | buckling starts at 5% local principal strain for all columns | in situ SEM | abstract-only |
| [Hutchens2010] | 50 um diameter bundles | uniaxial compression | not in abstract | periodic buckles nucleate at surface, bottom to top; storage and loss stiffness | in situ SEM | abstract-only |
| [Pathak2012] | VACNT bundles | uniaxial compression, 4e-4 to 4e-2 per s | not in abstract | near 100% recovery at fast rate; 6x modulus after densification; hysteresis | in situ SEM | abstract-only |
| [Pathak2013morph] | two VACNT film morphologies, top 290 um tortuous in one | flat punch | up to 70 um displacement | recovery 22 to 40% versus about 80% | in situ SEM | verified-full-text |
| [Suhr2007] | long MWCNT arrays | cyclic compression | high strain amplitudes | no fatigue failure in 500,000 cycles; preconditioning, relaxation | not in abstract | abstract-only |
| [Kaiser2021] | mm-scale arrays | tensile pull-off | not in abstract | adhesion 40 to 285 kPa and array modulus 6 to 47 MPa within 10 min after termination | not in abstract | abstract-only |
| [Su2017] | VACNT grown under anchored graphene | nanoindentation | not in abstract | Er 23.8 MPa and H 912 kPa (6.6x and 5.2x) | nanoindentation system | abstract-only |
| [Dee2019] | up to about 1000 um, 1 mm diameter, 7e8 to 2e10 CNT/cm2 | constant-force compression during growth, quartz rod over whole forest | 0.1 to 10 g (1 to 98 mN by our arithmetic), 1.2 to 125 kPa; full growth height | kinetics unchanged below 0.7 g; densified, tortuous switch at 8.7 to 50 kPa; tangled throughout at 64 to 125 kPa | custom cold-wall CVD, load cell, electromagnetic actuator, optical encoder | verified-full-text |
| [Bhowmick2019] | interconnected 3D CNT structure (not a forest) | in situ compression, RT to 750 C | not extracted | E 640 MPa at RT, 530 at 300 C, 300 at 600 to 700 C, 150 at 750 C | high-temperature nanomechanical stage in SEM, high vacuum | verified-full-text |
| [Roberts2026] | freestanding BYU CNT microelectrodes, infiltrated 0, 15, 30 s at 900 C | dual-deflection bending | small deflections (not extracted) | 19.6, 67.7, 168 MPa (range 3.9 MPa to 1.7 GPa) | custom micromechanical test | verified-full-text |
| [Poelma2014] | pillars, aspect ratio up to 1:10, a-SiC 21.4 nm | flat punch | not extracted | strength below 1 MPa to 1.8 GPa; E to 125 GPa | nanoindenter | verified-full-text |

Not tabulated because no numbers were reachable here: Berkovich indentation of forests [Qi2003,
metadata-only], large-displacement indentation [Lu2012, metadata-only] and super-compressible films
[Cao2005, abstract-only, no numbers in abstract].

**Sizing (our arithmetic).** Over a 100 um diameter flat punch, 10 kPa is 79 uN and 1 MPa is 7.9 mN;
over Dee's 1 mm forests, 125 kPa is 98 mN. Flat-punch contact stiffness 2Ea (a = 50 um) runs from
about 100 N/m for E = 1 MPa to 2 MN/m for E = 20 GPa, so one load frame cannot test as-grown and
fully infiltrated material with the same tip unless its stiffness is far above 2 MN/m. Buckling at 2
to 5% strain means a 500 um forest buckles after 10 to 25 um, so elastic data need sub-micron
displacement resolution. Forests grew at 0.19 to 0.25 um/s in Dee's reactor [Dee2019] and
slowed from 50 nm/s to zero over 150 s in ESEM growth [Surya2024], and Dee measured 0.08 um/s of
apparent probe motion from thermal expansion early in the run [Dee2019, verified-full-text],
the same order as growth: drift must be measured, not assumed.

## 1. Forest mechanics

Forests ("turfs", "arrays", "brushes", "foams") behave as anisotropic open-cell foams whose response
is set by density, tortuosity and their gradients with height. Uniaxial compression shows a short
elastic section, a sloped plateau with buckles and densification [Pathak2012, abstract-only].
Buckles form bottom to top, nucleating at the surface and spreading laterally [Hutchens2010,
abstract-only], when density is lowest at the base [Pathak2013density, abstract-only]. Buckling of
bonded turfs is controlled by height and effective modulus, not aspect ratio [Zbib2008,
abstract-only], and Tong et al. found a height-independent modulus of about 0.25 MPa for 15 to 500
um arrays [Tong2008, abstract-only]. Rate matters: faster compression gives more recovery
[Pathak2012, abstract-only]. Much of the quantitative work cited here used flat punches on
micropillars in an SEM (Greer, Pathak, Maschmann groups) or spherical tips and nanoDMA on dense
brushes [Pathak2009, verified-full-text]. Lu et al. extended indentation to large displacements
[Lu2012, metadata-only]. Temperature invariance from -140 to 600 C was shown for a random network of
long interconnected CNTs from the Futaba and Hata group, not for an aligned forest [Xu2010,
abstract-only]. The ESEM growth paper quotes forest moduli of 1 to 100 MPa [Surya2024,
verified-full-text].

## 2. Growth conditions and mechanics

- **Hydrogen.** Less hydrogen in floating-catalyst growth gave denser, stiffer arrays with higher
  peak stress and more dissipation; height and recovery did not change [Raney2011, abstract-only].
- **Catalyst route and diameter.** Floating-catalyst forests (large diameter, dense) were stiffer and
  more elastic than fixed-catalyst forests, which deformed plastically [Yaglioglu2012,
  abstract-only].
- **Density gradient from growth kinetics** sets where and in what order a forest buckles
  [Pathak2013density, abstract-only]; mechanical coupling limits density and quality during growth
  [BedewyHart2013, abstract-only].
- **Load and constraint during growth.** Below 0.7 g (7.5 kPa or less) height kinetics did not change;
  8.7 to 50 kPa caused a mid-growth switch to a densified, tortuous state; 64 to 125 kPa gave a
  tangled forest throughout; CNTs grown under any load were kinked, with no clear dependence of defect
  count on load; a 100-fold force increase cut the average CNT lengthening rate 4-fold [Dee2019,
  verified-full-text]. A graphene film anchored over the catalyst raised Er 6.6x
  [Su2017, abstract-only].
- **Post-growth hold.** Ten minutes in hydrocarbon after termination raised array modulus from about
  6 to 47 MPa and adhesion from about 40 to 285 kPa [Kaiser2021, abstract-only].
- **Substrate.** Steel composition and roughness changed CNT alignment and hence mechanics, with the
  same structure-property relations as on Si [Roumeli2019, verified-full-text].
- **Catalyst thickness and infiltration conditions** (BYU): see section 4.
- **Water and growth temperature:** no paper found here that varied either and measured forest
  mechanics directly. Muroga et al. found water vapor and hydrogen the most informative gas
  variables for growth curves, but density and G/D were not predictable from height kinetics
  [Muroga2026, abstract-only].

## 3. Mechanics during growth

**Applied force in the reactor.** Hart and Slocum placed weights on the catalyst substrate before
growth; thickness and alignment fell with pressure, CNTs grown under load had structural faults, and
the average force output was about 0.16 nN per CNT [HartSlocum2006, abstract-only]. Their MIT patent
(US 8,372,470, Hart, Slocum and van Laake, filed 2006) describes controlled forces on growing
nanostructures with electrical, optical and laser-displacement monitoring; the part of the page read
here describes no sensor that measures stiffness (claims not read). Dee et al. then built the
closest precedent [Dee2019, verified-full-text]: a cold-wall reactor in which a quartz rod on a load
cell and electromagnetic actuator sits on the catalyst before heating, an optical encoder tracks its
position, and feedback holds a set force while the forest pushes the probe up. They also changed the
load mid-growth (rate and alignment responded within the run), held the probe at fixed position and
saw periodic load spikes, and ran a high-temperature compression test after growth whose collapse
stress matched that during growth (Fig. S7; supporting information not read). Two cautions for our
design come from that paper: the probe had to cover the catalyst during annealing to keep it hot in
the cold-wall geometry, and thermal expansion moved the stage at a rate similar to growth. The
precursor theses are Dee's MIT SM thesis ("Force-modulated growth of carbon nanotube forests", 2015,
[hdl.handle.net/1721.1/101328](http://hdl.handle.net/1721.1/101328); forces as small as 0.1 nN per
CNT slowed growth, abstract-only) and Bedewy's Michigan thesis (2014,
[hdl.handle.net/2027.42/107179](https://hdl.handle.net/2027.42/107179), abstract-only).

**Intrinsic forces and models.** Han et al. modeled termination as mechanical coupling at the top
surface, with threshold forces of 25 to 51 nN per tube [Han2008, abstract-only]. Finite-element
growth models from the Maschmann group put hundreds of nN (GPa-scale stresses) on catalysts of tubes
growing 10% faster or slower than average, reduced about tenfold when growth rate responds to force
[Hajilounezhad2019, abstract-only; Maschmann2015, metadata-only], and image-based learning on
simulated forests predicts stiffness and buckling load [Hajilounezhad2021, abstract-only].

**Imaging and other in-situ channels.** In-situ ESEM growth (625 C, 10 Pa C2H2, thin-film heaters)
showed DIC strain that does not change after liftoff, delamination at both catalyst interfaces at
temperature, and an estimated 10 nN needed to detach a CNT [Surya2024, verified-full-text]. Its map of
in-situ methods (TEM, SEM, laser reflectivity, video, SAXS) lists no mechanical probe. Growth-rate
mismatch has been used to bend forests on purpose [DeVolder2014, abstract-only], and BYU found that
circumferential compression on concave substrates produces buckling defects [Morco2022,
abstract-only]. Patterned forests lose verticality during growth by footprint and height, not
aspect ratio alone [Simsek2026, abstract-only]. The only resonant-cantilever precedent found is CNT growth on a heated AFM cantilever
whose resonance fell from 119.10 to 118.23 kHz, used to weigh the CNTs (1.4e-14 kg), not to measure
stiffness [Sunden2006, abstract-only]. No substrate-curvature (wafer bow) measurement during forest
growth was found. Closed-loop sensing and intervention during growth has been shown electrically for
horizontal SWCNT arrays [Liu2021, abstract-only]. The Missouri group (Maschmann, Calyam) is
building automation around in-situ SEM images: tracking pillar growth kinematics
[Safavigerdini2025, abstract-only], reinforcement learning on simulated growth [Pandey2021,
abstract-only], LLM-guided closed-loop growth [Roy2025, abstract-only] and physics-informed
networks for growth and mechanics [Reinhard2026, metadata-only]. None of these abstracts reports a
mechanical measurement during growth.

**Answer.** A forest has been force-probed inside the reactor during growth [Dee2019]. Nobody in these
results has indented a growing forest with a tip smaller than the forest, retracted, and repeated, or
measured its stiffness, damping or recovery as growth proceeds.

## 4. Infiltration

**BYU.** Hutchison et al. infiltrated patterned forests with silicon and silicon nitride; modulus was
dominated by the filler while the composite stayed conductive [Hutchison2010, abstract-only]. Carbon
infiltration (CI-CNT) cantilevers reached fracture strain up to 2.48% at 10 nm Fe and 30 min
infiltration [Fazio2011, abstract-only]; Fazio's thesis gives moduli of 5.4 and 4.1 GPa for 7 and
10 nm Fe and a shear modulus of about 5 GPa (2012, BYU ScholarsArchive, abstract-only). Hanna et al.
measured transverse and parallel properties: failure strain up to 2.48% transverse, force relaxation
of 3.72% on the first test and 1.23% after, and 8.17% strain in three-point bending parallel to the
tubes [Hanna2014, abstract-only]. Sypherd's thesis found the best modulus and strength (20.4 GPa,
289.8 MPa) at 850 C for 150 min with 311 sccm hydrogen, poor results at 800 C, and carbon capping
that stops infiltration at 900 to 950 C ([BYU ETD 8733](https://scholarsarchive.byu.edu/cgi/viewcontent.cgi?article=8733&context=etd),
abstract-only). Snow's thesis models capped beams as a graphitic shell over near-zero-stiffness
uninfiltrated core ([BYU ETD 10225](https://scholarsarchive.byu.edu/cgi/viewcontent.cgi?article=10225&context=etd),
abstract-only). Roberts et al. resolved the low end: 19.6, 67.7 and 168 MPa after 0, 15 and 30 s at
900 C [Roberts2026, verified-full-text]. No BYU nanoindentation of CI-CNT was found; the BYU data are
cantilever, torsion, three-point and dual-deflection bending.

**ALD and SiC.** ALD coatings tuned modulus from about 14 MPa to 20 GPa and strength from 0.8 MPa to
0.16 GPa [BrielandShoultz2014, abstract-only]. A 10 nm alumina coat raised stiffness 4x (flat punch)
and 14x (Berkovich); 100 ALD cycles fractured coating and tubes [Abadi2013coat, abstract-only].
Coating the top can drive buckling-induced delamination from the substrate [Abadi2013delam,
abstract-only]. Amorphous SiC (21.4 nm) on 1:10 pillars raised strength from below 1 MPa to 1.8 GPa
and modulus to 125 GPa, with new "bamboo" and brittle failure modes [Poelma2014, verified-full-text].

## 5. Forests on stainless steel and metal foils

Aligned MWCNTs grew on Inconel 600 by vapor-phase catalyst and were well anchored [Talapatra2006,
abstract-only]. On 304 stainless steel, chemical treatment that enriches iron oxides over the passive
chromium oxide controls density and alignment [Masarapu2007, abstract-only]. The 2023 review reports
growth on stainless steel with no added catalyst after etching and heat treatment, best coverage on
untreated 316, alumina barrier layers for catalyst stacks (thinner after ion-beam pretreatment), and
Al laminated on steel to reach 810 C [Moyer2023, verified-full-text; Hashempour2013, metadata-only].
Roumeli et al. air-annealed four steels 30 min at 827 C, grew floating-catalyst forests (ferrocene in
toluene, Ar, 827 C), and ran cyclic compression and a custom scratch adhesion test; they note that
the mechanics of forests on metals "have not yet been thoroughly investigated" [Roumeli2019,
verified-full-text]. At BYU, CI-CNT grows directly on 316L without added catalyst [Stevens2018,
abstract-only], adhesion on air-oxidized 316L (700 to 800 C, ethylene) is being measured by Instron
pull tests [Michas2025, abstract-only], growth mechanisms on oxidized 316L are published
[Hancock2025, metadata-only], and the CI-CNT process carburizes and sensitizes 316L [Bowden2023,
abstract-only].

**Bending or vibrating-reed tests.** Koratkar et al. proposed CNT films as damping coatings on metal
structures [Koratkar2002, abstract-only], and a review covers damping in CNT assemblies [Zhao2018,
abstract-only]. No paper here grew a forest on a foil or beam and used bending or resonance to
separate the layer's modulus or loss factor from the substrate's. A web-search summary pointed to a
2012 Carbon paper measuring cantilever resonance with and without a grown MWCNT film; it could not be
identified or verified and is listed as an open lead in `sources.md`. Because the steel carburizes
during growth [Bowden2023], any such test needs a control foil with the same thermal and gas history.

## 6. Environment and handling

Adsorbed water can add more than 200% of the dry array mass in ambient air, with a non-monotonic
dependence on packing [Stein2014, abstract-only], yet microtribology of a forest film found adhesion
and friction independent of humidity from 0 to 100% RH [Turq2005, abstract-only; a web-search
summary claimed the opposite, and the arXiv abstract was used instead]. Liquids zip forests into dense
solids [Futaba2006, abstract-only] and capillary shrinkage depends on how easily tubes slip
[Tawfick2013, abstract-only]; immersion in solvents changes forest mechanics reversibly [Abadi2014,
metadata-only]. CNTs start oxidizing above about 500 C in air, which is why Bhowmick et al. tested in
vacuum, where the modulus of their material fell from 640 to 150 MPa between room temperature and
750 C [Bhowmick2019, verified-full-text]; Xu et al. found the opposite (temperature invariance) for a
random CNT network [Xu2010, abstract-only]. The forest's history after termination (minutes in
hydrocarbon) changes modulus about 8x [Kaiser2021, abstract-only], and delamination occurs at
temperature during growth [Surya2024, verified-full-text]. So cooling, venting, air exposure and
transfer to an external indenter each change the sample, and no paper measured the same forest
before and after them.

## What is new here

**Has precedent:** force applied and height measured in the reactor during growth, with programmed
force changes [Dee2019; HartSlocum2006]; a compression test at temperature after growth (Dee2019, Fig.
S7); in-situ imaging of growth with strain mapping and automated tracking
[Surya2024; Safavigerdini2025]; high-temperature compression of CNT materials in an SEM
[Bhowmick2019]; mid-growth decisions from height curves for autonomous synthesis
[Muroga2026] and image- or simulation-driven closed-loop growth [Pandey2021; Roy2025], after the first closed-loop CNT growth robot, ARES, which learned to grow single-walled CNTs at targeted growth rates [Nikolaev2016, abstract-only]. Competing
autonomy efforts therefore exist (Futaba's group and the Missouri group); what their published
abstracts lack is a mechanical channel.

**No precedent found:** (1) indenting a growing forest with a tip smaller than the forest and
retracting, so the rest keeps growing unperturbed, at one or several sites; (2) stiffness, damping,
recovery or adhesion versus growth time at growth temperature; (3) the same measurement continued
through in-situ infiltration, which spans 20 MPa to 20 GPa at BYU; (4) one forest measured in the
reactor, after cooling and after air exposure; (5) bending or resonance of a forest-coated foil that
separates the layer; (6) a growth recipe changed in the loop on a mechanical reading. Items 1 to 3
are what "piercing the forest while it grows" would add; the proposal should cite Dee et al. as the
starting point and say how a local, intermittent, dynamic measurement differs from their whole-forest
constant load, which itself changes growth above about 8.7 kPa.

**Evidence and limits.** Forward citations of Dee2019 (11 works), Hart and Slocum 2006 (26 since
2016), Surya2024 (14) and Hajilounezhad2019 (15 since 2021) were all screened by title; the in-situ
ESEM paper's 2024 survey of in-situ methods lists no mechanical probe; and phrase searches in
OpenAlex, Crossref and web search for indentation, force sensors, resonant cantilevers, QCM and
wafer curvature during CNT growth returned nothing closer (see `sources.md`). Google Scholar,
Edison, full patent searches, non-English literature and most conference abstracts were not covered,
so this is "not found", not "does not exist". Run a Google Scholar pass through the lab Pi and a
patent search before the proposal claims novelty.

## Open questions for Rob

1. What heights, densities and recipes does the group grow now? They set the force range (about
   10 uN to 100 mN as-grown, far more if infiltrated).
2. Should the probe measure without disturbing growth (stay below Dee's 0.7 g, 8.7 kPa threshold
   over the contact) or perturb on purpose to study mechanochemistry?
3. Hot-wall tube or cold-wall stage? Dee's probe changed local heating in a cold-wall reactor; in a
   hot-wall tube, the load cell and actuator must sit outside the hot zone with a long, stiff,
   thermally stable push rod.
4. Is in-situ infiltration part of the test sequence? The modulus range drives tip choice and frame
   stiffness.
5. Are 316L foils a target substrate, and should a reference foil run alongside each sample?
6. Which reading answers the science question: modulus, buckling onset, recovery, damping, adhesion
   or rate dependence?
7. Does Rob, Brian Jensen or a colleague such as Don Futaba know of unpublished in-reactor
   indentation? A question could be drafted under `outreach/` for Sterling to send.
8. Does Brian's group hold unpublished nanoindentation data on CI-CNT?
