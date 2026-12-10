# DMA 850: how rev B was reconstructed

TA publishes no CAD for the Discovery DMA 850. Rev B (2026-12-10, PR 40, reconstruction 4 of 10) rebuilds
the furnace mechanism and the rear, and validates the whole model against TA's own CAD images with a
camera per view. Every source, fitted number, camera and residual is in [`part.yaml`](part.yaml). No TA
document, image or video frame is in this repository: documents are cited by URL and sha256, frames
by URL and timestamp, and every comparison image stayed in `/tmp`.

## Method

1. **Sources** (`part.yaml` S8 to S13). TA's site and YouTube block the runner, so documents and videos
   came through the lab Pi's browser. Four sources carry the new geometry:
   - TA's Getting Started Guide (S8): the rear panel and its nine ports (Table 8, Figs 10 to 12, 30),
     and the furnace mechanism housing, guide, filler plate and spring caution (Figs 25 to 34).
   - The ACS guide (S9): the rear connector plate, and the left-shoulder fitting identified as the
     furnace cooling-gas port.
   - TA's launch video at 1080p (S4).
   - A third-party lab video (S11) that shows the furnace closing in two moves.

   S12 was checked and rejected: it shows a Q800, not a DMA 850.
2. **Frames and segmentation.** Frames were extracted from S4 and S11 at 4 fps into `/tmp`. SAM 2.1
   segmented the DMA and the power control box in the S4 3:53 lab frame. TA's 3/4 render is segmented
   by its white background, and the front wireframe by thresholding and filling its lines
   (`validate_views.py`).
3. **Cameras** (`part.yaml` `intrinsics`):
   - **S4 0:33.8 front wireframe:** orthographic (fidelity.py, 8 landmarks).
   - **S3 3/4 render:** a pinhole aimed at the instrument with its principal point free, because the
     render is cropped. It is fitted to the silhouette plus six centerline and hood landmarks:
     f 3817 px, principal point (751, 905). The orthographic camera used before could not fit this
     view: the side face's top and bottom edges converge.
   - **S4 3:53 lab frame:** f 2901 ± 335 px from the power control box as a known box. The 4:05
     studio frame gives about 2030 px from vanishing points. Neither frame could fix the body depth:
     the operator and the box occlude the side, and the landmark fits ran to orthographic.
4. **SfM.** Not run in this pass; the time went to the furnace mechanism and the rear. TA's 4:04 to
   4:16 studio move is the candidate sequence.
5. **Parametric fit and checks.** `build.py` is edited by hand to the measurements, and every change
   reruns its checks. Those include a two-stage furnace sweep (lift in 5 mm steps, then tilt in 1 degree
   steps), interference in every clamp state, the loading path, and fidelity against TA's CAD
   (worst key length 0.87 of tolerance).
6. **Validation** (`validate_views.py`). Silhouette IoU, chamfer distance and landmark error per view:

   | View | IoU | Chamfer | Test landmarks |
   |---|---|---|---|
   | Front wireframe | 0.945 | 5.3 px, 4.5 mm | 22 at 5.9 mm rms |
   | 3/4 render | 0.959 | 12.2 px, 4.8 mm | 6 at 5.9 mm rms |

   The 3/4 camera was then refitted at body depths from 360 to 580 mm. The silhouette is best from 430
   to 520 mm, worse at 400 and 360, and worse at 580 (its test landmarks rise to 8.7 mm).

## What the evidence pins down

- **The furnace lifts, then tilts; it has no rear hinge.** The hood is unlatched, lifted about 65 mm
  on a carriage in a vertical guide behind the stack, and tilted back about a pivot on the carriage.
  Closing reverses it. Sources: S4 3:52 to 3:57, S11 13:58.5 to 14:02.5, S8 Figs 25 to 34. With TA's
  685 mm open height, this gives an 82.9 degree tilt and a 709 mm peak during the swing.
- **The rear panel and its ports** (S8 Figs 10 to 12, 30; S9 Fig 27): perforated aluminum, heat
  sink, cable clamp with ground screw, moisture guard, the three gas bulkheads and the connector
  strip.
- **The knob sits at y 175, not 95.** Every 3/4 camera solution put the knob face at y 173 to 193,
  and S4 4:05 shows it about 60 % back along the collar.
- **Body width, front panel, collar, bezel, screen (119 x 88) and heights** are within 2 % of TA's
  wireframe.
- **Body depth.** The 3/4 silhouette is consistent with TA's 470 mm (preferred range 430 to 520).
- **Posts on a 43 x 24 mm rectangle** (S4 0:26.5 and S3's clamp photos), not 17.8 mm apart.
- **The 3-point clamp's plate is round** (62 mm, flats 58 mm apart under the end supports; S3's
  3-point photo and S5 3:31), not a rectangle.
- **Clamp axis at y 160 (±15).** TA's 3/4 render shows the drive column through its ghosted front.
  Back-projecting the axis of the column's base cylinder (u 692.5 px) with the validated camera onto
  the plane x = 0 gives y 160.1. The other f 3800 px camera solutions give 155 to 168, and S4 3:56
  gives 174 ± 25. The f 7570 px solution, which fits the silhouette slightly worse, gives 191.
- **Pivot y.** The guide's Fig 34, a side photo with the carriage at the top of its travel, puts the
  carriage 104 to 120 mm behind the seat-ring center (y 264 to 290). The model has 272 to 280.

## What is still guessed

| Quantity | Model | Uncertainty | Why |
|---|---|---|---|
| Clamp axis behind the front face | 160 mm | ±15 | one view (two camera solutions disagree by 30 mm) |
| Furnace pivot (y, z closed) | 272, 392 mm | y ±15, z ±25 | z set by the 685 mm open height and a clean sweep |
| Furnace lift | 65 mm | ±20 | one frame (S4 3:56) |
| Guide housing size | 68 x 42 mm, top at 455 mm | ±15 | S8 figures without a scale |
| Body depth | 470 mm | ±45 | one view |
| Power button depth | y 30 mm | ±12 | the two 3/4 camera solutions give 13 to 36; S4 4:05 suggests about 40 |

Not modeled: the slide inside the guide (only 12 mm of the modeled carriage stays in the housing at
full lift), the spring mechanism, the air bearings, the motor and the encoder.

## Reproduce

```bash
D=cad/library/ta-instruments/DMA850
python $D/build.py --out $D/out --step                     # checks, then revB STEP files
xvfb-run -a -s "-screen 0 1920x1080x24" python $D/render.py --out /tmp/dma_out --video
python $D/validate_views.py --front <S4 frame at 0:33.8> --ghost <S3 DMA850_Left-Ghost_CAD.jpg> \
    --out /tmp/val --depths 360,400,430,470,520,580       # about 16 min on the runner
```
