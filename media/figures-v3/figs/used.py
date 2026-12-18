"""Possible savings from the used market (sourcing/2026-12-11-used-market.md at main, summary).

Replots charts.py `used` (PR 65, scene 14). The two ranges are the summary's (rank-1 candidates marked
`consider`, and the further `check-first` ones that an open question decides). The script recounts both from
the per-line savings table in the same file (each BOM line's rank-1 candidate, options left out) and stops if
the table and the summary differ by more than a dollar a line (the table rounds each line).

    python figs/used.py
"""
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import style as S  # noqa: E402
from sources import MAIN  # noqa: E402

SRC = "sourcing/2026-12-11-used-market.md"
DATA = Path(__file__).resolve().parents[1] / "data" / "used.csv"


def money(s):
    return float(s.replace("$", "").replace(",", ""))


def read():
    md = S.git_show(MAIN, SRC).decode()
    summ = md.split("## Summary", 1)[1].split("### Savings per BOM line", 1)[0]
    cons = re.search(r"`consider`: \*\*(\$[\d,]+) to (\$[\d,]+)\*\*", summ)
    chk = re.search(r"`check-first`.*?a further \*\*(\$[\d,]+) to (\$[\d,]+)\*\*", summ, flags=re.S)
    both = re.search(r"Both together: (\$[\d,]+) to (\$[\d,]+)", summ)
    s = {"consider": tuple(map(money, cons.groups())), "check-first": tuple(map(money, chk.groups()))}
    both = tuple(map(money, both.groups()))
    tab = md.split("### Savings per BOM line", 1)[1].split("\n## ", 1)[0]
    recount, lines = {}, {}
    for ln in tab.splitlines():
        c = [x.strip() for x in ln.strip().strip("|").split("|")]
        if len(c) < 9 or c[0] in ("BOM id",) or c[0].startswith("---"):
            continue
        m = re.match(r"(-?[\d,]+) / (-?[\d,]+)$", c[7])
        if not m or c[4] not in s:
            continue
        lo, hi = (money(x) for x in m.groups())
        r = recount.setdefault(c[4], [0.0, 0.0, 0])
        r[0] += lo
        r[1] += hi
        r[2] += 1
        lines[c[0]] = (c[4], lo, hi)
    for k, (lo, hi) in s.items():
        n = recount[k][2]
        assert abs(recount[k][0] - lo) <= n and abs(recount[k][1] - hi) <= n, (k, recount[k], s[k])
    assert abs(s["consider"][0] + s["check-first"][0] - both[0]) <= 1
    assert abs(s["consider"][1] + s["check-first"][1] - both[1]) <= 1
    return s, both, recount, lines


def k(x):
    return f"${x / 1000:,.0f}k"


def main():
    s, both, recount, lines = read()
    arm = lines["R1"]
    assert arm[0] == "check-first"
    c_lo, c_hi = s["consider"]
    f_lo, f_hi = s["check-first"]
    title = (f"Used parts could save {k(c_lo)} to {k(c_hi)}, and {k(f_lo)} to {k(f_hi)} more "
             "if open questions allow")
    fig, ax = S.frame(title, tag="REAL, asking prices read 2026-12-11, used-market search (PR 54)",
                      rect=(0.36, 0.22, 0.58, 0.53))
    for t in fig.texts:
        t.set_parse_math(False)
    rows = [("worth asking about", c_lo, c_hi, S.EMPH, S.EMPH_LIGHT),
            ("if an open question allows", f_lo, f_hi, S.GRAY, S.LIGHT)]
    for i, (lab, lo, hi, dark, light) in enumerate(rows):
        y = 1 - i
        ax.barh(y, lo / 1000, color=dark, height=0.6)
        ax.barh(y, (hi - lo) / 1000, left=lo / 1000, color=light, height=0.6)
        ax.text(hi / 1000 + 0.8, y, f"{k(lo)} to {k(hi)}", va="center", ha="left", fontsize=S.TEXT,
                color=S.EMPH if i == 0 else S.DARK, parse_math=False)
    ax.text(0.5, -0.52, f"mostly a used robot arm, {k(arm[1])} to {k(arm[2])}", ha="left", va="top",
            fontsize=S.TEXT, color=S.DARK, parse_math=False)
    ax.set_xlim(0, 50)
    ax.set_ylim(-1.1, 1.45)
    ax.set_yticks([1, 0], [r[0] for r in rows])
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.set_xticks([0, 10, 20, 30, 40, 50])
    ax.set_xlabel("possible saving, low to high (thousand US dollars)", labelpad=12)

    DATA.parent.mkdir(parents=True, exist_ok=True)
    with DATA.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["category", "saving_low_usd", "saving_high_usd", "bom_lines"])
        w.writerow(["consider", f"{c_lo:.0f}", f"{c_hi:.0f}", recount["consider"][2]])
        w.writerow(["check-first", f"{f_lo:.0f}", f"{f_hi:.0f}", recount["check-first"][2]])
        w.writerow(["check-first: R1 used arm", f"{arm[1]:.0f}", f"{arm[2]:.0f}", 1])
        w.writerow(["both", f"{both[0]:.0f}", f"{both[1]:.0f}",
                    recount["consider"][2] + recount["check-first"][2]])

    S.save(fig, "used",
           sources=[dict(commit=MAIN, path=SRC, what="Summary bullets, recounted from the 'Savings per BOM line' "
                         "table (Rec. and 'Line saving vs new low / high' columns)")],
           numbers=dict(consider_usd=list(s["consider"]), check_first_usd=list(s["check-first"]),
                        both_usd=list(both), R1_arm_usd=[arm[1], arm[2]],
                        bom_lines=dict(consider=recount["consider"][2], check_first=recount["check-first"][2])),
           replaces="PR 65 charts.py `used`", scene="14",
           notes="Asking prices on 2026-12-11; most listings will be gone before an October 2027 start, so these "
                 "are evidence of used prices, not budget lines. 'If an open question allows' is the check-first "
                 "rank-1 lines: the R1 arm (a used UR10e on a new MiR250, if the integrator will commission it), "
                 "the SF28 enclosure (if EHS accepts it) and 8 smaller lines. Data: data/used.csv.")


if __name__ == "__main__":
    main()
