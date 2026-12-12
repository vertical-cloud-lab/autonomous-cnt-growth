# Parts kit: every bought part, unboxed and laid out by subsystem

Sterling's comment at 7:56 of the v3 video: "similar to the LPBF build, I'd like to see all of the parts laid out /
taken out from boxes (with labels of which vendor / supplier they came from, like Kurt Lesker, along with a part ID
that shows briefly for each and the price)". These clips do that for every bought line of
[`bom/bom.csv`](../../bom/bom.csv) (PR 70, ping G). They follow digital-alloy-lab's LPBF parts chapter
(`desktop-lpbf/cad/robotbuild/ch_parts.py`):

- one clip per kit (growth module, in-situ imaging, custom at-line indenter, robot cell, control and safety) and one
  full cut;
- each vendor is one box: its parts come out of their cartons one at a time, about 1.7 s each, with a label at 48 px
  or larger (vendor, part number, what it is, quantity and the BOM's unit price range, the price's date, the size);
- small parts (screws, washers, gaskets, small fittings) come out by the bag: one tray per vendor box, up to eight
  lines at a time, one row each, held 0.55 s per row (at least 2.6 s);
- each kit ends on a table with every line laid out, its count and its subtotal.

Frames follow ping B's engine ([`design/build-animations/engine.py`](../../design/build-animations/engine.py)) and the
doumont-figures skill. Each is 1920 x 1080: a full-sentence title (64 px), the view, and a bottom band with the
running count and subtotal, the RENDER tag and where the shape on screen comes from.

## What is in a kit, and what is left out

A line is in the kit when its quantity is over 0 and it is bought. Left out: parts made in the BYU shop, services
(ids X*), drawn parts without a catalog number, and dropped lines (as `bom/rollup.py` counts them). Raw stock that
the shop machines (bar, plate, sheet) is bought, so it comes out of a carton as a block at the BOM's size.

| Kit (BOM modules) | Lines | Vendors | Drawn | Closed cartons (no model yet) | Subtotal, BOM unit range x qty | Left out (made, services) | Kit + left out = `bom/cost.md` |
|---|---|---|---|---|---|---|---|
| Growth module (growth) | 125 | 12 | 117 | 8 | $49,804 to $60,376 | 16 lines, $3,158 to $8,030 | 141 lines, $52,962 to $68,406 |
| In-situ imaging (in-situ) | 24 | 6 | 20 | 4 | $7,508 to $7,579 | 3 lines, $600 to $1,550 | 27 lines, $8,108 to $9,129 |
| Custom at-line indenter (mechanical) | 58 | 9 | 46 | 12 | $19,229 to $20,392 | 5 lines, $3,360 to $11,100 | 63 lines, $22,589 to $31,492 |
| Robot cell (robotics) | 30 | 6 | 19 | 11 | $126,300 to $192,672 | 8 lines, $9,435 to $24,675 | 38 lines, $135,735 to $217,347 |
| Control and safety (control, safety) | 59 | 15 | 45 | 14 | $27,144 to $32,955 | 3 lines, $5,040 to $14,120 | 62 lines, $32,184 to $47,075 |
| All | 296 | | 247 | 49 | $229,985 to $313,974 | 35 lines, $21,593 to $59,475 | 331 lines, $251,578 to $373,449 |

`check_clips.py` recounts every row from `out/kit.json` and checks it against `bom/cost.md`'s module table. The
left-out lines, with their reasons, are in `out/kit.json` (`excluded`).

## Where each shape comes from

In this order (`kit_data.py`), with vendor CAD never loaded (`CNT_VENDOR_CAD=off`, `build("drawing")`):

1. the reconstruction in `cad/library/<vendor>/<part>/` whose `part.yaml` names the BOM line or whose part number
   matches, with `markings=True` and `threads=True` where the part offers them (this run's threads and markings
   work); a line that ships as several products shows them side by side (R1: MiR250, ER-FLEX top module, UR12e-1300;
   R2: Hand-E and its coupling);
2. raw stock: a block at the size the BOM's wording gives ("1/2 in. (stock 24 x 48 in.)");
3. fasteners the library does not have: a plain ISO 4762, 10642 or 7380 screw, pin, washer or nut at the BOM's
   size, without a thread helix (the kit shows only its size);
4. the subsystem model's own part named in the line's `cad_part` column (`design/build-animations/meshcache.py`);
   for a fastener line, one of the set;
5. none: the carton stays closed and the label says "no 3-D model yet".

## Clips

CLIP_TABLE

## Run it

```bash
PY=/tmp/cadvenv/bin/python
CNT_VENDOR_CAD=off $PY media/parts-kit/kit_data.py                     # the kit (cache/, out/kit.json); about 5 min
CNT_VENDOR_CAD=off xvfb-run -a -s "-screen 0 1920x1080x24" $PY media/parts-kit/kit_render.py growth in-situ
CNT_VENDOR_CAD=off xvfb-run -a -s "-screen 0 1920x1080x24" $PY media/parts-kit/kit_render.py mechanical robotics control-safety
$PY media/parts-kit/kit_render.py full                                 # the full cut from the kit clips and two cards
$PY media/parts-kit/check_clips.py                                     # frames, lengths, counts and subtotals
```

`--quick` renders two frames per step for a layout check. The MP4s and the tessellated kit stay out of git
(`.gitignore`); each clip's `steps.json` (every line on screen, its source and its time) and contact sheet are
committed.

## Not covered, and open

- 49 lines have no 3-D model and show as closed cartons: cables, controllers, tools, consumables, PPE and bump-test
  gas (the list is in `out/kit.json`, `not_modeled`).
- Prices are the BOM's: most are list prices or estimates, not quotes, and the robot's line is a placeholder to quote.
- Stock blocks are the stock as bought; the part made from it is in the build animations.
