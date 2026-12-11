# HeatWave Labs 102746 reconstruction (Reconstruction 2 of 10, BOM G11)

The 1 in. button heater under the growth cell's sample. HeatWave publishes no CAD for it, only a
dimensioned drawing (D1, 102746 rev A1) and one product photo (P1, taken in 2000). The model is built from
the drawing's numbers. Where the drawing gives no number, the value is measured on its views or on the
calibrated photo. The model is then scored against all three views of the part that exist: the photo and the
drawing's side and face views. Sources, every fitted number with its uncertainty, the intrinsics, the per-view
scores and the mating datums are in [`part.yaml`](part.yaml). The scripts are in [`recon/`](recon/), and
their numeric outputs are in [`recon/results/`](recon/results/).

The drawing and the photo are HeatWave's and may not be reproduced. They are fetched into `/tmp`, cited by URL
and sha256, and every overlay or side-by-side that shows them stays in `/tmp`.

## Method

1. **Sources** ([`recon/sources.yaml`](recon/sources.yaml)). These were searched:
   - HeatWave's drawings and 42 product photos;
   - 566 archived cathode.com images;
   - YouTube and Google Patents, through the lab Pi;
   - OpenAlex full text (195 works that mention HeatWave Labs; the 95 open-access ones read);
   - web searches for theses, lab pages and surplus listings.

   P1 is the only image of this part. No video exists, so there is no multi-view set and structure from
   motion has nothing to run on. The six sibling photos and three papers give family evidence only: coil-wrapped
   leads with bare ends, grooved fields and cement bridges.
2. **Camera** (`p1_calib.py`, `p1_refine.py`). The pinhole camera and the part's unknown dimensions are fitted
   together by robust point-to-edge least squares to sub-pixel edges, re-associated ICP-style.
   - **Scale and principal point:** the published Ø1.00 in. rim is the only scale. The principal point is the
     crop's center.
   - **Two minima:** two local minima fit about equally well. The other one would put the lead holes 13.4 mm
     from the axis, outside the 12.7 mm button, so it is rejected.
   - **Result:** f = 1872 px. The camera's nominal 40 mm-equivalent lens gives 1839 px focused at this
     distance, 1.8 % lower: an independent check.
3. **Uncertainty** (`p1_mc.py`). There are 40 refits, which vary:
   - the principal point (±150 px);
   - the edge thresholds and blur;
   - half the outline points;
   - the lead prior.

   Every number in the fit table below is the refits' median with its 16–84 % range. The pose, the per-view
   scores and the face measurements use the reference camera. A re-run with the same seed reproduces the
   refits exactly.
4. **The face, rectified** (`p1_rectify.py`). The photo is resampled onto the floor plane. The floor's depth
   comes from the far wall's corner: 1.31 mm at the reference camera (the refits' median is 1.35). On that
   plane the script measures:
   - the runs, by peaks across them;
   - their angle, by structure tensor;
   - the center hole, after closing the runs out of the image.

   SAM 2.1 (hiera-large) checks the outline, and Depth Anything V2 (Large) checks the recess depth
   (`p1_segment.py`). Two follow-up scripts test what the fit left open. `p1_field_edge.py` finds the field's rim
   edge by sector and compares the near run ends with a sharp rim edge, run by run. `p1_stem_profile.py`
   measures the stem's diameter along its length, and its front shading where a clip groove would be.
5. **CAD** ([`build.py`](build.py)): CadQuery, with -01, -02 and a `photo-2000` variant built from the photo's
   measurements.
   - **The element is one wire, swept from lead to lead.** D1's face view at 800 dpi draws each inner run ending
     in a rounded cap inside the field at one end and cut by the field circle at the other; the outer two start
     at the lead holes. The model reads that as a dive into the alumina and a pass under the rim. The pattern is
     mirror-symmetric, so the turns join one run's tunnel to the next run's dive, buried in the body.
   - **Leads:** each lead is a core inside a swept close-wound helix.
   - **Edges:** edges are broken at D1's ".005 R MAX".
   - **Checks:** `build.py` runs 58 checks: every published dimension measured on the built solid (to 0.1 %),
     the wire clear of the alumina, one continuous wire, the bend radii, the hot resistance against D1's note,
     eight photo dimensions and the run count (within 2 % or the refits' spread, whichever is wider), and the
     datums in `part.yaml`.
6. **Validation** (`p1_validate.py`, `d1_validate.py`). The CAD is meshed and projected through each view's
   camera. For the photo, that is the calibrated pinhole. For the drawing, it is orthographic at a fitted
   scale, since the drawing says "do not scale". The scripts compare:
   - the silhouette IoU;
   - the outline distance;
   - the rim, field circle and run edges.

## Results per reference view

| View | Model | Intrinsics | Silhouette IoU | Error |
|---|---|---|---|---|
| P1 photo, 258 × 356 px | photo-2000 | f 1872 px (σ 43; MC 1869–2185), pp (128.5, 177.5), no distortion; 224 mm away, 42.8° above the face | 0.978 vs the outline mask, 0.961 vs SAM 2.1; button 0.990, stem 0.973, leads 0.80 and 0.86 | outline 0.83 px RMS; rim crease 0.27 px; field circle 1.18 px; runs 0.80 px |
| P1 photo | drawn -01 | same | 0.925 | outline 6.4 px RMS: the size of the photo-vs-drawing difference |
| D1 side view | -01 | orthographic, 31.06 px/mm at 400 dpi (1.37 % under 2:1) | 0.976; button 0.993, stem 0.971, lead 0.895 | outline 0.061 mm RMS, 0.52 mm max (the clip groove, drawn about 0.64 mm off its table value) |
| D1 face view | -01 | orthographic, 31.18 px/mm (0.99 % under 2:1) | 0.987; visible wire 0.892 | 14 runs in both; run centers 0.030 mm RMS |

## Fit per dimension (photo-2000 against P1)

| Dimension | Model (mm) | P1 median (16–84 %) | Spread | Drawn -01 (mm) | Target met |
|---|---|---|---|---|---|
| Button OD | 25.40 | the scale | — | 25.40 | published, exact |
| Button thickness | 7.24 | 7.237 (7.199–7.298) | 0.7 % | 7.62 | yes (1 %) |
| Stem diameter | 6.23 | 6.222 (6.189–6.250) | 0.5 % | 6.35 | yes (1 %) |
| Stem length | 25.68 | 25.676 (25.379–25.973) | 1.2 % | 25.40 | no, 1.2 % against 1 % |
| Field diameter | 18.30 | 18.301 (18.226–18.411) | 0.5 % | 21.34 | yes (2 %) |
| Recess depth | 1.346 | 1.350 (1.294–1.409) | 4.3 % | not drawn | no: ±0.06 mm on a 1.35 mm step |
| Runs | 12 | 12 in all 40 | — | 14 | yes |
| Run pitch | 1.509 | 1.509 (1.507–1.511) | 0.13 % | 1.524 | yes (2 %) |
| Lead x | ±9.95 | 9.957 (9.928–9.972) | 0.2 % | ±9.65 | yes (1 %) |
| Lead y | −4.96 | −4.87 (−5.07 to −4.62) | 4.6 % | −3.86 | no: traded against lead length |
| Lead coil diameter | 1.02 | 1.020 (1.016–1.024) | 0.4 % | 1.07 | yes (2 %) |
| Lead lengths (−x, +x) | 30.72, 32.12 | 30.72 (30.44–30.94), 32.12 (31.73–32.35) | 0.8 %, 1.0 % | 31.75 | yes (1 %) |
| Center hole | open Ø2.79 bore | dark Ø2.35 (2.33–2.36), 0.14, 0.36 off axis | — | no hole | consistent (bore seen 47° off its axis) |

The ranges do not include one systematic. Every photo length scales with the OD taken as exactly 25.40 mm,
the photo's only scale, and D1's general tolerance allows ±0.020 in. (±2 %). Ratios to the OD carry none of it:
field 0.720, pitch 0.0594, thickness 0.285.

Every model value is within 0.3 % of the measured median, except lead y. Lead y takes the reference camera's
−4.96 against the median's −4.87, 1.8 % apart but inside the spread. The three misses are in the measurement's
spread, and one view cannot do better there.

## What the evidence pins down

- **Every published dimension is exact:** OD, thickness, stem diameter and length, clip groove, bore, lead
  length, wire diameter. `build.py` measures each on the built solid.
- **The drawn element's layout:** 14 runs at 0.060 in. The inner twelve each have one dive and one pass
  under the rim, alternating, and the outer two start at the lead holes. D1's face view matches the model's
  run centers to 0.030 mm RMS.
- **The photographed unit's envelope,** field, runs, leads and recess depth, to the spreads above.
- **The photo and drawing really differ in places.** The photographed unit has a Ø18.30 mm field against the
  drawn 0.84 in., 12 runs against 14, an open bore against none drawn, probably no clip groove (low confidence:
  the stem's front is smooth where a -01's groove would be, `recon/p1_stem_profile.py`; the outline cannot show
  a groove from this view), and bent leads of unequal length (the −x lead 1.03 mm short). Its leads also leave
  the button 1.0 mm (0.040 in.) farther off the axis in y, though one view trades that against the lead length
  (low confidence). Its thickness, stem and lead x are inside D1's ±0.020 in.
- **The wire length agrees with the power note.** 297 mm of wire plus 64 mm of lead core gives 0.78–0.93 Ω at
  1200 °C, against D1's 9.3 V / 9.5 A = 0.98 Ω.

## What is still guessed

- **The buried turns:** depth 1 mm under the groove floor and the path inside the alumina. Neither view shows
  them.
- **Groove and hole sizes:** the grooves' width and depth, and the dive holes. D1 draws only the wire.
- **The bore on the -01:** blind under the field, with the depth agent-proposed. D1's face view draws no hole,
  but the 2000 unit is open.
- **The recess depth on a unit made now:** the drawing does not give it, and the photo's value has a 4 %
  spread.
- **The lead coil's pitch** (close-wound assumed) **and the lead material** (Pt/Rh assumed).
- **One unexplained residual on the photo.** On the near side, the rim hides the floor. In the face rectified at
  the floor's depth (1.31 mm), a sharp rim edge on the fitted Ø18.20 mm circle would cut each run off 1.09–1.50
  mm inside it, depending on the run's angle to the camera. The middle eight of the 12 runs reach 0.27–0.51 mm
  farther than that (median 0.36; `recon/results/p1_face.json` `floor.runs`, compared in `p1_field_edge.py`). So
  the near rim's occluding edge sits about 0.36 mm farther out than the fitted circle. Measured directly by
  sector (`recon/p1_field_edge.py`), the near rim's edge at the rim top is at r 9.36 mm (half-peak band
  9.24–9.52), 0.26 mm (0.14–0.42) outside the fitted 9.10, which agrees. Two explanations fit, and the photo
  cannot separate them because it shows no far-side rim edge. The far wall faces the camera and darkens smoothly
  from the rim to the floor corner, so that sector's strongest edge (r 8.04 at the rim's height) is shading
  partway down the wall. The outermost runs dominate the ±X sectors (8.36 and 8.72 mm).
  - A chamfer or round of about 0.3 mm on the field's top edge, beyond D1's .005 in. limit.
  - The field about 0.25 mm off center toward the camera. A free-center fit puts it 0.23 mm toward −Y (rms
    1.35 → 1.22 px), and the recess would then be about 0.2 mm shallower than the far wall's 1.31 mm.

  Neither is modeled.
- **The runs' 1.4° tilt** against the lead line on the photo. It cannot be separated from the camera's turn
  about the axis with one view, so it is not modeled.
- **Hypothesis (low confidence): the photographed unit may carry the 14-run element under a narrower rim.**
  The leads at ±9.95 mm sit where a 14-run element's outer runs would be (±9.91 mm), so the two outer runs
  could be hidden under the rim.

These go to HeatWave as quote questions in `part.yaml` (`open_questions`). They include one more: D1's
parts list names the items 102760-01 and -02, while HeatWave's page and the 101275 family table say 102746.

## Reproduce

```bash
D=cad/library/heatwave-labs/102746          # Python 3.12, CadQuery 2.8, OpenCV, SciPy, shapely; torch and transformers for p1_segment
python $D/recon/fetch_sources.py            # D1, P1 and the rest into /tmp (never committed)
python $D/recon/p1_calib.py && python $D/recon/p1_refine.py
python $D/recon/p1_mc.py --n 40 --seed 1 --procs 4
python $D/recon/p1_rectify.py && python $D/recon/p1_segment.py
python $D/recon/p1_field_edge.py             # the near-rim residual by sector
python $D/recon/p1_stem_profile.py           # the stem's diameter, and its front where a groove would be
python $D/build.py                          # 58 checks, exit 1 on a failure
xvfb-run -a -s "-screen 0 1920x1080x24" python $D/recon/p1_validate.py
xvfb-run -a -s "-screen 0 1920x1080x24" python $D/recon/d1_validate.py
python $D/build.py --export $D/out
xvfb-run -a -s "-screen 0 1920x1080x24" python $D/render.py --turntable /tmp/turntable.mp4
```

`p1_sil.py` (silhouette only) and `p1_fit.py` (the edge fit that `p1_calib.py` builds on) are the earlier
passes, kept for the record. The turntable is the unlisted clip
[`KuoY8nzxfBE`](https://www.youtube.com/watch?v=KuoY8nzxfBE), for the playlist "Autonomous CNT growth
instrument: design progression".
