# v4 hand-off: substrate supply, the catalyst evaporator and the coupon size

For the v4 narrated video. It answers Sterling's comments on v3 (9ttOTTqbNMw) at 8:55 (buy coupons or build an
evaporator), 10:46 (no lithography: flat films and macro masks) and 10:49 (coupon size and coupons per run), and
it settles v3's question 4 (four carrier formats, IF-01). Clips are **unlisted** on the BYU Vertical Cloud Lab
channel; please add them to the playlist "Autonomous CNT growth instrument: design progression" (the upload
token cannot edit playlists).

## Clips

| Clip | Video ID | Length | What it shows |
|---|---|---|---|
| [`cad/out/clip/evaporator_concept.mp4`](cad/out/clip/evaporator_concept.mp4) | [W8GmTF9kDoo](https://www.youtube.com/watch?v=W8GmTF9kDoo) | 0:43 | RENDER of the agent-proposed evaporator from `cad/model.py`: the robot's 8 deposition carriers go into the load lock, the gate opens, the arm pushes the tray in, each carrier steps over the aperture (Fe chosen per coupon), a wedge across carrier 4, and the return to the load lock |
| [`figs/out/coupon_trade.mp4`](figs/out/coupon_trade.mp4) | [4UJl51RczyE](https://www.youtube.com/watch?v=4UJl51RczyE) | 0:16 | SIMULATED: the two coupon-size figures, 8 s each |

## Stills

| Still | Title on screen | Pair it with |
|---|---|---|
| [`figs/out/coupon_spread.png`](figs/out/coupon_spread.png) | On today's quartz carrier, a 15 mm coupon keeps its catalyst within REQ-301's 10 K; 18 mm does not | v3's question 4 card |
| [`figs/out/coupon_count.png`](figs/out/coupon_count.png) | Smaller coupons give more per wafer but fewer indent sites; 15 mm gives 21 and 9 | the robot's carrier render |
| [`cad/out/clip/still_5.png`](cad/out/clip/still_5.png) | 4. Al2O3, then Fe: the tray steps carrier by carrier; the crystal monitor sets each thickness | the clip |

## Numbers and where each comes from

| Number | Value | Source |
|---|---|---|
| Vendors checked that sell Fe/Al2O3/Si with a chosen Fe thickness | 0 of 17 (all quote custom work) | `research/vendor_survey_raw.md` (a) |
| Cheapest bought route, a 15 mm coupon | $2.80 to $4.00 (self-run e-beam at Utah, scribe and cleave) | `research/vendor_survey_raw.md` (c) |
| Mail-in deposition and dicing, a 15 mm coupon | $9 to $12 | same |
| BYU's catalyst today | 50 to 70 nm sputtered Al2O3, 4 nm thermal Fe (JIM), lithography | `research/literature_raw.md` Q1 |
| Spread across the catalyst, 15 mm coupon, quartz carrier | 7.1 K (REQ-301 allows 10 K) | `coupon/out/trade.json` mesh_check (medium mesh) |
| Spread across the catalyst, 18 mm coupon, quartz carrier | 15.6 K (coarse mesh) | `coupon/out/trade.json` |
| Spread across the catalyst, 20 mm coupon, quartz carrier | 39.6 K | `thermal/out_medium/`, `coupon/trade.py` summarize |
| Spread across the catalyst, 20 mm coupon, polished Mo carrier | 8.7 K (coarse mesh) | `coupon/out/trade.json` |
| Coupons per 100 mm wafer at 15 / 20 mm | 21 / 12 | `coupon/out/trade.json` |
| Indent sites for a 1 mm punch at 15 mm | 9 (REQ-504 asks for 4) | same |
| Batch | 8 carriers (7 coupons and a witness), about 71 min | `out/throughput.md` |
| Coupons a week, evaporator at most / cell's demand | 989 / 154 at most (113 in operations' year) | `out/throughput.md`; `operations/out/summary.json` |
| Fall-off across the 13 mm window | 0.12 % at a 373 mm throw (limit 1 %) | `cad/out/report.md` |
| Running cost a tested forest, with the evaporator / cleanroom coupons | $8.47 to $17.24 / $12.05 to $23.59 | `operations/out/summary.json` (ping H) |
| Evaporator parts | $136,724 to $181,374 (55 option lines, 64 % of the high total estimated) | `bom.csv`, README section 8 |
| MRI request with the science case and the evaporator | $915,109 to $1,340,418 (under $1.4M by $59,582) | `bom/cost.md`, scenario "Science case + catalyst evaporator" |
| Labor saved against cleanroom coupons; payback | $20,942 to $37,184 and 193 person-hours a year; 3.7 to 8.7 years | `out/throughput.md` |
| The CAD checks that failed first | the Telemark 244 (233.7 mm with fittings) in a 10 in. CF tube (about 197 mm bore), so the gun moved to a second cross; tapped gate-valve and reducer flanges, so a spool went between them; the open shutter paddle in the source cross's wall (29 mm3) | README section 5, `worklog.md` |

## Narration, one line per item

- **Clip, opening:** "Nobody sells silicon with a chosen iron thickness. We checked seventeen vendors; all of them
  quote custom work, weeks ahead."
- **Clip, loading:** "So the concept builds the coupons into the loop: the robot sets eight carriers, coupons face
  down, into a load lock."
- **Clip, deposition:** "One e-beam gun lays down alumina, then iron, coupon by coupon; the crystal monitor sets
  each thickness, so the planner picks the catalyst for the next run."
- **Clip, wedge:** "Or it slides a coupon across the aperture's edge and grades the iron from half a nanometer to
  two, with no lithography."
- **Clip, end:** "About seventy minutes for eight; nearly a thousand a week, against at most a hundred fifty-four
  that the growth cell can use."
- **Spread figure:** "On today's quartz carrier, a fifteen-millimeter coupon stays within seven kelvin across its
  catalyst. A twenty-millimeter one spans forty."
- **Count figure:** "Fifteen millimeters still gives twenty-one coupons a wafer and nine indent sites with a
  one-millimeter punch, and the whole forest edge fits in the camera's view."
- **Format:** "So the proposal is one carrier everywhere: the growth carrier with the robot's notches and one
  fifteen-millimeter coupon. Growth, robotics and the indenter each re-run their models."
- **Cost:** "The parts come to about a hundred thirty-seven to a hundred eighty-one thousand dollars. Counting the
  hours a student spends making coupons in the cleanroom, it pays back in four to nine years. The reason to build
  it is the science: the catalyst becomes a variable the loop can choose."
