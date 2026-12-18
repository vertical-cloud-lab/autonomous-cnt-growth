# Videos (Run 4, structural)

Simulation, not measured. Uploaded unlisted to the BYU Vertical Cloud Lab channel; the upload token cannot edit
playlists, so Sterling adds them to "Autonomous CNT growth instrument: design progression".

| Video | ID | Made by | Notes |
|---|---|---|---|
| Growth bench mode shapes, as designed and braced (25 s, 600 frames, 1280 x 720, 24 fps) | `xIZ3ji1UkRA` ([link](https://www.youtube.com/watch?v=xIZ3ji1UkRA)) | `animate_modes.py` (2026-12-11, 1217 s for the full render on the 4-vCPU runner) | Ten modes: as designed 1, 2, 3, 4, 7, 8; recommended 5, 8, 9, 1. Mode 7 of the bench as designed (camera post) is seen from behind; it was re-rendered with `--only 0:7` after the camera views were added and spliced into the full render with ffmpeg (frames 240 to 299), which is what a full re-run of the committed script now produces in one pass. |

Rebuild (Python 3.12 venv with numpy, scipy, pyvista 0.49.3, imageio 2.38.2, CadQuery 2.8; ffmpeg; Xvfb):

```bash
CNT_VENDOR_CAD=off /tmp/sv/bin/python simulation/structural/render_meshes.py      # /tmp/run4_meshes.npz
CNT_VENDOR_CAD=off xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/sv/bin/python simulation/structural/animate_modes.py
```

The parts are the growth model's own reconstruction (never vendor CAD). The video file is not committed.
