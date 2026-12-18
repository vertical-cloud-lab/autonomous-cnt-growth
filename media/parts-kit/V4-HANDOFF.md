# v4 hand-off: parts kit, docking fix, threads and markings (PR 70, ping G)

For the v4 narrated video. It answers three of Sterling's comments on v3:

| Comment | What changed | Clips |
|---|---|---|
| 7:56: "I'd like to see all of the parts laid out / taken out from boxes (with labels ...)" | Every bought part comes out of its vendor's box with vendor, part number and BOM price, kit by kit | the parts-kit clips below |
| 5:58: "13 mm short? Why not fix this?" | The MiR250 now docks as MiR specifies: its pads rest on the charger's contacts | the S4 and charging-spot clips |
| 9:43: "don't skimp on getting threads and labels highly accurate" | Threads and makers' markings in the parts library | see "Threads and markings" |

Every visual is a RENDER (CAD) or SIMULATED (MuJoCo) frame of 1920 x 1080, with the tag in gray at the bottom
left. Titles are 64 px; the other text is 48 px or more. Each frame was checked whole, with no subject touching the
edge (`check_clips.py`; the cell's contact sheets; the marks clip's close-ups are cut from larger parts on purpose, and
its whole parts are checked clear of the edge in `out/marks/steps.json`). Clips are unlisted on the BYU Vertical Cloud Lab channel. Please
add them to the playlist "Autonomous CNT growth instrument: design progression".

## Clips

| Clip (contact sheet) | Video ID | Length | What it shows |
|---|---|---|---|
| [`out/full/full.mp4`](out/full/contact_sheet.jpg) | [YX33mS3i3WU](https://youtu.be/YX33mS3i3WU) | 8:40 | Every bought part, unboxed: an opening card, the six kits, a closing card with each kit's count and subtotal (309 lines from 34 vendors, $264,416 to $383,481) |
| [`out/growth/growth.mp4`](out/growth/contact_sheet.jpg) | [hVKqXEykj4I](https://youtu.be/hVKqXEykj4I) | 2:52 | Growth module kit: 125 lines from 12 vendors (MTI furnace, Lesker vacuum parts, HeatWave heater, Accu-Glass feedthroughs, Alicat controllers, Swagelok valves), $49,804 to $60,376 |
| [`out/in-situ/in-situ.mp4`](out/in-situ/contact_sheet.jpg) | [hBnYxr6JruU](https://youtu.be/hBnYxr6JruU) | 0:44 | In-situ imaging kit: 24 lines from 6 vendors, $7,508 to $7,579 |
| [`out/mechanical/mechanical.mp4`](out/mechanical/contact_sheet.jpg) | [lGm6C5zlrs4](https://youtu.be/lGm6C5zlrs4) | 1:30 | Custom at-line indenter kit: 58 lines from 9 vendors (Thorlabs stage, load cells, telecentric lens), $19,229 to $20,392 |
| [`out/robotics/robotics.mp4`](out/robotics/contact_sheet.jpg) | [HYr1IENSUSk](https://youtu.be/HYr1IENSUSk) | 0:55 | Robot cell kit: 30 lines from 6 vendors (MiR250 with UR12e, Hand-E, MiR Charge 48V), $126,300 to $192,672 |
| [`out/control-safety/control-safety.mp4`](out/control-safety/contact_sheet.jpg) | [GCJa3qVHRcY](https://youtu.be/GCJa3qVHRcY) | 1:54 | Control and safety kit: 59 lines from 15 vendors, $27,144 to $32,955 |
| [`out/metrology/metrology.mp4`](out/metrology/contact_sheet.jpg) | [-YcIE0xGgV8](https://youtu.be/-YcIE0xGgV8) | 0:34 | Thickness station and lab benches kit: 13 lines from 6 vendors (Film Sense FS-8, Zaber stages), $34,432 to $69,507 |
| [`out/marks/marks_clip.mp4`](out/marks/contact_sheet.jpg) | [c7hM7PXaPX8](https://youtu.be/c7hM7PXaPX8) | 0:34 | Threads and makers' marks: the six parts of the still, each turning for 5 s under a one-sentence title, then the still for 4 s |
| [`design/robotics/cell/out/clips/dock_cad.mp4`](../../design/robotics/cell/out/clips/dock_cad_sheet.jpg) | [Swgyo0bvYxo](https://youtu.be/Swgyo0bvYxo) | 0:22 | The MiR250 drives onto its charger until its four pads rest on the four contacts; then 5 s from above, body hidden: 5.4 mm to spare, bumper 12.6 mm from the charger. Replaces v3's `dock_cad` |
| [`design/robotics/cell/out/clips/dock_mujoco.mp4`](../../design/robotics/cell/out/clips/dock_mujoco_sheet.jpg) | [3u3YUGUWGYU](https://youtu.be/3u3YUGUWGYU) | 0:22 | The same docking simulated in MuJoCo, ending on the same top view |
| [`design/robotics/cell/out/clips/S4_cad.mp4`](../../design/robotics/cell/out/clips/S4_cad_sheet.jpg) | [-dZWbfJg10s](https://youtu.be/-dZWbfJg10s) | 0:21 | S4, back onto the charger in 72 s, 44 s of it docking (MiR's time), CAD render |
| [`design/robotics/cell/out/clips/S4_mujoco.mp4`](../../design/robotics/cell/out/clips/S4_mujoco_sheet.jpg) | [FRqHgCk-jbk](https://youtu.be/FRqHgCk-jbk) | 0:21 | S4 simulated in MuJoCo |

The MP4s are not committed (they are on YouTube); each clip's contact sheet and `steps.json` (every line on screen, its source and its time) are.

## Threads and markings

[`out/marks/marks_still.png`](out/marks/marks_still.png) (1920 x 1080, RENDER) is one still for scene 21, and the clip
[c7hM7PXaPX8](https://youtu.be/c7hM7PXaPX8) turns each of its parts for 5 s before holding it: three
threads and three makers' marks, drawn from the library's own reconstructions with no vendor CAD. Its record, with
the parts and the checks, is [`out/marks/marks_still.json`](out/marks/marks_still.json).

| Panel | Part | What it shows |
|---|---|---|
| M5 x 0.8 screw thread | McMaster-Carr 91292A125 | the helical M5 thread, with its run-out under the head |
| 1/4-28 CF bolt and nut | Kurt J. Lesker HBS25028138 | the bolt, its nut and two washers, made up as on a 2.75 in. CF flange; the thread runs along the shank |
| 7/16-20 nut, cut open | Swagelok SS-400-3 | one nut of the union tee cut on its center plane: the nut's and the body's threads in section |
| Alicat logo | Alicat MC-1SLPM-D-DB9M | the red Alicat mark and "SCIENTIFIC" on the face plate |
| MiR charger wordmark | MiR Charge 48V | the gray MiR wordmark on the charger's front |
| MTI furnace labels | MTI OTF-1200X-S | the DANGER and WARNING labels, MTI's badge and the OTF-1200X letters |

The fidelity gates of issue 48 (mating features within 0.025 mm, surface within 0.1 mm on mating faces) were re-run
on all 113 parts with a cached maker's file:

| Status | Issue 48 | Now |
|---|---|---|
| pass | 32 | 54 |
| explained (a written exception) | 32 | 10 |
| FAIL | 49 | 49 (the same parts, for misses other than threads or lettering) |

All 22 changes are explained to pass. Of the 22 parts excused for threads, 20 pass; 91292A126 keeps a narrow
exception for mesh triangles in McMaster's file, and SS-400-3 stays explained because Swagelok's file draws no
thread to match. Of the 5 excused for lettering, 2 pass (the DANGER sign 7592T663 and the Accu-Glass 100791);
100201 keeps only its slit exception, and the Thorlabs breadboards MB3030/M and MB3060/M keep an exception only on
the THORLABS logo's 24 small arcs (the part numbers are fully checked). Threads are drawn on 38 parts and makers'
marks on 14; the default builds are unchanged, so assemblies stay light.

## Numbers and where each comes from

| Number | Value | Source file |
|---|---|---|
| Bought lines in the kits | 309 lines from 34 vendors, $264,416 to $383,481 | `out/full/steps.json`, `out/kit.json` |
| Left out (made in the BYU shop, services, drawn parts) | 39 lines, $25,343 to $68,575 | `out/kit.json` (`excluded`) |
| Kits plus left out | 348 lines, $289,759 to $452,056, as `bom/cost.md` at f7636cc | `out/checks.json` |
| Drawn vs. closed cartons | 251 drawn, 58 cartons (no 3-D model yet) | `out/kit.json` (`modeled`, `not_modeled`) |
| Growth kit | 125 lines, 12 vendors, $49,804 to $60,376 | `out/growth/steps.json` |
| Robot cell kit | 30 lines, $126,300 to $192,672 (the MiR250 and UR12e package is a quote placeholder, $110,000 to $170,000) | `out/robotics/steps.json` |
| Pads on the contacts at the docked pose | 5.4 mm inside each strip; 2.4 mm at MiR's worst +/-3 mm docking error | `design/robotics/cell/out/results.json` (`dock`) |
| Bumper to charger | 12.6 mm (9.6 mm at the worst docking error) | same |
| Charging plate under the robot | top 23 mm, under the MiR250's 25 mm ground clearance (MiR250 Specifications, p. 1) | same; `design/robotics/cell/dock.py` |
| Charger moved | its center to y = 1302 mm, so the plate (192 mm right of center) lies under the robot | `design/robotics/cad/model.py` (`CHARGER_UNIT_Y`) |
| S4 / S1 | 72.2 s (was 38.0 s), 44 s of it docking / 122.1 s (was 118.9 s), 8 s undocking | `design/robotics/cell/out/results.json` (`times`) |
| Collision check, all four trips | 0 failing pairs; 45,728 positions, 381,668 distance queries; closest 2.3 mm (S1 to S3), 12.4 mm (S4) | same (`exact`) |
| Planted faults | 9 of 9 caught, two of them new for the docking fix (`pads`: the robot stops 10 mm short, a pad 4.6 mm off its strip; `centered`: the charger back where it was, a pad 182.5 mm off) | `design/robotics/cell/out/planted_faults.json` and `checks.md` |
| Thread-excused parts that now pass | 20 of 22 | `design/integrated/fidelity/vendor_vs_reconstruction.md`; `cad/library/standards/THREADS.md` |
| Lettering-excused parts that now pass | 2 of 5 (the other 3 keep exceptions for a slit or the logo's arcs only) | `design/integrated/fidelity/vendor_vs_reconstruction.md`; `cad/library/standards/MARKINGS.md` |
| Fidelity, all 113 cached parts | 54 pass, 10 explained, 49 FAIL (issue 48: 32, 32, 49) | `design/integrated/fidelity/vendor_vs_reconstruction.md` |

## Narration, one line per item

- Opening the kits: "Here is every part we would buy: 309 lines from 34 vendors, each out of its box with its part number and the price in our parts list."
- Growth kit: "The growth module is 125 lines, about 50 to 60 thousand dollars: the furnace, the vacuum hardware, the gas controllers and valves."
- Robot cell kit: "The robot cell is the biggest line: the mobile base and arm, still a placeholder price until a distributor quotes it."
- Closing card: "Altogether the bought parts come to 264 to 383 thousand dollars; the shop-made parts and services add the rest of the parts list."
- Docking clip: "In version three the robot stopped 13 millimeters short of its charger. That number was typed in, not checked. Now the stop comes from MiR's own rule: the four pads under the robot rest on the charger's four contacts, with five millimeters to spare, and two at the worst docking error MiR quotes."
- S4: "Docking takes the 44 seconds MiR documents, so the trip back to the charger now takes 72 seconds."
- Threads and lettering: "In version three, 27 of the parts we check against their makers' files were excused for threads or lettering. Now the screws, bolts and nuts carry real threads and the parts carry their makers' marks: 22 of those 27 match their maker's file with no excuse, and 54 of the 113 parts we check pass outright."

## Where they go in the v3 script

- Scene 14 (`dock_cad`): replace with the new charging-spot clip, which ends on the top view of the pads.
- Scene 15 (`checks`): the S4 numbers changed (72.2 s with MiR's 44 s docking; 45,728 checked positions).
- Scene 21 (`fidelity`): use the new counts (54 of 113 parts pass, was 32) and the still `out/marks/marks_still.png`;
  threads and lettering are no longer the usual excuse.
- Scene 22 (`modules`): the parts-kit full cut can sit before it, or each kit's clip after the scene that builds
  that subsystem.

## Needs Sterling

- Add the clips to the playlist (unlisted uploads can't be added by this run's token).
- DEC-716 (where the MiR250 stops on its charger, and where the charger hangs) is agent-proposed: accept or change it.
- The charging plate's 22 mm thickness and the pads' positions under the MiR250 are estimates from MiR's figures. A
  MiR250 owner's measurement would close them; `dock.py` takes both from one place.
- The growth kit clip and the full cut draw the MTI furnace and the Alicat controllers in one gray: a loader bug,
  fixed after the upload (README, "Two limits"). The still shows their labels and marks. Re-rendering would mean
  new video IDs and a BOM that has grown since f7636cc, so it was left for you to decide.
- The marks taken from makers' photos and renders (MiR, Alicat, MTI, KLA, NETZSCH) are medium or low confidence on
  typefaces and pictograms; each part's `part.yaml` says which. The ones measured from makers' STEP files (Accu-Glass,
  the DANGER sign, the Thorlabs breadboards, DRV225) are checked against those files: DRV225 lost its lettering
  exception but still fails on volume (+13.6 %) and surface (13.9 mm), as before, for misses that have nothing to
  do with lettering.
