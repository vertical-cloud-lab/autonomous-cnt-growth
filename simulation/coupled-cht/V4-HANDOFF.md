# V4 hand-off: coupled heat, flow, chemistry and stress model (ping J)

For the v4 re-cut. Everything here is SIMULATED; tag it so on screen. Stills are 1920 × 1080 and passed ping C's
style checks (`media/figures-v3/style.py`): 64 px titles, text at least 48 px, nothing within 40 px of the edge.
Each figure's JSON next to it lists its sources and every number it shows.

Where it fits in v3's story: the "one growth run, up close" chapter (heat-up and gas on), and the answer to
Sterling's comment about uneven heating under the button heater. A suggested order for that beat: the heat-up clip,
then `coupon_sizes` (why the coupon is uneven and what size fixes it), `chem_preheat` (what the preheater does), and
`doe_effects` (what the gas settings do), ending on `inlet_seals` (RISK-312) as an open item.

## Clips

| Clip | Video | Length | What it shows |
|---|---|---|---|
| [`out/clips/heatup_h2ar60/`](out/clips/heatup_h2ar60/clip.json) ([contact sheet](out/clips/heatup_h2ar60/contact_sheet.jpg)) | [OHe7TkZMkos](https://youtu.be/OHe7TkZMkos) (unlisted) | 0:24 | Close-up section through the heater button, quartz carrier and coupon during the 15 min heat-up, gas and solids coupled both ways; the coupon's and the glass's temperatures draw themselves beside it. 37.5 × real time. |

Narration: "Here the gas and the metal are solved together, swapping heat every 20 seconds. In 15 minutes the coupon
reaches 765 °C, 13 degrees cooler than the model that had to guess how much the gas cools it."

The upload token can't edit playlists: please add it to "Autonomous CNT growth instrument: design progression".

## Stills

| Still | Title (its one message) | Narration |
|---|---|---|
| [`out/figures/coupon_byua_950_coarse_bare.png`](out/figures/coupon_byua_950_coarse_bare.png) | The coupon's middle 8 mm stays within 5 K; its corners run 60 K below the center | "The heater is smaller than the coupon's diagonal, so the corners hang over its edge and run 60 degrees cold." |
| [`out/figures/section_byua_950_coarse_bare.png`](out/figures/section_byua_950_coarse_bare.png) | Gas reaches the stage under 100 °C and heats near the coupon: 600 °C at 5 mm above it | "With the preheater off, the gas reaches the stage cold and only heats in the last few millimeters." |
| [`out/figures/uniform_zone_variants.png`](out/figures/uniform_zone_variants.png) | A 10 mm coupon stays within 7.5 K; a 20 mm coupon spans 60 K on the same heater | "Make the coupon 10 millimeters and it sits inside the heater's hot zone: 7.5 degrees from its center to its corners, against 60 for a 20 millimeter coupon." |
| [`out/figures/heatup_heatup_h2ar60.png`](out/figures/heatup_heatup_h2ar60.png) | Coupled both ways, the glass's hot-to-cold difference is 41 K at 15 min; run 1 had 49 K | "Solving the gas properly cools the viewport glass's center a little." |
| [`out/figures/viewport_stress.png`](out/figures/viewport_stress.png) | Coupled both ways, the glass reaches 7.9 MPa at 15 min, above the 4 to 6 MPa allowable | "Even so, the window's glass is pulled at 7.9 megapascals at its rim, above the 4 to 6 that glass takes for years, so run 1's fix, a sapphire window in the same mount, still applies." |
| [`out/figures/coupon_sizes.png`](out/figures/coupon_sizes.png) | A 20 mm coupon spans 60 K on this heater; 15 mm, 12 K; 10 mm, 7.5 K | "Shrink the coupon and the spread falls fast: 60 degrees across 20 millimeters, 12 across 15, and 7.5 across 10." |
| [`out/figures/chem_preheat.png`](out/figures/chem_preheat.png) | Preheating the gas to 750 °C raises acetylene at the catalyst from 29 to 576 ppm | "The preheater's job is chemistry, not heat: it raises the acetylene reaching the catalyst from 29 to 576 parts per million, and leaves the coupon's temperature where it was." |
| [`out/figures/inlet_seals.png`](out/figures/inlet_seals.png) | The inlet coupling reaches 298 °C with 750 °C gas; its FKM O-ring is rated to 204 °C | "Here the preheated gas enters the cell. The steel coupling that grips the quartz tube settles near 300 degrees, well past the 204 its O-ring is rated for." |
| [`out/figures/doe_effects.png`](out/figures/doe_effects.png) | Set point widens the spread (+16 K), argon the ±5 K square (+3.5 mm); preheating adds acetylene (+219 ppm) | "Across eight runs that change seven settings at once, the set point decides how uneven the coupon is, argon in place of hydrogen evens it out, and the preheater decides the chemistry." |

## Numbers for narration

| Number | Value | Compared with | Source |
|---|---|---|---|
| Coupon center, BYU recipe A, 950 °C set point | 779 °C | the heater layer's 950 °C | [`out/cht/byua_950_coarse_bare.json`](out/cht/byua_950_coarse_bare.json) |
| Spread across the 20 mm coupon | 60 K | a few kelvin in published cold-wall stages; ±2 to ±8 K in heater specs | same; [`literature/cold-wall-uniformity.md`](literature/cold-wall-uniformity.md) |
| Largest square within ±5 K | 8 mm | the 20 mm coupon | [`out/uniform_zone_summary.csv`](out/uniform_zone_summary.csv) |
| Spread with a SiC carrier | 41 K | 60 K on quartz | [`out/cht/byua_950_sic.json`](out/cht/byua_950_sic.json) |
| Spread across a 10 mm coupon | 7.5 K | 60 K across a 20 mm coupon on the same heater | [`out/cht/byua_950_sub10.json`](out/cht/byua_950_sub10.json) |
| Coupon at 15 min, coupled both ways | 765 °C | 778 °C in run 1 (CalculiX alone) | [`out/coupled/heatup_h2ar60.json`](out/coupled/heatup_h2ar60.json) |
| Heater power at 15 min | 138 W | 126 W in run 1 | same |
| Coupling iterations per 20 s window | 2.2 on average, at most 4 | the 6 allowed | same (`spec`), solver log |
| Glass peak tension at 15 min | 7.9 MPa | the 4 to 6 MPa long-term allowable; run 1's 9.3 MPa peak | [`out/stress/heatup_h2ar60_t900s.json`](out/stress/heatup_h2ar60_t900s.json) |
| Glass peak from the OpenFOAM model alone | 4.6 MPa | 7.9 MPa coupled | [`out/stress/h2ar60_950_coarse_oneway.json`](out/stress/h2ar60_950_coarse_oneway.json) |
| Gas above 700 °C in the cell, preheater off | 1.9 mL of 2.24 L | | [`out/chem/byua_950_coarse_bare.json`](out/chem/byua_950_coarse_bare.json) |
| Seals at 15 min | PEEK 48 °C, O-rings 24 °C | limits 143 and 204 °C | [`out/coupled/heatup_h2ar60.json`](out/coupled/heatup_h2ar60.json) |
| Spread across a 15 mm coupon (the substrate run's format, DEC-201) | 12.1 K | 60 K for 20 mm, 7.5 K for 10 mm | [`out/cht/byua_950_sub15.json`](out/cht/byua_950_sub15.json) |
| DEC-201's 13 mm catalyst square on that coupon | 10.5 K hottest to coldest | REQ-301's ±5 °C (10 K); DEC-201 cited 7.1 K from the still-gas model | [`out/cht/byua_950_sub15_zone.csv`](out/cht/byua_950_sub15_zone.csv) |
| A 10 mm catalyst square on the same coupon | 8.6 K | the same 10 K | same |
| Acetylene at the catalyst, preheater off and on | 29 and 576 ppm | with the preheater on, the methane beside it (2,876 ppm) falls inside the 1,140 to 16,900 ppm Plata measured in growth runs (ping C's methane figure) | [`out/chem/byua_950_coarse_bare.json`](out/chem/byua_950_coarse_bare.json), [`out/chem/byua_950_pre_it2.json`](out/chem/byua_950_pre_it2.json) |
| Heat the gas-phase reactions release, preheater on | 0.02 W | the heater's 130 W | [`out/chem/byua_950_pre_loop.json`](out/chem/byua_950_pre_loop.json) |
| Coupon spread, preheater on against off | 60.9 and 59.7 K | | [`out/cht/byua_950_pre.json`](out/cht/byua_950_pre.json) |
| Main effect of the set point (850 to 950 °C) on the 20 mm coupon's spread | +16.4 K | argon for half the hydrogen, −9.1 K; preheater, −1.7 K (within the solver's drift of up to 3.5 K) | [`out/doe/effects.json`](out/doe/effects.json) |
| Main effect of the preheater on acetylene at the catalyst | +219 ppm | the eight runs' mean | same |
| Inlet coupling (QF40XVC100) with the preheater on, settled | 299 °C (an upper bound: hot zone ending at the coupling) | 204 °C continuous for its FKM O-ring; 327 °C for Kalrez 7075 FFKM; 31 °C with the preheater off | [`out/cht/byua_950_pre.json`](out/cht/byua_950_pre.json), RISK-312 |
| KF40 centering ring at the inlet, preheater on, settled | 240 °C | the same 204 °C | same; [`out/seals/byua_950_pre_settling.json`](out/seals/byua_950_pre_settling.json) |
| Coupon center on three meshes (136k, 313k, 731k cells) | 769.8, 778.6, 779.8 °C; extrapolated 780.0 °C | grid convergence index 2.0 K | [`out/mesh_study.csv`](out/mesh_study.csv) |
| ORC sweep | 93 cases (the 92 steady cases plus the coupled heat-up to 30 min), about 200 core-hours (about 400 allocated) | | [`orc/README.md`](orc/README.md) |

Narration for the open item: "With the preheater on, the coupling that holds the quartz tube could reach 300
degrees, well above the 204 its O-ring is rated for. The fix proposed is a water-cooled adapter between the
preheater and the cell, and a thermocouple there in the first heater test."
