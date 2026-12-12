# KMQIN-062U-24 reconstruction

Ultra-high-fidelity reconstruction of BOM M26, the in-situ specimen thermocouple, following
[`cad/library/RECONSTRUCTION.md`](../../RECONSTRUCTION.md). Run on 2026-12-10, 14:04 to 19:35 UTC. Every
number's source, uncertainty and confidence is in [`part.yaml`](part.yaml); the model is
[`build.py`](build.py); scripts and fit results are in [`recon/`](recon/).

![close-up renders of the molded plug](plug_closeup.png)

What was there before: a generic miniature-connector envelope (19 x 8 x 25 mm body on a 6 to 8 mm
transition, 8 mm pins), all assumed. What is there now:

- **Sheath:** 1.575 x 609.6 mm Inconel 600 (published) with a closed, rounded tip. `own(path)` bends it along
  the caller's polyline with real fillets (4.72 mm, three sheath diameters) and puts the plug where the
  609.6 mm sheath actually ends, which is 2.05 mm past the polyline's end on the mechanical model's route.
- **Molded plug, current design** (the one on the 0.062 in. probes Omega ships now): rectangular glass-filled
  nylon body with a cylindrical boss where the sheath enters, rounded back edges, a framed front panel
  ("OMEGA", then "+", the clip hole and "-" in one line), a groove across the narrow faces, five ribs that
  wrap the narrow faces and the broad faces' edges, and a recessed label panel on both broad faces.
  Cross-section, over-rib size, pin set and clip hole are Omega's published numbers (HGJMQIN and SMPW
  sheets); length, boss and edge radius are fitted to product photos; the panel, groove, rib and mark
  positions are measured on two near-frontal photos of a mated plug (P5a, P5b).
- **Pins:** 2.286 (+) and 3.048 (-) wide, 0.793 thick, 12.7 long, 7.924 apart (published on S4; ASTM E1684's
  limits but for the negative pin, 0.02 under its 3.07; until issue 48 the model had 3.175, S4's side-view pin
  offset read as the width), full-radius tips with a chisel, offset 0.39 mm toward the marking face (S4's side
  view, 3.175 from a broad face; which face is inferred, low confidence); the negative pin carries the detent notches that the SMPW drawing, V1 and P2b show.
- **Plug option `style="smpw"`:** the SMPW-K-M field-installable plug from Omega's drawing (20.6 x 16.8 x 7.9,
  screw cap, rib grooves, label window, clip hole, 4.93 mm wire hole that the sheath enters), for a probe
  ordered with a removable connector. Checked against V1's frames (below).
- **Mating jack:** `jack()` models the SMPW-K-F from Omega's drawing (25.4 x 16.8 x 7.9, clip hole 7.16
  from its face, 4.93 mm cable hole), seated on the plug's face; sockets assumed.

![the plug mated to the SMPW-K-F, jack cut open](mated.png)

![the SMPW-K-M option](plug_smpw.png)

## Sources

No third-party photo, frame or video is committed; each is cited by URL (and timestamp for video), and the
fit configs keep only local file names. The list with what each gives is in `part.yaml` `sources`.

| Id | Source | Used for |
|---|---|---|
| S1 | [Omega product page](https://www.dwyeromega.com/en-us/thermocouple-probes-with-molded-miniature-connectors/JMQSS/p/KMQIN-062U-24) (read through the lab Pi) | sheath, junction, connector type and rating |
| S2 | [JMQSS data sheet](https://assets.dwyeromega.com/0/datasheets/2017_JMQSS_EN_Datasheet.pdf) | molded from 0.040 in.; mating parts |
| S3 | [SMPW/HMPW data sheet](https://assets.rs-online.com/v1696590529/Datasheets/db3b36d3548ec172b6b510991ef123c6.pdf) | SMPW male and female drawings: pin set, jack envelope, the method check |
| S4 | [HGJMQIN data sheet](https://br.omega.com/omegaFiles/temperature/pdf/HGJMQIN.pdf) | molded connector drawing: cross-section, ribs, pins, clip hole |
| S5 | [xMQSS catalog page](https://web.mst.edu/cottrell/ME240/Homework/transducers/Temperature/xMQSS.pdf) (2007) | series history |
| S5b | [xMQSS catalog page, 2018 rev. 2022](https://www.farnell.com/datasheets/3767926.pdf) (Farnell's copy) | molded from 0.040 in.; connector body to 220 C; jack, clamp and clip sold separately |
| S6 | [ASTM E1684](https://store.astm.org/e1684_e1684m-19.html) | prong limits |
| S7 | [WIKA, sheathed thermocouples](https://www.wika.com/en-in/lp_sheathed_thermocouples.WIKA) (read through the lab Pi) | minimum bend radius, five sheath diameters |
| P1 | [Lab Liquidators KMQSS-125U-6](https://store.labliquidators.com/products/omega-thermocouple-junction-probe-kmqss-125u-6-type-k-6-long-rod) | older plug, frontal ratio |
| P2a | [RS KMQXL-062U-6](https://us.rs-online.com/product/omega-engineering/kmqxl-062u-6/74750056/) product photo | **main fit** (0.062 in. probe, current plug) |
| P2b | [RS KMQIN-062U-6](https://us.rs-online.com/product/omega-engineering/kmqin-062u-6/74749515/) product photo (a 1/8 in. J probe) | shape check |
| P3 | [electrical.com KMQSS-062U-12](https://www.electrical.com/Products/Automation-OMEGA-ENGINEERING/KMQSS-062U-12) | older plug, frontal ratio |
| P5a, P5b | eBay listing photos of new probes in Omega's box: [KMQXL-062U-6](https://i.ebayimg.com/images/g/q3QAAOSwJsFnXI6e/s-l1600.jpg) ([listing](https://www.ebay.com/itm/156580459170)), [KMQXL-062U-24](https://i.ebayimg.com/images/g/90YAAOSwy5ZXCu98/s-l1600.jpg) ([listing](https://www.ebay.com/itm/232326727125)) | positions along the marking face: frame, groove, ribs, marks |
| P4 | [Artisan EMQSS-062U-6/C](https://www.artisantg.com/TestMeasurement/47769-1/OMEGA-EMQSS-062U-6-C-Subminature-Quick-Disconnect-Molded-Thermocouple-Probe) | checked by eye |
| V1 | [YouTube 3YsysXa7tQ4](https://www.youtube.com/watch?v=3YsysXa7tQ4), 0:04.5 to 0:24.8 | SMPW plug on a turntable: method check |
| V2, V3 | [tnxK5Jr2Xwo](https://www.youtube.com/watch?v=tnxK5Jr2Xwo) 0:15 to 0:17; [ZKzeLKD9-Bk](https://www.youtube.com/watch?v=ZKzeLKD9-Bk) 0:36 to 0:51 | context only |

Searched without a usable result: McMaster-Carr (product pages restricted to the lab Pi's browser),
DigiKey (Cloudflare check), eBay pages (blocked for the runner and the lab Pi; P5a and P5b came from eBay's
image server through a Bing image search), RS search (rate-limited the lab Pi's network on a second visit,
so not retried), Omega's own product photo (an old catalog image, 1200 px upscaled), YouTube (no video of the
molded plug itself). Omega publishes no CAD and no drawing of the straight molded plug.

## Method

1. **Method check on a part of known size (V1).** 1080p turntable frames of an SMPW plug (fetched through
   the lab Pi), SAM 2.1 masks of the plug, COLMAP (pycolmap 4.2.1) on 55 masked frames: 2424 points, mean
   reprojection 0.757 px, self-calibrated SIMPLE_RADIAL f = 1897 px, k1 = -0.355. The silhouette fit with
   that f gives the SMPW body as 18.86 to 18.99 mm against the drawing's 20.6 (-8%); with a phone prior
   (26 mm equivalent, f = 1387 px) 20.4 (-1%); at f = 1300 px 20.76. IoU stays 0.959 to 0.965 over f = 1300
   to 3500 px, so in close-up video the silhouette cannot fix f and SfM self-calibration on a small object
   is biased. Lesson kept: intrinsics from known objects or the camera.
2. **Silhouette fits of the product photos** (`recon/softfit.py`): a differentiable soft-silhouette
   renderer in PyTorch (convex parts, signed distance, sigmoid, soft union, IoU loss, Adam with annealed
   edge width), pose started by SQPnP on clicked points. Free: pose, f, body length, boss, edge radius,
   rib band (later replaced by the box-photo measurement, item 5); fixed: the published cross-section and
   pins.
3. **Focal-length profile.** Each photo refit at f = 2000, 2400, 2800, 3200, 3700 and 4500 px from the
   free fit's pose (`recon/fits/*_p*.json`):

   | f (px) | P2a IoU | P2a body length (mm) | P2b IoU | P2b body length (mm) |
   |---|---|---|---|---|
   | 2000 | 0.9601 | 18.91 | 0.9507 | 17.16 |
   | 2400 | 0.9634 | 19.14 | 0.9526 | 17.62 |
   | 2800 | 0.9620 | 19.29 | 0.9551 | 17.98 |
   | 3200 | **0.9673** | **19.69** | 0.9568 | 18.31 |
   | 3700 | 0.9642 | 20.05 | **0.9588** | **18.72** |
   | 4500 | 0.9597 | 20.70 | 0.9578 | 19.47 |

   P2a, the 0.062 in. probe, peaks at 3200 px: 19.69 mm, 19.14 to 20.05 mm where IoU stays within 0.005
   of the peak (item 6 narrows this with the CAD silhouette and the groove). P2b's plug comes out 1.2 to 1.7 mm shorter at every f; it is a 1/8 in. probe and may
   use a different mold, so it checks shape, not length. The older plug design without a boss (P1, P3,
   frontal) has length over width 1.21 to 1.24, 20.2 to 21.1 mm long, within 1.5 mm of the current 22.25
   mm (boss included).
4. **The CadQuery model projected through each fitted camera** (`recon/cq_validate.py`), pose refined on
   the CAD silhouette:

   | View | f (px) | Scale (px/mm) | IoU | Mean edge error (px), model to photo / photo to model | Pin-tip apex error (px), + / - |
   |---|---|---|---|---|---|
   | P2a | 2800 (item 6) | 8.05 | 0.974 | 0.35 / 0.34 | 1.61 / 4.87 |
   | P2b | 3700 | 8.02 | 0.952 | 0.87 / 0.84 | 2.57 / 6.77 |

   The SMPW option, fitted frame by frame into V1 at the phone-prior f = 1387 px (`recon/v1_validate.py`;
   frame 86 left out, a subtitle covers the plug):

   | V1 frame | IoU | Mean edge error (px), model to video / video to model | Scale (px/mm) |
   |---|---|---|---|
   | 041 | 0.964 | 1.06 / 1.00 | 11.6 |
   | 045 | 0.964 | 1.13 / 1.10 | 11.8 |
   | 050 | 0.965 | 1.09 / 1.03 | 12.0 |
   | 055 | 0.964 | 1.12 / 1.03 | 12.5 |
   | 060 | 0.960 | 1.31 / 1.23 | 12.4 |
   | 064 | 0.959 | 1.36 / 1.29 | 12.6 |
   | 068 | 0.952 | 1.64 / 1.55 | 12.6 |
   | 076 | 0.948 | 1.68 / 1.62 | 12.4 |
   | 080 | 0.941 | 1.99 / 1.96 | 12.5 |

   Mean IoU 0.958 and mean edge error 1.34 px (0.11 mm), although V1 shows a newer SMPW-E-M (brass inserts,
   ribs across the cap) than the drawing.

   The negative pin's tip lies 0.46 to 0.55 mm further out along its axis in both photos than the
   published 12.7 mm puts it; that could be a real difference or a small pose error, and the published
   length is kept. Side-by-side overlays of the photos stay out of the repo.
5. **Details along the plug from two box photos** (`recon/box_photos.py`, results in
   `recon/fits/box_photos.json`). P5a and P5b show a new plug mated to an SMPW-K-F through the window of
   Omega's box, near frontal, at 15.1 and 13.8 px/mm. The window crops the plug's back and edges, so they
   give no length, but along the marking face they are a ruler: the drawings put the two clip holes 11.99
   mm apart (7.16 + 4.826), which sets the scale, and the plug's hole (4.826 from its face) sets the
   origin. As a check, the measured mating line then falls at -0.04 mm (P5a) and -0.22 mm (P5b). Read off
   brightness profiles along the plug:

   | Feature (mm behind the mating face) | P5a | P5b | Model |
   |---|---|---|---|
   | Marked-panel frame, back edge | 7.04 to 7.24 | 6.82 to 7.11 | 7.1 |
   | Groove across the narrow faces | 7.84 to 8.96 | 8.06 to 9.29 | 7.95 to 9.1 |
   | Label recess, front edge | 9.29 | 9.29 to 9.58 | 9.45 |
   | Rib crests | 10.55, 11.74, 12.87, 14.06 | 10.24, 11.47, 12.71, 14.01, 15.25 | 10.40, 11.61, 12.82, 14.03, 15.24 |

   The ribs wrap from the narrow faces onto the broad faces' edges, which accounts for the drawing's 8.280
   mm "over ribs" thickness; P2a shows five of them right behind the groove (about 55 % of the rear narrow
   face). The "+" and "-" sit in line with the clip hole, about 3.7 mm either side of the center line.
   These are 2014 and 2015 plugs; P2a (2024) shows the same layout.
6. **Focal length and length from the CAD silhouette and the groove together**
   (`recon/p2a_texture_check.py`, results in `recon/fits/p2a_texture_grid.json`). The soft fit's profile
   is flat enough that its peak (3200 px) is not decisive. Over a grid of f x body length, the CAD (edge
   radius 0.7, boss from that f's fit) is reprojected with its pose refined at fixed f, and the photo is
   sampled along the ribbed narrow face:

   | f (px) | IoU at 19.2 / 19.6 / 20.0 mm | Best length (parabola) | Groove on the photo at 19.6 mm (box photos 7.95 to 9.1) |
   |---|---|---|---|
   | 2400 | 0.9687 / **0.9735** / 0.9683 | 19.59 | 7.96 to 8.98 |
   | 2800 | 0.9697 / **0.9744** / 0.9727 | 19.69 | 8.16 to 9.16 |
   | 3200 | 0.9614 / 0.9679 / **0.9696** | 19.94 | 8.48 to 9.48 |
   | 3700 | 0.9601 / **0.9668** / 0.9608 | 19.61 | 8.68 to 9.62 |

   The best cell is f = 2800 px at 19.6 mm (IoU 0.974); the free-f soft fit had also converged at 2803 px
   (19.51 mm). There the groove sits within 0.13 mm of the box photos and the rib crests keep their pitch
   with a uniform 0.25 mm offset (the light catches the other flank); at 3200 px the groove is 0.45 mm too
   far back. So P2a's camera is taken at 2800 px and the body at 19.6 +- 0.3 mm.

## Fit table

| Dimension | Value (mm) | Uncertainty | Source | Confidence |
|---|---|---|---|---|
| Sheath diameter x length | 1.575 x 609.6 | published | S1 | high |
| Plug width over body / over ribs | 16.662 / 17.018 | published | S4 | high |
| Plug thickness over body / over ribs | 7.924 / 8.280 | published | S4 (ribs on the broad faces: P5a, P5b) | high |
| Body length | 19.6 | +-0.3 | P2a fits (soft profile, CAD grid), groove P5a/P5b | medium |
| Boss diameter x length | 7.5 x 2.65 | +-0.2, +-0.1 | P2a fit | medium |
| Plug, boss back to mating face | 22.25 | +-0.3 | P2a fit | medium |
| Plug with pins | 34.95 | +-0.3 | P2a fit + S4 | medium |
| Long-edge radius | 0.7 | +-0.3 | P2a fit | low |
| Marked-panel frame (behind the face) | 0.25 to 7.1 | +-0.3 | P5a, P5b | medium |
| Groove across the narrow faces | 7.95 to 9.1, 0.5 deep | +-0.2; depth guessed | P5a, P5b | medium |
| Label recess, front edge | 9.45 | +-0.2 | P5a, P5b | medium |
| Ribs: 5 x 0.6 wide, 1.21 pitch | centers 10.40 to 15.24 | +-0.2 | P5a, P5b; count P2a; height S4 | medium |
| "+" and "-" marks | 5.0 behind the face, 3.7 off center | +-0.3 | P5a, P5b | medium |
| Pins (+ / -) | 2.286 / 3.048 x 0.793 x 12.7 at 7.924 | published | S4 (S3, S6) | high |
| Pin offset toward the marking face | 0.39 | +-0.1 | S4 (S3: 0.25) | low |
| Clip hole | 2.54 at 4.826 from the face | published | S4 | high |
| Negative-pin detent notches | 0.4 radius, 4.2 from the tip | position +-0.3 | S3, V1 | low |
| SMPW-K-M option (style="smpw") | 20.6 x 16.8 x 7.9 | published outline | S3 | high |
| SMPW-K-F jack envelope | 25.4 x 16.8 x 7.9 | published | S3 | high |

Targets from the guide: mating features and published numbers are exact; the silhouette is within 0.04
mm on average (0.35 px at 8.05 px/mm) and the details along the marking face within 0.16 mm (ribs) to 0.3
mm (frame, groove) of P5a and P5b; the plug length (+-0.3 mm, +-1.3%) still misses the 1% envelope target
because no drawing of the straight plug exists and no photo has a known focal length. One caliper reading of the
delivered probe closes it.

## Still guessed

- the body length to +-0.3 mm, and whether the boss is really 7.5 x 2.65 (the angled version's is 6.35 x 1.397)
- the pin offset, the chisel tip, and whether the negative pin is longer than 12.7 mm
- relief depths, mark heights, edge radius, groove depth, rib width and the label recess's back edge
  (visible only)
- the junction's depth inside the tip (1.6 mm assumed) and the tip's exact shape
- the jack's sockets and contacts

## Hand-offs for integration (not made here; this run edits only this folder)

- **Mechanical model** (`design/mechanical/cad/model.py`): all 23 checks pass with this part. The route's
  first bend starts 4.1 mm from the tip at r = 4.72 mm (three sheath diameters), right by the junction. WIKA
  gives five sheath diameters (7.87 mm) as the minimum bend radius for sheathed thermocouples
  ([WIKA](https://www.wika.com/en-in/lp_sheathed_thermocouples.WIKA)); at that radius the bend would start
  0.9 mm from the tip. Lengthen the first leg to 18 mm or more, or bring the junction in along the sheath's
  main run. A web search attributes 2.5 diameters to a Q&A on Omega's BLMI page, which I could not open to
  confirm. The thermocouple check sums the polyline; use `bent_route()` and
  `check_route()` from `build.py` instead (the bent sheath is 2.05 mm shorter over the same corners).
![the probe's plug end and the mated jack in the KF50 tee, cut away](in_tee.png)

- **Mated jack in the tee:** on the default route the SMPW-K-F spans x = 620.6 to 646.0, y = 12.0 to 20.4:
  no overlap with any module part, 2.39 mm from the tee wall and 4.05 mm from the cell hub (the plug, over
  its ribs, 2.15 mm and 4.04 mm). Add
  `parts(path)["jack"]` and its leads to the module and to the moving-probe sweep. The leads leave along +x,
  away from the 9D branch at x = 601, so they U-turn inside the tee.
- **BOM M26:** describe the connector as "molded miniature male (current design, 16.66 x 7.92 x 19.6 mm
  body plus a 7.5 mm boss), mates SMPW-K-F". Omega's current catalog page (S5b) lists the SMPW-K-F jack,
  PCLM-SMP cable clamp and SMCL safety clip as sold separately (the 2007 page said included), so the BOM
  needs a line for the in-tee SMPW-K-F and probably one for the SMCL clip; the clamp only if the jack's leads
  need strain relief in the tee.
- **Library fidelity table:** `design/mechanical/cad/out/library_fidelity.md` still lists this part at the
  old 19.00 x 8.00 x 654.60 mm envelope; the straight probe is now 17.02 x 8.28 x 644.55 mm. Regenerate it
  with `check_library.py` where the vendor cache is complete (here it also turned three Accu-Glass rows into
  "no vendor CAD cached"), with the stale `design/mechanical/cad/out` manifest.
- **Interfaces and requirements:** an interface entry for the plug-to-jack joint (mating face and clip-hole
  datums, 17.02 x 8.28 x 34.95 mm plug over ribs, 47.65 mm mated); a temperature limit for the plug and jack at the
  tee (the product page gives the connector 0 to 180 C; the catalog page rates the body to 220 C; use 180 C) for
  the thermal model; glass-filled nylon outgassing in the
  tee for the risk register.

## Renders and clip

Renders of our CAD only: [`render.png`](render.png) (library render), [`plug_closeup.png`](plug_closeup.png),
[`mated.png`](mated.png), [`plug_smpw.png`](plug_smpw.png), [`turntable.gif`](turntable.gif), [`in_tee.png`](in_tee.png)
(`recon/render_in_tee.py`), all from the final model. Clip (unlisted, rendered from `4268a3b`, before the
detent notches, the SMPW option and the measured panel and rib layout):
[5W9tGuU-A78](https://www.youtube.com/watch?v=5W9tGuU-A78), for the playlist "Autonomous CNT growth
instrument: design progression" (Sterling adds it; the upload token cannot edit playlists).

## Rebuild

```bash
python -c "import sys; sys.path.insert(0, 'cad/library'); import libcad as L; print(L.part('omega/KMQIN-062U-24')[2])"
xvfb-run -a -s "-screen 0 1920x1080x24" python cad/library/omega/KMQIN-062U-24/recon/render.py --clip /tmp/kmqin.mp4
```

The fits need the photos (download them from the URLs above into a local folder and point the configs in
`recon/fits/` at them), PyTorch and OpenCV: `recon/run_par4.sh recon/fits/b022_p3200.cfg.json`, then
`recon/cq_validate.py build.py <out> '[{"cfg": ..., "res": ..., "ds": 1.575}]'` (P2a from its 2800 px
profile fit). The box-photo measurement fetches its two photos into a folder outside the repo:
`python recon/box_photos.py /tmp/box`; the focal-length x length grid takes the P2a photo's local path:
`python recon/p2a_texture_check.py /tmp/b022.jpg`. The scripts are as run, with the runner's /tmp paths for frames and masks. The V1 method check uses
`recon/smpw_masks.py`, `recon/sam_plug_masks.py` (SAM 2.1 through transformers), `recon/smpw_sfm.py`
(pycolmap) and `recon/mvfit.py`.
