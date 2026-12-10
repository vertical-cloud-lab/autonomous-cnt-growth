# Z20-10-U reconstruction (Reconstruction 15)

TDK-Lambda's Z+ 200 W programmable supply in the standard 70 mm body. TDK-Lambda's CAD needs a sign-in, so
the model is rebuilt from the outline drawing and checked against TDK-Lambda UK's own product videos.
Sources, numbers and every check result are in [`part.yaml`](part.yaml); the scripts are in [`recon/`](recon/).

## Method

1. **Drawing.** The Z+ user manual (IA710-04-01F, section 2.6, p. 35) has a vector outline drawing laid on
   the page at 90 degrees. Its scale (0.7206 pt/mm) comes from its own toleranced dimensions. Every toleranced
   number is used at its nominal value. The front-panel layout, rear connectors, legs, busbars and hardware
   were read off the vector paths to about 0.3 mm. The "-U" suffix is the North America cord; with no other
   option the rear has USB-B, two RJ-45 (RS-232/RS-485), the analog headers and a blanked LAN opening.
2. **Frames.** Two videos came through the lab Pi: [ekBO2XQ5pXU](https://www.youtube.com/watch?v=ekBO2XQ5pXU)
   (straight-on front at 0:40, straight-on rear at 1:42) and [iKamWG-IFc4](https://www.youtube.com/watch?v=iKamWG-IFc4)
   (3/4 front view at 0:23, the whole case receding). They show Z100-2 and Z100-4 units, which use the same
   body. Frames stay in `/tmp`.
3. **Rectified faces.** The front and rear faces were rectified with a homography from the case corners
   and overlaid on the drawing. Every drawn outline lands on the photo's features. The overlay showed two
   corrections, both made: the RJ-45 jacks sit on their sides with mirrored latch notches, and the USB-B is
   turned 90 degrees. The vent openings were taken from the rectified front frame, because the drawing
   shows the grille, not the openings.
4. **Cameras.** The straight-on frames hardly constrain the focal length: PnP with a focal-length scan
   gives flat error curves, so they report a pose and an IoU only. In the 3/4 frame, f and the pose were
   fitted jointly to 20 hand-read panel points and the SAM 2.1 outline of the case and knobs. That gives
   f = 1300 px (1100 to 1600). The vanishing points of the receding case edges give 1375 px independently.
   A zoomed oblique rear frame (V2 0:55, the rear face at 4.9 px/mm) was fitted three ways in
   `recon/check_rear_oblique.py`: from the four corners of the face's SAM 2.1 outline, from 14 connector
   points, and from both (f = 4560 px; 3190 to 4560 from the corners alone). The busbar holes were held out.
   A close rear frame (V2 0:50) was rectified on the inner panel's outline, which shows all round while the
   caption banner hides the case's bottom edge (`recon/check_rear_close.py`, f = 2257 px from the homography),
   and the parallax of proud faces was removed before measuring the RJ-45 openings and the red insulator.
5. **Structure from motion.** No video orbits a unit. pycolmap on the one moving shot (a dolly toward the
   rear panel, 34 frames) gave no consistent model, as expected for forward motion toward a flat face.

## Results

| Check | IoU | Error |
|---|---|---|
| Drawing, front / side / rear | 0.992 / 0.990 / 0.991 | boundary mean 0.12 / 0.27 / 0.13 mm |
| Frame, front straight-on (V1 0:40) | 0.973 | reprojection 1.4 px RMS (0.23 mm) on the corners and display windows |
| Frame, rear straight-on (V1 1:42) | 0.963 (0.988 at the short end of f) | 3.2 px RMS (0.5 mm) |
| Frame, 3/4 front (V2 0:23), f = 1300 px | 0.971 | 4.5 px RMS (1.1 mm), outline 2.1 px |
| Frame, oblique rear (V2 0:55), f = 4560 px | 0.968 (rear end) | 5.3 px RMS (1.1 mm) on 18 points; busbar holes held out 6.7 px (1.4 mm) |
| Frame, close rear (V2 0:50), f = 2257 px | none (banner) | panel corners 0.3 to 0.5 px; RJ-45 openings 0.2 to 0.8 mm low, insulator within 0.3 mm |

## What the evidence pins down

- **Exact:** the envelope (70 × 83 case, 89.5 over the legs, 350 panel to panel, 388 knob tip to busbar
  end), the legs, the M4 hole pattern with its 6.0 mm engagement limit, the busbar axis and spacing, and
  the 55 mm keep-out at the busbars.
- **To 0.3 mm (drawing), confirmed by the frames:** the front-panel and rear-panel layouts (displays,
  encoders, keys, switch, J1 to J4, USB-B, IEC C16 inlet, ground screws, exhaust slots).
- **From the oblique rear frame:** the busbar holes, held out, land within 1.5 mm of where drawn, and the
  ring seen is the hole, not a screw head (a head 4.2 mm higher would miss by 15 px). The RJ-45 contacts are on
  the jacks' inner sides: the camera sees them inside one jack and not the other, as the model predicts.

## What is still guessed

- Vent openings (±0.5 mm, from one frame); the busbar plate thickness and width, and the M6 hardware
  (±0.4 mm); the depth of features behind the panels.
- The height of the lower rear connectors. Three frames put them below the drawing: V1 1:42 against the case
  outline, 0.15 to 1.45 mm once the parallax of their proud faces is removed; V2 0:50 against the inner panel's
  outline, the RJ-45 openings 0.2 to 0.8 mm; and the oblique V2 0:55, 1 to 2.5 mm, the loosest. That is about
  0.5 mm for the RJ-45 jacks and 1 mm for the USB-B, inside the 2 % target. The drawing is kept; a caliper on
  a unit would settle it. Nothing mates to them, so integration is not affected.
- The busbar insulators (red +, dark gray −) fill the drawn windows (V1 1:42 puts the red one within 0.5 to
  0.9 mm); how far they stand proud (2.0 ± 1.0 mm) comes from one oblique frame. The busbars are bare in
  both videos, so the M6 hardware drawn in S1 probably ships loose; the model keeps it for clearance.
- Not modeled: label print, the recess in the insulators' faces, internal parts.
