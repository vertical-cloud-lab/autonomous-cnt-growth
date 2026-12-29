# Can one robot serve the tube and the evaporator and keep coupons under 120 min in air? (issue 84)

Status 2026-12-29: complete, not reviewed by a person. **SIMULATED**, agent-proposed: a discrete-event model of one
mobile robot, option C's hot-wall tube and the catalyst evaporator, with every duration jittered by up to 10 %. It
answers the question section 5 of [`../README.md`](../README.md) left open: do small just-in-time batches keep every
coupon under REQ-204's 120 min in air without making the tube wait?

## Answer

**Yes, with batches of 2 coupons and a witness (3 carriers), started about 15 min before the tube needs them.**
Over 20 seeds of 14 days at each end of option C's cycle ([`out/schedule.md`](out/schedule.md)):

| Option C's cycle | Runs a day, cleanroom stock | Runs a day, evaporator | Robot busy | Coupon in air, median | Worst |
|---|---|---|---|---|---|
| 32.4 min | 42.8 | 42.7 | 23 % without the evaporator, 41 % with it | 40 min | 68 min |
| 52.7 min | 26.7 | 26.6 | 14 % without, 25 % with | 52 min | 92 min |

The tube waits 0.1 min a run on average, the same as with a cleanroom stock that never runs out.

- **Batches of 3 coupons** work at the fast end (worst 99 min), but at C's slow end the third coupon of each batch waits
  two runs after about 10 min of unloading and transfer: 22 to 33 % of coupons go over 120 min.
- **Starting a batch later** (a lead of 0 to 10 min instead of 15) lets the evaporator's 10 % jitter make a batch
  late: with 2 coupons a batch the tube then waits up to 3.1 min a run on average and 8.6 min at worst.
- **A rule for the robot:** it does not start an evaporator, archive or docking task that could still be running
  when a growth run ends (1 min guard). Batches of 2 coupons do not need it. Batches of 3 coupons at the fast end
  do: without it, their 8 min loading and unloading tasks fall across run ends, and the tube makes 40.7 runs a day
  instead of 42.1.

## Model

[`schedule.py`](schedule.py)'s docstring lists every number and its source:

- option C's cycle, 32.4 to 52.7 min ([`cycle-time.md`](../../../growth/options/cycle-time.md));
- the robot's S1 to S4 sequences ([`design/robotics/cell/out/checks.md`](../../../robotics/cell/out/checks.md));
- the evaporator's batch steps and robot time ([`../../out/throughput.md`](../../out/throughput.md)).

Assumed, not measured:
- the 10 % jitter;
- the 1.2 min drives to the evaporator;
- the 15 min indentation test.

Not modeled:
- the robot's charging time (it docks once a run here and is idle 59 % or more of the time);
- the balance visits;
- faults.

## How to regenerate

```bash
python design/substrate/catalyst-module/schedule/schedule.py --days 14 --seeds 20   # about 2 s, standard library
python .claude/skills/provenance/scripts/manifest.py check design/substrate/catalyst-module/schedule/out
```
