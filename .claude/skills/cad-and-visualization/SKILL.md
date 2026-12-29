---
name: cad-and-visualization
description: Build parametric CAD of the CNT growth instrument as code that runs on the GitHub runner (CadQuery), check it (interference, clearances, line of sight, motion), export STEP and STL, and make 3D renders and animations rather than 2D sketches; a clip of a robot or machine at work shows its real planned path with the real arm or machine, tool, workholding and part. Also says how to hand CAD work to byu-vcl, which has the Onshape and printer credentials this repo lacks. Use when modeling a part or subsystem, when someone asks for a render, cutaway, exploded view or assembly animation, when exporting files for a shop or a printer, or when a design needs to go into or come out of Onshape.
---

# CAD and visualization

The model is code, so a correction is an edit and a re-run, and the design's reasons stay next to
its numbers. Ask for and make **3D renders and animations**, not 2D diagrams: agents did poorly at 2D
visuals and much better with CAD rendered in 3D (Kelvin's notes, issue 5; byu-vcl's
`visual-requests` skill).

## 1. Environment (tested on the runner, 2026-12-09)

```bash
export PIP_TIMEOUT=600 PIP_RETRIES=2
sudo apt-get update -qq && sudo apt-get install -y -qq xvfb ffmpeg gifsicle   # a stale index 404s without the update
/opt/hostedtoolcache/Python/3.12.*/x64/bin/python3 -m venv /tmp/cadvenv       # or: uv venv /tmp/cadvenv --python 3.12
/tmp/cadvenv/bin/pip install "cadquery==2.8.0" pyvista pillow imageio imageio-ffmpeg trimesh manifold3d \
    libigl python-fcl shapely pycollada scipy
```

- `python-fcl` and `scipy` are for the robotics model and the integrated animation's motion checks; without
  `python-fcl`, `check_all.py` fails the robotics model with "No FCL Available" (2026-12-11, PR 42).
- The runner's default Python (3.14) has no `cadquery-ocp` wheel; use 3.12.
- The checks need the second line: `libigl` for the fidelity gates' exact surface distances
  (`cad/library/fidelity_gates.py`), `python-fcl` for the robotics model's motion check (trimesh's collision manager),
  `shapely` and `pycollada` for `design/robotics/cad/fidelity.py`, `scipy` for the simulations (tested 2026-12-11:
  libigl 2.6.3, python-fcl 0.7.0.11, shapely 2.2.0, pycollada 0.9.3, scipy 1.18.1).
- CadQuery 2.8 needs `cadquery-ocp` 7.9 and build123d 0.14 needs OCP 8.0: they break each other in one
  venv. CadQuery is the default here because DAL's and byu-vcl's code uses it; build123d is fine in
  its own venv.
- No GPU: pyvista renders with software OpenGL under `xvfb-run`, about 0.25 s a frame at 720p.
- Add `calculix-ccx gmsh` (apt) and `mujoco` (pip) when the simulation skill needs them.

## 2. The model

1. **One parametric model per subsystem**, `design/<subsystem>/cad/model.py`, whose `build()`
   returns named parts. Each part carries its solid, material, color, BOM line, assembly step and
   explode offset. Every analysis and render imports `build()`; none keeps its own copy of the
   geometry (a copied outlet survived a redesign in DAL's CFD).
2. **Every dimension has a source** in the parameters block: datasheet, vendor STEP, drawing,
   measurement, a person's words, or `agent-proposed`. Keep a "measured vs. assumed" table in the
   subsystem README.
3. **Bought parts from the maker's CAD,** never illustrative stand-ins. Fetch the STEP at run time
   with its SHA-256; commit it only if its license allows. Check the drawn part's volume against the
   vendor's file. Where there is no vendor CAD, model from the maker's drawing and flag every feature
   not on the drawing as unconfirmed. A fit margin smaller than the uncertainty of its inputs is a
   failure, not a pass.
   **Fidelity gates** (issue 48; defaults of `cad/library/check_fidelity.py` and `check_mating.py`):
   mating features within 0.025 mm in diameter, 0.05 mm in position and 0.1 deg; every bounding-box
   length within max(0.1 mm, 0.1 %); the maker's faces within 0.1 mm of ours on mating faces and
   0.25 mm elsewhere; volume within 0.5 %. Measure each miss from the maker's STEP and drawing and fix
   it; list only the honestly cosmetic (threads, knurls, lettering) and file-vs-drawing conflicts in
   `part.yaml`'s `fidelity.exceptions` with a reason. Where the file contradicts its drawing, the
   drawing stays the default and a CAD-true variant (`build_kwargs`) is compared. Parts with no
   vendor file: `check_dimensions.py` against the drawing, a source for each dimension.
4. **Units:** millimeters in the model; say so in every export's README.

## 3. Check before rendering

The design checks itself on assembly every time it changes. Each check exits non-zero on failure,
writes a table next to the model, and runs again after any geometry change:

- **Interference:** exact OpenCascade booleans over every pair of parts, in every configuration
  (open, closed, loaded, robot at each waypoint). Zero overlap is the pass, except listed press fits.
- **Clearance** where something slides in or out (substrate carrier into the tube, indenter tip
  into its stage), against a limit with a source.
- **Line of sight** from every in-situ sensor to the substrate through opaque parts
  (design-for-x skill, section 2).
- **Motion replay** for every animation and robot path, without rendering, at a stated threshold
  (DAL used 1.5 mm) before any frame is drawn. A clip of a machine or robot at work also re-checks the
  exact frames it draws (section 5.2).
- **Tool access** and the buildability replay (assembly-instructions skill).
- Structural, thermal and flow checks import the same model (simulation skill).

For a large suite, run the checks one after another with a memory cap each
(`systemd-run --user --scope -p MemoryMax=4G -p MemorySwapMax=0 <cmd>`). DAL's runner was killed at
86 minutes running several solvers at once.

## 4. Exports

- STEP for the assembly and every custom part; STL for printed parts; a PDF drawing wherever a
  dimension, tolerance or finish matters to a shop. Mark every drawing "not checked" until a person
  checks it.
- File names carry the part and revision: `<part>_rev<X>.<ext>`. A README in the export folder
  lists each file, the commit it came from and the parameters used.
- Big binaries (long videos, heavy STEP files) go up as release assets, not into the tree
  (provenance skill).

## 5. Renders and animations

1. pyvista `Plotter(off_screen=True)` under `xvfb-run -a -s "-screen 0 1920x1080x24"`, white
   background, anti-aliasing, translucency only for parts that are see-through (quartz) or must be
   seen through.
2. Draw text with PIL on the finished frame, at each output's size, and say what the image is:
   "concept placeholder", "checked design at `<commit>`", or "render, not a photo".
3. Move parts along their real assembly paths; no human figures ("hands are implied by the parts
   moving"); introduce a cutaway only when the step goes inside.
4. Look at a contact sheet or the first still before rendering every frame.
5. Write an MP4 for video and a GIF under 5 MB for GitHub (`gifsicle -O3 --lossy`), and post a still
   with the GIF. With imageio 2.38, GIF `duration` is in milliseconds.
6. Run long renders in the foreground and push each finished piece; a backgrounded render dies with
   the runner. In every reply, say which visuals were not redone after a change.

### 5.1 Assembly animations: every step visible (issue 41)

A step the viewer cannot see teaches nothing. These rules apply to every assembly animation here; the
reference implementation is [`design/integrated/visibility.py`](../../../design/integrated/visibility.py),
used by [`animate_assembly.py`](../../../design/integrated/animate_assembly.py).

1. **Plan the camera from visibility, not by hand.** For each step, score candidate shots (12
   azimuths x 4 elevations, -10 to 60 degrees, plus the current direction). Frame each so the
   subject (the moving part and its joint) fills the free part of the frame: left of the BOM panel,
   below the title, above the legend. Score with a depth pass in the renderer: the visible fraction
   of the part and of its mating features with every fitted part opaque (so the view that needs the
   least ghosting wins), the part's on-screen size, how much of the joint faces the camera, how square
   the view is to the insertion path, elevation (about 30 degrees preferred) and the turn from the
   current shot. Score the part seated and 30 % of the way back along its path, and frame both, so the
   part is in view before its joint is made. Then apply that shot's ghosts and cuts, predict the fractions
   again, and if they fall short of the targets, try the next best (up to four) instead.
2. **Move the camera on eased paths.** Slerp the view direction, interpolate the distance
   logarithmically, and time it with smootherstep (no velocity or acceleration jump at either end),
   0.5 to 2.0 s by turn and zoom. Cut instead (a 0.45 s cross-fade) only when the turn is over 120
   degrees. Never jump-cut.
3. **Zoom in, then pull back.** Fasteners and small parts (bolts, screws, nuts, ferrules, clamps,
   centering rings, connectors; anything under about half the step's size) get their own close shot;
   the next fastener reuses it only if it is still on target there. After each step, pull back to the
   whole subassembly so the viewer sees where the step's parts sit. Open with an establishing shot of
   the whole cell, and show it again, with an orange box where it goes, before each subassembly goes in.
   A long motion (the robot's path) is filmed in segments, one per drive and one per stay at a station,
   each planned over several poses of the segment: close at a station, wide while driving, with whatever
   hides the gripper and carrier (the closed pod, the arm's own links) see-through. Moving parts are
   ghosted, never cut, since a section plane does not follow them.
4. **One transparency language for the whole video, with a legend in every frame that uses it:**
   - *Fitting now:* full color, orange feature-edge outline.
   - *What it fits to* (mates: fitted parts within 2 mm of the seated part): full color.
   - *Already fitted:* muted (color 60 % of the way to light gray).
   - *See-through:* anything that hides the active part or its joint in the planned shot, at 15 %
     opacity with back faces culled and gray feature edges. Walls, enclosures and qty-0 options use the
     same look, so see-through always means "look past this".
   - *Section cut* where the action is inside something: a plane through the part, facing away from the
     camera, clips a mate that hides at least 8 % of the part or joint, a part that encloses it (fills at
     least 55 % of six views from the part's center: the chamber), or a see-through box around it (the
     enclosure). The cut edge is drawn in red. Nothing fades or cuts abruptly: looks ease over 6 to 12
     frames.
5. **Text stays readable over translucent geometry.** Title, caption, BOM panel, tags and legend sit on
   backgrounds at least 96 % opaque (dark text on them keeps a contrast ratio above 7:1); a part's tag
   sits just above its projected box, not on it.
6. **Measure every frame, against targets.** In a second off-screen plotter that draws depth only, with
   twice the movie's field of view (so a part cut off by the frame edge counts as hidden), count the
   share of the active part's surface samples that face the camera, lie inside the frame and outside
   every text box, and have nothing drawn above 30 % opacity in front of them, out of those its own
   shape does not hide. Do the same for the mating features: surface samples of the part and of each
   mate within 4 mm of the other side (flange faces and rims, holes, tube ends, the seat under a part),
   with both sides of the joint in the own pass so faces the joint itself closes do not count. While the
   joint is made (the last 25 % of the approach and the seated hold), targets are **at least 70 % of the
   part and 90 % of its mating features in every frame**. Commit the per-step table
   (`out/visibility.md`), the per-frame log (`out/visibility_frames.csv`) and the planned shots with
   their scores, ghosts and cuts (`out/camera_plan.json`); fix or justify, in the table, every move
   below target.
7. **Iterate without drawing.** `animate_assembly.py --measure-only` plans and measures every frame
   without the beauty pass; `--steps 7,8 --parts A --preview --reuse-check` renders a few steps at
   640 x 360 in a few minutes for a contact sheet. Run the full render only when the table is clean.

### 5.2 Machines and robots at work: the real planned path, in 3D (issue 112)

**The rule:** a clip of a robot, machine tool, stage or transfer arm doing work shows the actual planned
path, run by the actual machine or arm, with the actual tool or gripper, workholding, stock and part, in
3D. In machining clips, material comes off as the tool cuts it. No flat toolpath diagrams and no stand-in
tools. Use the maker's CAD where its license allows, and label anything approximate. Check for
collisions, reach and leftover material before rendering, and list the problems found. Sterling's reason:
real 3D renders of the real machine, tools and parts are easier to give feedback on, and they let the
agent catch its own mistakes.

1. **The motion is the plan.** Pose every frame from the planner's own output (base pose, joint angles,
   gripper opening, G-code), the same samples the checks used. Never key a "looks right" move by hand.
   Draw the planned path in the scene: the tool center point's or cutter tip's path in 3D, the part
   already run solid and the part still to come lighter, with the approach, grip, place and via points
   marked, and a mobile base's path on the floor.
2. **The real machine and tool.** Render the maker's CAD where its terms allow (UR's ROS 2 meshes, BSD-3;
   Intel's RealSense meshes, Apache-2.0). Where they forbid publishing (Robotiq, McMaster-Carr, Omron;
   `libcad` refuses them in any process that renders), render the reconstruction from the maker's
   drawing and say so in the frame ("Hand-E: envelope model from Robotiq's drawing"). A box, cylinder,
   generic gripper or plain-cylinder end mill is a stand-in; a placeholder station or fixture says
   "placeholder" in its label.
3. **Everything that holds or is held.** The workholding (vise, chuck, fixture, hotel pocket, load-lock
   tray, shuttle seat), the stock and the part are in the frame with the tool, as they are at that
   moment. A cutter carries its holder and real geometry (diameter, flute length, corner radius), and
   the stock is a voxel, dexel or boolean model that loses material along the cut.
4. **Check before rendering.** Run the exact frames you will draw through the checks first: exact
   distances from every moving part to everything else (1.5 mm here), reach, IK error and joint
   margins, and for machining the material left against the finished part, gouges, and holder and
   spindle clearance. Render only when they pass; then show the closest approach in each frame, and
   list the problems found (fixed and open) in the clip's README, on its last card and in the reply.
5. **Keep the tool and the part in view.** Frame each segment on the tool, the part and its
   workholding (section 5.1's camera rules), make see-through whatever stands between the camera and
   them, and pull back only to show where the machine goes. A gripper a few pixels wide in a room-wide
   shot is not shown.

The reference implementation is [`design/robotics/cell/render_path.py`](../../../design/robotics/cell/render_path.py)
(S1 on the lab layout). G-code clips wait for the shared machining tool a digital-alloy-lab run is
building; until then they count as breaking this rule. The v5 status video's clips, checked against it:
[`media/narrated/2026-12-16-v5/path-rule-audit.md`](../../../media/narrated/2026-12-16-v5/path-rule-audit.md).

## 6. Starter script

[`scripts/cad_starter.py`](scripts/cad_starter.py) builds a placeholder hot-wall tube concept with
named parts, exports STEP and STL, runs the interference, clearance and line-of-sight checks, renders
a still and an exploded GIF and MP4, and writes `report.md` with masses, results, versions and the
commit. It runs in about 7 s. `--no-sight-hole` shows a failing check (the furnace blocks the height
sensor). Its dimensions are agent-proposed placeholders, not a design.

![Starter render: placeholder hot-wall tube concept](img/starter_still.png)

## 7. Onshape, printing and other hand-offs

This repo has no Onshape, Fusion, printer or Tailscale credentials (its `claude.yml`, checked
2026-12-09). byu-vcl has the Onshape API keys, the shared Onshape account, the lab Pis and the
approval-gated print workflow. To use them:

1. Commit the files here first (STEP, STL, the model script) and note the 7-character commit.
2. Write a hand-off note, `design/<subsystem>/HANDOFF-<tool>.md`: what to do (import these STEP files
   into the lab's Onshape folder, export Onshape document X as STEP, print this STL), the exact paths
   at that commit, what to bring back and where to commit it, and the checks to run (volume against
   the source, nothing hidden or missing).
3. Tell Sterling it is ready. He decides whether to post it as an `@claude` request on byu-vcl. Never
   post outside this repo yourself.

Notes for whoever runs it there:
- Prefer Onshape's REST API to the browser: Onshape's terms forbid automated access (section
  4(a)(ix)). byu-vcl's `CLAUDE.md` says the API key has returned HTTP 402 since 2026-10-29, yet
  byu-vcl imported seven documents over the API on 2026-11-05: try one cheap call before planning
  around either.
- Printing goes through byu-vcl's or DAL's print workflow, which a person starts with that repo's
  own print handle and a named approver releases. Write gated handles in words only, never with the
  at-sign. Slice for the nozzle actually installed.
- Vendor sites (McMaster-Carr, DigiKey, Mouser) often block the runner's datacenter address, and
  some block the lab Pi too (bom-and-sourcing skill). Fetch vendor CAD where it works; otherwise ask
  Sterling for the file.

## 8. Asking for a visual (for people writing requests)

Name the medium ("CAD-based render in 3D", "an MP4 I can pause"), link two or three examples of the
bar, give acceptance tests instead of adjectives ("no part passes through another at a 1.5 mm
threshold", "labels on every part"), give a time budget and ask for a plan first.

## Sources

- Issue 112 (Sterling, 2026-12-29): the planned-path rule of section 5.2, "real 3D renders with the real machine and tools and parts" in place of simulated stand-ins.
- byu-vcl PR 491 (open), skills `cad-renders` and `visual-requests`,
  [byu-vcl@f0f6ca2](https://github.com/vertical-cloud-lab/byu-vcl/tree/f0f6ca2/.claude/skills): the
  render recipe, PIL text, cutaway timing, no human figures, GIF size, "say which renders were not
  redone", and the two requests for the same atomizer visual.
- DAL PR 312 (open), skill `machine-design-visuals`,
  [digital-alloy-lab@8c6f035](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/8c6f035/.claude/skills/machine-design-visuals):
  one `build()` imported by every analysis, exact interference sweeps, memory caps, frame audits,
  "no illustrative parts", and the toolchain DAL ran for the desktop LPBF machine (PR 266).
- byu-vcl PR 234 (open) and PR 269, [byu-vcl@f910ed5](https://github.com/vertical-cloud-lab/byu-vcl/tree/f910ed5/ot2-overhead-camera/lid-mount)
  and [`hardware/vial-stirrer-cubxl` at 4549479](https://github.com/vertical-cloud-lab/byu-vcl/tree/4549479/hardware/vial-stirrer-cubxl):
  pairwise checks that exit non-zero, vendor STEP with SHA-256, Onshape REST sequence, CalculiX notes.
- Kelvin Chow's onshape-cad and fusion-cad skills,
  [minimal-qms-playbook@2a4288b](https://github.com/kelvinchow23/minimal-qms-playbook/tree/2a4288b/skills)
  (MIT, see [`../NOTICE.md`](../NOTICE.md)): vendor models over drawn ones, unconfirmed geometry
  flagged, BOM checked against the model, nothing hidden at export.
