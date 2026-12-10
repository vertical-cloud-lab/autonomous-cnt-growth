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

**What is still guessed.**
- Port plate sizes (± 3 mm). The side pad's saddle depth comes from Lesker's end view.
- Port cones and necks. Lesker's drawing draws these at KF40 size, so they are not used.
- The solenoid assembly. The video unit has its coil off, so it follows the schematic drawing (± 2 mm),
  and only its stated reach (31 mm) and height (33 mm) are exact.
- The inside (piston, spring, seals). The body is drawn solid.

**Integration.** `port_axial` and `port_side` are unchanged, so the exhaust group places it as before. The
side-port pad now stands 3.8 mm proud of the flat and is 73 mm square. The solenoid's DIN connector at
x = -78 needs cable room on the -x side, above z = 140. New datums: `bonnet_top`, `solenoid_connector`.
