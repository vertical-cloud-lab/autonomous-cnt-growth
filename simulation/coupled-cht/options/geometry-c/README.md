# Option C's tube geometry as design variables, and condensation downstream of the growth zone (issue 84)

**Status (2026-12-16): done for this run.** Agent-run on branch `claude/option-c-geometry` (draft PR 90), stacked on
PR 89's `claude/option-c-sweep`. Every number here is simulated and unmeasured, and every proposal is
agent-proposed and not yet accepted.

**In plain words.** A narrower preheat tube makes cleaner gas, and it lets the preheat run 100 to 200 K hotter
inside PR 89's limits. Still, no preheat tube, length or temperature grows taller forests than leaving the preheat off,
and today's 280 mm gap between the furnaces is already the right arrangement. The real change this study asks for is
downstream: tar condenses in the tube's outlet end and the exhaust tee, where the sled passes and where the 800 °C
burn-out never reaches. Holding those parts at 150 °C, with a cooled trap after the tee, moves it into one part that
is easy to change.

Clip (36.5 s, the eight figures, unlisted): https://www.youtube.com/watch?v=tW89SpCBFzE

## The question

PR 89's steady sweep ([`../sweep-c/`](../sweep-c/README.md)) found that ethylene breakdown, not heat transfer, sets
option C's operating window. The 2 in. preheat tube holds the gas 3.5 to 4.2 s, which over-cracks the ethylene above
650 to 750 °C. The 280 mm gap between the two furnaces cools the gas to about 213 °C before the growth zone (with the
agent-proposed furnace wall profile). This folder treats the tube's geometry as design variables:

1. **Preheat geometry:** the preheat tube's bore and heated length, to separate "how hot" from "how long" at the
   1,000 to 1,700 sccm the growth side needs, with the pressure drop and the flow regime.
2. **The gap:** today's gap against a shorter gap, one multi-zone furnace on one tube, and a heat-traced gap, each
   bounded over the wall-profile uncertainty.
3. **Downstream of the growth zone:** where tars, PAHs, water and soot condense or deposit as the exhaust cools, how
   much per run, what that means for cleaning, and where a hot outlet, a cold trap or a planned cooling rate puts it.
   The gas-ends run on this issue owns the bubbler and exhaust hardware; this folder gives it the numbers
   ([`out/downstream_for_gas_ends.md`](out/downstream_for_gas_ends.md)).
4. **Recommendation:** the preheat geometry and gap arrangement, the CAD changes proposed and the BOM delta.

The transient run on this issue owns [`../transient-c/`](../transient-c/); this folder does not edit it.

## What ran

All on the runner (2 vCPU), no ORC:

| Step | Script | Cases |
|---|---|---|
| The 1D model with the geometry as design variables; at today's geometry it returns PR 87's and PR 89's model to 1e-13 K | [`tube1d.py`](tube1d.py) (`python tube1d.py check`) | |
| Preheat sweep: 10, 16, 25 and 50 mm OD (8, 13, 22 and 44 mm bore) × heated 50, 100, 200, 400 mm × 600 to 1,000 °C × 1,000, 1,300, 1,700 sccm, plus preheat off | [`design.py`](design.py) `preheat`, [`run_geom.py`](run_geom.py) | 387 |
| "How hot against how long": an ideal preheat at 650 to 1,000 °C for 0.01 to 10 s, then today's tail | [`map_ttau.py`](map_ttau.py) | 425 |
| Gap arrangements, each at three wall profiles | `design.py gap` | 408 |
| The operating window on PR 89's axes: five preheats × preheat off and 600 to 1,000 °C × growth 700 to 800 °C × four flows, plus the profile bracket | `design.py window` | 1,424 |
| Downstream: CRECK and ABF chemistry to the outlet, wall condensation, soot by thermophoresis, the burn-out's reach, hot purge, dead leg | [`downstream.py`](downstream.py) | 7 cases × 6 outlet variants |
| Plug-flow bound: a 2D laminar energy march and CRECK along 40 stream tubes through three preheats | [`laminar_check.py`](laminar_check.py) | 3 |
| Tables, figures, clip, numbers for the gas-ends run | [`analysis.py`](analysis.py), [`figures.py`](figures.py), [`clip.py`](clip.py), [`gas_ends_numbers.py`](gas_ends_numbers.py) | |

Every case gets the gas at the catalyst from CRECK C1-C3 HT and a predicted height from PR 89's two growth links
(species link M2 and the twin's own law M1, 400 draws, PR 89's coupon fits), and is checked against PR 89's limits
(tar life loss at most 0.20, ethylene's carbon share at least 0.5, coupon spread at most 5 K, window tension at most
3.5 MPa, seals at most 150 °C, initial rate at least 10 µm/min). Recipe A's ratio, dry, unless stated. Heights are
the species link's median at 1,300 sccm unless stated, with the 16 to 84 % band or the wall-profile bracket where
given.

## Results

### 1. Preheat geometry: a narrow tube makes cleaner gas, but not taller forests

**At equal acetylene at the catalyst, narrow and hot beats wide and slow.** Interpolated to 1,000 ppm of acetylene at
the catalyst (1,300 sccm, growth 750 °C; [`out/preheat_equal_acetylene.csv`](out/preheat_equal_acetylene.csv)):

| Preheat tube, heated length | Set point needed | Benzene, ppm | Methane, ppm | Tar, % of carbon |
|---|---|---|---|---|
| 10 mm, 100 mm | 887 °C | 343 | 8,842 | 1.00 |
| 10 mm, 200 mm | 851 °C | 422 | 10,499 | 1.15 |
| 16 mm, 100 mm | 851 °C | 482 | 11,772 | 1.26 |
| 25 mm, 100 mm | 815 °C | 663 | 15,931 | 1.53 |
| 2 in., 100 mm | 790 °C | 1,803 | 33,810 | 2.91 |
| 2 in., 200 mm (today) | 760 °C | 3,020 | 48,594 | 4.03 |

So at the same heated length the 10 mm tube makes 5.3 times less benzene (100 mm) and 7.2 times less (200 mm), with
3.8 and 4.6 times less methane. At 2,000 ppm the 2 in. tube's benzene runs to 6,000 to 24,000 ppm.

**"How long" and "how hot" trade along one line.** In the map of an ideal preheat ([`out/map_ttau.csv`](out/map_ttau.csv)),
half the forest's height is lost at 750 °C for 4.1 s, 800 °C for 1.2 s, 850 °C for 0.43 s, 900 °C for 0.16 s and
950 °C for 0.06 s: each 50 K hotter costs the same height in 2.2 to 3.3 times less time. The height stays within 5 %
of no preheat up to 900 °C for 0.01 s, 800 °C for 0.1 s, 700 °C for 1.2 s and 650 °C for 4.2 s. The real preheats
fall on the map where their equivalent time puts them (the 2 in., 200 mm tube at 700 °C: 2.7 s, 0.90 of no preheat;
the 10 mm, 100 mm tube at 900 °C: 0.025 s, 0.84).

**No preheat beats no preheat.** The preheat off gives 324, 352 and 364 µm at 1,000, 1,300 and 1,700 sccm (species
link; 277, 272 and 238 µm on the twin's own law). The best preheat in the sweep, 10 mm × 400 mm at 650 °C and
1,000 sccm, gives 338 µm against 324 (4 %, well inside the 16 to 84 % band of 255 to 433 µm); every other is within
2 % or below. A narrow tube moves the edge, not the benefit: the acetylene it adds raises the initial rate, and the
tar that comes with it shortens the catalyst's life by about as much.

**Hottest preheat set point inside PR 89's limits** (species link, growth 750 °C; [`out/preheat_table.csv`](out/preheat_table.csv)):

| Preheat tube, heated length | 1,000 sccm | 1,300 sccm | 1,700 sccm |
|---|---|---|---|
| 10 mm, 50 mm | 900 | 950 | 1,000 |
| 10 mm, 100 mm | 850 | 900 | 950 |
| 10 mm, 200 mm | 800 | 850 | 900 |
| 10 mm, 400 mm | 800 | 800 | 850 |
| 16 mm, 100 mm | 800 | 850 | 900 |
| 25 mm, 100 mm | 750 | 800 | 850 |
| 2 in., 100 mm | 750 | 750 | 800 |
| 2 in., 200 mm (today) | 700 | 700 | 750 |
| 2 in., 400 mm | 650 | 700 | 700 |

(°C, on the sweep's 50 K grid; the full 16-row table is in [`out/summary.md`](out/summary.md).) The limit that binds
first is PR 89's tar life loss (at most 0.20) in all 187 groups of the preheat and window sweeps where one binds
(twice the initial rate fails at the same step); ethylene's carbon share and the rate fail only hotter.

**Pressure drop and flow regime.** Laminar everywhere: the largest Reynolds number is 153 and the Mach number stays
under 0.003. The largest pressure drop is 23 Pa (10 mm × 400 mm at 1,000 °C and 1,700 sccm). In the 2 in. tube
(200 mm heated) the gas has Re 17 and a Richardson number of 8 to 9 (buoyancy could stir it; the 1D model assumes plug
flow) and takes 2.0 s to diffuse across a 4.1 s stay. In the 10 mm tube (100 mm) Re is 86, the Richardson number
0.001, and radial diffusion takes 0.053 s of a 0.058 s stay. In both, the gas crosses the bore about once while it is
hot, so the model's one gas temperature hides a hotter, slower layer at the wall and a cooler, faster core (checked
below, under Limits). Axial Péclet numbers are 29 and 48, so mixing along the tube is small.

### 2. The gap: today's 280 mm gap does no harm; closing or heating it costs height

At 1,300 sccm ([`out/gap_table.csv`](out/gap_table.csv)); height with the wall-profile bracket (each furnace's flat
zone 50 mm shorter or longer):

| Gap | 2 in., 200 mm preheat at 700 °C: coldest gas in the gap; time above 700 °C before the coupon; height | 10 mm, 100 mm preheat at 900 °C: same |
|---|---|---|
| today: two bodies 40 mm apart (heated zones 280 mm apart) | 211 °C; 1.15 s; 319 µm (273 to 357) | 221 °C; 1.34 s; 295 µm (209 to 362) |
| bodies butted (240 mm) | 283 °C; 1.25 s; 313 µm (271 to 358) | 308 °C; 1.43 s; 294 µm (211 to 358) |
| custom bodies, 60 mm inner vestibules (120 mm) | 428 °C; 1.06 s; 328 µm (257 to 356) | 449 °C; 1.23 s; 307 µm (162 to 366) |
| narrow tube carried on through the gap to −220 mm | | 250 °C; 1.33 s; 302 µm (215 to 361) |
| narrow tube carried on to the growth zone, −100 mm | | 251 °C; 1.42 s; 294 µm (219 to 354) |
| gap heat-traced at 300 °C | 364 °C; 1.43 s; 309 µm (266 to 346) | 366 °C; 1.62 s; 282 µm (201 to 356) |
| gap heat-traced at 450 °C | 484 °C; 1.72 s; 291 µm (252 to 329) | 487 °C; 1.92 s; 262 µm (181 to 339) |
| gap heat-traced at 600 °C | 612 °C; 2.19 s; 263 µm (227 to 299), outside the window | 617 °C; 2.40 s; 227 µm (159 to 311) |
| one two-zone furnace on one tube (40 mm transition) | 703 °C; 3.26 s; 273 µm (253 to 301), outside the window | 827 °C; 2.56 s; 42 µm (23 to 143) |
| preheat off (today's gap) | 25 °C; 1.15 s; 347 µm (330 to 371) | |

The gap is where the cracking stops: the gas cools to about 210 °C and nothing reacts below about 500 °C. Shortening
the gap changes the height less than the wall-profile bracket does. Heating it, or replacing both furnaces with one
two-zone furnace, keeps the gas hot for longer and lowers the height; with the 10 mm preheat at 900 °C, one two-zone
furnace drops the height from 295 to 42 µm.

**Sterling's question: different tube diameters after the preheat?** No. Carrying the 10 mm tube on through the
gap (to −220 mm) or nearly to the growth zone (−100 mm) gives 302 and 294 µm against 295 µm. The narrow preheat tube
already speeds the gas through the hot part, and in the gap the gas is below 500 °C, where speed no longer matters.
A narrower tube past the growth zone would only raise the pressure drop and shorten the distance over which the
exhaust cools, which moves condensation closer to the furnace (result 3).

### 3. The operating window on PR 89's axes

Hottest preheat set point that passes all of PR 89's limits at 1,500 sccm (species link; in parentheses, the range
over the wall-profile bracket; [`out/window_table.csv`](out/window_table.csv)):

| Preheat tube | growth 700 °C | 725 °C | 750 °C | 775 °C | 800 °C |
|---|---|---|---|---|---|
| 2 in., 200 mm (today) | 750 | 750 (700 to 750) | 750 (700 to 750) | 700 (700 to 750) | 700 |
| 10 mm, 200 mm (an insert in today's preheat furnace) | 900 | 900 (850 to 950) | 850 (850 to 900) | 850 (800 to 900) | 850 |
| 10 mm, 100 mm | 950 | 950 (900 to 1,000) | 900 (850 to 1,000) | 900 (850 to 1,000) | 900 |
| 10 mm, 50 mm | 1,000 | 1,000 | 1,000 | 950 | 950 |
| 16 mm, 100 mm | 900 | 900 | 850 | 850 | 850 |

**How the window moves:** its preheat edge rises 100 to 150 K at 1,500 sccm with a 10 mm, 200 mm insert, and 100 to
200 K across all four flows (at 1,300 sccm: 800 to 900 °C against today's 650 to 700 °C). A 10 mm tube heated over
50 mm gains 200 K or more (it reaches the grid's 1,000 °C top at 1,500 to 1,700 sccm). The growth-side edges
do not move: with the preheat off, the species link passes at growth 700 to 800 °C at every flow but
800 °C at 1,000 sccm, and the twin's own law passes only at 750 °C with 1,500 to 1,700 sccm and 775 °C with
1,700 sccm, as in PR 89. The tallest forests stay at the preheat off. So the narrow tube buys a wider and cleaner
preheat knob for experiments that need gas-phase precursors (SQ-31), not a taller forest.

### 4. Downstream of the growth zone: where the tar, water and soot go

Per 10 min growth step, as drawn (outlet end, tee and exhaust parts at room temperature); CRECK's tar is an upper
bound and is bracketed as light (naphthalene's vapor pressure) and heavy (pyrene's)
([`out/downstream.json`](out/downstream.json), [`out/downstream_for_gas_ends.md`](out/downstream_for_gas_ends.md)):

| Case | Tar, mg per run | Dew point, light / heavy | In the sled's path (tube end and tee), light / heavy | Benzene, mg per run |
|---|---|---|---|---|
| preheat off, 1,500 sccm (PR 89's starting recipe) | 1.8 | 10 / 105 °C | 0 / 1.4 mg | 32 |
| preheat off, 1,300 sccm | 4.0 | 18 / 116 °C | 0 / 3.3 mg | 48 |
| 2 in., 200 mm preheat at 700 °C (the window's edge) | 9.7 | 27 / 128 °C | 1.3 / 8.1 mg | 85 |
| 10 mm, 100 mm preheat at 900 °C (the window's edge) | 23.4 | 37 / 140 °C | 9.9 / 19.8 mg | 143 |
| 2 in., 200 mm preheat at 750 °C (PR 87's setting) | 51.8 | 46 / 152 °C | 29.6 / 43.4 mg | 248 |

- **Where it lands.** Heavy tar starts to condense at x = 255 mm, just past the growth furnace's body (which ends at
  220 mm), and peaks at 0.8 mg per cm a run at x = 265 mm (2 in. edge). Light tar condenses from the KF50 coupling
  on (x = 445 mm). Half of it lands by x = 350 mm (heavy) or 530 mm (light).
- **The burn-out does not reach it.** With the growth furnace at 800 °C in air (1,000 sccm), the wall stays above
  400 °C only to x = 168 mm and above 150 °C to 228 mm; it is 66 °C at 300 mm and 31 °C at the outlet seal.
- **A hot outlet moves it off the sled's path.** Held at 150 °C, the outlet end and the tee collect no tar at any
  setting inside the window (6.0 mg a run only at PR 87's setting, whose heavy dew point is 152 °C). At 120 °C they
  would still collect 3.8 mg (2 in. edge) and 15.9 mg (10 mm edge). The rule: hold the set point at least 10 K above
  the recipe's heavy dew point, so 115 °C at the starting recipe and 150 °C for the whole window.
- **Then a cooled trap, with a coalescer.** After a 150 °C outlet, a 10 °C water-cooled trap right after the tee
  catches 83 % (2 in. edge) to 92 % (10 mm edge) of the light tar and 99 % of the heavy (9.6 of 9.7 mg at the 2 in.
  edge). At the starting recipe the light tar's dew point (10 °C) equals the trap's temperature, so it passes as
  vapor; only the heavy part stays. The gas's core supersaturates in a cold trap (2.1 to 4.1 times for the light
  tar at the window's edges, far more for the heavy), so part of the tar forms a fog that walls do not catch: a
  fiber or polyester coalescing element after the cold section catches it. A planned cooling rate (a 0.6 m KF40
  spool graded from 140 to 25 °C) keeps the supersaturation at 1.06 to 1.84 but catches less and spreads the deposit
  over the cross and bellows, so one cold trap with a coalescer is easier to clean.
- **Benzene passes every room-temperature part** (32 to 143 mg a run in the window; dew points −46 to −29 °C) to
  the bubbler and the building exhaust. Only a −40 °C trap would catch most of it (196 of 248 mg at PR 87's setting),
  and it is not worth one: vent it.
- **Water never condenses at room temperature.** Frost points: −60 °C at 10 ppm, −42 °C at 100 ppm, −32 °C at
  300 ppm.
- **Soot** (no soot model here; fractions of whatever leaves the growth zone, by thermophoresis): small particles
  deposit 38 % on the cooling walls, 7 % before x = 168 mm (where the burn-out cleans), 17 % before 220 mm and 36 %
  in the tube's end overall; micron flakes 12 %. A 150 °C outlet moves 6 points of it past the tee. Soot in the
  outlet end therefore builds up whatever the outlet temperature, so it needs a scheduled look.
- **Hot purge.** If the outlet is not heated, argon at 150 °C clears one run's heavy deposit from the outlet end in
  0.5 min (starting recipe), 2.9 min (2 in. edge) or 7.0 min (10 mm edge).
- **The dead leg to the inner gate** (about 120 mm of 100 mm bore toward the load lock): light tar vapor diffuses in
  at 0.19 mg a run with no flow, 0.08 mg with 50 sccm of argon from the load-lock side and 0.002 mg with 200 sccm.
- **Per day** (27 to 44 runs): 0.05 to 0.08 g of tar at the starting recipe, 0.26 to 0.43 g at the 2 in. edge,
  0.63 to 1.03 g at the 10 mm edge. Per hour of growth gas, 0.011 to 0.14 g/h, which the gas-ends run's trap sizing
  (0.033 to 0.33 g/h) covers.
- **ABF**, which carries the PAHs explicitly, makes 1,842 to 43,058 times less naphthalene than CRECK's lumped tar and
  almost no pyrene. Plata et al. 2009 (doi:10.1021/es901626p) measured PAHs up to benzo[a]pyrene from heat-treated
  ethylene and hydrogen near these temperatures, so the tar is real; the trap is sized to CRECK.

**Maintenance and bake schedule** (proposed):

| When | What | Why |
|---|---|---|
| Every run | the burn-out at 800 °C in air, outlet tapes on | cleans the growth zone to x = 168 mm; the tapes keep tar off the sled's path |
| Every run, if the outlet is not heated | a 150 °C argon purge of the outlet end (0.5 to 7 min) | the heavy tar otherwise accumulates at x = 255 to 440 mm |
| During growth | 200 sccm of argon from the load-lock side | keeps tar vapor out of the dead leg to the inner gate |
| Weekly | look at the trap element and the outlet end through the tube | soot and tar build-up |
| After the first 20 runs | weigh the outlet deposit and the trap element (REQ-380) | checks these numbers |
| When the exhaust's pressure at a set flow rises 0.3 kPa, or every six months | change the trap element (the gas-ends run's rule) | a 50 g element lasts years at the starting recipe and 50 to 80 days at the 10 mm edge |
| On a schedule set by color | change the bubbler oil | benzene and light aromatics dissolve in it |

Handle trap elements, bubbler oil and outlet-end wipes as PAH-contaminated waste (RISK-382).

### 5. Recommendation

1. **Preheat: keep today's 2 in. tube with the preheat off by default** (DEC-341, DEC-380). Offer a 10 mm OD × 8 mm
   ID quartz insert through today's 200 mm preheat zone as an optional experiment kit (BOM delta GCG6, qty 0): it
   moves the preheat's edge from 700 to 850 °C at 1,300 sccm and makes 7 times less benzene at equal acetylene, for
   the experiments that want gas-phase precursors without the tar. Not part of the first build.
2. **Gap: keep today's two furnaces and the 280 mm gap** (DEC-381). No two-zone furnace, no heated gap, no narrow
   tube past the preheat furnace.
3. **Outlet: hold the tube's outlet end (x 220 to 440 mm) and the KF50 tee at 150 °C during growth**, with the outlet
   seal at or below 150 °C (DEC-382, REQ-380). Two heating tapes, a controller, an SSR, two thermocouples and
   insulation (BOM delta GCG1 to GCG5, $835 to $970).
4. **Trap right after the tee, cooled (10 to 25 °C), with a coalescing element**; move the exhaust hygrometer (G44)
   to the inlet side or behind the trap and a particle filter; 200 sccm of argon from the load-lock side during
   growth. The gas-ends run designs the trap and decides; its numbers are in
   [`out/downstream_for_gas_ends.md`](out/downstream_for_gas_ends.md).

The CAD changes are proposed in [`cad_proposal.md`](cad_proposal.md), not applied: the tube-section run on this issue
is changing option C's CAD at the same time, and the tapes and trap touch the integrated model's interfaces. The BOM
delta is [`bom_delta.csv`](bom_delta.csv) (not applied to `design/growth/bom.csv`).

## Figures

Doumont style (`.claude/skills/doumont-figures/SKILL.md`, checks in `media/figures-v3/style.py`), all simulated, in
[`out/figures/`](out/figures/) with each figure's sources and numbers in its JSON:

| Figure | Message |
|---|---|
| `geomc_frontier.png` | At equal acetylene, a 10 mm preheat tube makes 5 times less benzene than a 2 in. one |
| `geomc_map.png` | Each 50 K hotter costs the same height in a third of the time |
| `geomc_height.png` | No preheat tube grows taller forests than no preheat; a narrow one fails hotter |
| `geomc_window.png` | A 10 mm quartz insert would raise the window's preheat limit by 100 to 150 K |
| `geomc_gap_history.png` | In one two-zone furnace the gas never cools, and the height falls from 295 to 42 µm |
| `geomc_gap_height.png` | Closing or heating the gap lowers the height; today's 280 mm gap costs nothing |
| `geomc_outlet.png` | Tar condenses past the growth furnace, where the 800 °C burn-out never reaches |
| `geomc_outlet_options.png` | A 150 °C outlet and a 10 °C trap move the tar off the sled's path into one part |

The clip ([`out/clip/`](out/clip/), unlisted at https://www.youtube.com/watch?v=tW89SpCBFzE) holds each for 5 s with
0.5 s fades; frame and flicker checks pass.

## Limits

- **The narrow preheat is modeled as its own tube in the furnace's channel**, joined to the 2 in. tube by a step at
  the preheat body's end. The proposed insert sits inside today's 2 in. tube instead; the outer tube shields it a
  little, so its wall would run somewhat cooler at the zone's ends than modeled. Check with a thermocouple in the
  insert before trusting the set points to better than 50 K.
- **Plug flow and one gas temperature per ring.** [`laminar_check.py`](laminar_check.py) bounds it
  ([`out/laminar_check.json`](out/laminar_check.json)): a 2D laminar energy march (parabolic flow, the 1D wall
  temperature as the boundary; its fully developed Nusselt number is 3.657, exact 3.657) through each preheat at
  1,300 sccm, CRECK along 40 stream tubes, mixed at the preheat's exit and carried to the catalyst. The 1D gas lags
  the laminar mixing-cup temperature during the heat-up (by up to 104 K at one point in the 10 mm tube, 14 to 34 K on
  average above 500 °C), but that is worth only 2 to 6 K of preheat set point. If no species crossed the
  streamlines at all (the hot, slow gas at the wall cracking on its own), the tar at the catalyst would triple
  (15 to 51 ppm in the 10 mm tube at 900 °C; 4 to 31 ppm in the 2 in. tube at 700 °C), worth 24 to 28 K of set
  point, alike for all three tubes:

  | Preheat (1,300 sccm, growth 750 °C) | Tar at the catalyst: plug / laminar, one plug / laminar, segregated | Benzene, same | Equivalent set-point shift, segregated |
  |---|---|---|---|
  | 10 mm, 100 mm at 900 °C | 15 / 20 / 51 ppm | 516 / 618 / 836 ppm | 27 K |
  | 10 mm, 200 mm at 850 °C | 11 / 13 / 36 ppm | 409 / 440 / 570 ppm | 24 K |
  | 2 in., 200 mm at 700 °C | 4 / 4 / 31 ppm | 204 / 223 / 422 ppm | 28 K |

  Species diffuse about as fast as heat, so the truth lies between, and in the 2 in. tube buoyancy (Richardson number
  8 to 9) stirs the gas further toward plug flow. So the window's preheat edges may sit up to about 25 K lower than
  the 1D model says, for today's tube and the insert alike; the insert's 100 to 200 K gain stands. A 3D buoyant check
  of the 2 in. preheat is listed in PR 89's ORC brief (step 6b), not run.
- **CRECK lumps all tar heavier than benzene into one species** (C10H8). The tar mass is an upper bound and its
  volatility unknown, hence the light and heavy brackets. ABF makes far less.
- **No soot model.** The soot numbers are fractions of whatever soot leaves the growth zone.
- **Condensation is mass-transfer limited onto clean walls**, with the core's supersaturation as a fog flag; no
  nucleation or aerosol growth is modeled.
- **The growth links and coupon fits are PR 89's** (12 3D cases), with its limits as given; the wall profile is
  agent-proposed and bracketed by 50 mm either way.
- **Set points are on a 50 K grid**, so each window edge is good to 50 K, and up to about 25 K lower for the
  laminar profile (above).

## Records

- Decisions: DEC-380 (preheat geometry), DEC-381 (the gap), DEC-382 (the outlet end), all agent-proposed.
- Risks: RISK-380 (tar in the outlet end and sled path), RISK-381 (hygrometer and exhaust fouling, fog), RISK-382
  (benzene and PAHs in the exhaust and trap).
- Requirements: REQ-380 (hot outlet and removable trap); a proposed note on REQ-302 (the 10 mm insert passes to
  850 °C at 1,300 sccm with 0.13 s in the heated zone, so REQ-302's 1 s residence and 1,000 °C top cannot both hold).
- ORC: PR 89's brief ([`../sweep-c/orc/BRIEF.md`](../sweep-c/orc/BRIEF.md)) step 6b reruns this folder's growth step
  after the coupon refit; no new ORC jobs.

## Files

| File | What |
|---|---|
| `tube1d.py` | the 1D model with the geometry as design variables |
| `design.py` | the case lists (`preheat`, `gap`, `window`) in `doe/` |
| `run_geom.py` | runs the cases with chemistry and growth, writes `out/<design>.csv`, `_growth.csv`, `_histories.json` |
| `map_ttau.py` | the ideal-preheat map (`out/map_ttau*.csv`) |
| `analysis.py` | the tables (`out/summary.md`, `tables.json`, `preheat_table.csv`, `preheat_equal_acetylene.csv`, `gap_table.csv`, `window_table.csv`) |
| `downstream.py` | condensation, soot, burn-out reach, purge and dead leg (`out/downstream.json`) |
| `gas_ends_numbers.py` | the numbers for the gas-ends run (`out/downstream_for_gas_ends.md`, `.json`) |
| `figures.py`, `clip.py` | the eight figures and the clip, each with a `MANIFEST.json` |
| `laminar_check.py` | the plug-flow bound (`out/laminar_check.json`) |
| `bom_delta.csv` | proposed BOM lines (not applied) |
| `cad_proposal.md` | proposed CAD changes (not applied) |

To reproduce (Python 3.12 with Cantera 3.2; `TWIN_ROOT` points at a `claude/twin-truth` checkout, as for PR 89):

```bash
cd simulation/coupled-cht/options/geometry-c
python tube1d.py check                         # today's geometry against PR 87's model
python design.py preheat && python run_geom.py doe/preheat.csv --hist
python design.py gap && python run_geom.py doe/gap.csv --hist
python design.py window && python run_geom.py doe/window.csv --hist
python map_ttau.py
python analysis.py && python downstream.py && python gas_ends_numbers.py && python laminar_check.py
python figures.py && cd ../.. && python options/geometry-c/clip.py
python .claude/skills/provenance/scripts/manifest.py check simulation/coupled-cht/options/geometry-c/out/figures   # from the repo root
```

Set `OMP_NUM_THREADS=1` (and the BLAS equivalents) when running several workers on the runner.
