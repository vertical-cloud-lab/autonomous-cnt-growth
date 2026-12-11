# KJL275808 (KJLC 275i convection gauge, KF40): reconstruction notes

Run 13, 2026-12-10. Sources, numbers and uncertainties are in `part.yaml`; this note says how they were
found and what is still a guess.

**What changed.** The earlier model was a vertical 40 x 40 x 75 mm box on a neck. The 275i manual (section
1.3) shows a different gauge: a 29.0 mm sensor tube lying horizontal, a 48.3 mm display head on one end,
104.7 mm overall, on a port stem whose fitting face sits A = 33.0 mm below the tube for NW40KF. The model is
now that shape: head, cone, tube, stem and KF40 flange, with the display, unit LEDs, the DE-9P connector
and a knurled thumbwheel.

**Method.**
1. Published sizes from the manual, held fixed: overall length, head and tube diameters, A.
2. SAM 2.1 (hiera base+, CPU) masks of Lesker's three 275i product photos, holes filled.
3. A primitive model of the photographed version (2.75 in. CF, A = 37.3) and one pinhole camera per photo
   (principal point at the center, no distortion), fitted jointly to the masks. The fit minimized
   (1 - IoU) plus a symmetric outline distance. Fitted: the head-cylinder length, cone end and diameter, the
   blend radius, the port position and the stem diameter.
4. Face features measured on the face-on photo and back-projected onto the face plane with its fitted
   camera.
5. The committed CadQuery head was projected through the same cameras for the IoU and outline numbers in
   `part.yaml`. Overlays were checked by eye in `/tmp`, because the photos can't be committed.

**What the evidence pins down.** The overall shape and every published size. The port position (68.1 ± 0.3
mm from the face), the cone (to 31.5 mm at 47.1 mm from the face) and the stem (12.4 mm) agree across the
three photos. The display window, LEDs and connector position on the face are within about 0.4 mm.

**What is still guessed or uncertain.**
- With the length and head diameter left free, the photos give 106.3 mm and 47.9 mm, against the
  published 104.7 and 48.3. The published values are kept. "1.9 in." is stated only to 0.1 in., so the
  head difference sits inside that rounding.
- The KF40 collar on the stem is a guess: no photo of a KF40 unit was found.
- The thumbwheel's size is approximate (± 0.7 mm), and the manual doesn't say what it does.
- The DE-9P body uses standard D-sub sizes, not measured ones.
- The head is drawn solid, though it is molded plastic around electronics.

**Integration.** The gauge now sticks out 68 mm toward the display side of the stem and 37 mm on the other
side, at 23 to 72 mm above the KF face. In `design/growth/cad/groups/exhaust.py` the display should face
the operator with the tube horizontal. The DE-9 cable plug needs about 45 mm clear in front of the face.
