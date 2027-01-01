# POC-261: does a needle-fed drop, filmed from the side, read pore structure on forests the group already has?

| | |
|---|---|
| Subsystem | metrology (pore structure) |
| Status | proposed 2026-12-31, rewritten 2027-01-01 for the side view with the needle kept in the drop (DEC-267), not run. Needs no equipment purchase: glass microcapillaries, a phone or lab camera with a macro lens, a backlight, a lab jack, hexadecane and dodecane, and BYU SEM time (about $440 to $600 in all, estimate: $80 to $120 of liquids, $90 to $180 of tubes, $270 to $300 of SEM and polishing) |
| Owner | to be named; plan drafted by Claude (agent), issue 122 |
| Traces to | REQ-261, REQ-263, RISK-261, DEC-261, DEC-262, DEC-263, DEC-265, DEC-267 |

## Decision this supports

**A gate before any station part is bought** (DEC-265, DEC-267), and the evidence for "fill first, then the drop"
(DEC-262). The method is Rob's (PR 124's list): a drop brought into contact and filmed from the side, no camera above,
a liquid that does not evaporate, a twin in place of the sample. The details are Claude's and PR 124's, and this test
checks them on real forests:

1. Can the volume a forest drinks be read from the side, against time, with a fixed foot?
2. Does that curve follow the fill model ([`side-view.md`](../../side-view.md), section 1.2), with one fitted pore
   size and, on a cut window, one plateau?
3. Does the liquid change a filled forest? (Bare forests collapse: Zhao et al. 2016, and PR 124.)
4. Do three pieces from one run give the same reading? This is the first measurement of the 8 % per-run model error
   that every run-to-run number in this study assumes.
5. Do two liquids read the same pore size, as the model says?
6. Does the oil wet the filled carbon fully? (PR 124's open point: one drop on a flat carbon-coated chip.)
7. **Can the wet front be seen from above at all?** A minute or two of video per forest kind. Rob expects not; if it
   can, the top camera (PS2, PS4, PS8 to PS10, now options) could come back as a cross-check.

The proposal must not assume a result. It can say the test is planned and cheap.

## How it works without a pump

PR 124's January test: "a small glass tube holding 2 uL of oil touched to the forest and filmed from the side as its
level falls". A glass microcapillary, the kind used to spot TLC plates, is held upright over the forest and lowered
until its liquid touches. The forest's capillary suction (hundreds of kPa on filled forests) is a thousand times the
tube's own pull (under 1 kPa), so the tube empties at whatever rate the forest drinks, through a foot the size of its
tip. The falling meniscus in the tube is the volume: in a 2 uL tube about 30 mm long, one pixel of 20 um is about
1 nL. No pump, no feedback, and the foot is fixed by the tip instead of held by the pump.

A 2 uL tube covers the circular phase of a 50 to 100 um forest (PR 124's reading, section 2 of `side-view.md`); 5 or
10 uL tubes, or refills, reach further. On a piece cut to a 6 x 13 mm window, a 50 um forest fills in about 3.6 uL, so
the whole curve and its plateau can be read (the reading the station will use). Taller forests take 27 to 53 uL to
fill; read their circular phase only.

## Pass and fail limits (agent-proposed, written before any data; Rob to set)

| No. | Criterion | Pass | If it fails |
|---|---|---|---|
| 1 | Volume readable from the side | the meniscus found automatically in at least 90 % of frames, to 2 pixels; the foot's width found in at least 90 % of frames | better backlight and focus; a USB microscope instead of the phone |
| 2 | The curve follows the model | residuals of the fit (`droplet/side_view.py`: the circular-phase reading, or the whole curve on a cut window) at most 3 % of the uptake over the fitted span | the model form is wrong for this forest type; fit an empirical law and calibrate it against SEM |
| 3 | A filled forest is unchanged | SEM of the wetted half against the dry half of the same piece, top view and cleaved side: spacing, density from image and height within 10 %, and no cells, cracks or bundles the dry half lacks | more filling before the drop; if no filling stops it, the test is not usable on that forest type |
| 4 | Repeatable | three pieces from one run, one hexadecane test each: D within 10 % (coefficient of variation). The spread, less the noise from criterion 1, is the first measured per-run model error (assumed 8 %) | find the cause (tip height, tip size, forest tops) before building |
| 5 | Two liquids agree | D for dodecane over hexadecane within 15 % of the ratio of their surface tension over viscosity (2.1); note dodecane's faster evaporation (about 18 Pa against 0.2 Pa) | wetting is incomplete, or the model misses a term; calibrate per liquid |
| 6 | The oil wets the carbon | hexadecane on a flat silicon chip given the same carbon filling, filmed from the side: contact angle 10 degrees or less | the capillary pressure has a cos(angle) factor; measure it per filling and carry it in the model |
| 7 | Top view, one or two minutes per forest kind | a phone held above during a test, with a desk lamp at two angles: an observer can mark the wet front in at least 90 % of frames | the expected result (Rob's list): the top camera stays an option only |
| 8 | SEM against drop | no limit: record the ratio of the SEM gap to the drop's gap per forest kind, the first calibration point | |
| 9 | Bare forest, one piece per height (optional) | expected to fail criterion 3 (PR 124: bare forests collapse); confirms it on the group's own forests | |

## What it needs

- **Forests:** filled pieces the group already has, about 50 um (chromatography) and about 500 um (collimator), and
  ultra-black if a filled one exists; three from one run for each kind, at least 8 mm wide for the circular phase.
  Cut one of each to a 6 x 13 mm window with a razor under a stereo microscope for the whole curve. One bare piece per
  height, optional (criterion 9). One flat silicon chip through the same filling (criterion 6). About 10 pieces.
- **Liquids:** n-hexadecane and n-dodecane, 99 %, 100 mL each (about $40 to $60 each, estimate). No silicone oil.
  Hexadecane melts at 18 C: keep the bottle above 20 C.
- **Tubes:** glass microcapillaries of 2, 5 and 10 uL, a box of each (about $30 to $60 a box, estimate), or the
  group's TLC spotting capillaries if their volume is known.
- **Holding and lowering:** a clamp on a lab jack or a manual z-stage (the group's), with the tube vertical.
- **Camera:** a phone with a clip-on macro lens, or a USB microscope, from the side at the forest's height, 1 to 10
  frames a second, a millimeter scale in the frame, and a backlight behind (an LED panel or a white phone screen
  through paper). A second phone for the one-minute view from above.
- **SEM:** BYU's Electron Microscopy Facility: about 8 h on the Apreo or Verios ($30 an hour) and 2 to 4 broad-beam
  polisher sessions ($15 each), from the facility's price list read 2026-12-31
  ([spreads-and-sem.md](../../literature/spreads-and-sem.md), part B).
- **Balance:** any 0.01 mg balance the group has, to weigh each piece (for the solid fraction) and to calibrate the
  tubes by weighing what they dispense.

## Method

1. Weigh each piece and photograph it. Note the room temperature at the start and end of each test (0.5 K changes
   D by under 1 %).
2. Fill a tube by touching it to the liquid; weigh it full and empty once per box to check its volume.
3. Mount the tube upright over the piece's center (the window's center on cut pieces). Start the side video with the
   tube's meniscus, its tip and the forest's top edge in the frame.
4. Raise the piece until the liquid touches the forest. Record until the meniscus stops (the window is full) or the
   tube is nearly empty; refill or change to a bigger tube for the next piece if needed.
5. On one test of each forest kind, film from above with the second phone for one to two minutes, with a desk lamp at
   a low angle and then from above (criterion 7).
6. Repeat with dodecane on a second piece of each kind. Put one hexadecane drop on the flat carbon chip and film its
   contact angle from the side (criterion 6).
7. Read the meniscus position and the foot's width in every frame, turn the meniscus into volume with the tube's
   calibration, and fit with `droplet/side_view.py` (the circular phase on uncut pieces; the whole curve and its plateau
   on cut windows), with the solid fraction from weighing or from the group's density for that recipe.
8. SEM, without touching the wetted region first: top view of the dry end, the wetted region and the boundary between
   them; then cleave across the wetted region and image the side at the top, middle and base. For the filled kinds, one
   broad-beam polished section each at mid-height through the wetted region and through the dry end.
9. Measure tube spacing and gaps with the image recipe in [spreads-and-sem.md](../../literature/spreads-and-sem.md)
   section B.4 (at least 10 fields at each height, nearest-neighbor distances, local thickness).

## Safety

Hexadecane and dodecane are combustible liquids (flash points about 135 C and 71 C) and aspiration hazards; use nitrile
gloves and microliter volumes, and keep them away from hot plates. Glass microcapillaries break into slivers: handle
them with tweezers and drop spent ones in the sharps box. Cleaving and cutting forests sheds nanotube debris: cut and
handle in a fume hood, as the group's nanotube rules require. The test needs no heat, gas or new equipment.

## Results

Not run yet.
