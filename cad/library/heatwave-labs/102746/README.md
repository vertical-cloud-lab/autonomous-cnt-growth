# HeatWave Labs 102746: 1.0 in. 1200 C O2/UHV button heater (G11)

A reconstruction of HeatWave's 1.0 in. button heater from HeatWave's own dimensioned drawings. HeatWave
publishes no CAD for it. Also here: the thermocouple and lead hardware it plugs into, and the stage
that holds it in the growth cell's bottom port with the matching feedthrough flange.
Units are mm; part frame and datums are in [`part.yaml`](part.yaml).

![102746-01 render](render.png)

| File | What |
|---|---|
| [`part.yaml`](part.yaml) | vendor, part number and dash numbers, link, price basis, electrical data, CAD source and terms with sha256, every feature with its source and confidence, the fidelity table, mating parts, open questions for the quote, named datums |
| [`build.py`](build.py) | the library entry point `build(source="auto", dash="-01")` and `DATUMS` (so `libcad.part("heatwave-labs/102746")` loads it), plus `heater(dash)` (named parts with material and color), `heater_solid(dash)`, `datums(dash)`, `placed(...)`, the HeatWave 101689 thermocouple, 101470 inline connector and 101471 beads; `python build.py` runs the self-check (dimensions against the drawings, datums against `part.yaml`), `--export DIR` writes a STEP of each dash number (`--stl` adds STL) |
| [`stage.py`](stage.py) | the heater on its stage in the growth cell's frame: groove clamp, Mo shields, plate, posts, Accu-Glass 15D-4TC2P-450 flange, 100970 in-vacuum connector with its contacts, wiring; `python stage.py --fetch` caches Accu-Glass's STEP files, `python stage.py` runs the stage checks (`--source drawing` on the reconstructions) |
| [`render.py`](render.py) | `render.png` (this page's thumbnail), `out/stage.png`, `out/connector_joint.png`, `out/views.png` and the turntable clip (`out/turntable.gif`; the MP4 is on YouTube) |
| [`out/`](out/README.md) | generated files with their provenance manifest: [`heatwave_102746-01.step`](out/heatwave_102746-01.step) and [`-02.step`](out/heatwave_102746-02.step) (body, element, leads as separate solids), the stage and view renders, the turntable GIF |

## Sources

HeatWave's drawing [102746 rev A1](https://www.cathode.com/pdf/102746a1.pdf) (views, Table A for the
-01 and -02, estimated operation), the family table in [101275 rev K](https://www.cathode.com/pdf/101275K.pdf)
(dash -40 = 102746-01, -41 = 102746-02), the [101689 thermocouple](https://www.cathode.com/pdf/101689a.pdf),
catalog pages [3.1.2](https://www.cathode.com/pdf/3.1.2.pdf) (shield housings) and
[7.1.1](https://www.cathode.com/pdf/7.1.1.pdf) (beads, connectors, clamps), and the product photo on
[HeatWave's substrate-heater page](https://www.cathode.com/h_uhv.htm). HeatWave marks its drawings as
not to be reproduced, so none is committed, and neither are the overlays made against them; the
hashes are in `part.yaml`.

## Fidelity

Built to every dimension on the drawing (0.00 % in `build.py`'s check). Features the drawing shows but
does not dimension were measured off its 2:1 views and agree within 1.4 % after overlaying the
model's edges on both views (`part.yaml`, `fidelity`). One mismatch: the side view draws the clip groove
0.64 mm farther from the stem end than its tabulated B = 0.46 in.; the model follows the table and the
quote should confirm it. Low-confidence features: the recess depth (1.0 mm), the run grooves and the
depth of the thermocouple bore (from the photo or proposed).

![Orthographic views](out/views.png)

## On the stage

![Stage](out/stage.png)

`stage.py` holds the -01 by its stem: a split 304 clamp whose rib sits in the clip groove, 10 mm of
free alumina stem above it as the heat path, two Mo shields, a 304 plate on three 1/4 in. posts standing
on the center face of an Accu-Glass 15D-4TC2P-450 (100800) flange, with three added blind 4-40 holes.
The leads go into HeatWave 101470-03 connectors. From there, 16 AWG OFE copper in 101471-01 beads runs
to Accu-Glass's 100970 in-vacuum connector and is crimped into its 101000 power sockets. The
101689-01 thermocouple's own Type K wires are crimped into a 100980 (Chromel) and a 100990 (Alumel)
socket. The connector sits on the feedthrough's insert, its captive screws in the insert's jack holes.

Everything but the heater, the flange and its connector is cut from catalog stock or bought as is.
`part.yaml` lists each item with its part number, link and price (`mating.stage_stock_and_hardware`,
`mating.contacts`, `mating.crimp_tools`):
- Accu-Glass vented 18-8 screws: 210003 (4-40 x 1/4 in.) and 210005 (3/8 in.), and 210426 vented set
  screws as the post studs;
- Accu-Glass 304 rod 111309 (posts), sheet 111307 (plate) and bar 111301 (clamp);
- OFE copper 111321;
- the 100970's contacts 100980, 100990 and 101000, and the T-1 and T-3 crimp tools;
- Thermo Scientific Mo foil 010044.GH (shields).

Every blind tapped hole vents to the chamber: through the vented screw, or the vented stud, then a
cross-drilled hole in the post. Trapped air and water would leak back during growth as an
uncontrolled variable.

**Accu-Glass's own CAD.** Accu-Glass publishes STEP files for the 100800, the 100970 and its three
contact types. `python stage.py --fetch` downloads them into the ignored `cad/vendor-cache/accu-glass/`
and checks each sha256. They are not committed, because Accu-Glass marks its drawings proprietary
with reproduction prohibited. With the cache, `stage.py` builds and checks the stage with Accu-Glass's
solids. Without it, and for every committed render, `build(source="drawing")` uses reconstructions
from the outline drawings and from dimensions measured on those STEP files. `fidelity()` compares the
two: extents within 0.1 % and volumes within 1 %, except the T-1 socket at +6.9 % (its slot is not
drawn). The 100970 STEP is an envelope that leaves the power-contact passages solid, so `stage.py` cuts
them, and the T-1 collar seats, to the contacts' outlines. The contact seats are therefore estimates
and a question for Accu-Glass (`part.yaml`, `accu_glass_questions`).

![Half sections through the feedthrough and connector](out/connector_joint.png)

The checks (36 with the reconstructions, all pass; the same set passes on Accu-Glass's STEP files):
- no interference among the 21 parts. The pins may overlap only the T-1 sockets' fingers, which
  Accu-Glass's STEP draws closed in (the contact preload), on the pin's axis and inside the spring
  section;
- the 100970 rests on the pocket floor: no overlap as placed, overlap when lowered 0.05 mm. Its
  captive screws go 4.21 mm into the jack holes;
- pin tips 2.54 mm (Type K) and 3.45 mm (power) past the sockets' mating faces;
- conductors inside the crimp barrels, stripped ends folded double as A100970 shows;
- bend radii at least 3 wire diameters (4.7 d copper, 5.9 d Type K): every run is straight segments
  joined by arcs;
- 1.76 mm between circuits, 0.59 mm between the two Type K legs;
- 3.1 mm to the cross bore while the stage goes in, and the robot fork's tines clear by more than 3 mm;
- the clamp's rib inside the groove; the connectors' bore and current rating, and the beads' bore;
- every vent path and thread engagement;
- a 3/32 in. hex key straight onto each of the 7 socket heads with at least 1.1 mm clearance. The clamp
  is 21 mm wide so the key for its -Y screw clears the -X heater lead.

![Turntable: the heater, then the stage building up](out/turntable.gif)

The 24 s clip in full resolution is on YouTube, unlisted while preliminary:
[`_r_K6R3EEwI`](https://www.youtube.com/watch?v=_r_K6R3EEwI) (for the playlist "Autonomous CNT growth
instrument: design progression"). It was rendered at a76eb4c, before the stage took its vented catalog
hardware, the 21 mm clamp, the seated connector, its contacts and the new wire routes. The GIF above is
the same sequence with all of them (its commit is in `out/MANIFEST.json`).

To use it in `design/growth/cad/model.py` (integration pass): replace the stand-in `heater` and
`stage_flange` parts with `stage.build()` (same frame: heating surface at z = -12, flange face at
z = -104.648; pass `source="drawing"` for anything rendered and committed), and change the check `heater
body passes the cross bore` to use the stage's widest part (the 54 mm plate).
