# Integrated instrument

Scripts that read every subsystem's own model and records and check or show them together
(issue 9 integration, 2026-12-09). Nothing here keeps its own copy of a subsystem's geometry: each
script imports the subsystem's `build()` and parameters at run time. Units are millimeters.

| File | What it does | Output |
|---|---|---|
| [`check_interfaces.py`](check_interfaces.py) | 14 interface checks between the subsystems (carrier, transfer, heights, windows, ports, rooms, interlocks, data keys, purge volume, the at-line place); known open items do not fail the run, new failures do; `--plant-fault` must exit 1. `check_all.py` runs it | [`out/interfaces.json`](out/interfaces.json); explained in [`docs/interfaces.md`](../../docs/interfaces.md) |
| [`animate_assembly.py`](animate_assembly.py) | Checks the motion, then renders the animated assembly: the growth module's 19 steps, the cell with the robot's planned path, the exploded instrument | [`out/assembly.mp4`](out/assembly.mp4), [`out/assembly.gif`](out/assembly.gif), [`out/still_growth.png`](out/still_growth.png), [`out/still_cell.png`](out/still_cell.png), [`out/still_exploded.png`](out/still_exploded.png), [`out/motion_check.md`](out/motion_check.md) |

## Regenerate

```bash
# CadQuery venv: cad-and-visualization skill (Python 3.12, cadquery 2.8.0, pyvista, trimesh, python-fcl)
/tmp/cadvenv/bin/python design/integrated/check_interfaces.py
/tmp/cadvenv/bin/python design/integrated/animate_assembly.py --check-only      # motion checks only (about 1 min)
xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python design/integrated/animate_assembly.py --preview   # every 6th frame, 640 x 360, into /tmp
xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python design/integrated/animate_assembly.py             # about 6 min on the runner
# GIF for GitHub (under 5 MB) from the MP4
ffmpeg -i design/integrated/out/assembly.mp4 -vf "fps=5,scale=440:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle" -loop 0 /tmp/assembly_raw.gif
gifsicle -O3 --lossy=120 -o design/integrated/out/assembly.gif /tmp/assembly_raw.gif
```

The robot's arm meshes come from Universal Robots' ROS 2 description (BSD-3-Clause), fetched at run
time by `design/robotics/cad/model.py` with their SHA-256. Every frame says it is a render, not a
photo, and carries the commit it was rendered from. [`out/MANIFEST.json`](out/MANIFEST.json) records
the commit, the commands, the package versions and each file's hash.

## What the animation assumes

The placements it uses to put the subsystems in one room are agent-proposed (DEC-956) and listed in
[`docs/interfaces.md`](../../docs/interfaces.md) ("Placement used by the animation"): the growth cell
in line with the robot's load-lock tray, the robotics task's placeholder enclosure re-centered on the
growth bench, the camera train moved out of focus to clear its filters (IF-05), and the at-line station
on a placeholder riser with its seat at the robot's hand-off point. The robot's place at that station
fails the motion check (IF-17), so the animated path stops at the drive before it.
