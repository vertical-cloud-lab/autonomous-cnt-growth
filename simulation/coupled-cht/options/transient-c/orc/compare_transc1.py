#!/usr/bin/env python3
"""Option C's transients, the runner's explicit runs against ORC's implicit reruns (transc1): the brief's step 6 table.

    python options/transient-c/orc/compare_transc1.py

Reads the runner's post-step outputs (out/coupled/, out/stress/, out/unload/) and ORC's
(orc/results/transc1/out/..., brought back by issue 84's ORC session 51214969545), and writes
orc/results/transc1/compare/compare.json and compare.md:

- each runner case against its ORC rerun: the coupon's time to come within 2 K (and 5 K) of the steady start after a
  cold load, the window flat's lowest outer temperature and its peak tension during the load, the switch's coupon step,
  the cool-down's time to 300 °C, the heat-up's time to come within 2 K of steady;
- ORC's checks against ORC's own base run: 1 s and 4 s windows and explicit coupling (the runner's scheme) against
  serial-implicit 2 s windows, the BYU-style switch, the 10 °C/min heat-up and the medium-mesh steady start, against
  the brief's question: does any answer move by more than 2 K or 0.3 MPa?

Settling times are interpolated between samples (the runner sampled every 4 s, ORC every 2 s, and post_c.py's own
settle_time takes the first sample after the last one outside the band), so they differ from the JSONs' values by up
to one sample.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent          # options/transient-c/orc
TC = HERE.parent
RUN = TC / "out"
ORC = HERE / "results" / "transc1"
OUT = ORC / "compare"
POINTS = ["center", "low", "high725", "high775"]
LABEL = {"center": "center (1,500 sccm, 750 °C)", "low": "1,000 sccm, 650 °C preheat",
         "high725": "1,700 sccm, 725 °C", "high775": "1,700 sccm, 775 °C"}
SAME_K, SAME_MPA = 2.0, 0.3                     # the brief's step 8 thresholds


def csv(kind: str, name: str) -> pd.DataFrame | None:
    p = (RUN if kind == "runner" else ORC / "out") / "coupled" / f"{name}.csv"
    return pd.read_csv(p) if p.exists() else None


def js(kind: str, sub: str, name: str) -> dict | None:
    p = (RUN if kind == "runner" else ORC / "out") / sub / f"{name}.json"
    return json.loads(p.read_text()) if p.exists() else None


def settle(t, v, target, tol):
    """Interpolated time after which v stays within tol of target (None if it ends outside)."""
    t, d = np.asarray(t, float), np.abs(np.asarray(v, float) - target) - tol
    if d[-1] > 0:
        return None
    bad = np.where(d > 0)[0]
    if not len(bad):
        return float(t[0])
    i = bad[-1]
    return float(t[i] + (t[i + 1] - t[i]) * d[i] / (d[i] - d[i + 1]))


def cross_down(t, v, level):
    """Interpolated first time v falls to level."""
    t, v = np.asarray(t, float), np.asarray(v, float)
    i = np.where(v <= level)[0]
    if not len(i):
        return None
    i = i[0]
    if i == 0:
        return float(t[0])
    return float(t[i - 1] + (t[i] - t[i - 1]) * (v[i - 1] - level) / (v[i - 1] - v[i]))


def at(t, v, when):
    return float(np.interp(when, np.asarray(t, float), np.asarray(v, float)))


def r(x, n=1):
    return None if x is None else round(float(x), n)


def stress_peaks(kind: str, name: str) -> dict:
    s = js(kind, "stress", name)
    if not s:
        return {}
    out = {}
    tube = [(x["window_flat_max_principal_MPa"], x["t_s"]) for x in s["rows"] if x["part"] == "TUBE"]
    if tube:
        out["window_flat_MPa"] = max(tube)[0]
        out["window_flat_at_s"] = max(tube)[1]
        out["window_flat_t0_MPa"] = min(tube, key=lambda a: a[1])[0]
        out["times_s"] = sorted({x["t_s"] for x in s["rows"]})
        common = {60.0: None, 120.0: None, 300.0: None}
        for mpa, t in tube:
            if t in common:
                common[t] = mpa
        out["window_flat_by_time"] = {str(int(t)): v for t, v in sorted(tube, key=lambda a: a[1])}
    for part in ("SLED", "CARRIER", "COUPON"):
        rows = [(x["max_principal_MPa"], x["t_s"]) for x in s["rows"] if x["part"] == part]
        if rows:
            out[f"{part.lower()}_MPa"], out[f"{part.lower()}_at_s"] = max(rows)
    return out


def load_row(kind: str, point: str, warm: bool = False) -> dict | None:
    pre = "" if kind == "runner" else "orc_"
    name = f"{pre}tc_load{'warm' if warm else ''}_{point}"
    df, sm = csv(kind, name), js(kind, "coupled", name)
    ref_js = js(kind, "coupled", f"{pre}tc_s_pre_{point}")
    if df is None or ref_js is None:
        return None
    ref = ref_js["final"]["coupon_center_C"]
    t, cc = df.t_s.values, df.coupon_center_C.values
    i = int(np.argmin(df.window_out_min_C.values))
    out = dict(name=name, t_end_s=float(t[-1]), dt_s=float(np.median(np.diff(t))),
               coupon_steady_start_C=r(ref, 2),
               within_2K_min=r(None if (x := settle(t, cc, ref, 2.0)) is None else x / 60, 2),
               within_5K_min=r(None if (x := settle(t, cc, ref, 5.0)) is None else x / 60, 2),
               coupon_at_60s_C=r(at(t, cc, 60.0)), coupon_at_end_C=r(cc[-1], 2),
               window_out_min_C=r(df.window_out_min_C.values[i]), window_out_min_at_s=float(t[i]),
               window_out_start_C=r(ref_js["final"]["window_out_min_C"]),
               coupling=sm.get("coupling") if sm else None)
    out["window_dip_K"] = r(out["window_out_start_C"] - out["window_out_min_C"])
    out["stress"] = stress_peaks(kind, name)
    return out


def switch_row(kind: str, point: str, suffix: str = "") -> dict | None:
    pre = "" if kind == "runner" else "orc_"
    name = f"{pre}tc_switch_{point}{suffix}"
    df, sm = csv(kind, name), js(kind, "coupled", name)
    if df is None:
        return None
    t, cc = df.t_s.values, df.coupon_center_C.values
    c0 = sm["first"]["coupon_center_C"] if sm else cc[0]
    # the coupon before the switch: the steady start's (the switch run starts from it)
    ref_js = js(kind, "coupled", f"{pre}tc_s_{'byu' if suffix else 'pre'}_{point}")
    before = ref_js["final"]["coupon_center_C"] if ref_js else c0
    return dict(name=name, coupon_before_C=r(before, 2), coupon_after_C=r(cc[-1], 2), step_K=r(cc[-1] - before, 2),
                within_1K_of_end_s=r(settle(t, cc, cc[-1], 1.0), 0), window_out_change_K=r(
                    df.window_out_min_C.values[-1] - (ref_js["final"]["window_out_min_C"] if ref_js else
                                                       df.window_out_min_C.values[0]), 2),
                coupling=sm.get("coupling") if sm else None)


def cool_row(kind: str, point: str) -> dict | None:
    pre = "" if kind == "runner" else "orc_"
    name = f"{pre}tc_cool_{point}"
    df, sm = csv(kind, name), js(kind, "coupled", name)
    if df is None:
        return None
    t, cc = df.t_s.values, df.coupon_center_C.values
    return dict(name=name, coupon_start_C=r(sm["first"]["coupon_center_C"] if sm else cc[0]),
                below_300C_min=r(None if (x := cross_down(t, cc, 300.0)) is None else x / 60, 2),
                at_3600s_C=r(at(t, cc, 3600.0)) if t[-1] >= 3600 else None, t_end_s=float(t[-1]),
                coupon_end_C=r(cc[-1]), stress=stress_peaks(kind, name), coupling=sm.get("coupling") if sm else None)


def heatup_row(kind: str, point: str, suffix: str = "") -> dict | None:
    pre = "" if kind == "runner" else "orc_"
    name = f"{pre}tc_heatup_{point}{suffix}"
    df, sm = csv(kind, name), js(kind, "coupled", name)
    ref_js = js(kind, "coupled", f"{pre}tc_s_pre_{point}")
    if df is None or ref_js is None:
        return None
    t, cc = df.t_s.values, df.coupon_center_C.values
    ref = ref_js["final"]["coupon_center_C"]
    over = float(np.max(cc - ref))
    return dict(name=name, t_end_s=float(t[-1]), coupon_steady_start_C=r(ref, 2),
                within_2K_min=r(None if (x := settle(t, cc, ref, 2.0)) is None else x / 60, 2),
                within_5K_min=r(None if (x := settle(t, cc, ref, 5.0)) is None else x / 60, 2),
                coupon_end_C=r(cc[-1], 2), overshoot_K=r(over, 2), spread_max_K=r(df.coupon_spread_K.max(), 2),
                stress=stress_peaks(kind, name), coupling=sm.get("coupling") if sm else None)


def history_diff(a: pd.DataFrame, b: pd.DataFrame, col: str, after: float = 0.0) -> dict:
    """max |a - b| of a column over the times both cover (b interpolated onto a's times), and where."""
    t = a.t_s.values
    m = (t >= max(after, b.t_s.min())) & (t <= b.t_s.max())
    d = a[col].values[m] - np.interp(t[m], b.t_s.values, b[col].values)
    if not len(d):
        return {}
    i = int(np.argmax(np.abs(d)))
    return dict(max_abs_K=r(abs(d[i]), 2), at_s=float(t[m][i]), signed_K=r(d[i], 2), over_s=[float(t[m][0]),
                                                                                              float(t[m][-1])])


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    res = {"note": __doc__.split("\n\n")[0], "points": {}, "checks": {}, "new": {}}
    for p in POINTS:
        res["points"][p] = {
            "load": {"runner": load_row("runner", p), "orc": load_row("orc", p)},
            "switch": {"runner": switch_row("runner", p), "orc": switch_row("orc", p)},
            "cool": {"runner": cool_row("runner", p), "orc": cool_row("orc", p)},
            "heatup": {"runner": heatup_row("runner", p), "orc": heatup_row("orc", p)},
            "loadwarm": {"orc": load_row("orc", p, warm=True)},
        }
    base = csv("orc", "orc_tc_load_center")
    run_base = csv("runner", "tc_load_center")
    for chk in ("w1", "w4", "explicit"):
        df = csv("orc", f"orc_tc_load_center_{chk}")
        row = load_row("orc", "center")
        if df is None:
            continue
        name = f"orc_tc_load_center_{chk}"
        sm = js("orc", "coupled", name)
        ref = row["coupon_steady_start_C"]
        t, cc = df.t_s.values, df.coupon_center_C.values
        res["checks"][chk] = dict(
            name=name, t_end_s=float(t[-1]), dt_s=float(np.median(np.diff(t))), coupling=sm.get("coupling") if sm else None,
            within_2K_min=r(None if (x := settle(t, cc, ref, 2.0)) is None else x / 60, 2),
            window_out_min_C=r(df.window_out_min_C.min()),
            coupon_vs_base=history_diff(df, base, "coupon_center_C"),
            coupon_vs_base_after_40s=history_diff(df, base, "coupon_center_C", 40.0),
            window_min_vs_base=history_diff(df, base, "window_out_min_C"),
            coupon_vs_runner=history_diff(df, run_base, "coupon_center_C"))
    res["checks"]["orc_vs_runner_load_center"] = dict(
        coupon=history_diff(base, run_base, "coupon_center_C"),
        coupon_after_40s=history_diff(base, run_base, "coupon_center_C", 40.0),
        window_min=history_diff(base, run_base, "window_out_min_C"))
    res["checks"]["switch_byu"] = switch_row("orc", "center", "_byu")
    res["checks"]["heatup_r10"] = heatup_row("orc", "center", "_r10")
    med, coarse = js("orc", "coupled", "orc_tc_s_pre_center_medium"), js("orc", "coupled", "orc_tc_s_pre_center")
    if med and coarse:
        dm, dc = csv("orc", "orc_tc_s_pre_center_medium"), csv("orc", "orc_tc_s_pre_center")
        res["checks"]["medium_steady_start"] = dict(
            windows_done=med.get("coupling", {}).get("windows"), t_end_s=float(dm.t_s.values[-1]),
            coupon_medium_C=r(dm.coupon_center_C.values[-1], 2),
            coupon_coarse_same_time_C=r(at(dc.t_s.values, dc.coupon_center_C.values, dm.t_s.values[-1]), 2),
            coupon_coarse_final_C=r(coarse["final"]["coupon_center_C"], 2))
    ow = {}
    for p in POINTS:
        two = csv("orc", f"orc_tc_load_{p}")
        for mode in ("frozen", "radiation"):
            df = csv("orc", f"orc_tc_load_{p}_ow_{mode}")
            if df is None or two is None:
                continue
            ref = load_row("orc", p)["coupon_steady_start_C"]
            t, cc = df.t_s.values, df.coupon_center_C.values
            ow[f"{p}_{mode}"] = dict(within_2K_min=r(None if (x := settle(t, cc, ref, 2.0)) is None else x / 60, 2),
                                     coupon_vs_two_way=history_diff(df, two, "coupon_center_C"),
                                     window_min_vs_two_way=history_diff(df, two, "window_out_min_C"))
    res["checks"]["oneway"] = ow
    (OUT / "compare.json").write_text(json.dumps(res, indent=1) + "\n")
    (OUT / "compare.md").write_text(markdown(res))
    print((OUT / "compare.md").read_text())
    return 0


def f(x, unit="", n=None):
    if x is None:
        return "–"
    if n is not None:
        x = round(x, n)
    return f"{x:,}{unit}" if isinstance(x, int) else f"{x:,.{n if n is not None else 1}f}{unit}"


def markdown(res: dict) -> str:
    L = ["# transc1 against the runner's transients", "",
         "Written by `orc/compare_transc1.py` from the runner's `out/` and ORC's `orc/results/transc1/out/`. Settling "
         "times are interpolated between samples. Runner: explicit coupling, 4 s windows for the loads and the switch, "
         "20 s and 30 s for the heat-up and cool-down. ORC: serial-implicit (IQN-ILS), 2 s windows for the loads and the "
         "switch, 10 s and 20 s for the heat-up and cool-down, 4,000 rays.", "",
         "## Cold carrier into the hot zone", "",
         "| Point | Within 2 K of steady (min), runner / ORC | Window flat's lowest outer temperature (°C), runner / ORC "
         "| Window flat's peak tension (MPa), runner / ORC | Sled peak (MPa), runner / ORC | ORC iterations per window, "
         "max (not converged) |", "|---|---|---|---|---|---|"]
    for p, d in res["points"].items():
        a, b = d["load"]["runner"] or {}, d["load"]["orc"] or {}
        sa, sb = a.get("stress", {}), b.get("stress", {})
        cp = b.get("coupling") or {}
        L.append(f"| {LABEL[p]} | {f(a.get('within_2K_min'), n=2)} / {f(b.get('within_2K_min'), n=2)} | "
                 f"{f(a.get('window_out_min_C'))} at {f(a.get('window_out_min_at_s'), ' s', 0)} / "
                 f"{f(b.get('window_out_min_C'))} at {f(b.get('window_out_min_at_s'), ' s', 0)} | "
                 f"{f(sa.get('window_flat_MPa'), n=2)} at {f(sa.get('window_flat_at_s'), ' s', 0)} / "
                 f"{f(sb.get('window_flat_MPa'), n=2)} at {f(sb.get('window_flat_at_s'), ' s', 0)} | "
                 f"{f(sa.get('sled_MPa'), n=2)} / {f(sb.get('sled_MPa'), n=2)} | "
                 f"{cp.get('max_per_window', '–')} ({cp.get('not_converged', '–')}) |")
    L += ["", "## Warm carrier (ORC only; the runner did not run it)", "",
          "| Point | Within 2 K of steady (min) | Window flat's lowest outer temperature (°C) | Window flat's peak "
          "tension (MPa) | Sled peak (MPa) |", "|---|---|---|---|---|"]
    for p, d in res["points"].items():
        b = d["loadwarm"]["orc"] or {}
        sb = b.get("stress", {})
        L.append(f"| {LABEL[p]} | {f(b.get('within_2K_min'), n=2)} | {f(b.get('window_out_min_C'))} | "
                 f"{f(sb.get('window_flat_MPa'), n=2)} | {f(sb.get('sled_MPa'), n=2)} |")
    L += ["", "## Gas switch, cool-down and heat-up", "",
          "| Point | Switch: coupon step (K), runner / ORC | Cool-down: below 300 °C (min), runner / ORC | Heat-up: "
          "within 2 K of steady (min), runner / ORC | Heat-up overshoot (K), runner / ORC |", "|---|---|---|---|---|"]
    for p, d in res["points"].items():
        sa, sb = d["switch"]["runner"] or {}, d["switch"]["orc"] or {}
        ca, cb = d["cool"]["runner"] or {}, d["cool"]["orc"] or {}
        ha, hb = d["heatup"]["runner"] or {}, d["heatup"]["orc"] or {}
        L.append(f"| {LABEL[p]} | {f(sa.get('step_K'), n=2)} / {f(sb.get('step_K'), n=2)} | "
                 f"{f(ca.get('below_300C_min'), n=2)} / {f(cb.get('below_300C_min'), n=2)} | "
                 f"{f(ha.get('within_2K_min'), n=2)} / {f(hb.get('within_2K_min'), n=2)} | "
                 f"{f(ha.get('overshoot_K'), n=2)} / {f(hb.get('overshoot_K'), n=2)} |")
    c = res["checks"]
    L += ["", "## Checks at the center's cold load (against ORC's implicit 2 s run)", "",
          "| Run | Window | Ran to (s) | Within 2 K (min) | Coupon, largest difference (K, at s) | after 40 s | Window "
          "flat's lowest, largest difference (K) |", "|---|---|---|---|---|---|---|"]
    for k, lab in (("w1", "implicit, 1 s"), ("w4", "implicit, 4 s"), ("explicit", "explicit, 4 s (the runner's scheme)")):
        x = c.get(k)
        if not x:
            continue
        cv, ca, wv = x["coupon_vs_base"], x["coupon_vs_base_after_40s"], x["window_min_vs_base"]
        L.append(f"| `{x['name']}` | {lab} | {f(x['t_end_s'], n=0)} | {f(x['within_2K_min'], n=2)} | "
                 f"{f(cv.get('signed_K'), n=2)} at {f(cv.get('at_s'), n=0)} | {f(ca.get('signed_K'), n=2)} at "
                 f"{f(ca.get('at_s'), n=0)} | {f(wv.get('signed_K'), n=2)} |")
    x = c["orc_vs_runner_load_center"]
    L.append(f"| runner `tc_load_center` (ORC minus runner) | explicit, 4 s | 480 | – | "
             f"{f(x['coupon'].get('signed_K'), n=2)} at {f(x['coupon'].get('at_s'), n=0)} | "
             f"{f(x['coupon_after_40s'].get('signed_K'), n=2)} at {f(x['coupon_after_40s'].get('at_s'), n=0)} | "
             f"{f(x['window_min'].get('signed_K'), n=2)} |")
    e = (c.get("explicit") or {}).get("coupon_vs_runner") or {}
    if e:
        L += ["", f"ORC's explicit 4 s run against the runner's (the same scheme, ORC's 4,000 rays): the coupon's largest "
                  f"difference is {f(e.get('signed_K'), ' K', 2)}, at {f(e.get('at_s'), ' s', 0)}. So the first seconds' "
                  "difference between the runner and ORC's base run is the coupling scheme, not the rest of the setup."]
    if c.get("oneway"):
        L += ["", "## One-way against two-way (ORC's cold loads)", "",
              "| Run | Within 2 K (min) | Coupon, largest difference from two-way (K, at s) | Window flat's lowest, "
              "largest difference (K) |", "|---|---|---|---|"]
        for k, x in c["oneway"].items():
            cv, wv = x["coupon_vs_two_way"], x["window_min_vs_two_way"]
            L.append(f"| {k} | {f(x['within_2K_min'], n=2)} | {f(cv.get('signed_K'), n=2)} at {f(cv.get('at_s'), n=0)} "
                     f"| {f(wv.get('signed_K'), n=2)} |")
    L += ["", "## Other checks", ""]
    sb = c.get("switch_byu") or {}
    L.append(f"- BYU-style switch (hydrogen alone first, `{sb.get('name')}`): coupon step {f(sb.get('step_K'), ' K', 2)}, "
             f"from {f(sb.get('coupon_before_C'), ' °C', 2)}.")
    h = c.get("heatup_r10") or {}
    L.append(f"- Heat-up at 10 °C/min (`{h.get('name')}`): within 2 K of steady at {f(h.get('within_2K_min'), ' min', 2)}, "
             f"overshoot {f(h.get('overshoot_K'), ' K', 2)}.")
    m = c.get("medium_steady_start")
    if m:
        L.append(f"- Medium-mesh steady start: {m['windows_done']} of 40 windows before the 4 h limit (to {f(m['t_end_s'], ' s', 0)}): "
                 f"coupon {f(m['coupon_medium_C'], ' °C', 2)} against the coarse run's {f(m['coupon_coarse_same_time_C'], ' °C', 2)} "
                 f"at the same time ({f(m['coupon_coarse_final_C'], ' °C', 2)} at its end).")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    raise SystemExit(main())
