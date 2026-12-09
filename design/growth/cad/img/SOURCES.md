# Media sources: design/growth/cad/img

Every file here is a **Render** of the CadQuery concept model, not a photo. Bought parts are envelopes
from vendor-listed dimensions or agent-proposed sizes until vendor drawings replace them.

| File | Tag | Shows | Made by |
|---|---|---|---|
| `overview.png` | Render | whole growth module on its bench, labeled | `cad/render.py` at ab146f1 |
| `cutaway.png` | Render | reaction cell cut through the forest; tube outlet 10 mm upstream of the carrier; forest height x5 | `cad/render.py` at ab146f1 |
| `exploded.png` | Render | exploded view along each part's assembly direction | `cad/render.py` at ab146f1 |
| `load-grow.gif`, `load-grow.mp4` | Render (animation) | robot fork loads the carrier through the gate valve, gate closes, forest grows (x5) | `cad/render.py` at ab146f1; MP4 uploaded unlisted (preliminary) as [youtu.be/irP3TIo13ns](https://www.youtube.com/watch?v=irP3TIo13ns) |

Regenerate: `cd design/growth/cad && xvfb-run -a python render.py --out img --only all` (environment in
`cad/requirements.txt`); hashes in `MANIFEST.json`.
