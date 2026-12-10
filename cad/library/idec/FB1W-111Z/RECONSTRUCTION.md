# FB1W-111Z (IDEC FB one-hole control box, 76 type, beige): reconstruction notes

Reconstruction 15, 2026-12-10. FB1W-111Z is the beige FB1W-111Y: the same molding and the same IDEC drawing
(page 2 of the FB series datasheet labels the views "FB1W-111Y/Z"). `build.py` returns FB1W-111Y's geometry,
re-exports its dimension constants, and renames the operator-hole datum to `operator_hole`, which mates with
idec/HW1B-M1F10-S. Read `../FB1W-111Y/RECONSTRUCTION.md` for the method, what the drawing pins down and what
is still guessed.

**Validation.** `recon/fit.py` runs FB1W-111Y's check on this part's build, so the numbers are the same:
front 0.994 IoU, top 0.995, back 0.992; every printed dimension matched on the solid.

**Integration.** The same datum changes as FB1W-111Y (front-mounting and M4 hole positions, new
`rear_knockout` and `cover_screws`). The HW1B-M1F10-S behind its 3 mm cover reaches 10.1 mm off the wall
face, 7.6 mm above the floor.
