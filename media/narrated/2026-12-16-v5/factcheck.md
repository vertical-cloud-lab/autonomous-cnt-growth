# Fact check: narrated status v5

What v5 says that v4 did not, checked against its source before it went into the narration or onto a card. v4's
own claims and their checks are in [`../2026-12-13-v4/factcheck.md`](../2026-12-13-v4/factcheck.md); v5 repeats
those lines unchanged unless this table says otherwise.

## Numbers from the hand-offs (recounted from the committed records)

| Line (beat) | Claim | Source, at the commit v5 reads | Check |
|---|---|---|---|
| `supports_roll` | the gate valve's twist on the cross is 3.5 times what friction on the round cradles holds | `design/growth/analysis/out/supports.md` at 9891533: step 11, 13.5 N m against 3.8 N m (mu 0.3) | 13.5 / 3.8 = 3.55 |
| `rc_furnace` | the centered quartz tube sees about a third of the stress it's allowed | same file: 2.09 MPa against the 6.8 MPa design stress (Momentive's 48 MPa design tensile strength over a factor of 7.1) | 2.09 / 6.8 = 0.31 |
| `rc_holddown` | the pumped exhaust bellows could lift the inlet stand off its groove | same file: the bellows pulls 77 N; without the hold-down a V face unloads at 9 N, with it at 174 N | as stated |
| `rc_coil`, `cooling_load` | 400 W chiller; 235 W design load at 950 °C; a hand upper bound of 628 W | `design/growth/analysis/out/cooling.md` at 9891533 (Laird NRC400: 400 W at a 20 °C set point and 20 °C ambient) | 400 / 235 = 1.70 |
| `site` | the plan assumes a 6.0 × 4.65 m room; the chiller's gap is 10 cm too narrow; 48 items per room | `design/lab-layout/site-requirements.md` and `design/v4-mechanical-fixes/out/site_plan.png`, `site_checklist.png` at 9891533 | gap 816 mm against 913 mm: 97 mm short |
| `preheater` | acetylene at the catalyst 29 ppm with the preheater off, 576 ppm at 750 °C; the coupon at 779 °C either way | child 3's `preheater.mp4` (last frame), read from ping J's committed results (`simulation/coupled-cht/`) | as stated |
| `c_overview` | option C adds 12 to 43 thousand dollars of parts, mostly quote placeholders; about twice the bench length | `design/growth/options/bom-delta.md` at 232e6a8: net +$11,875 to +$43,272; of the added $36,112 to $62,892, $18,300 to $44,400 are quote placeholders. `design/growth/options/README.md`: 3.13 × 1.40 m against 1.47 × 0.64 m | 3.13 / 1.47 = 2.1 |
| `b_reveal` | the second heater sits 8 mm above the coupon | DEC-340 at 232e6a8; `b_reveal.mp4` labels | as stated |
| `hf_coupons` | 15 mm coupon: within 2 °C in the tube (1.9 K), 34 heated from both sides (33.6 K), 12 today (12.1 K) | `simulation/coupled-cht/options/out/options_summary.csv` at 232e6a8 (coarse mesh; C's medium mesh agrees within 0.1 K; B has no mesh check yet) | as stated |
| `hf_window` | the tube's window stays inside quartz's limit (2.9 MPa against 7); a second heater would nearly double the viewport's stress, to about 15 MPa | same, and `heatflow_results.mp4` (B: 14.8 MPa, scaled from A's two-way result, not computed; A: 7.9) | 14.8 / 7.9 = 1.87 |
| `hf_gas` | the tube keeps the gas hot about four seconds; above 750 °C it over-cracks the ethylene | same: 4.2 s in the 2 in. preheat tube at 1,200 sccm against 0.88 s today; RISK-349 (850 and 950 °C leave 23 % and 5 % of the 58 % ethylene fed, with 3.6 % and 11 % benzene) | as stated |
| `cycle_time` | a run in the tube takes 32 to 53 minutes, against REQ-310's 45 | `design/growth/options/cycle-time.md` at 232e6a8 (agent estimate, not measured) | as stated |
| `cost_parts`, `cost_request` | parts $304k to $475k; recommended request about $790k to $1.18M; up to $1.45M with indirect costs on the parts | `bom/cost.md` at 9891533 (today's cell with child 2's chiller and support lines; child 1's option lines are qty 0): $303,549 to $475,050; science case $792,174 to $1,182,038, up to $1,449,863 | rounded |
| `poc_tests`, `poc_rule` | what the extended POC-301 and POC-IS-01's stage T measure, and the decision rule | `design/growth/poc/POC-301-decoupled-growth/README.md` ("Extension for DEC-340") and `design/in-situ/poc/POC-IS-01-side-view-height/README.md` ("Stage T") at 232e6a8 | as stated |

## Outside claims (the cold- versus hot-wall study, read again for v5)

The study ([`research/edison/2026-12-15-cold-vs-hot-wall/README.md`](../../../research/edison/2026-12-15-cold-vs-hot-wall/README.md))
tags each claim verified-full-text or abstract-only. For v5 a helper checked each claim the video makes against
the paper or the maker's page again (2026-12-16; open or archived author copies for paywalled papers, no
sign-ins). Three lines changed as a result.

| Line (beat) | Claim | Source | Check |
|---|---|---|---|
| `cw_evidence` | the closest published copy of the cell (cold-wall chamber, a 1 in. tube furnace as preheater, Fe on Al₂O₃) grew sparse, unaligned forests heated from below only, at every preheat and heater setting tried; a top heater fixed it, but needed the heater 75 °C hotter and 65 % more ethylene, and grew 0.9 mm in 30 min against 1 to 3 mm in their tube furnace | Guzmán de Villoria et al., Nanotechnology 20, 405611 (2009), doi:10.1088/0957-4484/20/40/405611 (authors' archived PDF) | verified: "sparse and unaligned CNT forests regardless of various pre-heater and heater temperature combinations attempted"; "approximately 75 °C higher"; 200/400 against 121/400 sccm C₂H₄/H₂; "∼1 and 3 mm … within 30 min in the tube furnace while these conditions typically give 0.9 mm". **Changed:** the gas held helium too (the card now says He, H₂ and C₂H₄), and the authors say their tube recipe was "optimized over several years", which the card and the line now say |
| `cw_preheat` | the cold-wall reactors that grew millimeter forests preheated the gas at 775 to 1,120 °C, or fed acetylene | Meshot et al., ACS Nano 3, 2477 (2009), doi:10.1021/nn900446a: preheat 900 to 1,120 °C, "nearly 4 mm at … Ts/Tp = 825/1020 °C", a 4 mm i.d. preheat pipe, residence under 0.1 s, walls under 70 °C ("decoupled" is their word); de Villoria 2009: 775 to 820 °C (the study, section 2) | verified |
| `c_loading` | Robofurnace's forest heights scattered half as much as the same group's manual runs | Oliver et al., Rev. Sci. Instrum. 84, 115105 (2013), doi:10.1063/1.4826275 (PMC3838427): height and density CV 15 % and 23 %, "compared to 31% and 63% for a manual process"; a load lock, a 10-sample magazine, an axial camera at up to 2 Hz | verified. **Changed:** the 15 % is from 26 Robofurnace runs and the 31 % from a separate 70-run manual study by the same group (doi:10.1021/nn400507y), so the line says "the same group's manual runs" rather than "halved" |
| `c_loading` | loading with a magnetic transfer arm cut another group's run-to-run spread in height by three quarters | Li et al., J. Phys. Chem. C (2016), doi:10.1021/acs.jpcc.6b02878 (accepted manuscript, MIT DSpace 1721.1/119379): height 1.02 against 0.85 mm (+21 %), standard deviation 0.04 against 0.17 mm (76 % less), in a "hot-walled CVD system" | **corrected:** both results came from the transfer arm alone, all in humid runs, so v5 no longer credits moisture control; "spread" is the paper's standard deviation |
| `c_loading` | BYU's own tube-furnace process scatters from run to run | BYU senior thesis 1769 (2025), physics.byu.edu/docs/thesis/1769: "inconsistent, giving different growth lengths for each student and even for different samples for the same student" | verified-full-text in the study |
| `kit_robot` | the MiR250 base and UR12e arm arrive assembled, on a pallet inside stacked pallet collars | child 3's [`packaging.md`](../v5-handoff/packaging.md): Enabled Robotics' unboxing video of the ER-FLEX ([iJVw1z8hCdw](https://www.youtube.com/watch?v=iJVw1z8hCdw)) and MiR's MiR250 user guide ("Remove the pallet collars and the protective foam blocks") | the helper found no maker page saying so in text, so the line credits the unboxing video. MiR lists Enabled Robotics' "MC250" for the MiR250; Enabled Robotics calls the whole robot ER-FLEX; UR renamed the UR10e the UR12e |
| `feedback` | YouTube turns a time typed in a comment into a link to that moment | a third-party guide (vidIQ); YouTube Help documents only the share link's start time | as in v3 and v4 |

Checked and not changed, for the records' owners (not in the narration): the Laird NRC400's maker is now Tark
Thermal Solutions, and its 400 W is with Boost Mode on at 20 °C ambient and a 20 °C set point (348 W without
boost, 266 W at 30 °C ambient); the Gems FS-380 is a piston flow switch with fixed set points from 0.15 to
2.00 GPM; Momentive recommends 6.8 MPa (1,000 psi) as a practical design stress for fused quartz and lists
48 MPa as its design tensile strength, without calling the ratio a safety factor; the MTI OTF-1200X-S is rated
1,200 °C for under an hour and 1,100 °C continuous; HeatWave's 1 in. button heaters state no hydrogen rating
("reactive gas compatible"); OpenFOAM v2412 ships chtMultiRegionSimpleFoam, and CRECK is the Politecnico di
Milano group whose mechanisms the chemistry uses.
