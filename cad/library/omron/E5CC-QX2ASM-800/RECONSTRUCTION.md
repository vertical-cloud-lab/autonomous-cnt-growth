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

## Results

| Check | IoU | Error |
|---|---|---|
| Drawing, side (cover on) / front / rear | 0.974 / 0.994 / 0.973 | boundary mean 0.35 / 0.03 / 0.19 mm |
| Same, before the adapter rework (side with the earlier erase) | 0.952 / 0.943 / 0.944 | boundary mean 1.03 / 0.36 / 0.39 mm |
| Frame, front straight-on (V1 0:36) | 0.941 (0.961 at the short end of f) | reprojection 1.1 px RMS (0.28 mm); face-inset line within 0.32 mm, keys within 0.3 mm across |

The frame does not constrain the focal length: the unit is seen straight on and only its front stands
out of the panel.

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
- The video is 480p, so it checks nothing finer than 0.5 mm, and it cannot fix the focal length.
