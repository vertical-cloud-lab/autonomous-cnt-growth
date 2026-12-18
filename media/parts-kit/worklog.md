# Work log: ping G (parts kit, threads and markings, the docking gap), 2026-12-12

PR 70, ping G (vcl-bot, approved by Sterling), run started 20:45 UTC with a six-hour box. Branch
`claude/video-v3-g-kit`, pushed to the hub `claude/video-v3`. Two helper agents worked in their own worktrees on
`claude/video-v3-g-threads` and `claude/video-v3-g-marks` and were merged in.

## The docking gap (Sterling at 5:58: "13 mm short? Why not fix this?")

- What it was: the plan's stop point. `design/robotics/cad/model.py` set `CHARGER_DOCK` to the room wall minus
  the station's depth minus a typed 13 mm. The check only asked that the contact strips lie somewhere under the
  robot, which holds for any stop within about 80 mm.
- What MiR says:
  - The robot docks by its contacts: it drives onto the plate until the pads under its front sit on the four
    contacts, then a CAN handshake over the two inner contacts starts charging (MiRCharge 48V operating guide v1.3,
    pp. 14 and 17 to 19).
  - MiR250 Specifications (2023):
    - p. 1: 25 to 28 mm ground clearance;
    - p. 4: ±3 mm docking to a VL-marker;
    - p. 5: 2,800 mm free in front of a charger, up to 44 s to dock and 8 s to undock;
    - p. 7: 700 and 350 mm from the marker to walls on the right and left;
    - p. 8: 550 mm free at each side.
- A second error found on the way: the cell drew the station as a box with its plate centered. MiR's plate is
  192 mm right of the unit's center (the library model, from MiR's Fig. 4.1).
- Changed:
  - `dock.py` (new) holds MiR's numbers with their pages, works out the docked pose from the pads centered on the
    short CAN strips, and checks the pose.
  - `model.py`: `charger_dock_x()`, and `CHARGER_UNIT_Y` = 1302 mm.
  - `cell.py`: the station is the library model.
  - `plan.py`: MiR's docking and undocking times.
  - `run.py` and `report.py`: the new check and its row.
  - `run_faults.py`: the new faults `pads` and `centered`.
  - `render.py`: the step wording, the new title, and a 5 s top view of the pads on the contacts at the end of the
    charging-spot clip.
  - Decision: DEC-716 (agent-proposed).
- Result:
  - The pads sit 5.4 mm inside each strip, and 2.4 mm inside at MiR's worst error.
  - The bumper is 12.6 mm from the face (9.6 mm at worst).
  - MiR's free spaces are clear.
  - The plate (23 mm with its contacts) is under the 25 mm clearance.
  - S4 takes 72.2 s (was 38.0 s) and S1 122.1 s (was 118.9 s).
  - The full run passes: exact check 0 failing pairs (S4's closest approach is 12.4 mm), MuJoCo carrier slip at
    most 0.41 mm, and 8 of 8 routes.

### What failed, and how it was fixed

1. The first full re-run had 24 failing pairs. The new `charging_plate` item had collisions on, and the robot's
   collision shape is its convex hull, which reaches the floor between the wheels. The robot drives over the plate
   by design, so the plate is now left out of the collision check like the floor. `dock.check()` tests the real
   rule instead: the plate's top (23 mm) under the MiR250's 25 mm ground clearance.
2. The log looked stalled. `check.run()` prints without flushing, so the log showed nothing for 10 minutes while
   the exact check ran. Its child processes had already finished. The output (`build/mjcf` being written) was the
   tell.
3. Rebase onto ping F's layout work. It conflicted in `run_faults.py`. Both sides were kept: F's `OUT` for the
   lab layout, and this run's nine faults.
4. The first push was rejected because the hub had moved. I fetched, rebased again, moved the main checkout's
   branch to the rebased commit (`git reset --keep`) and pushed.
5. The first charging-spot render ran its 5 s close-up to the frame's right edge (the station body cut by the
   frame). The close-up is now an inset with a border and a margin.
6. Re-renders of the charging-spot clip crashed with `X_GLXMakeCurrent BadAccess`: once when two renders started in
   the same second (`xvfb-run -a` handed both the same display), once at the close-up after the cell's frames, and
   every time in the MuJoCo clip. MuJoCo holds an EGL context in that process, and the close-up's pyvista windows
   use GLX. The close-up is now drawn first, in a spawned process (`render.py`, `_dock_detail`).

## The parts kit (Sterling at 7:56)

- `kit_data.py`:
  - Every bought line goes into six kits by BOM module, one box per vendor.
  - Shapes come from library reconstructions (vendor CAD off), stock blocks, plain ISO fasteners, or the subsystem
    models' parts.
  - A line with no shape is a closed carton.
  - The counts and subtotals are checked against `bom/cost.md`.
- `kit_render.py`:
  - Ping B's frame layout.
  - Each part comes out of its carton with a label at 48 px or more; small parts come out by the bag.
  - Each kit ends on a table with the count and the subtotal.
  - Every frame is checked for a white margin, so no subject is cropped.
- `check_clips.py`: checks frames, lengths and counts against `bom/cost.md`.

### What failed, and how it was fixed

1. The first data pass mapped screws to their host parts. The BOM's `cad_part` names the part a screw
   fastens, so R5a's M4 screws showed as the camera bracket. Fastener lines now take a plain ISO screw at the BOM's
   size, or one solid of a fastener set. They never take their host part.
2. The robot cell kit had 25 of 30 lines without shapes:
   - R1 and R2 name model parts that the meshcache robotics model doesn't have; they are now library composites
     (MiR250, ER-FLEX top module, UR12e-1300; Hand-E and coupling);
   - the stock lines are now blocks at the BOM's size;
   - the screws are now ISO shapes.

   11 lines stay cartons (cameras, Pi kits, extinguishers, tape, cable, hinges).
3. One mechanical line too many against `bom/cost.md`. M13b is marked dropped. Dropped lines are now left out,
   as `bom/rollup.py` does.
4. Two renders on the machine crashed at the kit table with GLX BadAccess when opening a second window. There is
   now one plotter per process, resized for the table.
5. Labels ran long: long vendor names, DigiKey part numbers and the date line. Vendor notes in parentheses are
   dropped, a part number that doesn't fit at 52 px uses 48 px, and the bottom band was shortened. Shortened text is
   logged in each `steps.json`.
6. The first full pass (growth 171 s, indenter 90 s, robot cell 55 s) still shortened 9 labels, one a DigiKey part
   number (`1939-USBC10KM302M0USBAMWHR-ND`), and showed small-part rows with a price but no name (lines without a
   part number). Vendor and part number now step down to 48 px and then wrap (a part number after a hyphen), the
   description takes three lines, and a row without a part number shows its description. A test over every line
   of every kit shortens nothing.
7. Two lines looked wrong: the molybdenum foil (bought as a 100 x 100 x 0.25 mm sheet) showed as the shield made
   from it, because the stock rule read inches only; and a $2,000 to $5,000 HeatWave part rode in the small-parts
   bag. Metric stock sizes and foil are read now, and a part of $500 or more always gets its own label.
8. The BOM grew while the clips rendered. The metrology and lab-layout modules arrived first (ping F), so a sixth
   kit takes them, with the station's shapes from `metrology/cad/station.py` (registered at run time, so ping B's
   `meshcache.py` stays as it was). Then ping E added the electronics, fab and tools modules (80 lines). The clips
   stop at the BOM of commit f7636cc: the full cut records it, and `check_clips.py` reconciles against
   `bom/cost.md` at that commit. A send-out measurement (MTR15) is a service and is left out like the X* lines.
9. All kits were re-rendered for 6 to 8, in a separate worktree with the threads and markings helpers' commits
   merged, so the robot-cell renders running in the main worktree were not disturbed.
10. The MTI furnace and the Alicat controllers came out in one gray. The loader read only a part's own `parts()`
    and otherwise fell back to the one-color build, while MTI's colored solids come from `build_parts()` and
    Alicat's from `cad/library/alicat/_mc.py` (a list of (name, solid, color)). `_parts_fn` now reads all three.
    The uploaded clips were not re-rendered for it (README, "Two limits").

## Threads and markings (Sterling at 9:43)

Three helper agents worked on `cad/library` in their own worktrees; their write-ups are
`cad/library/standards/THREADS.md` and `MARKINGS.md`. Every default build stays as it was (same volume, box, faces
and solids), so assemblies and their checks are unchanged; the detail is an option.

- Threads, two passes, 38 parts: `threads=True` cuts helical threads on McMaster's metric and inch socket screws,
  set screws, nuts and locknut, Lesker's CF bolt and stud sets and tapped holes, Swagelok's tube nuts, 1/8 NPT and
  panel threads, and the MKS valve's Swagelok ends. Where a maker's file draws its thread, the form, phase and
  run-out were fitted to it.
- Markings, 14 parts: `markings=True` adds engraved, raised or printed lettering and logos. They were measured from
  the makers' STEP files where those model them (Accu-Glass rim lettering, the DANGER sign, the Thorlabs breadboards'
  edge engraving, DRV225's LinEng) and taken from the makers' photos and renders where they don't (MiR, Alicat, MTI,
  KLA, NETZSCH), with the confidence stated in each `part.yaml`.
- The fidelity gates of issue 48 were re-run on all 113 cached parts: 54 pass, 10 explained, 49 FAIL (issue 48
  left 32, 32 and 49). All 22 changes are explained to pass: 20 of the 22 parts excused for threads and 2 of the 5
  excused for lettering. The FAILs are the same 49 parts, for other misses (`design/integrated/fidelity/vendor_vs_reconstruction.md`).

### What failed, and how it was fixed

1. `check_fidelity.py --all-cached` runs in one process and writes its JSON only at the end; on the loaded runner
   it was heading for 2.7 h. `cad/library/fidelity_queue.py` runs the same comparison in several processes, each
   claiming parts from a shared list and saving after every part: 106 parts on the tree with the threads merged,
   then the 7 parts the markings touched on the final tree.
2. The still's first render framed each panel with the previous panel's camera: pyvista renders only on a
   plotter's first screenshot. A `render()` before each screenshot fixed it.
3. The Swagelok nut's thread is inside the nut, so its panel cuts the tee on its center plane.
4. The markings option changed the TMA 512's `build.py`, so its output manifest went stale. Its default build is
   unchanged (the six STEP exports regenerate to the same solids), so the manifest was rewritten with a note, as
   issue 48 did for the same part.
5. The hub moved while the helpers' branches were merged in. It was merged rather than rebased onto, so the helper
   and render-branch commits that the records name (`c9c6a8f` in `out/videos.json`, `5213865` and `d3f7924` in the
   kit commit) keep their hashes.
