"""Parts cost by module, low to high (bom/cost.md section 1 at main).

Replots charts.py `modules` (PR 65, scene 14). Every module is recounted here from bom/bom.csv at main the way
bom/rollup.py counts it (lines with qty > 0 that are not dropped, qty x unit low and high price), and the
script stops if a module differs from the table in bom/cost.md by more than a dollar.

    python figs/modules.py
"""
import csv
import io
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import style as S  # noqa: E402
from sources import MAIN  # noqa: E402

BOM = "bom/bom.csv"
COST = "bom/cost.md"
DATA = Path(__file__).resolve().parents[1] / "data" / "modules.csv"
NAMES = {"robotics": "robot cell", "growth": "growth", "safety": "safety", "mechanical": "mechanical testing",
         "in-situ": "in-situ imaging", "control": "control"}


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def money(s):
    return float(s.replace("$", "").replace(",", ""))


def recount():
    rows = list(csv.DictReader(io.StringIO(S.git_show(MAIN, BOM).decode())))
    out = {}
    for r in rows:
        if num(r["qty"]) > 0 and r["status"] != "dropped":
            m = out.setdefault(r["module"], [0, 0.0, 0.0])
            m[0] += 1
            m[1] += num(r["qty"]) * num(r["unit_low_usd"])
            m[2] += num(r["qty"]) * num(r["unit_high_usd"])
    md = S.git_show(MAIN, COST).decode().split("## 1. By module", 1)[1].split("\n## ", 1)[0]
    table = {}
    for m in re.finditer(r"^\| (\S+) \| \[`[^`]+`\]\([^)]+\) \| (\d+) \| (\$[\d,]+) to (\$[\d,]+) \|", md,
                         flags=re.M):
        table[m.group(1)] = (int(m.group(2)), money(m.group(3)), money(m.group(4)))
    tot = re.search(r"\*\*total\*\* \| .* \| (\d+) \| \*\*(\$[\d,]+) to (\$[\d,]+)\*\*", md)
    assert set(table) == set(out), (set(table), set(out))
    for k, (n, lo, hi) in table.items():
        assert out[k][0] == n and abs(out[k][1] - lo) <= 1 and abs(out[k][2] - hi) <= 1, (k, out[k], table[k])
    total = (int(tot.group(1)), money(tot.group(2)), money(tot.group(3)))
    assert abs(sum(v[1] for v in out.values()) - total[1]) <= 1 and abs(sum(v[2] for v in out.values()) - total[2]) <= 1
    return table, total


def k(x):
    return f"${x / 1000:,.0f}k"


def main():
    table, (n_lines, tot_lo, tot_hi) = recount()
    mods = sorted(table, key=lambda m: table[m][2], reverse=True)
    rl, rh = table["robotics"][1], table["robotics"][2]
    assert rl / tot_lo > 0.5 and rh / tot_hi > 0.5
    title = f"The robot cell is {k(rl)} to {k(rh)}, more than half of the {k(tot_lo)} to {k(tot_hi)} in parts"
    fig, ax = S.frame(title, tag="REAL, BOM prices and estimates, bom/cost.md (2026-12-10)",
                      rect=(0.30, 0.20, 0.64, 0.58))
    for t in fig.texts:
        t.set_parse_math(False)
    n = len(mods)
    for i, m in enumerate(mods):
        y = n - 1 - i
        _, lo, hi = table[m]
        dark, light = (S.EMPH, S.EMPH_LIGHT) if m == "robotics" else (S.GRAY, S.LIGHT)
        ax.barh(y, lo / 1000, color=dark, height=0.62)
        ax.barh(y, (hi - lo) / 1000, left=lo / 1000, color=light, height=0.62)
        ax.text(hi / 1000 + 4, y, f"{k(lo)} to {k(hi)}", va="center", ha="left", fontsize=S.TEXT,
                color=S.EMPH if m == "robotics" else S.DARK, parse_math=False)
    ax.set_xlim(0, 300)
    ax.set_ylim(-0.6, n - 0.4)
    ax.set_yticks(range(n - 1, -1, -1), [NAMES.get(m, m) for m in mods])
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.set_xticks([0, 100, 200, 300])
    ax.set_xlabel("parts, low to high (thousand US dollars)", labelpad=12)

    DATA.parent.mkdir(parents=True, exist_ok=True)
    with DATA.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["module", "lines_qty_gt_0", "parts_low_usd", "parts_high_usd"])
        for m in mods:
            w.writerow([m, table[m][0], f"{table[m][1]:.0f}", f"{table[m][2]:.0f}"])
        w.writerow(["total", n_lines, f"{tot_lo:.0f}", f"{tot_hi:.0f}"])

    S.save(fig, "modules",
           sources=[dict(commit=MAIN, path=BOM, what="every line with qty > 0, not dropped: qty x unit_low_usd "
                         "and unit_high_usd, summed by module (bom/rollup.py's rule)"),
                    dict(commit=MAIN, path=COST, what="section 1 table, checked against the recount")],
           numbers=dict(parts_usd={m: [table[m][1], table[m][2]] for m in mods}, total_usd=[tot_lo, tot_hi],
                        lines=n_lines, robot_share_pct=[round(100 * rl / tot_lo, 1), round(100 * rh / tot_hi, 1)]),
           replaces="PR 65 charts.py `modules`", scene="14",
           notes="bom/cost.md last changed 2026-12-10 (a9711b2) and is unchanged at main 604c598. Price basis "
                 "of the high total: 48 % quote placeholders, 25 % estimates, 23 % fetched list prices, 5 % "
                 "search snippets (cost.md). Dark part of each bar is the low total, light part the range up "
                 "to the high total. Data: data/modules.csv.")


if __name__ == "__main__":
    main()
