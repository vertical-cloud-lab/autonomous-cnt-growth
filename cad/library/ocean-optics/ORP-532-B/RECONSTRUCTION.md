# ORP-532-B Raman probe and ORP-LWD-47 barrel: reconstruction record

Ocean Optics publishes no CAD for the probe, but its sampling-accessories page links dimensioned
customer drawings as vector PDFs: `CD_ORP-XXX` for the probe and `CD_ORP-LWD-47` for the barrel. The
model is built from those drawings, edge by edge. Ocean's product photos and two of its tutorial
videos then do two jobs. They check the drawings, and they measure what the drawings leave out: the FC/PC
plugs and armored cables of the -B fiber set, the engraving, the kit label and the shaft's window.
The general guide is [`../../RECONSTRUCTION.md`](../../RECONSTRUCTION.md); the sources, with URLs and
timestamps, are in [`recon/sources.yaml`](recon/sources.yaml); every number below is in
[`part.yaml`](part.yaml), which [`recon/write_part_yaml.py`](recon/write_part_yaml.py) writes from
`build.py` and the fit outputs.

![render](render.png)

Turntable: [`turntable.gif`](turntable.gif) (the still and the turntable show the final geometry). Clip
(unlisted): https://www.youtube.com/watch?v=TCz0WtCuGBs. It is an earlier render (c015ea4), made before the plug
details were fitted: it shows 40 knurl flutes, a 1.3 mm armor pitch, an 18 mm nut and Ø4.0 cables.

## Method

1. **Drawings** ([`recon/measure_drawings.py`](recon/measure_drawings.py)). The PDFs are SolidWorks
   vector output at 1.5:1 and 1:1, so every edge is read from its path coordinates to about 0.02 mm and
   checked against the printed dimensions (117.331, 66.530, 50.801, 23.238, 14.738, 9.525; 98.370, 25.400,
   28.575, 11.113). This gives the body's single 10.02 mm chamfer, R2 fillets and R0.5 edge breaks, the
   cover seam, the shaft axis 4.86 mm off center, the boss, the FC receptacles, and the LWD-47 profile.
   The drawing's two shaded isometrics are raster images. Registered to the model as orthographic views
   ([`recon/drawing_bottom_view.py`](recon/drawing_bottom_view.py)), the first is a view from above (IoU
   0.986) and the second a view from below on the chamfered side (IoU 0.982; the other readings score
   0.67 or less). That view shows two flush screws in the bottom cover, at the top screws' X and Z to
   0.13 mm, so the model has four screws.
2. **Silhouettes.** P1, P2 and P4 are cut-outs with an alpha channel (P1 and P2 use their own alpha; P4
   uses Ocean's cut-out); for P3 and the video frames, SAM 2.1 (hiera-large, CPU, box and point prompts).
   Video frames were fetched through the lab Pi (exit network BYU) and kept in `/tmp`. **There are two
   product photographs, not four:** P2 is P1 at 0.400 scale, and P4 is P3 at 1.122 (SIFT similarity,
   0.30 and 0.55 px rms, in `recon/plug_detail.json`). P2 is therefore a resolution check, not an
   independent view; the independent views are P1, P3 and the video frames, with P5 (a small side-on
   photo in the brochure) as a check that needs no camera.
3. **Cameras** ([`recon/fit_views.py`](recon/fit_views.py), [`recon/contour.py`](recon/contour.py)).
   Each camera is a pinhole with the principal point at the image center and no distortion. Pose and focal
   length f come from keypoints or a look-at start, then a coarse IoU search, then **contour least
   squares**. The contour generators of the drawn model are sampled every 1.5 px, only samples on the
   visible outer boundary are kept, and each contributes its signed distance to the photo's silhouette,
   with a soft-L1 loss. f is profiled from −50 % to +50 % with the pose re-solved at each value. Image
   regions the model does not contain (cables beyond the plugs, the plugs themselves during
   calibration) are excluded.
4. **Measurements in the calibrated views**:
   - [`recon/plug_profile.py`](recon/plug_profile.py): radius profiles along each plug axis, read from the
     outer limb. The two plugs are the same part, so r_exc + r_col cancels a shared pose error. A blurred
     step model then gives the diameters. Its step positions average the two plugs, which sit 3.6 mm
     apart in P1, so the steps come from each plug's own profile instead (next item). The sum also
     assumes the two cables drift sideways alike, which they don't, so the cable diameter comes from
     `armor_check.py` (below).
   - [`recon/plug_detail.py`](recon/plug_detail.py): every P1 pixel on the plugs is back-projected onto the
     model's stepped plug surfaces (ray-cylinder intersections, the other plug and the body as occluders)
     and unwrapped to (z, θ). Periodograms of the unwrapped intensity give the knurl's flute count and
     extent and the armor's pitch. Dark blobs give the sleeve holes. The step model fitted to each plug's
     own profile gives its step positions, fitted in a window around each step with a sloped level on
     each side (`local_steps`); the sleeve's taper is a linear ramp blurred like the same plug's nut step
     (`taper_fit`). As a closed-loop check, the same analyses run on the model's render
     through P1's camera return 31 flutes (model 30) and a 2.45 mm pitch (model 2.45). The armor window
     starts 1.4 mm behind the armor; one that reaches into the taper reads the render's pitch 2 % long.
   - [`recon/armor_check.py`](recon/armor_check.py): each cable's diameter between its own two outlines,
     where it has white background on both sides (z −103 to −122). The gray level is sampled across the
     cable and averaged over ±0.6 mm along it. The edges are the 50 % crossings, the width is corrected
     for the cable's bend (6° and 13° off the plug axis) and scaled by the model cylinder's projected width
     at the same z. (f/d at the axis point is 8 % short there, because the cables sit 22° off the optical
     axis.) P1 gives 4.93 (excitation, 29 positions) and 4.89 (collection, 14). The model's own render
     reads its Ø5.0 as 5.04 and 5.05, and the earlier Ø4.0 as 4.03 and 4.04, so the photo gives
     4.87 ± 0.15. That matches the 5.0 mm stainless-steel BX in Ocean's jacket table. The script also
     tests helix against rings from the ridge notches on the two outlines (in phase for rings, half a
     pitch apart for a helix). P1's notches are under 0.3 px, so the test is not resolved.
   - [`recon/side_residuals.py`](recon/side_residuals.py): signed residuals along each body edge test the
     drawing's width and length against the product sheet. The test is weak:
     [`recon/closed_loop_width.py`](recon/closed_loop_width.py) renders a body of known width through
     P1's and V2's cameras, re-fits the camera with the drawn model as for the photographs, and reads the
     width back. The drawn 23.238 reads 23.225 (P1) and 23.249 (V2), but a 24.4 mm body reads only 23.48
     and 23.43. A re-fitted camera absorbs 78 % (P1) and 84.5 % (V2) of a width change (sensitivity 0.221
     and 0.155). For the length the views differ: V2, with f fixed at VGGT's value, keeps 65 % of a change
     (a 57.2 mm body reads 56.11), while P1, with f free, keeps 6.5 %.
   - Back-projection onto the top face for the engraving (P1, top-hat filtered, mapped at 0.1 mm; the
     marking positions were read off the map by eye) and the kit label's four corners, picked in V2
     ([`recon/top_face_map.py`](recon/top_face_map.py)).
   - A radial intensity profile on the shaft's tip plane for the window
     ([`recon/window_profile.py`](recon/window_profile.py)). Its recess comes from the bore's
     far wall, which P1 sees as a dark band between the tip face and the window: 8.45 px along the
     projected axis, at 17.7 px per mm of depth, so 0.48 mm
     ([`recon/window_recess.py`](recon/window_recess.py)).
5. **Cross-checks.** VGGT-1B on five frames per video estimates the video focal lengths. P4 tests the
   principal-point assumption (P4 is the P3 photograph, scaled 1.122 and cropped differently;
   SIFT + RANSAC). Limb-to-limb readings of drawn diameters in the calibrated photos test
   the whole chain: the Ø9.525 shaft reads 9.463 (P1, −0.7 %) and 9.511 (P2, the same photograph, −0.1 %), and the Ø25.4
   barrel 25.62 (P3, +0.9 %). The photos therefore carry no edge bias at the 1 % level. The video frame
   V2 reads 9.29 ± 0.36 (−2.4 %), so V2 serves only as a check. The brochure's small side-on photo P5
   (391 x 88 px, 1.25 mm/px; [`recon/p5_side_check.py`](recon/p5_side_check.py)) needs no camera: with the
   body's drawn length as the scale, the shaft reads 49.1 (drawn 50.8), and the far plug's knurl ends
   18.7 mm behind the rear face (model 18.0) and its nut steps onto the sleeve at 20.0 (model 20.1).
6. **Side-by-sides** ([`recon/sidebyside.py`](recon/sidebyside.py)) render the model through each fitted
   camera next to the reference. They stay in `/tmp`, because the references are Ocean's images.

## Reference views

The reprojection error is the silhouette's: the mean and 90th-percentile boundary distance, and the
RMS of the contour residuals. Keypoint RMS is given where keypoints were picked as measurements. In V1
and V2 the keypoints were rough starting points, weight 0.05.

| View | What | f (px) | f range | IoU | Boundary mean / p90 (px) | Contour RMS (px) | Keypoints (px) | Used for |
|---|---|---|---|---|---|---|---|---|
| P1 | product-sheet photo, 1419 x 935 | 1612 | peak 1602; IoU drops 0.006 at ±5 %; keypoints alone 1384 ± 63 | 0.986 | 1.07 / 2.0 | 2.60 | 5 points: 1.78 alone, 6.0 after | calibration, width and length, plugs, engraving, window |
| P2 | series-page photo, 1024 x 576: P1 at 0.400 scale | 637 (1592 in P1 px) | 606 to 637 | 0.984 | 0.44 / 1.0 | 1.13 | 5 points: 1.44 alone, 4.1 after | resolution check only |
| P3 | LWD-47 photo, 1024 x 576 | 546 | 464 to 600 | 0.972 | 1.24 / 2.8 | 1.46 | none | LWD-47 configuration, barrel diameter check |
| P4 | P3 recropped (x1.122), Ocean's mask | 736 (656 in P3 px) | 674 to 784 | 0.969 | 1.43 / 2.8 | 1.80 | 8 mapped from P3's camera (not independent): 0.52 alone, 3.2 after | principal-point test |
| P4, P3's principal point | as above | 629 (561 in P3 px) | 581 to 708 | 0.970 | 1.40 / 2.8 | 1.77 | same 8: 0.03 alone, 1.4 after | mask test: Ocean's cut-out vs P3's SAM 2 mask, +2.7 % in f |
| V2 0:06.5 | video frame, 1920 x 1080 | 1836 (VGGT); 1663 free | IoU flat over 1600 to 2740 | 0.973 (0.971 free) | 1.28 / 2.2 | 4.7 (median 0.8) | 4 rough starts | plugs (check), kit label, width and length |
| V1 0:22.5 | video frame, 1920 x 1080 | 1898 (VGGT); free fit runs to orthographic | none | 0.896 (0.948 free) | 4.85 / 10.8 | 6.3 (median 3.9) | 4 rough starts | not used: no dimension taken |

The cameras were fitted before the plug corrections (nut 16.0, was 18.0; taper 3.4; armor from z = −101.9;
cables Ø5.0, was Ø4.0). Scored on the final geometry with the same cameras
([`recon/rescore_views.py`](recon/rescore_views.py)), every view keeps its IoU to within 0.0002: P1, P2
and the video frames hide the plugs, and P3 and P4 exclude them. Refitting P3 and P4 after the nut correction moved f by at most 0.6 % and IoU by less
than 0.001, so the stored fits were kept.

**Intrinsics.** VGGT gives 1868 px for V2 (five frames, spread 88) and 1898 px for V1 (spread 71), a
horizontal field of view of 54°. V2's silhouette IoU profile peaks at 1852 px, in agreement. In the
product photos, f can't be separated from the principal point. P4 fitted about its own center gives
f = 656 px in P3 pixels; P4 with P3's center gives 561; P3 gives 546. IoU is 0.969 to 0.972 every time.
An 88 px shift of the principal point moves f by 17 %. With the principal point held consistent, the
two masks (Ocean's cut-out, SAM 2) differ by 2.7 % in f. P1 and P2 show the opposite case: the same
photograph, fitted with principal points 58 and 56 px apart (in P1 pixels), gives f within 1.2 %.
Single-image VGGT ([`recon/intrinsics_checks.py`](recon/intrinsics_checks.py)) agrees for P1 (1573 px;
the silhouette fits as well there, IoU 0.9851 against 0.9857) but not for P3. There it gives 1133 px (P4:
1174 in P3 pixels), and the fit at that f drops to IoU 0.926. P3's principal point and aspect were also
tested: the image center and the photo as delivered fit best. VGGT returns about 48.6° for both cut-outs,
which looks like its prior, so it is a weak check here. P3's f stays uncertain, but it changes no
dimension of the model: P3 only checks the LWD-47's drawn geometry. Distortion isn't modeled.

## Fitted dimensions

Values are in mm. "Drawn" means Ocean's drawing; the model keeps every printed dimension exactly.

| Dimension | Drawn | Photos | Model | ± | Note |
|---|---|---|---|---|---|
| body width | 23.238 | read as P1 23.28, V2 23.16 (P2 23.29); corrected for the test's sensitivity, P1 23.5 and V2 22.7, so 23.1 ± 0.4 | 23.238 | drawn | The photos are consistent with the drawing and put the product sheet's 0.96 in. (24.4) about 3σ away. They don't rule it out on their own: the width rests on Ocean's drawing. P3 (about 3 px/mm) reads 22.47 and is left out. |
| body length (no boss) | 54.00 | read as V2 53.78, P1 53.91 (P2 53.91); corrected for V2's sensitivity (0.65), 53.6 ± 0.2 | 54.00 | drawn | The product sheet's 2.25 in. (57.2) is ruled out: V2 would read 56.10. P1's reading carries little weight (sensitivity 0.07). P3 reads 53.50. |
| body height | 14.738 | not testable | 14.738 | exact | Top and bottom edges are rarely on the silhouette. |
| shaft diameter | 9.525 | P1 9.463, P2 9.511 (V2 9.29; 9.21 with f free) | 9.525 | exact | method check |
| LWD-47 barrel diameter | 25.400 | P3 25.621 | 25.400 | exact | method check |
| FC plug knurled grip diameter | none | P1 8.50, V2 8.59 (P2 8.27) | 8.49 | 0.16 (1.9 %) | Includes P1's focal length: ±5 % in f moves the grip ∓0.21. |
| FC nut length, receptacle neck to the step | none | each plug's own profile in P1, local fit: collection step at z = −78.55 (P2 −78.97), excitation −82.18; P5 −78.5 | 16.0 | 0.5 | Modeled seated, as the collection plug. In P1 the excitation nut sits 3.6 mm further back, like its knurl: it is nearly unscrewed (the thread is 3.74 long). |
| nut's plain front band, length | none | P1 collection: knurl ends at z = −67.0 | 4.4 | 0.5 | The band's diameter (9.3) is still estimated. |
| knurl length | none | P1: collection z = −76.5 to −67.0, excitation −80 to −71 | 9.5 | 0.7 | Between the two chamfer highlights. |
| plain ring behind the knurl | none | P1: 2.05 (collection), 2.2 (excitation); P5 1.2 at 1.25 mm/px | 2.1 | 0.5 | Nut length less band and knurl. |
| knurl flute count | none | P1: 30 on the collection nut (29 to 32 per 0.5 mm slice); the excitation nut gives 28 to 32 from two or three slices | 30 | 2 | The earlier estimate was 40. |
| plug sleeve diameter | none | P1 6.75 (P2 6.85) | 6.76 | 0.12 (1.8 %) | The video unit's sleeve is hexagonal; its projected width in V2 is 6.68. |
| sleeve length with taper | none | P1 collection: nut step −78.55 to the armor at −101.89 (taper fit) | 23.3 | 1.0 | The excitation's armor starts about 2.9 mm further back while its hole is level with the collection's: its connector body is about 3 mm longer at the rear. P5 reads 18.7 between step centers (P1 21.6). |
| sleeve taper length | none | P1 collection: 3.39 ± 0.29, a linear ramp blurred like the same plug's nut step | 3.4 | 1.0 | The rms is within 5 % of its minimum from 2.5 to 4.5. The excitation plug's step blur is too wide to tell. |
| sleeve hole | none | P1: z = −93.44 at 73° (collection), −93.35 at 171° (excitation); dark spots 1.2 and 2.0 long | Ø1.5, 14.9 behind the step | 0.5, 0.7 | 34.9 behind the body's rear face on both plugs. The angles are as photographed: the sleeves turn with the cables. |
| armored cable diameter | 5.0 (Ocean's jacket table, stainless-steel BX) | P1, each cable's own outlines: 4.93, 4.89; 4.87 after the closed loop | 5.0 | 0.15 (3 %) | Was 4.00, from the summed outer outlines (P1 4.00, P2 4.17). That sum cancels only a sideways drift common to both cables, and near the boots the excitation cable sits 0.6 mm inward and the collection cable 0.3 mm. |
| armor pitch | none | P1, unwrapped at Ø5.0: 2.38 (collection), 2.55 (excitation) | 2.45 | 0.2 | Two crests per pitch, as in interlocked BX armor; at some angles the half period (1.2) dominates. The earlier estimate of 1.3 was the crest spacing. The video unit's armor reads 2.0 (below). |
| kit label (video unit) | none | V2: X −13.9 to 4.9, Z −57.2 to −14.0 | 43.2 x 18.8 | 0.3 | It ends where the chamfer starts and covers the engraving and both screws. |
| engraving | none | P1 map (part.yaml `fitted`) | `MARK_POS` | 0.3 | Fonts and the logo are stand-ins at the measured size and place. |
| shaft window diameter | none | P1: dark ring at r 3.08 on the tip plane (Ø6.15) | 6.2 | 0.3 | The tip's outer rise (r 4.40) lands on the drawn chamfer. |
| shaft window recess | none | P1: the bore's far wall, 8.45 px at 17.7 px/mm: 0.48 | 0.5 | 0.25 | Was 0.6 ± 0.4 (estimated). The near side also has a dark band at the bore's mouth, so part of the far band may be an edge break. |

**Two connector sets.** The unit in Ocean's 2026 video (V2, SN ORP-000145) carries different fiber
connectors from the unit in the product photographs. Its sleeves are hexagonal: flat facets and lengthwise
edges show at 0:06.5 and 0:09.0, and no hole is visible. Its armor is finer, with a 2.0 mm period in V2
(the same analysis gives 2.38 and 2.55 in P1). The model follows the product photographs. Which set a new
unit ships with is not known. The envelope is the same either way, within the sleeve's 6.7 to 6.9 mm width.

Against the guide's targets: the envelope and mating features (body, boss, M7 seat, shaft, receptacles,
barrel, collar) are Ocean's drawn values. The photos are consistent with them, the drawn diameters to
1 % (shaft, barrel), the body's width only to ±0.4 mm (the closed-loop test). Of the visible features
that are not drawn, the plug grip and sleeve meet the 2 % target, counting P1's ±3 % focal-length
uncertainty ([`recon/plug_f_sensitivity.py`](recon/plug_f_sensitivity.py)). The knurl, the band length,
the armor pitch, the plain ring, the taper and the holes are now measured, to between 5 and 30 %. The
armor diameter is Ocean's 5.0 mm jacket, which P1 confirms to 3 %; the estimates below don't meet the
target.

## What the evidence pins down, and what is still guessed

**Pinned down:**
- Everything on the two drawings.
- The body's size, from Ocean's dimensioned drawing. The video frame V2 confirms the length (53.6 ± 0.2
  against 54.0 drawn, and the sheet's 57.2 would read 56.1). The photos constrain the width only to
  23.1 ± 0.4 mm once the closed-loop sensitivity is applied, which puts the sheet's 24.4 about 3σ away.
- Fiber assignment: EXCITATION is on the chamfered side (X = −10.36) and COLLECTION on the straight side
  (X = +0.64). Both are engraved in P1.
- Plug diameters, and each plug's step from the nut to the sleeve. The cable diameter: Ocean's 5.0 mm
  stainless-steel BX jacket, which P1 reads as 4.87 ± 0.15 between each cable's own outlines.
- The nut's layout: front band 4.4, knurl 9.5 with 30 flutes, then a 2.1 mm plain ring (16.0 in all). The
  armor pitch is 2.45, with two crests per pitch, and each sleeve has a hole 14.9 mm behind the step.
- Engraving layout; the kit label's place and size; the window bore and its recess (0.5 ± 0.25).
- The bottom cover's two screws, from the drawing's view from below.
- The video focal length (VGGT and the silhouette agree).

**Still guessed** (EST in `build.py`):
- The diameter of the nut's front band (9.3). Its limb is hidden by the body or the other plug in every
  view; the M8 thread forces Ø ≥ 9.0.
- Whether the 2.1 mm plain ring behind the knurl belongs to the nut or to the connector body.
- The armor's ridges, drawn as rings (a main groove and an interlock lip). BX armor is a helically wound
  strip, so the real ridges form a helix, of unknown hand: P1's outline notches (under 0.3 px) are too
  shallow to show a helix's half-pitch offset between the two outlines.
- LWD-47 lens recess (3.0 ± 2). P3 shows the bore wall, but its bottom edge doesn't resolve: six picks
  along it give 1.25 to 12.27 mm, falling steadily from pick to pick
  ([`recon/lwd_bore_picks.py`](recon/lwd_bore_picks.py)).
- Fonts and the logo.
- Cable route and minimum bend radius (50; not published).
- Whether the 47 mm working distance is measured from the barrel's front face. The drawing's text layer
  holds dimensions only, and the lens-barrel page and both brochures (Oct 2025, Feb 2026) give "47 mm,
  20 to 100 mm available" with no reference face.
- Which connector set a new unit ships with (see "Two connector sets").

**What didn't work** (kept for the record):
- A joint contour fit of the plug sizes: the plugs overlap, and the cables bend, so the fit ran to its
  bounds.
- A free-scale test of the body: scale is degenerate with pose and f, so the views scatter by ±5 %.
- A step model with flat levels for each plug's own profile. The collection sleeve's profile slopes (r 4.08
  to 3.77 over 15 mm), which pulled that plug's step 2 mm back (z −80.56, with a 2.88 mm blur) and made
  the nut 18.0 long with a 4.0 mm plain ring. Local fits with sloped levels put the step at −78.55 (blur
  1.24), 2.05 behind the knurl, like the excitation plug's 2.2; P5 agrees. Kept in `plug_detail.json`.
- The cable diameter from the summed outer outlines (4.00, P2 4.17). That cancels a pose error shared by
  the two plugs, but the cables bend independently once they leave the boots. Each cable measured
  between its own two outlines reads 4.9 (`armor_check.py`).
- Telling a helix from rings on the lit face ([`recon/helix_stripes.py`](recon/helix_stripes.py)).
  Unwrapped at the plug axis, the photo's ridge lines drift by 4.1 mm across the excitation cable's
  visible arc (137°), where a helix would give 0.9, and by 0.9 mm on the collection cable (a helix: 0.7).
  The model's own rings, rendered through the same camera, drift by 0.7 to 0.9 mm in a linear fit, about
  a helix's amount. The cable's bend, the lighting and the ridge profile all shift the stripes, so only
  the outline test is free of them, and it doesn't resolve. (The run at the earlier Ø4.0 gave 3.5 mm.)

The first two are recorded in `recon/fit_dims.json`; the plug profiles and the edge residuals replaced
them.

## Frame and datums

The frame is: +Z along the optical axis toward the sample; the origin on the axis at the boss's front
face (the M7 x 0.5 seat); +Y toward the engraved top face; +X toward the straight side. **The previous
revision put the origin at the shaft's front, so old coordinates move by +50.80 mm in Z.** The datums,
from `build.DATUMS`:

| Datum | Value |
|---|---|
| `focus` (LWD-47) | (0, 0, 145.37) |
| `focus_standard` | (0, 0, 57.80) |
| `shaft` | origin, M7 seat |
| `lwd_barrel` | Ø25.400 clamping surface, rear face at z = 31.98 (a Ø9.52 stalk runs from the boss to it) |
| `lwd_collar_rear` | Ø28.575 shoulder at z = 77.06, an axial stop for a 1 in. bore |
| `lwd_front` | z = 98.37 |
| `body_top`, `body_bottom` | top and bottom faces |
| `fiber_excitation`, `fiber_collection` | receptacle ends at z = −66.53 |

## Hand-offs for integration (not edited here)

- **BOM C22b** ([`design/in-situ/bom.csv`](../../../../design/in-situ/bom.csv) line 31, rolled up to
  `bom/bom.csv` line 174). Replace "body 57.2 x 24.4 x 14.7 mm, shaft 9.5 x 50.8 mm" with "body 54.0 x
  23.24 x 14.74 mm plus a Ø9.5 x 4.5 mm boss, axis 4.86 mm off center toward the straight side". Replace
  the barrel with "ORP-LWD-47 in place of the 2 in. shaft: Ø9.52 x 32.0 mm stalk, Ø25.4 barrel to 98.4 mm
  from the boss, Ø28.575 x 11.1 mm collar 10.2 mm behind its front, focus 145.4 mm from the boss". The
  fibers' armor is Ø5.0 (stainless-steel BX), which routing and strain relief need; the row doesn't say
  so yet. Then run `python bom/rollup.py`.
- **Manual downloads.** [`cad/library/MANUAL_DOWNLOADS.md`](../../MANUAL_DOWNLOADS.md) line 194 asks for
  the LWD-47 drawing. It is public:
  https://www.oceanoptics.com/wp-content/uploads/2026/05/CD_ORP-LWD-47.pdf
- **Geometry sources.** [`design/integrated/fidelity/geometry_sources.py`](../../../../design/integrated/fidelity/geometry_sources.py)
  line 127 and [`design/in-situ/cad/FIDELITY.md`](../../../../design/in-situ/cad/FIDELITY.md) line 81:
  "product sheet; LWD barrel assumed" becomes "Ocean drawings CD_ORP-XXX and CD_ORP-LWD-47, plus
  calibrated photo fits".
- **Frame.** Nothing in `design/` imports this part's `DATUMS` (checked 2026-12-10). Any placement that
  used the old origin or `focus` (0, 0, 57.0) must move.
- **Space claim.**
  - The assembly runs 200.3 mm from where the armor leaves the plugs (z = −101.9) to the barrel's
    front, and 247.3 mm to the focus.
  - Behind the body's rear face, the plugs take 43.4 mm. The excitation plug in P1 reaches about
    46.3 mm: its connector body is about 3 mm longer at the rear. Allow a 50 mm bend radius (not
    published) for the two Ø5.0 armored cables, which exit along −Z at X = −10.36 and +0.64: about 93 mm
    to the cable's centerline, 96 mm at its outside (96 and 99 mm for the excitation cable). The cables
    were Ø4.0 before 2026-12-10.
- **Mounting and viewport.**
  - Clamp on the Ø25.4 barrel: 44.1 mm of length between the rear chamfer (z = 32.98) and the collar
    (z = 77.06).
  - The collar's rear shoulder is the axial stop.
  - The barrel's front sits 47 mm from the focus, so the re-entrant viewport (C22b's note: about
    30 to 40 mm above the substrate) must fit between the barrel's front and the substrate. If the
    collar goes inside the re-entrant tube, the tube must clear Ø28.6.

## Files

| File | What it is |
|---|---|
| `build.py` | The model: `build()`, `parts()`, `P` with per-parameter source and uncertainty, `DATUMS` |
| `part.yaml` | The record, generated |
| `render.png` | Still render |
| `turntable.gif` | Turntable |
| `recon/sources.yaml` | Every source |
| `recon/dimension_checks.yaml` | The drawing and spec-table dimensions that `cad/library/check_dimensions.py` checks (copied into `part.yaml`) |
| `recon/drawing_measurements.json` | Edges read from the drawings |
| `recon/views.yaml` | View configuration. Images live in `/tmp`; only the URL is committed |
| `recon/fit_report.json` | Per-view cameras and scores |
| `recon/plug_profile.json` | Plug radius profiles and step fits |
| `recon/plug_detail.py`, `.json` | Knurl, band, armor pitch, sleeve holes, per-plug steps; the same-photograph tests |
| `recon/armor_check.py`, `.json` | Each cable's diameter between its own outlines, with the closed loop; the helix test |
| `recon/window_recess.py`, `.json` | The shaft window's recess, from the bore's far wall in P1 |
| `recon/side_residuals.json` | Width and length test |
| `recon/closed_loop_width.py`, `.json` | The width and length tests' sensitivity, from bodies of known size |
| `recon/plug_f_sensitivity.py`, `.json` | Plug diameters with P1's camera at f x 0.95, 1.00, 1.05 |
| `recon/vggt_intrinsics.json` | Focal lengths from VGGT: the videos, and single product photos |
| `recon/intrinsics_checks.py`, `.json` | P1 and P3 at VGGT's f; P3's principal point and aspect |
| `recon/p5_side_check.py`, `.json` | The brochure's side-on photo P5: proportions and the plug layout, no camera fit |
| `recon/rescore_views.py`, `.json` | Every stored camera scored on the final geometry |
| `recon/top_face_map.py`, `.json` | The engraving map (P1, written to `/tmp` only) and the kit label's corners (V2) on the top face |
| `recon/lwd_bore_picks.py`, `.json` | The LWD-47 lens recess tried from P3's bore wall (not resolved) |
| `recon/helix_stripes.py`, `.json` | The face-stripe helix test (photo and the model's rings, through P1's camera) |
| `recon/window_profile.py`, `.json` | The shaft window's diameter, from the tip plane's radial profile in P1 |
| `recon/shaft_check.py`, `.json` | Method check: the shaft and the LWD-47 barrel read limb to limb in the stored cameras |
| `recon/drawing_bottom_view.py`, `.json` | Which faces the drawing's isometrics show; the bottom cover's screws |
| `recon/fit_dims.json` | The abandoned attempts |
| `recon/youtube.json` | The clip |

To rebuild the renders:

```bash
xvfb-run -a python recon/render.py still render.png --view iso --zoom 1.6
xvfb-run -a python recon/render.py clip /tmp/orp_clip.mp4 --gif turntable.gif
gifsicle -O3 --lossy=60 -b turntable.gif   # to about 3 MB
```

**Reproducing the record.** Checked from a clean checkout of 7dc7484, with the views' images and Ocean's
PDFs in `/tmp` (their URLs are in `recon/views.yaml` and `recon/sources.yaml`):

- `build.py` builds both configurations as valid solids, and `recon/write_part_yaml.py` rewrites
  `part.yaml` byte for byte.
- These rewrite their json byte for byte: `measure_drawings.py`, `drawing_bottom_view.py` (with
  `CD_ORP-XXX.pdf`), `p5_side_check.py` (with the Oct 2025 brochure), `plug_profile.py`, `plug_detail.py`,
  `side_residuals.py`, `armor_check.py`, `window_recess.py` and `rescore_views.py`. Four checks that had
  run from scratch scripts are now in the tree: `recon/shaft_check.py` reproduces the shaft readings
  exactly, and P3's barrel reads 25.621 in the stored camera (25.627 before the 16:16 re-fit of every
  view); `recon/top_face_map.py` reproduces the kit label's corners exactly and redraws the engraving map;
  `recon/lwd_bore_picks.py` reproduces the bore picks' 1.25 to 12.27 mm; `recon/window_profile.py` puts
  the window's dark ring at r 3.08 (the scratch run's printout was read as 3.05; the model's Ø6.2 ± 0.3
  holds).
- The three fit-based tests (`intrinsics_checks.py`, `plug_f_sensitivity.py`, `closed_loop_width.py --all`)
  had been run before the model's last changes (nut length, sleeve taper, armor, bottom screws, cables,
  recess). Re-run on the final model, their results move by at most 0.03 mm and 0.001 in IoU, and no
  fitted dimension changes. The quoted numbers that changed: P1 and P3 at VGGT's f (IoU 0.9856 to 0.9851,
  0.925 to 0.926), P1's share of a length change (7 % to 6.5 %), V2's reading of a 57.2 mm body (56.10 to
  56.11) and V2's width sensitivity (0.156 to 0.155). The fits are deterministic: two runs of
  `plug_f_sensitivity.py` give the same file.
- Not re-run: `fit_views.py` (the stored cameras, which `rescore_views.py` scores on the final model),
  `vggt_intrinsics.py`, `segment_sam2.py` and `fit_dims.py` (the abandoned attempts).
- The face-stripe helix test, also run from a scratch script, is now `recon/helix_stripes.py`. It
  reproduces the photo's drift at the earlier Ø4.0 unwrap (3.46 mm) and was re-run at Ø5.0 (4.09 mm),
  where the model's rings drift by about a helix's amount too.
