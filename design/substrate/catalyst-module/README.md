# E-beam catalyst deposition as a robot-served module of the closed loop (call of 2026-12-28)

Issue 84, run of 2026-12-29. Agent-proposed throughout; nothing here is accepted. DEC-202 carries the robot-loaded
evaporator ([`design/substrate/`](../README.md)) as a budget option today, and DEC-304 has people make coupons in
BYU's cleanroom.

**What Rob said, as relayed by Sterling** (a paraphrase, not a quote): he really liked depositing the catalyst by
e-beam in place, so the closed loop can change it along with the growth conditions. **Sterling:** with robotic
transfer, separate modules are totally fine, "maybe better even."

**In short**

- **For the proposal now:** a separate e-beam evaporator module that the mobile robot serves, carrying coupons
  through room air to the hot-wall tube (arrangement 1, Sterling's lean). It is the evaporator already designed in
  `design/substrate/`: **$136,724 to $181,374** in parts. The loop chooses each coupon's Al2O3 and Fe thickness,
  and records how long each coupon sat in air. BYU's coupons go through air today, so this matches the reference
  process.
- **Why through air is fine to start:** BYU's recipe already carries the catalyst through air and reduces the
  oxide in hydrogen during the ramp, and the cleanroom coupons in today's plan wait in air for days, not hours. No study isolates an air-break penalty on forests, and the measured causes of
  run-to-run spread are water, oxygen and the reactor's history, which act the same in every arrangement (section 3).
  Choosing the catalyst per coupon is worth having as a new variable for the loop, not as a repeatability fix, and
  each coupon's own thickness error has to be measured.
- **Later, only if the instrument's own data call for it:** joining the evaporator to the tube's load lock through
  a pumped transfer chamber (arrangement 3, $40,680 to $56,380 more), which is how every published no-air-break
  system does it. A sealed or nitrogen carrier (arrangement 2, $7,900 to $21,400 more for purged hoods) is not worth
  it: the trace of oxygen in any nitrogen path still oxidizes the Fe, only more slowly (section 3).
- **Ruled out:** an e-beam gun in the growth chamber (arrangement 4). The gun needs high vacuum; the growth gas is
  near 1 atm of hydrogen and ethylene with water, and leaves carbon on everything hot. Pumping down after every run
  would take far longer than the run, and carbon on the gun's 10 kV insulators would bring back Rob's arcing.
- **Budget:** with option C's tube and the evaporator, the request is **$996,201 to $1,502,298**: the high end is
  **$102,298 over** NSF 27-500's $1.4M line (placeholder personnel rates). Quotes for the six quote-only
  evaporator items and C's transfer arms decide which side it lands on (section 6).
- *Twin comparison of per-coupon thickness against pre-made lots, and the fit check (layout, reach, power,
  vacuum, safety): being filled in this run (sections 4 and 5).*

## 1. The four arrangements

| | 1. Separate module, robot through air | 2. Same, sealed carrier and nitrogen | 3. Joined to the tube by vacuum | 4. E-beam in the growth chamber |
|---|---|---|---|---|
| What moves the coupon | the mobile robot, in a growth carrier, as for every other station | the robot, in a lidded box closed and opened under nitrogen | a magnetic transfer arm through a pumped chamber between the two load locks | nothing: it stays put |
| Parts ([`out/arrangements.md`](out/arrangements.md)) | $136,724 to $181,374 | +$7,900 to +$21,400 | +$40,680 to +$56,380 | not costed |
| Cycle | 71 min a batch of 7 coupons and a witness; 46 to 51 min for batches of 3 or 4 carriers | as 1, plus 2 to 5 min of purging at each end (estimate) | as 1, plus pumping the tube's load lock to high vacuum before each transfer (10 to 20 min, estimate) | a pump-down from 1 atm of growth gas to high vacuum after every run: hours (section 2) |
| Time in air | minutes to a few hours, set by batch size and logged | none in room air; nitrogen with a trace of oxygen | none | none |
| Contamination | Fe oxidizes (reduced again in H2 at growth, as in BYU's process); water and airborne hydrocarbons adsorb, more the longer it waits | Fe still oxidizes; less water and hydrocarbon | growth gas, water and tar can reach the evaporator unless the load lock is pumped first | carbon on the source, the crystal and the gun's insulators; carbon in the films |
| What the loop can change | Al2O3 and Fe thickness per coupon, stripes and wedges, rate, and minutes in air | as 1, with minutes in air near zero | as 1, with no air; a dosed oxygen or water exposure could become a variable | thickness per run, between growth steps in principle |
| Layout | anywhere the robot docks | as 1, plus two purged hoods | must sit against C's load lock, whose only spare port is a blank on top, so a third arm would come down from above; C is already too long for the drawn room (RISK-343) | no room: a 4-pocket gun needs a 10 in. cross; C's tube has a 44 mm bore at 750 C |
| Verdict | **propose now** | not worth it | later phase, if minutes in air matter | ruled out |

The batch numbers are [`../out/throughput.md`](../out/throughput.md)'s (pump-down 12 min, deposition rates
assumed; the first build measures them). Each batch has 30 min of fixed steps and about 5 min per carrier. A full
batch of 8 makes the last coupon wait six growth runs, 3.2 to 5.3 h at option C's 32 to 53 min a run
([`../../growth/options/cycle-time.md`](../../growth/options/cycle-time.md)). Batches of 3 or 4 carriers (2 or 3
coupons and a witness) keep every wait under 120 min (REQ-204) and still make 63 to 85 coupons a day, against C's
27 to 44.

## 2. Why e-beam in the growth chamber is ruled out

Yes, hydrocarbons, hydrogen, water and carbon deposits rule it out, each on its own ([literature, Q4](../../../research/edison/2026-12-29-rob-call/README.md)):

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

From the literature search of 2026-12-29 ([Q3](../../../research/edison/2026-12-29-rob-call/README.md); tags and page numbers there).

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
not stop it (our estimate). A glove-box-grade path would also cost far more than the purged hoods costed here:
glove boxes list at about $36,000 to $72,000 each and a UHV suitcase at CHF 54,500 (literature, Q4). In every
arrangement the growth recipe's hydrogen step, not the transfer, sets the catalyst's starting state.

**What the instrument can do about it.** Log every coupon's minutes in air (REQ-204) and keep them short with small
batches. Then run the cheap test the literature proposes: split one batch into coupons kept in vacuum or nitrogen
and coupons left in air for minutes, days and months, and grow them in random order in one stabilized tube. If the
wait matters, the cheapest step is to park coated coupons in the evaporator's pumped load lock and vent it only to
hand one over (it costs evaporator time, not parts; agent-proposed). Arrangement 3 removes the air entirely.

## 4. What the loop gains from choosing thickness per coupon

*Being filled in this run: the twin (`twin/`, the optimized search of PRs 107 and 108, and random search, 12 seeds
an arm) with Fe and Al2O3 chosen per coupon, against the twin's pre-made lots (Fe 0.5, 1, 2, 3 and 4.5 nm on 10 or
30 nm Al2O3). Files in [`twin-lots/`](twin-lots/).*

## 5. Does it fit

The fit check ([`fit/`](fit/README.md); plan view, agent-proposed) puts option C's module and the evaporator, as
modeled in CAD, into the lab plan. It runs the plan's 31 rules and five more for the evaporator (its docking marker's
zone, a high-voltage keep-out, the rack's service space, the chiller's air space and the HV cable's reach). Then it
replays the robot placing a carrier in the evaporator's load lock, with the robot's and the evaporator's CAD.

![The robot carries each coupon from the evaporator to the hot-wall tube through room air, in under 2 h](out/layout_flow.png)

- **The room has to grow.** Neither option fits today's 6.0 × 4.65 m plan. Option C alone needs about 6.0 × 5.1 m;
  C with the evaporator needs about 8.4 × 5.1 m (42.7 m² against 27.9 m², all 43 rules pass). The evaporator
  stands on the south wall between the hotel bench and the at-line bench, with its rack beside it. The at-line
  bench and the door move 2.55 m east, and the chiller goes on the west wall. This is the smallest arrangement
  checked, not proven the smallest possible.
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
- **Not checked yet:** heights, the arm's swept volume between stations, and trip times.

## 6. Recommendation and cost by category

*Being finalized this run.* Parts by category ([`out/arrangements.md`](out/arrangements.md), from
[`arrangements.py`](arrangements.py)):

| Category | 1: propose now | 2: sealed carrier | 3: joined by vacuum |
|---|---|---|---|
| Chamber | $21,250 to $27,000 | same | $24,869 to $30,619 |
| Source | $47,572 to $68,572 | same | same |
| Thickness monitor | $2,752 | same | same |
| Motion | $9,000 to $16,000 | same | $20,000 to $41,000 |
| Vacuum | $44,459 to $44,859 | same | $68,820 to $69,220 |
| Made here | $10,500 to $21,000 | same | $12,200 to $24,400 |
| Coupons | $1,191 | same | same |
| Inert handling | none | $7,900 to $21,400 | none |
| **Parts** | **$136,724 to $181,374** | **$144,624 to $202,774** | **$177,404 to $237,754** |

## Files

| File | What it is |
|---|---|
| [`arrangements.py`](arrangements.py), [`out/arrangements.md`](out/arrangements.md), [`out/arrangements.json`](out/arrangements.json) | parts by category for arrangements 1 to 3, and the request against the $1.4M line |
| [`twin-lots/`](twin-lots/) | per-coupon thickness against pre-made lots in the twin |
| `fit/` | layout, reach, power, vacuum and safety |
