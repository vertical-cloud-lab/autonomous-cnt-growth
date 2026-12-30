# Small sputter gun for iron, on pre-patterned alumina coupons (draft)

2026-12-30. Agent-proposed, for Rob to review and change. It is an alternative to the e-beam source of DEC-203; the
e-beam design, its CAD and the instrument BOM are unchanged. Nothing here has been built, measured or quoted.

**In short**

- **Concept:** alumina goes on in the BYU cleanroom, blanket or patterned, because its thickness does not need to vary.
  The instrument's own module then sputters only iron, with the thickness chosen for each coupon by the control software.
- **Speed:** it keeps pace with the hot-wall tube. A coupon needs about 2 to 3 min of iron. With a fast load lock, a
  batch of one coupon and one witness takes 22 to 24 min door to door, against 32 to 53 min for a growth run. In a
  simulation with one robot, the tube makes 42.6 runs a day, against 42.8 with a ready stock of cleanroom coupons.
- **Cost:** parts of **$98,836 to $131,986**, which is $37,888 to $49,388 less than the e-beam module. With the
  hot-wall tube, the request's high end is still $52,910 over $1.4M (placeholder personnel rates).
- **Patterned and unpatterned growth, with the same module:** blanket and patterned alumina coupons run the same way. For
  patterned ones, pattern the alumina, not the iron: iron thickness stays free for every coupon and the iron never sees
  resist.

- **Two add-ons** (section 5): ellipsometry of the iron before it sees air is practical, cheap if the planned at-line head
  moves into the chamber, and costs almost no time. An air-free path to the tube is possible but costs $42,480 to $62,980
  and 10 to 20 min a run, so it is best kept for exposure studies.

All base numbers come from [`build.py`](build.py), written to [`out/results.md`](out/results.md) and [`bom.csv`](bom.csv).

## 1. Why sputtering is enough once alumina is made beforehand

DEC-203 chose e-beam because one gun makes both films in one pump-down. With alumina made beforehand, that reason goes.

- **It grows forests.** Noda et al. 2007 ([arXiv:0704.0915](https://arxiv.org/pdf/0704.0915)) grew forests about 2.5 mm
  thick from sputtered iron. Li et al. 2016 ([doi:10.1021/acs.jpcc.6b02878](https://doi.org/10.1021/acs.jpcc.6b02878))
  held height variation to about 4 % on sputtered iron and alumina. No study was found that compares sputtered and
  e-beam iron on the same alumina.
- **It is simpler.** No 10 kV supply, X-ray shielding or coupon flip. The gun points down at a coupon that stays face
  up in its growth carrier. The DC supply (up to 500 V) still needs a shock interlock.
- **What it costs in return.** Iron shunts the gun's magnetic field, so the target must be thin (1.00 to 2.54 mm for
  the 1.3 in. MeiVac MAK, from [its manual](https://meivac.ferrotec.com/wp-content/uploads/sites/10/MAK-MANUAL-09-11-08-WebSite.pdf)),
  and the rate drifts as it wears. Argon scatters the iron, so shadow-mask edges are softer than with e-beam.
- **Thermal evaporation** of iron, which BYU uses now, is the other simple choice and gives sharper mask edges. Its
  basket has to be refilled and the coupon has to face down, so it suits unattended work less.

## 2. The module

It reuses the e-beam module's process cross, load lock, tray, transfer arm, gate valve, pumps and crystal monitor.

| Changed | From | To |
|---|---|---|
| Source | 4-pocket e-beam gun in a second 10 in. cross below | 1.3 in. magnetron through the top port, 150 mm above the coupon; second cross removed |
| Power | 10 kV, 6 kW, three-phase | 500 W DC supply, run at about 20 to 50 W |
| Gas | none | argon at about 2 mTorr, up to about 41 sccm with the turbo at full speed |
| Coupon | face down in a deposition carrier, then flipped | face up in the growth carrier under a border mask |
| Films | Al2O3 and Fe | Fe only |

**One coupon's path:** the robot loads carriers into the load lock, which pumps down and opens to a process chamber that
stays under vacuum. Argon is set, the target is cleaned behind a closed shutter, and the tray steps each coupon under
the 24 mm opening. The crystal monitor sets the dose. A bare witness in each batch checks the thickness.

**Geometry (estimates):** 0.75 % fall-off at the corner of the 13 mm window (limit 1 %), ignoring gas scattering. About
0.09 A/s at 20 W, scaled from the MAK manual's copper rate and iron's relative rate. One target lasts roughly 800
exposures of 1 nm if 20 % of it is used.

**No CAD yet.** The gun's fit in the top port, its clearance to the tray and the shutter's swing are not checked.

## 3. Time per coupon and pace

| 1 nm Fe at 20 W | Fast load lock (3 min to process vacuum) | Slow load lock (12 min) |
|---|---|---|
| Iron on one coupon | 1.8 min | 1.8 min |
| Batch of 1 coupon and a witness | 22 min | 31 min |
| Batch of 2 and a witness | 26 min (13 per coupon) | 35 min (17.5 per coupon) |
| Batch of 7 and a witness | 46 min (6.6 per coupon) | 55 min (7.9 per coupon) |

For 4 nm at 50 W, the iron takes 2.8 min a coupon and the batch of one takes 24 min (fast) or 33 min (slow).

The 12 min is the e-beam module's assumption. A load lock should beat it, because the main chamber never sees air and
sputtering runs in millitorr of argon. The 3 min is an assumption too; the first build measures it. Water left on the
carriers is the thing that could slow it.

Against the hot-wall tube (one robot, simulated):

- **Fast load lock:** one coupon at a time keeps up at both ends of the tube's 32 to 53 min cycle.
- **Slow load lock:** one at a time costs the fast tube 4 to 5 runs a day (38.5 or 37.5, against 42.8). Batches of 2
  remove the loss.
- **Time in air** stays under 30 min one at a time and under 85 min in pairs (REQ-204 allows 120).

**What it means for the AI loop:** each film has to be chosen about 40 min before its growth starts, so with the fastest
tube cycle the choice is made before the previous forest has been tested. A few ready coupons at different thicknesses,
or an iron wedge, would cover that gap.

## 4. Pre-patterned alumina coupons

- **Stack:** 100 mm silicon with its native oxide, 50 nm sputtered Al2O3 (BYU's recent theses use 50 to 70 nm),
  patterned by photolithography, then cut into 15 mm coupons, 21 a wafer. The resist is gone before any iron arrives.
- **Off the pattern:** growth is minimal without alumina (Rob's experience). Published work agrees: Turner's 2008
  [BYU thesis](https://physics.byu.edu/docs/thesis/100) found an 11 um forest on alumina and a sparse, random mat on
  native and thermal oxide with the same 2 nm of iron. Noda et al. found the same contrast with sputtered iron.
- **Starting pattern set (agent-proposed):**

| Pattern | Question |
|---|---|
| Blanket | reference for every pattern |
| Pillars 1, 0.5, 0.25 and 0.1 mm wide | how strength and buckling depend on size and height |
| Fixed pillar size, spacing varied | whether neighbors compete for gas |
| Fixed spacing, coverage varied | how the total forest area changes growth rate |
| Lines 5 to 100 um wide | how fine features grow and stay straight |

The AI chooses the pattern from stock, and the iron thickness and growth recipe for each run. That makes catalyst,
pattern and growth all adjustable. New patterns need a cleanroom run.

**Patterned iron** stays possible with a shadow mask in the tray for simple shapes of roughly 100 um and up. The source's
size alone blurs an edge by about 13 um at a 0.1 mm gap, and scattering adds more.

## 5. Add-ons: measuring the iron before air, and an air-free path

Costs, geometry and pace: [`options.py`](options.py), [`out/options.md`](out/options.md),
[`options-bom.csv`](options-bom.csv). All estimates.

| | In-situ ellipsometry | Air-free link to the tube, with controlled exposure |
|---|---|---|
| Practical? | yes | yes in principle; not placed in the room or CAD yet |
| Parts | $6,000 to $14,000 if the planned at-line head moves here; $31,000 to $74,000 with a second head | $42,480 to $62,980 |
| Speed | about 0.3 min a coupon | 10 to 20 min a run when used: 27 to 33 runs a day in place of 43, or 19 to 23 in place of 27 |
| Proposal | **include** | **include as a separately priced option, used for exposure studies, not every run** |

**In-situ ellipsometry.**

- **Why before air:** the instrument's optical model finds that fitting oxidized iron with the wrong oxide shifts a 0.5 to
  1 nm film by 0.14 to 0.42 nm ([`metrology/README.md`](../../../metrology/README.md)). Before air, the film is metal with
  one set of constants, and the model's precision is 0.001 to 0.005 nm. Constants of nanometer iron still differ from
  bulk, so a few films need an independent check such as RBS.
- **How it fits:** the gun looks down, so windows are out of its direct line, unlike in the e-beam design. A beam 70
  degrees from normal leaves the 10 in. cross 69 mm above the coupon, inside the end flange. It needs two custom flanges
  with tilted ports, the turbo moved to the bottom, and the aperture plate slotted or within 4.4 mm of the coupon. At 65
  degrees the port does not fit this cross, so the head's allowed angle must be confirmed.
- **How it is used:** read the alumina first, then the iron while it grows, and stop at the target thickness. That also
  corrects the drift of the iron target. The tray can move a coupon under the beam for a line scan.
- **Patterned coupons** need a blanket pad larger than the beam spot, or the blanket witness is read instead.
- **Moving the at-line head** gives up its map of finished coupons, which this design needs less.

**Air exposure as a variable.**

- **Without the link**, exposure can run from about 10 min to days, logged per coupon. That already covers what any
  predeposited iron sees.
- **With the link**, it can start from no air, then add a measured dose of dry air, oxygen or water vapor in the link
  chamber. The coupon can go back under the ellipsometer to watch the iron oxidize.
- **Air-free does not mean oxide-free.** 5 min at 1e-6 Torr is about 300 langmuir. Oida et al. 2011
  ([doi:10.1063/1.3552306](https://doi.org/10.1063/1.3552306)) fully oxidized 0.3 nm of iron with 5,000. Argon at 1 atm
  with 1 ppm of oxygen delivers 760 every second, so the tube's gas has to be purified, and the coupon should heat in
  hydrogen. Without that, the tube oxidizes the iron and the link gains nothing.
- **What is known:** no published study isolates the effect of an air break on forest growth
  ([literature, Q3](../../../research/edison/2026-12-29-rob-call/README.md)), which makes this a real question for the
  instrument.

**Budget:** at the high end, the request with the hot-wall tube is over $1.4M by $52,910 with the module alone, by
$66,910 with ellipsometry (moved head), and by $129,890 with both add-ons.

## 6. Open points

1. Is fixed alumina right for the first build? REQ-201 now asks for both films per coupon, and would change to iron only.
2. Does scattered iron reach the neighboring coupons in the tray? A witness beside the opening would show it.
3. Pump-down time, rate at 20 to 50 W and target drift need the real gun.
4. Seventeen of the 51 prices are estimates. The gun's $3,000 to $10,000 is a guess; a request is
   drafted in [`outreach/vendors/meivac-2026-12-30.md`](../../../outreach/vendors/meivac-2026-12-30.md).
5. The growth difference between patterned and bare areas should be measured across the iron range:
   [POC-204](../poc/POC-204-patterned-alumina-contrast/README.md).
