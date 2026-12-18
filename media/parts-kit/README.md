# Parts kit: every bought part, unboxed and laid out by subsystem

Sterling's comment at 7:56 of the v3 video: "similar to the LPBF build, I'd like to see all of the parts laid out /
taken out from boxes (with labels of which vendor / supplier they came from, like Kurt Lesker, along with a part ID
that shows briefly for each and the price)". These clips do that for every bought line of
[`bom/bom.csv`](../../bom/bom.csv) (PR 70, ping G). They follow digital-alloy-lab's LPBF parts chapter
(`desktop-lpbf/cad/robotbuild/ch_parts.py`):

- one clip per kit (growth module, in-situ imaging, custom at-line indenter, robot cell, control and safety, thickness
  station and lab benches) and one full cut;
- each vendor is one box: its parts come out of their cartons one at a time, about 1.7 s each, with a label at 48 px
  or larger (vendor, part number, what it is, quantity and the BOM's unit price range, the price's date, the size);
  vendor and part number are never shortened (they step down to 48 px, then wrap, a part number after a hyphen);
- small parts (screws, washers, gaskets, small fittings) come out by the bag: one tray per vendor box, up to eight
  lines at a time, one row each, held 0.55 s per row (at least 2.6 s); a part of $500 or more always gets its own
  label;
- each kit ends on a table with every line laid out, its count and its subtotal.

Frames follow ping B's engine ([`design/build-animations/engine.py`](../../design/build-animations/engine.py)) and the
doumont-figures skill. Each is 1920 x 1080: a full-sentence title (64 px), the view, and a bottom band with the
running count and subtotal, the RENDER tag and where the shape on screen comes from.

## What is in a kit, and what is left out

A line is in the kit when its quantity is over 0 and it is bought. Left out: parts made in the BYU shop, services
(ids X* and send-out measurements), drawn parts without a catalog number, and dropped lines (as `bom/rollup.py`
counts them). Raw stock that the shop machines (bar, plate, sheet, foil) is bought, so it comes out of a carton as a
block at the BOM's size.

The clips show the BOM at commit f7636cc (348 lines, $289,759 to $452,056). Sibling runs kept changing it while
the clips rendered: ping E's electronics, fab and tools modules came after (80 lines on the hub at 23:00, a few of
them moved from growth and the indenter). A re-run picks them up once they have a kit in `KITS`.

| Kit (BOM modules) | Lines | Vendors | Drawn | Closed cartons (no model yet) | Subtotal, BOM unit range x qty | Left out (made, services) | Kit + left out = `bom/cost.md` |
|---|---|---|---|---|---|---|---|
| Growth module (growth) | 125 | 12 | 117 | 8 | $49,804 to $60,376 | 16 lines, $3,158 to $8,030 | 141 lines, $52,962 to $68,406 |
| In-situ imaging (in-situ) | 24 | 6 | 20 | 4 | $7,508 to $7,579 | 3 lines, $600 to $1,550 | 27 lines, $8,108 to $9,129 |
| Custom at-line indenter (mechanical) | 58 | 9 | 46 | 12 | $19,229 to $20,392 | 5 lines, $3,360 to $11,100 | 63 lines, $22,589 to $31,492 |
| Robot cell (robotics) | 30 | 6 | 19 | 11 | $126,300 to $192,672 | 8 lines, $9,435 to $24,675 | 38 lines, $135,735 to $217,347 |
| Control and safety (control, safety) | 59 | 15 | 45 | 14 | $27,144 to $32,955 | 3 lines, $5,040 to $14,120 | 62 lines, $32,184 to $47,075 |
| Thickness station and benches (metrology, lab-layout) | 13 | 6 | 4 | 9 | $34,432 to $69,507 | 4 lines, $3,750 to $9,100 | 17 lines, $38,182 to $78,607 |
| All | 309 | | 251 | 58 | $264,416 to $383,481 | 39 lines, $25,343 to $68,575 | 348 lines, $289,759 to $452,056 |

`check_clips.py` recounts every row from `out/kit.json` and checks it against `bom/cost.md`'s module table at the
commit the full cut records (`out/full/steps.json`, `bom_commit`). The left-out lines, with their reasons, are in
`out/kit.json` (`excluded`).

## Where each shape comes from

In this order (`kit_data.py`), with vendor CAD never loaded (`CNT_VENDOR_CAD=off`, `build("drawing")`):

1. the reconstruction in `cad/library/<vendor>/<part>/` whose `part.yaml` names the BOM line or whose part number
   matches, with `markings=True`, `threads=True` and `knurl=True` where the part offers them (this run's threads
   and markings work, also through a `build(**kw)` that passes them on); a line that ships as several products
   shows them side by side (R1: MiR250, ER-FLEX top module, UR12e-1300; R2: Hand-E and its coupling);
2. raw stock: a block at the size the BOM's wording gives ("1/2 in. (stock 24 x 48 in.)", "0.25 mm, 100 x 100 mm");
3. fasteners the library does not have: a plain ISO 4762, 10642 or 7380 screw, pin, washer or nut at the BOM's
   size, without a thread helix (the kit shows only its size);
4. the subsystem model's own part named in the line's `cad_part` column (`design/build-animations/meshcache.py`,
   plus the thickness station, `metrology/cad/station.py`, registered at run time); for a fastener line, one of
   the set;
5. none: the carton stays closed and the label says "no 3-D model yet".

Two limits of the uploaded clips, found after they rendered:

- The MTI furnace (G1) and the Alicat controllers (G24 to G28) are drawn in one gray, without their labels' colors
  or the red Alicat mark. The loader then read only a part's own `parts()`, while MTI's colored solids come from
  `build_parts()` and Alicat's from `cad/library/alicat/_mc.py`, as a list of (name, solid, color). The loader now
  reads all three (`_parts_fn` in `kit_data.py`); the clips were not re-rendered for it.
- The kit tessellates at 0.25 mm, so a thread of about 1 mm pitch shows as rings at best. The threads and marks
  still (`marks_still.py`) tessellates each solid at 1/3000 of its size (0.004 mm at the finest) to show them.

## Clips

| Clip | YouTube (unlisted) | Length | What it shows | Contact sheet |
|---|---|---|---|---|
| `out/full/full.mp4` | [YX33mS3i3WU](https://youtu.be/YX33mS3i3WU) | 8:40 | Full cut: an opening card, the six kits, a closing card with each kit's count and subtotal | [sheet](out/full/contact_sheet.jpg) |
| `out/growth/growth.mp4` | [hVKqXEykj4I](https://youtu.be/hVKqXEykj4I) | 2:52 | Growth module: 125 lines from 12 vendors, $49,804 to $60,376 | [sheet](out/growth/contact_sheet.jpg) |
| `out/in-situ/in-situ.mp4` | [hBnYxr6JruU](https://youtu.be/hBnYxr6JruU) | 0:44 | In-situ imaging: 24 lines from 6 vendors, $7,508 to $7,579 | [sheet](out/in-situ/contact_sheet.jpg) |
| `out/mechanical/mechanical.mp4` | [lGm6C5zlrs4](https://youtu.be/lGm6C5zlrs4) | 1:30 | Custom at-line indenter: 58 lines from 9 vendors, $19,229 to $20,392 | [sheet](out/mechanical/contact_sheet.jpg) |
| `out/robotics/robotics.mp4` | [HYr1IENSUSk](https://youtu.be/HYr1IENSUSk) | 0:55 | Robot cell: 30 lines from 6 vendors, $126,300 to $192,672 | [sheet](out/robotics/contact_sheet.jpg) |
| `out/control-safety/control-safety.mp4` | [GCJa3qVHRcY](https://youtu.be/GCJa3qVHRcY) | 1:54 | Control and safety: 59 lines from 15 vendors, $27,144 to $32,955 | [sheet](out/control-safety/contact_sheet.jpg) |
| `out/metrology/metrology.mp4` | [-YcIE0xGgV8](https://youtu.be/-YcIE0xGgV8) | 0:34 | Thickness station and lab benches: 13 lines from 6 vendors, $34,432 to $69,507 | [sheet](out/metrology/contact_sheet.jpg) |
| `out/marks/marks_clip.mp4` | [c7hM7PXaPX8](https://youtu.be/c7hM7PXaPX8) | 0:34 | Threads and makers' marks: six library parts turning (M5 screw, 1/4-28 CF bolt set, a Swagelok nut cut open, the Alicat, MiR and MTI marks), then the still `out/marks/marks_still.png` | [sheet](out/marks/contact_sheet.jpg) |

Please add them to the playlist "Autonomous CNT growth instrument: design progression" (the upload token can't). Every kit clip passed `check_clips.py` (`out/checks.json`): 1920 x 1080, no frame with a subject touching the edge, counts and subtotals as in `bom/cost.md` at f7636cc. The marks clip checks its own frames (`out/marks/steps.json`: 1920 x 1080, no whole part touching the edge, no blank view).

## Run it

```bash
PY=/tmp/cadvenv/bin/python
CNT_VENDOR_CAD=off $PY media/parts-kit/kit_data.py           # the kit (cache/, out/kit.json); 12 to 15 min with threads
CNT_VENDOR_CAD=off xvfb-run -n 151 -s "-screen 0 1920x1080x24" $PY media/parts-kit/kit_render.py growth in-situ metrology
CNT_VENDOR_CAD=off xvfb-run -n 152 -s "-screen 0 1920x1080x24" $PY media/parts-kit/kit_render.py mechanical robotics control-safety
CNT_VENDOR_CAD=off xvfb-run -n 153 -s "-screen 0 1920x1080x24" $PY media/parts-kit/kit_render.py full
$PY media/parts-kit/check_clips.py                           # frames, edges, labels, counts and subtotals
CNT_VENDOR_CAD=off xvfb-run -n 171 -s "-screen 0 1920x1080x24" $PY media/parts-kit/marks_still.py   # the v4 still
CNT_VENDOR_CAD=off xvfb-run -n 177 -s "-screen 0 1920x1080x24" $PY media/parts-kit/marks_clip.py    # and its 34 s clip
```

Give each render its own display number (`-n`): two `xvfb-run -a` started in the same second can get the same
display, and the second render then dies with `X_GLXMakeCurrent BadAccess`. On the 4-CPU runner, under load, the
two kit renders took 25 and 38 min. `--quick` renders two frames per step for a layout check. The MP4s and the
tessellated kit stay out of git (`.gitignore`); each clip's `steps.json` (every line on screen, its source and its
time) and contact sheet are committed.

## Not covered, and open

- 58 lines have no 3-D model and show as closed cartons: cables, controllers, cameras and Pi kits, tools,
  consumables, PPE, bump-test gas, thickness standards and the two benches (the list is in `out/kit.json`,
  `not_modeled`).
- Prices are the BOM's: most are list prices or estimates, not quotes, and the robot's line is a placeholder to quote.
- Stock blocks are the stock as bought; the part made from it is in the build animations.
