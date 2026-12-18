# Work log: build animations

Newest at the top. This folder keeps its own log: ping B was scoped to the design and media folders, so the
top-level `worklog.md` (shared with pings A and C on the same PR) wasn't edited.

## 2026-12-12: agent run ([Actions run 48961766285](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48961766285)), PR 70 ping B, resumed

- **Asked for:** Sterling's "Ping B, resumed" comment on PR 70. The first run stopped after the inventory. This run
  was to:
  - write the build-animation engine;
  - make the reaction chamber the centerpiece, from the CF cross to the heater stage, thermocouples, viewports,
    gas inlet and exhaust, ending in a leak check;
  - make one clip per custom piece or group, built in a person's order, with the tool and step on screen and
    transparency and camera moves so nothing important is hidden;
  - upload each clip unlisted, frames whole, and report the clip list and what didn't assemble.
- **Changed:**
  - [`engine.py`](engine.py), [`meshcache.py`](meshcache.py), [`lint_captions.py`](lint_captions.py) and
    [`summary.py`](summary.py);
  - nine clip scripts in [`clips/`](clips/), with a contact sheet and `steps.json` per clip in `out/`;
  - [`videos.json`](videos.json), the uploaded video IDs;
  - [`README.md`](README.md), and the clip column of [`custom_parts.md`](custom_parts.md).

  Commits on `claude/video-v3`: 11bfed0, 5adcbd9, d10ed46, f74f678, 853765a, 1d81565, 4db193b and the one that adds this log (the first run's inventory was 159023b).
- **Uploaded** (all unlisted, 1920 x 1080 at 25 fps): nine clips, 236 steps, 16.4 min in all; the table is in the
  README. The first gas-panel upload, `s7vYOc2CIeI`, is superseded by `JxT8Hp-TClY`. The upload token can't
  delete or edit videos, so the old one stays on the channel, unlisted.
- **Found:** listed in the README under "What didn't assemble, and the fixes":
  - the heater stage's upper Mo shield has to go on before the stem clamp;
  - the battery tray's screws differ between BOM line E828 and the panel model;
  - the in-situ probe has no written instructions, and its screws are driven from the tee's branch;
  - the IF-17 load shuttle isn't in the mechanical model;
  - the robotics parts don't draw their screws;
  - the carrier's size is still open (IF-01);
  - the in-situ and mechanical models use placeholders for the growth cell.
- **Frame checks:** every contact sheet was checked by eye, and doubtful steps at full size. Each clip's
  quick render was checked before its full render, and each full render again before upload.

  - **From the quick renders:**
    - Bench and frame: the gusset views were cropped, so they're now shot from further round. The deck plates
      were turning see-through, so they're now marked as ground.
    - In-situ probe: the reeds floated in place before their clamp was fitted, so the clamp now goes first. The
      feedthrough's air cable ran off the frame, so the view was changed.
    - Imaging mounts: the chamber crowded the stock frame, so it now appears after the stock step.
    - Robot fixtures: the fiducial was drawn white and is now black anodized.
  - **From the full renders** (18 shots in five clips, all re-rendered):
    - Robot fixtures: in five end-effector steps the gripper ran off the frame, and in step 12 the open hotel lid
      did. Those shots now frame the whole end effector, and the lid.
    - Reaction chamber: the pump valve's clamps and the bellows run ran off the frame, because their shots
      framed only part of what moves. They now frame every moving part. The claw clamps are now seen along the
      valve's axis, which brings them from 65 % to 72 % in view. The thermocouple is outlined while the camera
      holds on it.
    - Gas panel: step 11's top fittings ran off the frame. That shot now frames all of them. This clip had
      already been uploaded, so it was uploaded again (`JxT8Hp-TClY` replaces `s7vYOc2CIeI`).
    - Imaging mounts: the backlight post ran off the top and its base off the bottom, so those shots now frame
      the whole post. A lens clamp sat cut at the frame's edge while the filters went in, so the filters now go
      in before the camera's post. The light's screws were seen through a crowd of see-through parts, so that
      shot now frames the whole light.
    - In-situ probe: the reed clamp was too small to read with the whole sheath in view, so that shot now frames
      the cup end. The collar and drive steps were seen along the probe's axis, with the KF parts cut at the
      frame's edge. They now use a three-quarter view of the whole drive end.
- **Decided (working):**
  - geometry comes only from the models' own `build()` (stock blanks are the only drawn shapes);
  - torques appear only where a repo document gives one, and "Snug; no torque given" everywhere else;
  - leak checks are shown as procedures with their limits, never as results;
  - for the probe, imaging mounts, robot fixtures and safety panel, which have no written instructions, the clips
    follow those subsystems' design reviews, BOM notes and part docstrings, and say so on the opening card;
  - framing: each step's moving part and the assembly it attaches to stay whole in the view, and in close-ups
    only large context (bench, deck, breadboard, chamber) may run past the edge.
- **Unsure / blocked:**
  - the order for the four groups without written instructions is the agent's;
  - the playlist needs Sterling, because the upload token can't edit playlists;
  - deleting the superseded gas-panel upload needs Sterling too;
  - no clip has been checked against a real build.
- **Next:**
  - add the nine clips to the playlist "Autonomous CNT growth instrument: design progression" (Sterling);
  - write assembly instructions for the in-situ probe, imaging mounts and safety panel (assembly-instructions
    skill) and replay them against the clips' order;
  - reconcile E828's screws, and the heater build order in `cad/library/heatwave-labs/102746/render.py`;
  - add the IF-17 shuttle to the mechanical model, then re-render the at-line clip.
