# Small sputter gun for iron, on pre-patterned alumina coupons (draft)

2026-12-30. Agent-proposed, for Rob to review and change. It is an alternative to the e-beam source of DEC-203; the
e-beam design, its CAD and the instrument BOM are unchanged. Nothing here has been built, measured or quoted.

**In short**

- **Concept:** alumina goes on in the BYU cleanroom, blanket or patterned, because its thickness does not need to vary.
  The instrument's own module then sputters only iron, with the thickness chosen for each coupon by the control software.
- **Speed:** it keeps pace with the hot-wall tube. A coupon needs about 1.5 to 2.5 min of iron. With a fast load lock, a
  batch of one takes 18 to 19 min door to door, against 34 to 57 min for a growth run. In a
  simulation with one robot, the tube makes 40 or more runs a day, against 40.3 with a ready stock of cleanroom coupons.
- **Ellipsometry in the chamber is a core requirement** (REQ-205): iron is measured as metal, before it sees
  air, on every blanket coupon and on the plain twin of every patterned sample (sections 4 and 5). It is in the parts, the times and the layout below.
- **Cost:** parts of **$105,280 to $138,430**, which is $31,444 to $42,944 less than the e-beam module. This counts the
  ports and windows; the ellipsometer head is the one the instrument already plans to buy (MTR1), moved into this chamber.
  With the hot-wall tube, the request's high end is $22,554 over $1.4M (placeholder personnel rates).
- **Patterned coupons are the main case** (section 4). Walls of 3 to 4 um need lithography. Each run pairs a sample, with
  one pattern and nothing else, with a plain twin on which the iron is read. Whether the openings stay clear of nanotubes is
  untested; resist and lift-off is the fallback.
- **Patterned and unpatterned growth, with the same module:** blanket and patterned alumina coupons run the same way. For
  patterned ones, pattern the alumina, not the iron: iron thickness stays free for every coupon and the iron never sees
  resist.

- **Dry loading of the tube is in the base design:** $2,950 to $8,200 keeps room moisture out at each load (section 6). A sealed
  argon carrier for the iron is a priced option, and an air-free vacuum link stays a later one.

All numbers come from [`build.py`](build.py), written to [`out/results.md`](out/results.md) and [`bom.csv`](bom.csv).

## 1. Why sputtering is enough once alumina is made beforehand

DEC-203 chose e-beam because one gun makes both films in one pump-down. With alumina made beforehand, that reason goes.

- **It grows forests.** Noda et al. 2007 ([arXiv:0704.0915](https://arxiv.org/pdf/0704.0915)) grew forests about 2.5 mm
  thick from sputtered iron. Li et al. 2016 ([doi:10.1021/acs.jpcc.6b02878](https://doi.org/10.1021/acs.jpcc.6b02878))
  held height variation to about 4 % on sputtered iron and alumina. No study was found that compares sputtered and
  e-beam iron on the same alumina.
- **It is simpler.** No 10 kV supply, X-ray shielding or coupon flip. The gun points down at a coupon that stays face
  up in its growth carrier. The DC supply (up to 500 V) still needs a shock interlock.
- **What it costs in return.** Iron shunts the gun's magnetic field, so the target must be thin (up to 2.54 mm for
  the gun chosen here, section 2),
  and the rate drifts as it wears. Argon scatters the iron, so shadow-mask edges are softer than with e-beam.
- **Thermal evaporation** of iron, which BYU has used, is the other simple choice and gives sharper mask edges. Its
  basket has to be refilled and the coupon has to face down, so it suits unattended work less.

## 2. The module

It reuses the e-beam module's process cross, load lock, tray, transfer arm, gate valve, pumps and crystal monitor.

| Changed | From | To |
|---|---|---|
| Source | 4-pocket e-beam gun in a second 10 in. cross below | 3 in. magnetron above the top port, 200 mm above the coupon; second cross removed |
| Power | 10 kV, 6 kW, three-phase | 1 kW DC supply, run at about 20 to 200 W |
| Gas | none | argon at about 2 mTorr, up to about 41 sccm with the turbo at full speed |
| Coupon | face down in a deposition carrier, then flipped | face up in the growth carrier under a border mask |
| Films | Al2O3 and Fe | Fe only |

**One coupon's path:** the robot loads carriers into the load lock, which pumps down and opens to a process chamber that
stays under vacuum. Argon is set, the target is cleaned behind a closed shutter, and the tray brings the coupon under
the 24 mm opening. The crystal monitor sets the dose. The ellipsometer reads the plain twin beside each sample
(section 4).

**The gun (Rob's choice: a 3 in. Kurt J. Lesker gun).** The model is the TORUS Mag Keeper 3 with high-strength magnets
([maker's page](https://www.lesker.com/newweb/deposition_sources/torus_sputtercathodes_circularmagkeeper.cfm), read 2026-12-31), part TMK3HABNNN, list price $3,620.

| Check | 3 in. (TMK3) | 2 in. (TMK2) |
|---|---|---|
| Thickest iron target | 0.100 in.; the maker sells 0.090 in. for this gun, $135 | 0.060 in. (maker's note on 2 in. guns) |
| Runs on one target at 4 nm (estimate, 20 % of it used) | about 1,800 | about 530 |
| Evenness over sample and twin at 200 mm, centered | 0.43 % | 0.44 % |
| Fit | 3.53 in. body goes through a 4 in. tube, so a 6 in. CF port | smaller |
| Price with magnets for iron | $3,620 | $3,345 |

- **It fits, 200 mm above the coupon, with one change.** The top port grows from 4.5 to 6 in. CF. The gun sits in a 6 in. CF nipple above the
  cross, with its target just inside the reducer, so the tray, the ellipsometer beam (69 mm above the coupon where it leaves the cross) and the
  windows stay clear. The gap between gun and nipple is only about 4 mm. The 14 in. stem slides, so the distance can be set from 150 to 250 mm;
  the 10 in. stem would be too short for 150 mm.
- **The shutter is a small disk low down.** 40 mm above the coupon a 50 mm disk hides the whole target from the opening. The maker's own dome shutter
  widens the gun to 4.4 in. on the drawing of the tilting version, too wide for the 4 in. tube.
- **The 500 W supply first drafted is not enough.** It stops at 500 V. The maker ran iron on this gun at 520 V (0.080 in. target, 0.7 mTorr) and
  593 V (0.100 in., 2.7 mTorr). The PD500X2 gives 1,000 V for $320 more.
- **Rate:** about 0.06 A/s at 20 W and 0.28 A/s at 100 W, scaled from the maker's chart for this gun and its table of rates. A 0.3 nm film takes about
  50 s at 20 W, the lowest power the supply is stated to hold. Whether iron holds a steady plasma that low on a 3 in. target is a question for the maker.
  A 2 nm film takes about 70 s at 100 W.
- **Target changes are rare.** One target lasts about 45 days at 40 runs a day around the clock, or over a year at 4 a day. At 8 nm it lasts half as
  many runs. A change means venting the process chamber, which is not in the simulated runs a day. The parts list has two targets.
- **Height and floor space (hand calculation from the drawings; hoses and the stem coupler are allowances).** With the cross axis 1.00 m above the floor, the top of the gun
  is at 1.83 m at its highest setting, or 2.0 m with 150 mm for hoses. For a target change the gun lifts out to 2.1 m, or to 1.8 m if the
  nipple comes off with it. An 8 ft (2.44 m) ceiling therefore leaves about 0.35 m at worst. The turbo pump hangs below the cross and ends about 0.58 m above the
  floor.
- **One carrier at a time keeps it short.** The e-beam module's tray holds eight carriers, and that sets its length. This module needs one, because one at a
  time keeps up with the tube (section 3):

| Part, along the tray | Tray of 8 | Tray of 1 (proposed) |
|---|---|---|
| Room past the cross for the rest of the tray, and its end flange | 0.23 m | 0.02 m |
| Cross | 0.38 m | 0.38 m |
| Gate valve and adapters | 0.15 m | 0.15 m |
| Load lock | 0.46 m | 0.15 m |
| Transfer arm outside the vacuum (a 9 cm tube, about 1 m above the floor) | 1.13 m | 0.67 m |
| **Total** | **2.35 m** | **1.4 m** |

  The arm's stroke drops from 914 to 457 mm; 417 mm is needed. Its length is scaled from another maker's drawing. The module is about 1.0 m wide only at the cross, where the
  ellipsometer heads stick out (their size is assumed). The load lock is 0.14 m wide. Service needs about 0.75 m on one long side, which can be an aisle shared with other equipment.
  What is lost is a stock of seven coated coupons for unattended hours without the module, and the smaller parts are not drawn yet.
- **Cooling:** the gun needs water. The page gives no minimum flow, so the vendor draft asks.

**Rate control:** deposition is slow enough to stop on a measurement. The crystal monitor watches the rate, the
ellipsometer reads the iron on the plain twin or a blanket coupon as it grows (section 5), and the shutter closes at the target. A shutter that
closes 1 s late adds 0.011 nm at 40 W (1 nm film), 0.028 nm at 100 W (4 nm) and 0.057 nm at 200 W (8 nm), each about 1 % or
less of the film. Slow drift from target wear is therefore corrected on every coupon and does not build up. Once the
iron's optical constants are calibrated, the calibration, not the rate, limits the accuracy.

**Evenness over the sample and its twin:** calculated, not measured ([`uniformity.py`](uniformity.py), [`out/uniformity.md`](out/uniformity.md)).

| Distance, 3 in. gun | Spread over both pieces, centered | 5 mm off | Twin against sample, 1 mm off | 5 mm off |
|---|---|---|---|---|
| 150 mm | 0.73 % | 1.50 % | 0.13 % | 0.65 % |
| **200 mm (proposed)** | 0.43 % | 0.88 % | 0.08 % | 0.38 % |
| 250 mm | 0.28 % | 0.57 % | 0.05 % | 0.25 % |

- **Distance and centering matter; gun size hardly does.** At 200 mm, a 1.3 in. gun gives 0.45 % and a 3 in. gun 0.43 %. The larger gun earns its
  place through target life and power. Moving from 150 to 200 mm costs 44 % of the rate, which the larger gun makes up with more power.
- **Very close also works on paper** (Rob's point), but it is a narrow sweet spot. About 28 mm from the target, the ring of erosion fills in the middle and the
  spread drops to 0.3 %. In between is worst: 3.2 % at 50 mm. The sweet spot moves with the ring: if it sits at 25 mm instead of 18 to 26 mm, the spread
  at 28 mm is 3.4 %. Far away, the same change does nothing (0.42 to 0.43 % at 200 mm).
- **Close brings other problems here.** The rate is 20 times higher, so 0.3 nm takes under 3 s even at 20 W. The sample sits in or near the plasma, and there is no
  room for the shutter. So the draft stays far. The stem can slide to 250 mm (0.28 %) if the measured map calls for it, at 36 % less rate.
- **Centered, the twin and the sample get the same average.** An offset that repeats can be measured once and corrected. Only its change from run to
  run is lost, and that depends on how well the tray repeats.
- **A worn target** (modeled as a more forward-directed source) raises the spread from 0.43 to 0.53 %. A groove that emits 10 % more on one side
  shifts the twin against the sample by 0.09 %.
- **The mask matters more than any of these, at the edges.** If half the iron arrives from all directions after hitting argon, a 0.25 mm mask takes 2.6 % of
  the iron 0.5 mm from its edge, and a 0.1 mm mask 0.5 %. So the mask is 0.1 mm sheet, and the outer 0.5 mm of each piece should not be used for data.
  Running near 1 mTorr reduces the scattering.

The ellipsometer reads one spot, so it cannot see any of this. Commissioning should map a pair of plain twins, at 1 and 8 nm, with a new target and
again with a worn one.

**No CAD yet.** The gun's fit in the top port, its clearance to the tray and the shutter's swing are not checked.

## 3. Time per coupon and pace

| 1 nm Fe at 40 W | Fast load lock (3 min to process vacuum) | Slow load lock (12 min) |
|---|---|---|
| Iron on one coupon | 1.5 min | 1.5 min |
| Batch of 1 | 18 min | 27 min |
| Batch of 2 | 22 min (11 per coupon) | 31 min (16 per coupon) |

A coupon here is one carrier: a sample and its twin, or one blanket square.

For 4 nm at 100 W, or 8 nm at 200 W, the iron takes 2.4 min a coupon and the batch of one takes 19 min (fast) or 28 min (slow).
These times include 20 s a carrier for ellipsometry.

The 12 min is the e-beam module's assumption. A load lock should beat it, because the main chamber never sees air and
sputtering runs in millitorr of argon. The 3 min is an assumption too; the first build measures it. Water left on the
carriers is the thing that could slow it.

Against the hot-wall tube (one robot, simulated):

- **One coupon at a time keeps up** at both ends of the tube's 34 to 57 min cycle, dry loading included, even with the slow load
  lock (40.2 runs a day, against 40.3 from a ready stock). Reading the twin instead of a separate witness made the difference.
- **Time in air** stays under 30 min one at a time and under 90 min in pairs (REQ-204 allows 120).

**What it means for the AI loop:** each film has to be chosen about 20 to 30 min before its growth starts, so with the fastest
tube cycle the choice is made before the previous forest has been tested. A few ready coupons at different thicknesses,
or an iron wedge, would cover that gap.

## 4. Patterned coupons: the main case

The main use is patterned forests, partly infiltrated with carbon or other materials, for optics (collimators, ultra-black) and
chromatography. They need the same geometry and pore structure every time. Numbers: [`patterned.py`](patterned.py),
[`out/patterned.md`](out/patterned.md).

**Feature sizes the group has published:**

| Use | Pattern | Height | Iron |
|---|---|---|---|
| Collimators ([Westover et al. 2022](https://doi.org/10.1364/OE.458656); [Kemper 2025](https://physics.byu.edu/docs/thesis/1845)) | openings of 25 to 200 um; 4 um walls on Kemper's mask | 100 to 880 um | 4 nm |
| Chromatography plates ([Jensen et al. 2012](https://doi.org/10.1016/j.chroma.2012.07.086); [Kanyal et al. 2013](https://doi.org/10.1116/1.4795859)) | walls of 3 to 4 um, channels of about 5 to 6 um | about 50 um | best at 4 to 6 nm |
| Straightest walls ([Moulton et al. 2012](https://doi.org/10.1088/0960-1317/22/5/055004)) | | | 7 to 8 nm |
| Ultra-black ([Laughlin 2022](https://scholarsarchive.byu.edu/etd/9579)) | unpatterned | 0.6 to 0.9 mm | 1 nm |

(Kanyal, Moulton and Laughlin as summarized in the project's review of the group's papers; not reread here. These papers used evaporated iron, so
the best thickness on sputtered iron may differ. The group's current recipes are the better starting point.)

- **Walls of 3 to 4 um need lithography.** A shadow mask cannot make them: the source's size alone blurs an edge by about 13 um
  at a 0.1 mm gap. So the pattern is made in the cleanroom, before the coupon enters the instrument.
- **Stack:** 100 mm silicon with only its native oxide, then 50 nm of sputtered Al2O3, patterned by photolithography and cut into
  15 mm coupons, 21 a wafer. No thick silica layer: the ellipsometry does not need it (section 5). The resist is gone before
  any iron arrives.
- **The biggest open question is what grows in the openings.** The group patterns the iron and lifts off the rest, so its openings
  hold no iron. Here iron covers everything, and only the alumina is patterned. Growth is minimal without alumina (Rob's
  experience), but Turner's 2008 [BYU thesis](https://physics.byu.edu/docs/thesis/100) saw a sparse mat on oxide with 2 nm
  of iron, and even a sparse mat could block or scatter light in a 25 um opening or slow flow in a 5 um channel. Published
  contrast with sputtered iron stops at 3 nm (Noda et al. 2007). [POC-204](../poc/POC-204-patterned-alumina-contrast/README.md)
  is therefore a gate before this module's design is fixed. It is optional before the proposal deadline
  ([list](../../../proposal/optional-experiments.md)), so nothing here assumes its result.
- **Fallback if the openings are not clean:** bring coupons in with a resist pattern on blanket alumina, sputter over it, read the
  iron on the plain twin before air, and lift off the resist afterwards, outside the instrument. The iron's thickness is still known
  from before air. It adds a wet step by hand for every coupon, the iron then meets solvent and air, and resist outgassing must be checked.

**Iron uniformity.** Height depends most on thin iron: 3 nm grew about 50 % faster than 2 nm, while 7 and 10 nm differed by less
than 10 % (Moulton et al. 2012). So 0.1 nm of iron moves height by about 4 % at 2 to 3 nm and 0.3 % at 7 to 10 nm. The calculated
0.4 to 0.9 % variation over a sample and its twin (section 2) would change height by at most about 0.9 % at 2.5 nm and 0.2 % at 8 nm.
That is small next to the run-to-run spread the group reports, so iron uniformity should not limit geometry. It also says
nothing about density or pore structure, which have to be measured on forests.

**Each run makes a pair of twins** (Rob: twins are fine; the layout is agent-proposed). Two 7 x 15 mm pieces of silicon sit side by
side in the carrier's 15.6 mm pocket, split along the gas flow: a **sample** with one pattern, and a **plain twin** of blanket
alumina. Neither has any feature added for measurement. The instrument needs many samples, so they must stay simple: one lithography
run patterns one half of each 15 mm square, 21 squares a wafer, and dicing cuts out the 1 mm between the halves.

**The ellipsometer reads the iron on the plain twin, as it grows, and stops at the target.** The spot is far larger than the
features, so over a pattern it would mix walls and openings. The twin is coated in the same exposure as the sample, so nothing depends
on the gun holding steady between two pieces, and no witness is needed. That takes one carrier out of every batch.

| Carrier off the gun's axis, across the split | Iron read on the twin, against the sample's average (calculated) |
|---|---|
| 0 mm | 0.03 % high |
| 3 mm | 0.2 % low |
| 5 mm | 0.4 % low |

**What has to change for the twins to work:**

- **Turn the carrier 90 degrees in the sputter tray.** The beam crosses the tray, because the tray's rails and gate valve take the other
  two arms of the cross. As drawn, the carrier's long side, which is the gas-flow direction in the tube, runs along the tray. The
  11 mm spot would then lie across the twin's 6 mm opening and miss most of it. Turned, the spot lies along the twin, with 1 mm to
  spare on each side. The tray is a made part and not yet drawn for this module. It holds one
  carrier (section 2). The robot's reach and grip at the load lock with the carrier turned have not been checked.
- **Aim the beam 4 mm off the gun's axis,** along the tray, by placing the two ports there. A blanket 15 mm coupon can be read at the
  same place, so the aim never moves.
- **Use a thin border mask.** At 70 degrees, a mask hides 2.7 times its own thickness at each end of the spot. On a 13 mm opening the
  mask can be 0.27 mm thick at most, with 0.2 mm of placement error. The draft uses 0.1 mm sheet, which also evens out the iron at the edges (section 2), on a stiffer ring set back from
  the beam. The aperture plate below the gun needs a slot for the beam.
- **Cover the gap.** The mask has two 6 x 13 mm openings with a 2 mm strip between them. The strip keeps iron off the carrier and
  0.5 mm of each piece's inner edge.
- **Hold the pieces apart.** The pocket leaves 1.6 mm of slack around two 7 mm pieces, more than the beam allows. A 1 mm rib down the
  middle of the pocket holds each piece to about 0.3 mm. The rib is a change to the growth carrier, which other subsystems share.

**If the carrier cannot be turned,** Film Sense's focused beam (0.8 x 2.4 mm at 70 degrees) fits across the twin as drawn, if the
maker can supply it in situ.

**Rules for the twins:**

- **An oiled twin never goes back** into the tube, the sputter chamber or the load lock. The twin is used up in an oil test of pore size.
- **Weigh each piece before the iron goes on.** That keeps the iron from extra time in room air. It still crosses room air once, from
  the module's load lock to the tube, unless the sealed argon carrier is bought (section 6).
- **The iron's mass comes from its thickness:** 4 nm on one opening is about 2.5 ug, too little for a 10 ug balance.
- **Samples on fused silica** get a twin on silicon, because a clear piece also reflects from its back surface. That takes two wafers.
- **Not measured:** whether the twin and the sample grow alike. The plain twin uses more gas than a grid beside it. A 3D flow and diffusion
  model made for this project puts the feed gas above the twin under 1 % scarcer than above a grid with 25 um openings if ethylene feeds growth
  directly, or 10 to 22 % scarcer if only trace products do. Swapping sides in some runs checks for left-right differences in the
  tube, but does not cancel this. Reading the iron on the twin is not affected.

**Small shifts in iron on purpose.** Steps of a few tenths of a nanometer are within reach: two films repeatable to 0.02 nm each (REQ-205)
differ by a random 0.03 nm. If the iron's optical constants are 5 % off, a 0.3 nm step at 4 nm is wrong by roughly 0.04 nm.

**Starting coupons (agent-proposed), one pattern each:**

| Coupon | Use |
|---|---|
| Blanket | ultra-black, and the reference for the others |
| Grid with 25 um openings and 4 um walls | collimators |
| 4 um walls with 5 um channels | chromatography |

Other opening sizes and pillars can follow once these work. The AI chooses the coupon from stock, and the iron thickness and
growth recipe for each run.

**Infiltration is not in the run times above.** The group infiltrates in the same tube at 900 C for about 10 min after growing at
750 C (Westover et al. 2022). The 34 to 57 min cycle covers growth alone.

**Growth on sputtered iron.** Tall forests grow on it: 2.5 mm (Noda et al. 2007), and over 400 um in 10 min
(Chen et al. 2016, [doi:10.1039/c5nr05537g](https://doi.org/10.1039/c5nr05537g)), which found that particle size and spacing matter, not how
the iron was made. The group that would use this instrument now grows mostly on sputtered iron, with good results (Rob, 2026-12-31). Pei et al. 2011 ([doi:10.1166/nnl.2011.1195](https://doi.org/10.1166/nnl.2011.1195)) reported slower growth on sputtered
iron, but in 1 s growths about 2 um tall, where the start of growth dominates. Sputtering is the choice (Rob, 2026-12-30), and no
comparison with evaporated iron is planned.

A new gun and a new tube still need a check that known recipes give the expected forests. If growth took 10 min longer, the tube would drop
from about 42 to 32 runs a day at the fast end, or 25 to 22 at the slow end, and the sputter module would keep up.

## 5. Ellipsometry of the iron before air (core)

**Why.** Allen, Linford, Allred, Vanfleet and Davis, "Metrology of ultrathin iron catalyst films by spectroscopic
ellipsometry", *J. Vac. Sci. Technol. A* 44, 043406 (2026), [doi:10.1116/6.0005371](https://doi.org/10.1116/6.0005371)
(read in full). It measured thermally evaporated films of 1 to 14 nm after at least 2 years in air. The design was checked
against it:

| What the paper found or did | What it means for the module |
|---|---|
| The 1 nm film was fully oxidized and thicker ones were mixtures (p. 6, p. 9). The iron equivalent of one film is 4.0 nm, or anywhere from 3.7 to 4.9 nm, depending on which oxide is assumed (p. 10) | read the metal in vacuum, so no oxide has to be assumed |
| 1 nm of error in the alumina shifts the iron by about 0.2 nm; same-location readings on every layer matter (p. 7, p. 10) | read the alumina, then the iron, with the coupon not moved in between |
| Alumina with a 50 nm target came out 52 to 59 nm (p. 6) | measure every coupon's alumina; do not rely on the wafer's nominal value |
| 350 nm of silica under the alumina improves contrast (p. 2 to 4) | left out: without it the simulated random error is 1.3 to 3.6 times larger, but still small once the iron's constants are known |
| Full spectra, at two angles for the lower layers and seven (55 to 85 degrees) for the full stack (p. 3 to 4) | one angle and 8 wavelengths here. Metal needs no oxide in the model, and the film is read many times as it grows. See below |
| Repeat readings of iron at one spot agree within about 0.015 nm (p. 8) | sets the target for REQ-205 |
| Iron of 7 to 8 nm gives the best edges and straightness in patterned growth (p. 1) | the iron range goes up to 10 nm; 8 nm takes 2.4 min at 200 W |

**Base case: one angle and a few wavelengths, with a Film Sense head** (simulated, [`insitu_se.py`](insitu_se.py),
[`out/insitu_se.md`](out/insitu_se.md)). Film Sense makes two current models: the FS-4 (450, 525, 595 and 660 nm) and the
FS-8 (370, 450, 525, 595, 660, 735, 850 and 950 nm). Its [in situ page](https://film-sense.com/film-sense-in-situ-monitoring-system/)
lists adapters for 2.75 in. CF ports (windows not included), heads under 1 kg, tilt stages, an auto-align option and a
software interface. It shows one on a sputter chamber. Random error at 70 degrees, no silica layer:

| Head | 1 nm of iron, constants known | 1 nm, constants fitted from one growing film | 4 nm, fitted | 8 nm, fitted |
|---|---|---|---|---|
| FS-4 | 0.0025 nm | 0.16 nm | 0.058 nm | 0.037 nm |
| **FS-8 (proposed)** | 0.0010 nm | 0.10 nm | 0.048 nm | 0.029 nm |
| Full spectrum, 400 to 1000 nm | 0.0006 nm | 0.046 nm | 0.018 nm | 0.011 nm |

- **One angle works.** With known constants, every head is far below the 0.1 nm that REQ-205 asks for.
- **Iron range: 0.3 to 10 nm.** Rob expects about 2 nm as the usual film, ranging from less than 1 nm to over 4 nm (2026-12-31). At 0.3, 0.5 and 2 nm the FS-8's
  random error is about 0.001 nm with known constants, and 0.07 to 0.10 nm before calibration. So the thinnest films are read well only after calibration. REQ-205
  allows 0.1 nm of error, which is a third of a 0.3 nm film, and its 0.02 nm repeatability is 7 % of one. Iron below about 1 nm may be islands instead of a
  continuous film, and bulk constants then do not describe it, so the calibration needs films there too.
- **Best wavelengths:** the short ones. At 370 nm, 1 nm of iron turns Delta by about 15 degrees per nm, against 3 at 450 nm.
  The best pair is 370 and 450 nm, and adding 525 and 595 nm gives most of what all eight do.
- **Best angle:** 60 to 65 degrees, but broad. 70 degrees raises the error at 1 nm by about 10 % and fits the 10 in. cross.
- **FS-8 or FS-4:** the FS-8, because only it has 370 nm. The simpler FS-4 would do once the iron's constants are
  calibrated; before that it misses 0.1 nm at 1 nm of iron. Neither has a public price. The FS-8 is already in the budget
  (MTR1, $25,000 to $60,000, an estimate), so no extra full-spectrum head is needed.
- **Calibration sets the accuracy.** If the assumed constants (n and k) are 5 % off, the iron reads wrong by 0.11 nm at
  1 nm, 0.53 nm at 4 nm and 1.1 nm at 8 nm. The paper's constants are for evaporated, oxidized films, so about six
  thicknesses of sputtered metal, from 0.3 to 8 nm, should be measured in the chamber and by an independent method such as RBS.
- **Read the alumina first, at the same spot.** With the FS-8, 1 nm of alumina error shifts the iron by 0.01 nm at 1 nm
  and about 0.25 nm at 4 to 8 nm.
- **Assumptions:** bulk constants that do not change with thickness, and assumed noise. For the paper's own case (oxidized
  film, 350 nm of silica) the model gives 0.19 nm per nm of alumina at 1 nm of iron, where the paper found about 0.2, but
  0.40 at 4 nm. Treat the numbers as a scale; a demonstration on a real coupon would check them.

**How it fits.** The gun looks down, so windows are out of its direct line. A beam 70 degrees from normal leaves the 10 in.
cross 69 mm above the coupon, inside the end flange. It needs two custom flanges with tilted ports, the turbo moved to the
bottom, and the aperture plate slotted or within 4.4 mm of the coupon. At 65 degrees the port does not fit this cross.
Film Sense's standard beam covers 4 by 9 mm at 65 degrees, so about 4 by 11 mm at 70, which is tight in the 13 mm window.
Its focused beam (0.8 by 1.9 mm) would solve that if it works at this chamber's distance. The quote request asks.

**How it is used.** Read the alumina, read the iron as it grows, stop at the target. That also corrects for target wear.
For patterned samples the plain twin is read instead (section 4).

**One head or two.** The base plan puts the only head in this chamber and gives up the at-line map of finished coupons. A
second, at-line head would cost about $25,000 to $60,000 more.

## 6. Loading the tube under argon

Two aims: keep room moisture out of the growth tube (the main one), and keep the iron from oxidizing. Estimates:
[`argon_transfer.py`](argon_transfer.py), [`out/argon_transfer.md`](out/argon_transfer.md). Nothing is measured, and no CAD
has been drawn.

**Why moisture matters.** Over 280 samples, room humidity was one of the main causes of run-to-run variation (Oliver et al.
2013, [doi:10.1021/nn400507y](https://doi.org/10.1021/nn400507y)). Li et al. 2016 cut the spread in forest height from 20 %
to 4 to 6 % by keeping moisture transients away from the sample.

**What each load brought in before.** The robot door opens to room air (about 10,000 ppm of water) on every run. The plan then
pumps the load lock once to 10 Torr and refills it with argon. That leaves about 140 ppm of water and 0.3 % oxygen in the
gas, and the damp walls could add 20 to 200 ppm. The recipe doses 0 to 300 ppm on purpose. The lock sits downstream of the
sample, so the tube's gas flow should carry most of this to the exhaust; how much reaches the sample is not known.

**A moisture sensor is already in the design:** a Vaisala DMT153 on the exhaust cross (G44, $2,767 to $3,500). REQ-305 holds
each growth until the baseline after loading is below 10 ppm. It reads after the sample, and its accuracy is 2 to 3 C of
frost point, so 100 ppm reads as about 79 to 126.

**In the base design: dry loading,** $2,950 to $8,200 in parts and 2 to 4 min a run
([`dry-loading-bom.csv`](dry-loading-bom.csv)): a second purge cycle to 1 Torr, a trap on the argon, and a purged cover over
the robot door. The run times and paces in section 3 include it. It keeps most room water out but does not keep the iron
metallic. The options add to it:

| Option, on top of dry loading | Added parts | Added a run | Runs a day, fast tube (base 40) | Keeps room water out | Keeps iron metallic |
|---|---|---|---|---|---|
| **Sealed argon carrier** | $6,700 to $13,200 | about 1 min | 39 | the coupon stays dry too | mostly, if the argon is purified |
| Vacuum link | $42,480 to $62,980 | 10 to 20 min | 26 to 31 | **not by itself:** finished forests still leave through the robot door every run | yes |

- **Start with the purge.** Two cycles to 1 Torr leave about 0.02 ppm of water and 0.4 ppm of oxygen from room air in the lock's
  gas. The argon itself then sets the level: ultra-high-purity grade allows 1 ppm of each
  ([Airgas](https://www.airgas.com/p/AR%20UHP300)), and the trap lowers that. Water on the walls remains, and the cover is
  there to limit it. The hygrometer shows how long the baseline takes to recover with and without the cover.
- **Iron under argon.** The lidded carrier opens only inside the load locks. In still argon, oxygen has to diffuse to the
  film: at 1 ppm it takes at least about 20 min to oxidize 1 nm through, at 10 ppm about 2 min, and in an open purged cover
  (hundreds of ppm) seconds. A closed 40 cm3 carrier holds oxygen for at most 9 % of a 1 nm film per ppm. Water adds to this.
  Hydrogen reduces the oxide before growth in any case.
- **Safety.** The flushed cover must not collect hydrogen, so it is vented at the top, and the load lock keeps its inert purge
  before the door opens (REQ-905). The cover uses roughly 8 m3 of gas a day at full pace, close to one large cylinder, so
  nitrogen is the cheaper choice there, with argon in the lock. In a closed 126 m3 room that is enough to approach the
  19.5 % oxygen limit in a day, so the room oxygen monitor (SF16, already planned) should shut it off. The lock needs a
  relief valve for the refill.
- **Budget.** With dry loading, the request is $955,706 to $1,422,554, so its high end is $22,554 over $1.4M. The sealed carrier
  would make that $35,754 and the vacuum link $85,534. These totals leave out the in-situ balance (C20), which fits only the
  cold-wall cell; earlier versions counted it and read $45,000 too high.
- **To keep the vacuum link possible,** leave the port that faces the tube free ([`options.py`](options.py)).

## 7. Compared with depositing iron from solution (ultrasonic spray)

An ultrasonic nozzle sprays an iron salt solution, which is dried and heated. No source was found that measured the
uniformity of ultrasonic-sprayed iron for forests, so this compares the methods, not a specific tool.

| | Sputtering (this module) | Ultrasonic spray |
|---|---|---|
| Grows forests | yes (section 1) | likely: yes from spray-gun iron chloride on alumina (Gohier et al. 2012, [doi:10.1016/j.apsusc.2012.02.115](https://doi.org/10.1016/j.apsusc.2012.02.115), abstract only) and from iron and aluminum nitrates (Roussey et al. 2019, [open copy](https://hal.archives-ouvertes.fr/hal-02133685/file/S0921510719301229.pdf)) |
| Metallic iron measured before air (REQ-205) | yes | **no.** The deposit is a salt, then an oxide or hydroxide. Roussey et al. saw no metallic iron after drying (XPS). Metal would appear only on reduction in hot hydrogen, when a film also breaks into particles |
| Amount of iron | read on each blanket coupon or plain twin and stopped at the target | set by concentration, flow and passes; needs a separate check such as XRF or RBS |
| Uniformity | about 1 % calculated | depends on wetting and drying; to be measured |
| Mixed catalysts (Fe with Ni, Co and others) | one target per composition, or a second gun | **its main advantage:** composition can change from coupon to coupon |
| Equipment | vacuum module | no vacuum, but solvent vapor, a drying and heating step, and cleaning between solutions |
| Patterned alumina | works | wetting may differ on and off the pattern |

**Proposal:** keep sputtering for the base module, because spray cannot meet REQ-205. Spray suits a later study of mixed
catalysts. Coupons sprayed outside the instrument could go straight into the tube, with no change to this module. A first
test would be sprayed and sputtered iron of equal amount per area, grown side by side.

## 8. Open points

1. Is fixed alumina right for the first build? REQ-201 now asks for both films per coupon, and would change to iron only.
2. How small can the load lock and transfer arm be? The one-carrier version needs a drawing and a quote for a 457 mm arm.
3. Pump-down time, rate at 20 to 100 W, target drift and the match between a twin and its sample need the real gun.
4. Nineteen of the 55 prices are estimates. The gun, supply, cable and targets are list prices; a request for a formal quote is
   drafted in [`outreach/vendors/kurt-j-lesker-sputter-2026-12-31.md`](../../../outreach/vendors/kurt-j-lesker-sputter-2026-12-31.md).
5. Whether openings of 5 to 200 um stay clear: POC-204.
6. Film Sense's price, in situ angle, beam size and working distance: a request is drafted in
   [`outreach/vendors/film-sense-insitu-2026-12-30.md`](../../../outreach/vendors/film-sense-insitu-2026-12-30.md).
7. The turned carrier: robot reach and grip at the load lock, the tray, and the rib in the growth carrier's pocket.
