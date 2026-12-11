#!/usr/bin/env python3
"""Write /tmp/run8-lit/reference_values.csv (section C) from the rows below."""
import csv

H = ["quantity", "system", "value", "unit", "method", "reference_doi", "location_in_source", "tag"]
XU = "10.1016/j.susc.2017.09.002"
XUL = "OSTI accepted manuscript 1398766"
LIY = "10.1103/PhysRevB.89.094102"
LIYL = "arXiv:1202.3068v7"
DRA = "10.1103/PhysRevMaterials.2.013808"
DRAL = "arXiv:1706.10229v1"
HEP = "10.1103/PhysRevB.88.024115"
HEPL = "arXiv:1301.5317v1"
ZOU = "10.1007/s11244-012-9796-0"
ZOUL = "OSTI 1081572 (publisher version)"
SAM = "10.1103/PhysRevB.99.014110"
SAML = "OSTI accepted manuscript 1503200"
GOV = "10.3390/molecules18043806"
ORB = "10.1021/acs.inorgchem.4c01830"
SHIN = "10.1063/1.4867544"
SHINL = "arXiv:1401.0105v2"
KHO = "10.3390/ma13102288"
V = "verified-full-text"
A = "abstract-only"

rows = [
    # ---------------- C1: C on Fe(110) and Fe(100)
    ["C adsorption energy, long-bridge site (preferred), vs gas-phase C atom", "C/Fe(110), 0.25 ML, 4-layer p(2x2) slab", "-7.60", "eV", "DFT GGA-PW91 (USPP)", XU, f"Table 1, p. 6; text p. 13 ({XUL})", V],
    ["C adsorption energy, long-bridge site, vs gas-phase C atom", "C/Fe(110), 0.25 ML", "-6.99", "eV", "DFT RPBE (non-self-consistent RPBE energies)", XU, f"Table 1, p. 6 ({XUL})", V],
    ["C adsorption energy, top site (metastable), vs gas-phase C atom", "C/Fe(110), 0.25 ML", "-5.23", "eV", "DFT GGA-PW91", XU, f"Table 1, p. 6 ({XUL})", V],
    ["C surface diffusion barrier, lb->sb->lb", "C/Fe(110)", "1.21", "eV", "DFT GGA-PW91 (RPBE 1.12)", XU, f"Table 4, p. 10; text p. 13 ({XUL})", V],
    ["C surface diffusion barrier on Fe(110), quoted (Sahputra et al., NEB)", "C/Fe(110)", "1.08", "eV", "DFT NEB (quoted-in)", XU, f"text p. 13 ({XUL}), citing its ref. 120", V],
    ["C adsorption energy, 4-fold hollow (preferred), vs gas-phase C atom", "C/Fe(100), 0.06 ML", "-7.1", "eV", "DFT RPBE (VASP, 400 eV)", "10.1021/acs.jpcc.3c01761", "Sec. 3, p. 16 (OSTI accepted manuscript 1992570); weakens by about 0.12 eV at 1 ML", V],
    ["C preferred sites: long bridge on Fe(110), fourfold hollow on Fe(100); C binds more strongly to Fe(100)", "C/Fe(110), C/Fe(100)", "qualitative", "-", "DFT GGA-PAW spin-polarized", "10.1103/PhysRevB.71.045402", "abstract (note: this is PRB 71, 045402 (2005); Surf. Sci. 583, 60 (2005) is Jiang & Carter on H2S/Fe(110))", A],
    ["C diffusion barrier surface -> subsurface octahedral", "C/Fe(110)", "1.18", "eV", "DFT GGA-PAW spin-polarized", "10.1103/PhysRevB.71.045402", "abstract", A],
    ["C diffusion barrier surface -> subsurface octahedral", "C/Fe(100)", "1.47", "eV", "DFT GGA-PAW spin-polarized", "10.1103/PhysRevB.71.045402", "abstract", A],
    # ---------------- C2: C in bcc Fe
    ["C solution energy, octahedral, vs graphite", "C in bcc FM Fe (dilute)", "0.70", "eV", "DFT GGA-PW91 (VASP); computed vs diamond then shifted by 20 meV/atom diamond-graphite (expt)", HEP, f"Table V caption and text, p. 8 ({HEPL})", V],
    ["C solution enthalpy in ferrite, vs graphite (experiment, Shumilov et al. as quoted)", "C in alpha-Fe", "0.60-0.78", "eV", "experiment (quoted-in)", HEP, f"text p. 8 ({HEPL}), citing its refs 33 and 65", V],
    ["C solution enthalpy, octahedral (reference state not stated in abstract)", "C in bcc FM Fe, Fe128C", "0.74", "eV", "DFT GGA-PAW", "10.1103/PhysRevB.67.214103", "abstract", A],
    ["C solution enthalpy, octahedral, in austenite (FM high-spin fcc)", "C in fcc FM-HS Fe, Fe32C", "-0.17", "eV", "DFT GGA-PAW", "10.1103/PhysRevB.67.214103", "abstract", A],
    ["C interstitial formation energy, octahedral, mu_C set by bcc Fe + Fe3C equilibrium (not graphite)", "C in bcc Fe, 128-atom cell", "0.58", "eV", "DFT GGA-PAW (VASP, 400 eV), est. error 0.1-0.2 eV", "10.1103/PhysRevLett.96.175501", "Table I, p. 2 (arXiv:cond-mat/0512598)", V],
    ["C interstitial formation energy, octahedral, vs most stable C bulk phase", "C in bcc Fe", "1.25", "eV", "DFT GGA-PBE (VASP-PAW); cell size not checked, much higher than converged values", LIY, f"Table IV, p. 6 ({LIYL})", V],
    ["C interstitial formation energy, tetrahedral, vs most stable C bulk phase", "C in bcc Fe", "2.14", "eV", "DFT GGA-PBE (VASP-PAW)", LIY, f"Table IV, p. 6 ({LIYL})", V],
    ["C migration barrier, octahedral->tetrahedral->octahedral", "C in bcc FM Fe, Fe128C", "0.86", "eV", "DFT GGA-PAW (CI-NEB)", "10.1103/PhysRevB.67.214103", "abstract", A],
    ["C migration barrier (Domain, Becquart, Foct 2004, as quoted)", "C in bcc Fe", "0.90", "eV", "DFT (quoted-in)", HEP, f"p. 2 ({HEPL}), citing its ref. 34 = 10.1103/PhysRevB.69.144112", V],
    ["C migration barrier (Fu et al. 2008, as quoted)", "C in bcc Fe", "0.87", "eV", "DFT (quoted-in)", HEP, f"p. 2 ({HEPL}), citing its ref. 37", V],
    ["C migration barrier (Jiang & Carter 2003; Lau et al. 2007, as quoted)", "C in bcc Fe", "0.86", "eV", "DFT (quoted-in)", HEP, f"p. 2 ({HEPL}), citing its refs 33 and 36", V],
    ["C diffusion activation energy in alpha-Fe (experiment: Wert 1950; Takaki et al., as quoted)", "C in alpha-Fe", "0.87", "eV", "experiment (quoted-in)", HEP, f"p. 2 ({HEPL}), citing its refs 2 and 38 (Wert, Phys. Rev. 79, 601 (1950))", V],
    ["C diffusion activation energy in alpha-Fe (experiment, as quoted)", "C in alpha-Fe", "0.87", "eV", "experiment (quoted-in)", "10.1103/PhysRevB.67.214103", "abstract", A],
    # ---------------- C3: Fe3C
    ["Fe3C formation enthalpy vs bcc Fe + graphite (experiment, Meschel & Kleppa, J. Alloys Compd. 257, 227 (1997), as quoted)", "theta-Fe3C", "0.05", "eV/atom", "calorimetry (quoted-in)", LIY, f"Table IV, p. 6 ({LIYL}), footnote a", V],
    ["Fe3C formation enthalpy vs bcc Fe + graphite", "theta-Fe3C", "0.01", "eV/atom", "DFT GGA-PBE (VASP-PAW)", LIY, f"Table IV, p. 6 ({LIYL})", V],
    ["Fe3C heat of formation (experiment, Miyamoto et al. Acta Mater. 55, 5027 (2007), as quoted; per formula unit inferred)", "theta-Fe3C", "4.37", "kcal/mol", "experiment (quoted-in)", ZOU, f"p. 394 ({ZOUL})", V],
    ["Fe3C heat of formation (QM: Henriksson, Sandberg, Wallenius APL 93, 191912 (2008), as quoted)", "theta-Fe3C", "4.14", "kcal/mol", "DFT (quoted-in)", ZOU, f"p. 394 ({ZOUL})", V],
    ["Fe3C heat of formation from the Zou 2012 ReaxFF set (for comparison)", "theta-Fe3C", "5.94", "kcal/mol", "ReaxFF (Zou, van Duin, Sorescu 2012)", ZOU, f"p. 394 ({ZOUL})", V],
    ["Fe3C lattice parameter a (Pnma; experiment, Wood et al. 2004 via Shein et al.)", "theta-Fe3C", "5.08", "angstrom", "neutron diffraction (quoted-in); Wood et al. doi:10.1107/S0021889803024695", LIY, f"Table IV, p. 6 ({LIYL}), footnote l", V],
    ["Fe3C lattice parameter b (experiment, as above)", "theta-Fe3C", "6.73", "angstrom", "neutron diffraction (quoted-in)", LIY, f"Table IV, p. 6 ({LIYL})", V],
    ["Fe3C lattice parameter c (experiment, as above)", "theta-Fe3C", "4.52", "angstrom", "neutron diffraction (quoted-in)", LIY, f"Table IV, p. 6 ({LIYL})", V],
    ["Fe3C lattice parameter a (DFT, Shein et al. Physica B 371, 126 (2006))", "theta-Fe3C", "5.06", "angstrom", "DFT (quoted-in)", LIY, f"Table IV, p. 6 ({LIYL}), footnote b", V],
    ["Fe3C lattice parameter b (DFT, Shein et al.)", "theta-Fe3C", "6.70", "angstrom", "DFT (quoted-in)", LIY, f"Table IV, p. 6 ({LIYL})", V],
    ["Fe3C lattice parameter c (DFT, Shein et al.)", "theta-Fe3C", "4.51", "angstrom", "DFT (quoted-in)", LIY, f"Table IV, p. 6 ({LIYL})", V],
    ["Fe3C equilibrium volume (experiment / DFT)", "theta-Fe3C", "9.67 / 9.56", "angstrom^3/atom", "experiment (Wood) / DFT (Shein), quoted-in", LIY, f"Table IV, p. 6 ({LIYL})", V],
    ["Fe3C polycrystalline bulk modulus (experiment, Li et al. / DFT)", "theta-Fe3C", "174+-6 / 224", "GPa", "experiment (quoted-in) / DFT", LIY, f"Table IV, p. 6 ({LIYL}), footnote d", V],
    # ---------------- C4: H on Fe(110), H2 on Fe(100), H in bcc Fe
    ["H adsorption energy, 3-fold hollow (preferred), vs gas-phase H atom", "H/Fe(110), 0.25 ML", "-3.02", "eV", "DFT GGA-PW91 (RPBE -2.86)", XU, f"Table 1, p. 6; text p. 13 ({XUL})", V],
    ["H adsorption energy vs gas-phase H atom, from H2 TDS (Kurz & Hudson, Surf. Sci. 195, 31 (1988), doi:10.1016/0039-6028(88)90778-9)", "H/Fe(110)", "-2.88 +- 0.05", "eV", "experiment, TDS (quoted-in)", XU, f"Table 1 footnote e, p. 6; text p. 13 ({XUL})", V],
    ["H surface diffusion barrier, hollow->sb->hollow", "H/Fe(110)", "0.18", "eV", "DFT GGA-PW91 (RPBE 0.21)", XU, f"Table 4, p. 10 ({XUL})", V],
    ["H2 dissociation barrier on Fe(100), H2 over top site -> two hollow sites (Sorescu, Catal. Today 105, 44 (2005), as quoted)", "H2/Fe(100)", "3.87", "kcal/mol", "DFT GGA (quoted-in); ReaxFF Zou 2012 gives 4.06", ZOU, f"p. 395 ({ZOUL})", V],
    ["H2 dissociative chemisorption reaction energy on Fe(100), same pathway (Sorescu 2005, as quoted)", "H2/Fe(100)", "about -15", "kcal/mol", "DFT GGA (quoted-in); ReaxFF Zou 2012 gives -16.99", ZOU, f"p. 395 ({ZOUL})", V],
    ["H solution energy, tetrahedral site, vs 1/2 H2, no ZPE", "H in bcc FM Fe, 3x3x3 cell (54 Fe)", "0.24", "eV", "DFT GGA-PBE (VASP-PAW, 500 eV)", SAM, f"Table 1, OSTI PDF p. 14 ({SAML})", V],
    ["H solution energy, tetrahedral site, vs 1/2 H2, ZPE-corrected", "H in bcc FM Fe", "0.35", "eV", "DFT GGA-PBE + harmonic ZPE", SAM, f"Table 1, OSTI PDF p. 14 ({SAML})", V],
    ["H solution energy, octahedral site, vs 1/2 H2, no ZPE", "H in bcc FM Fe", "0.39", "eV", "DFT GGA-PBE", SAM, f"Table 1, OSTI PDF p. 14 ({SAML}); T-O difference about 0.15 eV vs 0.13 eV of Jiang & Carter", V],
    ["H solution enthalpy in alpha-Fe (experiment as quoted, refs: Ohsawa et al.; Fukai 2005 book)", "H in alpha-Fe", "0.25", "eV", "experiment (quoted-in)", SAM, f"text below Table 1, OSTI PDF p. 14 ({SAML})", V],
    ["H migration barrier, tetrahedral->tetrahedral, no ZPE", "H in bcc Fe", "0.088", "eV", "DFT GGA (Du et al. PRB 84, 144121 (2011)); used in kMC", "10.1103/PhysRevB.86.174110", "p. 3-4 (arXiv:1206.2314v1); p. 1 notes about 0.1 eV from Du 2011 and Jiang & Carter 2004", V],
    ["H migration barriers T-O-T / T-T, ZPE-corrected (Hayward & Fu, PRB 87, 174103 (2013), as quoted)", "H in bcc Fe", "0.035 / 0.044", "eV", "DFT + ZPE (quoted-in)", SAM, f"OSTI PDF p. 6 ({SAML})", V],
    ["H effective diffusion activation energy in pure Fe from kMC (300-1000 K)", "H in bcc Fe", "0.046", "eV", "kMC on DFT-PBE ZPE-corrected barriers", SAM, f"Table 3, OSTI PDF p. 24-25 ({SAML})", V],
    ["H prefers tetrahedral site; dissolution endothermic; T->T curved path (no numbers in abstract)", "H in bcc FM Fe", "qualitative", "-", "DFT GGA-PAW", "10.1103/PhysRevB.70.064102", "abstract", A],
    # ---------------- C5: hydrocarbons on Fe
    ["CH adsorption energy, long bridge, vs gas-phase CH", "CH/Fe(110), 0.25 ML", "-6.85", "eV", "DFT GGA-PW91 (RPBE -6.24)", XU, f"Table 2, p. 7 ({XUL})", V],
    ["CH2 adsorption energy, hollow, vs gas-phase CH2", "CH2/Fe(110), 0.25 ML", "-4.32", "eV", "DFT GGA-PW91 (RPBE -3.75)", XU, f"Table 2, p. 7 ({XUL})", V],
    ["CH3 adsorption energy, hollow, vs gas-phase CH3", "CH3/Fe(110), 0.25 ML", "-2.09", "eV", "DFT GGA-PW91 (RPBE -1.60)", XU, f"Table 2, p. 7 ({XUL})", V],
    ["CH surface diffusion barrier / CH3 surface diffusion barrier", "CHx/Fe(110)", "0.68 / 0.17", "eV", "DFT GGA-PW91", XU, f"Table 4, p. 10 ({XUL})", V],
    ["CH4: no stable chemisorbed state", "CH4/Fe(110)", "qualitative", "-", "DFT GGA-PW91", XU, "abstract and p. 1", V],
    ["C2H4 binding energy (most stable, tilted pi / di-sigma), vs gas C2H4 + cluster", "C2H4 on icosahedral Fe55", "-166", "kJ/mol", "DFT C09-vdW-DF (GPAW, PAW)", ORB, "Sec. 3.2 text and Fig. 2 (Europe PMC full-text XML, PMC11270998)", V],
    ["C2H2 binding energy (diagonal fourfold hollow), vs gas C2H2 + cluster", "C2H2 on icosahedral Fe55", "-345", "kJ/mol", "DFT C09-vdW-DF (GPAW)", ORB, "Sec. 3.2 text and Fig. 2 (Europe PMC XML)", V],
    ["C2H4 / C2H2 binding energy", "fcc(111) Fe surface", "-171 / -375", "kJ/mol", "DFT C09-vdW-DF (GPAW)", ORB, "Sec. 3.2 text (Europe PMC XML); details in its SI Sec. 2", V],
    ["C2H4 / C2H2 binding energy range over Fe_n (n = 3-10, 13, 55)", "Fe clusters", "-130 to -170 / -230 to -350", "kJ/mol", "DFT C09-vdW-DF (GPAW)", ORB, "Sec. 3.2 text (Europe PMC XML)", V],
    ["Dicarbon (C2) adsorption energy, most stable C2Hx species", "C2/Fe(100)", "-8.78", "eV", "DFT GGA-PW91 (VASP)", GOV, "Sec. 2.1, p. 3809 (Table 1 itself is an image, not extracted)", V],
    ["Ethynyl (CCH) / ethylidyne (CCH3) adsorption energy", "C2Hx/Fe(100)", "-6.28 / -6.26", "eV", "DFT GGA-PW91", GOV, "Sec. 2.1, p. 3809", V],
    ["C-C coupling barriers CH2+CH3 / CH+CH3 / C+CH3", "Fe(100)", "0.71 / 0.58 / 0.49", "eV", "DFT GGA-PW91 (NEB)", GOV, "Sec. 2.5, p. 3816", V],
    ["Ethylidene (CHCH3) C-C scission barrier / C-H scission barrier", "Fe(100)", "0.04 / 0.02", "eV", "DFT GGA-PW91", GOV, "Sec. 2.5, p. 3816-3817", V],
    ["Ethyl -> ethylene + H (beta-H elimination) barrier; ethyl -> ethane hydrogenation barrier", "Fe(100)", "0.66 / 0.86", "eV", "DFT GGA-PW91", GOV, "Sec. 2.5, p. 3816", V],
    # ---------------- C6: bcc Fe, carbon allotropes
    ["bcc Fe lattice constant, 0 K (experiment, Basinski et al. 1955, as quoted)", "alpha-Fe", "2.855", "angstrom", "experiment (quoted-in)", DRA, f"Table III, p. 7 ({DRAL})", V],
    ["bcc Fe lattice constant, room temperature (experiment, as quoted)", "alpha-Fe", "2.866", "angstrom", "experiment (quoted-in)", XU, f"p. 4 ({XUL})", V],
    ["bcc Fe lattice constant", "alpha-Fe, FM", "2.8347", "angstrom", "DFT GGA-PBE (no ZPE; 2.8397 with ZPE)", DRA, f"Table III, p. 7 ({DRAL})", V],
    ["bcc Fe lattice constant", "alpha-Fe, FM", "2.850", "angstrom", "DFT GGA-PW91 (USPP)", XU, f"p. 4 ({XUL})", V],
    ["bcc Fe lattice constant: expt / DFT-USPP / DFT-PAW / ReaxFF (Zou 2012)", "alpha-Fe", "2.86 / 2.86 / 2.83 / 2.84", "angstrom", "experiment (Acet et al. 1994) / DFT GGA / ReaxFF", ZOU, f"p. 393 ({ZOUL})", V],
    ["bcc Fe cohesive energy (experiment, Kittel via Lee et al.)", "alpha-Fe", "4.28", "eV/atom", "experiment (quoted-in)", LIY, f"Table II, p. 4 ({LIYL})", V],
    ["bcc Fe bulk modulus, 0 K (experiment, Adams et al. JAP 100, 113530 (2006), as quoted)", "alpha-Fe", "170.3", "GPa", "experiment (quoted-in)", DRA, f"Table III, p. 7 ({DRAL})", V],
    ["bcc Fe bulk modulus (experiment range, as quoted by Lee et al.)", "alpha-Fe", "166-173", "GPa", "experiment (quoted-in)", LIY, f"Table II, p. 4 ({LIYL})", V],
    ["bcc Fe bulk modulus", "alpha-Fe, FM", "199.8", "GPa", "DFT GGA-PBE (no ZPE; 194.6 with ZPE)", DRA, f"Table III, p. 7 ({DRAL})", V],
    ["bcc Fe mono-vacancy formation energy", "alpha-Fe", "2.22", "eV", "DFT GGA-PBE (this work in Dragoni et al.)", DRA, f"Table IV, p. 16 ({DRAL})", V],
    ["bcc Fe mono-vacancy formation energy (other DFT, Tateyama & Ohno 2003 / Forst et al. 2006)", "alpha-Fe", "2.10 / 2.02", "eV", "DFT GGA", DRA, f"Table IV, p. 16 ({DRAL}); Forst value: Table I p. 2 of arXiv:cond-mat/0512598", V],
    ["bcc Fe mono-vacancy formation energy (experiment: Matter et al. 1979; De Schepper et al. 1983, as quoted)", "alpha-Fe", "1.6 / 2.2", "eV", "positron annihilation (quoted-in)", DRA, f"Table IV, p. 16 ({DRAL})", V],
    ["bcc Fe mono-vacancy migration barrier, 1NN (other DFT, as quoted)", "alpha-Fe", "0.64 / 0.67", "eV", "DFT (quoted-in)", DRA, f"Table IV, p. 16 ({DRAL})", V],
    ["bcc Fe surface energy (110) / (100)", "alpha-Fe", "2.495 / 2.543", "J/m^2", "DFT GGA-PBE", DRA, f"Table IV, p. 16 ({DRAL})", V],
    ["bcc Fe surface energy (100) / (110), per surface atom (Blonski & Kiejna 2007, as quoted)", "alpha-Fe", "14.38 / 9.78", "kcal/mol", "DFT (quoted-in); ReaxFF Zou 2012 gives 14.5 / 9.96", ZOU, f"p. 394 ({ZOUL})", V],
    ["fcc - bcc energy difference (FM phases)", "Fe", "3.64", "kcal/mol", "DFT (Jiang & Carter 2003 EOS, as used by Zou); ReaxFF Zou 2012 gives 3.17", ZOU, f"p. 393 ({ZOUL})", V],
    ["graphite cohesive energy (experiment, Brewer LBL-3720)", "graphite", "7.374", "eV/atom", "experiment (quoted-in)", SHIN, f"Table I, p. 12 ({SHINL})", V],
    ["diamond cohesive energy (experiment, Brewer LBL-3720)", "diamond", "7.346", "eV/atom", "experiment (quoted-in)", SHIN, f"Table I, p. 12 ({SHINL})", V],
    ["diamond cohesive energy (experiment, via Fahy et al.)", "diamond", "7.37", "eV/atom", "experiment (quoted-in)", LIY, f"Table II, p. 4 ({LIYL})", V],
    ["graphene cohesive energy", "graphene", "7.464 (DMC) / 7.298 (DMC+ZPE) / 7.906 (PBE)", "eV/atom", "diffusion Monte Carlo / PBE", SHIN, f"Table I, p. 12 ({SHINL})", V],
    ["diamond cohesive energy", "diamond", "7.503 (DMC) / 7.327 (DMC+ZPE) / 7.778 (PBE)", "eV/atom", "diffusion Monte Carlo / PBE", SHIN, f"Table I, p. 12 ({SHINL})", V],
    ["graphite interlayer binding energy", "graphite", "0.056", "eV/atom", "DMC (quoted-in)", SHIN, f"Table I caption, p. 12 ({SHINL})", V],
    ["diamond - graphite cohesive energy difference at 0 K (experiment as quoted from Dick et al. 2011)", "C", "0.020", "eV/atom", "experiment (quoted-in)", HEP, f"p. 8 ({HEPL})", V],
    ["graphite lattice constants a / c (experiment, as quoted)", "graphite", "2.461 / 6.709", "angstrom", "experiment (quoted-in)", LIY, f"Table II, p. 4 ({LIYL})", V],
    ["diamond lattice constant (experiment, as quoted)", "diamond", "3.567", "angstrom", "experiment (quoted-in)", LIY, f"Table II, p. 4 ({LIYL})", V],
    # ---------------- Kholtobina et al. 2020 (H in bcc Fe review + own PBE)
    ["H solution energy, tetrahedral site, vs 1/2 H2, no ZPE, dilute limit (4x4x4 cell: 0.23)", "H in bcc FM Fe", "0.22", "eV", "DFT GGA-PBE (VASP), extrapolated to infinite cell", KHO, "Table 3 and text, p. 10", V],
    ["H solution energy, tetrahedral site, other DFT values (as quoted)", "H in bcc FM Fe", "0.19 / 0.21 / 0.23 / 0.27", "eV", "DFT (quoted-in)", KHO, "Table 3, p. 10", V],
    ["H solution energy, octahedral site, vs 1/2 H2", "H in bcc FM Fe", "0.37", "eV", "DFT GGA-PBE (4x4x4 cell); others 0.26-0.35", KHO, "Table 3, p. 10", V],
    ["H solution enthalpy in alpha-Fe, experiment extrapolated to 0 K (value with ZPE removed in parentheses)", "H in alpha-Fe", "0.30 (0.20); 0.28 (0.18)", "eV", "experiment (quoted-in; two data sets, refs 110-112 of source); ZPE of tetrahedral H = 0.10 eV (Hayward & Fu)", KHO, "Table 3, p. 10; ZPE note p. 11", V],
    ["H diffusion barrier surface -> subsurface, Fe(110) / Fe(100) (Jiang & Carter 2004, as quoted); reverse about 0.03", "H/Fe(110), H/Fe(100)", "1.02 / 0.38", "eV", "DFT GGA-PAW (quoted-in)", KHO, "Introduction, p. 2", V],
    ["bcc Fe lattice constant, 0 K: expt (Haas et al. 2009, as quoted) / DFT-PBE this work", "alpha-Fe", "2.853 / 2.831", "angstrom", "experiment (quoted-in) / DFT GGA-PBE", KHO, "Table 1, p. 8", V],
    ["bcc Fe bulk modulus: expt 3.2 K (Rayne 1961, as quoted) / DFT-PBE this work", "alpha-Fe", "173 / 181", "GPa", "experiment (quoted-in) / DFT GGA-PBE", KHO, "Table 1, p. 8", V],
    ["bcc Fe mono-vacancy formation energy: DFT-PBE this work (other DFT 1.86-2.39)", "alpha-Fe", "2.02", "eV", "DFT GGA-PBE", KHO, "Table 2, p. 9", V],
    ["bcc Fe mono-vacancy formation energy, experiments (as quoted)", "alpha-Fe", "1.4 / 1.5 / 1.6 / 1.61-1.75 / 1.7 / 2.00", "eV", "experiment (quoted-in)", KHO, "Table 2, p. 9", V],
]

with open("/tmp/run8-lit/reference_values.csv", "w", newline="") as f:
    w = csv.writer(f, quoting=csv.QUOTE_MINIMAL)
    w.writerow(H)
    for r in rows:
        assert len(r) == 8, r
        w.writerow(r)
print(len(rows), "rows")
