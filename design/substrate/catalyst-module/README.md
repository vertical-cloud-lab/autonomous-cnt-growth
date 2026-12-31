# E-beam catalyst deposition as a robot-served module of the closed loop (call of 2026-12-28)

> **Superseded (2026-12-31, DEC-210).** The instrument's catalyst module is now the small sputter gun for Fe on
> cleanroom Al2O3 in [`../sputter-module/`](../sputter-module/README.md), proposed by Rob in PR 114 and agreed by
> Sterling. This e-beam module (DEC-204), its fit, schedule and twin studies stay as a record; their numbers are not
> updated. The twin-lots study ([`twin-lots/`](twin-lots/README.md)) still informs DEC-212. The sputter module's lab
> fit imports [`fit/fit.py`](fit/fit.py) and [`fit/arrangements.py`](fit/arrangements.py), so keep them running.

Issue 84, run of 2026-12-29. Agent-proposed throughout; nothing here is accepted. DEC-202 carries the robot-loaded
evaporator ([`design/substrate/`](../README.md)) as a budget option today, and DEC-304 has people make coupons in
BYU's cleanroom.

**What Rob said, as relayed by Sterling** (a paraphrase, not a quote): he really liked depositing the catalyst by
e-beam in place, so the closed loop can change it along with the growth conditions. **Sterling:** with robotic
transfer, separate modules are totally fine, "maybe better even."

**In short**

- **For the proposal now:** the e-beam evaporator already designed in `design/substrate/`, as its own module that
  the mobile robot serves, carrying coupons through room air to the hot-wall tube (arrangement 1, Sterling's lean):
  **$136,724 to $181,374** in parts. The loop chooses each coupon's Al2O3 and Fe, and each coupon's minutes in air
  are logged.
- **Air is the reference.** BYU's recipe carries the catalyst through air and reduces the oxide in hydrogen during the
  ramp. Today's plan keeps cleanroom coupons in air for days; the module, coating 2 coupons at a time, cuts that to
  under 2 h (92 min at worst in a simulation of the robot serving both modules). No study isolates an air-break
  penalty on forests, and the measured causes of run-to-run spread (water, oxygen, the reactor's history) act the same
  in every arrangement (section 3).
- **What the loop gains, in the twin:** no taller forest than from ten pre-made lots within 140 runs (72 % against
  69 % of the tallest possible, the same within the noise), because the best lot already grows 97 % of it. The case
  for the module is the catalyst questions it opens (SQ-02, SQ-04, SQ-72) and the cleanroom work and air time it
  removes (section 4).
- **Later, if the instrument's own data call for it:** a pumped transfer chamber joining the evaporator to the
  tube's load lock (arrangement 3, $40,680 to $56,380 more). **Not worth it:** a sealed nitrogen carrier
  (arrangement 2), because the trace of oxygen in any nitrogen path still oxidizes the Fe, only more slowly.
  **Ruled out:** an e-beam gun in the growth chamber (arrangement 4). The gun needs high vacuum, the growth runs near
  1 atm of hydrogen and ethylene with water, and carbon on the gun's 10 kV insulators would bring back Rob's arcing.
- **Fit:** the robot reaches the evaporator (one finger clearance is 0.2 mm short, with a known fix in the tray), but
  the room grows. Option C with the evaporator needs about 8.4 × 5.1 m, against the 6.0 × 4.65 m drawn today (C alone
  needs 6.0 × 5.1 m), and the evaporator needs a 208 V three-phase circuit (section 5).
- **Budget:** with option C, the request is **$996,201 to $1,502,298**, **$102,298 over** NSF 27-500's $1.4M line at
  the high end (placeholder personnel rates); without the evaporator it is $79,076 under. If quotes or the room say
  no, the evaporator is the first module to move to a later phase (section 6).

## 1. The four arrangements

| | 1. Separate module, robot through air | 2. Same, sealed carrier and nitrogen | 3. Joined to the tube by vacuum | 4. E-beam in the growth chamber |
|---|---|---|---|---|
| What moves the coupon | the mobile robot, in a growth carrier, as for every other station | the robot, in a lidded box closed and opened under nitrogen | a magnetic transfer arm through a pumped chamber between the two load locks | nothing: it stays put |
| Parts ([`out/arrangements.md`](out/arrangements.md)) | $136,724 to $181,374 | +$7,900 to +$21,400 | +$40,680 to +$56,380 | not costed |
| Cycle | 71 min a batch of 7 coupons and a witness; about 46 min for a batch of 2 coupons and a witness | as 1, plus 2 to 5 min of purging at each end (estimate) | as 1, plus pumping the tube's load lock to high vacuum before each transfer (10 to 20 min, estimate) | a pump-down from 1 atm of growth gas to high vacuum after every run: hours (section 2) |
| Time in air | minutes to a few hours, set by batch size and logged | none in room air; nitrogen with a trace of oxygen | none | none |
| Contamination | Fe oxidizes (reduced again in H2 at growth, as in BYU's process); water and airborne hydrocarbons adsorb, more the longer it waits | Fe still oxidizes; less water and hydrocarbon | growth gas, water and tar can reach the evaporator unless the load lock is pumped first | carbon on the source, the crystal and the gun's insulators; carbon in the films |
| What the loop can change | Al2O3 and Fe thickness per coupon, stripes and wedges, rate, and minutes in air | as 1, with minutes in air near zero | as 1, with no air; a dosed oxygen or water exposure could become a variable | thickness per run, between growth steps in principle |
| Layout | anywhere the robot docks | as 1, plus two purged hoods | must sit against C's load lock, whose only spare port is a blank on top, so a third arm would come down from above; C is already too long for the drawn room (RISK-343) | no room: a 4-pocket gun needs a 10 in. cross; C's tube has a 44 mm bore at 750 C |
| Verdict | **propose now** | not worth it | later phase, if minutes in air matter | ruled out |

The batch numbers are [`../out/throughput.md`](../out/throughput.md)'s (pump-down 12 min, deposition rates assumed;
the first build measures them). Each batch has 30 min of fixed steps and about 5 min per carrier. A full batch of 8
makes the last coupon wait six growth runs, 3.2 to 5.3 h at option C's 32 to 53 min a run
([`../../growth/options/cycle-time.md`](../../growth/options/cycle-time.md)). Batches of 2 coupons and a witness, each
started about 15 min before the tube needs it, keep every coupon under 120 min in air (REQ-204) at both ends of C's
cycle: at worst 68 and 92 min in a simulation of one robot serving both modules ([`schedule/`](schedule/README.md)),
with the tube waiting no longer than with cleanroom coupons. They make about 63 coupons a day, against C's 27 to 44
runs. Batches of 3 coupons work only near C's fast end: at the slow end the third coupon of each batch waits two runs
after about 10 min of handling, and a third of the coupons go over 120 min.

## 2. Why e-beam in the growth chamber is ruled out

Yes, hydrocarbons, hydrogen, water and carbon deposits rule it out, each on its own
([literature, Q4](../../../research/edison/2026-12-29-rob-call/README.md)):

- **Hydrogen and ethylene near 1 atm.** E-beam guns run only in high vacuum: Thermionics' rod-fed gun below
  5e-4 Torr, Oxford's mini evaporator typically below 1e-7 mbar, and this evaporator's interlock allows high voltage
  below 1e-4 Torr. Telemark's manual for its 241 source lists arcing with the cause "Pressure is too high". The
  growth chamber holds about 1 atm, seven or more orders of magnitude above those limits, so every cycle would first
  pump the growth gas out.
- **Water.** The recipe doses water (DEC-303) and the oxide reduction makes more. Water on the walls is the slowest
  gas to pump, so the base pressure after each run would depend on how long one waits.
- **Hydrocarbons and tar.** Thermionics: "Filament life is greatly affected by the vacuum level and the types of
  gas present". Hot tungsten in hydrocarbons carburizes and turns brittle, and the tar would coat the crucible and
  end up in the next nanometer of Fe.
- **Carbon deposits.** Thermionics asks for coating build-up to be cleaned "to prevent shorting and/or
  contamination of the e-gun source". Carbon on the gun's 10 kV insulators is the arcing Rob described. A shutter
  protects neither the filament, the insulators nor the crystal monitor.

There is also no room for a gun: the 4-pocket gun needs a 10 in. CF cross (design/substrate README section 5), and
it coats face down while the growth heater or sled holds the coupon face up. Every published system that deposits
and grows without an air break either keeps the evaporator behind a gate valve with vacuum transfer (IBM's four
chambers, Oida et al. 2011; Brookhaven's evaporator in the load lock, Carpena-Núñez et al. 2019) or grows at about
1 Pa (Bertoni et al. 2004). None grows near 1 atm.

## 3. What air exposure does

From the literature search of 2026-12-29 ([Q3](../../../research/edison/2026-12-29-rob-call/README.md); tags and
page numbers there).

- **BYU's process is the reference, and it goes through air.** "Hydrogen gas (H2) flows at a rate of 232 sccm in
  order to reduce the iron oxide that forms between photolithography and growth steps" (Tanner and Jensen 2013).
  In this instrument's plan of record (DEC-304), people coat wafers in BYU's cleanroom on two days a week and keep
  a stock of up to 240 coupons ([`operations/`](../../../operations/README.md)), so a coupon waits in air for days.
  The separate module cuts that to under 2 h.
- **Air oxidizes a 1 nm Fe film, quickly and through** (Dee et al. 2019; Oida et al. 2011), and leaves adventitious
  carbon that can change the Fe phase and growth mode from run to run (Wirth et al. 2012).
- **With a hydrogen step, air-exposed catalyst grows forests.** Without one, at low pressure, oxidized Fe grows only
  amorphous carbon (Bertoni et al. 2004). The closest in-situ against air-transferred comparison (Carpena-Núñez et
  al. 2019, 1 nm Fe on 10 nm Al2O3): the Fe deposited in place grew a dense forest about 27 um tall in 10 min;
  air-transferred samples grew sparse tubes or, with carbon on them, up to about 100 um. One sample per condition
  and different water and carbon histories, so it is not an air-break-only test. Fe/Al2O3 kept in air for over a
  year still grew 0.9 mm carpets (Morgan 2007).
- **No study isolates an air-break penalty** on forest height, density or scatter, and none measures shelf life of
  e-beam Fe on Al2O3.
- **What does drive the spread:** water, oxygen and the reactor's history. With moisture transients kept from the
  sample, forest-height spread was 4 to 6 % (coefficient of variation) on air-exposed catalyst, against 20 % with
  them (Li et al. 2016); a 200 C vacuum bake before growth cut it from about 60 % to 10 % (Lee et al. 2019); a gas
  purifier and a new coupon support cut it 17-fold (Tomaraei et al. 2021).
- **Per-coupon deposition adds an error of its own.** Today one evaporation coats a wafer that becomes many coupons.
  Per coupon, each coupon gets its own 1 nm film, and a nominal 1 nm e-beam Fe film can be 1.0 to 1.4 nm (Vincent
  2014). So each coupon's thickness has to be measured: at-line (REQ-251) or on the batch's witness (REQ-201).

**Why a nitrogen carrier would not keep the Fe metallic.** At 1 ppm of oxygen, nitrogen at 1 atm carries
7.6e-4 Torr of O2, a dose of 760 langmuirs (1 L = 1e-6 Torr s) a second. Oida et al. 2011 fully oxidized 0.3 nm
of Fe with 5,000 L (2e-5 Torr of O2 for 250 s), a dose such a box delivers in 7 s. A 1 nm film needs more, and in
air it takes about 15 min (de los Arcos et al. 2009, as Edison reads it). So nitrogen slows the oxidation but does
not stop it (our estimate). *Correction, 2026-12-30: at 1 atm the oxygen has to diffuse to the
film, so the 7 s is far too short; at 1 ppm in still gas 1 nm of Fe takes at least about 20 min
([`../sputter-module/`](../sputter-module/README.md), section 6).* A glove-box-grade path would also cost far more than the purged hoods costed here:
glove boxes list at about $36,000 to $72,000 each and a UHV suitcase at CHF 54,500 (literature, Q4). In every
arrangement the growth recipe's hydrogen step, not the transfer, sets the catalyst's starting state.

**What the instrument can do about it.** Log every coupon's minutes in air (REQ-204) and keep them short with small
batches. Then run the cheap test the literature proposes: split one batch into coupons kept in vacuum or nitrogen
and coupons left in air for minutes, days and months, and grow them in random order in one stabilized tube. If the
wait matters, the cheapest step is to park coated coupons in the evaporator's pumped load lock and vent it only to
hand one over (it costs evaporator time and no parts; agent-proposed). Arrangement 3 removes the air entirely.

## 4. What the loop gains from choosing thickness per coupon

**In the twin, nothing measurable in finding tall forests** ([`twin-lots/`](twin-lots/README.md); SIMULATED on child
2's hidden landscapes, which are calibrated to the literature, not measured). The closed loop ran 140 runs in
batches of 7, 12 seeds an arm, with the optimized search of PRs 107 and 108 (qLogNEI) and with random search. In one
arm it chose each coupon's Fe and Al2O3 freely; in the other it picked from the twin's ten pre-made lots (Fe 0.5, 1,
2, 3 and 4.5 nm on 10 or 30 nm Al2O3). Every coupon carried the three-stripe Fe wedge in both.

| Search | Any film | Ten lots | Any film minus lots, paired by seed |
|---|---|---|---|
| optimized (qLogNEI) | 72 % (65 to 81) | 69 % (64 to 85) | -1.1 points median; ahead in 6 of 12; p = 0.85 |
| random | 15 % (14 to 19) | 16 % (14 to 26) | -0.7 points median; ahead in 3 of 12 |

Recommended forest after 140 runs (6 to 9 days of cell time), as a share of the tallest forest possible; median and
quartiles over 12 seeds.

![Choosing each coupon's film did not beat ten cleanroom lots](twin-lots/out/lots_vs_percoupon.png)

**Why:** the best of the ten lots already grows 97 % of the tallest forest (91 to 100 % over the 12 landscapes),
while both searches stop near 70 %, held back by the other eight settings. Free to choose, the optimizer went to
Fe near 2.4 nm on thick Al2O3, between the 2 and 3 nm lots. The data rule out a mean gain above about 7 points at
140 runs.

**So the twin gives no case for the evaporator on speed.** Its case rests on what the twin does not score:

- **Films off the grid.** The twin's best films sit next to the lots because both come from the same literature. If
  the real best film is off the grid (thin Al2O3, or Fe under 1 nm), ten lots reach less than 97 %.
- **Questions about the film itself** (SQ-02, SQ-04, SQ-72): how Fe and Al2O3 thickness set a forest's density and
  mechanical response, and whether the best recipe moves with them. These need the film as a variable the loop sets
  run by run, with wedges and stripes across one coupon (REQ-202); ten films fixed weeks ahead cannot do that. No
  commercial CVD system makes its own catalyst, so this is also part of the answer to Rob's central question.
- **Operations:** no cleanroom work (193 person-hours and $20,942 to $37,184 a year less, from
  [`../out/throughput.md`](../out/throughput.md)), coupons in air for under 2 h instead of days, and no lot running
  out.

## 5. Does it fit

The fit check ([`fit/`](fit/README.md); plan view, agent-proposed) puts option C's module and the evaporator, as
modeled in CAD, into the lab plan. It runs the plan's 31 rules and five more for the evaporator (its docking marker's
zone, a high-voltage keep-out, the rack's service space, the chiller's air space and the HV cable's reach). Then it
replays the robot placing a carrier in the evaporator's load lock, with the robot's and the evaporator's CAD.

![The robot carries each coupon from the evaporator to the hot-wall tube through room air, in under 2 h](out/layout_flow.png)

- **The room has to grow.** Neither option fits today's 6.0 × 4.65 m plan. Option C alone needs about 6.0 × 5.1 m; C
  with the evaporator needs about 8.4 × 5.1 m (42.7 m² against 27.9 m², all 43 rules pass). The evaporator stands on
  the south wall between the hotel bench (the storage rack, step 1 in the figure) and the at-line bench (the indenter,
  step 5), with its rack beside it. The at-line bench and the door move 2.55 m east, and the chiller goes on the west
  wall. This is the smallest arrangement checked, not proven the smallest possible.
- **The robot reaches both ends of the evaporator's tray** (684 mm of the arm's 1,125 mm, also with the base 9 mm
  and 1.5° off its dock), if the hand first rises to a point 300 mm in front of the load lock. The fingers clear the
  tray's finger reliefs by 1.29 mm, short of the robot model's 1.5 mm rule. Starting the reliefs 5 mm inside the
  carrier's edge instead of 4 gives 2.29 mm; that change is for the evaporator's next CAD revision and is not made
  here.
- **Power:** one 208 V three-phase circuit for the e-beam supply (23 A continuous) and two 120 V 20 A circuits.
  Today's plan needs no three-phase power (REQ-932), so this is a new question for Facilities
  ([site requirements, section 11](../../lab-layout/site-requirements.md)).
- **Vacuum, water and gases:** the evaporator has its own turbo and scroll pump and no process gas, so it needs no
  hood or gas exhaust. Its 1.4 kW chiller cools the gun at catalyst-film powers (about 1 kW of beam). It needs dry
  nitrogen to vent and compressed air for its valves.
- **Safety:** 10 kV and soft X-rays (RISK-201, RISK-205). High voltage is enabled only through the hardware chain
  (chamber closed, below 1e-4 Torr, water flowing, enclosure shut) plus a robot-clear input, such as a light curtain
  across the dock (agent-proposed). Only the robot's trips to the evaporator enter its 500 mm keep-out, and only with
  the high voltage off. The source viewport faces the wall under its leaded cover, and BYU Radiation Safety surveys
  the dose at first power-up.
- **Floor:** about 306 kg on the frame's 0.61 m², or 5.0 kPa, about what a lab floor is often designed for (an
  assumption). Facilities confirms the room's rating (RISK-207).
- **Robot time** (SIMULATED, [`schedule/`](schedule/README.md)): with the evaporator the robot is busy 41 % of the
  time at C's fast end and 25 % at the slow end, against 23 % and 14 % without it, and the tube makes as many runs a
  day as with cleanroom coupons (42.7 against 42.8, 26.6 against 26.7).
- **Not checked yet:** heights, the arm's swept volume between stations, the drives' real lengths (1.2 min each
  assumed), charging and faults.

## 6. Recommendation and cost by category

**Put in the proposal now: arrangement 1**, the evaporator of [`design/substrate/`](../README.md) as its own module
that the robot serves through room air, in batches of 2 coupons and a witness, with every coupon's minutes in air
logged (REQ-204). Justify it by the catalyst questions (SQ-02, SQ-04, SQ-72) and by Rob's wish to change the catalyst
along with the growth. A faster search is no argument for it: the twin finds equally tall forests from ten lots
(section 4). Keep it a separate line in the budget. If quotes put the request over $1.4M, or the room cannot grow to
about 8.4 × 5.1 m with three-phase power, it is the first module to move to a later phase: the loop then runs on
cleanroom lots (DEC-304), which the twin says costs little in forest height.

**Later, only if the instrument's own split-batch test shows that minutes in air matter: arrangement 3**, the vacuum
link to the tube's load lock (the fit check has not placed it yet). **Not pursued:** the nitrogen carrier (2).
**Ruled out:** e-beam in the growth chamber (4).

Parts by category ([`out/arrangements.md`](out/arrangements.md), from [`arrangements.py`](arrangements.py)):

| Category | 1: propose now | 3: later phase | 3 minus 1 |
|---|---|---|---|
| Chamber | $21,250 to $27,000 | $24,869 to $30,619 | +$3,619 |
| Source | $47,572 to $68,572 | same | none |
| Thickness monitor | $2,752 | same | none |
| Motion | $9,000 to $16,000 | $20,000 to $41,000 | +$11,000 to +$25,000 |
| Vacuum | $44,459 to $44,859 | $68,820 to $69,220 | +$24,360 |
| Made here | $10,500 to $21,000 | $12,200 to $24,400 | +$1,700 to +$3,400 |
| Coupons | $1,191 | same | none |
| **Parts** | **$136,724 to $181,374** | **$177,404 to $237,754** | **+$40,680 to +$56,380** |

Arrangement 2 would add $7,900 to $21,400 of purged hoods and boxes to arrangement 1.

**Against the $1.4M line** (placeholder personnel rates; the request is parts, personnel, other direct costs and
indirect costs, from [`bom/budget.yaml`](../../../bom/budget.yaml)):

| With option C's tube | No evaporator (cleanroom lots) | 1: propose now | 3: later phase |
|---|---|---|---|
| Request | $859,476 to $1,320,924 | $996,201 to $1,502,298 | $1,036,880 to $1,558,678 |
| High end against $1.4M | $79,076 under | $102,298 over | $158,678 over |

The evaporator takes the high end over the line. Six of its items are quote-only placeholders ($60,000 to
$93,000 of its parts: the crosses, gun, supply, sweep, indexer and transfer arm), with drafts for Sterling to send in
[`outreach/vendors/telemark-2026-12-12.md`](../../../outreach/vendors/telemark-2026-12-12.md) and
[`outreach/vendors/kurt-j-lesker-evaporator-2026-12-12.md`](../../../outreach/vendors/kurt-j-lesker-evaporator-2026-12-12.md).
Above $1.4M, NSF 27-500 also asks for regional or national impact and concrete plans for outside users (RISK-957).
DEC-204 records this proposal; DEC-202 and DEC-304 stand until Sterling accepts it and Rob confirms it.

## Files

| File | What it is |
|---|---|
| [`arrangements.py`](arrangements.py), [`out/arrangements.md`](out/arrangements.md), [`out/arrangements.json`](out/arrangements.json) | parts by category for arrangements 1 to 3, and the request against the $1.4M line with and without the evaporator |
| [`twin-lots/`](twin-lots/README.md) | per-coupon films against ten pre-made lots in the twin (48 campaigns, the lots' ceiling, the figure in section 4) |
| [`fit/`](fit/README.md) | option C and the evaporator in the lab plan, the robot's reach at the evaporator, and what the room must provide |
| [`schedule/`](schedule/README.md) | one robot serving the tube and the evaporator: time in air against REQ-204, tube idle time and robot load (SIMULATED) |
| [`figure.py`](figure.py), [`out/layout_flow.png`](out/layout_flow.png) | the layout and sample-flow figure in section 5, drawn from `fit/out/plan_fit.json` |
| [`../../../research/edison/2026-12-29-rob-call/`](../../../research/edison/2026-12-29-rob-call/README.md) | the literature behind sections 2 and 3 (Edison and manual searches, every claim tagged) |

How to regenerate: `python design/substrate/catalyst-module/arrangements.py` (needs pyyaml); the twin and the fit
check as in their READMEs; then `python design/substrate/catalyst-module/figure.py` (needs matplotlib and shapely).
