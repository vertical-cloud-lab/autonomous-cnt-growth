# NETZSCH TMA 512 Hyperion Supreme (BOM M92, option): reconstruction rev A

![Render of the reconstruction](render.png)

A parametric CadQuery model of NETZSCH's thermomechanical analyzer, reconstructed without vendor CAD:

- the body, bezel and tilted touch screen;
- the SiC and steel furnaces on the motorized hoist: the carrier lifts, then the furnaces swivel about the
  lift column while the tower only lifts. A `video` configuration has the unit in NETZSCH's videos: two
  SiC-type housings with the real unit's caps;
- the measuring head, the sample holder, pushrod and furnace necks, and the wire guard;
- the H2Secure option: the gas column (Select), and the H2Secure box with its H2/O2 sensor and the tube
  to the left-side port;
- the Select variant.

It is fitted to two brochure renders and to frames from NETZSCH's own videos (V7, V8, V9, S5 7:50 and
S10 27:07, cited by URL and time), scaled by the only
published size (600 x 600 x 650 mm, 86 kg; NETZSCH Japan TMA brochure 2026-07, p.25). The 20 checks in
`build.py` all pass. The silhouette IoU against the four closed reference views is 0.92 to 0.97; against
the raised-and-swapped frame it is 0.87 to 0.92 over its unpinned focal length.

- [`RECONSTRUCTION.md`](RECONSTRUCTION.md): method, per-view results, fitted dimensions, what is pinned
  down and what is still guessed, and the hand-offs for integration.
- [`part.yaml`](part.yaml): sources (URL, sha256, timestamps), intrinsics and errors per view, every
  dimension with its uncertainty, per-feature provenance and confidence, mating datums and checks.
- [`build.py`](build.py) (`--step DIR --json`), [`geom.py`](geom.py) (the numbers),
  [`render.py`](render.py), [`fit/`](fit) (the camera and dimension fits).
- [`out/`](out/README.md): STEP files for the closed, raised and swapped Supreme, the Supreme with the
  H2Secure box, and the Select with H2Secure; orthographic views, the states sheet and a turntable.
- Video (unlisted): [YFbTELANdCY](https://www.youtube.com/watch?v=YFbTELANdCY), the turntable, then
  the lift, swivel, lower and swap back, rendered at 3de760e. For the playlist "Autonomous CNT growth
  instrument: design progression". It supersedes 5I7HTiqa9GA, in which the tower turned with the
  furnaces.

Key numbers, in the instrument frame (x right seen from the front, y back from the front face, z up
from the bench):

| Item | Value |
|---|---|
| Sample (bore) axis | x −87.2, y 253.9; deck z 284.8 |
| Furnace underside | z 336.6 closed; 537.5 at the 200.9 ± 3.2 mm lift seen at S5 0:09 (full travel at least 214 ± 10) |
| Highest point | 686.6 closed; 887.5 as seen raised; plan for 936.6 (250 mm travel, as on the TMA 402) |
| Swivel | axis (−99.6, 442.6), 70.1° turn (by hand in NETZSCH's video); the SiC furnace parks 55 mm beyond the left side |
| Sample holder | Ø15 tube, rim at z 497.5, pushrod tip 503.5; raised, the furnace's neck hangs 8.6 mm above the tip |
| Robot loading | turned 33° (part way), a vertical corridor of radius 38 mm over the holder clears both furnaces |
| Gas | H2 inlet with safety valves on the rear (S1 p.9); left-side KF25 port (blanked on the video unit) most likely the gas outlet, piped to the H2/O2 sensor with H2Secure |
| H2Secure box | 269 x 296 mm on the bench beside the TMA, 342 mm tall with its sensor box |

**Height conflict:** at the published 600 mm width, the model's highest point is 5.6 % above the
published 650 mm, well outside the fit's uncertainty. Measured from the plinth's underside it is 1.5 %
above, the likeliest reading. See `RECONSTRUCTION.md`.

**Second furnace:** NETZSCH's video unit carries a second housing of the SiC type (77, 123 and 73 ± 4 mm
tall sections), not the shorter steel furnace of the brochure render. The default configuration keeps the
render's steel furnace. The `video` configuration models the unit in the videos: the second housing is
mounted like the first, and both carry the real unit's caps, which are smaller and have no dark lid. That
layout fits the raised-and-swapped frame better at every focal length (IoU 0.904 against 0.880 at
f = 2000 px).

Nothing of NETZSCH's is committed. PDFs are cited by URL and sha256, and video frames by URL and
timestamp. Every image here is a render of the reconstruction. The DMA option (M91) is reconstructed in
[`../../ta-instruments/DMA850`](../../ta-instruments/DMA850/README.md).
