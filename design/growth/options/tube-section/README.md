# Option C's growth section: round, rectangular or rounded-rectangle quartz?

Issue 84 (Sterling's question of 2026-12-16): for in-situ imaging in option C's hot-wall tube
([`../README.md`](../README.md), PR 87), should the growth section be a rectangular or rounded-rectangle quartz
tube instead of a round one? Branch `claude/option-c-tube-section` (PR 92, stacked on PR 87). Everything here is
agent-proposed, and every number is simulated or a hand calculation unless a source says otherwise. Nothing was
measured. A 45 s clip compares the image through each section
([YouTube, unlisted](https://www.youtube.com/watch?v=vN6aUrlIpys); `out/tube_section_clip.mp4`).

## Answer

**Use flat, polished windows where the camera and backlight cross the wall, but keep the tube round.** The
proposed section (2 below, agent-proposed DEC-390) is a round 50/44 mm fused-quartz tube with a 3 mm polished
plate set into each side at the growth zone. Each plate is inset 2.5 mm, so the tube stays inside its
50 mm OD and its floor stays round.

- **Imaging.** A round wall is a weak cylindrical lens. Through it, an in-focus edge blurs to 23.4 µm, against
  11.2 µm through a polished flat. With a narrow backlight, the height it reads also depends on the forest's
  shape: 39 µm between front-tall and back-tall 3 mm forests, against 0.1 µm through the inset windows. With a
  backlight that fills the lens's acceptance, the round tube reads the mean height to about 1 µm but keeps a
  166 µm wide edge. So the windows buy a sharp edge (48 µm) and in-focus detail; the mean height alone does not
  need them.
- **Why not fully rectangular or rounded-rectangle tubing.** It brings no imaging gain over an inset window, and
  nobody in the US or Europe stocks it near 50 mm. A rectangle's 44 mm flats exceed fused quartz's 6.8 MPa design
  tension under vacuum: 7.8 MPa where a 3 mm flat meets the corner (CalculiX), and a 4 mm wall would bring that
  to 3.6 MPa. The rounded rectangle passes vacuum with a 1.49 margin but needs
  rectangle-to-round transitions, and its flat floor puts a 0.37 mm step in the sled's path.
- **Why not PR 87's square section.** It has the same 44 mm flats and closing end walls, and its corners stand
  outside the tube.
- **The end-on view needs no window in the hot zone,** but hot gas moves its image by 43 to 130 µm, and that shift
  changes with flow and temperature. It also needs a working distance over 750 mm past the load lock or the
  preheater.

The CAD in [`../cad/model_c.py`](../cad/model_c.py) now has the window flats, and all 17 model checks and the robot
hand-off check pass. The growth BOM is changed (GC03, new GC30), with requirements REQ-390 and REQ-391 and risks
RISK-390 and RISK-391. A quote request for a glassblower is drafted for Sterling
([`outreach/growth/quartz-window-tube-rfq.txt`](../../../../outreach/growth/quartz-window-tube-rfq.txt), not sent).

**A finding that matters whichever section is chosen.** The camera looks through the full 13 mm depth of the
catalyst square. At f/8 that depth blurs the forest's top edge to 145 to 235 µm (10 to 90 %) when the backlight
fills the lens's acceptance. Heights still come out to about 1 µm (1σ), because the edge finder locates the middle
of a wide, stable edge. That wide edge also averages out most of the round wall's lens error: only -2.2 µm per mm
of height and 1 µm between front-tall and back-tall forests. Sharpening the edge takes a narrower (telecentric)
backlight, about 0.5°. With that backlight the round wall's error comes back in full (the 39 µm above, against the
20 µm target). Flat windows keep both options open. The narrow backlight must then be aimed well. Tilted 1 mrad
(0.06°), it puts 10 µm between front-tall and back-tall forests even through the flat windows, so REQ-392 asks for
0.5 mrad, set through the far window. That alignment also takes out a stock window's wedge. The backlight's
divergence (C3) is not published, so measuring it is part of POC-IS-01 (RISK-391).

![front-tall vs back-tall](out/fig_imaging_front_back.png)

## The six sections

| | Section | What it is | Simulated as |
|---|---|---|---|
| 1 | Round, external imaging | the 50 x 44 mm round tube, imaged through its curved wall at the furnace's slots | `round_slots` |
| 2 | Round with inset windows | a polished 3 mm flat plate in each side over x = ±20 mm, faces 19.5 and 22.5 mm from the axis | `dflat` |
| 3 | Fully rectangular | 50 x 50 mm tubing, 3 mm wall, sharp corners (3.5 mm outer radius), through the growth furnace | `rect` |
| 4 | Rounded rectangle | 50 x 50 mm tubing, 3 mm wall, 12 mm outer corner radius (26 mm flats) | `rrect` |
| 5 | Square section fused in (PR 87) | 50 x 50 x 3 mm, 70 mm long, closed at each end by a wall with the round bore through it | `sq_fused` |
| 6 | End-on | the camera along the tube's axis through a window at one end (Robofurnace's way) | `round_noslot` gas field |

The camera looks along y and measures height along z. A round tube's wall curves in exactly that plane, so it
acts as a lens on the height axis. A flat wall does not.

## Comparison

| | Imaging (f/8, 3 mm forest) | Coupon at 750 °C, 1,500 sccm | Stress, vacuum plus heat | Sealing | Load lock and sled | Fouling | Sourcing | Verdict |
|---|---|---|---|---|---|---|---|---|
| 1 round | in-focus edge 23.4 µm; 39 µm front vs back with a 0.5° backlight, 1 µm with a flooding one | 737.6 °C, 2.5 K spread | 2.4 MPa (slot cold spot); vacuum only compresses | KF50 couplings as today; no joints in the hot zone | round floor | curved wall, burns out evenly | stock (MTI, 179 USD for 1,000 mm) | fails the 20 µm target with a sharp (0.5°) backlight; reads the mean height with a flooding one, but with a 166 µm edge |
| 2 inset windows | 11.2 µm; 0.1 µm front vs back; -1.0 µm/mm scale | 736.4 °C, 2.7 K spread | 4.7 MPa (margin 1.44); the window joints carry 4.0 MPa under vacuum | KF50 couplings as today; two fused quartz-to-quartz window joints, annealed | round floor; bore ±19.5 mm wide at the windows, sled ±14.6 mm | flats at the cold spot; slot plug during bakes | custom glassblowing (RFQ drafted); polished blanks 25.50 to 135.00 USD | **proposed** |
| 3 rectangular | as 5 if polished; as drawn, -9.4 µm/mm per 10 µm of thickness bow | 733.1 °C, 2.3 K | 8.2 MPa where the flats meet the corners (margin 0.83); with 4 mm walls, 3.55 MPa under vacuum | rectangle-to-round transitions, or custom flanges | flat floor: 0.37 mm step | dead corners | made to order in China only (TOQUARTZ 50 x 50, ±0.5 mm, 4 to 6 weeks, no price) | fails vacuum at 3 mm; a 4 mm wall passes (vacuum margin 1.92), with the transitions and the step still to solve |
| 4 rounded rectangle | as 3 | 734.5 °C, 2.3 K | 4.6 MPa (margin 1.49) | transitions to round ends, custom | flat floor: 0.37 mm step | corners R9 inside | custom only (TGP, SCHOTT), no price | works, but costs more and fits worse than 2 |
| 5 square (PR 87) | 11.2 µm if polished | 737.0 °C, 2.1 K | 7.8 MPa at the corners (margin 0.87) | closing end walls: sharp inside corners, 4 seams | 0.37 mm step at the end walls | dead corners | custom glassblowing | fails vacuum at 3 mm; 5 mm walls would pass but push the corners further out |
| 6 end-on | gas moves the edge 43 to 130 µm, the height up to 8 µm | no slots: no cold spot | round tube only | end viewport at room temperature (O-ring) | the transfer arm holds the downstream axis | cold end window collects tar | stock viewport; long-WD lens not in the BOM | baseline only |

## Imaging

**Model.** [`imaging/optics.py`](imaging/optics.py) traces rays backward from the camera through the camera-side
wall into the gas. It uses fused silica's index at 470 nm (Malitson's Sellmeier, n = 1.46415 at 20 °C) with its
rise with temperature from Waxler and Cleek (1973, Table 7; extrapolated above 650 °C at 1.46e-5 per K), giving
n = 1.4735 at 744 °C. Inside the glass the rays bend through the temperature field from the CHT runs, where the
slot's cold spot is 25 K colder at the outer face than the inner. Lens and camera: Edmund 62-932 bi-telecentric
lens (0.5X, object NA 0.031 at f/8) and Alvium 1800 U-319m (6.9 µm per pixel at the coupon, 14.2 x 10.65 mm
field).

**What hot quartz costs.** The index rises 0.0094 from room temperature to 744 °C. A 3 mm flat moves the focus
0.96 mm, and heating it adds 13 µm of that, which is fixed and set once. The cold spot under the slot makes a weak
index gradient that changes the height scale by -1.3 to -1.6 µm per mm. That error is linear and is removed by
calibrating against a step gauge at temperature. Glow through the 470/10 filter at 750 °C is about 1e-7 of the
backlight.

**Thin-ray analysis** ([`imaging/analyze.py`](imaging/analyze.py)): blur at the focus plane, and where each depth
of the coupon lands in the image (the chief ray):

<!-- table:chief -->
| Wall (f/8 unless noted) | Focus moves, mm | Edge of an in-focus object, 10-90 %, µm | Chief-ray smear of the coupon top over 13 mm of depth, µm | Thin-ray height bias at 1 / 3 / 6 mm, µm | Distortion after a line fit, µm |
|---|---|---|---|---|---|
| round wall, 744 °C | 0.47 | 23.8 | 142 | -14 / -39 / -69 | 0.6 |
| round wall with the slot cold spot | 0.48 | 23.4 | 143 | -16 / -44 / -77 | 1.4 |
| flat polished, 744 °C | 0.96 | 11.2 | 0 | 0 / 0 / 0 | 0.0 |
| flat polished with the cold spot | 0.99 | 11.2 | 1 | -1 / -4 / -8 | 1.7 |
| flat as drawn, 2 µm bow | 1.01 | 11.3 | 3 | -3 / -9 / -16 | 1.7 |
| flat as drawn, 10 µm bow | 1.08 | 12.0 | 9 | -11 / -29 / -50 | 1.6 |
| flat as drawn, 25 µm bow | 1.23 | 15.3 | 20 | -25 / -66 / -112 | 1.6 |
| round wall, f/10 | 0.47 | 21.5 | 142 | -14 / -39 / -69 | 0.6 |
| flat polished, f/10 | 0.96 | 13.3 | 0 | 0 / 0 / 0 | 0.0 |
<!-- /table:chief -->

**Simulated frames** ([`imaging/frames.py`](imaging/frames.py)). Each pixel's bundle of 300 or 1,200 rays is traced
through the near wall, past a 13 mm square forest with a rough top (3 µm) and the 15 mm coupon, then through the
far wall to a backlight of given divergence. Diffraction, the pixel, shot and read noise, 1 µm of shimmer and
1 µm of vibration are added. The in-situ height code's edge finder
([`design/in-situ/analysis/height_from_image.py`](../../../in-situ/analysis/height_from_image.py)) then reads the
forest height against the bare coupon border in the same frame:

<!-- table:frames -->
| Wall | Backlight | Edge width 10-90 %, forest / coupon, µm | Height noise (1σ, 8 frames), µm | Scale error, µm per mm of height | Front-tall minus back-tall, µm | Offset at zero height, µm |
|---|---|---|---|---|---|---|
| 1 round wall (slot cold spot) | fills the lens | 166 / 235 | 1.0 | -2.2 | -1.0 | -15.4 |
| 1 round wall (slot cold spot) | 0.5° half-angle | 69 / 83 | 0.8 | -7.8 | 39.3 | -14.8 |
| 2 inset polished windows | fills the lens | 145 / 172 | 0.9 | -1.1 | 0.4 | -12.6 |
| 2 inset polished windows | 0.5° half-angle | 41 / 48 | 0.7 | -1.0 | -0.1 | -3.7 |
| 3, 4 flats as drawn, 10 µm thickness bow | fills the lens | 145 / 166 | 0.5 | -9.2 | 0.1 | -13.0 |
| 3, 4 flats as drawn, 10 µm thickness bow | 0.5° half-angle | 41 / 48 | 0.9 | -9.4 | 0.3 | -3.2 |
| 5 polished square flats (and 3, 4 if polished) | fills the lens | 145 / 172 | 0.7 | -1.5 | 0.0 | -12.6 |
| 5 polished square flats (and 3, 4 if polished) | 0.5° half-angle | 48 / 48 | 1.2 | -1.6 | 0.1 | -3.2 |
<!-- /table:frames -->

![frames](out/fig_frames.png)

**A growing forest** ([`anim_growth.py`](anim_growth.py), the clip's moving part; `out/anim_growth.json`). Through
the round wall the gap between front-tall and back-tall readings grows with the forest: 6 µm at 0.3 mm, about 20
µm at 1 mm, and about 39 µm from 2.3 mm on, where it levels off. Through the inset windows it stays within about 1
µm. The level is what a fixed tilt of about 3 mrad in the line of sight would give (13 mm deep times 3 mrad): the
round far wall bends the backlight like the tilt below, by an amount set by the edge's height in the tube.

**Aiming the narrow backlight** (`frames.py --backlight-tilt-mrad`, section 2, 0.5° backlight). Tilting the
backlight's axis up in the vertical plane, as a pointing error or a wedge in the far window would, adds a
front-vs-back error that grows by about 10 µm per mrad. The tilt moves which edge of the forest's top casts the
silhouette:

| Backlight tilt, mrad | Front − back, µm | Scale, µm/mm | Edge 10-90 %, µm |
|---|---|---|---|
| 0 | -0.1 | -1.0 | 41 |
| 0.5 | 4.9 | -1.0 | 48 |
| 1 | 10.4 | -0.9 | 48 |
| 2 | 19.8 | -1.1 | 55 |

A stock window's wedge (5 arcmin on Edmund #47-231, 10 on Esco's G1 plates) turns the light by (n − 1) times
the wedge, 0.7 to 1.4 mrad. Aiming the backlight through the far window at temperature takes out the wedge and
the mount's error together, so REQ-390 limits the bow left after a uniform wedge, and REQ-392 asks for the aim:
0.5 mrad keeps this error under 5 µm, a quarter of POC-IS-01's 20 µm bar. Holding it under REQ-401's 2 µm takes
about 0.2 mrad, or the wide backlight, whose cone is much wider than any of these tilts.

**End-on** ([`imaging/endon.py`](imaging/endon.py)): the index gradient of the hot gas integrated along the axis,
from the CHT gas field. The shift is static in this steady model. Any change in flow or temperature moves it, so
a fixed calibration drifts:

<!-- table:endon -->
Gas field: `ts_round_noslot_Tf750_Q1500_r1.4_poff`.

| Camera at | Edge shift at the coupon top, µm | Height error at 1 / 3 / 6 mm, µm | Shift range over the field, µm | Share from 100 to 250 mm from the coupon, µm |
|---|---|---|---|---|
| downstream end (+x) | -43 | -1.1 / -3.4 / -1.6 | 10 | -43 |
| upstream end (-x) | -130 | -5.0 / -0.8 / 7.8 | 46 | -128 |
<!-- /table:endon -->

## Heat transfer and gas flow

The coupled model ([`simulation/coupled-cht/options/`](../../../../simulation/coupled-cht/options/), OpenFOAM v2412 and
fvDOM radiation, coarse meshes) on each section's mesh ([`cht/ts_mesh.py`](cht/ts_mesh.py),
[`cht/ts_case.py`](cht/ts_case.py)). All cases use PR 89's window center: growth furnace 750 °C, 1,500 sccm at
recipe A's ratio (875 C₂H₄, 625 H₂), preheat off, 3,000 iterations.

<!-- table:cht -->
| Section | Coupon center, °C | Spread over the coupon, K | Slot loss, W | Camera field, outer face, °C | Inner face, °C | Gas cross-section at the coupon, mm² | Mean gas speed, mm/s | Gas residence in the growth zone, s | Gas above 700 °C, mL | Last 200 iterations, K |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 round tube (slots only) | 737.6 | 2.46 | 22.1 | 610 to 640 | 634 to 673 | 1323 | 69 | 10.9 | 253 | 0.10 |
| 2 round tube, inset polished windows | 736.4 | 2.73 | 21.9 | 615 to 641 | 639 to 662 | 1251 | 73 | 10.8 | 251 | 0.10 |
| 3 rectangular, sharp corners | 733.1 | 2.28 | 21.5 | 612 to 639 | 636 to 663 | 1732 | 53 | 13.9 | 307 | 0.14 |
| 4 rounded rectangle (R12) | 734.5 | 2.27 | 21.6 | 613 to 640 | 637 to 663 | 1654 | 55 | 13.3 | 296 | 0.14 |
| 5 square section fused in (PR 87) | 737.0 | 2.12 | 21.8 | 615 to 645 | 639 to 666 | 1745 | 53 | 11.2 | 280 | 0.08 |
| round tube, no slots (end-on view's gas) | 752.1 | 1.86 | no slot | 741 to 746 | 739 to 746 | 1325 | 70 | 10.9 | 258 | 0.06 |
<!-- /table:cht -->

The section barely changes the coupon. It sits 12 to 17 K below the furnace and stays within 2.8 K across 14 mm in
every slotted case. The slots cost that, not the section's shape: without them (the end-on case) the coupon sits
at 752.1 °C, 2 K above the set point, with 1.9 K across it. PR 89's operating window was found with the slots in
place, so it already includes this offset. The window under the slot runs 25 K cooler on its outer face than its
inner face and about 100 K below the tube elsewhere in every flat-windowed case. The larger bores (3 to 5) slow
the gas by 20 to 23 % and add 27 to 54 mL above 700 °C.

The proposed section at the operating window's corners (PR 89: 725 to 775 °C, 1,000 to 1,700 sccm), with the
stress of each corner's own temperatures ([`stress/run_corner_cases.py`](stress/run_corner_cases.py)):

<!-- table:corners -->
| Furnace, °C | Flow, sccm | Coupon center, °C | Below set point, K | Spread, K | Camera field outer face, °C | Inner face, °C | Slot loss, W | Thermal stress, MPa | Vacuum plus heat, MPa (margin on 6.8) |
|---|---|---|---|---|---|---|---|---|---|
| 725 | 1,700 | 711.1 | 13.9 | 2.78 | 596 to 621 | 618 to 640 | 20.1 | 2.60 | 4.71 (1.44) |
| 775 | 1,700 | 760.5 | 14.5 | 2.92 | 633 to 660 | 659 to 683 | 23.7 | 2.86 | 4.77 (1.43) |
| 725 | 1,000 | 712.7 | 12.3 | 2.47 | 597 to 622 | 619 to 641 | 20.1 | 2.61 | 4.71 (1.44) |
| 775 | 1,000 | 761.5 | 13.5 | 2.83 | 633 to 661 | 660 to 684 | 23.8 | 2.89 | 4.77 (1.43) |
| 750 | 1,500 | 736.4 | 13.6 | 2.73 | 615 to 641 | 639 to 662 | 21.9 | 2.76 | 4.73 (1.44) |
<!-- /table:corners -->

Across the window the coupon sits 12.3 to 14.5 K below the furnace, with 2.5 to 2.9 K across it. More flow cools
it a little (1.0 to 1.6 K from 1,000 to 1,700 sccm), and the offset moves by 2.2 K over the whole window. The
hotter furnace steepens the window's gradients, but vacuum plus heat stays between 4.71 and 4.77 MPa, a 1.43
margin at the hot corners.

## Stress

CalculiX ([`stress/ts_stress.py`](stress/ts_stress.py)) uses a half model (y ≥ 0) with C3D10 elements and the CHT
tube temperatures mapped in. Load cases: 1 atm outside (vacuum inside), 1 bar inside, the steady thermal field,
and the two together. Allowables: 6.8 MPa design tension (GE and Momentive: 1,000 psi) and 48 MPa short-term
strength. Each maximum is taken where the mesh is fine (|x| ≤ 40 mm). Past that the elements grow to 2.5 mm,
about one through the wall, and the rounded rectangle's largest vacuum tension there (4.35 MPa at x = 44 mm) came
from the coarse mesh: the slice below gives 3.76 MPa.

<!-- table:stress -->
| Section | Vacuum: largest tension, MPa (where) | Vacuum, camera field, MPa | 1 bar inside, camera field, MPa | Thermal (slot cold spot), MPa | Vacuum plus heat, MPa (where) | Margin on 6.8 MPa | Margin on 48 MPa |
|---|---|---|---|---|---|---|---|
| 1 round tube (slots only) | compressive only | 0.00 | 0.79 | 2.45 | 2.44 (camera field) | 2.79 | 19.7 |
| 2 round tube, inset polished windows | 4.01 (window joints) | 3.95 | 4.82 | 2.76 | 4.73 (camera field) | 1.44 | 10.1 |
| 3 rectangular, sharp corners | 7.78 (corners) | 5.12 | 6.62 | 2.99 | 8.23 (corners) | 0.83 | 5.8 |
| 4 rounded rectangle (R12) | 3.83 (corners) | 3.49 | 5.01 | 2.73 | 4.57 (camera field) | 1.49 | 10.5 |
| 5 square section fused in (PR 87) | 7.79 (corners) | 4.49 | 5.97 | 2.86 | 7.77 (corners) | 0.87 | 6.2 |
<!-- /table:stress -->

Hand checks ([`stress/hand_checks.py`](stress/hand_checks.py)). A flat clamped at its edges under 1 atm carries q
b²/(2 t²): 10.9 MPa for 44 mm flats at 3 mm (sections 3 and 5), 3.8 MPa for the rounded rectangle's 26 mm flats
and 2.7 MPa for the inset windows. A rectangle with 4 mm walls would carry 5.6 MPa (42 mm flats), and PR 87's
square section with 5 mm walls 3.2 MPa. The FEA differs where the edges are held differently: the square section's
flats are 70 mm long between closing walls, which carry part of the load (7.8 MPa, not 10.9), while the inset
windows' edges turn with the round wall, closer to a simply supported plate (Roark's coefficient for a 40 x 21.8
mm plate gives 3.1 MPa; the FEA gives 4.0 MPa at the joints and 3.95 MPa mid-window).

**The rectangle's corners** ([`stress/corner_slice.py`](stress/corner_slice.py)). A 3D model of the fully
rectangular tube needs 0.5 mm elements along its whole corner to resolve the 0.5 mm inside radius: 757k nodes,
more than the runner's 16 GB could solve. Away from its ends a long section is in plane strain. A 0.3 mm slice of
one quarter, held axially on both faces, gives the stress of an infinitely long section, and a real one, stiffened
by its ends, carries less. The peak settles by 0.4 mm corner elements and stays put down to 0.05 mm. The rounded
rectangle, solved both ways, checks the slice: 3.76 MPa at the corner against 3.83 MPa at mid-length in 3D, and
3.49 MPa mid-flat in both.

<!-- table:slice -->
| Long section | Wall, mm | Corner radius outside / inside, mm | Vacuum: largest tension, MPa (where) | Vacuum, mid-flat inside, MPa | Vacuum, inside corner, MPa | Margin on 6.8 MPa | Clamped-strip hand check, MPa | 1 bar inside: largest tension, MPa (where) | Allowable inside, kPa gauge | Change on the last mesh halving |
|---|---|---|---|---|---|---|---|---|---|---|
| 3 rectangle | 3 | 3.5 / 0.5 | 7.83 (outside, flat, next to the corner radius) | 5.13 | -28 | 0.87 | 10.9 | 27.44 (inside, middle of the corner radius) | 25 | 0.7 % |
| 3 rectangle, 4 mm wall | 4 | 4.5 / 0.5 | 3.55 (outside, flat, next to the corner radius) | 2.53 | -17 | 1.92 | 5.6 | 16.50 (inside, middle of the corner radius) | 41 | 0.1 % |
| 3 rectangle, 5 mm wall | 5 | 5.5 / 0.5 | 1.78 (outside, flat, next to the corner radius) | 1.40 | -11 | 3.82 | 3.2 | 10.97 (inside, middle of the corner radius) | 62 | 0.9 % |
| 4 rounded rectangle | 3 | 12 / 9 | 3.76 (outside, middle of the corner radius) | 3.49 | -7 | 1.81 | 3.8 | 6.65 (inside, middle of the corner radius) | 102 | 0.0 % |
<!-- /table:slice -->

The tight inside radius is not where a rectangle fails: it sits in compression (-28 MPa, against a compressive
strength over 1.1 GPa in [TGP's property table](https://web.archive.org/web/20191213004822/https://www.technicalglass.com/technical_properties.html)). The largest tension is on the outside, just onto the flat from where the
3.5 mm outer radius begins: 7.83 MPa at a 3 mm wall, a 0.87 margin. A clamped beam with the 47 mm centerline span
gives the same number at that point (8.7 MPa of bending less the wall's 0.8 MPa of hoop compression). The
clamped-plate check's 10.9 MPa is higher because it applies the moment at the corner's center to a 3 mm section,
but the glass there is several times thicker. A 4 mm wall halves the peak (3.55 MPa, margin 1.92). Pressure inside
turns the tight radius into the weak spot: 27.4 MPa at 1 bar, so a 3 mm rectangle tolerates 25 kPa of
overpressure at the design stress. The 0.5 psig reliefs (3.4 kPa) stay well inside that.
The 3D model with 1 mm corner elements (285k nodes) agrees at mid-length: 7.78 MPa under vacuum where the flat
meets the corner, 8.23 MPa with the heat added (margin 0.83), and 5.1 MPa mid-flat in the camera's field.

**Vacuum is a real case for option C.** The load lock is pumped to 10 Torr between transfers. A pump-purge or a
leak check with the inner gate open puts nearly a full atmosphere on the window flats. The gas-ends work caps
overpressure at its 0.5 psig reliefs (3.4 kPa), so 1 bar inside never happens; it is tabulated as a bound.

**Heat-up, cool-down and loading.** A 3 mm wall ramped at 10 K/min lags 1.2 K through its thickness, which adds
at most 0.06 MPa; at the 20 K/min the `transient-c/` run's 1D tube uses, 2.4 K and 0.11 MPa. Opened to cool at
about 100 K/min, it lags 12 K and adds at most 0.57 MPa. The transient run (issue 84, on PR 87's square section)
found that loading a cold carrier raises the window's peak tension from 2.96 to 3.08 MPa at the center point and
from 3.12 to 3.25 MPa at 1,700 sccm and 775 °C, while the window's outer face dips 64 to 66 K for about a minute.
The same 0.13 MPa on section 2's thermal case gives about 2.9 MPa. A load follows the load lock's argon backfill
(`../cycle-time.md`), so it does not coincide with vacuum. None of these changes the table.

## Sealing and connections

- **1 and 2:** the tube's ends stay round, so the KF50 O-ring compression couplings (GC04, MTI FL50KF50) seal
  as in PR 87. The O-rings sit 105 and 115 mm from the furnace end caps (model checks 6). Section 2's windows
  are fused quartz to quartz. That is the same material, so it needs no graded seal and has no expansion
  mismatch. The joints run at 615 to 745 °C, far below fused quartz's 1,120 °C strain point. A NASA patent
  (US 4,614,428) fused polished silica windows to a tube by heating the tube wall rather than the window, then
  re-polished and annealed. Ask for an anneal (cooling at up to 100 °C per hour through the strain point) and a
  helium leak check or a vacuum hold before first use (REQ-391).
- **3 and 4:** no stock O-ring coupling, flange or viewport fits rectangular glass. The section needs round ends
  fused on through rectangle-to-round transitions. Glassblowers shape these over graphite mandrels, and the
  shape is the custom part. The transitions must sit inside the split furnace's body: its insulation ends have
  52 mm holes, and the section's diagonal is 61 mm (rounded) or 71 mm (sharp).
- **5:** each end of the square section needs a closing wall with the round bore through it. Those are sharp
  inside corners at fused joints in the hot zone, plus four seams to anneal.
- **6:** a room-temperature viewport on a KF flange at the tube's end, sealed by O-ring. It keeps the tube plain
  but needs a purge to keep tar off the cold glass.
- **Graded seals and CF ends:** none of the sections needs a graded seal, because every joint is quartz to
  quartz. One would enter only with borosilicate tubing (VitroCom's large rectangular tubing is borosilicate),
  and borosilicate cannot take the growth zone: its strain point is about 510 °C and it softens near 820 °C.
  CF ends would need a graded quartz-to-Kovar seal at each end of the tube; the KF compression couplings avoid
  that and keep the seals under 50 °C (the transient run's limit), 105 to 115 mm outside the furnace.
- **Bake:** air at 800 to 850 °C (REQ-341; Robofurnace baked 30 min at 850 °C, In 2011 10 min) is far below the
  strain point. Devitrification grows above about 1,000 °C and where skin oils touched the glass, so handle the
  tube with gloves.

## The load lock, the sled and the robot

The window flats narrow the bore to ±19.5 mm (y) over |z| ≤ 10.2 mm. The sled is ±14.6 mm wide, and the round
floor where its runners ride is unchanged (runners touch at z = -21.6 mm, the flats end at z = -10.2 mm). The
model's transfer check is unchanged: 1.56 mm from the sled body to the tube, against 1.5 mm, set by the round
bore elsewhere. All 17 checks pass ([`../cad/out/report_c.md`](../cad/out/report_c.md)), as does the hand-off
replay against ping A's mobile-manipulator model ([`../cad/out/robot_check_c.md`](../cad/out/robot_check_c.md)).
Rectangular and rounded-rectangle sections would add the 0.37 mm floor step at their transitions, which PR 87's
check 3 limited to 1.0 mm. Their glassblown transitions are irregular where the runners would cross them.

## Fouling and cleaning

Pyrolytic carbon from ethylene grows about 70 times slower on the window's 615 °C cold spot than on the 744 °C
wall (activation energy about 250 kJ/mol). Soot carried by thermophoresis moves toward the coldest glass,
though, and burn-off is also slower there. This holds for every flat-windowed section (1 too, at its slot). Flat
and curved walls collect alike. Corners (3 and 5) and end walls (5) trap deposits in slow gas, and they are
harder to see and burn out. Proposed: an insulating plug in each slot, closed during the air bake so the window
reaches furnace temperature and burns clean. It also cuts the slot's 22 W loss while the furnace idles. Track
transmission with the backlight before every insert (RISK-341, REQ-341).

The `transient-c/` run (issue 84, on PR 87's square section) puts each window's carbon at 0.64 to 6.4 nm per run,
enough to halve the backlight within 1 to 18 runs, and proposes an 850 °C dry-air bake when it does (DEC-343,
36.5 min). Section 2's windows sit at the same cold spot (outer face 615 to 641 °C against 615 to 645 °C), so
those numbers and that bake carry over unchanged.

## Sourcing

From [`sourcing/README.md`](sourcing/README.md) and [`sourcing/vendors.csv`](sourcing/vendors.csv) (49 rows, 33 vendors,
public pages read 2026-12-16; no sign-ins, no contact). Pages that refused the runner were read through the lab
Pi's browser (TGP, Edmund Optics, Alibaba); Made-in-China showed a captcha there too, and the pass stopped:

- No US or European stock list has rectangular or square fused quartz near 40 to 60 mm. The largest stocked sizes
  are F&D's 25 mm ID square (256.09 USD per foot) and TGP's 14 mm square.
- Only Chinese makers list 50 x 50 mm square quartz with 3 to 6 mm walls (TOQUARTZ and ATCERA AT-QTZ-FG004, up to
  1,000 mm long, ±0.5 mm standard). It is made to order in 4 to 6 weeks, with no price shown.
- Rounded-rectangle quartz is custom only (TGP, SCHOTT).
- A windowed or shaped tube is custom everywhere. The nearest priced anchor is MTI's TQ25FB shaped tube at
  998.00 USD, so GC03's 1,000 to 3,000 USD placeholder stands.
- Polished 2 in. square window blanks cost 25.50 USD (TGP, 1/8 in., flat within 0.00011 in. per inch), 27.72 USD
  (Esco Q620125, 3.18 mm, 2 waves per inch) or 135.00 USD (Edmund #47-231, Corning 7980, 4 mm, 1 wave, 20+ in
  stock). One blank yields both windows. They are now GC30, with TGP's plate as the alternative from the shop
  that would also fuse it.
- Shops that do this work: Technical Glass Products (Ohio), Precision Glassblowing (Colorado; rectangular
  fused-silica cells on CF flanges, 1 to 6 weeks), GM Quartz (California; CMP polishing) and Robson Scientific
  (UK).

## Recommendation, records and changes

- **Decision (agent-proposed):** DEC-390 in [`decisions/decisions.csv`](../../../../decisions/decisions.csv). Pending
  Sterling and Rob.
- **CAD:** [`../cad/model_c.py`](../cad/model_c.py) and [`../params.yaml`](../params.yaml) (`option_c.window_flats`; the
  square section's block stays because PR 87's heat-flow scripts still mesh it). Focus shift 0.98 mm (ray trace)
  instead of 2.5 mm. STEP: [`../cad/out/option_c_revA.step.gz`](../cad/out/option_c_revA.step.gz).
- **BOM delta:** GC03 respecified (two polished window flats instead of the square section; price placeholder
  unchanged at 1,000 to 3,000 USD each, qty 2). New GC30: polished window blanks (Esco Q620125, 27.72 USD, qty 6,
  only if the glassblower wants them supplied). Roll-up regenerated.
- **Requirements:** REQ-390 (window bow 2 µm or less over the field after a uniform wedge), REQ-391 (vacuum at
  temperature within 6.8 MPa) and REQ-392 (a narrow backlight aimed through the far window within 0.5 mrad).
  These ids were 380 to 382 until the geometry run on this issue took the 380s for its own records; the 390s
  were free on every branch.
- **Risks:** RISK-390 (a one-off glass part: distortion from fusing, lead time) and RISK-391 (depth of field
  across the 13 mm forest and the backlight's unknown divergence).
- **Interfaces:** IF-04's option C paragraph in [`docs/interfaces.md`](../../../../docs/interfaces.md) now describes
  the inset windows, the 46.5 mm lens clearance and the vacuum stress.
- **Outreach:** [`outreach/growth/quartz-window-tube-rfq.txt`](../../../../outreach/growth/quartz-window-tube-rfq.txt),
  a budgetary quote request for Sterling to send to two or three shops.

Next steps, if DEC-390 is accepted:

1. Send the quote request. The answers that matter most: can the shop fuse polished plates without bending them,
   and how will it measure the bow after fusing (REQ-390, RISK-390)?
2. In POC-IS-01, measure the backlight's divergence, set its aim through a flat window with the turned step gauge
   (REQ-392), and image the same gauge through a plain round tube with a backlight that fills the lens. That last
   run tests the fallback.
3. Replace GC03's placeholder price with the quotes, and hold the delivered tube under vacuum at 750 °C before
   first use (REQ-391).

## Limits

- The CHT meshes are coarse (190,000 to 450,000 cells), and the rectangular sections are modeled through the
  whole domain without their transitions.
- The forest is a square block with a rough top. Real tops are rounder at the edges. Rays are traced at x = 0 and
  shifted across the field.
- The end-on estimate uses the slot-free round tube's gas field (the slotted tube's gave 41 to 138 µm), a
  straight-ray integral and no turbulence. The time-varying part is not modeled.
- Drawn flats were modeled with a quadratic thickness bow of 2, 10 or 25 µm. No vendor publishes the real
  figure.
- The stress models are linear elastic, with the CHT's steady temperatures. The fused joints are modeled as one
  piece of glass, with no residual stress from fusing or annealing. The 3D meshes coarsen past |x| = 40 mm, and
  the rectangle's 0.5 mm radii are resolved only in the plane-strain slice, which leaves out the stiffening from
  the tube's ends (so it errs high).

## Files

| Path | What |
|---|---|
| [`imaging/optics.py`](imaging/optics.py), [`imaging/analyze.py`](imaging/analyze.py) | ray tracer and thin-ray table (`out/imaging.json`) |
| [`imaging/frames.py`](imaging/frames.py), [`imaging/run_frames.sh`](imaging/run_frames.sh), [`imaging/run_frames_s2.sh`](imaging/run_frames_s2.sh), [`imaging/run_tilt.sh`](imaging/run_tilt.sh) | simulated frames and heights (`out/frames_f8_fill.json`, `out/frames_f8_bl0.5deg.json`, `out/frames_f8_bl0.5deg_tilt*.json`) |
| [`imaging/endon.py`](imaging/endon.py) | end-on gas shift (`out/endon.json`; the slotted tube's in `out/endon_round_slots.json`) |
| [`cht/ts_mesh.py`](cht/ts_mesh.py), [`cht/ts_case.py`](cht/ts_case.py), [`cht/queue1.sh`](cht/queue1.sh), [`cht/queue2.sh`](cht/queue2.sh) | meshes and CHT cases (`cht/out/`) |
| [`stress/ts_stress.py`](stress/ts_stress.py), [`stress/run_corner_cases.py`](stress/run_corner_cases.py), [`stress/corner_slice.py`](stress/corner_slice.py), [`stress/hand_checks.py`](stress/hand_checks.py) | CalculiX in 3D (center case and the operating window's corners), the rectangle's corners in a plane-strain slice, and hand checks (`stress/out/`) |
| [`sourcing/`](sourcing/) | vendors, sizes, tolerances, prices and lead times |
| [`figures.py`](figures.py), [`summarize.py`](summarize.py) | figures (`out/`) and the tables in this file |
| [`render_section.py`](render_section.py), [`clip.py`](clip.py) | the CAD render of the window flats and the comparison clip (`out/tube_section_clip.mp4`, [YouTube, unlisted](https://www.youtube.com/watch?v=vN6aUrlIpys)) |

Rerun: `bash cht/queue1.sh`, `bash stress/queue_stress.sh`, `bash imaging/run_frames.sh`,
`python imaging/analyze.py --round-window cht/out/ts_round_slots_Tf750_Q1500_r1.4_poff_window.npz`,
`python imaging/endon.py --case <the round_noslot run>`, `python figures.py all`, then `python summarize.py`. Use
CadQuery's Python 3.12 venv (cad-and-visualization skill) and the `cnt-cht:2412-ob` solver image
(`simulation/coupled-cht/docker/`).
