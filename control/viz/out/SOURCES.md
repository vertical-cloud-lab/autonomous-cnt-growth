# control/viz/out: sources

Every file here is tagged **Simulation**: it is drawn from a simulated run's record by
[`../animate_run.py`](../animate_run.py), with schematic geometry rather than CAD. Nothing here is a
photo or a render of the instrument's design. MP4 files go to YouTube rather than into the tree.
`MANIFEST.json` holds each file's SHA-256 and the tool versions.

| File | Tag | What it shows | Made by |
|---|---|---|---|
| `baseline-still.png` | Simulation | Growth phase, 64.8 min into the baseline run (forest at 163 µm), from the furnace camera | `animate_run.py control/examples/runs/cnt01-20261209t080000z-001 --name baseline --contact-sheet` (SSAA, 1280 x 720), rendered at `dc26283` with the script as committed in `2af6498` |
| `baseline-contact.png` | Simulation | Six stills from load, purge, growth, unload, indentation and store | same run |
| `baseline-animation.gif` | Simulation | The whole baseline run at 560 x 315, every 4th frame, compressed with `gifsicle -O3 --lossy=80 --colors 128` | same run |
| `baseline-motion-check.csv` | check | Minimum clearance per robot move, sampled every 0.1 s, against 1.5 mm | same run (`--check-only` writes it too) |
| `gas-alarm-still.png` | Simulation | Three seconds into the safe stop after F03 GAS_ALARM, two minutes into growth | `animate_run.py control/examples/runs/cnt01-20261209t080000z-002 --name gas-alarm --aa fxaa --still-at SAFE_STOP+3` (FXAA), rendered with the script as committed in `ba92d34` while HEAD was `2af6498` (the commit its overlay shows) |
| `gas-alarm-animation.gif` | Simulation | The gas-alarm run at 560 x 315 | same run |
| `gas-alarm-motion-check.csv` | check | Its one robot move (the load) | same run |

Videos (1280 x 720, 25 fps):

- Baseline run: <https://www.youtube.com/watch?v=xdmFOJ1sN0M> (public, subscribers not notified).
  MP4 SHA-256 `695c1409925ccb3d342b52285d14ab6726d03a09aa5776de1591e122558a6aea`.
- Gas alarm: <https://www.youtube.com/watch?v=h4rANk_6Wh8> (public, subscribers not notified). MP4 SHA-256 `33a8f7a453c5e9984884fba8bd4d71f3305625cf784678e7c17f42d4fc8d35b2`.

Environment: Python 3.12.16 in a venv; pyvista 0.49.3, vtk 9.7.2, matplotlib 3.11.2, imageio
2.38.2, pillow 13.0.0, numpy 2.5.5; ffmpeg 8.0.1 and gifsicle 1.96 from apt. Rendering ran off screen
under `xvfb-run` with no GPU. SSAA took about 2.5 s a frame at 720p on the 2-vCPU runner (34 min for
the baseline's 810 frames), and FXAA about 1 s.
