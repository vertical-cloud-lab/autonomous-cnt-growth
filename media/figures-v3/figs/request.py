"""The MRI request, low to high, for each budget option (bom/cost.md section 4 at main), against the $1.4M
line of NSF 27-500.

Replots charts.py `request` (PR 65, scenes 14 and 17). Each request is recomputed here the way bom/rollup.py
does it, from bom/bom.csv and bom/budget.yaml at main (parts + personnel + other direct + indirect on personnel
less tuition and other direct), and checked against the section 4 table. The line is not a limit: NSF 27-500
allows $100,000 to $4 million, and above $1.4 million it asks for the instrument's regional or national impact
and concrete plans for external users (V.A.b; proposal/solicitation.md at main, budget.yaml `impact_line_usd`).

    python figs/request.py
"""
import csv
import io
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import style as S  # noqa: E402
from sources import MAIN  # noqa: E402

BOM = "bom/bom.csv"
BUDGET = "bom/budget.yaml"
COST = "bom/cost.md"
SOL = "proposal/solicitation.md"
DATA = Path(__file__).resolve().parents[1] / "data" / "request.csv"
LABELS = {"Baseline": "baseline", "Science case": "science case",
          "Science case + in-situ Raman": "+ in-situ Raman",
          "Commercial indenter route": "+ commercial indenter"}


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def money(s):
    return float(s.replace("$", "").replace(",", ""))


def recompute():
    lines = list(csv.DictReader(io.StringIO(S.git_show(MAIN, BOM).decode())))
    b = yaml.safe_load(S.git_show(MAIN, BUDGET))
    base = [r for r in lines if num(r["qty"]) > 0 and r["status"] != "dropped"]
    by_id = {r["id"]: r for r in lines}
    p_lo = sum(num(r["qty"]) * num(r["unit_low_usd"]) for r in base)
    p_hi = sum(num(r["qty"]) * num(r["unit_high_usd"]) for r in base)
    pers = [sum(p["person_years"] * p["loaded_usd_per_year"][i] for p in b["personnel"]) for i in (0, 1)]
    tuit = [sum(p["person_years"] * p["loaded_usd_per_year"][i] * p.get("tuition_share", 0)
                for p in b["personnel"]) for i in (0, 1)]
    od = b["other_direct_usd"]
    rate = b["indirect"]["rate"]
    fa = [rate * (pers[i] - tuit[i] + od[i]) for i in (0, 1)]
    out = []
    for sc in b["scenarios"]:
        add = [sum(num(by_id[o]["unit_low_usd"]) for o in sc["add"]),
               sum(num(by_id[o]["unit_high_usd"]) for o in sc["add"])]
        parts = [p_lo + add[0], p_hi + add[1]]
        req = [parts[i] + pers[i] + od[i] + fa[i] for i in (0, 1)]
        out.append((sc["name"], parts, req))
    md = S.git_show(MAIN, COST).decode().split("## 4. MRI budget scenarios", 1)[1]
    for name, parts, req in out:
        m = re.search(r"^\| \*\*" + re.escape(name) + r"\*\* \(adds [^)]*\) \| (\$[\d,]+) to (\$[\d,]+) \| "
                      r"(\$[\d,]+) to (\$[\d,]+) \|", md, flags=re.M)
        got = [money(x) for x in m.groups()]
        assert all(abs(a - c) <= 1 for a, c in zip(parts + req, got)), (name, parts, req, got)
    nsf = b["nsf_27_500"]
    sol = S.git_show(MAIN, SOL).decode()
    assert "a request over $1.4 million" in sol and "regional or national level" in sol
    assert nsf["impact_line_usd"] == 1_400_000 and nsf["max_usd"] == 4_000_000
    return out, nsf, dict(personnel=pers, tuition=tuit, other_direct=od, indirect=fa, rate=rate)


def main():
    rows, nsf, inputs = recompute()
    line = nsf["impact_line_usd"] / 1e6
    sci = [r for r in rows if r[0] == "Science case"][0][2]
    title = (f"The science-case request is ${sci[0] / 1e6:.2f}M to ${sci[1] / 1e6:.2f}M, "
             f"below NSF's ${line:.1f}M line")
    fig, ax = S.frame(title, tag="REAL, bom/cost.md (2026-12-10), placeholder personnel rates",
                      rect=(0.30, 0.20, 0.64, 0.50))
    for t in fig.texts:
        t.set_parse_math(False)
    n = len(rows)
    for i, (name, _, (lo, hi)) in enumerate(rows):
        y = n - 1 - i
        dark, light = (S.EMPH, S.EMPH_LIGHT) if name == "Science case" else (S.GRAY, S.LIGHT)
        ax.barh(y, lo / 1e6, color=dark, height=0.62, zorder=2)
        ax.barh(y, (hi - lo) / 1e6, left=lo / 1e6, color=light, height=0.62, zorder=2)
        ax.text(hi / 1e6 + 0.04, y, f"${lo / 1e6:.2f}M to ${hi / 1e6:.2f}M", va="center", ha="left",
                fontsize=S.TEXT, color=S.EMPH if name == "Science case" else S.DARK, parse_math=False,
                zorder=3, bbox=dict(fc="white", ec="none", pad=4))
    ax.set_xlim(0, 2.4)
    ax.set_ylim(-0.6, n - 0.4)
    ax.axvline(line, color=S.DARK, ls=(0, (6, 4)), lw=S.LW_REF, zorder=1)
    ax.text(line, n - 0.25, f"${line:.1f}M: above it, NSF asks for\nregional or national impact",
            ha="center", va="bottom", fontsize=S.TEXT, color=S.DARK, linespacing=1.1, parse_math=False)
    ax.set_yticks(range(n - 1, -1, -1), [LABELS[r[0]] for r in rows])
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.set_xticks([0, 0.5, 1.0, 1.5, 2.0])
    ax.set_xticklabels(["0", "0.5", "1.0", "1.5", "2.0"])
    ax.set_xlabel("MRI request, low to high (million US dollars)", labelpad=12)

    DATA.parent.mkdir(parents=True, exist_ok=True)
    with DATA.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["scenario", "parts_low_usd", "parts_high_usd", "request_low_usd", "request_high_usd"])
        for name, parts, req in rows:
            w.writerow([name, f"{parts[0]:.0f}", f"{parts[1]:.0f}", f"{req[0]:.0f}", f"{req[1]:.0f}"])

    S.save(fig, "request",
           sources=[dict(commit=MAIN, path=BOM, what="baseline lines and the option lines C20, C22, M90"),
                    dict(commit=MAIN, path=BUDGET, what="scenarios, personnel (placeholder rates), other direct, "
                         "indirect 51.5 %, nsf_27_500"),
                    dict(commit=MAIN, path=COST, what="section 4 table, checked against the recomputation"),
                    dict(commit=MAIN, path=SOL, what="item 3: over $1.4 million, regional or national impact and "
                         "external-user plans (NSF 27-500 V.A.b); range $100,000 to $4 million (V.A.c)")],
           numbers=dict(request_usd={r[0]: [round(r[2][0]), round(r[2][1])] for r in rows},
                        parts_usd={r[0]: [round(r[1][0]), round(r[1][1])] for r in rows},
                        impact_line_usd=nsf["impact_line_usd"], nsf_range_usd=[nsf["min_usd"], nsf["max_usd"]],
                        inputs={k: v for k, v in inputs.items()}),
           replaces="PR 65 charts.py `request`", scene="14, 17",
           notes="The $1.4M line is not NSF's limit (NSF 27-500 allows $0.1M to $4M); above it the proposal must "
                 "also address regional or national impact and external access, and reviewers judge it. All "
                 "four options are inside the $0.1M to $4M range. Personnel rates are placeholders, not BYU's; "
                 "parts are taken as exempt from indirect costs. Data: data/request.csv.")


if __name__ == "__main__":
    main()
