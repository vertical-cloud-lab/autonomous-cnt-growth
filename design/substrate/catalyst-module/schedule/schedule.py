"""One robot serving option C's hot-wall tube and the catalyst evaporator: do small just-in-time batches keep every
coupon under REQ-204's 120 min in air without starving the tube? (issue 84; SIMULATED, agent-proposed)

A discrete-event model with one mobile robot (non-preemptive; growth transfers first, then the evaporator, then
archiving and docking), one growth tube and one evaporator. The robot does not start an evaporator, archive or
docking task that would still be running when the growth run ends (with a 1 min guard), so the forest is picked up
on time. Each growth run:

    S1 (fresh coupon to the tube) -> run of T min -> S2 (forest to the indenter) -> next S1 ...
    S3 (tested forest to the archive) and S4 (docking) are queued after S2 at a lower priority.

The evaporator coats batches of n carriers (n - 1 coupons and one thickness witness). A batch is started just in
time: when the projected moment the tube runs out of coated coupons, minus the batch's expected duration, minus a
lead margin M, has passed. A coupon's time in air runs, as REQ-204 defines it, from the evaporator's vent to the
start of the growth load lock's pump-down: the end of the S1 that places it on the tube's shelf, plus 1.25 min to
move it into the load lock and shut the door (C's 1.0 to 1.5 min, cycle-time.md). The tube's idle time per run is the gap between a
run's end and the next run's start, less S2 and S1 themselves.

Sources (all minutes):
- T: option C's cycle from the robot placing the carrier to the robot picking it, 32.4 to 52.7
  (design/growth/options/cycle-time.md). T includes the robot's place on the shelf and its pick (1.0 to 2.0 min
  each there), which are also the ends of S1 and S2 here, so the tube alone runs T - 3.0 min between them.
- S1 to S4: total plan time of each robot sequence, 122.1, 135.9, 126.5 and 72.2 s
  (design/robotics/cell/out/checks.md). The robot is counted busy for the whole sequence.
- Evaporator: 30 min of fixed steps and about 5 min per carrier door to door, 2 of them robot loading and unloading
  (design/substrate/out/throughput.md: 71 min for 8 carriers); so 30 + 3 n min with the evaporator alone. Robot time
  3.31 min a carrier for loading, unloading and flipping (9.7 h a week for 22 batches of 8), half at loading and half
  at unloading, plus a 1.2 min drive each way (S1's driving time, rounded up).
- Jitter: every duration is multiplied by a factor drawn uniformly from 0.9 to 1.1 (an assumption), so the tube
  and the evaporator drift against each other.
- The indentation test is 15 min (an assumption; it only delays S3, which nothing waits for).

Usage: python design/substrate/catalyst-module/schedule/schedule.py [--days 14] [--seeds 20]
Writes out/schedule.json and out/schedule.md beside this file.
"""
from __future__ import annotations

import argparse
import heapq
import itertools
import json
import random
import statistics
from dataclasses import dataclass, field
from pathlib import Path

OUT = Path(__file__).resolve().parent / "out"

T_RUN = {"fast": 32.4, "slow": 52.7}                      # option C, cycle-time.md
OVERLAP = 3.0                                            # C's place and pick inside T (1.0 to 2.0 min each), in S1, S2
S = {"S1": 122.1 / 60, "S2": 135.9 / 60, "S3": 126.5 / 60, "S4": 72.2 / 60}   # robotics cell checks.md
WITNESSES = 1                                            # thickness witnesses a batch (the sputter module sets 0)
EVAP_FIXED, EVAP_PER_CARRIER = 30.0, 3.0                 # evaporator alone: 30 + 3 n (throughput.md, less robot time)
ROBOT_PER_CARRIER = 9.7 * 60 / (22 * 8)                  # 3.31 min a carrier: load, unload, flip (throughput.md)
DRIVE = 1.2                                              # each way to the evaporator (S1's 74.1 s of driving)
TEST = 15.0                                              # indentation test before S3 (assumption)
LIMIT_AIR = 120.0                                        # REQ-204
GUARD = 1.0                                              # min kept free before a run's planned end
INTO_LL = 1.25                                           # shelf to load lock, door shut: 1.0 to 1.5 (cycle-time.md)
PRIO = {"S2": 0, "S1": 0, "EU": 1, "EL": 1, "S3": 2, "S4": 2}


@dataclass(order=True)
class Task:
    prio: int
    seq: int
    kind: str = field(compare=False)
    dur: float = field(compare=False)
    data: dict = field(compare=False, default_factory=dict)


def simulate(t_run: float, coupons_per_batch: int | None, lead: float, days: float, seed: int,
             lookahead: bool = True) -> dict:
    """coupons_per_batch None means no evaporator: coupons come from a cleanroom stock that never runs out."""
    rng = random.Random(seed)
    jit = lambda x: x * rng.uniform(0.9, 1.1)
    horizon = days * 1440.0
    n = None if coupons_per_batch is None else coupons_per_batch + WITNESSES
    seq = itertools.count()
    events: list = []                     # (time, seq, kind, data)
    queue: list[Task] = []                # robot tasks waiting
    robot_busy_until = 0.0
    robot_busy = 0.0
    stock: list[float] = []               # vent times of coated coupons waiting (in air)
    batch_running = False
    batch_ready_at = None                 # expected time the running batch's coupons are in stock
    runs_started = 0
    run_end_expected = 0.0                # when the current run ends (for the projection)
    air: list[float] = []
    tube_idle: list[float] = []           # minutes from a run's end to the next start, less S2 and S1
    last_run_end = None
    run_in_progress = False
    s1_pending = False
    exp_batch = (DRIVE + (n or 0) * ROBOT_PER_CARRIER / 2 + EVAP_FIXED + EVAP_PER_CARRIER * (n or 0)
                 + DRIVE + (n or 0) * ROBOT_PER_CARRIER / 2)
    cycle = t_run - OVERLAP + S["S1"] + S["S2"]

    def push_event(t, kind, data=None):
        heapq.heappush(events, (t, next(seq), kind, data or {}))

    def add_task(kind, dur, data=None):
        heapq.heappush(queue, Task(PRIO[kind], next(seq), kind, dur, data or {}))

    def try_start_robot(now):
        nonlocal robot_busy_until, robot_busy
        if now < robot_busy_until or not queue:
            return
        # S1 needs a coated coupon: skip it (keep it queued) while the stock is empty. Other tasks wait if they could
        # still be running when the growth run ends (look-ahead at their longest jittered duration plus the guard).
        held = []
        task = None
        while queue:
            t = heapq.heappop(queue)
            if t.kind == "S1" and coupons_per_batch is not None and not stock:
                held.append(t)
                continue
            if (lookahead and t.kind not in ("S1", "S2") and run_in_progress
                    and now + 1.1 * t.dur + GUARD > run_end_expected):
                held.append(t)
                continue
            task = t
            break
        for h in held:
            heapq.heappush(queue, h)
        if task is None:
            return
        dur = jit(task.dur)
        robot_busy_until = now + dur
        robot_busy += min(dur, max(0.0, horizon - now))
        push_event(now + dur, "done_" + task.kind, task.data)

    def maybe_start_batch(now):
        nonlocal batch_running, batch_ready_at
        if coupons_per_batch is None or batch_running:
            return
        # projected stock-out: the run in progress uses no stock; each coupon in stock covers one more cycle
        need_at = max(now, run_end_expected) + S["S2"] + len(stock) * cycle
        if s1_pending and not stock:
            need_at = now
        if now >= need_at - exp_batch - lead:
            batch_running = True
            batch_ready_at = now + exp_batch
            add_task("EL", DRIVE + n * ROBOT_PER_CARRIER / 2)
        else:
            push_event(need_at - exp_batch - lead, "check")

    # start: the tube is empty and asks for its first coupon
    add_task("S1", S["S1"])
    s1_pending = True
    maybe_start_batch(0.0)
    try_start_robot(0.0)

    while events:
        now, _, kind, data = heapq.heappop(events)
        if now > horizon:
            break
        if kind == "done_S1":
            s1_pending = False
            if coupons_per_batch is not None:
                vent = stock.pop(0)
                air.append(now + INTO_LL - vent)
            if last_run_end is not None:
                tube_idle.append(max(0.0, now - last_run_end - S["S2"] - S["S1"]))
            runs_started += 1
            end = now + jit(t_run - OVERLAP)
            run_end_expected = end
            run_in_progress = True
            push_event(end, "run_end")
        elif kind == "run_end":
            run_in_progress = False
            last_run_end = now
            add_task("S2", S["S2"])
        elif kind == "done_S2":
            add_task("S1", S["S1"])
            s1_pending = True
            push_event(now + jit(TEST), "test_done")
            add_task("S4", S["S4"])
        elif kind == "test_done":
            add_task("S3", S["S3"])
        elif kind == "done_EL":
            push_event(now + jit(EVAP_FIXED + EVAP_PER_CARRIER * n), "vent")
        elif kind == "vent":
            add_task("EU", DRIVE + n * ROBOT_PER_CARRIER / 2, {"vent": now})
        elif kind == "done_EU":
            stock.extend([data["vent"]] * coupons_per_batch)
            batch_running = False
        # "check" and the done_S3/S4 events only wake the robot and the batch trigger
        maybe_start_batch(now)
        try_start_robot(now)

    waits = tube_idle
    res = dict(runs=runs_started, runs_per_day=runs_started / days, robot_util=robot_busy / horizon,
               tube_idle_mean=statistics.fmean(waits) if waits else 0.0,
               tube_idle_p95=sorted(waits)[int(0.95 * (len(waits) - 1))] if waits else 0.0,
               tube_idle_max=max(waits) if waits else 0.0)
    if air:
        a = sorted(air[1:]) if len(air) > 1 else sorted(air)
        res.update(air_median=statistics.median(a), air_p95=a[int(0.95 * (len(a) - 1))], air_max=a[-1],
                   air_over=sum(x > LIMIT_AIR for x in a) / len(a))
    return res


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--days", type=float, default=14.0)
    ap.add_argument("--seeds", type=int, default=20)
    args = ap.parse_args()

    cases = []
    for speed, t_run in T_RUN.items():
        cases.append(dict(speed=speed, t_run=t_run, coupons=None, lead=0.0, lookahead=True))
        for k in (2, 3):
            for lead in (0.0, 5.0, 10.0, 15.0):
                cases.append(dict(speed=speed, t_run=t_run, coupons=k, lead=lead, lookahead=True))
            cases.append(dict(speed=speed, t_run=t_run, coupons=k, lead=15.0, lookahead=False))
    rows = []
    for c in cases:
        per = [simulate(c["t_run"], c["coupons"], c["lead"], args.days, s, c["lookahead"])
               for s in range(args.seeds)]
        agg = {}
        for key in per[0]:
            vals = [p[key] for p in per]
            agg[key] = max(vals) if key in ("tube_idle_max", "air_max") else statistics.fmean(vals)
        rows.append(dict(c, **agg))

    OUT.mkdir(exist_ok=True)
    (OUT / "schedule.json").write_text(json.dumps(dict(days=args.days, seeds=args.seeds, rows=rows), indent=1) + "\n")
    L = ["# One robot, option C's tube and the catalyst evaporator: time in air and tube idle (SIMULATED)", "",
         f"Generated by `schedule.py --days {args.days:g} --seeds {args.seeds}`: {args.days:g} days a seed, "
         f"{args.seeds} seeds a case, durations jittered by up to 10 %. Air: minutes from the evaporator's vent to the "
         "growth load lock's pump-down (REQ-204: under 120). Tube idle: minutes from a run's end to the next run's start, "
         "beyond S2 and S1 themselves. Means over seeds; maxima are the worst seed. Agent-proposed model; see the "
         "docstring for every source.", "",
         "| Option C | Coupons a batch | Lead (min) | Look-ahead | Runs a day | Robot busy | Tube idle a run, mean "
         "| Tube idle, worst | Air, median | Air, 95th pct | Air, worst | Over 120 min |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        k = "cleanroom stock" if r["coupons"] is None else str(r["coupons"])
        lead = "" if r["coupons"] is None else f"{r['lead']:g}"
        air = (["", "", "", ""] if r["coupons"] is None else
               [f"{r['air_median']:.0f}", f"{r['air_p95']:.0f}", f"{r['air_max']:.0f}", f"{100 * r['air_over']:.1f} %"])
        L.append(f"| {r['speed']} ({r['t_run']:g} min) | {k} | {lead} | {'yes' if r['lookahead'] else 'no'} | "
                 f"{r['runs_per_day']:.1f} | "
                 f"{100 * r['robot_util']:.0f} % | {r['tube_idle_mean']:.1f} | {r['tube_idle_max']:.1f} | "
                 + " | ".join(air) + " |")
    (OUT / "schedule.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
