# ASVQF25-24DC: video measurement scripts (run 13)

These are the scripts as they were run for the second pass. They measure MKS's rebuild video of the Series 145
Vacuum Sentry, "MKS Series 145 Vacuum Sentry Safety Isolation valve" (https://www.youtube.com/watch?v=K1dXmRcYOm8).
The video, its frames and the SAM masks are third-party material and derived images, so they are not
committed. The scripts expect them in `/tmp/r13/`:

- **Frames:** `/tmp/r13/vid/f1/s_NNNN.jpg`, extracted at 1 fps (`ffmpeg -i video.mp4 -vf fps=1 s_%04d.jpg`).
  Frame N is about N - 1 s into the video. The frames used are 0:14 (s_0015), 1:49 (s_0110), 2:56 (s_0177),
  3:53 (s_0234), 5:30 (s_0331) and 9:42 (s_0583).
- **Masks:** `/tmp/r13/vid/mNNN/<name>.png`, written by `sam_mask.py` (SAM 2.1 hiera small, CPU) from the
  box and point prompts in `prompts/pNNN.json`.
- **Model:** `pfit.py` builds the mesh from `../build.py` (`part="body"`) and renders silhouettes through
  a pinhole camera. The principal point is at the image center, pixels are square and no distortion is modeled.

| Script | What it does | Output |
|---|---|---|
| `fit2.py` | Silhouette fit per frame: roll scan about the valve axis, then Powell and Nelder-Mead on (1 - IoU) + 0.002 x mean outline distance. Takes `results/initNNN.json`. | `results/fitNNN.json` |
| `lm177.py`, `lm583.py` | Bonnet screw heads at 2:56 and label corners at 9:42, reprojected through the fitted cameras | printed |
| `hexmeas.py`, `boremeas.py` | Hex face lines and the bore profile at 3:53 (scale 6.913 px/mm from the flats) | printed |
| `kitmeas.py` | Diaphragm and plate laid flat at 1:49, scaled at the table plane under the fitted camera | printed |
| `meas331.py`, `spring.py` | Bonnet hex, piston and spring at 5:30 (scaled by the bonnet hex) | printed |
| `lg_match.py` | DISK + LightGlue (kornia 0.9.2) matches between two frames, kept on the valve mask minus caps, elbow and gloves | `.npz` (in /tmp) |
| `lg_check.py` | Relative rotation (essential matrix) and transfer error: each match is cast onto the model in its frame's pose and projected through the other frame's pose | `results/check_*.json` |
| `lg_pnp.py` | One frame's pose from another's by PnP on the matches cast onto the model, scored on the silhouette | `results/pnpNNN.json` |
| `lg_refine.py` | Local silhouette polish from a given pose (no roll scan) | `results/fitNNN_pnp.json` |

The transfer check found that `results/fit015.json` (IoU 0.9689) is a hex-symmetric twin, 61.5 degrees off
about the valve axis. `results/fit015_pnp.json` replaces it: IoU 0.9717, and a transfer error to 9:42 of
5.2 px median. `results/fit110_pnp.json` replaces `results/fit110c.json` at 1:49: transfer error 7.2 px
instead of 26.4. `results/fit015_old.json` scores the first-pass model with the fitter.
