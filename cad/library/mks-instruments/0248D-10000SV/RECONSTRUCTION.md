# MKS 0248D-10000SV: how the model was rebuilt (run 13, 2026-12-10)

MKS's 248D drawing and 3D files sit behind a sign-in, so the model is rebuilt by feature from public sources
(URLs in `part.yaml`; no third-party image or PDF is committed).

## Method

- **Drawing.** Figure 3 of the 248A/B/C manual is a 586 x 505 px raster. It is to scale: the 1.50 in. footprint
  spans 137 px in both views (3.596 px/mm), and its A spans 308 px, 85.65 mm, which is Table 1's 4 VCR row, so
  the figure draws the VCR version. Heights are scaled with B (3.38 in., 304 px); the drawn height is 1.6 % short
  at the footprint scale, so heights carry about +/-0.6 mm.
- **Parts list and catalog.** The manual names 8-32 x 0.50 socket-head screws, a 7/16-14 hex nut and size 3-902
  O-rings on the fittings. A 3-902 O-ring fits a 5/16-24 SAE/MS straight thread (Swagelok MS-01-140), so each end
  is an SS-400-1-2ST male connector (1/2 in. hex) with an SS-402-1 nut; the port geometry comes from
  `cad/library/swagelok/_swagelok.py`.
- **Photos.** Weak-perspective cameras (scale, elevation, azimuth, roll, offset) fitted to the silhouettes of
  MKS's 248D photo and two photos of a used Swagelok-version 248A (white backgrounds, segmented with OpenCV;
  coil leads and shadows masked). The fitted cameras give A, C, the block height, the hex length and the coil
  diameter.

## What the evidence pins down

Footprint 38.1, B 85.9, the 10-24 holes (25.4 apart, 7.9 deep), the 15.7 mm access hole, the screw, nut and
fitting sizes, and A = 70.1 over the fitting bodies: a stock SS-400-1-2ST seated on the block gives about 70.7
there (stud scaled from the catalog figure), and the 248A photo (fittings without nuts) measures 70.7. The
finger-tight nuts then stand at x = +/-42.29 (84.6 over the nuts) with the tube stops at +/-27.05. C = 12.7
(figure 12.7, photo 12.65); block 33.9 (photo 33.8).

## Still guessed

- What A spans: `build(a_over="nuts")` gives the literal reading (nut faces at +/-35.05). Measure a delivered valve.
- Coil diameter 26.4 from one 248D photo (Figure 3 draws 25.6, the 248A photo 25.9).
- Holes across the flow (bottom view projection), the coil-lead grommet (248A photos), lettering and chamfers.

## Validation (IoU / mean / 95th-percentile outline distance, mm)

| View | New | Old |
|---|---|---|
| Figure 3 front, body to coil | 0.978 / 0.24 / 0.90 (as drawn: 0.994 / 0.07 / 0.20) | 0.985 / 0.17 / 0.70 |
| Figure 3 front, whole (drawn with VCR ends) | 0.932 / 0.69 / 2.30 | 0.908 / 1.07 / 6.61 |
| Figure 3 bottom, block outline | 0.991 / 0.09 / 0.20 | 0.991 / 0.09 / 0.20 |
| 248A photo, label face (nuts off) | 0.971 / 0.30 / 0.99 | 0.954 / 0.49 / 2.25 |
| 248A photo, FLOW face | 0.970 / 0.32 / 1.17 | 0.955 / 0.48 / 1.69 |
| 248D photo, body to coil | 0.981 / 0.20 / 0.65 | 0.978 / 0.23 / 0.88 |

"As drawn" is the same model built with the figure's coil (25.6), screw heads (8.2 x 5.1) and no lead grommet:
the committed model departs from Figure 3 only where the 248D photo and the parts list say to. All 12 stated
and catalog dimensions match within 0.01 %.

## MKS's 248A file (issue 59, 2026-12-11)

MKS offers no CAD for the 0248D-10000SV itself. The 248D page's "3D Model Files" resource (sign-in) links MKS's own
STEP of a 248A with 1/4 in. tube compression fittings, `0248A_1-4TUBE.stp`, cached only (MKS's terms forbid
redistribution). It is in this part's frame as drawn: base at z = 0, flow along x, centered.

- **Confirmed:** the footprint, the port axis height C, the 10-24 holes across the flow (1.00 in. apart, 0.31 in.
  deep) and B.
- **Fixed from the file** (the body, where the file is better evidence than Figure 3's raster): B is 3.38 in.
  exactly (was rounded to 85.9); the block and collar make a 1.50 in. cube (collar top 0.2 mm higher) with the
  parting groove 1.30 in. up (0.9 mm lower) and 0.02 in. deep; the collar screws sit on a 1.60 in. circle at 45
  degrees (0.17 mm farther out); the tapped holes are drawn at the 10-24 major diameter, as the file draws them, so a
  screw model at its nominal size fits.
- **Kept, and drawn the file's way in `reconstruction(outline="cad")` for the checks:** the file's coil is 4.1 mm
  larger than Figure 3 and both photos show it, with its top 2.2 mm higher; its coil nut is an irregular hex about
  3/4 in. across the flats and 2.4 mm thinner than the parts list's 7/16-14 nut; and its fittings are simplified (a
  5/8 in. hex where the parts list reads as a 1/2 in. SS-400-1-2ST, the nut as a plain cylinder, a short tube socket
  with the stop 1.35 mm farther out, ends 6.02 mm closer in than our finger-tight Swagelok nuts). The variant also
  leaves out what the file does not draw: the orifice at the base, the FLOW marks, the coil-lead grommet and the
  edge breaks (the file's block and collar edges are sharp; the default keeps the photos' 0.3 mm corner fillets and
  0.5 mm collar chamfer).
- **Tight gates** (issue 48's targets, `scripts/traceparts/tight_gates.py`) for `outline="cad"` against the file:
  box 0.000 mm on every length, volume -0.02 %, 12 of 13 cylinders matched at 0.000 mm in radius and axis (the 13th is
  an internal passage the file draws as loose surfaces, not part of its solid), surface on the mating faces 0.0008 mm
  away from edges (0.088 at the block's corner fillets). Details in `part.yaml` (`tight_gates`).
- **Scripted gates** (issue 48's `check_fidelity.py` and `check_mating.py`, merged with PR 57, run 2026-12-12): as
  merged, `outline="cad"` failed only on the surface at those edge breaks (0.125 mm on the mounting face and 0.408 mm
  at the collar's top corners, which the hand check had excluded near edges). The variant now draws those edges sharp,
  as the file does, and passes with no exceptions: mating 0.000 mm (13 of 13), box 0.000 mm, surface 0.002 mm on
  mating faces and elsewhere, volume 0.00 %. `check_dimensions.py` passes its 19 drawing dimensions (worst 0.010 mm);
  issue 48's check of the tapped holes' minor diameter now checks the major diameter the model draws.
- **Open:** which coil, coil nut and fitting the 248D-10000SV ships with. A question draft for MKS is in
  `outreach/growth/mks-248d-cad-questions.txt`, for Sterling to send.
