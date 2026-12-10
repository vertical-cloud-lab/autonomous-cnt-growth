# Reconstruction 16 sources: MiR250, MiR Charge 48V, ER-FLEX 250 (MC250 top module)

Collected 2026-12-10 for the ultra-high-fidelity reconstruction (`cad/library/RECONSTRUCTION.md`). Third-party
images, frames and video stay in the runner's `/tmp` and are cited here by URL, page or timestamp; nothing
from them is committed. Confidence: how much a dimension read from the source can be trusted.

## Documents

| id | source | what it gives | confidence |
|---|---|---|---|
| ug21 | [MiR250 User Guide 2.1, 09/2023](https://supportportal.mobile-industrial-robots.com/support-files/manuals/HTML/en/mir250_user_guide_2.1/Content/_Resources/pdf/MiR250%20User%20Guide%202.1_en.pdf) (public PDF, no sign-in) | p. 14 to 15 specs (battery 495 x 210 x 75 mm, 14 kg); p. 19 Fig. 2.6 external parts (4 corner bumpers, 8 signal lights, 2 front 3D cameras, 4 casters with foot guards, 2 nanoScan3 in opposite corners, status light on all sides, 8 proximity sensors, control panel, top compartments, 2 antennas); p. 142 Fig. 15.1 top-module holes 4 x M8, 470 x 290 mm, 18 Nm, screw 23 to 33 mm below the top-cover top; pp. 170 to 175 Figs. 19.1, 19.3, 19.5 to-scale side, front and top views on a 100 mm grid, with MiR's payload center-of-mass envelopes at 1.2 m/s | high (text), medium (raster drawings, 2.8 mm per pixel) |
| erspec | ER-FLEX specification sheet, [Wayback copy of 2025-10-15](http://web.archive.org/web/20251015155725/https://www.enabled-robotics.com/_files/ugd/cbc0bc_6034fc5be6dc431a9b1f52ee2f4aa48e.pdf) (the live URL returns 403 to the runner and through BYU) | footprint 80 x 58 cm, load space 51.6 x 56 cm, weight 209 to 229 kg, transport payload up to 165 kg, battery 34.2 Ah / 1.63 kWh; a 1680 x 2240 product render with an alpha mask and dimension arrows 516, 560, 836, 357, 580, 800 mm | high (numbers), high (render geometry) |
| erbro | [ER-FLEX brochure 2024](https://a.storyblok.com/f/230581/x/d0ca6fe97f/er-flex-brochure-2024_digital.pdf) | five product renders with alpha masks (pp. 1 to 4): tower end with touch screen, deck, light band, e-stop | high (geometry), views only |
| mir-mc250 | [MiR MC250 page](https://mobile-industrial-robots.com/products/mir-go/enabled-robotics-MC250) renders [`ef-250-ur16e-front-right-split.png`](https://a.storyblok.com/f/230581/1680x2240/999a51ce01/ef-250-ur16e-front-right-split.png) (exploded: MiR250, ER-FLEX module, UR16e) and [`mc250_front.png`](https://a.storyblok.com/f/230581/1344x838/c2b286bb47/mc250_front.png) | tower at the MiR250's rear (the front nose and 3D cameras are under the deck end); module is one tower-and-deck unit; deck hole grid | high |
| og13 | [MiRCharge 48V Operating guide v1.3, 11/2019](https://download.astor.com.pl/dokumentacja/Mobile%20Industrial%20Robots/Opcje/MiR%20Charge/Podr%C4%99czniki/mircharge-48v-operating-guide-13-en.pdf) (distributor copy) | p. 12 Fig. 3.1 rear: 4 x M8 wall holes at the corners, brackets, vents, power inlet; p. 15 Fig. 3.2 top view of the docking zone (1000, 1500, 3000, 3500 mm); p. 18 Fig. 4.1: VL-marker = V recess plus the front plate to its right; charging plate with 4 contacts (+, CAN high, CAN low, -) | high (text), medium (figures) |
| idec | [IDEC MiR Charge page](https://en.idec-fs.com/mir/products/charge/) and its [dimensioned image](https://idec-fs.com/mir-assets/image/products/img_products-9_MiRCharge-detail.png) | 237 (487 with the charging plate) x 622 x 287 mm (the image says 286) | high |
| mir-charge | MiR Charge 48V page renders [`charger-48v.png`](https://a.storyblok.com/f/230581/4096x4096/175e1da639/charger-48v.png) and [`charging.png`](https://a.storyblok.com/f/230581/1675x808/b53dda15fe/charging.png) (MiR250 docked, side view) | V recess, logo plate, plate with two long and two short contacts, ramp chamfers, side vents, brackets; the docked robot's position | high (geometry) |
| sick-ns3 | [SICK nanoScan3 data sheet NANS3-AAAZ30AN1](https://www.sick.com/media/pdf/9/79/979/dataSheet_NANS3-AAAZ30AN1_1100333_en.pdf) | 106.6 x 80 x 117.5 mm (W x H x D with system plug), optics cover diameter 86 | high |
| dfki | [DFKI mir_robot at 0f32785](https://github.com/DFKI-NI/mir_robot/tree/0f32785392019e19dc8919e573f63ab3c85b5c0c/mir_description) (BSD-3-Clause), cached in `cad/vendor-cache/` for checks | MiR250 body mesh, wheel and caster positions | medium |

## Video (YouTube, fetched through the lab Pi; kept in `/tmp`)

| id | video | what it gives |
|---|---|---|
| yt-mir250 | [MiR, "MiR250"](https://www.youtube.com/watch?v=grGWLKxZH9o) (CAD renders, 1080p) | orbit shots of the bare robot, exploded views, 80 cm door graphic |
| yt-erflex-unbox | [Enabled Robotics, "Unboxing the ER-FLEX Mobile Cobot in Under an Hour"](https://www.youtube.com/watch?v=iJVw1z8hCdw) | real ER-FLEX on its pallet and driving (tower end, deck) |
| yt-mir250-unbox | [Pete Archer, "00 MiR 250 Unboxing"](https://www.youtube.com/watch?v=YvwIVeG8TgM) | real MiR250, handheld views |
| yt-mc250 | [DAS, "Mobile Cobot MC250"](https://www.youtube.com/watch?v=zzPiGlGcVpg) | MC250 in use (portrait, 480p) |
| yt-unbox-ai | [Automation, Inc., "Unboxing a MiR250"](https://www.youtube.com/watch?v=jCEVxatnM_s) | static wide-angle camera; low value |
| yt-achema | [Enabled Robotics, ACHEMA 2022](https://www.youtube.com/watch?v=l9rIZwjuWFA) | older white ER-FLEX (not the current module) |

## Views used in the fits (ids in `results_erflex_renders.json` and `validation.json`)

| id | image | size (px) |
|---|---|---|
| erspec | ER-FLEX spec sheet render; the page's dimension arrows registered to it (SIFT, 0.45 px) and back-projected (`erspec_arrows.py`) | 1680 x 2240 |
| br001 | ER-FLEX brochure p. 1 (pdfimages image 1) | 1299 x 1613 |
| br004 | ER-FLEX brochure p. 2 (pdfimages image 4) | 1500 x 2195 |
| br019 | ER-FLEX brochure p. 4 (pdfimages image 19) | 1023 x 1292 |
| ef250 | MiR's exploded MC250 render (`ef-250-ur16e-front-right-split.png`) | 1680 x 2240 |
| charging | MiR's docked MiR250 render (`charging.png`) | 1675 x 808 |
| chg product | MiR Charge 48V product render (`charger-48v.png`, served at 2000 x 1287 with no alpha), calibrated from vanishing points; silhouette (SAM 2.1) fitted with the width held at 622 (`charger_render/sil_fit.py`) | 2000 x 1287 |
| og Fig. 3.1, 4.1 | MiRCharge 48V operating guide v1.3, rear view (p. 12) and front view (p. 18): proportions and the bracket arrangement; Fig. 4.1 measured at the 622 width (520 x 384 px image, 1.517 mm/px on the front face) | page renders |
| ug side, ug front | MiR250 User Guide 2.1 Fig. 19.1 (p. 170) and Fig. 19.3 (p. 172), orthographic; Fig. 19.5 (p. 174) for the top view | 2.76 to 2.78 mm per pixel |
| real g33 | yt-erflex-unbox at 0:33 | 1920 x 1080 |

Other real footage that was read but not fitted: yt-erflex-unbox 0:20 to 0:24 (teach pendant docked on the tower's
rear face) and 0:29 to 0:35 (the deck comes down the ramp first, the tower follows); yt-mir250 at about 1:45 ("3D
cameras and proximity sensors located in the corners of the robot").

## Tools (CPU, on the runner)

- **Segmentation:** SAM 2.1 hiera-small through transformers 5.27 (`Sam2Model`), with a box and point prompts.
  The real frame's mask scored 0.921; the charger's product render 0.965 (box plus five points on the unit and two
  on its shadow; the copper strips, which SAM leaves out, added by color).
- **Intrinsics:** VGGT-1B on eight frames of yt-erflex-unbox (0:30 to 0:35) at 518 px wide, scaled to
  1920 px: fx 1491 to 1526, median 1503 ([`vggt_intrinsics.py`](vggt_intrinsics.py)).
- **Fitting and rendering:** OpenCV for the rasterized silhouettes and contours; SciPy Nelder-Mead.
- **Vanishing points:** OpenCV's line segment detector (LSD) on the charger's product render. Segments were grouped
  by the unit's three axes. The focal length and principal point come from the three vanishing points, and the
  camera center from known corners, by least squares (`charger_render/`).
- **Installed but not run:** pycolmap 4.2 and COLMAP. The only real footage shows the robot driving (and its arm
  moving), and any structure-from-motion result would be scale-free. MiR's to-scale drawings and the calibrated
  renders pin the dimensions more tightly.
- **Not installed:** LightGlue, MASt3R and Depth Anything V2.
