# XW1E-BV402M-R (IDEC XW E-stop, ø40 push-lock turn-reset, 2NC, terminal cover): reconstruction notes

Reconstruction 15, 2026-12-10. Sources, numbers and uncertainties are in `part.yaml`; this note says how they
were found and what is still a guess.

**What changed.** Two errors in the earlier model: IDEC measures 47.2 and 48.7 from the panel's front face
(the gasket face), and the earlier model added the panel thickness, so its rear sat 3 mm too far back
(-51.7 instead of -48.7); and it had the block's 20.1 and 18.5 extents on the wrong sides. Reading the top
view showed that the 20.1 is not the block at all but the release latch on the operator base, on -X; the
block and cover are ±16.1 to ±16.8 wide with tabs to 18.5 between z -42.6 and -38.1. The model now has the
head with its 18 grip grooves and dome, the red skirt, the notched bezel, the gasket, the barrel, the
ribbed locking ring, the operator base with its shoulder and latch, the contact block and terminal cover as
a three-view visual hull, the eight M3 terminal screws and two slotted corner screws.

**Method.**
1. PyMuPDF on page 4 of the datasheet. One scale (1.1827 pt/mm, from the extension lines) fits 48.7, 47.2, 32,
   37 and 18.5 + 20.1 to 0.05 % in all three views.
2. The top view is a third-angle projection, so +X is up in it; the release latch sits on -X in both the top
   and the rear views, which confirms the sign (with -X up the top view's IoU drops from 0.977 to 0.947).
3. Outlines traced as filled silhouettes and shrunk by the line half width (0.12 mm). The rear assembly is the
   intersection of the side silhouette, the rear view's outline and the top silhouette; the cover's upper
   corners stay inside the head's ø40 outline, as the rear view shows.
4. `recon/fit.py` measures every printed dimension on the solid and the IoU against the three views, with
   the locking ring placed where the drawing shows it (1.4 mm behind the panel face).
5. `recon/photo.py` checks the model in perspective on a video frame (Galco TV, 0:25): a SAM 2.1 mask of the
   unit, a 6-DoF pose fitted by silhouette IoU at each focal length of a profile, and twelve named points
   (silhouette extremes and color boundaries) kept out of the fit as an independent reprojection check.

**What the evidence pins down.** Every printed dimension (matched on the solid), the head, skirt, bezel,
barrel, ring and base outlines, the block and cover in three views, and the terminal screw positions.

**What is still guessed or uncertain.**
- Groove depth on the head (0.8), notch and rib counts on the bezel and ring, screw-head height.
- The release latch's Y extent comes from the rear view; the shoulder's Y extent (±9) is a guess.
- In the video frame the bezel reads 0.5 mm larger in radius than in the drawing, and the ring's lower edge
  is 3.5 px (0.9 mm) off, because the ring sits wherever it was screwed (no panel). The drawing is kept.
- The video units carry their contact blocks without the terminal cover, so the cover is checked only
  against the drawing.

**Validation.** Drawing: side 0.982 IoU (boundary mean 0.15 mm, 95th percentile 0.27), rear 0.986 (0.11,
0.30), top 0.977 (0.18, 0.65); the earlier model scored 0.898, 0.877 and 0.870. Video frame: IoU 0.977
from the head to the operator base, boundary mean 0.6 px (0.16 mm), named points 1.5 px RMS, 3.5 px worst;
focal 2700 px (1500 to 3600, weakly constrained by a small, distant part); the earlier model scored 0.943.

**Integration.** `terminal_rear` moves from z -51.7 to -48.7; new datum `terminal_screws` (eight M3 at
z -47.2). The X envelope is -20.1 (latch) to +20.0 (head), and behind the panel -20.1 to +18.5. Mounted in the
FB1W-111Y box, the cover's rear sits 10.8 mm off the wall face.
