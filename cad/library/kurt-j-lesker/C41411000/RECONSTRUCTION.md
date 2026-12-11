# C41411000 (Edwards PV40PKA right-angle valve, KF40): how the model was rebuilt (run 13, 2026-12-10)

**What it is.** Lesker's title, "VALVE,RIGHT-ANGLE,PVPK,PV40PKA AL,EP,BELLOWS SEALED", is the Edwards
PVPK range (Edwards item C414-11-000). The earlier model called it a Pfeiffer valve, which was wrong. It
is single acting: air opens it, a spring closes it. A bellows seals the shaft. It has a visual position
indicator (a pin under a transparent cover) and a microswitch in the top cap, which is operated when the
valve is fully open. Lesker sells it without the optional solenoid valve, and the air inlet is Rp 1/8
(1/8 in. BSP parallel), not NPT.

**Sources.**

- Edwards manual C411-11-885 Issue H, Table 2 and Figure 3. For the PV40PK right-angled valve: A 65,
  B 200.6, C 76.2, D 57.8, E 41, F 183 mm. The default model uses these six numbers exactly.
- Every other size was measured on the mesh behind Lesker's product-page 3D viewer
  (`inline3d/c41411000.iv3d`). It is tessellated from Edwards' own CATIA STEP (2018) and holds six parts:
  body, actuator, cap, indicator, plug and air fitting.
  - The mesh was decoded in /tmp and used to measure and check only. It is not committed, rendered or
    published.
  - Planar levels and radii read to about 0.01 mm. The vertices are quantized to 16 bits over the bounding
    box.
- Lesker's drawing (`C41411000.svg`) is a schematic of rectangles, so no sizes were taken from it.

**Where Table 2 and the CAD disagree.** The CAD's plug top is at 202.29, not B = 200.6 (+0.84 %). Its
indicator cover top is at 186.27, not F = 183 (+1.8 %). D reads 58.13 and E reads 41.20.

- `heights="table"` (the default) lowers the plug and shortens the cover to match Table 2.
- `heights="cad"` follows the mesh.

Which one the delivered valve matches is not known. Measure B on arrival.

**Features.**

- **KF40 flanges:** OD 55.0, 3.0 rim, 15-degree back taper, 38.0 bore, 41.3 × 2.6 ring-lip
  counterbore.
- **Necks:** 45.0 in the CAD, with R3 where they meet the block. The default is **41.0**, so the shared
  `QF40-150-C` clamp model (lip 41.2) clears it, as for CV0150SVQF. `build(neck_od=45.0)` is CAD-true.
  See the hand-off below.
- **Body and actuator blocks:** both 76.2 square.
  - The body block (z 27.75 to 97.10) has sharp edges.
  - A 0.25 mm parting gap over a 72.2 square spigot separates it from the actuator (z 97.35 to 158.50,
    R0.5 edges).
  - Four actuator screws on a 61.5 square: 6.0 holes through the actuator, 4.12 tapped holes 17 deep in
    the body. M5 is inferred from the tap size; the CAD has no screws.
- **Top cap** (z 156.95 to 176.57): a face relief map ray cast at 0.1 mm showed its sides are drafted
  (39.05 to 38.87 off the axis).
  - Each face carries 12 grip ribs on a 6.4 pitch. They are 0.55 tall and 3.6 wide at the bottom,
    shrinking to 0.14 and 2.1 at the top, with about 45-degree walls.
  - The corners are notched down to 163.55 over the cylinder screws (R6 about each screw), with an 8.0
    hole in each notch floor.
  - The indicator's transparent cover (11.0, flange 12.9) stands in a raised ring 15.13 / 11.15.
- **Microswitch plug:** 15.5 square at x = -28.3. Its top is flat at 199.77 and rises from y = 4.9 to
  202.29 on the gland side. The stepped cable gland points +y to 24.25 on an axis at z = 194.79. The
  fixing screw bore is 3.5, with a 6.0 × 2.0 counterbore.
  - The CAD names the plug an MPM 15AQ connector.
  - The manual says the socket is not polarized and fits in any of four positions. Terminals 1, 2 and 3
    are used; the earth terminal is not.
- **Air fitting:** a hex 15.86 across flats × 2.6, standing 0.5 off the body face, sitting in a
  13.2 × 1.45 counterbore. The Rp 1/8 bore is modeled at its 9.147 pitch diameter, as the CAD does.
- **Flow path:** chamber 69.7 from the seat plane (z 38.15) to 86.12, then a 60-degree cone. A 55.6 bore
  in the bellows boss runs up to the actuator floor at 103.5.

**Motion (guessed).** The CAD has no poppet. `reconstruction(poppet_at=f)` adds a pad (50 × 8), a
12-convolution bellows and a shaft, sized to fit the measured chamber. `f` runs from 0 (closed, on the
seat) to 1 (open). `part="poppet"` gives the moving parts alone. The pad lift `STROKE` = 10 mm is a guess
(about a quarter of the 38 mm bore; low confidence). `poppet_pose(f)` returns the lift and whether the
microswitch is operated (fully open only, as in the manual).

**Validation.** Done with /tmp tools: embree ray casting, 14 orthographic views (6 axis, 8 corner) at
0.25 mm per pixel.

- Silhouette IoU and outline distance both ways.
- The distance from every externally visible point of each surface to the other surface (400,000
  points each way).

| Variant | Mean IoU (14 views) | Worst view | Outline p95, mm | Visible surface p95, mm | Within 0.5 mm |
|---|---|---|---|---|---|
| CAD-true: `heights="cad", neck_od=45.0` | 0.9990 | 0.9984 | 0.25 (one pixel) | 0.126 | 99.65 % |
| `neck_od=45.0` (Table 2 heights) | 0.9968 | 0.9932 | 1.75 | 0.147 | 98.3 % |
| Default (neck 41.0, Table 2 heights) | 0.9927 | 0.9835 | 2.0 | 1.87 | 90.7 % |

- The CAD-true variant's axis views score 0.9995 (+x), 0.9994 (-x), 0.9985 (+y), 0.9986 (-y),
  0.9989 (+z) and 0.9990 (-z).
- The default's residual is entirely the deliberate deviations: the 2 mm thinner necks and the lower plug
  and indicator.
- Table 2 is met exactly: A, B, C, D, E and F, 0.00 %.

Per-view difference images and relief maps stay in /tmp.

**Still guessed.**

- The poppet, bellows and stroke.
- Which height set the delivered valve has.
- The actuator is modeled solid, so its 627 cm3 overstates the 1.45 kg mass.
- Not modeled: the plug's terminal block, the cap's lettering, and the 1.8-degree draft on the notch
  walls.

**Hand-offs for integration.**

- `design/integrated/fidelity/geometry_sources.py` lists this part as `D r1 drawing`. It is now a run 13
  reconstruction: Table 2 plus the CAD-checked mesh.
- `A`, `DATUMS["port_side"]` and `build()` are unchanged. The new datums are `pilot_port`, `indicator`,
  `connector` and `seat`.
- The air line is **Rp 1/8 (BSP)**, not 1/8 NPT. The growth BOM's pilot line from SE024D3XX needs an
  Rp 1/8 male adapter (or the Edwards solenoid kit).
- Microswitch: 24 V, 1.5 A, closed at fully open. Wire it as a position input.
- If the clamp model is rebuilt with a lip that clears 45.0, switch the default neck to the CAD's 45.0.
