# NETZSCH TMA 512 Hyperion Supreme (BOM M92, option): reconstruction rev A

![Render of the reconstruction](render.png)

A parametric CadQuery model of NETZSCH's thermomechanical analyzer, reconstructed without vendor CAD:

- the body, bezel and tilted touch screen;
- the SiC and steel furnaces on the motorized hoist (lift, then swivel);
- the measuring head, the wire guard and the H2Secure gas column;
- the Select variant.

It is fitted to two brochure renders and three frames from NETZSCH's own videos, scaled by the only
published size (600 x 600 x 650 mm, 86 kg; NETZSCH Japan TMA brochure 2026-07, p.25). The 15 checks in
`build.py` all pass, and the silhouette IoU against the reference views is 0.92 to 0.97.

- [`RECONSTRUCTION.md`](RECONSTRUCTION.md): method, per-view results, fitted dimensions, what is pinned
  down and what is still guessed, and the hand-offs for integration.
- [`part.yaml`](part.yaml): sources (URL, sha256, timestamps), intrinsics and errors per view, every
  dimension with its uncertainty, per-feature provenance and confidence, mating datums and checks.
- [`build.py`](build.py) (`--step DIR --json`), [`geom.py`](geom.py) (the numbers),
  [`render.py`](render.py), [`fit/`](fit) (the camera and dimension fits).
- [`out/`](out/README.md): STEP files for the closed, raised and swapped Supreme and the Select with
  H2Secure, orthographic views, the states sheet and a turntable.
- Video (unlisted): [5I7HTiqa9GA](https://www.youtube.com/watch?v=5I7HTiqa9GA), the turntable, then
  the lift, swivel, lower and swap back. For the playlist "Autonomous CNT growth instrument: design
  progression".

Key numbers, in the instrument frame (x right seen from the front, y back from the front face, z up
from the bench):

| Item | Value |
|---|---|
| Sample (bore) axis | x −87.2, y 253.9; deck z 284.8 |
| Furnace underside | z 336.6 closed; 537.5 at the 200.9 ± 3.2 mm lift seen at S5 0:09 (full travel at least 214 ± 10) |
| Highest point | 686.6 closed; 887.5 as seen raised; plan for 936.6 (250 mm travel, as on the TMA 402) |
| Swivel | axis (−99.6, 442.6), 70.1° turn; the SiC furnace parks 55 mm beyond the left side |

**Height conflict:** at the published 600 mm width, the model's highest point is 5.6 % above the
published 650 mm, well outside the fit's uncertainty. See `RECONSTRUCTION.md`.

Nothing of NETZSCH's is committed. PDFs are cited by URL and sha256, and video frames by URL and
timestamp. Every image here is a render of the reconstruction. The DMA option (M91) is reconstructed in
[`../../ta-instruments/DMA850`](../../ta-instruments/DMA850/README.md).
