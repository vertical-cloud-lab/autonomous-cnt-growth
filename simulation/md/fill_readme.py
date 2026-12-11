#!/usr/bin/env python3
"""Copy the generated tables into README.md between their markers (run 8): the force-field screen,
the Zou 2012 test cases and H sites, and the reproduction check from bench/out/validation_table.md,
and the runner MD tables from runner/out/report_tables.md. Rerun after validation_table.py or
report_tables.py.

It also fills the numbers quoted in the README's text and in HANDOFF.md from runner/out/
(summary_runs.csv, summary_conditions.csv, arrhenius.json, dissolution_summary.json). A value goes
in as <!--v:name-->text<!--/v--> (the comments do not render), so a rerun replaces it; a first fill
replaces the placeholder in angle brackets.

    python fill_readme.py
"""
import csv
import json
import math
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent


def put(s, name, body):
    pat = re.compile(rf"(<!-- {name}:start -->\n).*?(<!-- {name}:end -->)", re.S)
    assert pat.search(s), name
    return pat.sub(lambda m: m[1] + body.strip() + "\n" + m[2], s)


def num(x, nd=2):
    """Number for prose: a real minus sign, and no '-0.00'."""
    t = f"{x:.{nd}f}"
    if float(t) == 0:
        t = f"{0:.{nd}f}"
    return t.replace("-", "\u2212")


def pct(lo, hi):
    a, b = round(100 * lo), round(100 * hi)
    return f"{a} %" if a == b else f"{a} to {b} %"


def rng(vals, nd=2, unit=""):
    lo, hi = min(vals), max(vals)
    t = num(lo, nd) if num(lo, nd) == num(hi, nd) else f"{num(lo, nd)} to {num(hi, nd)}"
    return t + unit


def words(n):
    return {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}.get(n, str(n))


def ea_text(a):
    lo, hi = a["Ea_p2.5_eV"], a["Ea_p97.5_eV"]
    t = f"{num(a['Ea_eV'])} eV (95 % interval {num(lo)} to {num(hi)} eV)"
    if lo <= 0 <= hi:
        t += ", zero within the seed spread"
    elif hi < 0:
        t += ", slightly negative"
    return t


def values():
    out = HERE / "runner" / "out"
    cond = list(csv.DictReader(open(out / "summary_conditions.csv")))
    runs = list(csv.DictReader(open(out / "summary_runs.csv")))
    arr = json.loads((out / "arrhenius.json").read_text())
    dis = json.loads((out / "dissolution_summary.json").read_text())
    f = lambda r, k: float(r[k])  # noqa: E731
    base = {int(r["T_K"]): r for r in cond if r["variant"] == "base"}
    Ts = sorted(base)
    A = [r for r in runs if r["variant"] == "base"]
    n_C0 = 56  # 28 C2H4 in every set-A run
    v = {}
    dev = [abs(f(r, k) - f(r, "T_K")) / f(r, "T_K") for r in runs for k in ("T_Fe_mean_K", "T_gas_mean_K")]
    v["Tdev"] = f"{math.ceil(1000 * max(dev)) / 10:.1f} %"
    by_n = {}
    for T in Ts:
        by_n.setdefault(int(base[T]["n_seeds"]), []).append(T)
    parts = [(f"{words(n)} seed{'s' if n > 1 else ''} at " + " and ".join(map(str, T_)) + " K") for n, T_ in sorted(by_n.items(), reverse=True)]
    v["seeds_text"] = " and ".join(parts) if len(parts) > 1 else parts[0].replace(" at ", " at each of ")
    v["f10"] = pct(min(f(base[T], "uptake_10ps_mean") * 10 / n_C0 for T in Ts), max(f(base[T], "uptake_10ps_mean") * 10 / n_C0 for T in Ts))
    v["fb60"] = pct(min(f(base[T], "f_C_bound_mean") for T in Ts), max(f(base[T], "f_C_bound_mean") for T in Ts))
    v["Ea_uptake"] = ea_text(arr["uptake_10ps"])
    for T in (Ts[0], Ts[-1]):
        r = base[T]
        sd = r.get("f_CH_broken_sd")
        v[f"fCH_{T}"] = f"{num(f(r, 'f_CH_broken_mean'))}" + (f" ± {num(float(sd))}" if sd not in ("", "None", None) else "") \
            + f" ({words(int(r['n_seeds']))} seed{'s' if int(r['n_seeds']) > 1 else ''})"
    v["Ea_CH"] = ea_text(arr["ch_scission"])
    short = lambda a: f"{num(a['Ea_eV'])} eV, 95 % interval {num(a['Ea_p2.5_eV'])} to {num(a['Ea_p97.5_eV'])}"  # noqa: E731
    v["Ea_up_s"] = short(arr["uptake_10ps"])
    v["Ea_CH_s"] = short(arr["ch_scission"])
    if arr.get("full_dehydrogenation"):
        v["Ea_bare_s"] = short(arr["full_dehydrogenation"])
    if arr.get("full_dehydrogenation"):
        v["Ea_bare"] = ea_text(arr["full_dehydrogenation"])
        dd = json.loads((out / "arrhenius_diff.json").read_text())
        d = (f"{num(dd['dEa_eV'])} eV (95 % interval {num(dd['p2.5_eV'])} to {num(dd['p97.5_eV'])} eV, "
             "resampling the same seeds for both rates)")
        if dd["p2.5_eV"] > 0:
            v["bare_sentence"] = (f"Stripping a carbon of all its H is more strongly activated: the count of bound C "
                                  f"with no H left gives {v['Ea_bare']}, {d} above C-H scission.")
        else:
            v["bare_sentence"] = (f"Stripping a carbon of all its H gives {v['Ea_bare']} (from the count of bound C with "
                                  f"no H left); its difference from C-H scission, {d}, is not resolved.")
    w = [k for k in runs[0] if k.startswith("H_on_Fe_")][0]
    v["H_on_Fe"] = rng([f(base[T], w + "_mean") for T in Ts], 0)
    dh2 = [f(r, "h2_release") * 57.5 for r in A]
    v["dH2"] = f"{num(min(dh2), 1)} and {'+' if max(dh2) > 0 else ''}{num(max(dh2), 1)}"
    hi = max(arr[k]["Ea_p97.5_eV"] for k in ("uptake_10ps", "ch_scission", "full_dehydrogenation") if arr.get(k))
    v["Ea_CH_hi"] = num(math.ceil(100 * hi) / 100)
    bt = dis["by_T"]
    v["depth"] = rng([r["depth_mean"] for r in bt.values()], 2)
    v["fcn6"] = pct(min(r["f_cn6_mean"] for r in bt.values()), max(r["f_cn6_mean"] for r in bt.values()))
    v["fsub"] = pct(min(r["f_sub_mean"] for r in bt.values()), max(r["f_sub_mean"] for r in bt.values()))
    tr = dis.get("trend_vs_T", {})
    nm = {"f_sub": "the subsurface fraction", "f_in05": "the fraction more than 0.5 Å inside",
          "f_cn6": "the fraction with six or more Fe neighbors", "depth": "the mean depth"}
    bits = []
    for k in ("f_sub", "f_in05", "f_cn6", "depth"):
        if k in tr:
            t = tr[k]
            sense = "shows no resolved trend" if t["p2.5"] <= 0 <= t["p97.5"] else ("falls" if t["slope_per_100K"] < 0 else "rises")
            if k == "depth" and sense != "shows no resolved trend":
                sense = "gets shallower" if t["slope_per_100K"] > 0 else "gets deeper"
            u = " Å" if k == "depth" else ""
            bits.append(f"{nm[k]} {sense} ({num(t['slope_per_100K'], 3)}{u} per 100 K, 95 % interval "
                        f"{num(t['p2.5'], 3)} to {num(t['p97.5'], 3)})")
    nD = sorted({r["n_seeds"] for r in bt.values()})
    v["D_trend"] = "; ".join(bits) + f" ({'/'.join(map(str, nD))} seeds per temperature)"
    size = [r for r in cond if r["variant"] == "R7.5"]
    if size:
        s7, b7 = size[0], next(r for r in cond if r["variant"] == "base" and r["T_K"] == size[0]["T_K"])
        def cmp(key, label, nd=2):
            m1, m0 = f(s7, key + "_mean"), f(b7, key + "_mean")
            e = math.hypot(*(float(r[key + "_sem"]) if r[key + "_sem"] not in ("", "None") else 0.0 for r in (s7, b7)))
            return label, f"{label} {num(m1, nd)} against {num(m0, nd)}", (abs(m1 - m0) <= 2 * e) if e > 0 else None
        items = [cmp("uptake_per_nm2_ps", "first-10-ps uptake (C per nm² per ps)"), cmp("f_C_bound", "fraction of C bound"),
                 cmp("f_CH_broken", "fraction of C-H bonds broken"), cmp("f_bound_C_bare", "bound C with no H")]
        outside = [lab for lab, _, ok in items if ok is False]
        ns = (f"{words(int(s7['n_seeds']))} seeds each" if s7["n_seeds"] == b7["n_seeds"]
              else f"{s7['n_seeds']} and {b7['n_seeds']} seeds")
        txt = (f"With the same gas per unit of particle surface ({ns}), Fe169 against Fe65: "
               + "; ".join(t for _, t, _ in items) + ". ")
        if not outside:
            txt += ("Every difference is within two standard errors of the seed means, so these measures do not depend on "
                    "particle size at this resolution.")
        else:
            txt += ("Outside two standard errors of the seed means: " + ", ".join(outside) + "; the rest are within.")
        lab, lt, lok = cmp("lindemann_50_60ps", "Lindemann index", 3)
        txt += (f" The particle itself differs: the {lt.replace('Lindemann index ', 'Lindemann index is ')} "
                + ("(outside two standard errors), so the larger particle is more ordered at this temperature."
                   if lok is False and f(s7, "lindemann_50_60ps_mean") < f(b7, "lindemann_50_60ps_mean") else
                   "(within two standard errors)." if lok else "."))
        v["size_text"] = txt.strip()
    n = {"A": len(A), "C": sum(r["variant"] == "R7.5" for r in runs), "D": sum(r["n_seeds"] for r in bt.values())}
    ps = sum(f(r, "production_ps") for r in runs)
    pending = []
    for d in sorted(out.glob("[ACD]_*")):
        dj = d / "done.json"
        rec = json.loads(dj.read_text()) if dj.exists() else {"placeholder": True}
        if rec.get("placeholder") or "running" in str(rec.get("skipped", "")):
            pending.append(d.name)
    head = ("runner results final for this run" if not pending else
            f"runner results partial ({len(pending)} runs still running or queued when this was written: {', '.join(pending)})")
    v["status"] = (f"{head}. {n['A']} temperature runs (set A), {n['C']} size runs (set C) and {n['D']} carbon-adatom "
                   f"runs (set D): {ps:.0f} ps of production MD in sets A and C and {40 * n['D']} ps in set D. "
                   "The supercomputer round (section 4) is ready to submit and has not run.")
    fd = arr.get("full_dehydrogenation") or {}
    v["ARRHENIUS_SUMMARY"] = (f"C-H scission {num(arr['ch_scission']['Ea_eV'])} eV, 95 % interval "
                              f"{num(arr['ch_scission']['Ea_p2.5_eV'])} to {num(arr['ch_scission']['Ea_p97.5_eV'])} eV; "
                              + (f"carbon stripped of all its H {num(fd['Ea_eV'])} eV, {num(fd['Ea_p2.5_eV'])} to "
                                 f"{num(fd['Ea_p97.5_eV'])} eV; " if fd else "") +
                              f"first-10-ps adsorption {num(arr['uptake_10ps']['Ea_eV'])} eV, "
                              f"{num(arr['uptake_10ps']['Ea_p2.5_eV'])} to {num(arr['uptake_10ps']['Ea_p97.5_eV'])} eV")
    v["MD_SQ01_SUMMARY"] = (f"the fast surface steps (C2H4 adsorption, C-H scission down to bare carbon, H moving onto the Fe) have apparent "
                            f"activation energies of 0 to {v['Ea_CH_hi']} eV, far below the 1.0 to 2.8 eV of forests, so they "
                            "do not limit growth. C-C scission and carbon dissolution do not happen within 100 ps at about 100 bar, "
                            "and bare C adatoms stay in the surface layer. The force field's C hop barrier in bcc Fe (at most "
                            "0.47 eV against 0.86 eV from DFT) biases any dissolution result, so the termination mechanism stays "
                            "with the instrument's own height and mass data (simulation/md/README.md, sections 3 and 5)")
    return v


def fill_values(s, v):
    for k, t in v.items():
        s = s.replace(f"\u27e8{k}\u27e9", f"<!--v:{k}-->{t}<!--/v-->")
        s = re.sub(rf"<!--v:{re.escape(k)}-->.*?<!--/v-->", lambda m: f"<!--v:{k}-->{t}<!--/v-->", s, flags=re.S)
    return s


def main():
    v = (HERE / "bench" / "out" / "validation_table.md").read_text()
    blocks = v.split("\n\n")
    screen = blocks[0]
    i_repro = next(i for i, b in enumerate(blocks) if b.startswith("Reproduction check"))
    i_zou = next(i for i, b in enumerate(blocks) if b.startswith("Zou et al. 2012 test cases"))
    repro = "\n\n".join(blocks[i_repro:i_zou])
    zou = "\n\n".join(blocks[i_zou + 1:])  # the intro sentence is already in the README
    s = (HERE / "README.md").read_text()
    s = put(s, "screen", screen)
    s = put(s, "zou", zou)
    s = put(s, "repro", repro)
    rt = HERE / "runner" / "out" / "report_tables.md"
    if rt.exists():
        s = put(s, "tables", rt.read_text())
    try:
        v = values()
    except FileNotFoundError as e:
        v = {}
        print("values not filled:", e)
    s = fill_values(s, v)
    (HERE / "README.md").write_text(s)
    h = HERE / "HANDOFF.md"
    h.write_text(fill_values(h.read_text(), v))
    left = sorted(set(re.findall("\u27e8(\\w+)\u27e9", s + h.read_text())))
    print("README.md tables and values updated" + (f"; placeholders left: {', '.join(left)}" if left else ""))


if __name__ == "__main__":
    main()
