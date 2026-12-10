# CI Precision MK2-M5 recording microbalance head: ultra-high-fidelity reconstruction (no vendor CAD)

BOM C20 (OPT-2 option, in-situ mass). Method: [`../../RECONSTRUCTION.md`](../../RECONSTRUCTION.md) (Sterling's
brief of 2026-12-10). Run 10 of 10 of the first batch on PR 40.

CI Precision publishes no drawing, no dimensions and no CAD for the head. The live site
(www.ciprecision.com) returned HTTP 502 on 2026-12-10 both from the runner and through the lab Pi (the
tunnel exits through Brigham Young University's network), so the maker's own pages, photos and PDFs were
read from the Internet Archive. Third-party photos, frames and video stay in `/tmp` on the runner and are
cited here by URL and timestamp only. Nothing was read behind a sign-in.

## Sources

Archive links are `https://web.archive.org/web/<timestamp>/<original URL>`; the timestamp is the capture
used.

| Id | Source | What it gives | Confidence |
|---|---|---|---|
| S1 | Maker's MK2-M5 Head page, capture 20170605143216 of `http://www.ciprecision.com:80/br/view-recording-microbalance-product/mk2-m5-head/` | "a microbalance movement mounted on a rigid aluminium block which incorporates two hang-down ports and a vacuum port"; "covered by a vacuum-tight cylindrical aluminium enclosure (also available in stainless steel)"; double-sided movement, two rigid lattice arms, optical position detector, force coil; "suitable fixing points for mounting"; 5 g capacity, 1 g dynamic range; to 10^-6 torr | high (text) |
| S2 | Maker's accessory pages, 2017 captures: head cover O-ring (20170606051741), flange O-ring (20170606052011), S35 joint O-ring (20170606051811), S35 joint clips (20170609102426), counterbalance flask 110 mm (20170608042148), standard universal attachment (20170608051126), connection cables (20170608050632), MK2 head on bracket (20170605130604), all under `.../br/view-recording-microbalance-product/` | The cover is O-ring sealed to the base plate; the three ports are separate flange fittings O-ring sealed to the base plate (two hang-down, one vacuum); the hang-down fittings are **S35 spherical joints** (ISO 641 S 35: 35 mm sphere) with an O-ring, held to the glassware by S35 clips; counterbalance flask 110 mm long, sample flask 300 mm; two cables from the head to the DISBAL (balance, and the head's temperature control) | high (text) |
| S3 | DISBAL control unit, technical specification tab, capture 20120920054329 of `http://www.ciprecision.com:80/en/view-recording-microbalance-product/disbal-control-unit/technical-specification/` | DISBAL **260 W x 285 D x 100 H mm**: the scale reference for S4 | high |
| S4 | Stellenbosch University case study PDF, capture 20240526132256 of `https://www.ciprecision.com/wp-content/uploads/2018/05/Stellenbosch-Univ-S-Africa-Case-Study.pdf`, p. 1 and p. 3 (660 x 405 px photo) | p. 1: "MK2-M5 weigh head with PTFE coating and fixed temperature control, DISBAL control unit". p. 3: the covered head **and the DISBAL on one table**, front-left view from above: the reference view for the envelope, with the DISBAL as a calibrated box | reference view |
| S5 | RM kit photo, capture 20191211113157 of `https://www.ciprecision.com/wp-content/uploads/2018/04/RM-kit-pic-1-1024x614.jpg` (right half, about 480 x 614 px) | Covered head from the front left and above, **with the underside visible**: base plate, four corner clamp blocks, cover and its base ring, two circular connectors on the left edge, two S35 ball fittings with O-rings, the central vacuum port | reference view |
| S6 | Maker's product image, capture 20240420035143 of `https://www.ciprecision.com/wp-content/uploads/2023/05/products-microbalances-v2.png` (432 x 320 px) | Head **with the cover off**: movement block on the base plate, two vertical posts, clamp blocks, connectors, ports below | reference view |
| S7 | Maker's product image, capture 20230610041657 of `https://www.ciprecision.com/wp-content/uploads/2018/05/MK2-M5-microbalance.jpg` (519 x 417 px) | Movement seen face-on (cover off): torque motor, lattice arms with end hooks, hang-down wires, clamp blocks on the base plate | reference view |
| S8 | Maker's photo of a head at the University of Aberdeen, capture 20230610041453 of `https://www.ciprecision.com/wp-content/uploads/2018/05/Univ-of-Aberdeen-MB.jpg` (589 x 441 px) | Covered head on a stainless bracket seen from above: base plate screws, clamp blocks, cover | reference view |
| S9 | Maker's photos of the movement held in a hand: `https://www.ciprecision.com/wp-content/uploads/2017/10/RT.CI-6073-1-1024x683.jpg` (capture 20190928213648) and `http://www.ciprecision.com/public/backend/uploads/carousel/36/file1/microbalance-movement.jpg` (capture 20151003004400) | Movement block, beam and cable to a circular connector | reference view (no scale) |
| S10 | Maker's glassware photo, capture 20230610041351 of `https://www.ciprecision.com/wp-content/uploads/2018/04/standard_kit_3.jpg` | Universal attachment main body with its S35 sockets, centre tube, flasks, silica rods | context |
| V1 | YouTube `-bojdB_QKbo`, CI PRECISION TV, "Professor Antonio Monzon interviewed by CI Precision" (2016-04-25; 1440 x 1080 file with a 16:9 picture, 1440 x 810 active, letterboxed), **2:42.8 to 2:50.2** | Hand-held views of a CI head on a wall bracket at the University of Zaragoza (a carbon-growth thermobalance) with the counterbalance flask and the universal attachment hung below: several views of one head for structure from motion | reference views |
| V2 | YouTube `zsW3yq2bphw`, CI PRECISION TV (Spanish version, 640 x 480) | Same lab; head only in the far background | not used |
| P1 | Mangel, A. (2003), Applications of CI microbalances, *J. Therm. Anal. Calorim.* 71, 107-111, [doi:10.1023/A:1022214200511](https://doi.org/10.1023/A:1022214200511) (read through BYU's library access) | No drawing of the head; capacity "approximately 5 g" (an older generation) | context |

Not found: any dimensioned drawing or published envelope of the head. The 2018 brochure
(`/wp-content/uploads/2018/04/RM-Brochure-v1.3.pdf`, linked from the 2019 pages) was never archived and the
live site is down. The maker's other YouTube videos (31 on the channel) are about weight sorters.
