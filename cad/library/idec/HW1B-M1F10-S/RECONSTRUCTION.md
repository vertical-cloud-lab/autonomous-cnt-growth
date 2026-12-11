# HW1B-M1F10-S (IDEC HW flush pushbutton, 1NO, blue): reconstruction notes

Reconstruction 15, 2026-12-10. Sources, numbers and uncertainties are in `part.yaml`; this note says how they
were found and what is still a guess.

**What changed.** The earlier model was an estimate from IDEC's 22 mm family (bezel 29.8, 9 mm in front of
the panel, 49 behind, a 30 x 30 block), because IDEC's HW datasheet was not reachable. DigiKey hosts IDEC's
2019 HW catalog, whose flush-button page is a vector drawing, so every printed dimension and every outline
is now read from it: bezel ø29, button ø23.6, 13 in front of the panel's front face, 49.4 from that face to the
rear of one tier of contact blocks, a 41.4 high block, 29.4 for two blocks, □29.6, and the safety lever lock
reaching 25 above the axis. The model now has the bezel and button outlines, the barrel steps, the locking
ring with its rear lip, the 29.2 x 25.7 operator housing, the safety lever lock with its slot, the contact
block's side silhouette with both latch arms, and the two M3.5 terminal screws with their wire entries.

**Method.**
1. PyMuPDF on PDF pages 52-53. `get_drawings()` misses the long outline lines on page 52, so each view was
   rasterized and read on a millimeter grid instead. Each view has its own scale from its arrow tips
   (side 0.8891 pt/mm, front 0.8973, one-block rear 1.265); the printed dimensions agree with them to 0.03 %.
2. Outlines traced as filled silhouettes, simplified, and shrunk by the drawn line's half width (0.12 mm).
3. CadQuery: revolved (r, z) profiles for the bezel, button, barrel and ring; the contact block is its side
   silhouette extruded across the block's 19.85 mm width (from the bottom view); details added as features.
4. `recon/fit.py` measures every printed dimension on the built solid and computes the silhouette IoU against
   the side, front (two-block variant, as drawn) and one-block rear views.
5. `recon/photo.py` checks the bezel and button in perspective on a video frame: FA Laboratory,
   https://www.youtube.com/watch?v=FVfrPDwLAFQ at 3:20.37 (frame 6005), an HW1B-M1P10G lying on a table. That is
   the green push-in version, with the same bezel and button. A SAM 2.1 mask of the head, cut in front of the
   locking ring; a 6-DoF pose fitted by silhouette IoU at each focal length of a profile; and seven points on
   the near arc of the green face's edge (the button rim) held out as an independent check.
6. `recon/sfm_check.py` runs pycolmap on the same handheld shot (3:16.6 to 3:23.3, between two cuts; 36
   frames) for a focal length independent of the silhouette, with and without a radial distortion term.

**What the evidence pins down.** Every printed dimension (matched to 0.05 mm on the solid), the bezel, button
and barrel profiles, the ring, the housing behind it, the lever lock's outline and the block's latch arms.
The square □29.6 turned out to be the two blocks' mounting frame: the one-block rear view shows the operator
housing as 29.2 x 25.7 with R1.5 corners.

**What is still guessed or uncertain.**
- The ring's tooth count (12) and groove size, the screw-head height and the wire-entry openings' depth.
- The drawing's front view leaves out the ø29 bezel circle (a drafting simplification); the side view has it.
- The video frame shows the push-in variant, so only the bezel and button are checked in perspective; the ring,
  lever lock, housing and contact block are checked against the drawing only.
- The video frame's focal length. The silhouette profile peaks at 1400 px (1250 to 1550). SfM on the same shot
  registers 35 of 36 frames at 1.0 px but puts f at 1952 to 1962 px with no distortion term and 2236 to 2364 px
  with one (k1 0.16 to 0.28, varying between runs); the silhouette IoU there is 0.973 and 0.968. The shot is
  short, with 1.4k to 1.8k points, and the camera may refocus or zoom as it moves, so the two are not
  reconciled. The fit at 1400 px is kept; the model's dimensions do not depend on f.

**Validation.** Side 0.981 IoU (boundary mean 0.15 mm, 95th percentile 0.62), front 0.982 (0.14, 0.18),
one-block rear 0.985 (0.12, 0.50). The earlier estimate scored 0.754, 0.706 and 0.747. Video frame (bezel and
button): IoU 0.983, boundary mean 1.3 px (0.09 mm), 95th percentile 7.0 px (0.48 mm, along SAM's soft upper
edge); held-out rim points 3.5 px RMS (0.24 mm), 4.5 px worst; focal 1400 px (the IoU drops by 0.004 at 1250
and 1550; SfM on the shot gives 1952 to 2364, where the IoU is 0.973 to 0.968). The earlier estimate fits that silhouette as well (0.985), because pose and scale absorb an
axisymmetric head's proportions, but misses the held-out rim by 24 px RMS.

**Integration.** `button_front` moves from z 9.0 to 13.0 (the bezel's front; the button face is at 12.8).
New datums: `terminal_rear` at z -49.4 and `terminal_screws` (two M3.5, facing the rear). In the FB1W-111Z
box the block's rear sits 10.1 mm off the wall face, 7.6 mm above the floor, so the box's 54 mm inside height
has room; wires enter the block from the top and bottom.
