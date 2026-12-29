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
- **Later, only if the instrument's own data call for it:** joining the evaporator to the tube's load lock through
  a pumped transfer chamber (arrangement 3, $40,680 to $56,380 more). A sealed or nitrogen carrier (arrangement 2,
  $7,900 to $21,400 more) is not worth it: a trace of oxygen oxidizes 1 nm of Fe within seconds anyway (section 3).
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
| Cycle | 71 min a batch of 7 coupons and a witness; 3 to 8 coupons a batch | as 1, plus 2 to 5 min of purging at each end (estimate) | as 1, plus pumping the tube's load lock to high vacuum before each transfer (10 to 20 min, estimate) | a pump-down from 1 atm of growth gas to high vacuum after every run: hours (section 2) |
| Time in air | minutes to a few hours, set by batch size and logged | none in room air; nitrogen with a trace of oxygen | none | none |
| Contamination | Fe oxidizes (reduced again in H2 at growth, as in BYU's process); water and airborne hydrocarbons adsorb, more the longer it waits | Fe still oxidizes; less water and hydrocarbon | growth gas, water and tar can reach the evaporator unless the load lock is pumped first | carbon on the source, the crystal and the gun's insulators; carbon in the films |
| What the loop can change | Al2O3 and Fe thickness per coupon, stripes and wedges, rate, and minutes in air | as 1, with minutes in air near zero | as 1, with no air; a dosed oxygen or water exposure could become a variable | thickness per run, between growth steps in principle |
| Layout | anywhere the robot docks | as 1, plus two purged hoods | must sit against C's load lock, whose only spare port is a blank on top, so a third arm would come down from above; C is already too long for the drawn room (RISK-343) | no room: a 4-pocket gun needs a 10 in. cross; C's tube has a 44 mm bore at 750 C |
| Verdict | **propose now** | not worth it | later phase, if minutes in air matter | ruled out |

The batch numbers are [`../out/throughput.md`](../out/throughput.md)'s (pump-down 12 min, deposition rates
assumed, measured at the first build). Each batch has 30 min of fixed steps and about 5 min per carrier, so a batch of
3 (two coupons and a witness) takes 46 min. Option C runs 27 to 44 coupons a day
([`../../growth/options/cycle-time.md`](../../growth/options/cycle-time.md)); batches of 3 still make up to 63 a
day, so the loop can keep every coupon's wait under about one growth run.

## 2. Why e-beam in the growth chamber is ruled out

Plainly, each of the four does it:

- **Hydrogen and ethylene at 1 atm.** An e-beam gun runs only in high vacuum (the evaporator's interlock allows
  high voltage below 1e-4 Torr; the CNT catalyst evaporator in In 2011 reached 4e-6 Torr). The growth chamber
  holds about 1 atm, seven to eight orders of magnitude more. Every cycle would pump that out first.
- **Water.** The recipe doses water (DEC-303) and the oxide reduction makes more. Water on the chamber walls is the
  slowest gas to pump, so the base pressure after each run would be set by how long one waits.
- **Hydrocarbons and tar.** They coat the hot tungsten filament (a tungsten filament at about 2,450 C in 1 % methane
  forms W2C within a minute in diamond CVD) and the crucible, and get into the next nanometer of Fe.
- **Carbon deposits.** Carbon on the gun's 10 kV insulators and feedthroughs is the arcing Rob described; flakes in
  the crucible spit. A shutter does not protect the filament, the insulators or the crystal monitor.

There is also no room for a gun: the 4-pocket gun needs a 10 in. CF cross (design/substrate README section 5), and
it coats face down while the growth heater or sled holds the coupon face up. Published shared-chamber examples ran
both steps at low pressure (about 1 Pa of growth gas), not near 1 atm *(literature: being verified this run)*.

## 3. What air exposure does

*Being filled in this run from the literature search ([`research/edison/2026-12-29-rob-call/`](../../../research/edison/2026-12-29-rob-call/)).*

**Why a nitrogen carrier would not keep the Fe metallic.** At 1 ppm of oxygen, nitrogen at 1 atm carries
7.6e-4 Torr of O2, a dose of 760 langmuirs (1 L = 1e-6 Torr s) every second. Oida et al. 2011 fully oxidized
0.3 nm of Fe with 2e-5 Torr of O2 for 250 s, 5,000 L. So a coupon in a good glove box oxidizes within seconds, and
even the evaporator's own residual gas (mostly water at 1e-6 Torr, 1 L a second) reaches it within minutes. In
every arrangement the growth recipe's hydrogen step, not the transfer, sets the catalyst's starting state.

## 4. What the loop gains from choosing thickness per coupon

*Being filled in this run: the twin (`twin/`, the optimized search of PRs 107 and 108, and random search, 12 seeds
an arm) with Fe and Al2O3 chosen per coupon, against the twin's pre-made lots (Fe 0.5, 1, 2, 3 and 4.5 nm on 10 or
30 nm Al2O3). Files in [`twin-lots/`](twin-lots/).*

## 5. Does it fit

*Being filled in this run: option C's layout with the evaporator in the lab plan, the robot's reach to the
evaporator's load lock, and the power, cooling-water, vacuum and safety needs. Files in `fit/`.*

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
