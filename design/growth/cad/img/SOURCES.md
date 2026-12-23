# Media sources: design/growth/cad/img

Every file here is a **Render** of the CadQuery model, not a photo. Bought parts are our reconstructions
from the makers' drawings (`cad/library`, never vendor CAD, rendered with `CNT_VENDOR_CAD=off`); the few
without a drawing yet are envelopes from vendor-listed dimensions.

| File | Tag | Shows | Made by |
|---|---|---|---|
| `overview.png` | Render | whole growth module on its bench, labeled | `cad/render.py`, PR 40 integration pass (2026-12-11; commit in `MANIFEST.json`) |
| `cutaway.png` | Render | reaction cell cut through the forest; tube outlet 10 mm upstream of the carrier; forest height x5 | `cad/render.py`, PR 40 integration pass (2026-12-11; commit in `MANIFEST.json`) |
| `exploded.png` | Render | exploded view along each part's assembly direction | `cad/render.py`, PR 40 integration pass (2026-12-11; commit in `MANIFEST.json`) |
| `load-grow.gif`, `load-grow.mp4` | Render (animation) | robot fork loads the carrier through the gate valve, gate closes, forest grows (x5) | `cad/render.py`, PR 40 integration pass (2026-12-11; commit in `MANIFEST.json`); the unlisted upload [youtu.be/irP3TIo13ns](https://www.youtube.com/watch?v=irP3TIo13ns) shows the earlier model (ab146f1) |

Re-rendered 2026-12-16 at ab5b7db on `claude/v4-mechanical-fixes` (issue 84, child 2), the same command: the V-groove stands, locator, hold-down, one-tube coil, flow switch and hoses now show. The hoses run out of the frame to the chiller, which stands on the floor beside the enclosure (step 11 of `build/ASSEMBLY.md` shows it). The unlisted upload of `load-grow.mp4` is from the earlier render.

Re-rendered 2026-12-23 at 2585ec7 on `claude/issue-72-20261223-0107` (issue 72, after PR 102), the same command: the LabJack T7 in the controls enclosure now hangs on two M4 x 14 screws through its floor keyholes (DEC-391).

Regenerate: `cd design/growth/cad && CNT_VENDOR_CAD=off xvfb-run -a python render.py --out img --only all` (environment in
`cad/requirements.txt`); hashes in `MANIFEST.json`.
