# v4 narration: fact-check

Claims in the v4 script that go beyond this repo's own records, checked against primary or maker sources on
2026-12-13 (a separate agent read each source; nothing was signed into, and no one was contacted). Numbers
that come from the repo's own runs are checked against those records instead; the scene's **Source** line in
[`script.md`](script.md) names them, and the cards read them at build time ([`cards.py`](cards.py)).

| No. | Claim as first drafted | Verdict | Source | What the script says now |
|---|---|---|---|---|
| 1 | Quantum (DFT) molecular dynamics follows a few hundred atoms for picoseconds | supported | Omranpour, Elsner, Lausch and Behler, ACS Catal. 2025, [doi:10.1021/acscatal.4c06717](https://doi.org/10.1021/acscatal.4c06717), abstract: "at most a few hundred atoms for simulation times of up to tens of picoseconds"; Mishin, Acta Mater. 214, 116980 (2021), section 2.1: "about a hundred picoseconds" | "Quantum calculations are too slow to watch a particle die" (scene 22); the card gives run 11's own planned 10 to 160 ns per run |
| 2 | A machine-learned potential runs thousands of times faster than DFT | supported with a basis | Shuang et al., Mach. Learn.: Sci. Technol. 6 (2025), [doi:10.1088/2632-2153/adea2d](https://doi.org/10.1088/2632-2153/adea2d): "at least three orders of magnitude faster" (125-atom W cell, one CPU core; the gap grows with size) | dropped from the narration; scene 22 states what the runs reach instead (tens of nanoseconds per particle) |
| 3 | Noda et al. 2007: forests from 0.45, 0.50 and 0.55 nm of iron differed | **not supported as worded** | Noda et al., Jpn. J. Appl. Phys. 46, L399 (2007), [doi:10.1143/JJAP.46.L399](https://doi.org/10.1143/JJAP.46.L399) (read in the arXiv preprint, [0704.0915](https://arxiv.org/abs/0704.0915)): the uniform 0.45, 0.50 and 0.55 nm films (Fig. 1a, 30 min) all gave forests about 2.5 mm thick, and no difference is reported. The sensitivity shows on the gradient samples (Fig. 2b, 10 min, on air-oxidized Al): about 0.11 mm at 0.36 nm and 1.0 mm at 0.43 nm of iron, digitized from the preprint's plot | "On an iron gradient, Noda's group saw forests grow from about 0.1 to 1 millimeter tall between 0.36 and 0.43 nanometers of iron" (scene 18; question 8's card says the same). **For the records:** REQ-251's source line in `requirements/requirements.yaml` repeats the misreading ("forests from 0.45, 0.50 and 0.55 nm of Fe differed"); its 0.05 nm target needs the Fig. 2b slope as its basis instead. Left for the metrology owner to change; this run edits only the video folder |
| 4 | FKM O-rings are rated to 204 °C; Kalrez 7075 to 327 °C | supported, "continuous" dropped | Parker O-Ring Handbook ORD 5700 (2007), p. 2-5: "Up to 204°C (400°F) and higher temperatures with shorter life expectancy"; Kalrez 7075 product page (now Qnity Electronics, formerly DuPont): "Max. Service Temp." 327 °C (620 °F) | "past the 204 its O-ring is rated for" (scene 13) |
| 5 | Film Sense FS-8 is an eight-wavelength ellipsometer at 65° | supported | film-sense.com product page: "FS-8 Ellipsometer 8 wavelengths, 370 – 950 nm spectral range", standard 65° incidence, beam 4 x 9 mm (focus option 0.8 x 1.9 mm) | "a Film Sense FS-8 ellipsometer" (scene 18) |
| 6 | Telemark 244 is a four-pocket electron-beam source | supported, one option of several | telemark.com, Model 244/246: 4 x 4 cc, 4 x 7 cc, 6 x 4 cc or 6 x 7 cc pockets, 6 kW; the BOM's 244-28 is the 4 x 7 cc version | not narrated ("one electron-beam gun") |
| 7 | OSHA's oxygen-deficient limit is 19.5 % | supported | 29 CFR 1910.146(b): "less than 19.5 percent oxygen by volume"; 1910.134(b) the same | "below OSHA's 19.5" (scene 7) |
| 8 | The MiR250 docks to its charger within ±3 mm | supported, with the basis | MiR250 specifications, "Positioning accuracy (in controlled conditions)": "Docking to VL-marker: ± 3 mm ... ± 0.5° yaw"; the MiRCharge 48V operating guide (v1.3) describes the charger's V-shaped front as a VL-marker and the robot driving onto its floor plate. MiR gives no separate figure for the charger itself | "with 5.4 millimeters to spare, and 2.4 at the worst docking error MiR quotes" (scene 10) |

## Checked against the repo's own records

| Scene | Number in the narration | Record |
|---|---|---|
| 2 | 309 bought lines from 34 vendors, $264,416 to $383,481; growth kit 125 lines, $49,804 to $60,376; robot kit $126,300 to $192,672 | `media/parts-kit/out/kit.json` and the kit clip's own summary frames (read by eye) |
| 3 | 54 of 113 vendor-CAD comparisons within every tolerance, was 32 | `media/parts-kit/V4-HANDOFF.md`, `design/integrated/fidelity/` |
| 5 | 39 shop pieces; 7 harnesses, 638 conductors; 49 tools, 13 to buy for $4,187 to $4,967; the 1.74 mm groove against the shop's 3 mm blade | `fab/README.md`, `electronics/`, `tools/bom-tools.csv` |
| 7 | 27.9 m² against 35.0 m²; 1.8 m turn circle, 1.45 m corridor, 1.0 m at the hood; 18.65 % oxygen | `design/lab-layout/V4-HANDOFF.md`, `out/room_calcs.json` |
| 10 | 5.4 mm and 2.4 mm at the pads; 42,395 positions, closest 2.3 mm; 9 of 9 planted faults | `media/parts-kit/V4-HANDOFF.md`, `design/lab-layout/out/cell/` |
| 11 to 13 | 60, 12 and 7.5 K; 765 °C against 778 °C; 7.9 MPa against 4 to 6; 29 and 576 ppm; 298 °C in the figure, 244 to 274 °C in the sweep's four preheated cases | `simulation/coupled-cht/V4-HANDOFF.md`, its figures' JSON, commit 64f055d |
| 15 | 33 of 48 runs from height alone, 48 of 48 with mass; 0.58 MPa inside 0.50 to 0.60 | `media/figures-v3/out/termination_discrimination.json`, `indent_lu2012.json` |
| 16 | 17 vendors; 71 min a batch; 989 a week against 154; $136,724 to $181,374 | `design/substrate/README.md`, `out/throughput.md` |
| 19 to 21 | 7,700; 1,000, 500, 300, 100, 42, 41; 5,700 (5,000 to 6,100); 4,600, 3,700, 1,400; 61 and 72 pockets; $73,559 to $139,277 a year, $13 to $25 a forest; 1,280 h, of which 867 undergraduate (operator 564 + cleanroom-trained operator 303) and 191 researcher | `operations/out/summary.json`, `people.md`, `costs.md`, the forests-per-year cards |
| 22 | 18 potentials; four stop mechanisms and their marks; J1 10 to 160 ns per run | `simulation/mlip/README.md` and `science_case.md` at 7820f96 |
| 24 | $300,115 to $471,223, 428 lines, 40 vendors; robotics 46 %; 6 placeholders, 50 % of the high end; science case $788,740 to $1,178,211, up to $1,444,066 with indirect on parts | `bom/cost.md` (the cards read it when built) |
| 25, 26 | $115k to $601k, benchtop $12k to $77k, custom $17k to $20k; 9, 10 and 2 of 21 questions; 15 weeks; 22.9 person-weeks, 18.5 students' | `proposal/strategy/` |
