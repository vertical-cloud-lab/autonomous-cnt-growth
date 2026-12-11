# References: run 8 literature survey (Fe/C/H ReaxFF for CNT growth on Fe)

One bullet per source. Each gives authors, title, journal, volume, pages, year and DOI link; the
access type (`oa` with the URL actually read, `abstract-only` or `metadata-only`); what was verified
and where; and key numbers. A source used in more than one section appears once in each, with what
was checked for that section. Sections A and B were searched together. Sections C and D came from
parallel sub-searches and keep their own formatting. Downloaded copies are under `/tmp/run8-lit/dl/`.
Publisher PDFs are not redistributed; link the DOI.

## A. Fe-containing ReaxFF sets and related force-field work

- Aryanpour M, van Duin ACT, Kubicki JD. Development of a Reactive Force Field for Iron−Oxyhydroxide Systems. *J. Phys. Chem. A* 114(21), 6298–6307 (2010). https://doi.org/10.1021/jp101332k
  - Access: abstract-only. The ACS SI (jp101332k_si_001.pdf) returned 403.
  - Verified: the abstract. The parameter files were checked directly: LAMMPS `ffield.reax.Fe_O_C_H` (Fe-C, Fe-H and Fe-Fe De_σ = 133.05, 105.01 and 38.75 kcal/mol; Fe r_σ 1.9506) and the OpenKIM SM_222964216001_001 species list (Fe, H, O).
  - Key point: the SCM page says the Fe-Fe parameters come from unpublished bulk-Fe work and only Fe/O was refit.
- Zou C, van Duin ACT, Sorescu DC. Theoretical Investigation of Hydrogen Adsorption and Dissociation on Iron and Iron Carbide Surfaces Using the ReaxFF Reactive Force Field Method. *Top. Catal.* 55(5–6), 391–401 (2012). https://doi.org/10.1007/s11244-012-9796-0
  - Access: oa, https://www.osti.gov/servlets/purl/1081572 (accepted manuscript).
  - Verified (journal pages):
    - Training data and DFT method: pp. 392–393.
    - Selected parameters, Tables 1–4: pp. 393–394.
    - bcc−fcc energy difference: 3.17 (ReaxFF) vs 3.64 kcal/mol (DFT), p. 393.
    - a(bcc): 2.84 (ReaxFF) vs 2.86/2.83 (DFT) vs 2.86 Å (expt), p. 393.
    - Surface energies (100) and (110): 14.5 and 9.96 (ReaxFF) vs 14.38 and 9.78 kcal/mol (DFT), p. 394.
    - Fe3C heat of formation: 5.94 (ReaxFF) vs 4.14 (QM) vs 4.37 kcal/mol (expt), p. 394.
    - FeH heat of formation: 1.73 vs 1.888 kcal/mol, p. 395.
    - H2 dissociation on Fe(100): barrier 4.06 vs 3.87 kcal/mol and reaction energy −16.99 vs about −15 kcal/mol (DFT, not trained), p. 395.
    - On a C-covered surface the barrier is 9.5 kcal/mol, p. 397.
    - MD setup: Fe432 and Fe3C (512-atom) clusters, NVT with a Berendsen thermostat (100 fs damping), 250 ps at 500-750 K, p. 397.
    - H2 dissociation kinetics in MD, Fe vs Fe carbide: p. 399.
- Zou C, van Duin ACT. Investigation of Complex Iron Surface Catalytic Chemistry Using the ReaxFF Reactive Force Field Method. *JOM* 64(12), 1426–1437 (2012). https://doi.org/10.1007/s11837-012-0463-5
  - Access: metadata-only. No abstract was available, the Springer page is behind a bot check, and the guessed ESM URL returned 403.
  - What is known: it is SCM `CHOFe.ff` (C/H/O/Fe/Cl/Si/Al). Bentria 2022 (p. 5) describes it as H2 and CO surface chemistry on Fe(100) and uses it for its surface region.
- Zou C. Development and application of a ReaxFF description for formation of hydrocarbons on iron and iron carbide Fischer-Tropsch catalysts. PhD dissertation (2011), presumably Penn State (van Duin group; not checked). https://openalex.org/W3158331666
  - Access: metadata-only. I saw only the title, in the OpenAlex hit list for "ReaxFF iron hydrocarbon"; I did not read it.
  - Why it matters: it is probably the fullest account of the Zou Fe/C/H training set and its parameters. Worth getting through a library.
- Islam MM, Zou C, van Duin ACT, Raman S. Interactions of hydrogen with the iron and iron carbide interfaces: a ReaxFF molecular dynamics study. *Phys. Chem. Chem. Phys.* 18(2), 761–771 (2016). https://doi.org/10.1039/C5CP06108C
  - Access: abstract-only. The RSC page returned 403.
  - Verified: the abstract. It merges Zou 2012 with ReaxFF C-2013 and refits Fe/C on the Zou training set, then applies the result to H in α-Fe, Fe3C and their interfaces, and to GCMC nanovoids.
  - The file `2016X5.CHFe` in the pre-existing collection has C-C, C-Fe, H-Fe and Fe-Fe De_σ = 80.89, 103.55, 78.27 and 44.21 kcal/mol.
- Srinivasan SG, van Duin ACT, Ganesh P. Development of a ReaxFF Potential for Carbon Condensed Phases and Its Application to the Thermal Fragmentation of a Large Fullerene. *J. Phys. Chem. A* 119(4), 571–580 (2015). https://doi.org/10.1021/jp510274e
  - Access: oa, https://www.osti.gov/servlets/purl/1265324.
  - Verified: the parameters are in the SI, not printed in the paper (p. 1, "Supporting Information").
  - Key numbers (abstract): fit to graphite and diamond equations of state and to defect energies; Ea for C loss from C180 is 7.66 eV.
- Lu K, Huo C-F, Guo W, Liu X, Zhou Y, Peng Q, Yang Y, Li Y, Wen X. Development of a reactive force field for the Fe–C interaction to investigate the carburization of iron. *Phys. Chem. Chem. Phys.* 20(2), 775–783 (2018). https://doi.org/10.1039/C7CP05958B
  - Access: abstract-only. The RSC page returned 403 and the guessed ESI URL returned 404.
  - Verified (abstract): this is RPOIC-2017. It keeps the H parameters of ReaxFF-2012 and is trained on the α-Fe equation of state, Fe3C and Fe4C lattices, surfaces with varying C coverage, and C diffusion barriers in bulk and on surfaces. Its D(C) and barrier are reported to be better than MEAM.
- Lu K, Huo C-F, He Y, Yin J, Liu J, Peng Q, Guo W, Yang Y, Li Y, Wen X. Grain Boundary Plays a Key Role in Carbon Diffusion in Carbon Irons Revealed by a ReaxFF Study. *J. Phys. Chem. C* 122(40), 23191–23199 (2018). https://doi.org/10.1021/acs.jpcc.8b07650
  - Access: abstract-only.
  - Key point: the C diffusion barrier falls linearly with strain and with defect concentration.
- Lu K, He Y, Huo C-F, Guo W, Peng Q, Yang Y, Li Y, Wen X. Developing ReaxFF to Visit CO Adsorption and Dissociation on Iron Surfaces. *J. Phys. Chem. C* 122(48), 27582–27589 (2018). https://doi.org/10.1021/acs.jpcc.8b10427
  - Access: abstract-only.
  - Key points: RPOFeCO-2018 (Fe/C/O). The collection file `080.COFe` has the header "potential for Fe-C-O interactions fitted by wenxiaodong Group".
- Lu K, Huo C-F, He Y, Guo W, Peng Q, Yang Y, Li Y, Wen X. The structure–activity relationship of Fe nanoparticles in CO adsorption and dissociation by reactive molecular dynamics simulations. *J. Catal.* 374, 150–160 (2019). https://doi.org/10.1016/j.jcat.2019.04.010
  - Access: metadata-only.
- Lu K, He Y, Zhou Y, Guo W, Yang Y, Li Y, Wen X. Quantification of Interface Interaction between Fe and FexCy via ReaxFF. *J. Phys. Chem. C* 127(32), 15839–15851 (2023). https://doi.org/10.1021/acs.jpcc.3c03762
  - Access: abstract-only. The SSRN preprint 4429490 returned 403.
- Guo S, Lu K, Zheng K, Yu X, Ren P, Yang Y, Li Y, Chen H, Wen X. Atomic-level insight into the carburization process of iron-based catalysts: A ReaxFF molecular dynamics study. *J. Catal.* 438, 115719 (2024). https://doi.org/10.1016/j.jcat.2024.115719
  - Access: metadata-only. The SSRN preprint 4868544 returned 403.
- Bentria ET, Akande SO, Becquart CS, Mousseau N, Bouhali O, El-Mellouhi F. Capturing the Iron Carburization Mechanisms from the Surface to Bulk. *J. Phys. Chem. C* 124(52), 28569–28579 (2020). https://doi.org/10.1021/acs.jpcc.0c09001
  - Access: abstract-only. The SI (jp0c09001_si_001.pdf) returned 403.
  - Key points (abstract): the extended ReaxFF handles CO dissociation and bulk C diffusion together. Above 0.7 ML of CO the surface reconstructs and C diffusion speeds up.
- Bentria ET, Akande SO, Bouhali O, Ramesh A, Shenai P, Wouter H, Laycock N, Mousseau N, Becquart CS, El-Mellouhi F. Insights on the effect of water content in carburizing gas mixtures on the metal dusting corrosion of iron. *Appl. Surf. Sci.* 579, 152138 (2022; online 2021). https://doi.org/10.1016/j.apsusc.2021.152138
  - Access: oa, https://umontreal.scholaris.ca/bitstreams/66df3442-4c3f-4116-8b2f-812b3f2ec99c/download (also HAL hal-03480964 and figshare 24314233).
  - Verified:
    - p. 2: "ReaxFF, with its conventional formalism, struggles to predict correctly the iron carburization…".
    - p. 2: 5115-atom Fe slab, NPT, 773 K.
    - p. 5: the surface region uses the Zou et al. force field.
    - p. 6: D(C) = 5.3×10⁻¹⁰, D(O) = 19×10⁻¹⁰ and D(H) = 63×10⁻¹⁰ cm²/s at 773 K, plus the remark that a coordinate-bond artifact speeds up carbon diffusion.
    - The SI (figshare file 42706828) holds figures only, no parameters.
- Bentria ET et al. The role of emerging grain boundary at iron surface, temperature and hydrogen on metal dusting initiation. *Acta Mater.* (2017). https://doi.org/10.1016/j.actamat.2017.06.049
  - Access: metadata-only.
- Shin YK, Kwak H, Vasenkov AV, Sengupta D, van Duin ACT. Development of a ReaxFF Reactive Force Field for Fe/Cr/O/S and Application to Oxidation of Butane over a Pyrite-Covered Cr2O3 Catalyst. *ACS Catal.* 5(12), 7226–7236 (2015). https://doi.org/10.1021/acscatal.5b01766
  - Access: metadata-only.
  - The collection file `040.CHOFeSCr` (header "Cr/O/Fe/S/C/H force field 2014") has Fe-Fe De_σ 41.4611, the same value as Zou 2012 Table 1 (verified, file).
- Ostadhossein A, Yoon K, van Duin ACT, Seo JW, Seveno D. Do Nickel and Iron catalyst nanoparticles affect the mechanical strength of carbon nanotubes? *Extreme Mech. Lett.* 20, 29–37 (2018). https://doi.org/10.1016/j.eml.2017.12.007
  - Access: oa, https://lirias.kuleuven.be/retrieve/f0caa590-95d7-4c02-b3f9-adcb8ca1ad5c.
  - Verified (p. 5 of the accepted copy): the force field combines ReaxFF C-2013, Zou et al. Fe/C/H, Mueller Ni/C/H/O and Shin Fe/O with updated C parameters, used for the mechanics of CNTs attached to Fe and Ni nanoparticles.
- Shabnam S, Mao Q, van Duin ACT, Luo KH. Evaluation of the effect of nickel clusters on the formation of incipient soot particles from polycyclic aromatic hydrocarbons via ReaxFF molecular dynamics simulations. *Phys. Chem. Chem. Phys.* 21(19), 9865–9875 (2019). https://doi.org/10.1039/C9CP00354A
  - Access: metadata-only.
  - Verified (file `2019X1`): C-Fe and H-Fe De_σ are 0.
- Petucci J et al. Formation of H2 on graphene using Eley-Rideal and Langmuir-Hinshelwood processes. *J. Chem. Phys.* 149, 014702 (2018). https://doi.org/10.1063/1.5026691
  - Access: abstract-only.
  - The collection file `2018X10.CHOFe` has no Fe bonds.
- Jongejan CJ. Structure sensitivity of iron carbide nanoparticles in Fischer-Tropsch synthesis. MSc thesis, Eindhoven University of Technology (2021).
  - Access: oa, https://pure.tue.nl/ws/portalfiles/portal/295803135/MCE_afstudeerverslag_Koen_Jongejan_0905695_.pdf
  - Verified (abstract, p. i): the Fe-C set did not perform well enough, and no carbide formed in annealing. The force field is printed in Appendix G.
  - Verified (PDF p. 15): run in AMS 2019.303 with velocity Verlet at 0.25 fs, NVT with 100 fs damping.
- Zhou XW, Foster ME, Ronevich JA, San Marchi CW. Review and construction of interatomic potentials for molecular dynamics studies of hydrogen embrittlement in Fe–C based steels. *J. Comput. Chem.* 41, 1299–1309 (2020). https://doi.org/10.1002/jcc.26176
  - Access: abstract-only. OSTI 1608747 has no full text (404).
  - Key point: they built two Fe-C-H bond-order potentials, which LAMMPS distributes as `FeCH_BOP_I.poly` and `FeCH_BOP_II.poly`.
- Meng F-S, Shinzato S, Matsubara K, Du J-P, Yu P, Ogata S. A Neural Network Interatomic Potential for the Ternary α-Fe-C-H System: Toward Million-Atom Simulations of Hydrogen Embrittlement in Steel. *JOM* 77, 8101–8117 (2025). https://doi.org/10.1007/s11837-025-07721-4
  - Access: abstract-only.
- Lu Y, Wu M, Wan H, Liu C, Yao Q, Wang Y, Ma X, Wu Y, Wu J, Zhang H, Bai H. A critical benchmark of universal machine learning force fields and ReaxFF for iron-based oxygen carriers in chemical looping combustion. *Phys. Scr.* 101, 415903 (2026). https://doi.org/10.1088/1402-4896/aeaca2
  - Access: abstract-only. The IOP PDF returned 403.
  - Key point: ReaxFF CH4 conversion was "more consistent with known CLC mechanisms" than the universal ML force fields.
- Sun J, Liu P, Wang M, Liu J. Molecular Dynamics Simulations of Melting Iron Nanoparticles with/without Defects Using a Reaxff Reactive Force Field. *Sci. Rep.* 10, 3408 (2020). https://doi.org/10.1038/s41598-020-60416-5
  - Access: abstract-only. Europe PMC returned 503 and nature.com is behind a bot check.
  - Key point: size-dependent melting of Fe nanoparticles from 300 to 2500 K with ReaxFF.
- Loi QK, Searles DJ. Reaction Dynamics of CO2 Hydrogenation on Iron Catalysts Using ReaxFF Molecular Dynamics Simulation. *Langmuir* 40(35), 18430–18438 (2024). https://doi.org/10.1021/acs.langmuir.4c01212
  - Access: abstract-only.
- Yamada T et al. First principle and ReaxFF molecular dynamics investigations of formaldehyde dissociation on Fe(100) surface. *J. Comput. Chem.* (2013). https://doi.org/10.1002/jcc.23320
  - Access: metadata-only.
- Khajeh A, Hu X, Mohammadtabar K, Shin YK, van Duin ACT, Berkebile SP, Martini A. Statistical Analysis of Tri-Cresyl Phosphate Conversion on an Iron Oxide Surface Using Reactive Molecular Dynamics Simulations. *J. Phys. Chem. C* 123(20), 12886–12893 (2019). https://doi.org/10.1021/acs.jpcc.9b02394
  - Access: metadata-only. The eScholarship PDF returned 202 with an empty body.
- Mohammadtabar K, Eder SJ, Bedolla PO, Dörr N, Martini A. Reactive Molecular Dynamics Simulations of Thermal Film Growth from Di-tert-butyl Disulfide on an Fe(100) Surface. *Langmuir* 34(51), 15681–15688 (2018). https://doi.org/10.1021/acs.langmuir.8b03170
  - Access: metadata-only.
- Mohammadtabar K, Eder SJ, Dörr N, Martini A. Heat-, Load-, and Shear-Driven Reactions of Di-tert-butyl Disulfide on Fe(100). *J. Phys. Chem. C* 123(32), 19688–19692 (2019). https://doi.org/10.1021/acs.jpcc.9b05068
  - Access: metadata-only.
- Senftle TP et al. The ReaxFF reactive force-field: development, applications and future directions. *npj Comput. Mater.* 2, 15011 (2016). https://doi.org/10.1038/npjcompumats.2015.11
  - Access: metadata-only (nature.com bot check).
- SCM. ReaxFF: Included force fields (AMS documentation). https://www.scm.com/doc/ReaxFF/Included_Forcefields.html, accessed 2026-12-11.
  - Access: oa.
  - Verified: the entries FeOCHCl.ff, FeOCHCl-ox.ff, CHOFe.ff, CHOAlSi.ff, CHFe.ff, CHOFeAlNiCuS.ff, CHOFeAlNiCuSCr(_v2/_v3).ff, CHOFeAlNiCuSCrSiGe.ff, CaSiAlO.ff, CHONSFe.ff and NiCH.ff.
  - The page attributes the combined Fe-containing files as follows (I did not look these up individually):
    - CHOFeAlNiCuS.ff: Rahaman et al. 2011, J. Phys. Chem. B 115, 249 (glycine).
    - CHOFeAlNiCuSCr_v2.ff: Zou, Shin, van Duin, Fang, Liu, Acta Mater. 83, 102 (2015) (Ni vacancies and oxidation).
    - _v3: Tavazza et al., J. Phys. Chem. C 119, 13580 (2015) (nanoindentation).
    - CHOFeAlNiCuSCrSiGe.ff: Zheng et al., ACS Appl. Mater. Interfaces 9, 15848 (2017) (atomic layer deposition).
    - CaSiAlO.ff: Pitman & van Duin 2012, JACS 134, 3042.
    - CHOAlSi.ff: Castro-Marcano & van Duin 2013, Combust. Flame 160.
    - CHONSFe.ff: Moerman, Furman, Wales, J. Chem. Inf. Model. 61, 1204 (2021) (aqueous Fe-S clusters).
  - None of these targets Fe-C chemistry.
- LAMMPS `potentials/README.reax`, `ffield.reax.Fe_O_C_H` and `FeCH_BOP_I/II.poly` (develop branch, raw.githubusercontent.com), accessed 2026-12-11.
  - Access: oa. Verified: the headers.
- OpenKIM query API (https://query.openkim.org/api), 2026-12-11.
  - Access: oa.
  - Verified: there is no ReaxFF model with Fe and C; the only Fe ReaxFF is Aryanpour (Fe, H, O); several Fe-C EAM, MEAM and Tersoff models are listed.
- Mueller JE, van Duin ACT, Goddard WA. Development and Validation of ReaxFF Reactive Force Field for Hydrocarbon Chemistry Catalyzed by Nickel. *J. Phys. Chem. C* 114, 4939–4949 (2010). https://doi.org/10.1021/jp9035056
  - Access: metadata-only.
- Mueller JE, van Duin ACT, Goddard WA. Application of the ReaxFF Reactive Force Field to Reactive Dynamics of Hydrocarbon Chemisorption and Decomposition. *J. Phys. Chem. C* 114, 5675–5685 (2010). https://doi.org/10.1021/jp9089003
  - Access: metadata-only.
- Nielson KD, van Duin ACT, Oxgaard J, Deng W-Q, Goddard WA. Development of the ReaxFF Reactive Force Field for Describing Transition Metal Catalyzed Reactions, with Application to the Initial Stages of the Catalytic Formation of Carbon Nanotubes. *J. Phys. Chem. A* 109, 493–499 (2005). https://doi.org/10.1021/jp046244d
  - Access: metadata-only.

## B. MD studies of CNT nucleation, growth and carburization (Fe; Ni for contrast)

- Hedman D, McLean B, Bichara C, Maruyama S, Larsson JA, Ding F. Dynamics of growing carbon nanotube interfaces probed by machine learning-enabled molecular simulations. *Nat. Commun.* 15, 4076 (2024). https://doi.org/10.1038/s41467-024-47999-7
  - Access: oa, https://arxiv.org/pdf/2302.09542; model on Zenodo, https://doi.org/10.5281/zenodo.10215578.
  - Verified (arXiv pages):
    - RMSE 13.51 meV/atom and 325.48 meV/Å, p. 2.
    - Fe55 with 40 C at 5 ns⁻¹, then 0.5–1.0 ns⁻¹, C inserted at the center, p. 3.
    - 1200–1500 K, p. 3.
    - A 4.88 nm (6,5) tube grown in 0.852 µs at 1300 K, i.e. 5730 µm/s, about 50–1000 times experiment, p. 4.
    - 2 fs time step and Nosé–Hoover chain, p. 12.
    - optB86b-vdW DFT at 600 eV, p. 12.
- Maruyama S, Shibuta Y. Molecular dynamics simulations of formation process of single-walled carbon nanotubes. *TANSO* 2004(213), 158–165. https://doi.org/10.7209/tanso.2004.158
  - Access: oa, J-STAGE PDF.
  - Verified (pp. 161–162, in Japanese): Fe108, Co108 and Ni108 annealed 2 ns at 1500 K; 500 C atoms in a 20 nm cube at 1500 K; 0.5 fs velocity Verlet; Berendsen-type scaling with τ = 0.17 ps; 100 ns runs; C covers the Fe cluster.
- Shibuta Y, Maruyama S. Molecular dynamics simulation of formation process of single-walled carbon nanotubes by CCVD method. *Chem. Phys. Lett.* 382, 381–386 (2003). https://doi.org/10.1016/j.cplett.2003.10.080
  - Access: metadata-only.
- Shibuta Y, Maruyama S. Bond-order potential for transition metal carbide cluster for the growth simulation of a single-walled carbon nanotube. *Comput. Mater. Sci.* 39, 842–848 (2007). https://doi.org/10.1016/j.commatsci.2006.10.007
  - Access: metadata-only.
- Shibuta Y, Elliott JA. A molecular dynamics study of the graphitization ability of transition metals for catalysis of carbon nanotube growth via chemical vapor deposition. *Chem. Phys. Lett.* 472, 200–206 (2009). https://doi.org/10.1016/j.cplett.2009.03.010
  - Access: metadata-only.
- Ding F, Rosén A, Bolton K. Molecular dynamics study of the catalyst particle size dependence on carbon nanotube growth. *J. Chem. Phys.* 121, 2775–2779 (2004). https://doi.org/10.1063/1.1770424
  - Access: oa, https://arxiv.org/pdf/cond-mat/0607800.
  - Verified (pp. 5–6 of the arXiv copy):
    - The potential: Fe-Fe tight binding, Fe-C Johnson fit to Fe carbide data, Brenner and LJ for carbon.
    - FeN with N = 10–200, Berendsen thermostat, C inserted at the center at 1 atom per 10–100 ps, which is more than 10⁴ times experiment.
    - A Fe-C eutectic at about 20% C and N^-1/3 melting with this potential.
- Ding F, Bolton K, Rosén A. Nucleation and Growth of Single-Walled Carbon Nanotubes: A Molecular Dynamics Study. *J. Phys. Chem. B* 108, 17369 (2004). https://doi.org/10.1021/jp046645t
  - Access: metadata-only. Ding 2004 JCP (p. 3) quotes it: nucleation on Fe50C between 800 and 1400 K.
- Ding F, Rosén A, Bolton K. Dependence of SWNT growth mechanism on temperature and catalyst particle size: Bulk versus surface diffusion. *Carbon* 43, 2215–2217 (2005). https://doi.org/10.1016/j.carbon.2005.03.021
  - Access: abstract-only (arXiv cond-mat/0607797).
- Ding F, Larsson P, Larsson JA, Ahuja R, Duan H, Rosén A, Bolton K. The Importance of Strong Carbon−Metal Adhesion for Catalytic Nucleation of Single-Walled Carbon Nanotubes. *Nano Lett.* 8, 463–468 (2008). https://doi.org/10.1021/nl072431m
  - Access: abstract-only.
  - Key point: Fe, Co and Ni adhere to SWCNTs more strongly than Cu, Pd and Au (DFT).
- Raty J-Y, Gygi F, Galli G. Growth of Carbon Nanotubes on Metal Nanoparticles: A Microscopic Mechanism from Ab Initio Molecular Dynamics Simulations. *Phys. Rev. Lett.* 95, 096103 (2005). https://doi.org/10.1103/PhysRevLett.95.096103
  - Access: abstract-only.
- Ohta Y, Okamoto Y, Page AJ, Irle S, Morokuma K. Quantum Chemical Molecular Dynamics Simulation of Single-Walled Carbon Nanotube Cap Nucleation on an Iron Particle. *ACS Nano* 3, 3413–3420 (2009). https://doi.org/10.1021/nn900784f
  - Access: abstract-only.
  - Key numbers: Fe38; one C2 per 1.0 ps for 30 ps, then 410 ps of annealing.
- Page AJ, Ohta Y, Irle S, Morokuma K. Mechanisms of Single-Walled Carbon Nanotube Nucleation, Growth, and Healing Determined Using QM/MD Methods. *Acc. Chem. Res.* 43, 1375–1385 (2010). https://doi.org/10.1021/ar100064g
  - Access: metadata-only.
- Wang Y, Gao X, Qian H-J, Ohta Y, Wu X, Eres G, Morokuma K, Irle S. Quantum chemical simulations reveal acetylene-based growth mechanisms in the chemical vapor deposition synthesis of carbon nanotubes. *Carbon* 72, 22–37 (2014). https://doi.org/10.1016/j.carbon.2014.01.020
  - Access: metadata-only. The accepted manuscript on ScienceDirect returned 403.
- Irle S, Ohta Y, Okamoto Y, Page AJ, Wang Y, Morokuma K. Milestones in molecular dynamics simulations of single-walled carbon nanotube formation: A brief critical review. *Nano Res.* 2(10), 755 (2009). https://doi.org/10.1007/s12274-009-9078-8
  - Access: metadata-only (Springer bot check).
- McLean B, Page AJ, Ding F. How oxygen influences the catalytic activity of iron during carbon nanotube nucleation. *J. Appl. Phys.* 139, 074301 (2026). https://doi.org/10.1063/5.0303387
  - Access: abstract-only.
- Neyts EC, Shibuta Y, van Duin ACT, Bogaerts A. Catalyzed Growth of Carbon Nanotube with Definable Chirality by Hybrid Molecular Dynamics−Force Biased Monte Carlo Simulations. *ACS Nano* 4, 6665–6672 (2010). https://doi.org/10.1021/nn102095y
  - Access: abstract-only.
- Neyts EC, van Duin ACT, Bogaerts A. Changing Chirality during Single-Walled Carbon Nanotube Growth: A Reactive Molecular Dynamics/Monte Carlo Study. *J. Am. Chem. Soc.* 133(43), 17225–17231 (2011). https://doi.org/10.1021/ja204023c
  - Access: metadata-only.
- Khalilov UB, Bogaerts A, Neyts EC. Atomic scale simulation of carbon nanotube nucleation from hydrocarbon precursors. *Nat. Commun.* 6, 10306 (2015). https://doi.org/10.1038/ncomms10306
  - Access: abstract-only here; the D fork obtained the UAntwerp copy.
- Khalilov UB, Vets C, Neyts EC. Molecular evidence for feedstock-dependent nucleation mechanisms of CNTs. *Nanoscale Horiz.* 4(3), 674–682 (2019). https://doi.org/10.1039/C8NH00323H
  - Access: oa, https://repository.uantwerpen.be/docman/irua/197df8/159658_2020_01_03.pdf
  - Verified: Table 1 (p. 4 of the accepted copy) compares ReaxFF-Zou with ReaxFF-Mueller for Ni:
    - Ecoh −4.45 / −4.50 eV vs −4.44 eV (expt).
    - C heat of solution 0.62 eV (Ni864) and 0.29 eV (Ni55) vs 0.42–0.49 eV (expt).
    - H2 desorption barrier 1.22 / 1.66 eV vs 1.2–1.3 eV (expt).
  - Methods (pp. 4–5): Ni55 on a virtual Al surface, Bussi thermostat at 2000 K, MD/tfMC.
- Kohata I, Yoshikawa R, Hisama K, Bichara C, Otsuka K, Maruyama S. Edge dynamics in iron-cluster catalyzed growth of single-walled carbon nanotubes revealed by molecular dynamics simulations based on a neural network potential. *Carbon* 247, 120913 (2025). https://doi.org/10.1016/j.carbon.2025.120913
  - Access: abstract-only.
- Yamanaka A, Jono R, Tejima S, Fujita J. Molecular dynamics simulation of carbon nanotube growth under a tensile strain. *Sci. Rep.* 14, 5625 (2024). https://doi.org/10.1038/s41598-024-56244-6
  - Access: abstract-only.
  - Key number: a Fe3C particle gives (6,4) growth at about 1 mm/s at 1273 K.
- Sun S, Maruyama S, Li Y. Chirality-Dependent Kinetics of Single-Walled Carbon Nanotubes from Machine-Learning Force Fields. *J. Am. Chem. Soc.* 147, 7103–7112 (2025). https://doi.org/10.1021/jacs.4c18769
  - Access: abstract-only (arXiv 2411.19764).
- Amara H, Bichara C, Ducastelle F. Understanding the Nucleation Mechanisms of Carbon Nanotubes in Catalytic Chemical Vapor Deposition. *Phys. Rev. Lett.* 100, 056105 (2008). https://doi.org/10.1103/PhysRevLett.100.056105
  - Access: abstract-only (arXiv 0712.0748).
- Fukuhara S, Bal KM, Neyts EC, Shibuta Y. Entropic and enthalpic factors determining the thermodynamics and kinetics of carbon segregation from transition metal nanoparticles. *Carbon* 171, 806–813 (2021). https://doi.org/10.1016/j.carbon.2020.09.059
  - Access: oa, https://repository.uantwerpen.be/docstore/d:irua:2577
  - Verified (p. 1): metadynamics free-energy surfaces for C segregation from Ni nanoparticles on µs scales.
  - Verified (PDF p. 11): ReaxFF time step 0.25 fs, 6×10⁷ steps per run.
- Wang X, Xue X, Zhang C. Early Events of the Carburization of Fe Nanoparticles in Ethylene Pyrolysis: Reactive Force Field Molecular Dynamics Simulations. *J. Phys. Chem. C* 122(20), 10835–10845 (2018). https://doi.org/10.1021/acs.jpcc.8b01481
  - Access: abstract-only. The reference list (OpenAlex) cites Zou JOM 2012, Shin 2015, Mueller 2010, and Erley 1982 and Brucker 1977 for C2H4 on Fe.
  - Key point: the end product is amorphous FeC3.39.
- Liu Y, Yuan X, Lu K, Chen W, Song Y-F, Yang Y, Li Y, Wen X. Initial stage of carbonization of iron during hydrocarbons dissociation: a molecular dynamics study. *Phys. Chem. Chem. Phys.* 25(5), 4313–4322 (2023). https://doi.org/10.1039/D2CP01991D
  - Access: abstract-only. The reference list cites Islam 2016, Zou 2012, Shin 2015 and Lu 2018 CO.
- Cheng Q, Zhang J, Conejo AN, Liu Z, Wang Y. Investigation of methane decomposition and carburization with iron: the combination of a ReaxFF molecular dynamics simulation and experimental work. *J. Mater. Sci.* 58(23), 9420–9433 (2023). https://doi.org/10.1007/s10853-023-08622-0
  - Access: metadata-only. The reference list cites Zou JOM 2012 and Lu 2018 JPCC.
- Khosravifard E, Mosavian MTH, Maghrebi M, Moosavi F. Temperature-Dependent Carbon Pre-Nucleation on Iron Catalysts under CVD-Like Conditions: A Classical Molecular Dynamics Study. *Research Square* preprint (2026). https://doi.org/10.21203/rs.3.rs-8928967/v1
  - Access: abstract-only.
- Elliott JA, Shibuta Y, Amara H, Bichara C, Neyts EC. Atomistic modelling of CVD synthesis of carbon nanotubes and graphene. *Nanoscale* 5, 6662 (2013). https://doi.org/10.1039/C3NR01925J
  - Access: metadata-only (RSC returned 403).
- Gu H, Musikhin S, Cheng G, Yao N, Raitses Y, Koel BE. HRTEM Imaging and Mechanistic Insights Into Carbon Nanotube Nucleation and Growth on Fe Nanocatalysts in a Thermal Plasma. *Small Methods* (2026). https://doi.org/10.1002/smtd.202502065
  - Access: oa, https://www.osti.gov/servlets/purl/3028477
  - Verified: it is experiment plus DFT, not MD. Excluded from section B.

## Leads seen only as titles in search hit lists (not read, not cited in the survey)

These came up in OpenAlex hit lists (see sources.md), and I did not follow them up for lack of time. When I tried to recheck them at 06:00 UTC, OpenAlex returned HTTP 429. Every entry is metadata-only.

- Jensen BD. Parametric study of ReaxFF simulation parameters for molecular dynamics modeling of reactive carbon gases. MS thesis, Michigan Technological University (2013). https://doi.org/10.37099/mtu.dc.etds/643 (the PDF returned 403)
- Li L et al. Active species in carbon nanotube nucleation from acetylene: Insights from nanoreactor molecular dynamics (2025). https://openalex.org/W7115724800
- Nishi K et al. Molecular Dynamics Observation of Iron–Carbon precursors of Carbon Nanotube and Development of Iron–Carbon Potential (2013). https://openalex.org/W2036896522
- Saha S et al. The influence of magnetic moment on carbon nanotube nucleation. *Carbon* (2016). https://doi.org/10.1016/j.carbon.2016.04.002
- Ribas MA, Ding F, Balbuena PB, Yakobson BI. Nanotube nucleation versus carbon-catalyst adhesion–Probed by molecular dynamics simulations. *J. Chem. Phys.* (2009). https://openalex.org/W2037950962
- Ding F et al. Molecular dynamics study of bamboo-like carbon nanotube nucleation. *J. Electron. Mater.* (2006). https://openalex.org/W2063841192
- Wang Y et al. Importance of oxygen in single-walled carbon nanotube growth: Insights from QM/MD simulations. *Carbon* (2017). https://openalex.org/W2620707168
- Orbán B et al. The promoter role of sulfur in carbon nanotube growth. *Dalton Trans.* (2022). https://doi.org/10.1039/d2dt00355d
- Farzi N et al. Investigation of iron carbide (Fe3C) corrosion in water and acidic solution using ReaxFF molecular dynamics (2020). https://openalex.org/W3048670795
- Thijs LC et al. Effect of Fe–O ReaxFF on Liquid Iron Oxide Properties Derived from Reactive Molecular Dynamics (2023). https://openalex.org/W4388821857 (Fe-O only; the ACS PDF returned 403)
- Lin K et al. Investigation of Surface Carburization on Fe5C2(111) Based on the GRL Framework (2026). https://openalex.org/W7213966695
- Aral G et al. Investigation of Interactions of Acetylene Molecules with an Iron Nanowire and Its Effects on Mechanical Tensile Properties. *Sakarya Univ. J. Sci.* (2021). https://openalex.org/W3130714731
- De Sousa JM et al. Reactive Modeling of Organometallic Catalysts: a practical guide to ReaxFF simulation (2026). https://openalex.org/W7242581925
- Titles only (top hits of title searches, no identifier kept):
  - "Domino Effect of Catalysis Coherence between Reaction Network and Catalyst Restructuring Accelerating Surface Carburization"
  - "Exposure-Consistent Hydrogen Boundary Conditions Derived from Reactive Molecular Dynamics of Methane Decomposition" (possibly a later user of an Fe/C/H reactive potential)
  - "Effects of strain and defects on hydrogen diffusion and trapping in alpha-iron using a developed Fe-H reactive force field" (Fe-H only)
  - "Interfacial evolution in single-walled carbon nanotube catalysis: A review of thermo-kinetic mechanisms"
  - "Sulfur-Induced Shape Compliance Modulates Fe Catalyst Agglomeration in Carbon Nanotube Growth"

## C. Reference values (sources for section C)

Format: authors, title, journal volume, pages (year), DOI; access; what was verified and where; key numbers.
"Quoted-in" means the number is an experimental or third-party value reproduced in the source's table or text; the original is named but was not read.

### Full text read (verified-full-text)

- Xu, L.; Kirvassilis, D.; Bai, Y.; Mavrikakis, M. "Atomic and molecular adsorption on Fe(110)." Surf. Sci. 667, 54-65 (2018; online 2017). https://doi.org/10.1016/j.susc.2017.09.002. Access: oa, accepted manuscript https://www.osti.gov/servlets/purl/1398766 (saved /tmp/run8-lit/dl/C/xu2017_fe110_osti1398766.pdf). Verified: method p. 4 (PW91, USPP, 25 Ry, 4-layer 2x2 slab, 0.25 ML; RPBE energies non-self-consistent); Table 1 p. 6; Table 2 p. 7; Table 4 p. 10; text p. 13. Key numbers (PW91 [RPBE], vs gas-phase species): C long bridge -7.60 [-6.99] eV, C top -5.23 eV; H 3-fold hollow -3.02 [-2.86] eV vs experiment -2.88 +- 0.05 eV (Kurz & Hudson TDS); CH -6.85, CH2 -4.32, CH3 -2.09 eV; CH4 not bound; surface diffusion barriers C 1.21, H 0.18, CH 0.68, CH3 0.17 eV; Fe a = 2.850 A (PW91) vs 2.866 A (expt).
- Chaudhary, N.; Onyango, I. G.; Wang, Y.; McEwen, J.-S. "Determining Catalytically Relevant Surfaces through Coverage-Dependent Lattice Gas Models: Carbon Adsorption on Fe(100)." J. Phys. Chem. C 127, 14163-14176 (2023). https://doi.org/10.1021/acs.jpcc.3c01761. Access: oa, accepted manuscript https://www.osti.gov/servlets/purl/1992570. Verified: method p. 13 (VASP, RPBE, 400 eV); result p. 16. Key numbers: C prefers the 4-fold hollow on Fe(100); adsorption energy -7.1 eV at 0.06 ML (vs gas-phase C atom), about 0.12 eV weaker at 1 ML; c(2x2) at 0.5 ML as in LEED and in Jiang & Carter 2005.
- Zou, C.; van Duin, A. C. T.; Sorescu, D. C. "Theoretical Investigation of Hydrogen Adsorption and Dissociation on Iron and Iron Carbide Surfaces Using the ReaxFF Reactive Force Field Method." Top. Catal. 55, 391-401 (2012). https://doi.org/10.1007/s11244-012-9796-0 (note: not ...9795-y). Access: oa, https://www.osti.gov/servlets/purl/1081572 (publisher version). Verified pp. 392-395: training data and comparisons. Key numbers: bcc Fe a = 2.86 A expt (Acet et al. 1994), DFT 2.86 (USPP) / 2.83 (PAW), ReaxFF 2.84 A (p. 393); fcc-bcc 3.64 kcal/mol DFT vs 3.17 ReaxFF (p. 393); Fe(100)/(110) surface energies 14.38/9.78 kcal/mol DFT (Blonski & Kiejna 2007) vs 14.5/9.96 ReaxFF (p. 394); Fe3C heat of formation 4.37 kcal/mol expt (Miyamoto et al. 2007), 4.14 kcal/mol QM (Henriksson et al. 2008), 5.94 kcal/mol ReaxFF (p. 394); H2 dissociation on Fe(100) barrier 3.87 kcal/mol and reaction energy about -15 kcal/mol (DFT, Sorescu 2005) vs ReaxFF 4.06 and -16.99 kcal/mol (p. 395); FeH heat of formation 1.888 kcal/mol QM vs 1.73 ReaxFF (p. 395). H binding energies on Fe(100)/(110) are only in Fig. 4 (not extracted).
- Liyanage, L. S. I.; Kim, S.-G.; Houze, J.; Kim, S.; Tschopp, M. A.; Baskes, M. I.; Horstemeyer, M. F. "Structural, elastic, and thermal properties of cementite (Fe3C) calculated using a modified embedded atom method." Phys. Rev. B 89, 094102 (2014). https://doi.org/10.1103/PhysRevB.89.094102. Access: oa, https://arxiv.org/pdf/1202.3068 (v7). Verified: DFT method p. 3 (VASP-PAW, PBE); Table II p. 4; Table IV p. 6. Key numbers: expt bcc Fe Ec 4.28 eV/atom, B 166-173 GPa, a 2.86 A; diamond Ec 7.37 eV/atom, a 3.567 A, B 443 GPa; graphite Ec 7.374 eV/atom, a 2.461 A, c 6.709 A. Fe3C: dHf 0.01 eV/atom (DFT) vs 0.05 eV/atom (expt, Meschel & Kleppa, J. Alloys Compd. 257, 227 (1997)); a, b, c = 5.08, 6.73, 4.52 A (expt, Wood et al. 2004) vs 5.06, 6.70, 4.51 A (DFT, Shein et al. 2006); volume 9.67 (expt) vs 9.56 A^3/atom; B 174+-6 (expt) vs 224 GPa (DFT). C in bcc Fe (DFT): E_oct 1.25 eV, E_tet 2.14 eV vs "most stable bulk structure" of C (column assignment inferred: the row lists four numbers for five columns; the 1.25 eV is far above converged 0.70-0.74 eV values, so treat with caution).
- Hepburn, D. J.; Ferguson, D.; Gardner, S.; Ackland, G. J. "First-principles study of helium, carbon, and nitrogen in austenite, dilute austenitic iron alloys, and nickel." Phys. Rev. B 88, 024115 (2013). https://doi.org/10.1103/PhysRevB.88.024115. Access: oa, https://arxiv.org/pdf/1301.5317v1 (APS also lists an OA PDF). Verified: method p. 2-3 (VASP, PW91); p. 2 literature values; p. 8 Table V caption and text. Key numbers: C solution energy in bcc FM Fe vs graphite 0.70 eV (computed vs diamond, shifted by the 20 meV/atom experimental diamond-graphite difference), experiment 0.60-0.78 eV (Shumilov et al.); C migration barrier in bcc Fe: DFT 0.86 (Jiang & Carter 2003; Lau et al. 2007), 0.87 (Fu et al. 2008), 0.90 eV (Domain et al. 2004), experiment 0.87 eV (Wert 1950; Takaki et al.).
- Forst, C. J.; Slycke, J.; Van Vliet, K. J.; Yip, S. "Point Defect Concentrations in Metastable Fe-C Alloys." Phys. Rev. Lett. 96, 175501 (2006). https://doi.org/10.1103/PhysRevLett.96.175501. Access: oa, https://arxiv.org/pdf/cond-mat/0512598. Verified: method and Table I, p. 2 (VASP-PAW, 400 eV, 128-atom cells, a = 2.83 A, est. error 0.1-0.2 eV). Key numbers: C octahedral interstitial 0.58 eV and Fe vacancy 2.02 eV with chemical potentials set by bcc Fe + Fe3C equilibrium (so the C number is relative to cementite, not graphite); (FeV + 2C) cluster 1.53 eV.
- Dragoni, D.; Daff, T. D.; Csanyi, G.; Marzari, N. "Achieving DFT accuracy with a machine-learning interatomic potential: Thermomechanics and defects in bcc ferromagnetic iron." Phys. Rev. Materials 2, 013808 (2018). https://doi.org/10.1103/PhysRevMaterials.2.013808. Access: oa, https://arxiv.org/pdf/1706.10229v1. Verified: Table III p. 7, Table IV p. 16. Key numbers: PBE a0 2.8347 A, B0 199.8 GPa (no ZPE); expt a0 2.855 A (0 K, Basinski et al. 1955), B0 170.3 GPa (Adams et al. 2006); vacancy formation 2.22 eV (PBE, this work), 2.10 eV (Tateyama & Ohno), expt 1.6 and 2.2 eV (Matter et al. 1979; De Schepper et al. 1983); vacancy 1NN migration 0.64/0.67 eV (other DFT); surface energies (110) 2.495, (100) 2.543 J/m^2 (PBE).
- Samin, A. J.; Andersson, D. A.; Holby, E. F.; Uberuaga, B. P. "First-principles localized cluster expansion study of the kinetics of hydrogen diffusion in homogeneous and heterogeneous Fe-Cr alloys." Phys. Rev. B 99, 014110 (2019). https://doi.org/10.1103/PhysRevB.99.014110. Access: oa, accepted manuscript https://www.osti.gov/servlets/purl/1503200. Verified: method (VASP-PAW, PBE, 500 eV); OSTI PDF p. 6 (Hayward & Fu quote), p. 13 (Fe a = 2.83 A, B = 180 GPa), p. 14 Table 1, p. 24-25 Table 3. Key numbers: H in bcc Fe vs 1/2 H2: T-site 0.24 eV (no ZPE), 0.35 eV (ZPE-corrected); O-site 0.39 eV; expt solution enthalpy 0.25 eV (as quoted); Hayward & Fu ZPE-corrected barriers 0.035 (T-O-T) and 0.044 eV (T-T); kMC effective Ea in pure Fe 0.046 eV.
- Kholtobina, A. S.; Pippan, R.; Romaner, L.; Scheiber, D.; Ecker, W.; Razumovskiy, V. I. "Hydrogen Trapping in bcc Iron." Materials 13, 2288 (2020). https://doi.org/10.3390/ma13102288. Access: oa, https://www.mdpi.com/1996-1944/13/10/2288/pdf. Verified: Table 1 p. 8, Table 2 p. 9, Table 3 p. 10, introduction p. 2. Key numbers: PBE a 2.831 A, B 181 GPa; expt a 2.853 A (0 K), B 173 GPa (3.2 K); vacancy formation 2.02 eV (PBE; other DFT 1.86-2.39), expt 1.4-2.00 eV; H solution energy T-site 0.22 eV (dilute limit; 0.23 in 4x4x4 cell), other DFT 0.19-0.27 eV, O-site 0.37 eV; expt 0.30 (0.20 with ZPE removed) and 0.28 (0.18) eV; ZPE of T-site H 0.10 eV; H surface-to-subsurface barriers 1.02 eV (Fe(110)) and 0.38 eV (Fe(100)) from Jiang & Carter 2004.
- Du, Y. A.; Rogal, J.; Drautz, R. "Diffusion of hydrogen within idealized grains of bcc Fe: A kinetic Monte Carlo study." Phys. Rev. B 86, 174110 (2012). https://doi.org/10.1103/PhysRevB.86.174110. Access: oa, https://arxiv.org/pdf/1206.2314v1. Verified p. 1 and p. 3-4: bulk T-T barrier 0.088 eV (DFT, from Du et al. PRB 84, 144121 (2011)); about 0.1 eV per Du 2011 and Jiang & Carter 2004.
- Shin, H.; Kang, S.; Koo, J.; Lee, H.; Kim, J.; Kwon, Y. "Cohesion energetics of carbon allotropes: Quantum Monte Carlo study." J. Chem. Phys. 140, 114702 (2014). https://doi.org/10.1063/1.4867544. Access: oa, https://arxiv.org/pdf/1401.0105v2. Verified Table I p. 12. Key numbers (eV/atom): graphite expt 7.374, diamond expt 7.346 (Brewer, LBL-3720); graphene DMC 7.464(10), DMC+ZPE 7.298, PBE 7.906; diamond DMC 7.503, PBE 7.778; graphite interlayer binding 0.056 eV/atom (DMC); ZPE 0.166 (graphite/graphene), 0.176 (diamond).
- Govender, A.; Curulla-Ferre, D.; Perez-Jigato, M.; Niemantsverdriet, J. W. "First-Principles Elucidation of the Surface Chemistry of the C2Hx (x = 0-6) Adsorbate Series on Fe(100)." Molecules 18, 3806-3824 (2013). https://doi.org/10.3390/molecules18043806. Access: oa, https://www.mdpi.com/1420-3049/18/4/3806/pdf. Verified: method p. 3819 (VASP 4.6, PW91); Sec. 2.1 p. 3809; Sec. 2.5 p. 3816-3817. Tables 1 and 2 are images in both PDF and HTML and were not extracted (they hold the C2H4 adsorption energy and all elementary barriers). Key numbers: adsorption energies C2 -8.78, CCH -6.28, CCH3 -6.26 eV; C-C coupling barriers CH2+CH3 0.71, CH+CH3 0.58, C+CH3 0.49 eV; ethylidene C-C scission 0.04 eV and C-H scission 0.02 eV; ethyl -> ethylene 0.66 eV, ethyl -> ethane 0.86 eV; ethylene binds di-sigma on Fe(100) (agrees with Hung & Bernasek expt; Lo & Ziegler found pi-top).
- Orban, B.; Holtzl, T. "Acetylene and Ethylene Adsorption during Floating Fe Catalyst Formation at the Onset of Carbon Nanotube Growth and the Effect of Sulfur Poisoning: a DFT Study." Inorg. Chem. 63, 13624-13635 (2024). https://doi.org/10.1021/acs.inorgchem.4c01830. Access: oa. PMC PDF https://pmc.ncbi.nlm.nih.gov/articles/PMC11270998/pdf/ic4c01830.pdf returned a JavaScript "Preparing to download" interstitial (treated as blocked from runner); full text read from the Europe PMC REST API XML https://www.ebi.ac.uk/europepmc/webservices/rest/PMC11270998/fullTextXML (saved orban2024_epmc.xml/.txt). Verified: method Sec. 2.1 (GPAW, PAW, C09-vdW-DF, 500 eV), results Sec. 3.2 and Fig. 2 (Sec. 3.1 covers the bare clusters). Key numbers: C2H2 binds much more strongly than C2H4 on Fe_n (n = 3-10, 13, 55): -230 to -350 vs -130 to -170 kJ/mol; Fe55 (icosahedral): C2H2 -345, C2H4 -166 kJ/mol; fcc(111) Fe: -375 and -171 kJ/mol; C2H4 tilted-pi or di-sigma, C2H2 diagonal fourfold hollow; S weakens binding mainly sterically. Literature note in the introduction: CH4 on Fe_n (n > 6) -0.15 to -0.3 eV.

### Abstract only

- Jiang, D. E.; Carter, E. A. "Carbon dissolution and diffusion in ferrite and austenite from first principles." Phys. Rev. B 67, 214103 (2003). https://doi.org/10.1103/PhysRevB.67.214103. Access: abstract-only (OpenAlex). Key numbers: C octahedral solution enthalpy in FM bcc Fe 0.74 eV (Fe128C; the abstract does not name the C reference state); oct-tet-oct barrier 0.86 eV vs expt 0.87 eV; fcc (FM high-spin) -0.17 eV and barrier 0.99 eV.
- Jiang, D. E.; Carter, E. A. "Carbon atom adsorption on and diffusion into Fe(110) and Fe(100) from first principles." Phys. Rev. B 71, 045402 (2005). https://doi.org/10.1103/PhysRevB.71.045402. Access: abstract-only. Key: C on long bridge of Fe(110), fourfold hollow of Fe(100), binds more strongly on Fe(100); subsurface octahedral preferred; barriers into the subsurface 1.18 eV (110) and 1.47 eV (100); graphite formation favored on C-covered Fe(110). Absolute adsorption energies not in the abstract. Citation note: this is the C-adsorption paper; Surf. Sci. 583, 60-68 (2005), doi:10.1016/j.susc.2005.03.023, is Jiang & Carter on H2S adsorption on Fe(110).
- Jiang, D. E.; Carter, E. A. "Diffusion of interstitial hydrogen into and through bcc Fe from first principles." Phys. Rev. B 70, 064102 (2004). https://doi.org/10.1103/PhysRevB.70.064102. Access: abstract-only (qualitative: endothermic dissolution, T sites, curved T-T path); numbers taken from Kholtobina 2020 and Du 2012 as quoted.
- Domain, C.; Becquart, C. S.; Foct, J. "Ab initio study of foreign interstitial atom (C, N) interactions with intrinsic point defects in alpha-Fe." Phys. Rev. B 69, 144112 (2004). https://doi.org/10.1103/PhysRevB.69.144112. Access: abstract-only (no numbers); HAL record hal-01828685 has no file. Its 0.90 eV C migration barrier is verified only as quoted in Hepburn 2013, p. 2.
- Sorescu, D. C. "First-principles calculations of the adsorption and hydrogenation reactions of CHx (x = 0, 4) species on a Fe(100) surface." Phys. Rev. B 73, 155420 (2006). https://doi.org/10.1103/PhysRevB.73.155420. Access: abstract-only (numbers stripped from the OpenAlex abstract); OSTI record 938587 has no full text.
- Lo, J. M. H.; Ziegler, T. "Theoretical Studies of the Formation and Reactivity of C2 Hydrocarbon Species on the Fe(100) Surface." J. Phys. Chem. C 111, 13149-13162 (2007). https://doi.org/10.1021/jp073757m. Access: abstract-only (no numbers). Likely the best source for C2H4 -> C2H3 and C-C scission barriers on Fe(100); needs a browser.

### Metadata only (not read; needed or useful)

- Jiang, D. E.; Carter, E. A. "Adsorption and diffusion energetics of hydrogen atoms on Fe(110) from first principles." Surf. Sci. 547, 85-98 (2003). https://doi.org/10.1016/j.susc.2003.10.007. No abstract in OpenAlex; not OA.
- Hepburn, D. J.; Ackland, G. J. "Metallic-covalent interatomic potential for carbon in iron." Phys. Rev. B 78, 165115 (2008). https://doi.org/10.1103/PhysRevB.78.165115. Not OA; no arXiv copy found.
- Henriksson, K. O. E.; Nordlund, K. "Simulations of cementite: An analytical potential for the Fe-C system." Phys. Rev. B 79, 144107 (2009). https://doi.org/10.1103/PhysRevB.79.144107. KTH DiVA record only.
- Hayward, E.; Fu, C.-C. "Interplay between hydrogen and vacancies in alpha-Fe." Phys. Rev. B 87, 174103 (2013). https://doi.org/10.1103/PhysRevB.87.174103. Not OA (values used as quoted by Samin 2019 and Kholtobina 2020).
- Kurz, E. A.; Hudson, J. B. "The adsorption of H2 and D2 on Fe(110)." Surf. Sci. 195, 31-42 (1988). https://doi.org/10.1016/0039-6028(88)90778-9 (TDS; -2.88 +- 0.05 eV per H atom as quoted by Xu 2017).
- Hung, W.-H.; Bernasek, S. L. "Adsorption and decomposition of ethylene and acetylene on Fe(100)." Surf. Sci. 339, 272-290 (1995). https://doi.org/10.1016/0039-6028(95)00597-8.
- Erley, W.; Baro, A. M.; Ibach, H. "Vibrational spectra of acetylene and ethylene adsorbed on Fe(110)." Surf. Sci. 120, 273-290 (1982). https://doi.org/10.1016/0039-6028(82)90151-0.
- Brucker, C. F.; Rhodin, T. N. "Chemisorption and reaction of acetylene and ethylene on the alpha-Fe(100) clean iron surface." J. Catal. 47, 214-231 (1977). https://doi.org/10.1016/0021-9517(77)90169-5.
- Seip, U.; Tsai, M.-C.; Kuppers, J.; Ertl, G. "Interaction of acetylene and ethylene with an Fe(111) surface." Surf. Sci. 147, 65 (1984). https://doi.org/10.1016/0039-6028(84)90167-5.
- Pahlavan, F. et al. "DFT study of the chlorine promotion effect on the ethylene adsorption over iron clusters." J. Mol. Graph. Model. (2016). https://doi.org/10.1016/j.jmgm.2016.03.009. No abstract in OpenAlex.
- Wood, I. G. et al. "Thermal expansion and crystal structure of cementite, Fe3C, between 4 and 600 K determined by time-of-flight neutron powder diffraction." J. Appl. Cryst. 37, 82-90 (2004). https://doi.org/10.1107/S0021889803024695 (Fe3C lattice parameters, used as quoted).
- Meschel, S. V.; Kleppa, O. J. J. Alloys Compd. 257, 227 (1997) (Fe3C formation enthalpy 0.05 eV/atom as quoted by Liyanage 2014; DOI not checked).
- Wert, C. A. "Diffusion coefficient of C in alpha-iron." Phys. Rev. 79, 601-605 (1950) (C diffusion 0.87 eV, as quoted by Hepburn 2013).
- Barouh, C. et al. "Predicting vacancy-mediated diffusion of interstitial solutes in alpha-Fe." Phys. Rev. B 92, 104102 (2015). https://doi.org/10.1103/PhysRevB.92.104102. HAL PDF https://cea.hal.science/cea-02383242v1/file/v20_vresub2.pdf timed out twice from the runner (read timeout); not read.
- You, Y. et al. "First principles study of interactions of oxygen-carbon-vacancy in bcc Fe." Chin. Phys. B (2019). https://doi.org/10.1088/1674-1056/ab3a8f. IOP PDF https://iopscience.iop.org/article/10.1088/1674-1056/ab3a8f/pdf returned 403 (blocked from runner).
- Chohan, U. K. et al. "Surface atomic relaxation and magnetism on hydrogen-adsorbed Fe(110) surfaces from first principles." Appl. Surf. Sci. (2016). https://doi.org/10.1016/j.apsusc.2016.06.027. Accepted manuscript listed at MMU e-space (redirects to a Figshare repository page); Figshare download https://ndownloader.figshare.com/files/65013486 returned HTTP 400; not read. Would give H adsorption vs 1/2 H2 on Fe(110) by coverage.
- Lau, T. T. et al. "Many-Body Potential for Point Defect Clusters in Fe-C Alloys." Phys. Rev. Lett. 98, 215501 (2007). https://doi.org/10.1103/PhysRevLett.98.215501. Curtin espace link returned an HTML landing page, not the PDF; not pursued.
- Zhang, L. et al. "Effects of Alloying Element on Hydrogen Adsorption and Diffusion on alpha-Fe(110) Surfaces: First Principles Study." Metals 14, 487 (2024). https://doi.org/10.3390/met14050487. Downloaded (oa) but not used: its RPBE Fe lattice constant (2.781 A) and "physical adsorption" energy of H2 (-1.01 eV) look unreliable.

## D. Rate comparisons (sources for section D)

Tags: `verified-full-text` = read in the source itself (page/figure given); `verified-full-text (secondary)` = value read in the full text of a review that tabulates it (Kharlamova 2017), primary not read; `abstract-only`; `metadata-only`.

### Compilation used for most experimental Ea values

- Kharlamova MV. Investigation of growth dynamics of carbon nanotubes. Beilstein J. Nanotechnol. 8, 826-856 (2017). https://doi.org/10.3762/bjnano.8.85. Access: oa, https://www.beilstein-journals.org/bjnano/content/pdf/2190-4286-8-85.pdf (downloaded to /tmp/run8-lit/dl/D/kharlamova2017.pdf). Verified: Table 3 (pp. 844-846, chronological list of Ea, conditions and assigned rate-limiting step, range 0.1-2.8 eV) and the Ea discussion on p. 847. Key ethylene/Fe rows: Zhu 2007 2.09 eV; Bronikowski 2007 2.00/2.16 eV; Meshot 2009 1.02-1.88 eV vs preheat; Nessim 2009 0.1/0.9 eV; In 2011 2.6 eV; Yasuda 2011 2.83 eV; Chen, Davis et al. 2015 1.0-2.8 eV; van de Burgt 2014 0.25-0.76 eV; Pirard 2007 (Fe-Co) 1.35 eV.

### Experimental growth kinetics, ethylene on Fe

- Chen G, Davis RC, Kimura H, Sakurai S, Yumura M, Futaba DN, Hata K. The relationship between the growth rate and the lifetime in carbon nanotube synthesis. Nanoscale 7, 8873-8878 (2015). https://doi.org/10.1039/C5NR01125F. Access: abstract-only (RSC PDF returned 403, blocked from runner). Abstract (OpenAlex): about 330 forests; growth rate and catalyst lifetime inversely related across feedstock, concentration and temperature; ethylene and butane respond oppositely to carbon concentration. Ea from Kharlamova Table 3 p. 846: C2H4 1.0-2.8 eV (falling as C fraction rises 3 to 10%), C4H10 1.9-2.4 eV, water-assisted CVD, Fe 1.8 nm/Al2O3 40 nm, 725-825 C. Note: co-author R. C. Davis appears to be this project's PI (check with Sterling).
- Yasuda S, Futaba DN, Yamada T, Yumura M, Hata K. Nano Lett. 11, 3617-3623 (2011). https://doi.org/10.1021/nl201416c. Access: metadata-only (DOI and title from Kharlamova's reference list). Ea 2.83 eV, water-assisted SWCNT forest, C2H4 + H2 + He (+H2O), Fe 1 nm/Al2O3 10 nm, 750-850 C (Kharlamova Table 3 p. 846).
- In JB, Grigoropoulos CP, Chernov AA, Noy A. Growth kinetics of vertically aligned carbon nanotube arrays in clean oxygen-free conditions. ACS Nano 5, 9602-9610 (2011). https://doi.org/10.1021/nn2028715. Access: abstract-only (PubMed 22070618). Abstract: rate proportional to C2H4 concentration, falls monotonically with H2, set mainly by gas-phase production of an active precursor; termination time insensitive to C2H4 and H2 pressure (rules out encapsulation as main termination cause). Ea 2.6 eV, Fe 2 nm/Al2O3 30 nm, 750-850 C (Kharlamova Table 3).
- Meshot ER, Plata DL, Tawfick S, Zhang Y, Verploegen EA, Hart AJ. Engineering vertically aligned carbon nanotube growth by decoupled thermal treatment of precursor and catalyst. ACS Nano 3, 2477-2486 (2009). https://doi.org/10.1021/nn900446a. Access: abstract-only (PubMed 19691287). Abstract: preheating (Tp) of C2H4/H2 changes growth rate and terminal height, not diameter; non-monotonic lifetime vs Tp; self-similar height kinetics. Ea 1.02, 1.28, 1.44, 1.88 eV for Tp = 980, 1020, 1070, 1120 C, substrate 675-875 C, Fe 1 nm/Al2O3 10 nm (Kharlamova Table 3 p. 846).
- Meshot ER, Hart AJ. Abrupt self-termination of vertically aligned carbon nanotube growth. Appl. Phys. Lett. 92, 113107 (2008). https://doi.org/10.1063/1.2889497. Access: abstract-only. Real-time height: steady rate decay then abrupt termination with loss of alignment (SAXS); diffusion- and decay-limited models fit growth but not termination. No Ea in abstract.
- Nessim GD, Seita M, O'Brien KP, Hart AJ, Bonaparte RK, Mitchell RR, Thompson CV. Nano Lett. 9, 3398-3405 (2009). https://doi.org/10.1021/nl900675d. Access: abstract-only. Abstract: gas thermal decomposition is the rate-limiting step for low-T growth; crystalline CNTs at Tp 770 C, substrate 500 C. Ea 0.1 eV without preheat (475-600 C), 0.9 eV with preheat 650-750 C (Kharlamova Table 3; also van de Burgt 2014 arXiv p. 5).
- Zhu L, Xu J, Xiao F, Jiang H, Hess DW, Wong CP. The growth of carbon nanotube stacks in the kinetics-controlled regime. Carbon 45, 344-348 (2007). https://doi.org/10.1016/j.carbon.2006.09.014. Access: metadata-only. Ea 2.09 eV, surface reaction, C2H4 + H2 + Ar + H2O, Fe 1.5 nm/Al2O3 10 nm, 670-710 C (Kharlamova Table 3 p. 845).
- Bronikowski MJ. Longer nanotubes at lower temperatures: the influence of effective activation energies on carbon nanotube growth by thermal chemical vapor deposition. J. Phys. Chem. C 111, 17705-17712 (2007). https://doi.org/10.1021/jp071079y. Access: abstract-only (OpenAlex). Abstract: constant rate then abrupt stop; growth rate Ea 2.0 eV and deactivation Ea 3.4 eV (Al2O3 barrier), so terminal length rises as T falls; 1 mm at 600 C. C2H4 and Fe 2.5 nm, 600-700 C, 2.16 eV on SiO2 (Kharlamova Table 3).
- Bronikowski MJ. CVD growth of carbon nanotube bundle arrays. Carbon 44, 2822-2832 (2006). https://doi.org/10.1016/j.carbon.2006.03.022. Access: metadata-only (no abstract in OpenAlex, S2 or Crossref; NASA NTRS search found no copy).
- Stadermann M, Sherlock SP, In JB, ... Chernov AA, Noy A. Mechanism and kinetics of growth termination in controlled chemical vapor deposition growth of multiwall carbon nanotube arrays. Nano Lett. 9, 738-744 (2009). https://doi.org/10.1021/nl803277g. Access: abstract-only (PubMed 19146455). C2H4 in H2/H2O/Ar; rate peaks near 750 Torr total; >3000 ppm water lowers rate; max about 30 um/min; constant rate then abrupt termination, modeled by amorphous-carbon patch accumulation plus C diffusion to the tube perimeter.
- van de Burgt Y, Bellouard Y, Mandamparambil R, Dietzel A. Kinetics of laser-assisted carbon nanotube growth. Phys. Chem. Chem. Phys. (2014; volume and pages not checked). https://doi.org/10.1039/c4cp00061g. Access: oa, arXiv:1401.2341 (/tmp/run8-lit/dl/D/vandeburgt2014.pdf). Verified: Methods (1.5 nm Fe/20 nm Al2O3/Si, 808 nm laser, Ar/C2H4/H2 200/25/50 sccm = 0.73/0.09/0.18 bar); Ea 0.8 eV (surface-diffusion-limited) and 0.6 eV (dissociation-limited), Fig. 7, arXiv p. 5; 0.36 and 0.25 eV (mass-diffusion and adsorption-limited), Fig. 11; literature summary p. 5 (bulk C diffusion fcc Fe 1.53-1.57 eV, bcc Fe about 0.8 eV, surface diffusion 0.2-0.3 eV). Note: this is the closest experimental analog to laser-heated in situ growth.
- Pirard SL, Douven S, Bossuot C, Heyen G, Pirard J-P. A kinetic study of multi-walled carbon nanotube synthesis by catalytic chemical vapor deposition using a Fe-Co/Al2O3 catalyst. Carbon 45, 1167-1175 (2007). https://doi.org/10.1016/j.carbon.2007.02.021. Access: metadata-only. Ea 1.35 eV (C2H4 + H2 + He, 600-700 C), assigned to the first H abstraction from adsorbed C2H4 (Kharlamova Table 3).
- Rao R, Pierce N, Liptak D, Hooper D, Sargent G, Semiatin SL, Curtarolo S, Harutyunyan AR, Maruyama B. Revealing the impact of catalyst phase transition on carbon nanotube growth by in situ Raman spectroscopy. ACS Nano 7 (2013; pages not checked). https://doi.org/10.1021/nn304064u. Access: abstract-only. Fe and Ni catalyst lifetimes of individual SWNTs, 500-1400 C; Fe lifetime jumps near 1100 C (solid to liquid); growth from both solid and liquid catalyst depending on T.

### Other experimental Ea (other precursors or catalysts, for context)

- Puretzky AA, Geohegan DB, Jesse S, Ivanov IN, Eres G. In situ measurements and modeling of carbon nanotube array growth kinetics during chemical vapor deposition. Appl. Phys. A 81, 223-240 (2005). https://doi.org/10.1007/s00339-005-3256-7. Access: metadata-only (Springer landing page returned a bot page, blocked). Ea 2.2 eV, C2H2 + H2 + Ar, Fe 1 nm + Mo 0.2 nm/Al 10 nm, 535-900 C (Kharlamova Table 3, row [160]); Einarsson 2008 (arXiv p. 6) cites it as about 2 eV overall and 1.6 eV for bulk C diffusion.
- Einarsson E, Murakami Y, Kadowaki M, Maruyama S. Growth dynamics of vertically aligned single-walled carbon nanotubes from in situ measurements. Carbon 46, 923-930 (2008). https://doi.org/10.1016/j.carbon.2008.02.021. Access: oa, arXiv:0708.1682 (/tmp/run8-lit/dl/D/einarsson2008.pdf). Verified: ethanol on Co/Mo/quartz, 750-825 C (p. 2); exponential rate decay, tau = 4.5 +/- 2.5 min, effective growth time about 15 min (p. 5); first order in ethanol below an optimum pressure (about 1.8 kPa); Ea = 1.5 eV from initial rates at optimum pressure (p. 6, Fig. 5a).
- Wirth CT, Zhang C, Zhong G, Hofmann S, Robertson J. Diffusion- and reaction-limited growth of carbon nanotube forests. ACS Nano 3, 3560-3566 (2009). https://doi.org/10.1021/nn900613e. Access: abstract-only (OpenAlex "OA" link is an unrelated thesis). C2H2, Fe/Al2O3, 560-800 C, 1e-5 to 14 mbar; rate proportional to P^0.6; Ea < 1 eV (0.93-0.98 eV per Kharlamova p. 847); growth limited by C diffusion in the catalyst after pre-equilibrium C2H2 dissociation.
- Hofmann S, Csanyi G, Ferrari AC, Payne MC, Robertson J. Surface diffusion: the low activation energy path for nanotube growth. Phys. Rev. Lett. 95, 036101 (2005). https://doi.org/10.1103/PhysRevLett.95.036101. Access: abstract-only. PECVD CNF Ea 0.23-0.4 eV for Ni, Co, Fe (Fe 0.35 eV per Kharlamova Table 3), much lower than thermal CVD; DFT: C surface diffusion 0.4 eV on Ni and Co(111); C2H2 and CH4 dissociation barriers at least 1.3 and 0.9 eV on Ni(111).
- Chiang W-H, Sankaran RM. Microplasma synthesis of metal nanoparticles for gas-phase studies of catalyzed carbon nanotube growth. Appl. Phys. Lett. 91 (2007; article number not checked). https://doi.org/10.1063/1.2786835. Access: metadata-only. Ea 1.21 eV (Fe) and 0.76 eV (Ni), C2H2, 475-605 C (Kharlamova Table 3).
- Jourdain V, Bichara C. Current understanding of the growth of carbon nanotubes in catalytic chemical vapour deposition. Carbon 58, 2-39 (2013). https://doi.org/10.1016/j.carbon.2013.02.046. Access: oa per OpenAlex at https://hal.science/hal-01067024v1/file/Review_CCVD_CNTs_for_Carbon_final.pdf, but two plain requests timed out after 90 s (not retried further; open in a browser). Not verified.
- Qin J et al. Influencing factors and growth kinetics analysis of carbon nanotube growth on the surface of continuous fibers. Nanotechnology (2021; volume and article number not checked). https://doi.org/10.1088/1361-6528/abf50f. Access: abstract-only. C2H2 on moving carbon fiber; apparent Ea 0.67 eV.

### MD and simulation growth rates compared with experiment

- Hedman D, McLean B, Bichara C, Maruyama S, Larsson JA, Ding F. Dynamics of growing carbon nanotube interfaces probed by machine learning-enabled molecular simulations. Nat. Commun. 15 (2024; article number not checked). https://doi.org/10.1038/s41467-024-47999-7. Access: oa, but nature.com PDF returned a bot page (blocked from runner); read the arXiv version 2302.09542 (/tmp/run8-lit/dl/D/hedman2023_arxiv.pdf). Verified (arXiv pp. 3-4): DeepCNT-22 (DeePMD) MLFF; Fe55 catalyst; C monomers inserted at the catalyst center (feedstock decomposition bypassed), 5 C/ns to saturate, then 0.5-1.0 C/ns; well-formed SWCNTs at 1200-1500 K; 4.88 nm (6,5) tube in 0.852 us at 1300 K and 0.5/ns = 5730 um/s, "approximately 50 to 1000 times higher than experimentally reported growth rates" and 10-100 times lower than earlier MD; about 70 ns/day on one V100.
- Khalilov UB, Bogaerts A, Neyts EC. Atomic scale simulation of carbon nanotube nucleation from hydrocarbon precursors. Nat. Commun. 6, 10306 (2015). https://doi.org/10.1038/ncomms10306. Access: oa; nature.com blocked, read the University of Antwerp copy https://repository.uantwerpen.be/docman/irua/968f90/129975.pdf (/tmp/run8-lit/dl/D/khalilov2015_ua.pdf). Verified (pp. 5-6, Methods): ReaxFF Ni/C/H (Mueller et al.), Ni55 on a virtual Al or Si substrate (z-integrated LJ), CH4, C2H2 or C6H6 impacts, hybrid MD/tfMC (tfMC step about 0.1 A vs about 0.01 A in MD; no new impact until relaxation finishes), Bussi thermostat, 1000-2000 K. Agreement with experiment is qualitative (mechanism, H role); no rate comparison.
- Mueller JE, van Duin ACT, Goddard WA III. Application of the ReaxFF reactive force field to reactive dynamics of hydrocarbon chemisorption and decomposition. J. Phys. Chem. C 114, 5675-5685 (2010). https://doi.org/10.1021/jp9089003. Access: abstract-only. 20-120 molecules of CH4, C2H2, C2H4, C6H6, C6H12, C3H6 on a 21 A Ni468 particle; 100 ps temperature-programmed ramp 500 to 2500 K; unsaturated species chemisorb with no barrier; C-C scission by Ni insertion with C moving subsurface; CH4 and C6H12 show an activation energy; "consistent with available experimental reactivity data" (qualitative).
- Ding F, Rosen A, Bolton K. Dependence of SWNT growth mechanism on temperature and catalyst particle size: bulk versus surface diffusion. Carbon 43 (2005; pages not checked). https://doi.org/10.1016/j.carbon.2005.03.021. Access: oa preprint arXiv:cond-mat/0607797 (/tmp/run8-lit/dl/D/ding2005_arxiv.pdf). Verified (p. 2): Fe300 cluster (R = 1.0 nm), Ding-Bolton-Rosen Fe-C PES; C inserted at 1 atom per 50 ps, "more than four orders of magnitude larger than the upper limit of the CCVD experiments"; cluster melting points 1100 K (Fe300), 950 K (Fe300C30), 1000 K (Fe300C60); surface diffusion at 900 K (solid) vs bulk at 1200 K (liquid).
- Kohata I, Yoshikawa R, Hisama K, Bichara C, Otsuka K, Maruyama S. Edge dynamics in iron-cluster catalyzed growth of single-walled carbon nanotubes revealed by molecular dynamics simulations based on a neural network potential. Carbon 247, 120913 (2025). https://doi.org/10.1016/j.carbon.2025.120913. Access: abstract-only (OA on ScienceDirect, not fetched). NNP for Fe-C; defect-free growth; edge-configuration statistics; vacancy healing by adatom diffusion.
- Wang Y, Gao X, Qian H-J, Ohta Y, Wu X, Eres G, Morokuma K, Irle S. Quantum chemical simulations reveal acetylene-based growth mechanisms in the chemical vapor deposition synthesis of carbon nanotubes. Carbon 72, 22-37 (2014). https://doi.org/10.1016/j.carbon.2014.01.020. Access: metadata-only (author manuscript link on ScienceDirect returned 403, blocked). DFTB MD of C2H2 on Fe clusters with an ORNL experimental co-author (Eres); not read.
- Ohta Y, Okamoto Y, Page AJ, Irle S, Morokuma K. Quantum chemical molecular dynamics simulation of single-walled carbon nanotube cap nucleation on an iron particle. ACS Nano 3 (2009; pages not checked). https://doi.org/10.1021/nn900784f. Access: metadata-only.
- Irle S, Ohta Y, Okamoto Y, Page AJ, Wang Y, Morokuma K. Milestones in molecular dynamics simulations of single-walled carbon nanotube formation: a brief critical review. Nano Res. 2 (2009; pages not checked). https://doi.org/10.1007/s12274-009-9078-8. Access: oa per OpenAlex (link.springer.com), not fetched because Springer returned a bot page to this runner.
- Khosravifard E et al. Temperature-dependent carbon pre-nucleation on iron catalysts under CVD-like conditions: a classical molecular dynamics study. Research Square preprint (2026). https://doi.org/10.21203/rs.3.rs-8928967/v1. Access: oa (/tmp/run8-lit/dl/D/khosravifard2026.pdf). Verified p. 2-5: non-reactive (Lennard-Jones Fe-C, Tersoff SiO2) DL_POLY NVT, 971-1298 K, 1 fs, 2 ns, Berendsen; not a reactive or rate-validated model. Not useful for force-field choice.
- Glerum MWJ, Hussain S, Stallard JC, Peden J, Boies A. Kinetic reactions of carbon nanotubes at high carbon concentrations. Carbon 248, 121150 (2025). https://doi.org/10.1016/j.carbon.2025.121150. Access: Cambridge Apollo copy returned HTTP 503 (not retried). Not read.
