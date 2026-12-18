# Reference values for the MLIP benchmark: recommended targets and caveats

Simulation run 11 compares foundation MLIPs and DeepCNT-22 with the reference values below. Every number is
a row in [`reference_values.csv`](reference_values.csv); the ids in brackets point to those rows. The search
and reading log is in [`sources-reference-values.md`](sources-reference-values.md). Of the 146 rows, 105 were
checked in the full text, 36 are secondary (quoted by another paper, which the row names) and 5 are
abstract-only. Values were collected on 2026-12-11.

## How to read the targets

- **Static DFT, not experiment.** An MLIP trained on PBE-level data should be scored against static PBE
  values: 0 K, no zero-point energy (ZPE), same magnetic state. Experimental values are given beside them to
  show how far PBE itself is from reality. Most foundation MLIPs (MPtrj, Alexandria and OMat24 lineage) learned
  VASP PAW-PBE (and PBE+U for oxides, which does not apply here). DeepCNT-22 learned optB86b-vdW, so judge it
  against vdW-inclusive values where they differ (graphite, adsorption).
- **Reference states matter more than functionals.** The same carbon energy can be quoted against the isolated C
  atom, graphite (at the experimental or the PBE geometry), graphene or diamond. These differ by up to
  8 eV/atom (isolated atom) or about 0.1 eV/atom (graphite vs diamond in PBE). Each CSV row names its
  reference. For MLIPs, prefer condensed references (graphite, graphene or diamond, and FM bcc Fe). An isolated,
  spin-polarized C or H atom is far from the training data of every foundation model, so an atom-referenced
  error mixes the adsorption error with the atom error.
- **The graphite problem.** Plain PBE barely binds graphite layers (about 1 meV/atom, [REF-G2a]). Jiang and
  Carter therefore froze graphite at the experimental geometry, Buggenhoudt et al. used vdW-free PBE graphite,
  and Fang et al. used diamond minus 17 meV. An MLIP's graphite energy depends on whether its training data
  carried dispersion. Report every graphite-referenced number with the MLIP's own graphite (state its c axis),
  and also against diamond or graphene, which have no interlayer problem.
- **Magnetism.** All bcc values are for ferromagnetic (FM) Fe. For fcc Fe, PBE ranks AFMD below AFM1, FM
  low-spin and NM, and the C energetics change with the magnetic state (section 1). Most foundation MLIPs carry
  no spin, so they reproduce whatever magnetic state dominated their training data for that structure.
- **Uncertainty.** The stated uncertainty is the spread across independent DFT studies with comparable
  settings. If only one study exists, the uncertainty is a judgment and is labeled as one.

## 1. Carbon in bcc and fcc Fe

| Quantity | Recommended target | Spread and other values | Experiment |
|---|---|---|---|
| C solution enthalpy, octahedral site, FM bcc, vs graphite | **0.74 eV** (PBE-PAW, Fe128C1, relaxed cell) [REF-A1a] | 0.80 eV USPP-PW91 at fixed volume, 128 atoms; 0.55 eV with 54 atoms (derived here from Domain et al. Tables I and II) [REF-A1b]; 0.58 to 0.74 eV from cell size alone | 0.60 to 0.78 eV, 773 to 993 K (secondary) [REF-A1c] |
| E(tetrahedral) − E(octahedral), bcc | equals the migration barrier: the t-site is a first-order saddle point | 0.90 to 0.92 eV USPP-PW91; 0.79 eV PAW-PW91 [REF-A2b]; about 1.00 eV in a 16-atom cell [REF-A2a] | none |
| C migration barrier, o→t→o, bcc | **0.86 ± 0.05 eV** (PBE CI-NEB, Fe128C1) [REF-A3a, REF-A3c] | 0.83 eV PAW-PW91 [REF-A3d]; 0.92/0.90 eV USPP-PW91 [REF-A3b]; 0.79 eV PAW [REF-A2b]. DFT D0 = 1.44 to 4.09e-7 m²/s | 0.872 eV with D0 = 2e-6 m²/s (Wert 1950) [REF-A4a]; 0.81 to 0.83 eV with D0 = 1.67 to 3.94e-7 m²/s (compilation) [REF-A4b]; 0.88 eV from resistivity [REF-A4c]; 0.84 eV from Snoek relaxation (quoted in [REF-A3d]) |
| C solution enthalpy, octahedral site, fcc Fe, vs graphite | **0.20 eV** in paramagnetic fcc (disordered local moments, PBE, Fe108C1) [REF-A5b] | −0.17 eV FM high-spin, Fe32C1 [REF-A5a]; −0.10 eV FM [REF-A5b]; 0.55 eV AFMD (secondary) [REF-A5c]; t-site 1.48 eV above o-site (FM high-spin) | **0.40 ± 0.04 eV** (four studies, 0.36 to 0.43 eV; secondary) [REF-A5d] |
| C migration barrier, fcc | **0.99 eV** (FM high-spin, Fe32C1) [REF-A6a] | none read | about 1.60 eV at 0.1 wt% C (secondary) [REF-A6b] |

- **Use the barrier as the main target.** It is the best-constrained number in this set: four independent
  DFT setups give 0.79 to 0.92 eV and experiment gives 0.81 to 0.88 eV. An MLIP more than about 0.1 eV off is
  outside both the DFT and the experimental range.
- **Experimental D0 values disagree.** They span an order of magnitude: Wert's 2e-6 m²/s against 1.7 to
  3.9e-7 m²/s in later compilations. For a diffusivity benchmark, use the barrier and treat D0 as a factor-of-10
  check.
- **The experimental solution enthalpy is weakly anchored.** Jiang and Carter quote the 0.60 to 0.78 eV range
  without saying whether the measurement referred to graphite or to cementite, and the primary paper was not
  read. Treat it as a range check, not a target.
- **The solution enthalpy is reference-sensitive.** The 0.74 eV value uses PBE graphite frozen at the
  experimental geometry. Domain et al.'s fixed-volume cells give 0.55 to 0.80 eV depending on size, and
  Liyanage et al. (PRB 89, 094102 (2014), Table IV) give 1.25 eV for the octahedral site against an unclear reference, so it is not tabulated as a row. Take
  ±0.1 eV as the uncertainty and also compute the energy relative to diamond. In PBE, graphite (graphene) is
  about 0.1 eV/atom below diamond [REF-G2g], so the diamond-referenced target is about 0.6 eV. That figure is
  inferred here, not taken from a paper.
- **For fcc, the magnetic model sets the answer.** C solution enthalpies range from −0.17 eV (FM high-spin)
  through 0.20 eV (paramagnetic) to 0.55 eV (AFMD). The paramagnetic value is closest to experiment
  (0.36 to 0.43 eV) but still about 0.2 eV low.
  - A spin-free MLIP reproduces whichever magnetic state dominated its fcc training data, which in MPtrj- or
    OMat-type sets is usually FM or NM.
  - Score it against the same magnetic model where that is known, and against experiment only as a range
    check.
  - The robust qualitative checks: C dissolves far more readily in fcc than in bcc, and its migration barrier
    is higher in fcc.
- **Not found:** a DFT migration barrier for C in paramagnetic fcc Fe; the experimental D0 for austenite (Ågren
  1986 and Wells, Batz and Mehl 1950 were not read).

## 2. Cementite (Fe3C)

| Quantity | Recommended target | Spread and other values | Experiment or CALPHAD |
|---|---|---|---|
| Formation energy vs FM bcc Fe + graphite | **+0.20 ± 0.04 eV/f.u.** (+51 ± 10 meV/atom; PBE with vdW-free PBE graphite) [REF-B1g] | 0.18, 0.194 and 0.243 eV/f.u. from other PAW-GGA studies (Table I of [REF-B1g]); +20.6 meV/atom if graphite is set to PBE diamond − 17 meV [REF-B1a]; LDA −84 meV/atom [REF-B1b] | +18.8 kJ/mol per f.u. (+49 meV/atom) from calorimetry (secondary) [REF-B1d]; CALPHAD +23.5 kJ/mol at 0 K (+61 meV/atom, abstract-only) [REF-B1c] |
| Formation energy vs bcc Fe + diamond | **+0.065 eV/f.u.** (derived from Fang et al.) [REF-B1i] | about +0.10 eV/f.u. if Buggenhoudt's value is shifted by the PBE graphite-diamond offset (inferred here) | none |
| Lattice parameters a, b, c (Pnma) | **5.036, 6.721, 4.479 Å** (PBE) [REF-B2e] | ±0.02 Å across PBE studies [REF-B2a to B2d] | 5.082, 6.733, 4.512 Å (neutron diffraction, 4.2 K) |
| C interstitial, octahedral site (μC set by Fe3C in equilibrium with bcc Fe) | **0.64 eV** [REF-B4a] | 0.75 eV in a paramagnetic (SQS) estimate; other sites 1.98 to 3.20 eV | none |
| C Frenkel pair | **1.01 eV** [REF-B5a] | 1.10 and 1.22 eV at larger separations; MD (empirical potential) 0.30 eV | none |
| C migration (lowest path) and activation energy | **2.13 eV**; Q = 2.13 to 2.17 eV [REF-B6a] | MD (empirical potential) 1.26 to 1.50 eV | Q = 1.83 eV average of carburization studies (Table V of [REF-B6a]) |

- **Check the sign first.** Cementite must come out metastable, above bcc Fe + graphite, by tens of meV/atom.
  An MLIP that makes Fe3C stable has the wrong Fe-C chemistry for growth simulations.
- **Report against two references.** Give the formation energy against diamond as well as graphite (the graphite
  problem above).
- **Not found:** the energy and migration barrier of an isolated C vacancy in Fe3C (Jiang, Uberuaga and
  Srinivasan, Acta Mater. 56, 3236 (2008), behind a ScienceDirect captcha), and atomic C adsorption on cementite
  surfaces. Stoichiometric surface energies (PBE) are available: (001) 2.20, (010) 2.46, (100) 2.64 J/m²
  [REF-B3b].

## 3. Carbon on Fe(110) and Fe(100); Fe surface energies

| Quantity | Recommended target (PBE, low coverage) | Spread | Notes |
|---|---|---|---|
| C on Fe(110), long bridge, vs C atom | **−7.95 ± 0.1 eV** (1/9 ML) | −7.92 [REF-C1c], −7.98 [REF-C1b], −7.60 (PW91, 0.25 ML) [REF-C1a] | weakens strongly with coverage: −5.73 eV at 1 ML [REF-C1c] |
| C on Fe(100), fourfold hollow, vs C atom | **−8.4 ± 0.1 eV** | −8.33 [REF-C2b], −8.45 [REF-C2a] | C is fivefold coordinated |
| C on Fe(110) / Fe(100) vs graphite (graphene) | **−0.07 / −0.49 eV** vs graphite [REF-C8a]; −0.03 / −0.50 eV vs graphene [REF-C1b, REF-C2a, spread column] | as listed | the recommended MLIP form |
| Fe(100) minus Fe(110) C binding | **−0.45 ± 0.05 eV** | −0.41 to −0.47 eV | robust relative target |
| C in the subsurface octahedral site, vs C atom | −7.30 eV (110), −7.15 eV (100) at 0.11 ML [REF-C6a] | single study | |
| Surface-to-subsurface barrier | **1.18 eV (110), 1.47 eV (100)** [REF-C3a, REF-C3b] | single study | reverse barrier on (110): 0.56 eV |
| C surface hopping barrier | 0.96 eV (110), 1.45 eV (100) at 0.25 ML [REF-C7a] | 1.21 eV (PW91 estimate) and 1.08 eV (NEB, secondary) on (110) | |
| Surface energy, Fe(110) / Fe(100) | **2.45 / 2.50 ± 0.05 J/m²** [REF-C4d, REF-C5d] | 2.25 to 2.54 J/m² in the literature [REF-C4a to C4f, C5a to C5e] | (110) below (100) by about 0.05 J/m² |

- **Prefer the graphite- or graphene-referenced energies and the facet difference.** These avoid the isolated
  C atom.
- **Coverage matters.** At 0.25 ML and above, C-C repulsion changes the Fe(110) binding by up to 2 eV, so match
  the cell (3x3 for 1/9 ML) when comparing.
- **Not found:** atomic C adsorption on cementite surfaces.

## 4. Hydrogen

| Quantity | Recommended target (static) | Spread | Experiment |
|---|---|---|---|
| H on Fe(110), threefold site, vs 1/2 H2 | **−0.72 ± 0.05 eV** | −0.71 (PBE) [REF-D1f], −0.74 (PW91, 0.25 ML) [REF-D1a], −0.73 (2025 preprint) [REF-D1d] | −2.88 ± 0.05 eV vs the H atom from TDS (secondary) [REF-D1c], about −0.64 eV vs 1/2 H2 after converting with the experimental H2 dissociation energy of 4.48 eV (this table's arithmetic) |
| H on Fe(100), hollow site, vs 1/2 H2 | **−0.40 ± 0.03 eV** | −0.38 [REF-D1g], −0.42 [REF-D1e] | none |
| H solution energy, tetrahedral site, vs 1/2 H2 | **0.20 ± 0.03 eV** | 0.19 to 0.23 eV [REF-D2a to D2h]; 0.30 eV with ZPE [REF-D2h] | 0.296 eV (ZPE included; secondary) [REF-D2i] |
| E(octahedral) − E(tetrahedral) | **0.13 eV** [REF-D3b] | 0.13 to 0.14 eV [REF-D3a] | none |
| T→T migration barrier | **0.088 eV** [REF-D5a] | 0.04 to 0.13 eV; 0.042 eV with ZPE [REF-D5d] | 0.059 eV (secondary) [REF-D5c]; 0.035 to 0.142 eV including trapping [REF-D5f] |
| Surface-to-subsurface barrier | 1.02 eV (110), 0.38 eV (100) [REF-D4b] | 1.09 eV on (110) [REF-D4a] | none |

- **ZPE:** keep static values separate from ZPE-corrected ones. For the solution energy the ZPE is about
  +0.10 eV; for the T→T barrier it is about −0.05 eV, which is half the barrier.
- **Classical MD limits:** MD with an MLIP will not reproduce H diffusion below room temperature, where
  tunneling and ZPE dominate. Compare diffusivities only at high temperature.

## 5. Hydrocarbons on Fe

| Quantity | Value | Model | Source |
|---|---|---|---|
| C2H2 adsorption, Fe(100) | −2.83 eV | PW91, p(2x2), 0.25 ML, ZPE included | [REF-E4a] |
| C2H4 adsorption, Fe(100) | −0.83 eV | same | [REF-E4b] |
| C2H4* → C2H3* + H* | 0.38 eV | same, CI-NEB | [REF-E5a] |
| C2H2* → C2H* + H* | **0.38 eV (Govender) vs 0.96 eV (Lee, PBE, constrained-distance path)** | p(2x2); Lee used a 4-layer slab with adsorbates on both sides | [REF-E5b, REF-E5c] |
| C2H4* → 2CH2* | 1.41 eV (second path 1.68 eV) | PW91, ZPE | [REF-E6a] |
| C2H2* → 2CH* | **1.25 eV in both studies** | PW91 and PBE | [REF-E6b, REF-E6c] |
| C2H2 and C2H4 on Fe13 and Fe55 clusters | C2H2 −3.19 / −3.58 eV; C2H4 −1.47 / −1.72 eV | C09-vdW-DF | [REF-E1a to E2b] |

- **C-C scission is well pinned:** two independent studies agree, so use **1.25 eV ± 0.1 eV (judgment)**.
- **The first C-H scission of C2H2 is not:** the two studies give 0.38 and 0.96 eV. They may not conflict.
  - Govender et al. tabulate the step in the formation direction (Table 2a, read from the open-access PDF):
    CCH + H → HCCH, with elementary barriers of 0.86 eV forward and 0.38 eV reverse. The 0.38 eV is therefore
    measured from that step's own final geometry, which need not be the most stable C2H2.
  - In the same table, HCCH formed from CH + CH relaxes by a further 0.59 eV after the transition state.
  - If the scission starts from the most stable C2H2, its barrier could be roughly 0.8 to 0.9 eV, close to
    Lee et al.'s 0.96 eV. This is an inference here, not a published number.
  - Treat the value as open. If this step matters for the growth model, recompute it with CI-NEB at the
    MLIP's training functional, starting from the global-minimum C2H2 geometry, before using it as a target.
- **Adsorption energies are single-study PW91 values with ZPE.** Use ±0.2 eV (judgment) and compare
  trends: C2H2 binds about three times more strongly than C2H4.
- **Not found:** DFT adsorption energies and barriers for C2H2 or C2H4 on Fe(110); any CH4 dissociation barrier
  on Fe surfaces or clusters (the only value is the CH4 → C* + 4H* reaction energy on Fe(110), −1.60 eV, PW91
  [REF-E7a]); barriers on Fe13 or Fe55.

## 6. Fe and Fe-C nanoparticle melting

| Quantity | Recommended target | Notes |
|---|---|---|
| Bulk Fe melting point | **1811 K (1538 °C)** [REF-F3a; also quoted as 1809 K in REF-F1b] | Classical potentials range from 860 to 2400 K [REF-F3b]. For an MLIP using two-phase coexistence, ±100 K is a good result. |
| Fe-Fe3C eutectic | **1420 K (1147 °C) at 4.3 wt% C (17.3 at% C)** [REF-F4a; 1421 K quoted in REF-F1b] | Secondary sources only; Okamoto 1992 was not read. |
| Fe cluster melting vs size | trend only: Fe300 about 1100 K, Fe5000 1400 K, Fe10000 1440 K, with Tm ∝ N^(−1/3) (∝ 1/d) [REF-F1a, REF-F1b, REF-F2a, REF-F5a] | Every number here comes from simulations with empirical potentials whose bulk limits (about 1416 to 1800 K) differ from experiment. |
| Lowering by dissolved C | 100 to 150 K at 9 to 17 at% C for Fe300 [REF-F1a] | same empirical potential |

- **No experimental measurement of Fe nanoparticle melting against size was verified.** Harutyunyan et al.
  (APL 2005) and Ding, Bolton and Rosen (JVST A 2004) were not read: the AIP site showed a Cloudflare
  security check, which was not solved. Carbon-oversaturated particles reportedly liquefy at 873 to 973 K (secondary)
  [REF-F6a].
- **Use the same melting protocol for the MLIP and the reference.** Cluster melting points depend on the
  criterion, the heating rate and magic sizes.

## 7. Carbon nanostructures

| Quantity | Recommended target | Spread |
|---|---|---|
| CNT curvature energy | **α = 2.1 ± 0.1 eV·Å²/atom in E = α/R²**, i.e. **8.4 ± 0.4 eV·Å²/atom in E = α/d²** | 2.04 to 2.14 [REF-G1a, G1b, G1c] |
| Graphite interlayer binding | PBE about 1 meV/atom [REF-G2a]; physical **50 ± 10 meV/atom** | RPA 48, DMC 56, experiment 52 ± 5 meV/atom; optB86b-vdW about 65 [REF-G2b to G2h] |
| C60 vs graphene | **0.38 to 0.41 eV/atom** | gas-phase C60 vs graphite 0.44 eV/atom (NIST, secondary); crystalline C60 vs graphite 0.394 eV/atom (abstract-only) [REF-G3a to G3e] |
| (10,0) caps that obey the isolated-pentagon rule, vs graphene | **0.29 ± 0.01 eV/atom**, plus about 1.5 eV per adjacent-pentagon pair [REF-G4a] | |
| SWCNT end on an Fe cluster, per edge bond | **about −2 eV per C-Fe bond** | −2.1 to −2.3 eV per bond, caps on Fe55, PBE [REF-G5a]; −2.92 eV for (5,0) on Fe13 and −1.82 eV for (5,5) on Fe55, PW91 [REF-G5c, REF-G5d] |
| Graphene on Fe(110) | −0.89 J/m², i.e. −149 meV per C atom at 2.11 Å [REF-G5b] | PBE+D2, single study |

- **SWCNT-end adhesion depends strongly on the model.** Single-atom and ring models of the cluster overestimate
  it (Larsson et al.), so compare with full-cluster values computed in the same way.
- **Graphene-referenced and graphite-referenced values differ** by the interlayer binding, which PBE nearly
  zeroes but a vdW-trained model like DeepCNT-22 does not. Always state which reference was used.
- **Not found:** the Ding et al. Nano Lett. 2008 adhesion table (behind an ACS captcha); graphene or caps on
  Fe3C.

## 8. Bulk bcc Fe

| Quantity | Recommended target (PBE) | Spread | Experiment |
|---|---|---|---|
| Lattice constant | **2.832 ± 0.005 Å** | 2.83 to 2.835 Å (PAW, all-electron); 2.854 Å with USPP-PW91 [REF-H1a to H1g] | 2.855 Å at 0 K; 2.8665 Å at room temperature |
| Magnetic moment | **2.2 ± 0.05 μB** | 2.16 to 2.21 μB; 2.32 μB with USPP-PW91 | 2.22 μB |
| Bulk modulus | **198 GPa (all-electron PBE)**, uncertainty ±15 GPa | 174 GPa (PAW-PBE, Jiang and Carter; FLAPW-PW91) to 200 GPa [REF-H3a, H3b, H1f, H4c] | 168 to 175 GPa |
| AFM fcc − FM bcc | **0.10 eV/atom** (FLAPW-GGA) [REF-H4c] | single study | about 60 meV/atom at 0 K, an experiment-based estimate in Fu and Singh 2018 (Table I footnote; see REF-H4b) |
| NM fcc − FM bcc | unresolved: 60 or 156 meV/atom [REF-H4a, REF-H4b] | | |
| NM bcc − FM bcc (magnetic energy scale) | **0.46 eV/atom** (FLAPW-GGA); AFM bcc 0.44 eV/atom [REF-H6a] | single study | none |

- **Bulk modulus:** the 174 to 200 GPa spread comes mostly from the equation-of-state fit range, so fit the MLIP
  over ±1% in lattice constant and use the all-electron value.
- **fcc-bcc energy differences:** recompute the NM and AFMD energies with the MLIP's training settings
  (VASP PAW-PBE) rather than trust either NM literature number. A sign check is robust: FM bcc must be lowest
  by at least 50 meV/atom.

## Values that rest on abstract-only or secondary sources

- **Abstract-only:**
  - CALPHAD and DFT formation enthalpies of Fe3C (Hallstedt et al. 2010) [REF-B1c, B1e].
  - Calorimetric C60 formation enthalpies [REF-G3a, G3b].
  - Graphite interlayer energy from mesoscopic deformation [REF-G2f].
- **Secondary:**
  - Experimental C solubility in alpha-Fe [REF-A1c] and in austenite [REF-A5d], C in AFMD fcc Fe [REF-A5c],
    and C diffusion in austenite [REF-A6b].
  - The Landolt-Börnstein compilation of C diffusion in alpha-Fe and the 0.88 eV resistivity value
    [REF-A4b, A4c].
  - Experimental Fe3C formation enthalpies and lattice parameters [REF-B1d, B1f, B1h, B2b].
  - Chiou and Carter's Fe3C surface energies [REF-B3a] and other DFT surface energies tabulated by Dragoni et
    al. [REF-C4c, C5c].
  - The experimental H solubility, H diffusion and H adsorption values, and several DFT H values
    [REF-D1c, D2b to D2f, D2i, D5c, D5e, D5f].
  - CH4 on Fe13 [REF-E3a].
  - Bulk Fe melting and the Fe-C eutectic [REF-F3a, F4a]; oversaturated-particle melting [REF-F6a].
  - The Hedman and Larsson curvature coefficient [REF-G1b], RPA graphite [REF-G2b], C60 PBE and experiment
    [REF-G3c to G3e], and Reich CPL 2006 cap-edge energies [REF-G4b].
  - The Delta-project all-electron bcc Fe numbers [REF-H1d, H3b] and the experimental moment [REF-H2c].

## Not found or not read

| Paper or value | Why |
|---|---|
| Isolated C-vacancy energetics in Fe3C (Jiang, Uberuaga, Srinivasan 2008) | ScienceDirect captcha |
| C on cementite surfaces (Broos et al. 2020; Yang et al. 2017) | RSC security check (Yang); Broos not reached from the runner |
| SWCNT-Fe adhesion table (Ding et al. Nano Lett. 2008) | ACS captcha |
| Experimental Fe nanoparticle melting against size (Harutyunyan et al. 2005; Ding, Bolton, Rosen JVST A 2004) | AIP security check |
| CH4 dissociation barriers on Fe | No value found |
| C2Hx energetics on Fe(110) | No value found |
| DFT C migration barrier in paramagnetic fcc Fe | No value found |
| NM fcc − FM bcc energy | Two conflicting PBE values; not resolved |
| Experimental D0 for C in austenite (Ågren 1986) | Not read |
