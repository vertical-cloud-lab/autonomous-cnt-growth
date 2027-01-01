#!/usr/bin/env python3
"""Roll the subsystem BOMs up into one instrument BOM and cost it.

The subsystem BOMs stay the sources, because each one is checked against its own CAD model
(`--model-parts`) and assembly replay. This script writes, from them:

  bom/bom.csv   every line of every subsystem BOM, with a `module` column (generated: edit the
                subsystem file, then re-run this script)
  bom/cost.md   totals per module, cost per driving science question (SQ-01 to SQ-08, through
                requirements/requirements.yaml and each subsystem question's `refines`), the option
                lines, and the MRI budget scenarios from bom/budget.yaml against NSF 27-500's ranges

    python bom/rollup.py            # write both files
    python bom/rollup.py --check    # exit 1 if either file is stale or a check fails (check_all.py)

Checks (exit 1): an id used twice across the subsystem BOMs; a subsystem BOM whose columns differ;
a line whose traces_to names a requirement that does not exist; a scenario naming an unknown option.
A scenario may also name a reactor option (`option: C`): its lines (GC...) go in at the quantities their notes
give and the lines of today's cell they replace come out, as design/growth/options/bom_delta.py lists them
(low with low, high with high). Standard library plus PyYAML.
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import io
import re
import sys
from collections import defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SOURCES = [  # (module, path): one subsystem BOM each, in build order
    ("growth", "design/growth/bom.csv"),
    ("in-situ", "design/in-situ/bom.csv"),
    ("mechanical", "design/mechanical/bom.csv"),
    ("robotics", "design/robotics/bom.csv"),
    ("control", "control/bom-control.csv"),
    ("safety", "design/safety/bom.csv"),
    ("metrology", "metrology/bom.csv"),
    ("lab-layout", "design/lab-layout/bom.csv"),
    ("substrate", "design/substrate/sputter-module/bom.csv"),   # sputtered Fe on cleanroom Al2O3 (DEC-210); the
    # e-beam evaporator's BOM (design/substrate/bom.csv) stays as the superseded design's record, out of the roll-up
    ("shared-lock", "design/substrate/shared-lock/bom.csv"),   # the load lock the sputter chamber and the tube share
    # (DEC-214 option B, issue 119); its own BOM so that its model's parts list checks it
    ("electronics", "electronics/bom-electronics.csv"),
    ("fab", "fab/bom-fab.csv"),
    ("tools", "tools/bom-tools.csv"),
    ("consumables", "tools/bom-consumables.csv"),
]
# modules priced for running the instrument, not for building it: listed in their own section, kept out of the
# baseline parts total and the MRI scenarios (NSF 27-500 does not fund operation and maintenance)
OPERATING = {"consumables"}
DRIVING = [f"SQ-0{i}" for i in range(1, 9)]
ELSEWHERE = "Integration (issue 9"  # notes prefix of a qty-0 line counted in another BOM


def money(x: float) -> str:
    return f"${x:,.0f}"


def rng(lo: float, hi: float) -> str:
    return money(lo) if round(lo) == round(hi) else f"{money(lo)} to {money(hi)}"


def load_lines(errors: list[str]):
    cols, lines = None, []
    for module, rel in SOURCES:
        with open(ROOT / rel, newline="") as fh:
            rd = csv.DictReader(fh)
            if cols is None:
                cols = list(rd.fieldnames)
            elif list(rd.fieldnames) != cols:
                errors.append(f"{rel}: columns differ from {SOURCES[0][1]}")
            for r in rd:
                if not (r.get("id") or "").strip():
                    continue
                r["module"] = module
                lines.append(r)
    seen = {}
    for r in lines:
        if r["id"] in seen:
            errors.append(f"id {r['id']} is in both {seen[r['id']]} and {r['module']}")
        seen[r["id"]] = r["module"]
    return cols, lines


def num(v) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def cost(r, qty=None) -> tuple[float, float]:
    q = num(r["qty"]) if qty is None else qty
    return q * num(r["unit_low_usd"]), q * num(r["unit_high_usd"])


def option_delta(letter: str, by_id: dict, errors: list[str]) -> tuple[float, float, float, float]:
    """Parts added and removed by a reactor option, from design/growth/options/bom_delta.py's rules."""
    spec = importlib.util.spec_from_file_location("bom_delta", ROOT / "design/growth/options/bom_delta.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    a_lo = a_hi = r_lo = r_hi = 0.0
    for r in by_id.values():
        if r["module"] == "growth" and r["id"].startswith(f"G{letter}"):
            q = m.opt_qty(r, letter)
            if q > 0:
                lo, hi = cost(r, q)
                a_lo, a_hi = a_lo + lo, a_hi + hi
    for _, i, q, _ in m.REMOVE[letter]:
        if i not in by_id:
            errors.append(f"option {letter} removes {i}, which is not in the BOM")
            continue
        lo, hi = cost(by_id[i], num(by_id[i]["qty"]) if q is None else q)
        r_lo, r_hi = r_lo + lo, r_hi + hi
    return a_lo, a_hi, r_lo, r_hi


def scenario_totals(lines, budget, errors: list[str]) -> list[dict]:
    """Parts and request of each budget.yaml scenario (also read by design/substrate/sputter-module/build.py)."""
    lines = [r for r in lines if r["module"] not in OPERATING]
    base = [r for r in lines if num(r["qty"]) > 0 and r["status"] != "dropped"]
    by_id = {r["id"]: r for r in lines}
    tot_lo = sum(cost(r)[0] for r in base)
    tot_hi = sum(cost(r)[1] for r in base)
    pers_lo = sum(p["person_years"] * p["loaded_usd_per_year"][0] for p in budget["personnel"])
    pers_hi = sum(p["person_years"] * p["loaded_usd_per_year"][1] for p in budget["personnel"])
    tuit_lo = sum(p["person_years"] * p["loaded_usd_per_year"][0] * p.get("tuition_share", 0) for p in budget["personnel"])
    tuit_hi = sum(p["person_years"] * p["loaded_usd_per_year"][1] * p.get("tuition_share", 0) for p in budget["personnel"])
    od_lo, od_hi = budget["other_direct_usd"]
    rate = budget["indirect"]["rate"]
    fa_lo = rate * (pers_lo - tuit_lo + od_lo)
    fa_hi = rate * (pers_hi - tuit_hi + od_hi)
    out = []
    for sc in budget["scenarios"]:
        add_lo = add_hi = 0.0
        for oid in sc.get("add", []):
            if oid not in by_id:
                errors.append(f"budget.yaml scenario {sc['name']}: unknown option {oid}")
                continue
            lo, hi = cost(by_id[oid], 1)
            add_lo += lo
            add_hi += hi
        opt = None
        if sc.get("option"):
            opt = option_delta(sc["option"], by_id, errors)
            add_lo += opt[0] - opt[2]
            add_hi += opt[1] - opt[3]
        p_lo, p_hi = tot_lo + add_lo, tot_hi + add_hi
        out.append(dict(name=sc["name"], add=sc.get("add", []), option=sc.get("option"), option_delta=opt,
                        parts=(p_lo, p_hi), request=(p_lo + pers_lo + od_lo + fa_lo, p_hi + pers_hi + od_hi + fa_hi),
                        alt_hi=p_hi + pers_hi + od_hi + fa_hi + rate * p_hi, note=sc["note"]))
    return out


def write_bom(cols, lines) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols + ["module"], lineterminator="\n", extrasaction="ignore")
    w.writeheader()
    w.writerows(lines)
    return buf.getvalue()


def driving_map(errors: list[str]):
    qs = yaml.safe_load((ROOT / "requirements/questions.yaml").read_text()) or []
    refines = {q["id"]: (q.get("refines") or ([q["id"]] if q["id"] in DRIVING else [])) for q in qs}
    titles = {q["id"]: " ".join(str(q["question"]).split()) for q in qs}
    reqs = yaml.safe_load((ROOT / "requirements/requirements.yaml").read_text()) or []
    req_driving, req_enabling = {}, {}
    for r in reqs:
        d = []
        for sq in r.get("traces_to") or []:
            for x in refines.get(sq, []):
                if x not in d:
                    d.append(x)
        req_driving[r["id"]] = d
        req_enabling[r["id"]] = r.get("enabling")
    return titles, req_driving, req_enabling


def build_cost(lines, budget, errors: list[str]) -> str:
    titles, req_driving, req_enabling = driving_map(errors)
    operating = [r for r in lines if r["module"] in OPERATING and num(r["qty"]) > 0 and r["status"] != "dropped"]
    lines = [r for r in lines if r["module"] not in OPERATING]
    base = [r for r in lines if num(r["qty"]) > 0 and r["status"] != "dropped"]
    options = [r for r in lines if num(r["qty"]) == 0 and r["status"] != "dropped"
               and not r["notes"].startswith(ELSEWHERE) and (num(r["unit_low_usd"]) or num(r["unit_high_usd"]))]
    elsewhere = [r for r in lines if num(r["qty"]) == 0 and r["notes"].startswith(ELSEWHERE)]
    unpriced_opts = [r for r in lines if num(r["qty"]) == 0 and r["status"] != "dropped"
                     and not r["notes"].startswith(ELSEWHERE) and not (num(r["unit_low_usd"]) or num(r["unit_high_usd"]))]
    by_id = {r["id"]: r for r in lines}
    tot_lo = sum(cost(r)[0] for r in base)
    tot_hi = sum(cost(r)[1] for r in base)

    out = ["# Instrument cost roll-up", "",
           f"Generated by [`rollup.py`](rollup.py) from the {len(SOURCES)} subsystem BOMs; do not edit by hand. Every",
           "price carries its basis and date in its subsystem BOM, and most numbers are agent-proposed",
           "estimates or list prices, not quotes. Ranges are low to high.", "",
           f"**Baseline parts total: {rng(tot_lo, tot_hi)}** ({len(base)} lines with qty > 0, "
           f"{len({r['vendor'] for r in base})} vendors).", "",
           "## 1. By module", "",
           "| Module | Source BOM | Lines (qty > 0) | Parts, low to high | Share of high |",
           "|---|---|---|---|---|"]
    for module, rel in SOURCES:
        if module in OPERATING:
            continue
        rows = [r for r in base if r["module"] == module]
        lo = sum(cost(r)[0] for r in rows)
        hi = sum(cost(r)[1] for r in rows)
        out.append(f"| {module} | [`{rel}`](../{rel}) | {len(rows)} | {rng(lo, hi)} | {100 * hi / tot_hi:.0f} % |")
    out.append(f"| **total** | [`bom.csv`](bom.csv) | {len(base)} | **{rng(tot_lo, tot_hi)}** | 100 % |")

    basis = defaultdict(lambda: [0, 0.0])
    for r in base:
        b = r["price_basis"] or "(blank)"
        basis[b][0] += 1
        basis[b][1] += cost(r)[1]
    out += ["", "Price basis of the baseline lines (count, share of the high total): " + "; ".join(
        f"{b} {n} ({100 * v / tot_hi:.0f} %)" for b, (n, v) in sorted(basis.items(), key=lambda kv: -kv[1][1])) + "."]

    # ---- per driving question
    serves = defaultdict(lambda: [0.0, 0.0, 0])
    alloc = defaultdict(lambda: [0.0, 0.0])
    for r in base:
        refs = re.findall(r"REQ-\d{3}", r.get("traces_to", ""))
        for ref in refs:
            if ref not in req_driving:
                errors.append(f"{r['module']} {r['id']}: traces_to unknown requirement {ref}")
        d = []
        for ref in refs:
            for x in req_driving.get(ref, []):
                if x not in d:
                    d.append(x)
        lo, hi = cost(r)
        if d:
            for x in d:
                serves[x][0] += lo
                serves[x][1] += hi
                serves[x][2] += 1
                alloc[x][0] += lo / len(d)
                alloc[x][1] += hi / len(d)
        else:
            en = sorted({req_enabling.get(ref) or "untraced" for ref in refs}) or ["untraced"]
            key = "enabling only: " + ", ".join(en)
            alloc[key][0] += lo
            alloc[key][1] += hi
    out += ["", "## 2. By driving science question", "",
            "Each BOM line traces to requirements (`traces_to`), each requirement to science questions,",
            "and each subsystem question (SQ-31 and up) to the driving questions it `refines`",
            "([`requirements/questions.yaml`](../requirements/questions.yaml)). *Serves* counts a line's",
            "full cost under every driving question it serves, so the column does not add up; *allocated*",
            "splits each line equally between the questions it serves and adds up to the total. Lines whose",
            "requirements are all enabling (safety, facility, operation, proposal) are allocated to those.", "",
            "| Question | Lines | Serves, low to high | Allocated, low to high |", "|---|---|---|---|"]
    for q in DRIVING:
        s = serves.get(q, [0, 0, 0])
        a = alloc.get(q, [0, 0])
        t = titles.get(q, "")
        short = (t[:90] + "...") if len(t) > 90 else t
        out.append(f"| {q}: {short} | {s[2]} | {rng(s[0], s[1])} | {rng(a[0], a[1])} |")
    for k in sorted(k for k in alloc if k not in DRIVING):
        out.append(f"| {k} | | | {rng(*alloc[k])} |")
    a_lo = sum(v[0] for v in alloc.values())
    a_hi = sum(v[1] for v in alloc.values())
    out.append(f"| **total** | | | **{rng(a_lo, a_hi)}** |")

    # ---- operating consumables
    if operating:
        o_lo = sum(cost(r)[0] for r in operating)
        o_hi = sum(cost(r)[1] for r in operating)
        mods = sorted({r["module"] for r in operating})
        out += ["", "## 2a. Operating consumables (not in the baseline)", "",
                f"Priced for running the instrument, not building it: {len(operating)} lines in "
                + ", ".join(f"[`{rel}`](../{rel})" for m, rel in SOURCES if m in mods)
                + f", **{rng(o_lo, o_hi)}** for the first year. Kept out of the parts total and the MRI scenarios "
                "(NSF 27-500 does not fund operation and maintenance); the maintenance schedule that sets them is "
                "[`tools/maintenance.csv`](../tools/maintenance.csv)."]

    # ---- options
    out += ["", "## 3. Options (qty 0, not in the baseline)", "",
            "| Id | Module | Item | Price, low to high | Note |", "|---|---|---|---|---|"]
    for r in options:
        lo, hi = cost(r, 1)
        out.append(f"| {r['id']} | {r['module']} | {r['item']} | {rng(lo, hi)} | {r['notes'][:110].strip()} |")
    for r in unpriced_opts:
        out.append(f"| {r['id']} | {r['module']} | {r['item']} | not priced | {r['notes'][:110].strip()} |")
    if elsewhere:
        out += ["", "Counted in another BOM (qty 0 here, kept for the trace): " + ", ".join(
            f"{r['module']} {r['id']}" for r in elsewhere) + "."]

    # ---- MRI budget scenarios
    nsf = budget["nsf_27_500"]
    pers_lo = sum(p["person_years"] * p["loaded_usd_per_year"][0] for p in budget["personnel"])
    pers_hi = sum(p["person_years"] * p["loaded_usd_per_year"][1] for p in budget["personnel"])
    tuit_lo = sum(p["person_years"] * p["loaded_usd_per_year"][0] * p.get("tuition_share", 0) for p in budget["personnel"])
    tuit_hi = sum(p["person_years"] * p["loaded_usd_per_year"][1] * p.get("tuition_share", 0) for p in budget["personnel"])
    od_lo, od_hi = budget["other_direct_usd"]
    rate = budget["indirect"]["rate"]
    fa_lo = rate * (pers_lo - tuit_lo + od_lo)
    fa_hi = rate * (pers_hi - tuit_hi + od_hi)
    out += ["", "## 4. MRI budget scenarios against NSF 27-500", "",
            f"Inputs: [`budget.yaml`](budget.yaml). Development personnel {rng(pers_lo, pers_hi)} "
            f"({' + '.join(p['role'] for p in budget['personnel'])}; **placeholder rates, not BYU's**), "
            f"other direct costs {rng(od_lo, od_hi)}, indirect costs at {100 * rate:.1f} % "
            f"on personnel less tuition and other direct costs ({rng(fa_lo, fa_hi)}), parts exempt "
            "as fabricated equipment. SPO sets the rates and the base; Rob decides the request.", "",
            f"NSF 27-500 allows {money(nsf['min_usd'])} to {money(nsf['max_usd'])}; above "
            f"{money(nsf['impact_line_usd'])} the proposal must also show regional or national impact "
            "and concrete plans for external users.", "",
            "| Scenario | Parts | Request (parts + personnel + other + indirect) | If parts also carry indirect | Against the $1.4M line |",
            "|---|---|---|---|---|"]
    for t in scenario_totals(lines, budget, errors):
        (p_lo, p_hi), (req_lo, req_hi), alt_hi = t["parts"], t["request"], t["alt_hi"]
        line = nsf["impact_line_usd"]
        if req_hi < line:
            verdict = f"under by {money(line - req_hi)} at the high end"
        elif req_lo < line:
            verdict = f"straddles it (high end over by {money(req_hi - line)})"
        else:
            verdict = f"over by {money(req_lo - line)} at the low end"
        if req_lo < nsf["min_usd"] or req_hi > nsf["max_usd"]:
            verdict += "; OUTSIDE the $100,000 to $4 million range"
        adds = ", ".join(t["add"] + ([f"option {t['option']}"] if t["option"] else [])) or "none"
        out.append(f"| **{t['name']}** (adds {adds}) | {rng(p_lo, p_hi)} | {rng(req_lo, req_hi)} | up to {money(alt_hi)} | {verdict} |")
    for t in scenario_totals(lines, budget, []):
        if t["option_delta"]:
            a_lo, a_hi, r_lo, r_hi = t["option_delta"]
            out += ["", f"Option {t['option']} in **{t['name']}**: its lines add {rng(a_lo, a_hi)} and the lines of "
                    f"today's cell it replaces come out ({rng(r_lo, r_hi)}), a net {money(a_lo - r_lo)} to "
                    f"{money(a_hi - r_hi)} (low with low, high with high; "
                    "[`design/growth/options/bom-delta.md`](../design/growth/options/bom-delta.md) lists the lines)."]
            break
    out += ["", "Scenario notes:", ""]
    for sc in budget["scenarios"]:
        out.append(f"- **{sc['name']}:** {' '.join(sc['note'].split())}")
    out.append("")
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="exit 1 if bom/bom.csv or bom/cost.md is stale")
    a = ap.parse_args()
    errors: list[str] = []
    cols, lines = load_lines(errors)
    budget = yaml.safe_load((ROOT / "bom/budget.yaml").read_text())
    outputs = {ROOT / "bom/bom.csv": write_bom(cols, lines), ROOT / "bom/cost.md": build_cost(lines, budget, errors)}
    for e in errors:
        print("ERROR", e)
    stale = [p for p, text in outputs.items() if not p.exists() or p.read_text() != text]
    if a.check:
        for p in stale:
            print(f"ERROR {p.relative_to(ROOT)} is stale: run python bom/rollup.py")
        ok = not errors and not stale
    else:
        for p, text in outputs.items():
            p.write_text(text)
        ok = not errors
    n = len(lines)
    print(f"{n} lines from {len(SOURCES)} subsystem BOMs; {len(errors)} errors"
          + (f"; stale: {', '.join(str(p.relative_to(ROOT)) for p in stale)}" if a.check and stale else ""))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
