# Run 1 literature: synthesis for the reaction-cell thermal model

Gathered 2026-12-11 for `simulation/thermal-fea/` (Edison unavailable, 403 at login; manual searches only).
Values with sources are in [`properties.yaml`](properties.yaml) and [`ratings.csv`](ratings.csv); every
query is in [`sources.md`](sources.md); citations in [`references.bib`](references.bib). "Own estimate"
marks numbers derived here, not read from a source.

## Limits the model must check (from `ratings.csv`)

| Part | Limit to design to | Why this value |
|---|---|---|
| VPZL-450 Kodial (7056) glass and Kovar seal | 250 C; ramp at most 2-3 C/min; no direct view of the heater | Lesker: bakeout 350 C, 2-3 C/min, "no viewport be exposed to direct thermal radiation"; Accu-Glass: 250 C for 7056, 10 C/min |
| Gradient across the glass | about 12 K (sudden, constrained), 25-30 K (slow radial or through-thickness) | own estimate: SCHOTT's 4-6 MPa long-term allowable over E alpha/(1-nu) = 0.41 MPa/K (8250: E 64 GPa, CTE 5.0e-6/K, nu 0.21); no maker publishes a gradient limit |
| FKM O-rings (QF40-150-SRV, QF63-SAVR, QF40XVC100's O-V120) | 150 C sealed joint; 200-210 C damage | Lesker O-rings -26 to 210 C; Lesker KF/ISO joints 120-180 C; Chemours: indefinite to 204 C, 3000 h at 232 C, 48 h at 316 C |
| AGV0250PVIF gate valve | 60 C at the actuator; 120 C at the gate seat | Lesker page 60 C; manual p. 3 splits gate seat 120 C and actuator 60 C |
| GA-0450 copper gaskets, CF joints | 450 C; avoid long holds above 450-550 C | Lesker; 550 C anneals the gasket and joints leak on cooling |
| Accu-Glass 100800 flange, 100970 PEEK connector | 250 C rating; PEEK softens above Tg 143-150 C | Accu-Glass pages; Victrex 450G sheet (flexural stress 165 MPa at 23 C, 19 MPa at 175 C) |
| HeatWave 101470 lead connectors | 400 C (vacuum rating) | HeatWave catalog 7.1.1 via part.yaml |
| QF40XVC100 seal near the MTI furnace | keep the O-ring under 150-200 C, with a refractory block in the tube | MTI FL-25 warns that heat radiation melts its 300 C silicone O-rings without a refractory block; furnace 1100 C continuous, 1000 C under vacuum, 20 C/min |

## Properties at a glance (details, ranges and sources in `properties.yaml`)

- **Gases, k in W/(m K) at 300/700/1000/1300 K:** H2 0.187/0.346/0.460/0.581; Ar 0.0178/0.0341/0.0436/0.0518;
  C2H4 0.021/0.094/0.149/0.200 (above 680 K a scaled kinetic-theory estimate, low confidence); 60 % H2/40 % Ar
  0.088/0.166/0.218/0.272 (Lindsay-Bromley). Viscosity of that mixture 20.7/39.2/50.1/59.8 uPa s (Wilke).
  H2 values above 1000 K extrapolate the reference correlations.
- **Solids, k in W/(m K) at 300/800/1200 K:** 304 14.3/21.8/25.8; Mo 138/118/105; Si 148/42/26; Cu 401/366/339;
  99.5 % alumina 33/11.4/7.2 (293/773/1273 K); fused quartz 1.4/2.2/2.7; 8250 glass 1.2 (room temperature only).
- **Glass and seal:** 8250 Tg 490 C, annealing 500 C; 7056 strain 472 C, annealing 512 C; Kovar mean CTE 5.1e-6/K to
  400 C, rising to 11e-6/K by 900 C (the seal mismatch grows fast above the Kovar inflection near 450 C).
- **304 strength:** yield 241 MPa at room temperature, 117 MPa at 427 C, 76 MPa at 760 C; E 193 GPa times
  0.84/0.76/0.63 at 400/600/800 C.
- **Emissivity (total hemispherical unless noted):** 304 polished 0.14-0.17, as received 0.17-0.22, oxidized 0.63-0.72
  (room temperature) to 0.80-0.86 (hot); oxidized Cu 0.59 to 0.86 (800-1030 K); 6061 polished 0.04-0.05,
  anodized 0.84; heavily doped Si about 0.7 (lightly doped Si is semi-transparent below about 900 K); fused quartz 0.73 near room temperature (semi-transparent below about 4 um);
  VA-CNT forest about 0.98 (Mizuno et al. 2009, room temperature, abstract only); Mo 0.03/0.08/0.12 (own estimate, low).
- **Convection:** Churchill 1983 sphere, Raithby-Hollands concentric spheres and cylinders, Lloyd-Moran (hot face up)
  and Radziemska-Lewandowski (hot face down) plates, all with their ranges. A 25 mm body at 1000 C has Ra of order
  1e3 in pure H2 and 1e4-4e4 in 60 % H2/Ar (own estimate), at or below the plate correlations' lower limit
  (Ra 1e4), so conduction through the gas dominates in H2-rich mixtures; the CFD run should confirm.
- **Water coil contact:** bare-wound 1/4 in. tube about 0.5-2 W/(m K) per meter of tube (own line-contact estimate)
  against order 1e3 W/(m K) soldered and 13-27 W/(m K) with thermal epoxy (bond-conductance formula); Thermon:
  one cemented tracer does the work of 3-5 bare ones. The bare coil's joint, not the water, limits cooling.

## Disagreements between sources

1. **Kodial/7056 bakeout:** Lesker 350 C and 2-3 C/min; Accu-Glass 250 C and 10 C/min (20 C/min on a product page)
   for the same glass. Both are bakeout limits for uniform heating in vacuum, not operating limits with one face
   irradiated, which neither maker gives.
2. **FKM:** 210 C (Lesker O-ring range), 120-180 C (Lesker joint note), 204 C indefinite (Chemours, elastomer life
   in air). They measure different things: leak-tight joint, part rating, polymer aging.
3. **Gate valve:** 60 C on the web page is the actuator; the manual allows 120 C at the gate seat.
4. **PEEK connector:** Accu-Glass rates 250 C; PEEK's Tg is 143-150 C, and its flexural stress at 3.5 % strain falls
   from 165 MPa at 23 C to 19 MPa at 175 C (Victrex 450G).
5. **Mixture conductivity:** Mason-Saxena overpredicts measured H2-Ar k (Ibbs and Hirst 1929, 273 K, read in an OSTI
   thesis) by 9-11 %; Lindsay-Bromley is within 3 %. No H2-Ar data above room temperature were found.
6. **304 k at 300 K** spans 13-15 W/(m K) across Kim 1975, Hust 1984 and EN 1993-1-2; Kim's CTE runs low.
7. **99.5 % alumina:** Munro (via NIST SRD) k 33 and E 416 GPa; CoorsTek 30 and 370.
8. **Oxidized stainless emissivity:** 0.63-0.72 measured cold (Sandia) against 0.80-0.86 measured hot (NACA).
9. **Cold-wall chamber walls:** nanoCVD-8G "around 100 C" (Bointon et al. 2015, 0.05 Torr) against "few tens of C"
   (Arjmandi-Tash et al. 2017, same system, no method given).
10. **Fused quartz k above about 600 K** (Heraeus) probably includes radiative transport; for a 1.6 mm carrier
    treat radiation separately and use the phonon part.

## Kodial transmission (added for the glass band correction, `cell/glass_sw.py`)

- Accu-Glass's catalog curve for 1 mm 7056 (`accuglass_glass_vp_catalog`): about 92-93 % from about 0.35 to
  2.0 um, rolling off at 2.1 um, then 27-54 % to 2.8 um and about 11 % or less beyond (about 1 % near 4.7 um). The
  text says "375~1900nm >90%". A 3.6 mm disc passes less in the partly absorbing bands than the 1 mm curve shows.
- Corning 7056 PI sheet: n_d 1.4864, so two faces reflect about 7.4 %; light absorption at most 1.5 %/cm in the
  visible.
- Hot parts at 680-950 C emit 4-14 % of their energy below 2.1 um. The glass's clear band carries 0.49 W to the glass
  at 950 C, two thirds of it reflected off the stainless walls, so the opaque-glass assumption changes the glass's
  max-min by only 8 % (21 % if the band reached 2.8 um).

## Sapphire (window variant)

- Conductivity 27.2 W/m K at 300 K (Crystran) or 42 W/m K at 20 C (Kyocera); E 335 (Crystran) or 470 GPa (Kyocera);
  CTE 5.0-5.6e-6/K near room temperature (Crystran) and 7.0-7.7e-6/K as a 40-400 C mean (Kyocera). Strength: 300 MPa
  apparent elastic limit (Crystran), 690 MPa flexural (Kyocera). Clear 0.17-5.5 um (Crystran); emittance below 0.02
  at 2.6-3.7 um and 880 C (Kyocera).
- Viewports: Accu-Glass sapphire CF viewports bake to 350 C. Vacgen (3 C/min) and Agilent (450 C bake) were seen only
  in search snippets; both pages returned 403.

## Still missing

- **Molybdenum shield emissivity, 300-1300 K, measured** (Otsuka et al. 2005, doi:10.1016/j.energy.2004.04.019,
  not reached). The shield stack is what the heater and window temperatures are most sensitive to.
- Total emissivity of dense 96-99.5 % alumina (the heater body), polished copper, hot fused quartz (needs a
  spectral semi-transparent model), and CNT forests at growth temperature.
- k(T) and cp(T) of 7056/8250 glass and of Kovar (room-temperature or proxy values only); a maker thermal-shock
  figure for 7056.
- Copper and 6061 properties above room temperature; E(T) of fused quartz and 96 % alumina.
- **Heater power in 1 atm H2 or Ar versus vacuum for a small (about 25 mm) heater:** none published that we found;
  HeatWave publishes vacuum estimates only and nothing for H2. POC-302 is the measurement.
- Measured contact conductance of a bare-wound coil on stainless (a cheap test: thermocouples on the coil and the
  tube with a known heat load).
- Whether HeatWave's exposed Pt/Rh element tolerates H2/C2H4 near alumina (Si and C pick-up embrittle Pt in
  reducing atmospheres; general knowledge, no source read this run). A question for HeatWave.
- Blocked this run: Google Scholar (reCAPTCHA through the lab Pi on the first query), AIP (Cloudflare check),
  ScienceDirect, RSC and Wiley PDFs to the runner. Wiley worked through the lab Pi browser.
