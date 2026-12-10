# ASVQF25-24DC (vent valve, KF25, 24 VDC): reconstruction notes

Run 13, 2026-12-10. Sources, numbers and uncertainties are in `part.yaml`.

**What it is.** Lesker sells the HPS/MKS Series 145 Vacuum Sentry design. It has:
- an extruded hexagonal aluminum body (94 mm across flats);
- a bonnet: a hex plate, a cone and a boss, held by six M5 socket-head screws;
- two KF25 ports on bolted square plates, one on the end of the body and one on a hex flat;
- a 24 VDC solenoid with a DIN connector on top.

MKS's service video shows the same body, bonnet and plates on a 145-0025K (KF25).

**Method.**
1. Every size printed on Lesker's drawing is held fixed and matched exactly: the 70 mm port positions,
   74, 33, 47 and 31 mm, and the hexagon. The drawing is schematic: its own scale varies from 5.0 to
   6.0 px/mm between dimensions. So nothing else was read off it except the solenoid's layout.
2. SAM 2.1 masks of two frames of the video (0:14, the valve lying on its side; 2:56, the bonnet end on).
   The red shipping caps and the elbow were excluded from scoring.
3. A primitive model plus one pinhole camera per frame were fitted jointly. The fitted sizes were the
   body and bonnet lengths, the cone diameters, and the plate size and thickness.
4. The committed CadQuery body was projected through the same cameras: IoU 0.969 and 0.975, median outline
   error 3.6 and 2.0 px (about 0.6 and 0.3 mm).

**What the evidence pins down.**
- The envelope and both mating faces: stated, and matched exactly.
- The split of the length between body (79.6 mm) and bonnet (19.3 mm plate, cone to the 43 mm boss).
- The bonnet screws on the hex corners.
- The plates' square shape and four screws.

**What is still guessed** (after the second pass below).
- The heights inside: the seat lip, the chamber floor, the funnel, the bonnet's piston space and spring
  pocket, the piston's height, the diaphragm's membrane shape and the 10 mm stroke. The diameters are measured.
- The side plate's extent along the axis, the axial plate's size, and the port cones and necks.
- The solenoid assembly. The video unit has its coil off, so it follows the schematic drawing (± 2 mm),
  and only its stated reach (31 mm) and height (33 mm) are exact. The pilot passages are not modeled.

**Integration.** `port_axial` and `port_side` are unchanged, so the exhaust group places it as before. The
side-port pad now stands 3.8 mm proud of the flat and is 73 mm square. The solenoid's DIN connector at
x = -78 needs cable room on the -x side, above z = 140. New datums: `bonnet_top`, `solenoid_connector`.

## Second pass: the rebuild video measured (run 13 resume)

MKS's video is a rebuild of a 145-0025K: the bonnet comes off, the diaphragm, piston and spring come out,
and the side-port plate is unbolted. A fixed overhead camera films it all on one table. The frames stay in
/tmp; they are cited by time.

**Camera.** SAM 2.1 (small, CPU) masks of four frames; one pinhole camera per frame fitted to the model's
silhouette (roll scan about the valve axis, then Powell and Nelder-Mead on 1 - IoU plus an outline term).
The fits at 0:14, 2:56 and 9:42 agree on f = 2398 ± 10 px (1920 x 1080, 43.6 degrees across), so the zoom
never changed. The silhouette at 1:49 trades focal length against distance and gives 2447.
SfM was not used: the camera is fixed and gloved hands move the valve, so there is no static scene.

**Pose cross-check with feature matches.** DISK features matched by LightGlue (kornia 0.9.2), kept on the
valve (masks minus caps, elbow and gloves), test the silhouette poses independently of the silhouettes:
- **Transfer error.** Each match in one frame is cast onto the model in that frame's fitted pose and
  projected through the other frame's pose.
- **0:14 was wrong.** The first 0:14 fit was 61.5 degrees off about the valve axis: a hex-symmetric twin,
  because the caps that would show where the side port points are left out of the score. Its transfer
  error to 9:42 was 315 px.
- **0:14 corrected.** PnP from the 9:42 pose (2101 of 2229 matches, 1.5 px median) put 0:14 within
  1.2 degrees of 9:42, as the frames show. Polishing that pose on the silhouette gives IoU 0.9717, better
  than the twin's 0.9689. The transfer error from 0:14 to 9:42 is then 5.2 px median, 5.8 rms, 96 % within
  10 px (2225 matches; 0.18 mm/px).
- **1:49 refined.** The same check moved 1:49 by 5.1 degrees: transfer error 26.4 down to 7.2 px median,
  IoU 0.9592 up to 0.9607. With that pose, the flat diaphragm and plate read 90.7 and 54.9 (89.9 and 54.4
  before), inside their stated uncertainties, so the model keeps 89.5 and 54.
- 2:56 shares too little surface with 9:42 to match (17 matches). Its pose is checked by the bonnet screws
  instead.
- Scripts, prompts and fit results are in [`recon/`](recon/README.md); frames and masks are not committed.

**What the video settled** (the outside):
- The body is an extrusion with a boss on the side-port side. The boss is 80.6 mm wide, flush with
  the hex flat at x = 47, and meets the diagonal faces at x = 24.7. It shows end-on at 3:53, scaled by the
  hex face (6.913 px/mm from two pairs of flats).
- The side-port plate is a separate 73.2 mm plate, 6.9 mm thick like the axial plate, with brass screws.
  The first pass had merged the boss and plate into one pad 3.8 mm proud.
- The part-number label sits on the boss's side face (22.3 mm deep), with its 57 mm length along the axis.
  The first pass put it on the 60-degree flat, which the boss half covers.
- The six tapped holes in the body face are on R 46.4.

**Inside and the actuator** (diameters measured, heights agent-proposed):
- It is a diaphragm actuator. A 54 mm plate on the seat side clamps the diaphragm to a 61 mm piston, and
  the rubber ring between them seals on an annular seat lip (about 59 mm).
- The lip sits in a 75 mm bore, below an 84 mm counterbore that holds the diaphragm's flange under the
  bonnet. Inside the lip, a funnel leads to the 22 mm orifice and the axial port.
- The diaphragm is 89.5 mm across laid flat (1:49, scaled from the fitted camera) and 75 to 76 mm rolled
  on its piston (5:30, scaled from the bonnet's hex).
- The return spring is 42.7 mm OD and 147 mm long free, with about 10 turns (5:30, on the table).
- `actuator_pose(f)` lifts the plate, diaphragm center and piston by up to `STROKE` (10 mm,
  agent-proposed).
- `reconstruction("actuator", actuator_at=f)` gives the moving parts, and `"assembly"` gives the valve
  with them. Over the stroke they overlap nothing (0.000 mm3 at five poses).

**Scores** (same fitter and masks for both models):

| Frame | f, px | IoU first pass | IoU now | Outline median, px | Outline rms, px | Reprojection |
|---|---|---|---|---|---|---|
| 0:14 | 2401 | 0.9669 (twin pose) | 0.9717 | 2.0 | 7.7 | matches to 9:42 through the model: 5.2 px median, 5.8 rms (independent) |
| 1:49 | 2447 | 0.9552 | 0.9607 | 4.4 | 43.7 (stray mask pieces) | matches to 9:42 through the model: 7.2 px median, 9.2 rms (independent) |
| 2:56 | 2406 | 0.9606 | 0.9621 | 2.8 | 12.5 | six bonnet screws, rms 12.5 px (about 1.9 mm), independent |
| 9:42 | 2386 | 0.9687 | 0.9737 | 2.0 | 7.8 | label corners 11.5 px rms (label fitted here) |

**Hand-offs for integration.**
- `port_axial`, `port_side` and the other datums are unchanged. There is a new `seat` datum.
- The side plate's face moved from x = 50.8 to 53.9, so the side port's neck is 3.1 mm shorter. The KF25
  face is still at x = 70.
- The boss widens the body to ±40.3 on the side-port side, over the body's whole length.
- The growth cell's exhaust group places the valve by `port_side`. Its checks were rerun with this model
  on 2026-12-10. The valve's bounding box meets only its own KF25 joint hardware (`hw_vent_kf`), with zero
  overlap. 18 of the cell's 19 checks pass. The one failure, interference, lists only the CF joints
  already handed off (cell cross, stage flange, top, gate adapter) and nothing in the exhaust group.
  - That run drew the bellows hose (MH-QF-B24, run 12) as its crest-OD envelope. The hose is now 103
    separate convolutions, so each Boolean with it takes about 55 s and the full check no longer
    finishes in 28 min.
  - The real hose was checked separately against its KF clamps and has zero overlap.
