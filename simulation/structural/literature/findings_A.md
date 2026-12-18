# Literature inputs for Run 4 (structural FEA and modal analysis): helper A

Compiled 2026-12-11 from open sources only (OpenAlex, Semantic Scholar, Crossref, author-hosted reprints,
government and vendor pages, a general web search to locate vendor and agency documents). No Google
Scholar, no lab Pi, no sign-ins. Every number carries its source key (see `references_A.bib`), the page,
table or figure, and a tag:

- `verified-full-text`: read in the full text (or the full official page) cited.
- `secondary-source`: taken from a document that reproduces or paraphrases the primary source (for
  example a vendor note quoting a paywalled standard), or a search-engine snippet that was not confirmed
  by a fetch (marked "snippet only").
- `abstract-only`: only the abstract or record was readable; the number needs the full text (DOI given
  so it can be opened on BYU's network).

Values marked "my calculation" or "my judgment" are mine, not the source's. Machine-readable values are in
`criteria_A.json`; the query log is in `sources_A.md`. Raw USGS responses are saved next to this file.
Topics 4 (T-slot frames) and 5 and 6 (robot and service loads) were gathered by two parallel sub-helpers
under the same rules and merged here.

Unit conversions used throughout: 1 um/s = 39.37 uin/s (micro-inch per second, "mips"); one-third octave
bandwidth = 0.2316 x center frequency (the sources round this to 23 percent); a band RMS velocity v at
center frequency f converts to an equivalent flat acceleration PSD over that band as
PSD = (2 pi f v)^2 / (0.2316 f) (my conversion, for random-vibration input).

## Key numbers for the FE model (quick reference; details and sources below)

| Input | Value | Source key | Confidence |
|---|---|---|---|
| Upper-floor base excitation (envelope) | VC-A: 50 um/s RMS per 1/3 octave, 8 to 80 Hz; 260 ug 4 to 8 Hz | `amick2005evolving` Table 1; `nih_drm_2024` Table 5.2.2 | medium |
| Slab-on-grade base excitation (typical) | VC-D: 6.25 um/s, 1 to 80 Hz | `amick2005evolving`; `amick2002nano` Table 2 | low to medium |
| Floor damping (steel-framed lab floors) | 2 to 5 percent | `davis2019walking` p. 161 | medium |
| Bolted T-slot corner joint rotational stiffness | 3.5 kN·m/rad nominal, sweep 0.5 to 20 | `tslot_kopets2022` Table 2; `tslot_golewski2019` | low |
| T-slot frame modal damping | 2 percent nominal (0.5 to 5) | `tslot_irvine2010`; `tslot_cross2026` | low |
| 30 x 30 profile (Bosch 3842990720) | A 3.1 cm^2, I 2.8 cm^4, It 0.29 cm^4, 0.9 kg/m | `tslot_bosch_3842990720` | high |
| Robot stand minimum resonance (UR10e) | 45 Hz | `robot_ur10e_um` p. 45 | high |
| UR10e stand loads during stops | Fz 1,700 N, Fxy 1,160 N, Mz 990 N·m, Mxy 1,460 N·m | `robot_ur10e_um` Sec. 6.2 | high |
| Person leaning or pushing on a guard or frame | 890 N (200 lbf) concentrated | `bench_ibc2021_utah` 1607.9.1.1; `bench_osha191029` (b)(3) | high |
| Work-surface deflection limit | span/360 and at most 3.175 mm under 600 lb | `bench_sefa8m2026` Sec. 10.2 | high |
| Seismic, Provo, Default site | SDS 1.05 g, SD1 0.77 g, SDC D | `usgs_asce722_ws` | high |
| Seismic horizontal design force, frame at grade | 0.32 Wp (rigid frame) to 0.62 Wp (flexible), Ip = 1 | my calculation from `hcai2025asce722` | medium |
| Rigid-support threshold in ASCE 7-22 Table 13.6-1 | Tp <= 0.06 s (fp >= 16.7 Hz) | `hcai2025asce722` p. 18 | medium |

## 1. Floor-vibration criteria for sensitive equipment (generic VC curves)

### 1.1 Definitions (current form, IEST-RP-CC012 as reprinted by Amick et al. 2005)

All criteria are RMS velocity in one-third octave bands, applied separately to the vertical and two
horizontal directions (`amick2005evolving`, p. 3; `verified-full-text`).

| Criterion | Definition (Amick et al. 2005, Table 1 p. 9 and Table 3 p. 12) | um/s | uin/s | Tag |
|---|---|---|---|---|
| Workshop (ISO) | 8 x ISO base curve | 800 | 32,000 | `verified-full-text` (Gordon 1999 Table 1 p. 7; Amick et al. 1991 Table 1 p. 6) |
| Office (ISO) | 4 x base curve | 400 | 16,000 | same |
| Residential day (ISO) | 2 x base curve | 200 | 8,000 | same |
| Operating theater (ISO) | ISO 2631 base curve | 100 | 4,000 | same |
| VC-A | 260 ug (micro-g) between 4 and 8 Hz; 50 um/s between 8 and 80 Hz | 50 | 2,000 | `verified-full-text` |
| VC-B | 130 ug between 4 and 8 Hz; 25 um/s between 8 and 80 Hz | 25 | 1,000 | `verified-full-text` |
| VC-C | 12.5 um/s between 1 and 80 Hz | 12.5 | 500 | `verified-full-text` |
| VC-D | 6.25 um/s between 1 and 80 Hz | 6.25 | 250 | `verified-full-text` |
| VC-E | 3.1 um/s between 1 and 80 Hz | 3.1 (3.12) | 125 | `verified-full-text` |
| VC-F | 1.6 um/s between 1 and 80 Hz | 1.6 (1.56) | 62.5 | `verified-full-text` |
| VC-G | 0.78 um/s between 1 and 80 Hz | 0.78 | 31.3 | `verified-full-text` |
| NIST-A | 25 nm (1 uin) RMS displacement between 1 and 20 Hz; 3.1 um/s between 20 and 100 Hz | 3.1 above 20 Hz | 125 above 20 Hz | `verified-full-text` (Table 3 p. 12) |
| NIST-A1 | 0.75 um/s between 4 and 100 Hz, "more of a philosophy than a set criterion" (p. 5) | 0.75 | 30 | `verified-full-text` |
| NIST-A1 (2002 wording) | 6 um/s for f <= 5 Hz; 0.75 um/s for 5 < f <= 100 Hz | | | `verified-full-text` (`amick2002nano`, Table 1) |

- The ISO curves have the ISO 2631 shape: constant velocity from 8 to 80 Hz, constant acceleration from 4
  to 8 Hz and acceleration rising as f^-1/2 below 4 Hz (`gordon1991generic`, p. 4 describes the 8 to 80 Hz
  velocity and 4 to 8 Hz acceleration regions; the 1 to 4 Hz slope and the 0.005 m/s^2 base value are
  from ISO 2631-2:1989 as I recall it, not read in an open copy: treat as `secondary-source`, low
  confidence). With that shape the operating-theater curve is 99.5 um/s at 8 Hz (my calculation).
- VC-A at 8 Hz: 50 um/s equals 2.5 mm/s^2 = 256 ug, hence the "260 ug" plateau (my check).
- Decibel forms (`newport_vc`, vendor technical note, `secondary-source`): workshop 90, office 84, VC-A
  66, VC-B 60, VC-C 54, VC-D 48, VC-E 42 dB re 1 uin/s. Its "74 dB" for residential day is a typo
  (8,000 uin/s = 78 dB, my check).
- Measurement interpretation: measurements are repeatable only to about 1 to 2 dB (12 to 26 percent), so
  "an overly strict interpretation of a comparison with the criteria is not encouraged"
  (`amick2005evolving`, p. 3). Steady environments are compared as linear averages, intermittent events
  (traffic, stage motion) in max-hold (p. 3). Large areas are characterized by the mean-plus-one-sigma
  spectrum computed in log space (p. 4, Eqs. 1 to 3).
- The criteria "assume that equipment will be supported on benches or pedestals that are rigidly
  constructed and damped so that amplifications due to resonances are limited" (`amick2005evolving`,
  p. 4). This is the clause that makes the instrument frame's own amplification a design quantity.

### 1.2 How the definition evolved

| Year, source | Change | Tag |
|---|---|---|
| 1983, Ungar and Gordon (Shock and Vibration Bulletin 53; Inter-Noise 83 pp. 487-490, `ungar1983criteria`) | Original "BBN criteria" A to D, one-third octave RMS velocity, derived as lower bounds of tool-maker data | `abstract-only` (history as told in `amick2005evolving` p. 2 and `amick1997generic` p. 9) |
| 1990, Ungar, Sturz and Amick, Sound and Vibration 24(7) (`ungar1990vibration`) | Proposed extending the curves down to 1 Hz at constant velocity for tools with pneumatic isolators (resonance 1 to 4 Hz) | `abstract-only` (no open copy; content as reported in `gordon1999generic` p. 4 and `amick2005evolving` p. 2) |
| 1991, Gordon, SPIE 1619 pp. 71-85 (`gordon1991generic`) | VC-A to VC-E as used by CGA; curves relaxed below 8 Hz ("this frequency range... lies below the lowest resonance frequency", p. 3); velocity justified by the camera "jiggle" argument (p. 4) | `verified-full-text` (author reprint; Table 1 and figures are images, not read) |
| 1993, IES-RP-CC012.1 Appendix C | Curves published by IES; VC-A to VC-E "as measured in one-third octave bands ... over the range 8 to 100 Hz" | `secondary-source` (`amick1997generic` Table 2 p. 9) |
| 1999, Gordon, SPIE 3786 pp. 22-33 (`gordon1999generic`) | Curves "extend from 4 Hz to 100 Hz (80 Hz in many data reports)" (p. 4); restates the Ungar et al. suggestion; detail sizes 8, 3, 1, 0.3, 0.1 um for A to E (Table 1 p. 7) | `verified-full-text` |
| 2002 to 2005 (IEST-RP-CC012.2; `amick2005evolving`) | Curves more stringent than VC-C are flat from 1 Hz ("do not relax the requirements at frequencies below 8 Hz", p. 3); VC-A and VC-B keep the 4 to 8 Hz constant-acceleration segment; VC-F and VC-G added but "not intended for use as design targets" (p. 2); NIST-A described | `verified-full-text` |

### 1.3 Which equipment each class suits

From `gordon1999generic` Table 1 (p. 7), `amick1997generic` Table 2 (p. 9) and `newport_vc`; all
`verified-full-text` except Newport (`secondary-source`):

- Residential day (200 um/s): "probably adequate for computer equipment, probe test equipment and
  low-power (to 20X) microscopes".
- Operating theater (100 um/s): "microscopes to 100X and ... other equipment of low sensitivity".
- VC-A (50 um/s, detail size 8 um): "optical microscopes to 400X, microbalances, optical balances,
  proximity and projection aligners".
- VC-B (25 um/s, 3 um): "optical microscopes to 1000X, inspection and lithography equipment (including
  steppers) to 3 micron line widths".
- VC-C (12.5 um/s, 1 um): "most lithography and inspection equipment to 1 micron detail size".
- VC-D (6 um/s, 0.3 um): "the most demanding equipment including electron microscopes (TEMs and SEMs)
  and E-Beam systems".
- VC-E (3 um/s, 0.1 um): "long path, laser-based, small target systems and other systems requiring
  extraordinary dynamic stability".
- Older BBN/Acentech table (`amick1991stiff`, Table 1 p. 6): 4,000 uin/s (100 um/s) for "bench
  microscopes at up to 100x magnification, laboratory robots"; 2,000 uin/s (50 um/s) for "bench
  microscopes at up to 400x magnification, optical and other precision balances, coordinate measuring
  machines, metrology laboratories"; 500 uin/s for electron microscopes to 30,000x; 250 uin/s above
  30,000x and mass spectrometers.
- Nanotechnology space assignments (`amick2002nano`, Table 2): "Generic Laboratory Space, Optical
  Microscopes, Epitaxy, CVD" -> VC-A/B on 6.5 to 10 m spans with a concrete slab on deep steel or
  concrete framing; "Metrology, Surface Characterization, SEM, SPM, AFM" -> VC-E or NIST-A on slab on
  grade or a waffle/grillage with 3.5 to 5 m column spacing; "Instrument Development" -> NIST-A1 on a
  pneumatically isolated inertia slab. `verified-full-text`.
- NIH Design Requirements Manual Rev. 2.1 (8/2/2024), Table 5.2.2 (printed p. 296)
  (`nih_drm_2024`, `verified-full-text`): general laboratory 50 um/s (structural criterion kfm 6,400
  kips/in-s); bench scopes up to 100x 50 um/s; bench scopes up to 400x 25 um/s; bench microscopes above
  400x and optical equipment on isolation tables 25 um/s; laser-based optical systems 12 um/s; electron
  microscopes to 30,000x 12 um/s; above 30,000x, mass spectrometers 6 um/s; MRI/NMR and "super
  microscope" on slab on grade. Walking paces for compliance (Section 5.2.2, p. 297): 90 steps/min in
  closed corridors, 75 in open ("ghost") corridors, 60 in cross aisles between benches.

### 1.4 What this means for the instrument (my reading, not a source's)

The instrument's most sensitive in-situ measurements (Section 3) sit between VC-A (balances, 400x optics)
and VC-E/NIST-A (probe-type nanomechanics). The generic criteria apply at the equipment's base and assume
a stiff, damped support; any resonance of the T-slot frame between 4 and 80 Hz multiplies the floor input
by its transmissibility (about 1/(2 zeta) at resonance; 25 at zeta = 2 percent), so the frame model
should report the frame-top spectrum against the same curves.

## 2. Ambient and footfall floor vibration in laboratory buildings

### 2.1 What the open literature gives

- No open source found tabulates a measured, "typical" one-third octave spectrum for university
  laboratory floors. The measured spectra that exist in the open reprints are figures only (Amick et al.
  2005 Figs. 4 and 6; Gordon 1991 Fig. 6), so the input spectra below are built from design criteria
  that lab buildings are designed and verified to, plus the AISC prediction equations. Confidence is
  therefore medium for the envelopes and low for "typical".
- Slab on grade vs suspended floors (`amick1991stiff`, p. 2, `verified-full-text`): a slab on grade's
  "frequency content of response ... is similar to that of the supporting soil"; suspended floors
  "typically exhibit a resonance frequency, which is excited by walkers as well as by broadband forces
  from turbulence in piping and ducting". Walker-induced velocity on a suspended floor scales as
  V = Cw/(k f) (k point stiffness, f fundamental frequency; Eq. 1) and mechanical (turbulence) velocity as
  V = Cm/k (Eq. 2).
- Achievable levels (`amick1991stiff`, pp. 1, 5-6, `verified-full-text`): "a criterion of 250
  microinch/sec for microelectronics facilities ... and one of 2000-4000 microinch/sec for research
  facilities using low-power optical microscopes"; with rolled steel spans over about 35 ft "performance
  better than 2000 microinch/sec is generally not possible"; 250 uin/s on upper floors "usually isn't
  considered practical ... where open space is desirable"; a 16 x 16 ft waffle slab (24 in. pans, 4.5 in.
  topping) measured 5-6 x 10^6 lb/in point stiffness and 48 Hz, performing near 250 uin/s; a 12 x 12 ft,
  36 in. deep grillage on a mat: 7-8 x 10^6 lb/in, 69 Hz, designed for 125 uin/s.
- Twelve candidate nanotechnology sites (slab on grade or greenfield) (`amick2005evolving`, p. 5 and
  Fig. 6, `verified-full-text` for the text): "about half did meet" NIST-A and "one site exceeded VC-E";
  six further sites were rejected for excessive vibration. The NIST AML slabs on grade, placed deep in
  the ground, are "much better than NIST-A".
- Footfall on steel-framed floors, AISC Design Guide 11, 2nd ed. (2016) Chapter 6, as published by its
  authors in `davis2019walking` (AISC Engineering Journal 56(3), `verified-full-text`; DG11 itself not
  open, `murray2016dg11` `abstract-only`):
  - Walking categories (Table 1 p. 161): very slow 1.0-1.5 Hz (design 1.25), slow 1.5-1.7 (1.60),
    moderate 1.7-2.0 (1.85), fast 2.0-2.2 Hz (2.10). Very slow applies to "a small laboratory"; fast to
    corridors (p. 161).
  - Damping ratio "from approximately 0.02 for laboratory floors with ceiling below but no partitions to
    0.05 for floor bays with significant full-height partitions" (p. 161).
  - Harmonic force coefficient alpha = exp(-gamma f), gamma = 0.1, 0.09, 0.08 for slow, moderate, fast
    walking (Eq. 5, p. 162).
  - Resonant response (fn below the fourth harmonic, f4max = 6.8, 8.0 and 8.8 Hz for slow, moderate and
    fast): peak acceleration a_p = 21.5 g exp(-gamma fn)/(beta W) (Eq. 9) and peak velocity
    V_p = 1.32 x 10^9 exp(-gamma fn)/(W fn beta) in mips (Eq. 10), W in lb (my reading of the equations;
    Eq. 10 equals Eq. 9 divided by 2 pi fn, which checks). One-third octave RMS velocity due to a resonant
    build-up, Eq. 22 as printed: V_1/3 = 175 x 10^6 exp(-gamma fn)/(W fn beta) mips (Eq. 21 gives the
    acceleration form with 6.39; the two printed constants differ by a factor of about 2.2 after the
    2 pi fn conversion, so check against the PDF before use).
  - Impulse response (fn above f4max): peak velocity v_p = 18.9 x 10^9 f_step^1.43/(W fn^1.30) mips
    (Eq. 25, p. 167), calibrated so that about 10 percent of measured values exceed the prediction.
  - Average measured-to-predicted ratios 0.64 to 0.97 with COV 26 to 46 percent (pp. 164-167).
- FE study of a three-story laboratory building under walking (`chik2019vibration`, IOP EES 220,
  `abstract-only`): maximum RMS 10 um/s (VC-C) at certain points. Model, not measurement; weak evidence.

### 2.2 Recommended base-excitation input spectra (my judgment, built on the sources above)

| Case | Basis | Confidence |
|---|---|---|
| A. Upper floor, design envelope (walkers nearby) | VC-A: the NIH DRM "general laboratory" limit (50 um/s) under the specified walking paces; `amick2002nano` assigns CVD and generic lab space to VC-A/B; `amick1991stiff` says long-span steel lab floors rarely do better than 2,000 uin/s | medium |
| B. Upper floor, ambient (no nearby walker) | VC-B (25 um/s): the "B" end of the VC-A/B range assigned to generic labs | low |
| C. Slab on grade, typical campus building | VC-D (6.25 um/s, flat from 1 Hz): the class that slabs on grade are used to reach (`amick2002nano` Table 2) | low to medium |
| D. Slab on grade, quiet site | NIST-A: about half of 12 candidate nanotech sites met it (`amick2005evolving` p. 5) | medium |
| E. Poor upper floor (sensitivity case) | ISO operating theater, 100 um/s from 8 to 80 Hz (older long-span building) | low |

Extensions that are mine, not the sources': VC-A and VC-B are defined only from 4 Hz; below 4 Hz I kept
the constant-acceleration plateau (conservative; 406 um/s at 1 Hz for VC-A). All curves are held flat
from 80 to 100 Hz. The criteria are band limits, not spectra; a measured floor that "meets VC-A" usually
sits below the line in most bands, so using the line in every band at once is conservative for broadband
response and about right at the floor's own resonance. Apply the same spectrum in each axis separately
(the criteria are defined per axis), and for an upper floor expect the vertical axis to dominate near the
floor's fundamental (typically 5 to 10 Hz for steel-framed lab bays, my judgment from the DG11 walking
categories).

| fc (Hz) | A: upper floor, envelope (VC-A) um/s | B: upper floor, ambient (VC-B) um/s | C: slab on grade, typical (VC-D) um/s | D: slab on grade, quiet (NIST-A) um/s | E: poor upper floor (ISO op. theater) um/s | A as accel. PSD g^2/Hz | C as accel. PSD g^2/Hz |
|---|---|---|---|---|---|---|---|
| 1 | 405.8 | 202.9 | 6.25 | 0.157 | 1592 | 2.92e-07 | 6.92e-11 |
| 1.25 | 324.6 | 162.3 | 6.25 | 0.196 | 1139 | 2.34e-07 | 8.66e-11 |
| 1.6 | 253.6 | 126.8 | 6.25 | 0.251 | 786 | 1.82e-07 | 1.11e-10 |
| 2 | 202.9 | 101.5 | 6.25 | 0.314 | 563 | 1.46e-07 | 1.38e-10 |
| 2.5 | 162.3 | 81.2 | 6.25 | 0.393 | 403 | 1.17e-07 | 1.73e-10 |
| 3.15 | 128.8 | 64.4 | 6.25 | 0.495 | 285 | 9.27e-08 | 2.18e-10 |
| 4 | 101.5 | 50.7 | 6.25 | 0.628 | 199 | 7.30e-08 | 2.77e-10 |
| 5 | 81.2 | 40.6 | 6.25 | 0.785 | 159 | 5.84e-08 | 3.46e-10 |
| 6.3 | 64.4 | 32.2 | 6.25 | 0.990 | 126 | 4.63e-08 | 4.36e-10 |
| 8 | 50.0 | 25.0 | 6.25 | 1.257 | 99 | 3.55e-08 | 5.54e-10 |
| 10 | 50.0 | 25.0 | 6.25 | 1.571 | 99 | 4.43e-08 | 6.92e-10 |
| 12.5 | 50.0 | 25.0 | 6.25 | 1.963 | 99 | 5.54e-08 | 8.66e-10 |
| 16 | 50.0 | 25.0 | 6.25 | 2.513 | 99 | 7.09e-08 | 1.11e-09 |
| 20 | 50.0 | 25.0 | 6.25 | 3.142 | 99 | 8.86e-08 | 1.38e-09 |
| 25 | 50.0 | 25.0 | 6.25 | 3.100 | 99 | 1.11e-07 | 1.73e-09 |
| 31.5 | 50.0 | 25.0 | 6.25 | 3.100 | 99 | 1.40e-07 | 2.18e-09 |
| 40 | 50.0 | 25.0 | 6.25 | 3.100 | 99 | 1.77e-07 | 2.77e-09 |
| 50 | 50.0 | 25.0 | 6.25 | 3.100 | 99 | 2.22e-07 | 3.46e-09 |
| 63 | 50.0 | 25.0 | 6.25 | 3.100 | 99 | 2.79e-07 | 4.36e-09 |
| 80 | 50.0 | 25.0 | 6.25 | 3.100 | 99 | 3.55e-07 | 5.54e-09 |
| 100 | 50.0 | 25.0 | 6.25 | 3.100 | 99 | 4.43e-07 | 6.92e-09 |

Columns A to E are one-third octave band RMS velocities; the PSD columns are my conversion with the formula in the header (bandwidth 0.2316 fc, g = 9.80665 m/s^2).

Other design guides asked about: The Concrete Centre CCIP-016 (Willford and Young, 2006; `ccip016`) and
SCI P354 (Smith, Hicks and Devine, 2009; `scip354`) have no open copy that I could reach (the Concrete
Centre's page lists no download); both `abstract-only`. Muhammad and Reynolds (2019,
`muhammad2019floors`, open copy at Exeter, not read here) compare DG11, CCIP-016 and SCI P354 predictions
against measured floors and is the next thing to read if the floor model matters.

## 3. Vibration sensitivity of the instrument's in-situ measurements

### 3.1 Microbalances, TGA and magnetic-suspension balances

- Generic class: VC-A covers "microbalances, optical balances" (`gordon1999generic` Table 1 p. 7,
  `verified-full-text`); the older BBN/Acentech table puts "optical and other precision balances" at
  2,000 uin/s = 50 um/s (`amick1991stiff` Table 1 p. 6, `verified-full-text`). These are the only
  numeric floor classes for balances that I found.
- Balance makers give placement rules, not numbers (`sartorius2024weighing`, white paper, Oct. 2024,
  p. 3, `verified-full-text`): the working space "should be low-vibration"; weighing tables "should be
  placed in the corner of the room ... the place in a building with the least amount of vibration"; a
  permanently installed table or one "with a stone slab is best"; the table should be "so stable that it
  does not bend when leaning on it"; "The balance display may not change when leaning on the table"; and
  tables should be "anti-magnetic (no steel plate)". Scale intervals: microbalance d = 1 ug,
  ultra-microbalance 0.1 ug (Table 1 p. 2).
- Mettler Toledo's "Weighing the Right Way" guide returned 403 to a plain fetch; a search snippet says it
  advises placing the balance over the bench legs and in a room corner (`secondary-source`, snippet only).
- Magnetic-suspension or TGA balance vibration specifications: not found in open sources. Design
  consequence (my judgment): the "display must not change when leaning on the table" rule is a stiffness
  requirement on whatever carries the balance; if the balance sits on the instrument frame, a person
  leaning on the frame or bench is a load case for Run 4 (see Section 6 for magnitudes).

### 3.2 Machine vision and telecentric imaging at a few um per pixel

- The velocity basis of the VC curves is the camera-blur argument (`gordon1991generic`, p. 4,
  `verified-full-text`): with 100 um resolution and 0.01 s exposure, image motion should not exceed 10 um
  (10 percent of resolution) in 0.01 s, i.e. 1,000 um/s.
- Vendor rule (`vaimaging_blur`, knowledge-center note, `verified-full-text`): "When the object moves for
  more than 0.5 pixel during the exposure time, the image will have motion blur."
- Worked numbers (my calculation): 3 um/pixel, 0.5 pixel allowed, 10 ms exposure -> 150 um/s relative
  velocity between camera and sample (about 106 um/s RMS for a sine). Blur alone is therefore a VC-A to
  ISO operating-theater level requirement. Sub-pixel tracking is stricter: 0.1 pixel (0.3 um) displacement
  amplitude at 10 Hz is 19 um/s peak (VC-B to VC-C), and at 30 Hz 57 um/s. The quantity is relative motion
  across the frame's camera-to-sample loop, which the FE model can output directly.
- Optical microscopes as a proxy (`amick2005evolving`, pp. 2 and 8, Figs. 1-2, `verified-full-text`):
  perception thresholds measured at 40x to 1000x on a Nikon bench microscope are most sensitive between 10
  and 30 Hz (internal resonances there) and scale with magnification; VC-A covers 400x and VC-B 1000x.

### 3.3 Nanoindentation and probe-type mechanics

- No indenter maker's numeric floor criterion was reachable by plain fetch (KLA, Bruker and Anton Paar
  pages are script-rendered or returned 403).
- Closest documented maker criterion (Bruker Dimension Icon AFM installation guide, hosted by KTH,
  `bruker_icon_site`, `verified-full-text`): "The prepared site should not exceed vibration criteria D
  (VC-D) in any direction, vertical or horizontal", 1/3 octave, 1 s time constant, exponential averaging;
  acoustic noise below 85 dBC with its hood. An AFM, not an indenter: use as a proxy, medium-low
  confidence.
- Generic assignment: SPM/AFM and surface characterization -> VC-E or NIST-A (`amick2002nano` Table 2).
- Why makers ship isolation: KLA's G200 brochure (`kla_g200`, p. 3, `verified-full-text`) gives
  displacement resolution below 0.01 nm (XP head) and 0.2 pm (DCM II) and "noise levels less than 1 A"
  in real-world testing. A VC-A floor at 10 Hz is 50 um/s, or 0.8 um RMS displacement (my calculation),
  four orders of magnitude above that noise floor, so the indenter frame loop and an isolation table must
  reject almost all of the floor motion. NPL ran its NanoTest "on an anti-vibration table inside an
  acoustic enclosure", on a concrete block of about 1,300 kg on four pneumatic isolators, and noted the
  system "is sensitive to horizontal vibrations" (`npl_mpe4`, NPL Report DEPC-MPE 004, p. 10 of 33,
  `verified-full-text`). The G200 user's guide reportedly specifies a negative-stiffness isolation table
  and an insulated cabinet (`secondary-source`, snippet only).
- Implication for this instrument (my judgment): CNT forest indentation works at micrometer depths and
  millinewton to newton loads, so the noise target is likely tens of nanometers rather than sub-nanometer;
  the load frame's relative tip-to-sample motion under the Section 2 inputs is the quantity to check, not
  the floor class.

## 4. Bolted aluminum T-slot frames: section properties, joint stiffness, damping

(Gathered by sub-helper B; I spot-checked the Kopets Table 2 values and the item "light" profile data in
the saved full text, both confirmed.)

### 4.1 Maker section data for 30 x 30 profiles with an 8 mm slot

| Part | A (cm^2) | Ix = Iy (cm^4) | It (cm^4) | W (cm^3) | Mass (kg/m) | Source, tag |
|---|---|---|---|---|---|---|
| Bosch Rexroth 3842990720, 30x30, slot 8, 4 open slots | 3.1 | 2.8 | 0.29 | 1.8 (Wt 0.33) | 0.9 | `tslot_bosch_3842990720`, product page attribute table, `verified-full-text` |
| item Profile 6 30x30 light, 0.0.419.06 | 3.43 | 2.9 | 0.3 | 1.94 | 0.93 | `tslot_item_6_3030L`, Technical Data tab, `verified-full-text` |
| item Profile 6 30x30 (standard), 0.0.419.01 | 4.67 | 4.15 | 0.41 | 2.77 | 1.26 | `tslot_item_6_3030`, Technical Data tab, `verified-full-text` |
| 80/20 30-3030 | 3.144 | 2.7221 | not published | - | 0.870 | `tslot_8020_30-3030`, product page, `verified-full-text` |
| Bosch 30x30 as tabulated in a 2013 thesis | 3.1 | 2.7 | 0.3 | - | 0.8 | `tslot_guler2013thesis`, Table 2.1 p. 22 and Table 2.4 p. 29, `secondary-source` |

- Other maker data: item groove pull-out force 1,750 N (standard) and 500 N (light); item calculator yield
  point 195 N/mm^2. 80/20 lists 6063-T6, yield 172.37 N/mm^2, E = 68,947.6 N/mm^2.
- It/Ix is 0.099 to 0.107 for the 30 mm profiles (vs 0.68 for item 80x80, It 128.4, Ix 187.7 cm^4), so
  do not borrow torsion ratios from large profiles.
- A x 2.70 g/cm^3 reproduces the listed masses; for McMaster 5537T902 (about 2.81 cm^2) that predicts
  about 0.76 kg/m, and by area scaling about Ix 2.4 to 2.6 cm^4 and It about 0.25 cm^4 (sub-helper's
  estimate, low confidence; the McMaster and Misumi pages render their data by script and gave nothing).
- Deflection formula: f = F L^3/(3 E I x 10^4) for a cantilever (N, mm, N/mm^2, cm^4) is plain beam
  theory; moduli used in the sources: 68,947.6 N/mm^2 (80/20), 69 GPa (Güler thesis p. 26), 71 GPa
  (Kopets p. 4). The catalogs' E = 70,000 N/mm^2 and connector permissible-load tables were not found in
  an open copy (Bosch Rexroth and item catalogs: not reached).

### 4.2 Joint rotational stiffness

- Kopets et al. 2022 (`tslot_kopets2022`, Appl. Sci. 12:4514, Table 2 p. 15, `verified-full-text`), a
  3D-printer frame of 0.85 kg/m profile: "Profile angle stiffness kP 3700 N·m/rad" (3.7 kN·m/rad) and
  linear-guide mount stiffness kL = 2,000 N·m/rad. How kP was obtained is not stated (medium-low
  confidence).
- Same paper, measurement (p. 4 and Fig. 2 p. 5): a 20 x 20 profile cantilever, L = 0.38 m, on hidden
  corner brackets: first mode 22.1 Hz with one bracket, 45.2 Hz with two, vs 135.86 Hz for a rigid base;
  with one bracket "several peaks emerge because of the joint stiffness non-linearity". Back-calculated
  with their Eq. 9 (k = (1/3) omega^2 L^2 M, M = 0.164 kg): 0.152 and 0.637 kN·m/rad (sub-helper's
  calculation).
- Golewski and Sadowski 2019 (`tslot_golewski2019`, Sec. 4.3 p. 343, `verified-full-text`): FE of a
  "popular lock" central connector in a 39.5 mm profile, no clearances: 28.75 N·m at 0.45 deg -> 3.66
  kN·m/rad; about the other axis 25.5 N·m at 0.019 deg -> 76.9 kN·m/rad; axial 2,009 N at 0.2 mm -> 10.0
  kN/mm. Tested joint carried 3.87 kN at 4 mm vs 5.52 kN in FE, so real joints are softer.
- Güler 2013 thesis (`tslot_guler2013thesis`, Table 2.10 p. 36, `secondary-source` for the profile data,
  `verified-full-text` for the test): 45 x 45 L-frame, bonded-joint FE vs hammer test 50.54 vs 45.03 Hz,
  113.27 vs 84.05 Hz, 22.53 vs 21.01 Hz, i.e. the real joint keeps 0.79, 0.55 and 0.87 of the bonded
  stiffness (squared frequency ratios). Whole machine frames modeled with equivalent connector beams
  came out 2 to 16 percent stiff (Tables 2.13 to 2.15 pp. 40-41). The journal version (Güler and
  Karagülle 2016, `tslot_guler2016`) is `abstract-only` (SciELO returned 403).
- Scale check (sub-helper's calculation): a Bosch 30x30 member has EI = 1,960 N·m^2, so its own end
  rotational stiffness 4EI/L is 26, 16 and 7.8 kN·m/rad at L = 0.3, 0.5 and 1 m: the joints (0.15 to
  3.7 kN·m/rad) are as soft as or softer than the members, and will set the low modes (Kopets' finding).
- Vendor claim (`tslot_anglelock2022`, Anglelock white paper, p. 4, `secondary-source`): bolted joint within 5
  percent of a welded joint's stiffness; no value in kN·m/rad. Strength of that proprietary 40 mm
  bracket: about 2,900 N·m (bracket), 1,695 N·m limiting rail moment, proof to fracture 1,800 to 3,690
  N·m, bolts at 20.33 N·m (`tslot_anglelock2022` p. 5; `tslot_anglelock2026` pp. 12, 15).
- Suggested FE input (sub-helper's judgment, which I share): 3.5 kN·m/rad per bracketed corner as the
  nominal value, swept from 0.5 to 20 kN·m/rad, plus a rigid-joint bound.

### 4.3 Damping

- No measured modal damping for an assembled T-slot frame was found.
- Jointed metal structures: zeta = 0.03 to 0.07; continuous metal 0.02 to 0.04; aluminum material loss
  factor about 1e-4 (Adams and Askenazi as tabulated by `tslot_irvine2010`, Table 3 p. 3,
  `secondary-source`).
- Bolted beams below macro-slip: zeta = 0.11 to 0.26 percent at high torque, up to 1.2 percent at low
  torque, vs 0.010 to 0.025 percent for an unjointed beam (Deaner et al. 2013, `tslot_deaner2013`,
  `abstract-only`, as quoted by `tslot_cross2026` p. 6, `secondary-source`). Cross 2026 assumed loss
  factor 0.01 for bolted ends plus 0.001 for the aluminum of an 80/20 3030 member (pp. 6, 10).
- Suggested FE input (judgment): zeta = 2 percent nominal, bounds 0.5 and 5 percent; use 0.5 percent
  for floor-to-frame transmissibility because it is the conservative case.
- Related: a 3D-printed accelerometer mount on T-slot stayed within plus or minus 3 dB to 1,000 Hz,
  hose-clamp and zip-tie mounts only to 800 Hz (`tslot_hummel2025`, pp. 9-10), useful for the modal test.

## 5. Robot loads (gathered by sub-helper C; I spot-checked the UR10e stand text and the ISO table row values in the saved full text)

### 5.1 ISO/TS 15066:2016 body-region limits (standard paywalled; values from open secondary sources)

Quasi-static (clamping) force limits, spring constants and effective masses from Ghanbarzadeh and Najafi
(`robot_ghanbarzadeh2023`, arXiv:2311.13814, Table 1 p. 4, `secondary-source`, high confidence):

| Body region | Quasi-static force (N) | k (N/mm) | Effective mass (kg) |
|---|---|---|---|
| Skull and forehead | 130 | 150 | 4.4 |
| Face | 65 | 75 | 4.4 |
| Neck | 150 | 50 | 1.2 |
| Back and shoulders | 210 | 35 | 40 |
| Chest | 140 | 25 | 40 |
| Abdomen | 110 | 10 | 40 |
| Pelvis | 180 | 25 | 40 |
| Upper arm and elbow | 150 | 30 | 3 |
| Lower arm and wrist | 160 | 40 | 2 |
| Hand and fingers | 140 | 75 | 0.6 |
| Thigh and knee | 220 | 50 | 75 |
| Lower leg | 130 | 60 | 75 |

- Transient (impact) limits are twice the quasi-static values, and transient contact with the head and
  face is not permitted (`robot_schaffert2019`, KTH MSc thesis, p. 22, `secondary-source`). Cross-checks:
  hand 140 N quasi-static and 280 N transient (`robot_svarny2022`, p. 4); back 420 N transient
  (`robot_kirschner2022`, Table II p. 6).
- The pressure-limit table (N/cm^2) was not found in an open source.
- This annex now lives in ISO 10218-2:2025 as informative Annex M (`robot_hartmann2026`, p. 42).
- Do not use the MM Science Journal 2021 table labeled ISO/TS 15066: it carries the older BG/BGIA values
  (sub-helper's check).

### 5.2 Universal Robots UR10e (e-Series) loads on the stand and safety settings

From the UR10e User Manual 711-039-00 (software 5.19) (`robot_ur10e_um`, `verified-full-text` unless
noted):

| Load on the stand (Sec. 6.2, PDF p. 44; worst case, includes a safety factor of 2.5) | Mz (N·m) | Fz (N) | Mxy (N·m) | Fxy (N) |
|---|---|---|---|---|
| During stops | 990 | 1,700 | 1,460 | 1,160 |
| Normal operation | 830 | 1,450 | 860 | 860 |

- "The stand should have a minimum resonance frequency of 45Hz" (PDF p. 45). This is the modal target for
  the robot pedestal or deck. Static stiffness is called out too: a soft stand makes the arm miss
  waypoints and can cause protective stops (p. 45).
- The mounting surface must withstand 10 times the full base-joint torque and 5 times the arm weight
  (PDF p. 41); base fixed with four M8 grade 8.8 bolts.
- Arm 33.3 kg, payload 12.5 kg, reach 1,300 mm, force/torque sensor accuracy 5.5 N (`robot_ur10e_spec`).
- Safety-function tolerances: force limit plus or minus 25 N, stopping time 50 ms, stopping distance 40
  mm; hand-guiding speed at most 250 mm/s; recovery-mode force limit 100 N (PDF pp. 105, 110).
- Factory safety preset as shown in the PolyScope software handbook (`robot_ur_swhandbook`, Sec. 2.6.1,
  PDF p. 37, read from a screenshot, medium confidence): tool and elbow force 150 N normal and 120 N
  reduced; power 300 and 200 W; momentum 25 and 10 kg·m/s; stopping time 400 and 300 ms; stopping
  distance 500 and 300 mm; tool speed 1,500 and 750 mm/s.
- The commonly quoted user-settable force range (for example 50 to 250 N) was not found in the manual
  text; not verified.
- Stopping distance and time at full speed, full reach, 12.5 kg payload (Sec. 2.3.2, PDF pp. 22-24, read
  from graphs, medium confidence): base joint about 0.25 m and 0.20 s; shoulder joint about 0.47 m and
  0.36 s; elbow (Sec. 2.3.1, PDF p. 21) 0.065 m.
- No separate UR12e manual was found; the UR10e numbers are the closest open data (the UR12e is the
  same-size successor with a higher payload, so check before relying on them).

### 5.3 Measured collision and contact forces

- UR10 (`robot_ponikelsky2024`, Symmetry 16:131, Table 4 p. 7, `verified-full-text`): 85 to 133 N at
  20 mm/s, up to 231 N at 200 mm/s, up to 376 N at 400 mm/s.
- UR10e (`robot_kirschner2022`, Table II p. 6): hand contact at 0.28 m/s gave 316 N and 230 N at two
  positions.
- UR10e (`robot_svarny2022`, p. 4): the ISO/TS 15066 energy formula gives a permissible speed of 0.26 m/s
  for a 280 N transient hand limit.

### 5.4 Robotiq Hand-E gripper

Grip force 20 to 185 N, stroke 50 mm (100 mm long-stroke version), payload 7 kg (older sheets say 5 kg),
mass about 1.0 to 1.1 kg (`robot_robotiq_hande`, product page, `verified-full-text`).

## 6. Service, leaning and guard loads (gathered by sub-helper C)

- SEFA 8-M-2026 laboratory casework (now free from SEFA; `bench_sefa8m2026`, `verified-full-text`):
  cabinet top 2,000 lb (907 kg) for 10 min (Sec. 4.2, PDF p. 11); 200 lb concentrated load on the top
  centerline (Sec. 4.3); shelves 40 lb/ft^2 up to 200 lb with deflection at most span/180 and 0.25 in.
  (Sec. 7.2, PDF p. 16); tables 600 lb (272 kg) evenly distributed with deflection at most 1/360 of the
  span and not more than 1/8 in. (3.175 mm) (Sec. 10.2, PDF pp. 20-21); table racking test with 250 lb,
  adapted from BIFMA X5.5-1989 (Sec. 10.3, PDF p. 21). SEFA 8-PH-2026 uses the same values
  (`bench_sefa8ph2026`).
- ANSI/BIFMA X5.5 (desk and table: functional vertical concentrated load and proof load) was not found
  in an open copy (`bench_bifma_x55`, `abstract-only`).
- IBC 2021 as adopted in Utah (`bench_ibc2021_utah`, `verified-full-text`): guards and handrails 50
  lb/ft (0.73 kN/m) and a single 200 lb (0.89 kN) concentrated load (Sec. 1607.9.1 and 1607.9.1.1);
  infill 50 lb (Sec. 1607.9.1.2); grab bars 250 lb (Sec. 1607.9.2); laboratory live load 60
  psf (2.87 kPa) for hospital laboratories (Table 1607.1). ASCE 7-22 Sec. 4.5.1 carries the same guard
  loads but was read only through the IBC text.
- OSHA 29 CFR 1910.29 (eCFR, `bench_osha191029`, `verified-full-text`): top rail 200 lb (890 N) in any
  outward or downward direction, (b)(3); midrail 150 lb (667 N), (b)(5); handrail 200 lb, (f)(7);
  toeboard 50 lb (222 N), (k)(1)(vi); top rail height 42 in. plus or minus 3 in., (b)(1).
- Leaning on a balance table (Section 3.1): "The balance display may not change when leaning on the
  table" (`sartorius2024weighing`, p. 3). A suggested service-load set for the frame (my judgment):
  890 N (200 lbf) at any point a person can lean or push, in any direction, plus the SEFA 1/360 span
  (at most 3.2 mm) deflection limit for work surfaces, and the UR stand loads above for the robot deck.

## 7. Seismic design of nonstructural lab equipment, Provo, Utah

### 7.1 USGS ASCE 7-22 values for BYU (40.2518 N, 111.6493 W), Risk Category II

From the USGS Seismic Design Web Service (`usgs_asce722_ws`, queried 2026-12-11; the documented
`/ws/designmaps/asce7-22.json` URL now redirects to `/ws/building-codes/asce7-22/calculate`; raw
responses saved as `usgs_asce722_provo.json` (Default) and `usgs_asce722_provo_siteD.json`).
`verified-full-text` (data service output).

| Site class | SS | S1 | SMS | SM1 | SDS | SD1 | PGAM | TS (s) | T0 (s) | TL (s) | SDC |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Default | 1.50 | 0.56 | 1.58 | 1.16 | 1.05 | 0.77 | 0.56 | 0.732 | 0.146 | 8 | D |
| D | 1.50 | 0.56 | 1.48 | 1.16 | 0.99 | 0.77 | 0.53 | 0.783 | 0.157 | 8 | D |
| CD | 1.50 | 0.56 | 1.58 | 1.00 | 1.05 | 0.67 | 0.56 | 0.633 | 0.127 | 8 | D |
| C | 1.50 | 0.56 | 1.53 | 0.76 | 1.02 | 0.51 | 0.55 | 0.497 | 0.0995 | 8 | D |

(Values in g; service version erp-design-ws 1.2.4.) Use SDS = 1.05 g (Default) unless BYU Facilities
gives a site class.

### 7.2 ASCE 7-22 Chapter 13 force equation (from open secondary sources)

ASCE 7-22 itself is paywalled. The equation and factor definitions below are from the California HCAI
ASCE 7-22 webinar handout (`hcai2025asce722`, a state agency's training slides, pp. 7-10 and 14-21) and
a Simpson Strong-Tie engineering blog worked example (`simpson2026asce722`), both `secondary-source`; the
ATC-120 background is `nistgcr18917` (`verified-full-text`, Table 4-7 p. 4-56).

- Eq. 13.3-1: Fp = 0.4 SDS Ip Wp (Hf/Rmu)(CAR/Rpo), with Eq. 13.3-2 upper limit 1.6 SDS Ip Wp and Eq.
  13.3-3 lower limit 0.3 SDS Ip Wp. (Form and limits: HCAI p. 9 shows the 0.4 SDS Ip Wp and Rmu terms;
  the limits are referred to in both sources and match my check of the Simpson example, where the 0.3
  minimum governs and 2 x 720 lb = 1,440 lb with the overstrength factor.)
- Hf (Eq. 13.3-4) = 1 + a1 (z/h) + a2 (z/h)^10, a1 = 1/Ta <= 2.5, a2 = 1 - (0.4/Ta)^2 >= 0; Eq. 13.3-5
  when Ta is unknown: Hf = 1 + 2.5 (z/h). Range: 1.0 at or below grade, at most 3.5 above grade (HCAI p.
  8; Simpson: z/h = 0.2 gives Hf = 1.5).
- Rmu (Eq. 13.3-6) = [1.1 R/(Ie Omega0)]^1/2 >= 1.3; 1.3 when the building's seismic-force-resisting
  system is unknown; 1.0 at or below grade; at most 1.71 for listed systems (HCAI p. 10; Simpson). Hf/Rmu
  is at most 2.69 above grade and 1.0 at or below grade (HCAI p. 10).
- CAR and Rpo come from Table 13.6-1 (mechanical and electrical) and differ for components supported at
  or below grade versus above grade. Rows readable in the open sources:

| Table 13.6-1 row (ASCE 7-22) | CAR at/below grade | CAR above grade | Rpo | Omega0p | Source |
|---|---|---|---|---|---|
| Equipment support structures and platforms with Tp/Ta < 0.2 or Tp <= 0.06 s | NA | 1 | 1.5 | 2 | HCAI pp. 18, 21 |
| Supports and platforms that are seismic-force-resisting systems with R > 3 | 1.4 | 1.4 | 1.5 | 2 | HCAI pp. 18, 21 |
| Supports and platforms with R <= 3 | 1.8 | 2.2 | 1.5 | 1.75 | HCAI pp. 18, 21 |
| Supports and platforms, "other systems" | 2.2 | 2.8 | 1.5 | 1.5 | HCAI pp. 18, 21 |
| Generators (example in Simpson blog) | 1 (as used) | | 1.5 | 2 | Simpson |
| Partial table summary | CAR/Rpo spans 0.67 to 1.46 in ASCE 7-22 vs ap/Rp about 0.41 in 7-16 | | | | HCAI p. 14 |

- Supports are "equipment support structures" when legs or frames exceed 24 in. (ASCE 7-22 commentary
  C13.6.4 as quoted on HCAI p. 16); CAR of a component on a support "shall not be less than" the
  support's (Section 13.3.1.3, HCAI p. 18).
- The row "Other mechanical or electrical components" is shown on HCAI p. 25 only as an image; its
  values were not readable here (open item: read Table 13.6-1 on BYU's network).
- Vertical: the Simpson example takes the vertical effect per Section 12.4.2.2 (0.2 SDS times the dead
  load, from my knowledge of 12.4.2.2; `secondary-source`).
- Exemptions: in SDC D the component exemptions in Table 13.1-1 are "tied to the weight of the component
  being less than 400 lb" (Simpson); the exact conditions (Ip = 1.0, flexible connections, mounting
  height) were not read in an open copy.
- Ip: 1.5 for components needed after an earthquake in essential facilities and for life-safety systems
  (Simpson); ASCE 7 also gives Ip = 1.5 to components containing hazardous substances above an AHJ
  threshold (my recollection of Section 13.1.3; not verified). With flammable and toxic process gases on
  the frame, ask BYU's AHJ which applies.

### 7.3 What it gives for the instrument frame (my calculation, SDS = 1.05 g, Ip = 1.0)

| Case | Hf | Rmu | CAR | Rpo | Fp/(Ip Wp) | Governing |
|---|---|---|---|---|---|---|
| On slab on grade, frame flexible ("other systems") | 1.0 | 1.0 | 2.2 | 1.5 | 0.62 | Eq. 13.3-1 |
| On slab on grade, frame rigid (Tp <= 0.06 s, fp >= 16.7 Hz), CAR taken as 1 | 1.0 | 1.0 | 1 | 1.5 | 0.32 | minimum 0.3 SDS |
| Upper floor at z/h = 0.5, Ta unknown, system unknown, frame flexible | 2.25 | 1.3 | 2.8 | 1.5 | 1.36 | Eq. 13.3-1 |
| Upper floor at z/h = 0.5, frame rigid | 2.25 | 1.3 | 1 | 1.5 | 0.48 | Eq. 13.3-1 |
| Roof level (z/h = 1), frame flexible | 3.5 | 1.3 | 2.8 | 1.5 | 1.68 | maximum 1.6 SDS |

Vertical, concurrent: about 0.2 x 1.05 = 0.21 Wp. The rigid-support row shows that a T-slot frame whose
fundamental mode (with its payload) is above about 16.7 Hz gets a much lower design force on an upper floor; that
is a modal-analysis target Run 4 can check (0.48 vs 1.36 Wp at mid-height, about 2.8 times less). With Ip = 1.5 every value scales by 1.5 (the 1.6 SDS cap
becomes 2.52).

### 7.4 University rules for restraining lab equipment

- UCLA EH&S lab inspection guidance (`ucla_ehs_lab`, `verified-full-text`): "Seismically anchor
  equipment/items standing 5 feet or taller from the ground"; items on benchtops "standing 6 feet or
  taller from the ground need to be anchored"; EH&S "may require" anchoring of anything that could fall
  and seriously injure someone; storage shelves must have seismic restraints (lips, bars, bungee cords).
- UC Berkeley EH&S: equipment over 400 lb with a center of gravity 4 ft or higher must be restrained, with
  the restraint designed by a qualified structural engineer; lab checklist asks about items over 4 ft
  tall or over 400 lb (`berkeley_ehs_bracing`, `secondary-source`, snippet only: the page fetched but the
  text was not in its HTML).
- University of Washington EH&S: secure items 4 ft or taller with a height-to-least-base ratio of 2.5
  (`uw_ehs_earthquake`, `secondary-source`, snippet only).
- Stanford's ProtectSU program shares restraint cost for lab equipment costing $20,000 or more (snippet
  only, `stanford_ehs_mitigation`). University of Utah: nothing found.
- FEMA E-74 (lab equipment and benches): fema.gov returned 403 to a plain fetch; not read.

## Not found or not verified (open items for a BYU-network helper)

- Ungar, Sturz and Amick (1990), Sound and Vibration 24(7): no open copy (content known only as reported).
- AISC Design Guide 11, 2nd ed. (2016) itself, CCIP-016 and SCI P354: not open (DG11 Chapter 6 read
  through Davis and Liu 2019).
- A measured, tabulated "typical" one-third octave spectrum for university lab floors (slab on grade or
  upper floor): not found; the input spectra above are criteria-based.
- Numeric floor criteria from nanoindenter makers (KLA, Bruker Hysitron, Anton Paar) and for TGA or
  magnetic-suspension balances: not found (pages script-rendered or 403).
- ASCE 7-22 Table 13.6-1 row "Other mechanical or electrical components" (image only on HCAI p. 25),
  the Table 13.1-1 exemption conditions and the Ip = 1.5 hazardous-contents clause: not read in an open
  copy. FEMA P-2082 and FEMA E-74: fema.gov returned 403. University of Utah restraint rules: not found.
- Bosch Rexroth and item catalog connector load tables and E = 70,000 N/mm^2 statement; McMaster
  5537T902 and Misumi HFS6-3030 section data (script-rendered pages); measured moment-rotation curves for
  standard T-slot brackets; measured damping of an assembled T-slot frame.
- ISO/TS 15066 pressure limits; the UR custom force-limit range; a UR12e manual; ANSI/BIFMA X5.5 load
  values; OSHA Technical Manual robotics chapter (403).
