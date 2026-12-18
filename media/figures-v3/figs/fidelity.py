"""CAD fidelity against the makers' own files: parts that pass every gate, miss only on explained cosmetic
features, or miss, before and after issue 48's fixes.

Replots charts.py `fidelity` (PR 65, scene 13). The counts are recounted row by row from the table in
design/integrated/fidelity/vendor_vs_reconstruction.md at main (its Status and Before columns), and checked
against the summary line under that table. Main now has 113 parts: PR 62 (issue 59) added MKS's 248A after
PR 57's 112.

    python figs/fidelity.py
"""
import collections
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import style as S  # noqa: E402
from sources import MAIN  # noqa: E402

SRC = "design/integrated/fidelity/vendor_vs_reconstruction.md"
DATA = Path(__file__).resolve().parents[1] / "data" / "fidelity.csv"
KEYS = {"pass": "pass", "explained": "explained", "FAIL": "miss"}


def counts():
    md = S.git_show(MAIN, SRC).decode()
    now, before = collections.Counter(), collections.Counter()
    for line in md.splitlines():
        if not line.startswith("| ["):
            continue
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        now[KEYS[c[2]]] += 1
        before[KEYS[c[3].split(",")[0].strip()]] += 1
    m = re.search(r"^(\d+) parts: (\d+) pass, (\d+) explained, (\d+) fail\. "
                  r"Before: (\d+) pass, (\d+) explained, (\d+) fail of (\d+)\.", md, flags=re.M)
    n, p, e, f, bp, be, bf, bn = map(int, m.groups())
    assert (n, p, e, f) == (sum(now.values()), now["pass"], now["explained"], now["miss"]), (m.groups(), now)
    assert (bn, bp, be, bf) == (sum(before.values()), before["pass"], before["explained"], before["miss"])
    return n, before, now


def main():
    n, before, now = counts()
    title = (f"{now['pass']} of {n} bought parts now match the maker's CAD within every tolerance, "
             f"up from {before['pass']}")
    fig, ax = S.frame(title, tag="REAL, check results: check_fidelity.py, PR 57 and PR 62",
                      rect=(0.15, 0.17, 0.80, 0.60))
    colors = {"pass": S.EMPH, "explained": S.EMPH_LIGHT, "miss": S.LIGHT}
    text_c = {"pass": "white", "explained": S.INK, "miss": S.INK}
    for y, cnt in ((1, before), (0, now)):
        left = 0
        for k in ("pass", "explained", "miss"):
            v = cnt[k]
            if v:
                ax.barh(y, v, left=left, color=colors[k], height=0.62, edgecolor="white", lw=3)
                ax.text(left + v / 2, y, str(v), ha="center", va="center", fontsize=S.TEXT,
                        color=text_c[k])
            left += v
    # category names once, under the "after" bar, each at its own segment, on one baseline
    left = 0
    for k in ("pass", "explained", "miss"):
        v = now[k]
        ax.text(left + v / 2, -0.62, k, ha="center", va="baseline", fontsize=S.TEXT,
                color=S.EMPH if k != "miss" else S.DARK)
        if k == "explained":
            ax.text(left + v / 2, -0.88, "(threads, lettering)", ha="center", va="baseline",
                    fontsize=S.TEXT, color=S.EMPH)
        left += v
    ax.set_xlim(0, n)
    ax.set_ylim(-1.0, 1.4)
    ax.set_yticks([1, 0], ["before", "after"])
    ax.tick_params(axis="y", length=0)
    ax.set_xticks([])
    for s in ("left", "bottom"):
        ax.spines[s].set_visible(False)

    DATA.parent.mkdir(parents=True, exist_ok=True)
    with DATA.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["state", "pass_parts", "explained_parts", "miss_parts", "total_parts"])
        for lab, cnt in (("before", before), ("after", now)):
            w.writerow([lab, cnt["pass"], cnt["explained"], cnt["miss"], sum(cnt.values())])

    S.save(fig, "fidelity",
           sources=[dict(commit=MAIN, path=SRC, what="per-part table (Status, Before columns) and its summary "
                         "line; the Before column is before_issue48.json")],
           numbers=dict(parts=n, before=dict(before), after=dict(now)),
           replaces="PR 65 charts.py `fidelity`", scene="13",
           notes="Gates (issue 48): mating diameters within 0.025 mm, positions 0.05 mm, envelope 0.1 mm or "
                 "0.1 %, surface 0.1 mm on mating faces and 0.25 mm elsewhere, volume 0.5 %. 'Explained': every "
                 "miss is a documented exception (thread helices, knurls, lettering, or a maker's file at odds "
                 "with its drawing). 'Miss' includes envelope models of complex products that fail the surface "
                 "and volume gates on purpose. Data: data/fidelity.csv.")


if __name__ == "__main__":
    main()
