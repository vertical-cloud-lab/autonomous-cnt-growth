# Integrated instrument

Scripts that read every subsystem's own model and records and check or show them together
(issue 9 integration, 2026-12-09). Nothing here keeps its own copy of a subsystem's geometry: each
script imports the subsystem's `build()` and parameters at run time. Units are millimeters.

| File | What it does | Output |
|---|---|---|
| [`check_interfaces.py`](check_interfaces.py) | 14 interface checks between the subsystems (carrier, transfer, heights, windows, ports, rooms, interlocks, data keys, purge volume, the at-line place); known open items do not fail the run, new failures do; `--plant-fault` must exit 1. `check_all.py` runs it | [`out/interfaces.json`](out/interfaces.json); explained in [`docs/interfaces.md`](../../docs/interfaces.md) |
| [`animate_assembly.py`](animate_assembly.py) | Checks the motion, then renders the animated assembly: an establishing shot of the finished cell; the growth module's 19 steps; the cell (camera train on its post stack, at-line station, DMA 850 option, safety and control panel, 1179F gas cabinet), each brought in after a wide shot that marks where it goes, with the robot's planned path and the Hand-E's real finger pair; the exploded instrument, with the G200X option outside the room. Every shot is planned from visibility and every frame is measured (issue 41) | [`out/assembly.mp4`](out/assembly.mp4), [`out/assembly.gif`](out/assembly.gif), [`out/still_growth.png`](out/still_growth.png), [`out/still_cell.png`](out/still_cell.png), [`out/still_exploded.png`](out/still_exploded.png), [`out/still_section.png`](out/still_section.png), [`out/still_ghost.png`](out/still_ghost.png), [`out/motion_check.md`](out/motion_check.md), [`out/visibility.md`](out/visibility.md), [`out/visibility_frames.csv`](out/visibility_frames.csv), [`out/camera_plan.json`](out/camera_plan.json) |
| [`visibility.py`](visibility.py) | The camera planner and the visibility metric the animation uses: a depth-only second plotter with twice the field of view, surface samples per part, mates and joint points, the occluder search, framing into the free part of the frame, candidate scoring | imported by `animate_assembly.py` |

## Regenerate

```bash
# CadQuery venv: cad-and-visualization skill (Python 3.12, cadquery 2.8.0, pyvista, trimesh, python-fcl)
/tmp/cadvenv/bin/python design/integrated/check_interfaces.py
/tmp/cadvenv/bin/python design/integrated/animate_assembly.py --check-only      # motion checks only (about 7 min)
xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python design/integrated/animate_assembly.py --measure-only --out /tmp/m   # plan and measure every frame, no drawing
xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python design/integrated/animate_assembly.py --preview --steps 7,8 --parts A --reuse-check   # a few steps, every 6th frame, 640 x 360, into /tmp
CNT_VENDOR_CAD=off xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python design/integrated/animate_assembly.py             # the full render (see out/MANIFEST.json for its time)
/tmp/cadvenv/bin/python design/integrated/animate_assembly.py --report-only   # rewrite out/visibility.md after adding a reason to JUSTIFY
# the render writes about 90 MB; re-encode for the repo (text in the BOM panel stays sharp)
cp design/integrated/out/assembly.mp4 /tmp/assembly_render.mp4
ffmpeg -y -i /tmp/assembly_render.mp4 -c:v libx264 -preset slow -crf 25 -tune animation -pix_fmt yuv420p -movflags +faststart design/integrated/out/assembly.mp4
# GIF for GitHub (under 5 MB) from the render
ffmpeg -i /tmp/assembly_render.mp4 -vf "fps=2,scale=360:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=64:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle" -loop 0 /tmp/assembly_raw.gif
gifsicle -O3 --lossy=200 -o design/integrated/out/assembly.gif /tmp/assembly_raw.gif
```

`still_ghost.png` and `still_cell.png` are frames picked by eye from the full render (`STILL_AT` in the
script: frame number, step and callout); the script saves them when it draws those frames, and other
stills are chosen by rule (`Movie.pick_still`). The committed ones were taken from the render's MP4 with
ffmpeg (`select=eq(n\,FRAME-1)`), since the pick was made after the render.

The robot's arm meshes come from Universal Robots' ROS 2 description (BSD-3-Clause) and the wrist
camera's from Intel's RealSense repository (Apache-2.0), and the MiR250's body is DFKI's mesh
(BSD-3-Clause), all fetched at run time by
`design/robotics/cad/model.py` with their SHA-256. Every other vendor part in the render is a library
reconstruction (`build("drawing")` in `cad/library/`): the Robotiq Hand-E and its fingers, the KLA G200X,
the TA DMA 850, the AutomationDirect enclosure and DIN devices, the Banner and Mean Well parts and the
Matheson 1179F. No vendor file whose terms forbid redistribution is loaded. Every frame says it is a
render, not a photo, and carries the commit it was rendered from. Money captions (module totals, the R1
and robotics shares of the parts total, the science-case request) are read from `bom/bom.csv` and
`bom/cost.md` at run time. [`out/MANIFEST.json`](out/MANIFEST.json) records
the commit, the commands, the package versions and each file's hash.

## How each step is filmed (issue 41)

The camera is planned from visibility, not placed by hand: for each step and for each fastener or small part,
48 candidate directions are framed into the free part of the frame and scored with a depth pass (how much of the
moving part and of its mating features is visible with every fitted part opaque, the part's on-screen size, how
much of the joint faces the camera, how square the view is to the insertion path, elevation, and the turn from
the current shot); the best is then checked with its ghosts and section cuts applied and replaced by the next
best if it misses the targets. The robot's path is filmed the same way in segments, one per drive and one per
stay at a station: each segment gets the view that shows the gripper and carrier best over the whole segment
(close at a station, wide enough for the whole robot while it drives, with the closed pod see-through so the
carrier inside shows). The camera moves between shots on eased paths and cross-fades only for turns over
120 degrees. One transparency language runs through the whole video, with a key in the corner: the part being
fitted in full color with an orange outline, what it fits to in full color, parts fitted earlier muted, anything
in front of the action (and walls, enclosures and qty-0 options) see-through at 15 % with gray edges, and a red
outline where a section plane cuts open the chamber or an enclosure. Every frame logs the visible share of the
active part and of its mating features; [`out/visibility.md`](out/visibility.md) is the per-step table
(targets: 70 % and 90 % while the joint is made) and gives the reason for every move below target. The rules
are in the cad-and-visualization skill, section 5.1.

## What the animation assumes

The placements it uses to put the subsystems in one room are agent-proposed (DEC-956) and listed in
[`docs/interfaces.md`](../../docs/interfaces.md) ("Placement used by the animation"), and every one is
checked in [`out/motion_check.md`](out/motion_check.md):

- **Growth module:** the cell in line with the robot's load-lock tray; the robotics task's placeholder
  enclosure re-centered on the growth bench.
- **Camera train:** the in-situ task's `optics()` on the cell's +y viewport. The 62-932 lens is in focus on
  the forest through the viewport and filters with the filter cell clear of the flange by more than the
  in-situ standoff (IF-05 closed). It stands on its own post stack (BA2 base, PH6 holder, TR6 post); the
  BA2 overhangs the deck's +y edge, so a drawn 1/2 in. 6061 shelf screwed to the deck carries it. The
  shelf is an interface item for the growth and in-situ tasks, not yet a BOM line. No backlight: the cell
  has no window opposite the viewport (IF-04).
- **At-line station:** on a placeholder riser with its seat at the robot's hand-off point. The robot's
  place there fails the motion check (IF-17), so the animated path stops at the drive before it.
- **Commercial options** (BOM M90 and M91, qty 0, not in the baseline; drawn see-through): the DMA 850 on a
  drawn 600 x 600 x 750 mm bench beside the isolation table's west end. No floor in the 7 x 5 m room takes
  the G200X's 813 x 915 mm footprint beside the station clear of the robot's swept volume, so Part C shows
  it outside the room.
- **Safety:** the safety and control panel (`design/safety/cad/panel.py`, door off) on the north wall at
  the safety layout's x and center height, its NEC 110.26(A) working space checked clear; the 1179F gas
  cabinet with its two cylinders in the north-east corner, where the robotics room had its placeholder,
  checked against the robotics task's 500 mm gas-cabinet keep-out. The room is still the robotics task's
  7 x 5 m placeholder (IF-08: the safety layout drew 7 x 6 m).

The motion check replays the robot's planned frames with each part's collision mesh built once and
moved by its transform (checked against `Robot.posed()` on sample frames), so the slower, more detailed
robot meshes don't make the check rebuild a mesh hierarchy for every part of every frame.
