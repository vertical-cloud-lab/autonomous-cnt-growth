# Rob's cold-wall experience (call of 2026-12-28): what carries over to options A, B and C

Issue 84, run of 2026-12-29. Agent-proposed analysis. DEC-301 stays open for Rob and Sterling, and the hot-wall
tube (option C) stays the proposed baseline (DEC-340). Nothing here is accepted.

**What Rob said, as relayed by Sterling** (a paraphrase, not a quote): his group had a lot of trouble with cold-wall
systems across different low-pressure CVD setups. Material deposited where it shouldn't, even on the wires, which
could cause shorts, and plasma arcing came up. In other facilities he has seen, cold-wall furnaces often sat idle
much more than hot-wall ones.

**In short**

- **Deposits on wires carry over to the cold-wall cell (A, and twice over in B).** Its heater element, the leads,
  the bare copper runs in their ceramic beads and the heater's thermocouple all sit in the growth gas, under or
  inside a 950 C button. Option C has no heater wiring in the gas: its furnaces heat the quartz tube from outside,
  and the coating lands on the tube and its window flats, which an air burn-out clears (DEC-343). Both options
  share the low-voltage sensors on the cold exhaust.
- **Plasma arcing does not carry over to any option.** We grow near 1 atm with no plasma. The only voltage in the
  gas is the cell heater's supply, at most 20 V, and no gas breaks down below 137 V at any pressure (section 2).
  What does carry over to A and B is an arc where a carbon-coated lead opens under current: carbon holds an arc at
  20 V. Capping the heater supply at 12 V (the button takes 8 to 10 V at the supply's full 10 A) would keep such an
  arc from holding.
- **No published study compares hot-wall and cold-wall uptime** (section 3). The closest numbers lean Rob's way
  but mix in other differences: in a 1989 survey of 20 fabs, cold-wall epitaxy reactors were available 67 % of the
  time against 87 % for hot-wall diffusion furnaces. So Rob's observation stays as experience. The operations
  model shows what it would cost: one unplanned cleaning of the cell's wiring every 125 hot hours (about every two
  weeks) costs 8.9 % of the tested forests (5,160 a year against 5,661) and adds 1.5 to 4.1 USD per forest; one a
  week costs 16.8 %.
- **Records:** Rob's experience is now evidence on DEC-301 and DEC-340; RISK-354 (carbon on the cell's wiring) and
  RISK-355 (more downtime than modeled) are new. The questions he has answered are cut from
  [`outreach/rob-cold-wall-reply.md`](../../../../outreach/rob-cold-wall-reply.md).

## 1. What could be coated, and what a coating would do

Parts in or next to the growth gas, by option. A is today's cell (DEC-301); B adds a second button heater 8 mm
above the coupon; C is the hot-wall tube. Part numbers are the BOM lines in
[`design/growth/bom.csv`](../../bom.csv); the heater's construction is from
[`cad/library/heatwave-labs/102746/part.yaml`](../../../../cad/library/heatwave-labs/102746/part.yaml).

| Part | Where, and how hot | A | B | C | What a carbon coating would do | Rob's problem? |
|---|---|---|---|---|---|---|
| Heater element (HeatWave 102746-01, G11) | a Pt/Rh wire, 228 of its 297 mm bare in grooves 1.5 mm apart on the alumina button; 950 to 1200 C | 1 | 2 | none: the furnace elements are outside the tube, in room air | carbon on the alumina between runs carries part of the current: hot spots, a drifting resistance, a shorter life (RISK-302) | yes: deposits on wires |
| Heater leads and their joins (G11b BeCu connectors, 400 C rated in vacuum; G12n bare copper in G11c alumina beads, 450 C) | under the button, in the gas; temperatures unmeasured (RISK-309, POC-302) | 1 set | 2 sets | none | a film along the beads bridges lead to lead, or lead to the grounded stage: a leak current first, then a short | yes: deposits on wires, shorts |
| Heater thermocouple (G11a: bare Type K wires in an alumina double-bore insulator, inside the heater's stem) | 1.5 in. from the button | 1 | 2 | none in the tube: the coupon temperature comes from the furnace's profile (RISK-353) | carbon in the bore shunts the two legs (the reading moves to a cooler spot) or ties them to the heater (heater voltage on the reading) | yes, as a wrong reading rather than a short |
| In-vacuum connector and feedthrough (G12a PEEK, G12 Accu-Glass 15D-4TC2P-450, both 250 C) | at the water-cooled flange | 1 | 2; the top connector runs at 160 to 181 C (RISK-348) | none | tar or soot across the connector face joins the 20 A power pins to the thermocouple pins | possible; the cool flange makes it less likely |
| Sheathed gas thermocouples (G3, Inconel, grounded) | preheater outlet and stage | 3 | 3 | kept for the gas | the metal sheath carries no current; carbon on it changes only its response | no |
| Windows | A, B: purged viewport on the cold cross (RISK-303, cleaned every 250 runs, MT-15); C: flats fused into the hot tube (RISK-341) | 1 | 1, more tar | 2 flats | the side view loses contrast; nothing electrical | yes: material where it shouldn't be |
| Sensors on the exhaust (G43 convection gauge, GE17 pressure transmitter, GE18 pressure switch, G44 hygrometer) | cold exhaust, a few volts | 4 | 4 | 4 | tar shifts the reading (MT-08, MT-09, RISK-381) | no |

What this means: A has four kinds of wired parts in the gas next to its heater (element, leads, heater thermocouple,
connector), B doubles all four and puts the second set where the gas is hottest, and C has none. C's coating moves
to the quartz: the tube wall, the two window flats (cleared by air burn-outs at 4.6 to 36.5 min a run on average,
RISK-352) and tar at the outlet end and exhaust (RISK-380, RISK-381). Clearing them costs cycle time and, now and
then, a spare tube; nobody has to open the tube to clean wiring.

**Controls added for A and B (RISK-354):** POC-302's soak in the growth gas logs the lead, bead and connector
temperatures and the heater's insulation resistance; a start-of-day check of the heater's resistance and its
insulation (lead to lead, lead to ground, thermocouple to heater) before the first run; the heater supply's voltage
limit at 12 V (section 2); a spare lead set on the shelf. HeatWave builds most heaters "shielded from but not
sealed from the chamber atmosphere" and offers sealed, purged versions (its TB-212 note), which is worth asking in
the G11 quote. HeatWave rates the button for 1200 C in oxygen, so an air burn-out of the heater itself may clear its
face and the hottest part of the leads; whether the copper runs and BeCu connectors survive one is a POC-302
question. A heater maker's patent shows the cost of hot terminals in hydrogen: a terminal at 480 C corroded open
after 75 h, while one kept at 150 to 200 C ran 200 h unchanged (Shin-Etsu EP 1 753 014).

## 2. Which of Rob's problems carry over

| Rob's problem | A and B (cold wall, near 1 atm) | C (hot wall, near 1 atm) |
|---|---|---|
| Material deposits where it shouldn't | yes: on the heater, its leads, beads and thermocouple, and on the viewport | yes, but on the quartz tube and window flats, which bake clean |
| Deposits on wires cause shorts | yes (RISK-354) | no: no heater wiring in the gas |
| Plasma arcing | no: no plasma, near 1 atm, at most 20 V in the gas | no: no heater voltage in the gas |
| Cold-wall tools idle more | plausible: every cleaning means venting and opening the cell (RISK-355, section 3) | C's own downtime is the bakes, a spare tube and the transfer arms (RISK-344, RISK-352) |

**Why plasma arcing does not carry over.** A gas breaks down (a glow, plasma or arc through the gas) only above a
minimum voltage that depends on the gas and on pressure times gap (Paschen's law). The minima are 137 V for argon,
156 V for helium, about 280 V for nitrogen, 273 to 290 V for hydrogen and 327 V for air; no data were found for
ethylene ([literature, Q2](../../../../research/edison/2026-12-29-rob-call/README.md)). Low-pressure tools sit near that minimum, where a mains-voltage heater (120 V AC
peaks at 170 V) or a plasma supply can strike a discharge. Near 1 atm a 1 mm gap needs kilovolts. The cell heater's
supply (TDK-Lambda Z20-10-U, G84) cannot exceed 20 V, and its full 10 A takes 8 to 10 V across the button's 0.8 to
1 ohm; the thermocouples carry millivolts; the furnaces' 120 V elements sit in air outside the tube.

**What does carry over: shorts, and an arc at an opened lead.** Carbon conducts at any voltage, so a coated bead or
insulator leaks current and then shorts, whatever the pressure. And once current flows, a low voltage can hold an
arc where a lead or crimp parts: the minimum arc at 1 atm is 13 V and 0.45 A between copper contacts and 20 V and
0.01 A between carbon ones (Martel 2018, citing the Ignition Handbook). A supply in constant-current mode raises its
voltage toward its limit when the circuit opens. Setting the Z20-10's voltage limit at 12 V, above the 8 to 10 V
the button needs and below both minima, would keep such an arc from holding (agent-proposed, added to RISK-354's
controls). The one part of this project that would bring Rob's plasma arcing back is the evaporator's 10 kV e-beam
gun inside the growth chamber, which is why the catalyst study rules that arrangement out
([`design/substrate/catalyst-module/README.md`](../../../substrate/catalyst-module/README.md)).

## 3. Uptime and idle time, and how much it matters

### Published data

No study compares hot-wall and cold-wall CVD tools on uptime, availability or idle time
([literature, Q1](../../../../research/edison/2026-12-29-rob-call/README.md)). What exists are proxies, each mixed
with other differences:

- **A 1989 survey of 20 fabs** (Dataquest): cold-wall epitaxy reactors were available 67 % of the time (mean time
  between failures 64 h), hot-wall diffusion furnaces 87 % (566 h), all CVD tools 78 %. But physical vapor
  deposition tools, which have no hot walls either, were almost as low (69 %), and epitaxy differs in chemistry and
  temperature too.
- **Furnace makers** report 94 % uptime for hot-wall LPCVD furnaces and blame single-wafer tools' shorter time
  between failures on their automation, not their cold walls (Helms et al. 1999); a fab model gave both types about
  the same availability (Claasen et al. 1998).
- **The one cold-wall carbon tool with records**, Stanford's Aixtron Black Magic (graphene), ran over 100 growths
  without a major clean, then logged a heater short to ground with arcing after its top heater warped. Its clean
  means taking the heater stack apart over at least 3 days, once or twice a year. In a cold wall the deposits that
  need cleaning sit on the heater stack.
- **Hot walls have their own cleaning:** forest papers bake the tube in air before every run, and hot-wall LPCVD
  tubes are cleaned every 10 to 20 deposition hours.

So Rob's observation stays as experience, and the sweep below asks what it would cost if it holds here.

### Sensitivity

The operations model ([`operations/`](../../../../operations/README.md): a one-year simulation of
the cell on BYU's staffed calendar, with the proposed 72-pocket hotel running unattended at night) already counts
the cell's planned cleaning (preheat tube every 50 runs, viewport every 250, heater service twice a year) and its
heater and thermocouple failures. [`availability.py`](availability.py) adds one unplanned fault, F20: carbon on the
wiring or a sooted viewport stops a run, and a technician vents, cleans, closes and leak-tests the cell (2 to 6 h of
work after waiting for staffed hours, then 90 min; 50 to 400 USD of parts). Its rate is an assumption, swept from
once every 2,000 hot hours to once every 60. The year has about 3,580 hot hours, so every 125 hot hours is about
every two weeks.

![Forests a year and cost per forest against extra cell downtime](out/availability.png)

| Unplanned cleaning | Events a year | Extra downtime, h (% of the year) | Tested forests a year (P5 to P95) | Lost | Operating cost per forest, USD |
|---|---|---|---|---|---|
| none (as modeled) | 0 | 0 | 5,661 (4,989 to 6,110) | | 13.0 to 24.6 |
| every 500 hot hours | 7.2 | 174 (2.0 %) | 5,516 (4,866 to 5,976) | 2.5 % | 13.4 to 25.6 |
| every 250 hot hours | 13.7 | 313 (3.6 %) | 5,384 (4,754 to 5,848) | 4.9 % | 13.8 to 26.7 |
| every 125 hot hours | 26.2 | 581 (6.6 %) | 5,160 (4,517 to 5,623) | 8.9 % | 14.5 to 28.7 |
| every 60 hot hours | 49.7 | 1,110 (12.6 %) | 4,708 (4,179 to 5,153) | 16.8 % | 16.2 to 33.2 |
| every 125 hot hours, and the heater fails every 2,000 instead of 5,000 | 25.1 | 818 (9.3 %) | 4,934 (3,927 to 5,567) | 12.8 % | 15.1 to 29.8 |

Full table, with the parts cost spread over five years: [`out/availability.md`](out/availability.md). Each extra
hour of downtime costs about 0.86 tested forests, nearly a run's worth, because the hours lost are hours the cell
would have been running: a fault at night stops the unattended runs until someone comes in. Cost per forest rises
a little faster than the forest count falls (12 to 17 % at one cleaning every 125 hot hours), because each event
also adds a technician's time and parts.

**Option C is not in this table.** It has no F20. Its cycle is shorter (32 to 53 min against A's 65.3,
[`../cycle-time.md`](../cycle-time.md)), its bakes are already in that cycle, and its own new faults (sled, arms,
gates) are not in the operations model yet ([`../twin-ops-cost.md`](../twin-ops-cost.md)).

## 4. What it means for DEC-301 and DEC-340

Rob's experience points the same way as DEC-340: the parts he saw coated and shorted exist in A and B and not in C.
It does not settle DEC-301, for two reasons. His systems ran at low pressure, and some of their trouble (the
arcing) came from that; and how fast carbon builds up on A's leads near 1 atm is unmeasured. POC-302 (heater soak
in the growth gas) and POC-301 (A against the tube furnace) would measure both. If Rob and Sterling choose C,
RISK-354 and RISK-355 close with A.

## Files

| File | What it is |
|---|---|
| [`availability.py`](availability.py) | the downtime sweep (operations model plus fault F20; 200 simulated years a case, same seeds in every case, 11 min on the runner) |
| [`figure.py`](figure.py) | the figure above, from `out/availability.json` |
| [`out/availability.md`](out/availability.md), [`out/availability.json`](out/availability.json) | the sweep's table and every number behind it |

Rerun: `python availability.py --n 200 --workers 1`, then `python figure.py` (needs simpy, numpy, pyyaml and
matplotlib).
