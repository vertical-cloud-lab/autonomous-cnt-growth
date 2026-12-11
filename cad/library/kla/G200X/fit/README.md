# G200X fit: camera calibration, joint fit, validation

The numbers behind `../build.py`'s parameters. Every input image is third-party (KLA's renders and video,
NSYSU's photo), so only pixel coordinates and results are committed. Download the images from the sources
in `../part.yaml` into `/tmp` and keep every overlay there.

| File | What it is |
|---|---|
| `model_points.py` | named 3D feature points of the parametric model (cabinet, lid hexagon and tiles, fixed walls, window, latch, isolator), lid rotation about the hinge |
| `annotations.yaml` | the main fit's observations: points `[u, v, sigma]` and edge lines `[u0, v0, u1, v1, sigma]` per view, and the video clip's SfM camera and poses |
| `fit_views.py` | joint least-squares fit of the model parameters and every view's camera (pinhole, optional principal point, k1, aspect, focal prior; clips share SfM intrinsics and relative poses) |
| `fit_result.yaml` | the main fit: parameters `[value, sigma]`, per-view camera, reprojection rms and max, line rms |
| `fit_result_free_aspect_S1.yaml` | the same with a free pixel aspect for S1 (1.0008 ± 0.0039), one of the systematic refits |
| `jackknife.py`, `jackknife.yaml` | leave-one-view-out refits per parameter: sys = half the largest departure beyond the scatter expected from dropping the view, total = sqrt(stat² + sys²) |
| `dimensions.py`, `dimensions.yaml` | the fit table: every reported dimension (including derived ones) with stat, sys, total, % and its target, with and without the scale's own 0.71 % |
| `sfm_clip.py` | structure from motion on a video clip's frames (pycolmap: SIFT, sequential matching, SIMPLE_RADIAL) |
| `transfer_lines.py` | carries line annotations from one clip frame to the others by homography |
| `refine_lines.py` | edge-refines named model edges in a reference image from their projection through the fitted camera (the S1 wall and window lines, N1's and S2c's lines) |
| `measure_frame.py`, `frame_from_S1.yaml` | the gantry frame back-projected from S1 through the five fitted cameras onto the isolator's top plane and the frame's front cylinder, with the plane's height varied by its 1-sigma |
| `validate_views.py`, `validation_prompts.yaml`, `validation.yaml` | silhouette IoU and outline distance of the `build.py` model through every fitted camera (threshold or SAM 2.1 masks) |
| `crosschecks.py`, `annotations_crosschecks.yaml`, `crosschecks.yaml` | refits with the evidence the main fit leaves out (seam lines dropped, the video's rear-right edge, the lid-up frame) |
| `render_views.py` | our render of the model through any fitted camera (`../render_kla_camera.png`) |
| `overlay.py` | wireframe and residual overlay on a reference image (output to `/tmp` only) |

## Notes

- **Wall thickness.** The fit measures it (`t_wall`, 67.8 ± 1.1 mm) from three edge-refined lines in S1,
  each 0.15 px rms along its length:
  - both walls' inner top edges, where they stand against the dark interior;
  - the left wall's outer top edge, against the black background.
  The earlier back-projection gave 66 ± 4.
- **Enclosure inset.** The fixed enclosure's outer face sits `w_in` = 10.0 ± 1.1 mm inside the cabinet's
  side. That face carries the walls' purple tiles (F points) and the rear corner (`eR*`). `build.py`'s
  `panel_t` follows it. With these points on the cabinet's plane instead, the fit's reduced chi-square was
  1.44, not 1.19, and S1's rms 4.3 px, not 2.9 (before the window's lines were added).
- **Window.** Its four edges on the raised lid in S1 (edge-refined to 0.1 to 0.2 px rms where the blue pane
  meets the white lip, weighted at 2 px) and its four edges in S2c join S2c's and the video's window
  points. They fix its width to 335.5 ± 3.7 mm (1.1 %, from 2.4 %).
- **N1 and S2c edges.** In NSYSU's photo (N1, points only before) thirteen lines: the lid's and the
  fixed wall's purple panel outlines, the lid's top and slant edges, and the cabinet's front and rear
  vertical edges. In KLA's closed render (S2c), six panel lines, three lid edges and the window's four
  edges. The wall's front panel edges are hidden behind the closed lid, and the top's rear edge is
  confused by the hinge knuckles (S2c) or matches no model edge (N1); both are left out. With them the
  reduced chi-square is 1.08 on 309 degrees of freedom; dropping S1 now moves the depth by 31 mm
  instead of 37, so its error falls from 19 to 16 mm. The lid-top lines alone shift the no-S1 refit
  2 mm further (856 to 854) and tighten the heights and the tile border.
- **Scale.** W = 813 mm (32 in, the G200 site guide) is the only scale. The isolator's fitted
  width/cabinet ratio puts the Minus K BM-8's catalog 457 mm at 812.8 ± 5.7 mm of cabinet width (0.71 %).
  `dimensions.yaml` gives every length with and without that common scale term.
- **Requirements.** Python 3.12 with CadQuery, OpenCV, SciPy, pycolmap, torch (CPU) and transformers
  (SAM 2.1 small, `facebook/sam2.1-hiera-small`). Renders need a display: set `DISPLAY` to an Xvfb.
