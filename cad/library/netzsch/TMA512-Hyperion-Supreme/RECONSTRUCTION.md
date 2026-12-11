# TMA 512 Hyperion Supreme: how the reconstruction was made

NETZSCH publishes no CAD, drawing or site-preparation sheet for the TMA 512. The only published size is
600 x 600 x 650 mm (W x D x H), 86 kg, in NETZSCH Japan's July 2026 TMA brochure (S3 p.25). This model
is fitted to two brochure renders and four frames from two NETZSCH videos, with the published width
and depth as its scale. Sources, every fitted number, the cameras and the datums are in
[`part.yaml`](part.yaml), which `fit/make_part_yaml.py` regenerates from the fit outputs (and copies the
published-dimension checks from `fit/dimension_checks.yaml`; the published height fails them, see the
height conflict). No NETZSCH
image or video frame is in this repository: renders are cited by brochure page and image xref, frames by
URL and timestamp.

## Method

1. **Sources** (`part.yaml` `sources`). The English and German brochures, the specification sheet and
   the Japanese TMA brochure come from NETZSCH's site. Two NETZSCH YouTube videos were fetched through
   the lab Pi, because YouTube blocks the runner: S5
   [vyrlophdTXE](https://www.youtube.com/watch?v=vyrlophdTXE) and S6
   [voRa1muFE5o](https://www.youtube.com/watch?v=voRa1muFE5o). Three more NETZSCH videos came later:
   two on H2Secure for an STA (S8, S9) and the Summer 2025 Tech Talk (S10, the TMA 512 from 19:20).
   Frames were picked by sharpness and view angle and kept in `/tmp`.
2. **Cameras.** Each reference view gets its own pinhole camera, with its principal point at the image
   center. The focal length and pose are solved for every view; on the two video frames a single radial
   term k1 is solved as well (it was significant only on V7). These are the intrinsics in the table
   below. Video frames have no EXIF data, and the zoom changes between shots, so no two frames share
   intrinsics.
3. **Joint fit** (`fit/fit.py`, observations in `fit/landmarks.yaml`). About 60 dimensions and the four
   cameras are solved together by weighted least squares (scipy `least_squares`). The data are 183
   hand-measured image features, read with the scanline tool `fit/measure.py` at ±1 px:
   - corner and edge points;
   - edge lines (the distance from a point to a projected 3D edge);
   - cylinder limbs;
   - one-sided bounds on features hidden behind something. In V1, for example, the hoist tower must stay
     hidden behind the furnace.

   Weak priors come from a first reading of the sources (frozen in `PRIOR_CENTER`, so a rerun does not
   count the fit twice). The published W and D enter as 600 ± 5 mm. The fit returns W 598.4 ± 4.8 and
   D 599.5 ± 4.9, and the model then uses 600 exactly. Over 163 degrees of freedom the normalized
   residual SD is 0.67, so the ±1 px measurement noise is, if anything, conservative. Each sd comes from
   the Jacobian at the solution.
4. **Silhouette check** (`fit/silhouette.py`). The CadQuery model is tessellated and projected through
   each fitted camera, including k1. It is compared with one of two masks: the alpha channel of the
   brochure render, or a SAM 2.1 (hiera-small, CPU) mask of the video frame, prompted with boxes and
   points and then hole-filled. Floor, cables and neighboring instruments are masked out of the
   comparison. The check reports the IoU and the mean and 95th-percentile outline distance.
5. **Raised state** (`fit/v9_hoist.py`). S5 at 0:09 shows the head lifted and the furnaces turned: the steel
   furnace is over the sample and the SiC furnace is parked behind it on the left. The joint fit models
   the closed state only, so this frame gets its own pose. `cv2.solvePnP` solves it from ten body
   landmarks over f = 1500 to 3000 px, because a near-planar front face does not pin the focal length.
   It yields the hoist travel, the lift column's diameter and x, and the parked furnace's axis. The
   swivel axis is then the point on the bisector that lands the steel furnace on the sample axis and
   best fits both observations.

   A silhouette of the model in that state (`fit/v9_silhouette.py`, against a SAM 2.1 mask of the
   frame) tests the kinematics. With the tower turning along with the furnaces, the IoU at f = 2000 px
   is 0.79: the turned tower fills sky left of the lift column, where the frame shows none. With the
   tower only lifted it is 0.88 (0.86 to 0.90 over f = 1500 to 3000 px). So the model lifts the tower
   with the furnaces but turns only the furnaces and their brackets. `fit/v9_furnace.py` measures the
   raised furnace itself, from its limbs and the edges of its rings (see below). It is a second
   SiC-type housing, not the render's steel furnace, so `build.py` has a third configuration, `video`:
   the unit in S5 and S10, whose second housing is the first one's parts turned by the swap about the
   swivel axis. The swap then puts that housing where the first one sits closed, its eccentric bore on
   the sample axis. With it, V9's IoU at f = 2000 px rises from 0.880 to 0.890, and above the deck from
   0.800 to 0.825. It is higher at every focal length tried. V7, which shows only the parked furnace's
   lower ring, cannot tell the two layouts apart (0.9731 and 0.9733); it now uses the `video` layout
   too. The real unit's caps differ from the render's as well (`fit/caps_video.py`). They are slotted
   stainless cylinders without the render's dark lid:
   - the SiC furnace's is Ø95.3 ± 1.4 × 57.0 ± 2.0 mm, with a dark knob (S5 7:50, S10 27:07, V9);
   - the second housing's is Ø75.3 ± 5.0 × 63.7 ± 4.0 mm (V9);
   - the render's is Ø111.6 × 79.3 mm, with its lid.

   With the real caps, V9's IoU is 0.904 at f = 2000 px (0.856 above the deck), and 0.87 to 0.92 over
   the focal lengths. In V9 the second housing's cap sits centered on it in x (1.5 ± 2.4 mm). From the
   front left, S5 7:50 and S10 see the SiC cap 8.5 and 9.6 mm left of its ring's center, which those
   views cannot resolve into a direction on the housing. The model centers both caps.

   S5 at 7:50 shows the SiC furnace raised over the sample, scaled by the furnace's ring:
   - the holder tube, Ø15 ± 1.5 mm, with its rim 40 ± 3 mm under the furnace's underside;
   - the pushrod's dark tip, about 6 mm above the rim;
   - a stainless neck, Ø28.2 x 25.4 ± 1 mm, under each furnace's bore.
6. **Gas connections and the H2Secure box** (`fit/v2_h2box.py`). No source shows the rear panel, but
   S1 p.9 says where two of the connections go. Hydrogen "is connected to the special H2 gas inlet on
   the rear of the TMA with integrated safety valves", and the "TMA exhaust gas flow is monitored for H2
   and O2 concentrations". The p.9 render shows how. A black controller with a touch screen (the
   H2Secure Box, labeled HYD 005) stands on the bench left of the TMA with a ZIROX H2/O2 sensor box on
   top. A tube runs from the sensor box to the left-side port. Projected through V2's fitted camera,
   the model's port lands on that tube's fitting, so the port is most likely the gas outlet. On the
   video unit (V7) the same port is closed by a KF blank in a wing-nut clamp whose ring measures
   54.8 ± 1.3 mm across (`fit/v7_port.py`), a KF25 clamp. Each box is
   fitted as a block (corner, yaw, W, D, H) to edge readings through the same camera. The controller
   stands on feet 14 mm tall in the render, so the fit runs at 8, 12 and 16 mm and carries the spread.
   - **Controller:** 269.2 ± 1.9 x 296.1 ± 10.6 x 209.4 ± 1.6 mm plus feet, edge RMS 0.74 px.
   - **Sensor box:** 158.3 ± 1.8 x 276.0 ± 17.7 x 121.0 ± 1.6 mm, edge RMS 0.30 px.
   - **Silhouette:** IoU 0.89 against the render's alpha mask in the box region.

   NETZSCH's STA H2Secure video (S8, 3:18) shows the same four-part set-up on the STA 509 Jupiter: a
   supply cabinet, a gas-path column with an arm over the furnace, monitoring, and the box. The
   Select's column cannot stand at the same place on a Supreme: the parked SiC furnace would overlap it
   by 610 cm³ when swapped. So the model shows the column on the Select only.
7. **Structure from motion** (parallel job; clouds and frames kept in `/tmp`). COLMAP 3.12 ran on 44
   frames of the V7 shot (S5 13:43.6 to 13:47.9 at 10 fps), with SIFT features, sequential matching and
   no masks. The move is almost a pure tilt: 12.7° of pitch, while the camera center moves only about
   2 % of the subject distance. The mapper therefore split the frames into five three-to-five-image
   models, and GLOMAP failed. The cameras were then solved with a custom bundle adjustment, first
   rotation-only, then with free camera centers, run through pycolmap's Ceres adjuster.
   - **Result:** all 44 frames registered, with 2948 points; mean reprojection error 0.33 px.
   - **Intrinsics:** one shared SIMPLE_RADIAL camera gives f = 2710.5 px and k1 = −0.13 with the
     principal point at the center. The rotation-only adjustment gives f = 2728 and k1 = −0.30. Freeing
     the principal point moves f to 2935 px at the same error, because a tilt cannot separate the two.
   - **VGGT-1B** (8 frames, CPU) agrees on the rotations to within 0.3° and predicts fx ≈ 2824 px. Its
     ratio of the front top edge to the white front face's height is 2.81 at 91.9°; the model's is
     2.87 (600 / 209.0).
   - **Depth:** the median triangulation angle is 0.21°, so the points smear by about ±20 % along the
     rays. The clouds are not used for any dimension.

   The landmark fit's V7 camera is f 3134 px, k1 −0.27, so the SfM focal length is 7 to 14 % lower.
   `fit/sfm_check.py` refits with an intrinsics prior on V7 in three variants: f only; f and k1 from
   the full adjustment; f and k1 from the rotation-only one. The joint residual SD rises from 0.67 to
   0.78, 0.82 and 0.88, and V7's RMS from 1.4 to 1.8 to 2.3 px. The landmark cameras are therefore
   kept. Each dimension's largest shift across the variants is carried as a systematic in its
   uncertainty (`sys_camera` in `part.yaml`).

   The same job found that the furnace head starts rising at 13:47.93, with the white tower and both
   furnaces moving together. `fit/lift_track.json` keeps the pixel tracks of the SiC furnace's ring
   label against the static guard ring: the head rises at 61 px/s (25.7 mm/s) until the shot dissolves
   at 13:56.3, and is still rising then. That is 214 ± 10 mm of lift.
8. **Model and checks** (`build.py`, `geom.py`). The body, plinth, feet, light bar, bezel, tilted
   screen, KF port, SiC furnace, steel furnace, furnace necks, measuring head, wire guard, hoist tower,
   base block, lift column, sample holder, sample container, pushrod, the H2Secure gas column, the
   H2Secure box with its sensor and tube are solids, each with its own name and color.
   The model has four states (closed, raised, swapped, raised and swapped) and three configurations:
   the Supreme as in the S1 p.1 render (SiC furnace and steel furnace), the Select with the arm over its
   cap, and `video`, the Supreme in NETZSCH's videos, with two SiC-type housings. `run_checks` runs 20
   checks, among them:
   - the published footprint;
   - the furnaces clearing each other and the tower;
   - the swivel axis inside the tower;
   - the steel furnace landing on the sample axis;
   - the swing at full lift, checked for interference in 11 steps against the guard, the base block,
     the measuring head, the holder, the lifted tower and the column;
   - the holder, the measuring head and the flange clearing each furnace when it is closed over them;
   - the raised furnace's neck clearing the pushrod tip (8.6 mm, the small gap seen at 7:50);
   - a vertical loading corridor over the holder with the furnaces turned part way (radius 37.9 mm at
     33°);
   - the H2Secure box clearing the instrument, closed and swapped, with its tube ending at the port;
   - for the `video` layout, the second housing landing where the first one sits closed, both
     housings clearing each other, the tower, the body and the holder in every state and through the
     swing at full lift, and the loading corridor (radius 36.4 mm at 32.8°).

   All 20 pass.

## Per-view results

| View | Source | Camera f (px), k1 | Azimuth, elevation | Observations | RMS (max) px | Silhouette reference | IoU | Mean outline distance |
|---|---|---|---|---|---|---|---|---|
| V1 | S1 p.1 render (Supreme) | 2859, 0.000 | 0.3°, 6.3° | 62 | 0.56 (1.78) | alpha mask | 0.962 | 6.9 px = 6.6 mm |
| V7 | S5 13:43.6 frame (Supreme, `video` layout) | 3134, -0.270 | -29.5°, 9.3° | 41 | 1.39 (4.51) | SAM 2.1 mask | 0.973 | 19.0 px = 8.2 mm |
| V2 | S1 p.9 render (Select + H2Secure) | 2304, 0.000 | -14.3°, 6.6° | 36 | 0.51 (1.88) | alpha mask | 0.957 | 3.0 px = 6.5 mm |
| V8 | S6 1:50.5 frame (Select) | 3707, 0.000 | -14.8°, 4.3° | 44 | 1.52 (8.00) | SAM 2.1 mask | 0.922 | 8.8 px = 13.1 mm |
| V9 | S5 0:09 frame (raised, swapped; `video` layout) | 1500 to 3000 (not pinned), 0 | front-on | 10 | 0.57 to 1.00 | SAM 2.1 mask | 0.87 to 0.92 (0.904 at f 2000; 0.880 with the render's layout) | 5.8 to 7.8 px = 14 to 19 mm |

The renders fit to about 0.5 px RMS and the video frames to 1.4 to 1.5 px. The worst residuals are the
front top edge (4.5 px) and the base block's back-left edge (2.9 px) in V7, and the bottom of the
Select furnace's lower ring (8.0 px) in V8. V8 has
the lowest IoU: the Select's H2Secure column and the cable bundle behind it are hard to separate in
the SAM mask. V9 (the raised frame) fits the body to 0.57 to 1.0 px RMS, depending on the focal length;
its pose comes from ten body landmarks alone, so it is not part of the joint fit. Its outline distance is
large in millimeters because the unit fills only 0.41 px/mm of that frame. What remains in V9 is the
hose between the furnaces, which the model does not have, and the unpinned focal length.

## Fitted dimensions (selection; all in `part.yaml`)

| Dimension | Feature | Value (mm) | 1σ fit | Camera systematic | 1σ total | Relative | Class (target) | Basis |
|---|---|---|---|---|---|---|---|---|
| `W` | body: body width (published 600; fitted free as a check) | 600.0 | (free fit 598.39 ± 7.7) | | 0 | exact ✓ | envelope (1 %) | published (S3), matched exactly |
| `D` | body: body depth (published 600; fitted free as a check) | 600.0 | (free fit 599.47 ± 7.64) | | 0 | exact ✓ | envelope (1 %) | published (S3), matched exactly |
| `Hb` | body: deck front edge (top of the front face) | 284.8 | 3.76 | 3.36 | 5.04 | 1.8 % ✗ | envelope (1 %) | data |
| `h_foot` | feet: bench to the plinth's underside | 27.1 | 3.78 | 0.27 | 3.79 | 14.0 % ✗ | envelope (1 %) | data |
| `tw_h_above_deck` | hoist tower: cap top above the deck | 398.9 | 5.32 | 3.84 | 6.56 | 1.6 % ✗ | envelope (1 %) | data |
| `xs` | measuring position: active furnace housing axis x | -96.5 | 1.26 | 0.82 | 1.5 | 0.2 % ✓ | mating (1 %) | data |
| `ys` | measuring position: active furnace housing axis y (behind the front face) | 253.9 | 4.36 | 4.97 | 6.61 | 1.1 % ✗ | mating (1 %) | data |
| `mh_dx` | measuring position: sample (bore) axis right of the housing axis | 9.3 | 1.29 | 0.04 | 1.29 | 0.2 % ✓ | mating (1 %) | data |
| `f_z_bot` | SiC furnace: underside, closed | 336.6 | 4.13 | 3.8 | 5.61 | 0.9 % ✓ | mating (1 %) | data |
| `f_d_ring` | SiC furnace: white ring diameter | 158.2 | 2.17 | 1.29 | 2.52 | 1.6 % ✓ | visible (2 %) | data |
| `f_h_ring_bot` | SiC furnace: lower ring height | 75.2 | 1.86 | 1.07 | 2.15 | 2.9 % ✗ | visible (2 %) | data |
| `f_h_band` | SiC furnace: band height | 118.9 | 1.91 | 1.0 | 2.16 | 1.8 % ✓ | visible (2 %) | data |
| `f_h_ring_top` | SiC furnace: upper ring height | 71.6 | 2.1 | 0.51 | 2.16 | 3.0 % ✗ | visible (2 %) | data |
| `sic_cap_d` | SiC furnace: finned cap diameter | 111.6 | 2.21 | 0.95 | 2.41 | 2.2 % ✗ | visible (2 %) | data |
| `sic_cap_h` | SiC furnace: finned cap height incl. lid | 79.3 | 3.08 | 0.45 | 3.11 | 3.9 % ✗ | envelope (1 %) | data |
| `mh_d` | measuring head: measuring head diameter | 118.3 | 2.27 | 1.14 | 2.54 | 2.1 % ✗ | visible (2 %) | data |
| `f2_dx` | steel furnace: parked axis, x from the active axis | 178.5 | 16.9 | 2.48 | 17.08 | 2.9 % ✗ | mating (1 %) | data + prior |
| `f2_dy` | steel furnace: parked axis, y from the active axis | 136.0 | 7.68 | 9.52 | 12.23 | 2.0 % ✗ | mating (1 %) | data |
| `f2_z_bot` | steel furnace: underside, parked | 338.6 | 4.86 | 1.59 | 5.11 | 0.8 % ✓ | visible (2 %) | data |
| `f2_d_ring` | steel furnace: white ring diameter | 160.0 | 33.92 | 0.28 | 33.92 | 21.9 % ✗ | visible (2 %) | prior |
| `tw_dx` | hoist tower: tower center x from the active axis | -13.9 | 28.12 | 2.3 | 28.21 | 4.7 % ✗ | mating (1 %) | data + prior |
| `tw_dy` | hoist tower: tower center y from the active axis | 259.0 | 7.2 | 20.41 | 21.64 | 3.6 % ✗ | mating (1 %) | data |
| `tw_w` | hoist tower: tower width (x) | 88.0 | 56.18 | 1.05 | 56.19 | 63.9 % ✗ | mating (1 %) | prior |
| `tw_d` | hoist tower: tower depth (y) | 162.1 | 4.36 | 12.74 | 13.47 | 8.3 % ✗ | mating (1 %) | data |
| `bz_w_top` | bezel: bezel width at its top | 292.0 | 2.74 | 2.25 | 3.55 | 1.2 % ✓ | visible (2 %) | data |
| `scr_w` | screen: screen window width | 159.9 | 1.62 | 1.07 | 1.94 | 1.2 % ✓ | visible (2 %) | data |
| `scr_h` | screen: screen window height | 88.6 | 1.0 | 0.79 | 1.27 | 1.4 % ✓ | visible (2 %) | data |
| `scr_tilt` | screen: screen lean-back angle (deg) | 15.7 | 2.35 | 1.03 | 2.57 | n/a | visible (2 %) | data |
| `kf_y` | KF port: KF port y on the left side | 350.0 | 9.81 | 14.31 | 17.35 | 2.9 % ✗ | mating (1 %) | data |
| `kf_z` | KF port: KF port height | 261.1 | 4.47 | 5.32 | 6.95 | 1.2 % ✗ | mating (1 %) | data |
| `kf_d` | left-side port: clamp ring diameter (KF25) | 54.8 | 1.3 |  | 1.3 | 2.4 % ✗ | mating (1 %) | V7 alone (`fit/v7_port.py`); the joint fit left it at its prior |
| `gd_d` | guard: wire guard diameter | 174.6 | 4.49 | 1.94 | 4.89 | 2.8 % ✗ | visible (2 %) | data |
| `sel_dh` | SiC furnace (Select): Select's lower ring reaches lower by | 16.8 | 5.97 | 1.22 | 6.09 | 1.0 % ✓ | visible (2 %) | data |
| `hoist_travel` | hoist: lift with the carrier turned (S5 0:09) | 200.9 | 3.2 |  | 3.2 | 1.6 % ✗ | envelope (1 %) | one frame; full travel at least 214 ± 10 |
| `lc_d` | hoist: lift column diameter | 106.5 | 5.8 |  | 5.8 | 5.4 % ✗ | visible (2 %) | one frame |
| `sh_d` | sample holder: tube diameter | 15.0 | 1.5 |  | 1.5 | 10 % ✗ | visible (2 %) | S5 7:50 |
| `sh_below_raised` | sample holder: rim below the raised furnace | 40.0 | 3.0 |  | 3.0 | 7.5 % ✗ | mating (1 %) | S5 7:50 |
| `stub_d` | furnace neck: diameter | 28.2 | 1.0 |  | 1.0 | 3.5 % ✗ | visible (2 %) | S5 7:50 |
| `stub_h` | furnace neck: length below the lower ring | 25.4 | 1.0 |  | 1.0 | 3.9 % ✗ | visible (2 %) | S5 7:50 |
| `h2b_w` | H2Secure controller: width | 269.2 | 1.9 |  | 1.9 | 0.7 % ✓ | envelope (1 %) | S1 p.9, `fit/v2_h2box.py` |
| `h2b_d` | H2Secure controller: depth | 296.1 | 10.6 |  | 10.6 | 3.6 % ✗ | envelope (1 %) | S1 p.9 |
| `h2b_h` | H2Secure controller: housing height (plus 12 ± 4 feet) | 209.4 | 1.6 |  | 1.6 | 0.8 % ✓ | envelope (1 %) | S1 p.9 |
| `zx_w`, `zx_d`, `zx_h` | ZIROX sensor box: width, depth, height | 158.3, 276.0, 121.0 | 1.8, 17.7, 1.6 |  |  | 1.1, 6.4, 1.3 % ✓✗✓ | visible (2 %) | S1 p.9 |
| `vid_cap1_d`, `vid_cap1_h` | video unit: SiC furnace's cap diameter, height (without the knob) | 95.3, 57.0 | 1.4, 2.0 |  |  | 1.5, 3.5 % ✓✗ | visible (2 %) | S5 7:50, S10 27:07, V9; `fit/caps_video.py` |
| `vid_cap2_d`, `vid_cap2_h` | video unit: second housing's cap diameter, height | 75.3, 63.7 | 5.0, 4.0 |  |  | 6.6, 6.3 % ✗✗ | visible (2 %) | V9 |

Each 1σ total combines the fit's own 1σ with a camera-model systematic, in quadrature. The fit's 1σ
comes from the Jacobian, scaled by max(1, χ²/dof). The systematic is the largest shift a dimension
makes when V7's intrinsics are tied to the structure-from-motion calibration (method step 7,
`fit/sfm_check.py`). Relative 1σ is taken against the dimension itself for sizes, and against the
600 mm body for positions.

With the systematic included, 23 of the 59 jointly fitted dimensions that have a target meet it (1 % for
envelope and mating features, 2 % for visible ones). W and D count as met because the model uses the
published values exactly. None of the seven dimensions read from single video frames reaches its
target: the hoist travel, the lift column, the holder's diameter and rim height, the neck's diameter
and length, and the port's clamp ring. Each frame gives one view at 0.4 to 2.3 px/mm. Four of the six
H2Secure box dimensions, read from the p.9 render, do; their depths do not. Of the video unit's four cap
dimensions, the SiC cap's diameter, read in three frames, meets its target; the rest do not.

Most of the misses fall into three groups:
- **Small features.** Their absolute 1σ is a few millimeters, but large relative to their size (the
  light bar is 8.5 ± 0.7 mm).
- **Depth-sensitive positions seen mainly in V7.** The tower's depth and y position carry 13 and
  20 mm of camera systematic.
- **Prior-dominated dimensions** (7): the steel furnace's two diameters, the gas column's depth, the
  tower's width, the base block's extension, the Select arm's front end and the guard's height. The
  KF clamp, prior-dominated in the joint fit, is now measured in V7 alone.

The overall height closed (Hb + tw_h_above_deck) is 683.7 mm, with a fit 1σ between 6.5 and 9.1 mm
(1.0 to 1.3 %) depending on how the two fitted heights correlate.

## What the evidence pins down

- The footprint: 600 x 600 mm, published and matched exactly. The front face, the plinth, the light
  bar, the panel joints, the bezel and the screen are fitted to within 1 to 4 mm. The screen leans back
  15.7° in its recess, and its 160 x 89 mm window agrees with a 7 in. 16:9 panel.
- The measuring position. The active furnace's housing axis is at (−96.5 ± 1.3, 253.9 ± 4.4). The sample
  (bore) axis is 9.3 ± 1.3 mm to its right, at x = −87.2. Two features in the S1 p.1 render locate it
  independently, the measuring head and the SiC furnace's finned cap (9.5 ± 1.3 mm), so the furnace
  housing is eccentric to its bore. On the real unit the caps are not a guide to the bore: V9 sees the
  second housing's cap centered in x (`fit/caps_video.py`).
- The SiC furnace's rings, band and cap; the steel furnace's parked position and heights. The Select's
  SiC furnace sits 16.8 ± 6 mm lower than the Supreme's.
- The hoist tower's depth, height, cap and base block, fitted in three views.
- The hoist geometry:
  - At S5 0:09 the carrier has been turned at a lift of 200.9 ± 3.2 mm, and the lift column is
    Ø106.5 ± 5.8 mm.
  - The head lifts as one piece: white tower and both furnaces (S5 13:47.9).
  - It lifts at 25.7 mm/s, and the lift continues past 214 ± 10 mm.
  - It lifts, then swivels, as the S5 7:45 transcript says: "I just have to move up the furnace and then
    swivel it to the right and then we have the silicon carbide furnace which becomes active".
  - "To the right" matches the model's turn: going back from the steel furnace to the SiC one, the
    steel furnace swings to the right rear.
  - The tower lifts with the furnaces but does not turn: the V9 silhouette rises from 0.79 to 0.88
    IoU when it only lifts (0.89 with the `video` layout's second SiC-type housing).
  - The swivel is turned by hand, in S5 7:46 to 7:54 and again in S10 27:01 to 27:07. Only the lift is
    motorized (S2).
- The sample holder and the furnace necks (S5 7:50). The holder's rim is at z 497.5, the pushrod tip at
  503.5. Raised to the lift seen at 0:09, the furnace's neck hangs 8.6 mm above the tip, so a sample
  cannot be loaded from above until the furnaces are turned part way. At 33° the axis is clear for a
  radius of 37.9 mm, and for at least 10 mm from 28° to 42° (`loading_corridor` in `part.yaml`).
- The real unit's second furnace. In V9 the furnace raised over the sample (black hose, finned cap) has
  the SiC housing's proportions (`fit/v9_furnace.py`):

  | Section | V9, real unit (mm) | SiC housing, fitted (mm) | Steel furnace, S1 render (mm) |
  |---|---|---|---|
  | lower ring height | 77.3 ± 3.6 | 75.2 | 61.4 |
  | band height | 123.3 ± 3.8 | 118.9 | 105.5 |
  | upper ring height | 72.6 ± 3.5 | 71.6 | 64.5 |
  | band diameter | 143.3 ± 5.4 | 148.1 | 154 (prior) |
  | ring diameter | 153.1 ± 5.4 | 158.2 | 160 (prior) |

  Its axis is at x = −105.3 ± 4.2, left of the sample axis, as an eccentric housing like the SiC
  furnace's would sit. The heights rule out the render's steel furnace by 2.3 to 4.7 sd. NETZSCH's
  demonstration unit in S10 (27:04) carries the same pair of SiC-sized housings. In the `video` layout
  the swap puts the second housing's axis at x = −96.5, 2.1 sd from this measurement; the render's
  concentric steel furnace lands at −87.2, 4.3 sd off. The swap is then 72.9° about (−99.4, 442.8)
  instead of 70.1° about (−99.6, 442.6). `out/states.png` shows the layout in its lower row, and
  `out/TMA512_video_raised_swapped_recon_revA.step` holds it in the 0:09 state.

## What is still guessed

- **Height conflict.** At the published 600 mm width, the fitted heights put the highest point at
  686.6 mm (the hoist cap, and the SiC cap's knob), 5.6 % above S3's 650 mm. That is several times the
  fit's height uncertainty. S3 does not say what 650 is measured to. The furnace's top ring is at
  602 mm. Measured from the plinth's underside (leaving out the 27 mm leveling feet), the top is at
  659.5 mm, 1.5 % from 650, which is about as close as the fit's uncertainty allows. That is the most
  likely reading. On the unit in the videos, whose caps are smaller, the highest point is the hoist
  tower's cap at 683.7 mm: 656.6 mm from the plinth's underside, 1.0 % from 650. Rescaling cannot close the gap on its own: the screen cross-check and VGGT's
  edge-to-face ratio (2.81, against the model's 2.87) both hint that W is nearer 585 to 590 mm, and even
  at 585 mm the top would be at 669 mm. The model keeps W = 600, and `build.py` checks only that 650 lies
  between the top ring and the highest point.
- **Full hoist travel.** No source shows the end of travel. The model's raised state is the 200.9 mm
  seen at 0:09. The 13:47.9 shot shows at least 214 ± 10 mm, and the TMA 402 predecessor opens 250 mm
  (S4: 650 (900) mm). Plan the overhead clearance for 250 mm.
- **Swivel axis**, (−99.6, 442.6) ± (9, 11) mm. The two 0:09 observations pull against each other
  (normalized residuals 1.7 and −2.0). The axis falls 11 mm inside the tower's front face, and how the
  furnace brackets ride on the column while the tower stays square is not visible.
- **The caps' offset on the housing.** S5 7:50 and S10 27:07 see the SiC cap 8.5 to 9.6 mm left of its
  ring's center from the front left; V9 sees the second housing's cap centered in x. The model centers
  both, in the `video` configuration.
- **Which second furnace.** The default configuration keeps the S1 render's steel furnace (diameter
  prior-dominated, a ball valve and an outlet on top). NETZSCH's video unit carries a second housing of
  the SiC type, with a finned cap and a black hose, modeled as the `video` configuration. Which furnace
  is inside it is not stated, and which furnaces a unit ships with is an ordering option. A second
  furnace of the SiC type is about 42 mm taller than the render's. The hose is not modeled.
- **Measuring head and the holder's length.** The dark Ø118 measuring head under the closed furnace in
  S1 p.1 does not appear under the raised furnace at 0:09 or 7:50, where the real unit shows the
  stainless flange and the holder. The holder's length below the flange, the sample container and the
  3-point bending fixture are not seen.
- **Rear panel.** No source shows the back. S1 p.9 puts the H2 inlet with its safety valves there. The
  purge and protective gas inlets (one MFC on the Supreme, upgradable to four gases), coolant and
  power are not shown, and nothing is modeled there. The left-side port is the only connection with a
  position, and its function (gas outlet) and size (KF25) are read, not stated.
- **The H2Secure box's place and tube length.** Its size is measured, but its place is only where the
  render puts it. The Supreme's H2Secure gas path is not shown.
- **Small items:** the side buttons (seen in V7 only), the feet (small in every view), and the Select
  arm's front end.

## Hand-offs for integration

| Datum | Value (instrument frame, mm) |
|---|---|
| Sample (bore) axis | x −87.2, y 253.9; deck at z 284.8 |
| Furnace underside | z 336.6 closed; 537.5 at the 200.9 mm lift seen at S5 0:09 |
| Highest point | 686.6 closed; 887.5 at the 200.9 mm lift seen; plan for 936.6 (a 250 mm travel, as on the TMA 402) |
| Swing envelope | center (−99.6, 442.6), outer radius 269.1, from −159° to −16°; z 336.6 to 882.5 (the furnaces; the tower only lifts) |
| Sample holder | Ø15 tube on the sample axis, rim z 497.5, pushrod tip z 503.5; the raised furnace's neck is 8.6 mm above the tip |
| Loading corridor | furnaces lifted 200.9 mm and turned 33°: radius 37.9 mm clear over the holder, z 497.5 to 747.5; at least 10 mm from 28° to 42° |
| Swapped parking | SiC furnace axis at (−275.9, 375.3); it overhangs the left side by 55 mm |
| Tower footprint | x −154.4 to −66.4, y 431.8 to 593.9, top z 683.7 closed |
| Left-side port | (−316, 350, 261.1), facing −x; KF25 (clamp ring 54.8 ± 1.3), blanked on the video unit; most likely the gas outlet, to the H2/O2 sensor with H2Secure |
| H2 inlet | rear panel, with integrated safety valves (S1 p.9); position not shown |
| H2Secure box | controller 269 x 296 mm, 221 mm tall on its feet, 342 mm with the sensor box; in the render 123 mm left of the body |
| The unit in the videos (`video`: two SiC-type housings, the real caps) | highest point 683.7 closed (the tower's cap; 656.6 from the plinth's underside, 1.0 % from 650), 884.6 at the 200.9 mm lift, 933.7 with a 250 mm travel; swapped, the parked SiC furnace reaches x −358.6 (3.6 mm further left); swap 72.9° about (−99.4, 442.8); loading corridor radius 36.4 mm at 32.8°, at least 10 mm from 29° to 40° |

The full list, with the feet plane, the front face and the screen center, is under `datums` in
`part.yaml`.

For the control interface (REQ-511): S10 (33:40) shows the TMA 512 badged "LabV-ready", a laboratory
data platform. Whether that gives command access, or only data export, is not stated.

## Rebuild

From the repository root, with Python 3.12 and CadQuery 2.8:

```bash
D=cad/library/netzsch/TMA512-Hyperion-Supreme
python $D/fit/fit.py --out $D/fit/fit_result.json     # joint fit (needs no images)
python $D/fit/silhouette.py --refs /tmp/refs           # needs the reference images in /tmp (not committed)
python $D/fit/v9_hoist.py                              # raised-state pose and hoist
python $D/fit/v9_silhouette.py --frame /tmp/frames/v9/t0009.00.png   # needs the S5 0:09 frame (not committed)
python $D/fit/v9_furnace.py                            # the raised furnace's size
python $D/fit/v2_h2box.py --alpha /tmp/refs/alpha/p09_x105_rgba.png   # the H2Secure box from S1 p.9
python $D/fit/v7_port.py                               # the left-side port's clamp ring (KF25)
python $D/fit/sfm_check.py                             # camera-model systematic (SfM intrinsics on V7)
python $D/fit/make_part_yaml.py                        # part.yaml
python $D/build.py --step $D/out --json                # checks, STEP files
xvfb-run -a -s "-screen 0 1920x1080x24" python $D/render.py --clip /tmp/tma512_clip.mp4
```
