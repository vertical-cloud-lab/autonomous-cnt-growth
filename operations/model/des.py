"""One-year discrete-event simulation (SimPy) of the CNT growth cell's operations.

The cell runs one growth run at a time. A run starts only when:
  - the operating policy allows it (unattended nights and weekends, weeknights only, or attended only);
  - the sample hotel holds a fresh coupon on a carrier;
  - every gas has enough left for the run;
  - no fault is waiting for a person, a part or a repair, and no due maintenance task has stopped it.
People are present 8 am to 5 pm on weekdays, minus BYU's holidays (staffing.py). Anything that needs a person
waits for the next staffed hour, and a person's task pauses at 5 pm and resumes at 8 am. The at-line indenter
tests each forest while the next one grows (cycle time already includes the robot's load and unload); when the
indenter is down, growth goes on and the untested forests wait in the hotel's archive for testing later.

Inputs are the tables in operations/data/ (loaded by params.py); every number there carries its source or is
marked as an assumption. Outputs per simulated year: runs started, runs completed, forests tested, minutes in
each cell state, person-minutes by task and skill, consumables used, faults and maintenance events.
"""
from __future__ import annotations

import datetime as dt
from collections import defaultdict

import numpy as np
import simpy

from staffing import DAY, Staffing

HOUR = 60.0


class CellSim:
    def __init__(self, P: dict, staffing: Staffing, seed: int, record: bool = False):
        self.P = P
        self.S = staffing
        self.rng = np.random.default_rng([seed, 0])  # separate streams so cases compare year for year
        self.r_cycle = np.random.default_rng([seed, 1])
        self.r_resp = np.random.default_rng([seed, 2])
        self.r_maint = np.random.default_rng([seed, 3])
        self.r_mode = {m["id"]: np.random.default_rng([seed, 100 + i]) for i, m in enumerate(P["faults"])}
        self.env = simpy.Environment()
        self.T_end = staffing.ndays * DAY
        self.record = record
        # --- state ---
        hp = P["hotel"]
        self.cap = hp["pockets"]
        self.in_process_max = hp["in_process"]
        self.fresh = self.cap - self.in_process_max
        self.archive = 0
        self.coupons = P["coupons"]["start_stock"]          # ready coupons in the cabinet
        self.gas_left = {g: v["usable_L"] * v["connected"] for g, v in P["gas"].items()}
        self.cyl_used = defaultdict(float)                    # cylinders emptied or swapped, by gas
        self.gas_used = defaultdict(float)
        self.op_min = 0.0                                     # cell minutes in runs
        self.hot_min = 0.0                                    # heater minutes at temperature
        self.n = defaultdict(int)                             # counters
        self.state_min = defaultdict(float)
        self.person = defaultdict(float)                      # person-minutes by task
        self.person_skill = defaultdict(float)
        self.log = []                                         # (t0, t1, state) if record
        self.plog = []                                        # (t0, t1, task, skill) if record
        self.hlog = []                                        # (t, fresh coupons in the hotel) if record
        self.faults = defaultdict(int)
        self.down_by_mode = defaultdict(float)                # cell minutes lost to each fault mode (wait + repair)
        self.maint = defaultdict(int)
        self.parts_usd = defaultdict(float)
        self.restock_evt = self.env.event()
        self.indenter_down_until = 0.0
        self.backlog = 0
        self.tested = 0
        self.last_selftest = 0.0
        self.last_leaktest = 0.0
        self.spares = {m["id"]: m["spares"] for m in P["faults"]}
        self.spare_back = defaultdict(list)                   # times reordered spares arrive
        # next failure times: op-based in operating minutes, hot-based in heater minutes, cal-based in time
        self.next_fail = {}
        for m in P["faults"]:
            self._draw_next(m, first=True)
        # maintenance counters
        self.mstate = {}
        for k in P["maintenance"]:
            # each task starts at a random point of its interval, as in a year that follows earlier years
            ph = self.r_maint.uniform(0, 1) * k["interval"]
            self.mstate[k["id"]] = dict(last_runs=-ph if k["basis"] == "runs" else 0,
                                        last_op=-ph * HOUR if k["basis"] == "op_hours" else 0.0,
                                        last_hot=-ph * HOUR if k["basis"] == "hot_hours" else 0.0,
                                        last_t=-ph * DAY if k["basis"] == "days" else 0.0)
        self.pending_gas = set()
        self.campaign_runs = 0

    # ---------------------------------------------------------------------------------------------
    def _draw_next(self, m, first=False):
        b = m["basis"]
        if b in ("op_hours", "hot_hours", "cal_hours"):
            mean = m["mean_between"] * HOUR
            x = self.r_mode[m["id"]].exponential(mean)
            base = {"op_hours": self.op_min, "hot_hours": self.hot_min, "cal_hours": self.env.now}[b]
            self.next_fail[m["id"]] = base + x
        else:
            self.next_fail[m["id"]] = None

    def _state(self, t0, t1, st):
        if t1 <= t0:
            return
        t1c = min(t1, self.T_end)
        if t1c > t0:
            self.state_min[st] += t1c - t0
            if self.record:
                self.log.append((t0, t1c, st))

    def _ptask(self, t0, minutes, task, skill, t_end=None):
        """Count a person's task (minutes of work) starting at t0."""
        if t0 >= self.T_end:
            return
        self.person[task] += minutes
        self.person_skill[skill] += minutes
        if self.record:
            self.plog.append((t0, t_end if t_end is not None else t0 + minutes, task, skill))

    def response(self, t):
        """When a person arrives for an unplanned call made at t."""
        lo, hi = self.P["people"]["response_min"]
        s = self.S.next_staffed(t)
        if s == t:
            arr = t + self.r_resp.uniform(lo, hi)
            if not self.S.is_staffed(arr):
                arr = self.S.next_staffed(arr)
            return arr
        # first thing at the next staffed window: the morning round finds it
        return s + self.r_resp.uniform(0, self.P["people"]["morning_find_min"])

    # ---------------------------------------------------------------------------------------------
    def cycle(self):
        c = self.P["cycle"]
        return c["base_min"] * self.r_cycle.uniform(1.0, 1.0 + c["spread_frac"]) + c["extra_min"]

    def gas_need(self):
        return {g: v["per_run_L"] for g, v in self.P["gas"].items()}

    def allowed(self, t, need):
        """(ok, resume_time) for starting a run of length `need` at t under the policy."""
        pol = self.P["policy"]
        if pol == "unattended":
            return True, t
        if self.S.is_staffed(t):
            if pol == "attended" and self.S.window_end(t) - t < need:
                return False, self.S.next_staffed(self.S.window_end(t))
            return True, t
        if pol == "attended":
            return False, self.S.next_staffed(t)
        if pol == "weeknights":
            nxt = self.S.next_staffed(t)
            # last staffed window end before t
            d = int(t // DAY)
            prev = None
            for dd in range(d, -400, -1):
                if 0 <= dd < len(self.S.staffed_day) and self.S.staffed_day[dd]:
                    e = dd * DAY + self.S.end
                    if e <= t:
                        prev = e
                        break
            gap = nxt - (prev if prev is not None else t)
            if gap <= self.P["weeknight_max_gap_h"] * HOUR:
                return True, t
            return False, nxt
        raise ValueError(pol)

    # ---------------------------------------------------------------------------------------------
    def run(self):
        self.env.process(self.cell())
        self.env.process(self.daily())
        self.env.run(until=self.T_end)
        return self.results()

    # --- people's routine: rounds, restocking, coupons, gas checks ------------------------------
    def daily(self):
        env, S, P = self.env, self.S, self.P
        for d in range(S.ndays):
            if not S.staffed_day[d]:
                continue
            wd = (S.d0.toordinal() + d) % 7  # not used directly
            for hhmm, kind in P["people"]["rounds"]:
                t = d * DAY + hhmm
                if t < env.now:
                    continue
                yield env.timeout(t - env.now)
                if kind == "morning":
                    self._ptask(t, P["people"]["morning_round_min"], "morning check (alarms, log, gauges)", "operator")
                    self._ptask(t, P["people"]["data_review_min"], "data review and next campaign", "researcher")
                    self.make_coupons(t, d)
                    self.gas_check(t)
                self.restock(t, scheduled=True)

    def make_coupons(self, t, d):
        c = self.P["coupons"]
        weekday = (self.S.d0 + dt.timedelta(days=d)).weekday()
        if weekday not in c["make_days"]:
            return
        if self.coupons >= c["target_stock"]:
            return
        made = 0
        for _ in range(c["batches_per_make_day"]):
            if self.coupons + made >= c["target_stock"]:
                break
            made += c["coupons_per_batch"]
            self._ptask(t, c["person_min_per_batch"], "coupon making (catalyst film, dicing, cleaning)", "operator (cleanroom trained)")
            self.n["coupon_batches"] += 1
        self.coupons += made
        self.n["coupons_made"] += made

    def restock(self, t, scheduled):
        """Swap tested forests out of the hotel and load fresh coupons on clean carriers."""
        P = self.P["hotel"]
        if scheduled and self.archive == 0 and self.fresh >= self.cap - self.in_process_max:
            return
        n_out = self.archive
        room = self.cap - self.in_process_max - self.fresh
        n_in = int(min(room, self.coupons))
        if n_out == 0 and n_in == 0:
            return
        self.archive = 0
        self.fresh += n_in
        self.coupons -= n_in
        if self.record:
            self.hlog.append((t, self.fresh))
        minutes = P["swap_fixed_min"] + P["swap_min_per_carrier"] * (n_out + n_in)
        self._ptask(t, minutes, "restock the hotel (swap carriers)", "operator")
        self._ptask(t, P["prep_min_per_carrier"] * max(n_out, n_in),
                    "carrier prep (unbox forest to archive, clean carrier, load coupon)", "operator")
        self.n["restocks"] += 1
        self.n["forests_out"] += n_out
        self.n["coupons_in"] += n_in
        if n_in and not self.restock_evt.triggered:
            self.restock_evt.succeed()
            self.restock_evt = self.env.event()

    def gas_check(self, t):
        """Morning check: plan a change today for any gas that would not last until the next staffed morning
        after today (so Friday's check covers the weekend). The cell does the change between runs."""
        nxt = self.S.next_staffed(self.S.window_end(t) + 1)
        runs = (nxt + (self.S.end - self.S.start) - t) / self.P["cycle"]["base_min"]
        for g, v in self.P["gas"].items():
            need = runs * v["per_run_L"] * self.P["people"]["gas_margin"]
            if self.gas_left[g] < need:
                self.pending_gas.add(g)

    def change_cylinder(self, g, t):
        v = self.P["gas"][g]
        # a partly used cylinder goes back: count it as a whole one bought
        self.cyl_used[g] += 1
        self.gas_left[g] += v["usable_L"]
        if self.gas_left[g] > v["usable_L"] * v["connected"]:
            self.gas_left[g] = v["usable_L"] * v["connected"]
        self._ptask(t, v["change_min"], f"gas cylinder change ({g})", "trained operator (gas)")
        self.n[f"cyl_change_{g}"] += 1
        self.need_leaktest = True

    # --- the cell ---------------------------------------------------------------------------------
    def cell(self):
        env, S, P = self.env, self.S, self.P
        self.need_leaktest = False
        while env.now < self.T_end:
            t = env.now
            need = P["cycle"]["base_min"] * (1 + P["cycle"]["spread_frac"]) + P["cycle"]["extra_min"]
            ok, resume = self.allowed(t, need)
            if not ok:
                resume = min(resume, self.T_end)
                self._state(t, resume, "not allowed to run (policy)")
                yield env.timeout(max(resume - t, 0.01))
                continue
            # calendar-based faults that came due while idle
            yield from self.check_idle_faults()
            # planned cylinder changes (people, between runs, staffed hours)
            if self.pending_gas and S.is_staffed(t):
                for g in sorted(self.pending_gas):
                    _, fin = S.work(env.now, P["gas"][g]["change_min"])
                    self.change_cylinder(g, env.now)
                    self._state(env.now, fin, "gas cylinder change")
                    yield env.timeout(max(fin - env.now, 0.01))
                self.pending_gas.clear()
                continue
            # maintenance
            did = yield from self.maintenance()
            if did:
                continue
            # automated checks
            if t - self.last_selftest >= P["auto"]["selftest_every_h"] * HOUR:
                self._state(t, t + P["auto"]["selftest_min"], "automated self-test and leak test")
                yield env.timeout(P["auto"]["selftest_min"])
                self.last_selftest = env.now
                self.n["selftests"] += 1
                continue
            if self.need_leaktest or (not S.is_staffed(t) and self.last_leaktest < self._last_window_end(t)):
                self._state(t, t + P["auto"]["leaktest_min"], "automated self-test and leak test")
                yield env.timeout(P["auto"]["leaktest_min"])
                self.last_leaktest = env.now
                self.need_leaktest = False
                self.n["leaktests"] += 1
                continue
            # hotel
            if self.fresh <= 0:
                yield from self.starved()
                continue
            # gas
            short = [g for g, L in self.gas_need().items() if self.gas_left[g] < L]
            if short:
                arr = self.response(t)
                self._state(t, arr, "waiting for a person (gas cylinder empty)")
                yield env.timeout(max(arr - t, 0.01))
                for g in short:
                    self.change_cylinder(g, env.now)
                    self.n[f"gas_out_{g}"] += 1
                    self.pending_gas.discard(g)
                _, fin = S.work(env.now, P["gas"][short[0]]["change_min"])
                self._state(env.now, fin, "gas cylinder change")
                yield env.timeout(max(fin - env.now, 0.01))
                continue
            # a run
            yield from self.one_run()

    def _last_window_end(self, t):
        d = int(t // DAY)
        for dd in range(d, -400, -1):
            if 0 <= dd < len(self.S.staffed_day) and self.S.staffed_day[dd]:
                e = dd * DAY + self.S.end
                if e <= t:
                    return e
        return 0.0

    def starved(self):
        env, S = self.env, self.S
        t = env.now
        why = "hotel empty, coupons in stock" if self.coupons > 0 else "hotel empty, no coupons made"
        if S.is_staffed(t) and self.coupons > 0:
            arr = self.response(t)
            self._state(t, arr, why)
            yield env.timeout(max(arr - t, 0.01))
            self.n["restock_calls"] += 1
            self.restock(env.now, scheduled=False)
            return
        # wait for the next scheduled restock (or coupons)
        ev = self.restock_evt
        yield ev | env.timeout(max(S.next_staffed(t + 1) + 30 - t, 1.0))
        self._state(t, env.now, why)

    def one_run(self):
        env, P = self.env, self.P
        t0 = env.now
        T = self.cycle()
        self.fresh -= 1
        if self.record:
            self.hlog.append((t0, self.fresh))
        self.n["runs_started"] += 1
        for g, L in self.gas_need().items():
            self.gas_left[g] -= L
            self.gas_used[g] += L
        # find the first fault in this run
        hot_frac = P["cycle"]["hot_frac"]
        first = None  # (time into run, mode)
        for m in P["faults"]:
            b = m["basis"]
            if b == "op_hours":
                dt_ = self.next_fail[m["id"]] - self.op_min
            elif b == "hot_hours":
                dt_ = (self.next_fail[m["id"]] - self.hot_min) / hot_frac
            elif b == "cal_hours":
                dt_ = self.next_fail[m["id"]] - t0
            elif b == "per_transfer":
                rr = self.r_mode[m["id"]]
                k = rr.binomial(P["transfers_per_run"], m["prob"])
                dt_ = rr.uniform(0, T) if k else None
            elif b == "per_run":
                rr = self.r_mode[m["id"]]
                dt_ = rr.uniform(0, T) if rr.random() < m["prob"] else None
            else:
                dt_ = None
            if dt_ is not None and dt_ < T and (first is None or dt_ < first[0]):
                first = (max(dt_, 0.0), m)
        if first is None:
            yield env.timeout(T)
            self._state(t0, env.now, "growth run")
            self.op_min += T
            self.hot_min += T * hot_frac
            self.n["runs_completed"] += 1
            self.campaign_runs += 1
            self.archive += 1
            self.test_forest(env.now)
            return
        dt_, m = first
        if not m["aborts_run"]:
            # robot or indenter fault: the run finishes, the next start waits for the repair
            yield env.timeout(T)
            self._state(t0, env.now, "growth run")
            self.op_min += T
            self.hot_min += T * hot_frac
            self.n["runs_completed"] += 1
            self.archive += 1
            if m["stops"] == "indenter":
                self.indenter_fault(m, t0 + dt_)
                self.test_forest(env.now)
                return
            self.test_forest(env.now)
            yield from self.fault(m, t0 + dt_)
            return
        yield env.timeout(dt_)
        self._state(t0, env.now, "growth run (aborted by a fault)")
        self.op_min += dt_
        self.hot_min += dt_ * hot_frac
        self.n["runs_aborted"] += 1
        self.archive += 1  # the spoiled coupon goes back to the hotel to be discarded at the next swap
        yield from self.fault(m, env.now)

    def test_forest(self, t):
        if t < self.indenter_down_until:
            self.backlog += 1
            return
        self.tested += 1
        if self.backlog:
            k = min(self.backlog, self.P["indenter_catchup_per_run"])
            self.backlog -= k
            self.tested += k

    def indenter_fault(self, m, t):
        self.faults[m["id"]] += 1
        arr = self.response(t)
        lead = self.parts_delay(m, t)
        _, fin = self.S.work(max(arr, lead), self.r_mode[m["id"]].uniform(*m["repair_min"]))
        self._ptask(max(arr, lead), (m["repair_min"][0] + m["repair_min"][1]) / 2, f"repair: {m['name']}", m["skill"])
        self.indenter_down_until = max(self.indenter_down_until, fin)
        self.parts_usd[m["id"]] += self.r_mode[m["id"]].uniform(*m["parts_usd"])
        self._draw_next(m)

    def parts_delay(self, m, t):
        """When the part is in hand: now if a spare is on the shelf (then reorder it), else after the lead time."""
        if not m["needs_part"]:
            return t
        # spares that came back
        back = [x for x in self.spare_back[m["id"]] if x <= t]
        self.spare_back[m["id"]] = [x for x in self.spare_back[m["id"]] if x > t]
        self.spares[m["id"]] += len(back)
        lead = self.r_mode[m["id"]].uniform(*m["lead_days"]) * DAY
        if self.spares[m["id"]] > 0:
            self.spares[m["id"]] -= 1
            self.spare_back[m["id"]].append(t + lead)
            return t
        self.n["waited_for_part"] += 1
        return t + lead

    def check_idle_faults(self):
        """Calendar-based faults (power cuts, software hangs, false trips) that happened while the cell sat idle."""
        env = self.env
        t = env.now
        for m in self.P["faults"]:
            if m["basis"] != "cal_hours" or not m["aborts_run"]:
                continue
            tf = self.next_fail[m["id"]]
            if tf is not None and tf <= t:
                yield from self.fault(m, tf, idle=True)

    def fault(self, m, tf, idle=False):
        env, S = self.env, self.S
        self.faults[m["id"]] += 1
        t = env.now
        t_start_fault = t
        if self.r_mode[m["id"]].random() < m["auto_frac"]:
            end = max(tf, t) + m["auto_min"]
            if end > t:
                self._state(t, end, "automatic recovery")
                yield env.timeout(end - t)
                self.down_by_mode[m["id"]] += end - t
            self.n["auto_recoveries"] += 1
            self._draw_next(m)
            return
        pp = self.P["people"]
        if pp.get("remote_reset") and m.get("remote_ok") and not m["needs_part"]:
            # an on-call person sees the alarm and resets it over the network, at any hour
            arr = max(tf, t) + self.r_resp.uniform(*pp["remote_response_min"])
            wmin = self.r_resp.uniform(*pp["remote_work_min"])
            fin = arr + wmin
            self._state(t, arr, "waiting for a person (fault)")
            self._state(arr, fin, "repair by a person")
            self._ptask(arr, wmin, f"remote reset: {m['name']}", m["skill"], fin)
            if not self.S.is_staffed(arr):
                self.n["remote_resets_off_hours"] += 1
            yield env.timeout(fin - t)
            self.down_by_mode[m["id"]] += env.now - t_start_fault
            self._draw_next(m)
            return
        arr = self.response(tf)
        part = self.parts_delay(m, tf)
        start = max(arr, part)
        if start > t:
            if part > arr:
                self._state(t, max(arr, t), "waiting for a person (fault)")
                self._state(max(arr, t), start, "waiting for a part")
            else:
                self._state(t, start, "waiting for a person (fault)")
            yield env.timeout(start - t)
        if part > arr:  # a person must come back once the part arrives
            start = self.response(env.now)
            if start > env.now:
                self._state(env.now, start, "waiting for a person (fault)")
                yield env.timeout(start - env.now)
        rmin = self.r_mode[m["id"]].uniform(*m["repair_min"])
        s, fin = S.work(env.now, rmin)
        self._ptask(s, rmin, f"repair: {m['name']}", m["skill"], fin)
        if fin > env.now:
            self._state(env.now, fin, "repair by a person")
            yield env.timeout(fin - env.now)
        if m["after_min"] > 0:
            self._state(env.now, env.now + m["after_min"], "pump-down, bake and leak test after work")
            yield env.timeout(m["after_min"])
        self.down_by_mode[m["id"]] += env.now - t_start_fault
        self.parts_usd[m["id"]] += self.r_mode[m["id"]].uniform(*m["parts_usd"])
        self._draw_next(m)

    # --- planned maintenance ---------------------------------------------------------------------
    def due(self, k):
        st = self.mstate[k["id"]]
        b, iv = k["basis"], k["interval"]
        if b == "runs":
            return self.n["runs_completed"] + self.n["runs_aborted"] - st["last_runs"] >= iv
        if b == "op_hours":
            return (self.op_min - st["last_op"]) / HOUR >= iv
        if b == "hot_hours":
            return (self.hot_min - st["last_hot"]) / HOUR >= iv
        if b == "days":
            return (self.env.now - st["last_t"]) / DAY >= iv
        raise ValueError(b)

    def maintenance(self):
        env, S = self.env, self.S
        t = env.now
        for k in self.P["maintenance"]:
            if not self.due(k):
                continue
            if k["blocks"] == "none":
                # non-blocking: a person does it in staffed hours; count the time, reset the counter
                if S.is_staffed(t):
                    self._ptask(t, k["person_min"], f"maintenance: {k['task']}", k["skill"])
                    self._mark(k)
                continue
            if not S.is_staffed(t):
                continue  # deferred to the next staffed hour
            if S.window_end(t) - t < min(k["person_min"], 120):
                continue
            # blocking task, done now
            s, fin = S.work(t, k["person_min"])
            self._ptask(s, k["person_min"], f"maintenance: {k['task']}", k["skill"], fin)
            end = max(fin, t + k["cell_min"])
            self._state(t, end, "planned maintenance")
            yield env.timeout(max(end - t, 0.01))
            self._mark(k)
            self.parts_usd["maint:" + k["id"]] += self.r_maint.uniform(*k["parts_usd"])
            if k.get("leaktest_after"):
                self.need_leaktest = True
            return True
        return False

    def _mark(self, k):
        st = self.mstate[k["id"]]
        st["last_runs"] = self.n["runs_completed"] + self.n["runs_aborted"]
        st["last_op"] = self.op_min
        st["last_hot"] = self.hot_min
        st["last_t"] = self.env.now
        self.maint[k["id"]] += 1

    # ---------------------------------------------------------------------------------------------
    def results(self):
        total = self.T_end
        return dict(
            runs_started=self.n["runs_started"], runs_completed=self.n["runs_completed"],
            runs_aborted=self.n["runs_aborted"], forests_tested=self.tested, untested_backlog=self.backlog,
            state_h={k: v / HOUR for k, v in self.state_min.items()}, year_h=total / HOUR,
            person_h={k: v / HOUR for k, v in self.person.items()},
            person_h_skill={k: v / HOUR for k, v in self.person_skill.items()},
            counts=dict(self.n), faults=dict(self.faults), maintenance=dict(self.maint),
            gas_L=dict(self.gas_used), cylinders=dict(self.cyl_used),
            parts_usd=dict(self.parts_usd), coupons_left=self.coupons,
            down_h_by_mode={k: v / HOUR for k, v in self.down_by_mode.items()},
            op_h=self.op_min / HOUR, hot_h=self.hot_min / HOUR,
        )
