# POC-261: does a drop read pore structure on forests the group already has?

| | |
|---|---|
| Subsystem | metrology (pore structure) |
| Status | proposed 2026-12-31, not run. Needs no equipment purchase: a pipette, a phone or lab camera, hexadecane and dodecane, and BYU SEM time (about $400 in all, estimate) |
| Owner | to be named; plan drafted by Claude (agent), 2026-12-31, issue 122 |
| Traces to | REQ-261, REQ-263, RISK-261, DEC-261, DEC-262, DEC-263, DEC-265 |

## Decision this supports

**A gate before any station part is bought** (DEC-265), and the evidence for "infiltrate first, then the drop"
(DEC-262). It answers, on real forests, the five things the simulation could not:

1. Does the wetted spot show from above on a black forest?
2. Does the spot grow the way the radial soak-in model says, with one fitted constant?
3. Does the liquid change the forest? Zhao et al. 2016 saw that a bare forest "fractures and shrinks locally as the meniscus
   advances" ([droplet-physics.md](../../literature/droplet-physics.md)).
4. Do three twins from one run give the same reading?
5. Do two liquids give soak-in constants in the ratio of their surface tension over viscosity, as the model says?

The proposal must not assume a result. It can say the test is planned and cheap.

## Pass and fail limits (agent-proposed, written before any data; Rob to set)

| No. | Criterion | Pass | If it fails |
|---|---|---|---|
| 1 | Wetted spot visible from above | an automatic edge finder locates the spot's edge in at least 90 % of frames after the first second, with edge contrast at least 3 times the frame's noise; two analysts' edges agree within 2 pixels | try coaxial light and a low-angle ring light; if neither works, the side view alone (drop volume falling with time) is the fallback reading |
| 2 | The front follows the model | the radial soak-in fit (`droplet/model.py`, `fit_D`) leaves residuals of 3 % of the radius or less over the fitted span | the model form is wrong for this forest type; fit an empirical law and calibrate it against SEM |
| 3 | The forest is unchanged | SEM of the wetted half against the dry half of the same twin, top view and cleaved side: tube spacing, density from image and height within 10 %, and no cells, cracks or bundles that the dry half lacks | as grown: infiltrate first (the expected outcome); infiltrated: the drop test is not usable on that forest type |
| 4 | Repeatable | three twins from one run, one hexadecane spot each: soak-in constant D within 10 % (coefficient of variation) | find the cause (drop placement, needle height, edge finding) before building |
| 5 | Two liquids agree | the ratio of D for dodecane over hexadecane is within 15 % of their ratio of surface tension over viscosity (2.1) | the liquid's wetting is not complete or the model misses a term; calibrate per liquid |
| 6 | SEM against drop | no limit: record the ratio of the SEM gap to the drop's gap per forest type, the first calibration point | |
| 7 | Vapor | a weighed silicon witness 5 cm from a wetted twin for 1 h gains under 0.005 mg (if a 0.01 mg balance is at hand) | exhaust the station's box harder; keep the waste box shut |

## What it needs

- **Forests:** pieces the group already has, at least 7 x 15 mm, three from one run for each kind: as grown about 50 um
  (chromatography blanks) and about 500 um (collimator blanks), and the same two infiltrated (10 min at 900 C).
  That is 12 pieces. More kinds (ultra-black, 1 mm) if they exist.
- **Liquids:** n-hexadecane and n-dodecane, 99 %, 100 mL each (about $40 to $60 each, estimate). No silicone oil: it is
  hard to clean from the lab.
- **Dispensing:** a 0.1 to 2 uL pipette, or a 10 uL syringe with a blunt needle on a ring stand. Drop volumes: 0.2 uL
  on 50 um forests and 2 uL on 500 um forests, so each spot ends about 1.1 to 1.2 mm in radius (the drop's volume over
  the forest's pore volume) and three regions fit on one piece. Dodecane loses about 3 % of a 0.2 uL drop to evaporation
  in 3 min (estimate); note the time.
- **Camera:** a phone on a stand, or a lab USB camera with a macro lens, looking down, 10 to 30 frames a second, a
  millimeter scale in the frame, a ring light or a desk lamp. A second phone from the side if one is free.
- **SEM:** BYU's Electron Microscopy Facility: about 8 h on the Apreo or Verios ($30 an hour) and 2 to 4 broad-beam
  polisher sessions ($15 each), from the facility's price list read 2026-12-31
  ([spreads-and-sem.md](../../literature/spreads-and-sem.md), part B).
- **Balance:** any 0.01 mg balance the group has, for the weighing and the vapor check (optional).

## Method

1. Weigh each piece if a balance is at hand. Photograph it.
2. Lay out three regions along the 15 mm length: a dry end (the SEM reference), a hexadecane spot and a dodecane spot,
   at least 4 mm apart.
3. Start the camera. Bring the pipette tip to about 0.3 mm above the forest, at the spot's center, and let the drop
   touch. Record until the spot stops growing (under 3 min; hexadecane does not evaporate in that time).
4. Repeat for the second liquid on the same piece, and for all 12 pieces in random order.
5. Measure the spot's radius in every frame (the analysis in `droplet/model.py`: fit R(t) for D, then the spacing from D
   with the solid fraction from weighing, or from the group's density for that recipe).
6. SEM, without touching the wetted region first: top view of the dry end, the hexadecane spot and the boundary between
   them; then cleave across the hexadecane spot and image the side at the top, middle and base. For the two infiltrated
   kinds, one broad-beam polished section each at mid-height through the spot and through the dry end.
7. Measure tube spacing and gaps with the image recipe in [spreads-and-sem.md](../../literature/spreads-and-sem.md)
   section B.4 (at least 10 fields at each height, nearest-neighbor distances, local thickness).

## Safety

Hexadecane and dodecane are combustible liquids (flash points about 135 C and 71 C) and aspiration hazards; use nitrile
gloves and microliter volumes, and keep them away from hot plates. Cleaving forests sheds nanotube debris: cut and
handle in a fume hood, as the group's nanotube rules require. No heat, no gas, no new equipment.

## Results

Not run yet.
