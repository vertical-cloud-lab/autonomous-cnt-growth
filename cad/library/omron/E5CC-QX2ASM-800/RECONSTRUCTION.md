# E5CC-QX2ASM-800 reconstruction (Reconstruction 15)

Omron's 48 × 48 mm temperature controller, used as the independent over-temperature limit. Omron's CAD needs
a sign-in, so the model is rebuilt from the datasheet's vector drawing and checked against Omron's own video.
Sources, numbers and every check result are in [`part.yaml`](part.yaml); the scripts are in [`recon/`](recon/).

## Method

1. **Drawing.** The E5CC-800 datasheet (p. 14) draws the front, side and rear views as vector paths. Each
   view has a slightly different scale (front 0.994, side 0.9965, rear 0.976 pt/mm), which was taken from
   that view's own dimension arrows. Published numbers are used exactly. The face layout, adapter, screws,
   housing steps and terminal pitch were read off the paths to about 0.5 mm.
2. **Fit to the drawing.** The CAD's silhouette was compared with each drawn view. Four changes raised the
   front and rear IoU from 0.93 to 0.94 and the side from 0.944 to 0.952: bezel corner radius 3.2, adapter
   width 48.0, keys 0.35 proud, and a 44.1 mm mid housing (the side view's outer line).
3. **Adapter.** All the remaining misfit was in the mounting adapter, so its lines were measured in each view
   (`recon/check_drawing.py` overlays, line centers after registration). The frame is 49.8 tall (front view
   ±24.95, rear ±24.7), not 48. It starts 3.75 mm behind the panel's back face, while the bars run all the
   way to the panel. The bars' inner edge is at 25.8, and the top bar runs on to the lug end at x −24, with an
   R3 round about the screw. A web joins the bar's lug end to the frame: the side view shows no edge between
   bar and frame there, while the front and rear views show the strip between them open from x −12.9 to
   17.1. That is the one 3D reading that fits all three views. This raised the front IoU from 0.943 to 0.994
   and the rear from 0.944 to 0.973.
4. **Side-view reference.** The side check erased the drawn panel from u 1.1 to 3.85. That also erased the
   panel's front line, which closes the packing's outline, and its back line, which is the bars' front face,
   so the drawing mask left both empty. It now erases only the hatching, which takes the side view from
   0.964 to 0.974; both numbers are kept in `part.yaml`.
5. **Frame.** Omron's getting-started video ([uhs0oq_tD6c](https://www.youtube.com/watch?v=uhs0oq_tD6c),
   0:36, 480p, through the lab Pi) shows a panel-mounted unit straight on at about 4 px/mm. The face was
   rectified with a homography from the bezel corners. The display window, keys and face-inset line from the
   drawing land on the photo.
6. **Oblique frame.** EPSTEC's product clip ([4DD5BkDlc2Q](https://www.youtube.com/watch?v=4DD5BkDlc2Q), 0:07.50,
   frame 450, 1080p, through the lab Pi) shows a loose E5CC-RX2ASM-800 with its adapter and no panel, seen from
   above the front-left corner at 66 deg to the bezel's normal: the bezel's 4 mm side, the body's top and the
   terminal block are in one view. `recon/photo_oblique.py` (it reproduces `recon/photo_oblique.json` from its
   defaults) takes a SAM 2.1 mask, searches orientations with the front toward the camera, and fits a 6-DoF pose
   by silhouette IoU at each focal length of a profile (pinhole, principal point at the center, square pixels,
   no distortion). The video's adapter does not match the model's (below), so it is clipped: a hand-traced outline,
   grown 8 px, is left out of both masks and the model is the bezel, packing and body. The five key centers, read
   by hand (±4 px), are held out.
7. **Structure from motion.** The same clip has four handheld shots of the unit on a textured carpet. pycolmap
   reconstructs every one (36 of 36 frames, 0.37 to 0.63 px mean reprojection) and self-calibrates f: 1524 px on
   the approach shot that holds frame 450 (1542 in an earlier run), against 1500 (1500 to 1800) from the silhouette
   profile. `recon/sfm_multiview.py` then places the CAD once, at the silhouette pose for the SfM focal length, and
   carries it to six other frames of that shot by the recovered camera motion, with one scale for all of them.
8. **Adapter handedness.** `build.py`'s `ADAPTER_HAND` builds Omron's adapter (`drawing`, the default) or its
   mirror image in x (`mirrored`). `recon/adapter_hand.py` scores both on frame 450 and the seven SfM frames with
   nothing refitted: the IoU, and a vote in the pixels where the two models differ.

## Results

| Check | IoU | Error |
|---|---|---|
| Drawing, side (cover on) / front / rear | 0.974 / 0.994 / 0.973 | boundary mean 0.35 / 0.03 / 0.19 mm |
| Same, before the adapter rework (side with the earlier erase) | 0.952 / 0.943 / 0.944 | boundary mean 1.03 / 0.36 / 0.39 mm |
| Frame, front straight-on (V1 0:36) | 0.941 (0.961 at the short end of f) | reprojection 1.1 px RMS (0.28 mm); face-inset line within 0.32 mm, keys within 0.3 mm across |
| Frame, oblique (V2 0:07.50), adapter clipped | 0.947 (0.956 with the adapter) | boundary mean 2.7 px (0.29 mm), 95th percentile 12.8 px (1.36 mm); keys 6.2 px RMS (0.66 mm), 1.3 / 2.2 / 4.4 / 7.8 / 10.2 px; f 1500 px (1500 to 1800) |
| SfM, CAD carried to six other frames of the shot (adapter in) | 0.928 to 0.952 (reference 0.954) | one scale for all frames (8.24 mm per SfM unit, 5 % from the depth estimate); f 1524 px self-calibrated |
| Adapter as drawn vs mirrored, 8 frames (adapter in) | mean 0.946 vs 0.950; the mirrored one better in 5 | pixel-weighted vote 0.69 for the mirrored; frame 450 and the shot's last four frames +0.004 to +0.013, its first three −0.004 to −0.008 |

The straight-on frame does not constrain the focal length: the unit is seen straight on and only its front
stands out of the panel. The oblique frame does (f 1500 px, 1500 to 1800 within 0.002 IoU; SfM gives 1524 to 1542), and it checks the
bezel's depth and the body to the terminal block: the bezel's side and the body's outline fit to 0.3 mm on
average. The worst stretch is the terminal block's far corner, up to about 1.4 mm outside the silhouette, and the
key errors grow along the row (the model's row reads about 2.6 % longer at 66 deg, which about 1.5 deg of pose
covers), so neither is taken as a change.

## What the evidence pins down

- **Exact:** the 48 × 48 × 4 bezel, the 1 mm packing, 60 mm from the bezel's back face to the terminals
  (59 mm behind the panel's outer face), 73.1 with the E53-COV17 cover (72.1 behind the panel), the 44.8
  body, the 58 mm adapter and the 45 +0.6 cutout.
- **To 0.2 to 0.5 mm:** the face layout (display window, five keys at 8.5 mm pitch), the adapter's frame
  (49.8 tall, 3.75 behind the panel), bars (inner edge 25.8) and screws, the housing steps, and the terminal
  grid (three columns of six at 7.04 pitch).

## What is still guessed

- The adapter's latch details and the depth of the web at its lug ends; the face recess depths (0.4 and
  0.5) and the terminal-screw recess.
- The rear view's own scale is about 0.7 % smaller than the front view's, so the model's outline sits about
  0.3 mm outside the drawn rear view all round; the front view's scale (from the 48 bezel) is kept.
- The straight-on video is 480p, so it checks nothing finer than 0.5 mm, and it cannot fix the focal length.
- **The adapter's handedness.** Omron's drawing has the screws upper left and lower right, facing the front, and
  its front and rear views agree. The unit in EPSTEC's clip has the mirror image, seen in four shots:
  - the approach shot's screw at the upper right (back-projected x 20.7, y 24.6 mm; the drawing's upper screw
    mirrored lands 9.2 px from it, the modeled screws 235 and 375 px). Its head is at the rear (backed out on
    this loose unit), so the adapter is not on back to front; half a turn about the axis keeps the drawing's
    diagonal, and a quarter turn misses by 67 px;
  - the front pan ([0:13](https://www.youtube.com/watch?v=4DD5BkDlc2Q&t=13s)): the lower-left screw's tip, the top
    bar from about x −15 to the right edge and the bottom bar from the left edge to about +17 (the drawing has
    −24 to 17.1 on top and −17.1 to 24 below);
  - the two side zooms ([0:13.4](https://www.youtube.com/watch?v=4DD5BkDlc2Q&t=13s) and
    [0:22.0](https://www.youtube.com/watch?v=4DD5BkDlc2Q&t=22s)): one screw on the near side of each, at the bottom
    with the front on the right and at the top with the front on the left. The drawn diagonal gives the opposite
    in both, whichever side is up.

  The silhouettes lean the same way but are mixed (Results), since the clip's adapter also differs in shape (its
  top bar is T-shaped). The model keeps Omron's drawing; set `ADAPTER_HAND = "mirrored"` if the delivered unit
  matches the clip. The envelope, datums and screw access from behind the panel are the same either way. The
  video's adapter is white.
