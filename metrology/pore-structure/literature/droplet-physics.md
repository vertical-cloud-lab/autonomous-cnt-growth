# Droplet and wicking physics for a pore-structure drop test on CNT forests

**Status (2026-12-31, issue 122): literature synthesis, agent-written, nothing accepted.** Scope: the physics of a
small liquid drop (0.1 to 1 uL, probably an oil) placed on the plain "twin" piece and filmed while it soaks in, to
infer porosity and pore size of vertically aligned multiwall CNT forests (50 um to 1 mm tall) and of carbon-infiltrated
forests. Run-to-run spreads, SEM methods and instrument prices are covered elsewhere in this study. Rob's list in PR 124
([`porosity-test.md`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/1e24cf6/research/proposal-background/porosity-test.md), 2026-12-31) has since settled the frame: a drop brought into contact by a dispenser,
filmed from the side as in a contact angle goniometer, with no camera above, and a liquid that does not evaporate; the
station now keeps the needle in the drop ([`../side-view.md`](../side-view.md)). Queries and how each source was read are
in [`sources-droplet.md`](sources-droplet.md); BibTeX with DOIs is in [`droplet-physics.bib`](droplet-physics.bib).

**Tags.** `verified-full-text` (the relevant section was read this session), `web-page`, `abstract-only` (only the
abstract or metadata was read), `own` (Claude's derivation or estimate, not from a source), `unverified` (recalled from
the literature, not checked against the source this session; treat as a lead, not a fact). Quotes are one sentence at
most. Publisher pages (Elsevier, Wiley, ACS) and BYU ScholarsArchive showed bot-check pages to both the runner and the
lab tunnel, so several classic papers are abstract-only (see Gaps).

## Summary

1. **The best precedent is almost exactly this test.** Zhao, Jacob, Stone and Hart (2016) fed water from a fine
   capillary into 20 to 57 um tall, Al2O3-coated VACNT forests, filmed the circular wetted front, and fitted a radial
   Darcy model with the tube pitch as the only free parameter (p = 78 nm and 77 nm for 57 um and 48 um forests; worse
   for a 20 um forest) (`verified-full-text`, [zhao2016]). Their bare (uncoated) forests "fractures and shrinks
   locally as the meniscus advances", so they coated every forest before measuring.
2. **Recommended equations.** Final wetted area from a volume balance, `A_wet = V / (phi h)` (Chao et al. 2015 Eq. 3,
   `verified-full-text`); spreading kinetics from radial Darcy flow out of a source of radius r0,
   `R^2 ln R - R^2/2 + 1/2 = D t / r0^2` with `R = r_f/r0` and `D = 2 k p_c / (mu phi)` (Zhao et al. 2016 Eq. 5,
   `verified-full-text`). For tall forests where the drop sinks straight down, a Washburn-Darcy vertical fill time
   (Denesuk, Hapgood; re-derived here, `own`).
3. **What the drop actually measures (own analysis).** For as-grown forests (porosity 0.97 to 0.99) the wetted area
   gives `phi h`, which is nearly `h`: a 1 % versus 3 % solid fraction changes the area by 2 %, below what drop volume
   and height errors allow. The soak-in rate measures `k p_c`, which for sparse tall arrays scales as about
   `gamma a ln(1/solid fraction) / mu`: mostly the tube radius a, only logarithmically the spacing (consistent with
   Ishino et al. 2007, `abstract-only`). The drop test is far more sensitive on infiltrated forests (porosity 0.6 to
   0.9), where both the area and the rate change with coating thickness.
4. **Densification.** Evaporation is the main driver (freeze-dried arrays formed no cells, Chakrapani et al. 2004;
   no deformation during more than 5 min of wetting by condensation, deformation on dewetting, Yoshimoto et al. 2019;
   both `verified-full-text`). But a meniscus advancing sideways through a bare forest can itself crack and densify it
   (Zhao et al. 2016; Boncel et al. 2011 saw a "slight depression" where organic liquids entered an as-grown 0.74 mm
   film; both `verified-full-text`). Coatings stop it: 8 nm ALD Al2O3 (80 cycles) gave no densification or cracking
   with water; 4 nm gave small cracks (Zhao et al. 2016); 5 to 30 nm of a fluoropolymer also stabilized forests
   (Sojoudi et al. 2017, `verified-full-text`). No threshold for CVD carbon infiltration was found.
5. **Wetting.** As-grown MWCNT films: water contact angle 165 +/- 5 degrees, steady for 5 min, no infiltration; n-decane,
   paraffin oil, silicone oil, ethylene glycol, PEG 400 and glycerine all infiltrated (contact angle below 90 degrees,
   not measured further) (Boncel et al. 2011, `verified-full-text`). BYU carbon-infiltrated CNTs reach 160 degrees for
   water after vacuum pyrolysis (Stevens et al. 2018, `abstract-only`). Contact angle alone cannot give pore size.
6. **Liquid.** n-Hexadecane is the best first candidate (pure, low vapor pressure 0.19 Pa, 27.5 mN/m, about 3 mPa s,
   flash point 135 C); PDMS 10 cSt is the slower, nonvolatile alternative but a silicone contamination risk near a CVD
   tool. Volatile liquids (isopropanol, ethanol) evaporate within minutes and the drying meniscus densifies as-grown
   forests. Water does not enter as-grown forests at all.

## Symbols used throughout

| Symbol | Meaning (SI) |
|---|---|
| V, V0 | drop volume (m3) |
| h (Delta in Starov's papers) | forest (layer) height (m) |
| phi (m in Starov, epsilon in Hapgood) | porosity, the pore volume fraction (-) |
| eps_s = 1 - phi | solid volume fraction; for a square post array `eps_s = pi a^2 / p^2` |
| a | outer tube radius (as-grown about 5 nm; infiltrated tens of nm) (m) |
| p | center-to-center tube pitch (m); areal density `N = 1/p^2` |
| r_m | Zhao et al.'s mean pore radius, `r_m = p/2 - a` (m) |
| k | permeability (m2); k_perp across the tubes (sideways), k_par along them (vertical) |
| p_c | capillary (suction) pressure at the wetting front (Pa) |
| gamma, mu, theta | liquid surface tension (N/m), viscosity (Pa s), contact angle on the tube surface |
| r0, r_f, R = r_f/r0 | radius of the liquid source (drop base or needle), of the wetted front, and their ratio |
| l* | final wetted radius when the drop is fully absorbed |
| D | lateral "wicking diffusivity", `r_f^2 / t` scale (m2/s); in TLC it is the velocity constant kappa |

## Q1. A drop absorbed into a thin porous layer of finite thickness on an impermeable substrate

### 1a. Models, equations and what each assumes

**(i) Washburn and its Darcy form (one dimension).** Washburn (1921) for a capillary of radius r:
`x^2 = r gamma cos(theta) t / (2 mu)`. In a porous medium the same balance is written with Darcy's law,
`x^2 = 2 k p_c t / (mu phi)`, so the measured slope is `D = 2 k p_c/(mu phi)`. Assumptions: steady Stokes flow behind a
sharp front, constant contact angle, no gravity, no inertia, saturated region behind the front. [washburn1921]
`unverified` (classic, not re-read); the Darcy form is as used by Zhao et al. 2016 (Eqs. 1 to 3, `verified-full-text`).

**(ii) Denesuk et al. (1993): drop on a thick porous substrate.** Two limits for the drop base during penetration:
constant drawing area (CDA, the footprint radius r0 stays fixed) and decreasing drawing area (DDA, the footprint
shrinks at constant angle); they bound the depletion time. [denesuk1993] `abstract-only` for the paper (metadata only;
the two limits are as described in Chebbi 2021, `verified-full-text` for that passage, and in Pitt et al. 2018). The CDA
time follows from Washburn flow into the footprint (`own`, re-derived):

```
penetrated volume  V(t) = pi r0^2 phi z(t),   z^2 = R_p gamma cos(theta) t / (2 mu)
t_CDA = 2 mu V0^2 / (pi^2 r0^4 phi^2 R_p gamma cos(theta))
```

R_p is an effective capillary radius. The DDA time is a fixed multiple of t_CDA; the factor 9 often quoted is
`unverified`.

**(iii) Hapgood et al. (2002): drop penetration time into powder beds.** Filmed drops (water, PEG, HPC solutions) on
loose powders; measured times 0.45 to 126 s; the Denesuk model did not agree until macrovoids were excluded by an
effective porosity epsilon_eff (tap porosity times the fraction of pores not ending at a macrovoid); the improved model
predicted times "generally within an order of magnitude of the experimental results" (PubMed abstract,
`abstract-only`). The working equation usually quoted is
`tau_p = 1.35 V0^(2/3) mu / (epsilon_eff^2 R_eff gamma cos(theta))` (`unverified`, not seen in the full text). Check
(`own`): substituting `r0 = (3 V0 / 4 pi)^(1/3)` (the radius of the spherical drop) into t_CDA gives a prefactor of
`2 / (pi^2 (3/4pi)^(4/3)) = 1.37`, so the quoted form is the CDA model with that footprint. Pitt et al. 2018
(`verified-full-text`, accepted manuscript) confirm the model "assumes that a liquid droplet penetrates into a fixed
(i.e. non-moving) bed" with constant contact area, and found measured nucleation times one to two orders of magnitude
longer than predicted because liquid keeps migrating after the drop has disappeared. [hapgood2002], [pitt2018]

**(iv) Starov et al. (2002) and Chao et al. (2015): drop on a thin porous layer (the closest model for a 50 um
forest).** Assumptions: layer thickness much smaller than the drop height, low-slope drop, gravity negligible, the
layer under the drop saturates vertically much faster than anything else ("the time for saturation in the vertical
direction can be neglected"), Darcy flow sideways in the layer. Two coupled ordinary differential equations for the
drop base radius L(t) and the wetted radius l(t); two stages: fast spreading, then slow absorption at constant contact
angle with the drop base shrinking; the wetted region keeps expanding until the drop disappears. With the two
parameters measured independently (a lubrication coefficient and `k p_c`), silicone-oil drops on nitrocellulose
membranes fell on universal curves with no fitting parameter (Starov et al. 2002, `abstract-only`; Johnson, Trybala
and Starov 2019, Section 2.1, `verified-full-text`). Equations (Chao et al. 2015, `verified-full-text`, author
version):

```
Eq. 2:  V(t) = V0 - pi m Delta l(t)^2           (m porosity, Delta layer thickness)
Eq. 3:  l* = ( V0 / (pi m Delta) )^(1/2)          (final wetted radius when the drop is gone)
Eq. 25: t*_p = l*^(1+1/n) k_c^(1/n) / (K_n p_c^(1/n))   (k_c power-law consistency, K_n permeability coefficient)
        -> Newtonian (n = 1, k_c = mu, K_n = k):  t*_p = mu l*^2 / (k p_c)
```

and the measured imbibition time is a dimensionless constant times t*_p. The capillary pressure is estimated as
`p_c = 2 gamma / a*` with a* the "scale of capillary radii inside the porous layer". [starov2002], [chao2015],
[johnson2019]

**(v) Radial Darcy imbibition from a source (Zhao et al. 2016, the CNT case).** Darcy's law in cylindrical coordinates
with the flow fed from a source of radius r0 (their needle's liquid bridge), integrated to the front (Eqs. 1 to 5,
`verified-full-text`):

```
Eq. 5:  R_f^2 ln R_f - R_f^2/2 + 1/2 = C t / r0^2,   R_f = r_f / r0,   C = 4 k gamma cos(theta) / (mu phi r_m)
Eq. 4:  p_c = 2 gamma cos(theta) / r_m,   r_m = p/2 - a
Eq. 6:  k = a^2/(8 eps_s) ( -ln eps_s - 1.476 + 2 eps_s - 1.774 eps_s^2 + 4.076 eps_s^3 )   (Sangani and Acrivos 1982)
```

Data plotted as the left side of Eq. 5 against `t/r0^2` were straight lines (r^2 > 0.997), the first frames
(`R_f < 3`) excluded; water, theta = 83.2 degrees on ALD Al2O3; three repeats per coating; the 30 s experiments had
Reynolds numbers near 1e-4. [zhao2016], [sangani1982]

**(vi) Other models, not read beyond metadata or abstract.** Clarke et al. 2002 combined a molecular-kinetic
spreading model with simple penetration equations and verified it on porous membranes for inkjet drops
(`abstract-only`) [clarke2002]; Alleborn and Raszillier 2004 (lubrication flow on top coupled to Darcy flow below)
[alleborn2004], Danino and Marmur 1994 (radial penetration into paper from limited and unlimited reservoirs)
[danino1994] and the review by Gambaryan-Roisman 2014 [gambaryanroisman2014] are metadata only; Kissa and Marmur 1988
were not found or read this session. Hele-Shaw-like radial imbibition from a constant-pressure source has the same
`r^2 ln r` form as Eq. 5 above (`own`).

### 1b. Final wetted area against drop volume, height and porosity

If the liquid saturates the full height and none stays on top, `A_wet = pi l*^2 = V/(phi h)` (Chao et al. Eq. 3,
`verified-full-text`). For 1 uL on a 50 um forest at phi = 0.97 to 0.99 this is 20.2 to 20.6 mm2 (l* about 2.5 mm),
a quarter of the 6 x 13 mm window, matching the lead's estimate; 0.1 uL gives 2 mm2 (l* about 0.8 mm) (`own`).
Assumptions that break it (`own`): evaporation during the test (volatile liquids), liquid left as a film or cap on the
top crust, incomplete saturation (trapped air, an uneven bottom density), sideways creep after the drop has gone
(Pitt et al. 2018 saw secondary migration in powders; Danino and Marmur studied the limited-reservoir case), and a spot
truncated by the 6 mm window width when l* exceeds 3 mm (V above about 1.4 uL on 50 um).

### 1c. Which pore radius does each model measure?

- Washburn and Denesuk/Hapgood: an *effective capillary radius* that lumps the driving pressure and the flow
  resistance into one number (`R_p` in `x^2 = R_p gamma cos(theta) t / 2mu`). It is not a geometric radius. Boncel et
  al. 2011 (`verified-full-text`) derived R of about 50 nm for a film whose tube separation was about 310 nm from the
  areal density (440 nm in another place in the same paper), and attributed part of the gap to tube coalescence.
- Darcy form: the product `k p_c` (permeability times capillary pressure). Converting it to a spacing needs a
  geometric model for both factors. Zhao et al. used `p_c = 2 gamma cos(theta)/r_m` with `r_m = p/2 - a` and
  Sangani-Acrivos k; the energy (hydraulic-radius, Carman) form instead gives
  `p_c = gamma cos(theta) x (wetted area per pore volume) = gamma cos(theta) 2 pi a / (p^2 - pi a^2)`. For as-grown
  geometries (a = 5 nm, p = 80 to 300 nm) the two differ by 12 to 40x; for coated geometries (a/p of 0.15 to 0.3) by
  3 to 5x (`own`, computed). The pitch Zhao et al. fitted (78 nm) is therefore model-dependent; SEM calibration is needed.
- Starov's thin-layer model: `k p_c` (one combined parameter) and the porosity-thickness product `m Delta`.
- Volume balance: porosity times height, no pore size at all.

### 1d. Anisotropy: sideways wicking across aligned tubes

- For flow across a square array of posts at low solid fraction (Sangani-Acrivos, Eq. 6 above) the permeability is
  about half that for flow along the posts (Drummond and Tahir 1984: `k_par = a^2/(4 eps_s)(-ln eps_s - 1.476 + 2 eps_s
  - eps_s^2/2)`, quoted `unverified`); computed ratio 2.0 to 2.07 for the geometries in this study (`own`). The
  capillary pressure is set by the same wetted surface. So a drop on a 50 um forest fills the height in 0.01 to 0.4 s
  and then spreads sideways for seconds to minutes (Section "What this means").
- For tall pillars (height above pitch) "the speed of impregnation becomes independent of the pillar height, and
  becomes mainly fixed by the radius of the posts" (Ishino et al. 2007, `abstract-only`). The same follows from the
  equations above (`own`): with Sangani-Acrivos k and the energy form of p_c,
  `k p_c ≈ (gamma a / 4)(ln(1/eps_s) - 1.476)`, so `D ≈ (gamma a / 2 mu)(ln(1/eps_s) - 1.476)`. A forest's sideways
  wicking rate mostly reports tube radius, and only weakly its spacing or porosity.
- Real forests are wavy, bundled, denser at the top crust and change density with height (Zhao et al. 2016 cite this
  for their poorer fit on a 20 um forest). Sideways flow is carried mostly by the most open layer, so the front seen
  from above may lead or lag the front near the substrate (`own`). Zhao et al. removed the "micrometer-thick dense
  entangled crust" with an oxygen plasma before measuring; Sojoudi et al. 2017 showed a polymer-coated crust can keep
  low-surface-tension liquids out altogether.
- On patterned samples (walls 3 to 10 um, openings 5 to 200 um) the open channels will dominate flow, as BYU's
  CNT-templated TLC plates were designed to do ("precise microscale channels for fluid-flow control", Song et al.
  2011, `abstract-only`); GLAD thin films with in-plane anisotropy showed "preferential mobile phase flow directions"
  (Jim et al. 2010, `abstract-only`). This is why the plain twin, not the patterned piece, should carry the drop.

## Q2. Wetting of CNT forests

| Surface | Liquid | Reported behavior | Source, tag |
|---|---|---|---|
| As-grown aligned MWCNT film (ferrocene/toluene CVD, 0.74 mm, 60 +/- 25 nm tubes, 5e6 tubes/mm2, 91 % free volume) | water, saturated NaCl | contact angle 165 +/- 5 degrees, constant over 5 min, no infiltration; mercury 175 degrees | Boncel et al. 2011, Table 1, `verified-full-text` |
| same film | n-decane, paraffin oil, silicone oil, ethylene glycol, PEG 400, glycerine, DMF, NMP, DMSO, alcohols and others | all infiltrated; contact angle reported only as below 90 degrees; 1 % SDBS in water also infiltrated | Boncel et al. 2011, `verified-full-text` |
| As-grown VACNT forest | water | stable superhydrophobicity needed a thin PTFE coating | Lau et al. 2003, `abstract-only` |
| Aligned MWCNT arrays | water | superhydrophobic but "poor hydrophobic stability and contact angle hysteresis" | Wang et al. 2007, `abstract-only` |
| VACNT arrays | water | switched repeatedly between hydrophilic and hydrophobic by UV/ozone and vacuum pyrolysis (oxygenated groups) | Aria and Gharib 2011, `abstract-only` |
| Aligned CNT films | oils | fluoroalkylsilane treatment was needed to make them oil-repellent ("super-amphiphobic"), implying they were oleophilic before (inference) | Li et al. 2001, `abstract-only` |
| Plasma-oxidized MWCNT arrays | water, acetone, toluene, DMF, THF, methanol | "The oxidized MWNTs are wetted by a number of liquids including water." | Chakrapani et al. 2004, `verified-full-text` |
| Unmodified CNT micropillars | water | water infiltrated the whole pillar (confocal) | Sojoudi et al. 2017, `verified-full-text` |
| ALD Al2O3 (flat reference) | water | 83.2 +/- 0.2 degrees (hydrocarbon adsorption) | Zhao et al. 2016, `verified-full-text` |
| BYU carbon-infiltrated CNTs (CICNT) on Si and 316L | water | as-grown CNTs "often require the addition of a thin-film hydrophobic coating"; CICNT after vacuum pyrolysis: up to 160 degrees, hysteresis about 1 degree, tunable with infiltration | Stevens et al. 2018, `abstract-only` |

**Why contact angle alone does not give pore size.** For a drop sitting on top (Cassie-Baxter),
`cos(theta*) = f_s (cos(theta_Y) + 1) - 1`, where f_s is the solid fraction touched at the top surface; when the liquid
fills the texture (Wenzel), `cos(theta*) = r cos(theta_Y)` with r the roughness ratio [cassie1944], [wenzel1936]
(`unverified`, standard forms). Neither contains a pore size: they depend on the solid fraction of the top surface
(dominated by the entangled crust) and on chemistry (oxygenated groups, adsorbed hydrocarbons; Aria and Gharib 2011).
For a liquid whose Young angle is below the hemiwicking threshold the liquid enters the texture and the apparent angle
goes to zero (Bico, Thiele and Quere 2002 [bico2002], `unverified`), so a goniometer reading on a wetting oil carries no
pore information. A goniometer is still useful as a quick check that the surface is in the expected state (as-grown
versus oxidized versus pyrolyzed), and to measure the apparent angle of the drop during absorption, which enters the
footprint radius.

**Are oils fully wetting?** Every oil Boncel et al. tried entered an as-grown forest, but the angle was not measured.
Gelest states that PDMS's surface tension "is lower than the critical surface tension of wetting (24 dynes/cm)", so it
spreads over its own adsorbed films (`web-page`). That alkanes (24 to 28 mN/m) and PDMS (19.7 to 21 mN/m) wet
graphitic carbon completely is expected but no measured angle on VACNT or CICNT was found this session (gap).

## Q3. Capillary densification by liquids

### Evidence, by whether the forest was being wetted or dried

| Study | System | What happened, and when | Tag |
|---|---|---|---|
| Chakrapani et al. 2004 | plasma-oxidized MWCNT arrays immersed in water, acetone, toluene, DMF, THF, methanol, then dried | cellular "foams" formed during evaporation; cell width grew linearly with forest height and with humidity; "no cellular structures were observed in the freeze-dried arrays, indicating that pattern formation requires evaporation" | `verified-full-text` |
| Yoshimoto et al. 2019 | VA-SWCNT, water condensed in an ESEM | "there was no evident structural deformation of the VA-SWCNTs during the wetting process for more than 5 min"; walls and cracks formed during dewetting by directional retraction of the interfaces | `verified-full-text` (author manuscript) |
| Bico et al. 2004 | model brush in a perfectly wetting liquid | lamellae aggregate as the brush is withdrawn; the abstract notes the same process can damage MEMS or "carbon nanotube 'carpets'" | `abstract-only` |
| Sojoudi et al. 2017 (Hart group) | CNT micropillars flooded with water, acetone, dimethoxyethane, hexadecanethiol | densification as the liquid evaporates "as the liquid-air and solid-air interfaces coincide"; the abstract cites aggregation "upon liquid infiltration and evaporation" | `verified-full-text` |
| Tawfick et al. 2013 | CNT micropillars, capillary forming | stages of "liquid infiltration, evaporation, and solid shrinkage"; shrinkage governed by the ability of CNTs to slip, reduced by ALD coatings | `abstract-only` |
| Zhao et al. 2016 | bare, plasma-treated VACNT, water fed sideways from a needle | the forest "fractures and shrinks locally as the meniscus advances"; meniscus forces "exceed the lateral strength of the CNT forest" | `verified-full-text` |
| Boncel et al. 2011 | as-grown 0.74 mm MWCNT film, drops of organic liquids | coalescence seen as "a slight depression of the nanotube film at the point of infiltration"; inferred pore radius 6x smaller than the spacing | `verified-full-text` |
| Zhao et al. 2010 | patterned VACNT | "capillary rise of liquid into an asymmetric pattern of vertically aligned filaments causes the filaments to deflect laterally during elastocapillary densification" | `abstract-only` |
| Futaba et al. 2006 | SWCNT forests | "the zipping effect of liquids to draw tubes together" makes dense aligned solids | `abstract-only` |
| De Volder et al. 2010; Hayamizu et al. 2008 (with R. C. Davis) | VACNT and SWCNT microstructures | capillary forming into 3D shapes; closely packed CNT "wafers" for MEMS (the abstract does not name the densification method) | `abstract-only` |
| Garcia et al. 2007 | forests wetted by solvent-free thermosets | void-free wetting, "capillarity-driven wetting along the CNT axis is the preferred route"; nothing about densification in the abstract | `abstract-only` |

**Answer to the key question (synthesis).** Uniform filling, where every tube ends up surrounded by liquid (immersion,
condensation), does not by itself pull tubes together: the strongest direct evidence is the freeze-drying control of
Chakrapani et al. and the in situ ESEM observation of Yoshimoto et al. Densification needs a liquid-air interface
between tubes, which is present (1) during evaporation, the dominant and best documented case, and (2) at the
advancing front when liquid enters a bare forest from one side or one point, which is exactly what a drop does: Zhao
et al. saw fracture and local shrinkage of bare forests at the advancing water meniscus, and Boncel et al. a local
depression where organic liquids entered. A nonvolatile oil left in place removes (1) but not (2). No study was found
that tested a nonvolatile oil left in an as-grown forest and imaged the structure afterwards without drying (gap).
Expected scaling (`own`): front forces scale with gamma, so an oil (20 to 27 mN/m) should load the forest 3 to 3.5x less
than water did in Zhao et al.

**Thresholds.** The classic criterion compares an elastocapillary length with the geometry: for two lamellae of bending
stiffness B per width, `L_EC = (B/gamma)^(1/2)` and coalescence above a length of order `(L_EC d)^(1/2)` for gap d
(Bico et al. 2004, Py et al. 2007; scaling form `unverified`). Applied to single tubes (`own`, order of magnitude),
with the fiber form `L_EC ≈ (B/(gamma a))^(1/2)` and coalescence above about `(L_EC d)^(1/2)`: for a 10 nm MWCNT (bending
stiffness B about 5e-22 N m2 for E = 1 TPa, inner radius 2.5 nm), gamma = 0.02 to 0.07 N/m and gaps of 100 to 300 nm,
L_EC is 1 to 2 um and the critical length 0.3 to 0.8 um, three orders below forest heights of 50 um to
1 mm. As-grown forests are therefore always deep in the coalescence regime; whether they survive is set by the
forest's collective lateral stiffness and the tube-tube junctions, as Zhao et al. and Tawfick et al. state. Measured
stabilization thresholds:

- ALD Al2O3 (about 0.1 nm per cycle): 40 cycles (about 4 nm), "we do not observe significant elastocapillary
  densification, yet small cracks are still formed"; 80 cycles (about 8 nm), "no densification or cracking is observed
  after imbibition" (water) (Zhao et al. 2016, `verified-full-text`).
- iCVD pPFDA 5 to 30 nm thick: forests "robust against surface-tension-driven aggregation and densification"
  (Sojoudi et al. 2017, `verified-full-text`).
- CVD carbon infiltration (BYU): more tube-to-tube contact points and "improved mechanical stability" (Stevens et al.
  2018), forests "rendered mechanically robust by chemical vapor infiltration" (Hutchison et al. 2010) (both
  `abstract-only`). No published coating thickness at which carbon-infiltrated forests stop densifying was found. By
  analogy with the ALD result, a carbon coating of several nanometers that welds tube junctions is likely enough for an
  oil (`own`, to be tested).

**BYU's own statement about forests collapsing when wet before infiltration** was not found: the full texts of
Hutchison et al. 2010, Song et al. 2011 and Jensen et al. 2012 were behind bot checks; three BYU physics senior
theses on CNT-templated fabrication (thesis numbers 95, 317 and 464 on physics.byu.edu) contain no such statement
(`verified-full-text`, searched for collapse, capillary, wet, liquid, water, densify).

## Q4. Wicking in micropillar arrays and thin-layer chromatography

- **TLC.** The solvent front obeys `z_f^2 = kappa t`, with the velocity constant usually written
  `kappa = 2 K0 d_p (gamma/eta) cos(theta)` (K0 a dimensionless permeability constant, d_p the particle diameter)
  (Guiochon and Siouffi 1978; form `unverified`, the abstract says layers made the conventional way "have very similar
  porosities, permeabilities and velocity constants" and that solvent-vapor adsorption on the dry layer changes the
  front velocity by a factor of 1 to 2, `abstract-only`). This is the same law as `D = 2 k p_c/(mu phi)` above, with
  `k p_c` scaling as `d_p gamma` for packed beds. The vapor-adsorption effect is a warning for the drop test: a volatile
  liquid pre-wets the forest ahead of the front.
- **Micropillars.** Ishino et al. 2007 (above). Xiao, Enright and Wang 2010: capillary pressure from an energy approach
  with Surface Evolver meniscus shapes, viscous resistance from Brinkman's equation, good agreement with water in
  silicon pillar arrays (`abstract-only`). Kim et al. 2011: a drop on a superhydrophilic pillar array leaves a fringe
  film whose front spreads as t^(1/2) while fed by the drop, t^(1/3) by "faceted zippering" without it, and the drop
  footprint as t^(1/4) (`abstract-only`). Krishnan, Bal and Putnam 2019 derive "a diffusivity equation that closely
  follows Washburn's popular equation", and in comparing published scalings with data they found that for square
  micropillar arrays "the velocity scale proposed by Ishino et al. holds well for both h ≫ p and h ≪ p", while Kim et
  al.'s scale was "nearly 5 times the observed value" (`verified-full-text`); this supports using Ishino's tall-pillar
  limit for forests. These are micrometer pillars; forests are 100 to
  1000 times finer and far taller relative to their pitch.
- **BYU CNT-templated TLC plates.** Song et al. 2011: silicon-infiltrated, oxidized forests with microchannels;
  separations "outperform commercial high-performance TLC media" (`abstract-only`). Jensen et al. 2012: carbon and
  Al2O3 priming, pseudo-ALD SiO2, "fast, highly efficient separations" with plate heights 1.6 to 7.7 um
  (`abstract-only`). Kanyal et al. 2013: Fe 4 to 18 nm; particle diameter about 6 times the Fe thickness; best plates
  from 4 to 6 nm Fe; silica nanotube density goes as about 1/t_Fe^2 (`abstract-only`). Kanyal et al. 2015 (silicon
  nitride on CNT templates): developing time 86 % shorter than on HPTLC plates; one plate reused for 25 developments
  (`abstract-only`). No velocity constants, front-migration curves or their run-to-run spread were found in the
  abstracts; the full texts may report development times (gap).
- **Relevance.** BYU's TLC plates are the strongest local precedent that liquid flow through CNT-templated media is
  fast and repeatable enough to use, but they are infiltrated and oxidized structures, not as-grown forests.

## Q5. Choosing the liquid

Values at 25 C unless stated. Dynamic viscosity of PDMS = kinematic viscosity times density (`own`).

| Liquid | gamma (mN/m) | mu (mPa s) | vapor pressure | density (g/cm3) | flash point | wets as-grown forest? | source |
|---|---|---|---|---|---|---|---|
| PDMS 5 cSt (Gelest DMS-T05, MW 770) | 19.7 | 4.6 | low, not stated; "fluids with viscosities >= 50 cSt have negligible vapor pressure" | 0.918 | 135 C | silicone oil infiltrated (Boncel) | Gelest table, `web-page` |
| PDMS 10 cSt (DMS-T11, MW 1250) | 20.1 | 9.4 | low | 0.935 | 163 C | yes (as above) | Gelest, `web-page` |
| PDMS 20 cSt (DMS-T12, MW 2000) | 20.6 | 19 | very low | 0.95 | 232 C | yes | Gelest, `web-page` |
| PDMS 50 cSt (DMS-T15, MW 3780) | 20.8 | 48 | negligible | 0.96 | 285 C | yes | Gelest, `web-page` |
| n-hexadecane | 27.47 | 3.47 at 20 C (about 3.0 at 25 C, `unverified`) | 0.00143 to 0.00149 mmHg (0.19 to 0.20 Pa) | 0.770 | 135 C (closed cup) | expected; decane and paraffin oil did (Boncel) | PubChem CID 11006, `web-page` |
| n-tetradecane | about 26.5 (`unverified`) | 2.13 | 0.015 mmHg (2.0 Pa) | 0.763 | 100 C | expected | PubChem CID 12389, `web-page` |
| n-dodecane | about 25 (`unverified`) | about 1.4 (`unverified`) | 0.135 mmHg (18 Pa) | 0.749 (20 C) | 71 to 83 C | expected | PubChem CID 8182, `web-page` |
| paraffin (mineral) oil, C17 to C30 | 26.0 (as listed) | 100 (as listed) | negligible | - | - | yes, 150 s through 0.74 mm | Boncel et al. 2011 Table 1 |
| isopropanol | 20.93 | 2.04 | 45.4 mmHg (6.05 kPa) | 0.785 | 12 C | expected | PubChem CID 3776, `web-page` |
| ethanol | 21.97 | 1.07 | 59.3 mmHg (7.9 kPa) | 0.789 (20 C) | 14 C | methanol did (Boncel) | PubChem CID 702, `web-page` |
| water | 71.97 | 0.895 | 23.75 mmHg (3.17 kPa) | 0.995 | - | no (165 degrees, Boncel), yes only after oxidation or with surfactant | PubChem CID 962, `web-page` |
| glycerol | about 63 (`unverified`; Boncel lists 76.2) | 954 | 1.7e-4 mmHg | 1.26 | 177 C | glycerine infiltrated in 1080 s (Boncel) | PubChem CID 753, `web-page` |

Boncel et al. measured the time for a drop to disappear into the 0.74 mm film as linear in viscosity, slope
1097.9 Pa^-1 (`t ≈ 1100 s x mu[Pa s]`): ethylene glycol 18 s, PEG 400 54 s, paraffin oil 150 s, silicone oil
(625 mPa s) 960 s, glycerine 1080 s; low-viscosity liquids under 1 s (`verified-full-text`; drop volume not stated in the
parts read). Their decane viscosity (1.68 mPa s) looks high for decane; take the table's liquid properties with care.

**Evaporation time of a 1 uL drop (own, diffusion-limited, `dm/dt ≈ 4 R D_v c_sat`, R = 1.4 mm):** isopropanol
about 1.5 min, comparable to the soak-in time, so the area is biased and the drying meniscus densifies as-grown
forests; dodecane a few hours from a 2.5 mm spot; hexadecane days to weeks; PDMS >= 10 cSt effectively never.

**Removal and hazards (own unless cited).** Alkanes can be removed by vacuum or a warm purge (dodecane quickly,
hexadecane slowly), but any evaporation from an as-grown forest densifies it (Q3); infiltrated forests should tolerate
a solvent rinse and drying (Zhao et al. 2016 for ALD-coated forests; not tested for carbon). PDMS is "thermally stable
indefinitely at 150 C in air" (Gelest, `web-page`), hard to rinse out completely, creeps along surfaces, and is a
known contamination risk in vacuum and CVD work; keep it away from anything that returns to the reactor or the robot's
gripper. Isopropanol and ethanol are flammable (flash points 12 C and 14 C), a consideration next to an ethylene and
hydrogen instrument; hexadecane (135 C) and PDMS are combustible but low hazard; dodecane and other light alkanes are
aspiration hazards if swallowed (generic SDS wording, `unverified`). Water and glycerol-water mixtures do not enter
as-grown forests and depend on surface oxidation, so they report chemistry rather than pores.

**Soak-in times** for the candidates are in the next section. With contact dispensing (r0 = 0.25 mm), hexadecane on a
50 um as-grown forest (pitch 81 to 100 nm) takes 0.4 to 7 s for 0.1 uL and 10 to 170 s for 1 uL; PDMS 10 cSt takes
about 4x longer and PDMS 50 cSt about 20x longer (the ratios of gamma/mu); a 300 nm pitch roughly halves the times (`own`; the range spans the two capillary-pressure forms of 1c).

## Q6. Precedents: wicking rate or wetted area used to estimate porosity or pore size

| Precedent | What was measured, and how well | Tag |
|---|---|---|
| Zhao et al. 2016, Al2O3-coated VACNT (20, 48, 57 um) | radial front from a needle, bottom view through quartz; fitted pitch 78 nm (57 um) and 77 nm (48 um); model within the shaded uncertainty for later coatings without refitting; poorer for 20 um (height-dependent density); r0 matched side and bottom views within 2 % | `verified-full-text` |
| Boncel et al. 2011, as-grown MWCNT film | drop disappearance time versus viscosity, Lucas-Washburn; inferred pore radius about 50 nm versus 310 nm spacing from areal density | `verified-full-text` |
| Zhou, Noca and Gharib 2006, CNT "nanowicks" | flow along aligned CNT strips; dye traces; Zhao et al. note that aggregation and dye Marangoni effects "prevented quantitative analysis" | `abstract-only`, plus Zhao's comment `verified-full-text` |
| Cai and Chen 2010, CNT biwick heat spreader | CNT clusters as heat-pipe wicks for their "nanopore size, and large porosity" | `abstract-only` |
| Garcia et al. 2007, polymer into forests | capillary wetting of forests by solvent-free thermosets without voids | `abstract-only` |
| Gruener and Huber 2009, alkane in 7 and 10 nm Vycor pores | imbibition dynamics resolve a single frozen monolayer at the meniscus; continuum Washburn needs boundary-layer corrections only at a few nanometers, far below forest gaps of 50 to 300 nm | `abstract-only` |
| Hapgood et al. 2002, powders | drop penetration times within an order of magnitude after the effective-porosity correction | `abstract-only` |
| Starov et al. 2002, membranes | silicone-oil drop kinetics on universal curves without fitting once `k p_c` and the spreading coefficient were measured independently | `abstract-only`, review `verified-full-text` |
| Jim et al. 2010 (GLAD UTLC films, 4.6 to 5.3 um thick) | separation tracks deflected by in-plane pore anisotropy; plate heights 12 to 28 um | `abstract-only` |

No paper was found that used drop soak-in or wetted area to measure the *porosity* of a CNT forest, and none that
reported run-to-run repeatability of such a measurement on forests.

## What this means for a drop test on a 50 um and a 500 um forest (own reasoning)

Everything in this section is Claude's estimate from the equations above (square post array, Sangani-Acrivos
permeability across the tubes, Drummond-Tahir along them, both capillary-pressure forms of 1c), not a measured result.

| Case (hexadecane, 25 C) | 50 um forest | 500 um forest |
|---|---|---|
| Time to fill the full height under the drop | 0.01 to 0.02 s | 1 to 2 s |
| Final wetted radius l* for 1 uL (0.1 uL) | 2.5 mm (0.8 mm) | 0.8 mm (0.25 mm) |
| Free-drop footprint for 1 uL at 30 degrees apparent angle | about 1.4 mm radius | about 1.4 mm radius |
| Regime | sideways spreading dominates (l* is 1.8x the footprint, or 10x a 0.25 mm needle) | the drop sinks straight down inside its footprint; l* is smaller than the footprint |
| Soak-in time, contact dispensing from r0 = 0.25 mm, 1 uL | 10 s (Zhao's p_c) to 170 s (energy p_c) | about 0.5 to 6 s (three-dimensional spreading from the needle; the vertical fill alone takes 1 to 2 s) |
| What the area reports | `phi h`; at phi = 0.97 to 0.99 the area changes 2 %, about the size of drop-volume and height errors | the spot is the footprint, not `V/(phi h)`, until the liquid redistributes |
| What the rate reports | `k_perp p_c`, mostly tube radius times `ln(1/eps_s)` | `k_par p_c` through the Denesuk/Hapgood CDA form; needs the footprint radius from the camera |

Implications:

1. **On as-grown forests the drop test cannot resolve solid fraction or spacing well.** Weighing (mass per window
   area) gives the solid fraction directly; the drop adds tube radius (through the rate) and a coarse check of `phi h`.
   Pore spacing from the rate depends on a capillary-pressure model whose two published forms differ 12 to 40x for
   as-grown geometry, so it must be calibrated against SEM on the same pieces.
2. **On infiltrated forests the test becomes informative.** At pitch 91 nm, growing the coated radius from 5 to 25 nm
   lowers porosity from 0.99 to 0.76 and grows the 1 uL/50 um spot from 20 to 26 mm2; Zhao et al. measured a monotonic
   fall in rate with coating thickness. The rate is a direct, functional measure for chromatography and wicking uses.
3. **Use a thin-forest geometry and contact dispensing.** Spread sideways from a fine needle (r0 of 0.1 to 0.25 mm)
   so Zhao et al.'s Eq. 5 applies and l*/r0 is large; meter 0.1 to 0.5 uL so the spot stays inside the 6 mm width;
   film the front from above and the drop and needle from the side. Zhao et al. imaged from below through quartz; on
   silicon the front must be seen from above on a black surface, and its contrast is untested (gap; oblique light may
   help because the filled surface turns glossy, `own`). **Superseded 2027-01-01:** Rob's list in PR 124
   ([`porosity-test.md`](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/1e24cf6/research/proposal-background/porosity-test.md)) says a camera above would not help, because the forest is too black to show the wet
   front; the reading is now the volume fed through a needle kept in the drop, filmed from the side
   ([`../side-view.md`](../side-view.md), DEC-267). POC-261 still spends a minute or two checking the view from above.
4. **The test is destructive for an as-grown twin.** Expect local cracking at the front (Zhao et al., Boncel et al.),
   and any later evaporation densifies. Weigh first, take SEM from a region away from the drop, or keep one twin per
   run for the drop alone. Infiltrated forests are expected to survive.
5. **Liquid.** Hexadecane first; PDMS 10 cSt as a slower second liquid for tall or very open forests (keep it away from
   the reactor). Running two liquids on one forest type tests the model: if the rate ratio equals the ratio of
   `gamma/mu`, the Darcy description holds.
6. **First cheap test.** On three or four twins (as-grown and infiltrated) with SEM cross sections, measure the front
   radius against time and the final area for two liquids, and compare the fitted `k p_c` with the SEM tube radius and
   areal density under both capillary-pressure forms. That decides whether the rate can be converted to a pore size or
   only tracked as a relative signal.

Reproducing the numbers: the estimate used `eps_s = pi a^2/p^2`, `phi = 1 - eps_s`, Sangani-Acrivos `k_perp` (Eq. 6
above), Drummond-Tahir `k_par`, `p_c` either `2 gamma/(p/2 - a)` or `gamma 2 pi a/(p^2 - pi a^2)`,
`D = 2 k_perp p_c/(mu phi)`, `l* = (V/(pi phi h))^(1/2)`, Eq. 5 for the time to reach l* from r0 = 0.25 mm, and
`t = h^2 mu phi/(2 k_par p_c)` for the vertical fill; geometries a = 5 nm with p = 81, 100 and 300 nm (as-grown) and
a = 25 nm, p = 100 nm and a = 50 nm, p = 300 nm (infiltrated). The study's own model
(`metrology/pore-structure/droplet/model.py`) uses the Carman (energy) capillary pressure and Happel's permeability,
which is the lower end of the range here.

## Gaps

1. Full text of Denesuk et al. 1993, Hapgood et al. 2002 and Starov et al. 2002 not read (publisher bot checks on the
   runner and the lab tunnel); the CDA equation is re-derived and Hapgood's 1.35 prefactor is checked only by
   derivation. Starov's thin-layer equations were read in Chao et al. 2015 instead.
2. No measured contact angles of alkanes or PDMS on as-grown VACNT or on CICNT.
3. No test of a nonvolatile oil left in an as-grown forest and imaged without drying; front-induced damage at oil
   surface tensions is untested.
4. No BYU statement found on forests collapsing when wetted before infiltration; Hutchison et al. 2010, Song et al.
   2011 and Jensen et al. 2012 full texts not read.
5. No velocity constants, development times with spreads, or front curves found for BYU's CNT-templated TLC plates
   beyond Kanyal et al. 2015's 86 % shorter development time.
6. The TLC velocity-constant formula and the Cassie-Baxter, Wenzel, hemiwicking and elastocapillary scaling forms were
   not re-read in their sources this session.
7. Which capillary-pressure form applies to sparse forests (energy/Carman versus Zhao's `2 gamma/r_m`) is unresolved;
   it changes the inferred spacing by more than 10x for as-grown forests.
8. Imaging contrast of a wetted front on a black forest from above, and how the top crust affects entry and the
   apparent spot. Rob expects no contrast (PR 124); the side view no longer needs it, and POC-261 checks it in a minute
   or two. How the crust affects entry still matters.
9. Sideways creep after the drop is gone (Danino and Marmur's limited reservoir; Pitt et al.'s secondary migration)
   has not been measured for forests.
10. Kissa, Marmur 1988 and later Starov work on thick layers were not reached.
