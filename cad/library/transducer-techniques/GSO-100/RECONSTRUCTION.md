# GSO-100 and GSO-1K: reconstruction record

Transducer Techniques publishes no CAD for the GSO series. This folder rebuilds the body from the
maker's drawing, specifications and FAQ, product photos of nine different units (GSO-10 to GSO-250, one
body for all capacities; twelve calibrated views of six of them), seller caliper readings and one short video, following
[`../../RECONSTRUCTION.md`](../../RECONSTRUCTION.md). Third-party images and video are cited by URL
and never committed.

## Sources (stage 1, 2026-12-10)

| Id | Source | What it gives | Confidence |
|---|---|---|---|
| D1 | Maker's drawing, [gso-series-load-cell-specifications.png](https://www.transducertechniques.com/images/gso-series-load-cell-specifications.png) on the [GSO page](https://www.transducertechniques.com/gso-load-cell.aspx) (sha256 a2511def...) | L 1.350, W 0.900, H 0.630 in.; bolt-down 0.175 in. from the cable end; load point 1.050 in. further; ".080 TYP" on the end view; cable at the bolt-down end | high (published) |
| D2 | Older copy of the same drawing on a Korean distributor's page ([caskorea item 1615962469](https://www.caskorea.co.kr/shop/item.php?it_id=1615962469&ca_id=50), image sha256 fad3a57c...) | the same views, but H 0.625 in. | high that the drawing changed or was rounded |
| S1 | Maker's specifications on the GSO page | weight 1 oz all ranges; deflection 0.004 in. at rated output; ringing 610 Hz (GSO-100), 2000 Hz (GSO-1K); 6-32 tapped through; anodized aluminum | high |
| P1 | Maker's product photo [gso-series-gram-load-cell.png](https://www.transducertechniques.com/images/gso-series-gram-load-cell.png) (378 x 205 px) and press photos [Gs0-pr.jpg](https://www.transducertechniques.com/images/Gs0-pr.jpg), [Dpm-3-GS0-ALS-06-pr.jpg](https://www.transducertechniques.com/images/Dpm-3-GS0-ALS-06-pr.jpg) | load-end window with lock-up pins, U-notch with the load stem, labels on both long faces | high (views), low resolution |
| P2 | GSO-30 S/N 116890 ([Seabird Industrial listing](https://seabirdindustrial.com/product/transducer-techniques-gso-30-precision-gram-load-cell-30-grams/), two 1600 x 1200 photos) | load end, both long faces, top; the frame and the free inner block, the bottom-plate joint | high |
| P3 | GSO-25 "unit B" ([eBay 174250270425](https://www.ebay.com/itm/174250270425), 1034 x 1034 photos) | near-orthographic top and bottom faces, load end and cable end, cable exit | high |
| P4 | GSO-25 "unit A" ([eBay 184256882638](https://www.ebay.com/itm/184256882638)) | top face, side elevation | high |
| P5 | GSO-250 S/N 119746 ([eBay 322110672396](https://www.ebay.com/itm/322110672396)) | straight-down top face (ball plugs instead of set screws on this older unit) | high |
| P6 | GSO-10 S/N 243101-HTI ([eBay 164314357671](https://www.ebay.com/itm/164314357671)) | both long faces with the load stem, end views | high |
| P7 | GSO-25 S/N 6622 and unit B with digital calipers ([eBay 186118234404](https://www.ebay.com/itm/186118234404), [174250270425](https://www.ebay.com/itm/174250270425)) | seller's readings: length 1.35, height 0.62, width 0.89 in. (plastic caliper, about +-0.008 in.) | medium |
| P8 | GSO-30 ([eBay 293209948674](https://www.ebay.com/itm/293209948674)), GSO-50-C ([eBay 316730444884](https://www.ebay.com/itm/316730444884)), GSO-10 ([eBay catalog 1065977617](https://www.ebay.com/p/1065977617)), GSO-250 ([eBay 222119964108](https://www.ebay.com/itm/222119964108)) | further views, cable exit, load buttons | medium |
| P9 | GSO-1K listing photo ([store page mirroring eBay 178105491227](https://www.electronic-circuits-diagrams.com/store/TRANSDUCER-TECHNIQUES-GS0-SERIES-1K-GRAM-CELL-GSO-UNIVERSAL-LOAD-CELL-1000_178105491227.html), 1280 x 960, sha256 80c09020...), found late through the lab Pi | the GSO-1K has the same layout (labels, counterbore and set screws, U-notch, window with lock-up pins); nine point features fit the model's layout at 2.1 px RMS (IoU 0.928), but no dimensions can be fitted (see Results) | medium |
| V1 | YouTube [qnTizOj1Zik](https://www.youtube.com/watch?v=qnTizOj1Zik) "GSO Load Cell" (2013, 720 x 480, 22 s), fetched through the lab Pi | a GSO on a bench at 17 to 20 s; the cell is about 50 px wide, so it confirms the cable end and the lock-up pins only | low |
| L1 | Papers and theses that photograph GSO cells in use: Abusomwan, CMU PhD 2014 ([doi:10.1184/R1/6720551](https://doi.org/10.1184/R1/6720551), Fig. 4.4b); Franklin, Virginia Tech MS 2003 ([hdl:10919/33303](http://hdl.handle.net/10919/33303)); arXiv 2107.01504 Fig. 3b (GSO-1K, 2 cm scale bar); Sci. Rep. 5, 13482 (2015) Supp. Fig. S2; Bioinspir. Biomim. 8, 044002 (2013) Fig. 7 | the two labels on opposite long faces, clear and black anodize, load stems and fixtures in use; cells 75 to 270 px, not measured | medium |
| S2 | Maker's FAQ on the [GSO page](https://www.transducertechniques.com/gso-load-cell.aspx) (read 2026-12-10) | safe overload 150 % of R.O.; protect the cell with a hard stop on the fixture | high |
| X1 | Older black-anodized "GSO-30" bodies (51 x 25.5 mm, "Rancho California" label, [eBay 311997470621](https://www.ebay.com/itm/311997470621), [Next Day Automation](https://www.nextdayautomation.com/products/used-transducer-techniques-gso-30-load-cell-30-grams-dimensions-51mm-x-25-5mm)) | a different, pre-1989 body; not modeled | high that it is a different design |

The maker's YouTube channel has three videos, none showing a GSO. eBay item pages return error pages
through both the runner and the lab Pi, so listing photos were found through a Bing image search run
in a browser through the Pi (exit network: Brigham Young University) and fetched from the image CDN.
A second search for a sharper GSO-1K photo (a plain web search, then one Bing image search through the
Pi, 2026-12-10) found none: a refurbisher's GSO-1K page has no photo, and a distributor image titled
GSO-1K shows a GSO-50 (S/N 472432) beside a steel rule, its original blocked (403) from both networks
and its 474 px thumbnail too coarse to improve on the caliper readings (P7).

## What the photos show (and the old model got wrong)

The GSO is not a machined block with a through slot. It is an anodized-aluminum **U housing** (top
plate and both side walls, 0.080 in. walls, the drawing's ".080 TYP") closed by a separate **0.080 in.
bottom plate** (a joint line 0.08 in. above the bottom on both long faces). Inside sits the **element**:
a fixed block at the cable end, clamped by **four No. 4-40 set screws** (two in the top, two in the
bottom, beside the bolt-down hole), a hidden flexure, and a **free block** at the load end that shows
through a 0.080 in. frame in the load-end window with a thin gap all round. The 6-32 load point is
tapped through the free block, so the **load seat is recessed 0.090 in.** (the plate and a 0.010 in. gap) below the top and bottom faces,
reached through **1/4 in. U-notches** in the top and bottom plates. Two **lock-up pins** go into holes in
the free block's end face for handling and setup. The cable leaves the fixed block's end panel low and
toward -y with **no external strain relief**. The old model's through slot, step reliefs and molded
strain relief appear in no photo. Modeled mass: 25.6 g against the specification's round "1 oz" (28.35 g).

## Method (stages 2 and 3)

No video shows a GSO with usable parallax (V1's cell is about 50 px wide) and the listing photos are of
different units, so structure from motion does not apply; LightGlue + SuperPoint found at most 20 body
matches between two photos of one unit, mostly on deformable tape, so it was inconclusive. Each of twelve
reference photos of six units (two GSO-10 views of one unit, two GSO-25 units, a GSO-30 and two GSO-250
units) was calibrated on its own:

1. Hand-picked box corners and a pinhole fit (f, pose; principal point at the center) give a start.
2. The model's visible edges (box, notches, window, holes, set screws, pin holes) are projected and
   fitted to the photo's Canny edges by robust least squares on the distance transform (chamfer), over
   three scales, with f, principal point and pose free. Most listing photos are crops, so the principal
   point is fitted, held near the center by a weak prior. Tape on the pins and a cable crossing behind
   one block are masked out. In the near-vertical views the hand-picked corners (with the visible side
   strip where there is one) are added as constraints. That removes a tilt ambiguity that otherwise
   drove the fit to an edge-on or wrongly visible side face.
3. Dimensions are fitted jointly with each camera (box ratios W/L and H/L) or with the camera held
   (local features), then combined across views (outliers beyond 3 MAD dropped). Uncertainty is the
   standard error over views plus 0.002 in. for edge localization on broken, anodized edges. L is the
   scale reference.
4. Validation is independent of the fit: SAM 2.1 silhouettes (box and point prompts, filled outlines)
   against the projected model (IoU), and box corners measured by sub-pixel edge-line intersection
   against the projected corners (reprojection error). Side-by-side renders at each fitted camera were
   checked by eye and kept out of the repo (they contain the photos).
5. Hidden depths, at the same cameras (`fit/depthscan.py`, `fit/da2_depth.py`): an edge at unknown depth
   below the top face is projected (only the part seen through the opening above it) and its depth scanned
   for the best fit to the photo's gradient; and Depth Anything V2's disparity is fitted on the top face
   (a plane's inverse depth is affine in the image) and read on the recessed floors.
6. Multi-view cross-check (`fit/vggt_check.py`): VGGT-1B on the photos of each unit with the background
   masked by the SAM 2.1 silhouettes, compared with the per-view cameras; its point maps alone are then
   measured for the box's proportions (`fit/vggt_box.py`).

## Results

| Dimension (in.) | Model | Photo fit | Views | Source |
|---|---|---|---|---|
| Length L | 1.350 | 1.348 +- 0.003 | 10 | drawing (caliper 1.35) |
| Width W | 0.900 | 0.899 +- 0.003 | 10 | drawing (caliper 0.89) |
| Height H | 0.630 | 0.626 +- 0.003 (0.632 +- 0.004 with distortion free) | 7 | current drawing; older drawing 0.625; caliper 0.62 |
| Walls and bottom plate T | 0.080 | 0.079 +- 0.003 | 3 | drawing |
| Bolt-down hole from cable end | 0.175 | 0.173 +- 0.002 | 9 | drawing |
| Load hole from cable end | 1.225 | 1.225 +- 0.004 | 5 | drawing |
| U-notch width | 0.250 | 0.253 +- 0.003 | 7 | drawing, fit |
| U-notch round-end center | 1.237 | 1.236 +- 0.002 (0.012 +- 0.004 beyond the load hole, paired) | 6 | fit |
| Counterbore diameter | 0.250 | 0.250 +- 0.004 | 7 | fit |
| Set screws y | +-0.275 | 0.276 +- 0.003 | 9 | fit |
| Set screw holes (visible ring) | 0.112 | 0.118 +- 0.006 | 9 | fit (No. 4-40) |
| Lock-up pin holes y | +-0.250 | 0.247 +- 0.002 | 2 | fit |
| Lock-up pin holes z | 0.326 | 0.326 +- 0.003 (0.011 above mid-height) | 3 | fit |
| Lock-up pin hole diameter | 0.125 | 0.121 +- 0.003 | 2 | fit |
| Cable exit y, z, diameter | -0.160, 0.145, 0.100 | -0.177 +- 0.007, 0.131 +- 0.007 (edge fit, biased by the cable's outline) | 1 | rectified face |

| Hidden depth check (in.) | Expected | Result | Views |
|---|---|---|---|
| Notch plate's lower edge (control) | 0.080 (drawing) | 0.082 +- 0.010 (0.078 +- 0.004 without the low-contrast i16) | 5 |
| Seam on the counterbore wall | (none modeled) | 0.075 +- 0.006: the counterbore passes the top plate into the fixed block | 5 |
| Counterbore floor, edge scan | 0.120 (drawing, scaled) | 0.05 to 0.19 from view to view: not resolved | 7 |
| Counterbore floor, darkest wall-floor arc below the seam | 0.120 | 0.134 (i16, clear); at the seam's edge in i02 and i01; 0.182 (i03): not resolved | 4 |
| Notch recess, Depth Anything V2 Large (control) | 0.090 (model) | 0.083 +- 0.014 | 5 |
| Counterbore floor, Depth Anything V2 Large | 0.120 | 0.095 +- 0.019 (Small, and both at 1036 px, scatter by 30 to 80 %) | 5 |
| Load hole rim on the free block, scanned below the plate | 0.090 (plate plus gap) | 0.090 (i11, clear peak); 0.092 (i16, i02, weak) | 3 |
| Set screws below the face | 0.002 | 0.00 to 0.09 from view to view: not resolved | 7 |

VGGT's relative rotations between photos of one unit agree with the per-view cameras within 2.9 to 8.3
deg in five of six pairs (18.8 deg for a near-180 deg pair of a nearly symmetric box); its focal lengths
on these tight crops pull toward a typical field of view (0.2 to 1.1 times ours) and do not constrain f.
Its point maps alone, with no input from our cameras or the model, give W/L 0.650 and H/L 0.447 (median of
the three units whose rotations agree within 10 deg; spread 0.638 to 0.663 and 0.442 to 0.449) against
0.667 and 0.464 from the per-view fits: 2.5 and 4 % low, the direction the mask erosion and the
99th-percentile height cut push them. That rules out a gross proportion error; at about ten times the
per-view fits' uncertainty it is a check, not an input.

The GSO-1K listing photo (P9, `fit/fit_i53.py`) was calibrated in a second pass from nine point
features: the four top corners, the counterbore, both top set screws and both lock-up pin holes. They
fit the GSO-100 model's layout at 2.1 px RMS (about 0.3 mm at 6 to 7 px/mm; f 866 px). The drawing's
box at the edge-refined camera gives silhouette IoU 0.928 (edge median 1.66 px). Its dimensions cannot
be fitted: the bottom edges are white on white (the clear lines near the bottom are the plate seam and
the label) and the cable hides the top face's far edge, so free fits wander (H 0.622 to 0.655 in., W
unconstrained). It shows the GSO-1K's layout matches, but it is not a measurement.

The per-view height scatter is +-0.005 in. (two views of the same unit give 0.620 and 0.631), so the
photos cannot tell the current drawing's 0.630 from the older drawing's 0.625; the model keeps 0.630.

| View | Unit | f (px) | Edge median (px) | Silhouette IoU | Corner reprojection RMS (px / mm) |
|---|---|---|---|---|---|
| i02 | GSO-30 116890 | 4291 | 1.00 | 0.986 | 6.0 / 0.23 |
| i04 | GSO-30 116890 | 3477 | 1.25 | 0.991 | 3.3 / 0.12 |
| i47 | GSO-250 119746 | 1612 | 1.14 | 0.976 | 5.1 / 0.30 |
| i45 | GSO-250 128109 | 3372 | 0.79 | 0.950 | 1.5 / 0.13 |
| i03 | GSO-10 243101-HTI | 2503 | 3.97 | 0.961 | 9.4 / 0.54 |
| i01 | GSO-10 243101-HTI | 5200 | 3.63 | 0.915 | 9.3 / 0.51 |
| i40 | GSO-25 unit A | 1920 | 0.72 | 0.988 | 2.2 / 0.19 |
| i33 | GSO-25 unit A | 2208 | 0.71 | 0.992 | 1.6 / 0.14 |
| i06 | GSO-25 unit B | 7488 | 1.18 | 0.979 | 2.6 / 0.25 |
| i22 | GSO-25 unit B | orthographic | 2.27 | 0.974 | 5.6 / 0.42 |
| i16 | GSO-25 unit B | 2330 | 0.73 | 0.969 | 3.0 / 0.27 |
| i11 | GSO-25 unit B | 1853 | 1.13 | 0.969 | 3.0 / 0.27 |

Image URLs, SHA-256 prefixes, principal points and scales per view are in `part.yaml`. The focal
lengths have formal uncertainties of 4 to 35 px, but holding the principal point at the image center
moves f by +3 % to +21 % where that alternative also fits, so treat f as +-20 %; the dimension fits are
ratios to L and do not depend on f to first order. Radial distortion is not used: fitted freely it
comes out between -0.21 and +0.08 with no consistent value for one seller's camera, and every
dimension moves by less than its uncertainty (largest: H 0.626 to 0.632 in.). The two lowest IoUs come
from occluders (a load stem in i01, a load button in i45) and i01's shallow depth of field.

## What the evidence pins down

- The envelope (L and W to 0.1 %, H to 0.6 %), the bolt-down and load-point positions, the U-notch
  width, the wall thickness, the set screws' positions, the lock-up pin holes (including their 0.011 in.
  rise above mid-height), and the cable exit's end, side and height.
- The construction (housing, bottom plate, set-screw clamp, recessed load seat, window, lock-up pins)
  and that there is no external strain relief and no internal overload stop (the maker's FAQ asks for a
  hard stop on the fixture; safe overload is 150 % of R.O.).
- A 0.012 in. offset of the notch's round end beyond the load hole, from paired fits in four views.
- The counterbore passes through the 0.080 in. top plate into the fixed block (a seam on its wall at
  0.075 +- 0.006 in. in five views), so the head seat is deeper than 0.08 in.

## What is still guessed

- The flexure's topology. It is modeled as a binocular bar (two 0.200 in. holes at 0.210 in. pitch joined
  by a slot, between x 0.45 and 0.90 in.) because no photo, drawing or patent shows it. Its webs are
  not guessed but sized per capacity from the published output: 1 mV/V from a full bridge of four gauges
  (gauge factor 2.0) is 500 microstrain at R.O., which, with parallelogram bending in an aluminum element as
  wide as the cell's interior, gives webs of 0.0043 in. (0.108 mm, GSO-100) and 0.0135 in. (0.343 mm, GSO-1K;
  `flexure_sizing()` in `build.py`). That flexure is 32 N/mm and 573 N/mm stiff (0.030 and 0.017 mm at
  R.O., inside the published 0.004 in., which is an upper bound) and, with the modeled 5.7 g free
  block, rings at 377 and 1590 Hz against the published 610 and 2000 Hz. The published numbers are
  consistent with a thin-web binocular of this size to within a factor of 1.6 in frequency, but other
  topologies would fit as well. In this form the GSO-10 would need a 0.034 mm web for 1 mV/V and would
  ring at 89 Hz, not the published 260 Hz, so the lowest capacities are probably built differently.
- Depths: the counterbore floor (0.120 in., scaled from the drawing's side view; Depth Anything V2
  suggests 0.095 +- 0.019 in., a weak prior), the set screw holes (0.150 in.) and how far the screws sit
  below the face (not resolved; modeled 0.002 in. below the top face and 0.030 in. inside the bottom),
  the lock-up pin holes (0.40 in.), and the free block's gaps (0.010 in.; the load hole's rim fits 0.090
  in. below the top in one clear view, which agrees).
- The cable's internal anchoring (any strain relief is inside the panel).

## Hand-offs for the integration pass (not changed here)

- **Mechanical model (`design/mechanical/cad/model.py`):** the at-line punch holder is an 8 mm cylinder
  that sits on the cell's top face at `load_point` (z 16.00 mm). The real load seat is the free block's
  top inside the U-notch, 2.29 mm lower (`load_seat_top`, z 13.72 mm), and the notch is only 6.35 mm wide
  with its round end 0.30 mm beyond the load hole. A load nose must be at most 5.24 mm in diameter
  (`LOAD_NOSE_MAX_D_MM`) and at least 2.29 mm long (`LOAD_NOSE_MIN_LEN_MM`), or it bears on the housing
  and bypasses the flexure. The same applies to the in-situ probe cell's overload cartridge face.
- **Bolt-down:** `bolt_down_seat` moved from z 10.16 to 12.95 mm (counterbore floor). A 6-32 x 3/4 in.
  SHCS then leaves about 6.1 mm of thread below the mount face; check the tapped depth in the 8 mm plate.
  Torque 7.5 to 9.5 in-lb (drawing).
- **Overload stop:** the cell has none inside (safe overload 150 % of R.O.); the maker asks for a hard
  stop on the fixture. The instrument's fixtures should stop the load at no more than 150 % of R.O.
  (1.47 N for the GSO-100, 14.7 N for the GSO-1K), set by force or from the stiffness calibrated in
  place, not from the datasheet's travel: 150 % of R.O. is 0.006 in. (0.15 mm) at 0.004 in. per R.O.
  but only 0.046 mm (GSO-100) and 0.026 mm (GSO-1K) with the sized flexure, so a travel stop at 0.15 mm
  could let about 5 times R.O. through on the GSO-100 and about 9 times on the GSO-1K, where its webs
  would yield. The in-situ probe already has this as REQ-513 (force above 1.5
  times range stops the actuator within 50 ms) and the overload cartridge M42; the at-line station
  (M01 stage with M02 or M03) has no matching requirement yet.
- **Stiffness:** the datasheet's 0.004 in. at R.O. gives 9.65 N/mm (GSO-100) and 96.5 N/mm (GSO-1K) as
  a lower bound; a flexure sized for the published output gives 32 and 573 N/mm, and the ringing
  frequencies agree with that. Calibrate stiffness in place before using it for machine-compliance
  correction.
- **Lock-up pins:** two 0.125 in. pins in the free block's end face lock it for handling; they must be
  out before loading (`lockup_pin_ym`, `lockup_pin_yp`, z 8.28 mm). Leave clearance to pull them in place.
- **Cable:** the exit moved to the cable-end panel, low and toward -y (`cable_exit` at y -4.06, z 3.68
  mm, 2.5 mm cable), with no external strain relief; clamp the cable on the fixture near the cell.
- **Envelope:** 34.29 x 22.86 x 16.00 mm body; the labels add 0.08 mm on each long face (own() is 23.01
  mm wide) and the cable stub adds 25 mm at the cable end. Mechanical report volume 10.46 -> 9.51 cm3
  (the sized flexure is a thin bar); mass 25.6 g modeled.
- **BOM M02/M03:** link the per-model pages
  (https://www.transducertechniques.com/gso-100-compression-load-cell.aspx,
  https://www.transducertechniques.com/gso-1k-compression-load-cell.aspx); price 745.00 USD each
  (read 2026-12-10). Material: anodized aluminum.
