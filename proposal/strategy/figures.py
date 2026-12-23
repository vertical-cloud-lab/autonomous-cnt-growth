"""Visuals for the v4 video from the proposal-strategy numbers (doumont-figures rules).

    python proposal/strategy/figures.py

Writes, in out/:
- divisions_card.png: the three NSF managing units, ranked, with their MRI program managers;
- setup_gantt.png (+ .json): the parallel setup of the three at-line tests, critical path in blue;
- indenter_cost.png (+ .json): the custom at-line station against what commercial instruments cost.

The figures use media/figures-v3/style.py (it checks title length, 48 px text, margins, overlaps and the
tag, and refuses a figure that fails); the card uses the Card class of the v3 cards, with the same checks.
Run costs.py, schedule.py and fetch_nsf_awards.py --offline first; this script only reads their outputs.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "out"
sys.path.insert(0, str(ROOT / "media" / "figures-v3"))
sys.path.insert(0, str(ROOT / "media" / "narrated" / "2026-12-12-v3"))
import style as S  # noqa: E402
from cards import Card, EMPH, GRAY, INK, DARK, TEXT_PX  # noqa: E402

S.HERE = HERE  # style.save() prints paths relative to its HERE
S.plt.rcParams["text.parse_math"] = False  # "$" is a dollar sign here, not math


def money(v: float) -> str:
    return f"${v / 1e6:.2f}M" if v >= 1e6 else f"${v / 1e3:.0f}k"


def divisions_card() -> None:
    stats = json.loads((OUT / "unit_stats.json").read_text())["units"]
    rows = [
        ("1", "MPS Materials Research", "Program managers: Krystle Wilson, Beth Masimore",
         "9 of the 21 science questions: how growth sets a forest's structure", "MRS"),
        ("2", "ENG CMMI (mechanics and manufacturing)", "Program manager: Lesley Sneed",
         "10 of the 21: forest mechanics; it funded the closest development MRIs", "CMMI"),
        ("3", "ENG CBET (reactors and processes)", "Program manager: Fangyu Cao",
         "2 of the 21: the reactor; 2 development MRIs in 36 since 2022", "CBET"),
    ]
    c = Card("Select Materials Research first and CMMI second; CBET is the third choice",
             "REAL: NSF award records and program pages, read 2026-12-12")
    y = c.top + 10
    gap = (c.bottom - c.top - 3 * 3 * 62) // 3
    for rank, unit, pm, why, key in rows:
        c.text((40, y), rank, 64, EMPH, bold=True)
        c.text((130, y + 8), unit, TEXT_PX, INK, bold=True)
        c.text((130, y + 70), pm, TEXT_PX, DARK)
        c.text((130, y + 132), why, TEXT_PX, GRAY)
        assert stats[key]["recent"] > 0
        y += 3 * 62 + gap
    c.save(OUT / "divisions_card.png")
    (OUT / "divisions_card.json").write_text(json.dumps(dict(
        title="Select Materials Research first and CMMI second; CBET is the third choice",
        tag="REAL: NSF award records and program pages, read 2026-12-12",
        sources=["proposal/strategy/divisions.md", "proposal/strategy/out/unit_stats.json",
                 "requirements/questions.yaml"],
        rows=[dict(rank=r[0], unit=r[1], program_managers=r[2], fit=r[3]) for r in rows]), indent=1) + "\n")
    print("ok out/divisions_card.png")


LANES = [  # (label, task ids) top to bottom
    ("Parts order", ["S1", "S2"]),
    ("Frame build", ["S3", "S4", "S5", "S7"]),
    ("Software", ["S6", "C2"]),
    ("Forests", ["P2"]),
    ("Flat punch", ["P3", "P1", "P4"]),
    ("Cyclic loading", ["C1", "C3", "C4"]),
    ("Bending on foil", ["B1", "B2", "B3", "B4", "B5"]),
    ("Safety review", ["S8"]),
    ("One recipe file", ["I1"]),
]


def gantt() -> None:
    sch = json.loads((OUT / "schedule.json").read_text())
    t = sch["tasks"]
    crit = set(sch["critical_path"]) | {k for k, v in t.items() if v["slack"] == 0}
    lead = t["S2"]["weeks"]
    title = (f"Setting up all three tests in parallel takes {sch['weeks_total']:g} weeks; "
             f"a {lead:g}-week parts lead time sets it")
    fig, ax = S.frame(title, tag="SIMULATED: plan, estimated durations",
                      rect=(0.27, 0.22, 0.66, 0.53))
    n = len(LANES)
    for i, (label, ids) in enumerate(LANES):
        yy = n - 1 - i
        for k in ids:
            v = t[k]
            color = S.EMPH if k in crit else S.LIGHT
            ax.barh(yy, v["weeks"], left=v["early_start"], height=0.62, color=color, edgecolor="white", lw=3)
    ends = {"Flat punch": "P4", "Cyclic loading": "C4", "Bending on foil": "B5", "One recipe file": "I1"}
    for i, (label, ids) in enumerate(LANES):
        if label in ends:
            v = t[ends[label]]
            S.end_label(ax, v["early_finish"], n - 1 - i, f"week {v['early_finish']:g}",
                        color=S.EMPH if ends[label] in crit else S.DARK)
    ax.text(t["S2"]["early_start"] + t["S2"]["weeks"] / 2, n - 1 + 0.42, "KDC101 lead time",
            ha="center", va="bottom", fontsize=S.TEXT, color=S.EMPH)
    ax.set_yticks(range(n))
    ax.set_yticklabels([lab for lab, _ in reversed(LANES)])
    ax.set_ylim(-0.6, n + 0.55)
    ax.set_xlim(0, 18)
    ax.set_xticks([0, 4, 8, 12, 16])
    ax.set_xlabel("Weeks from the go-ahead", fontsize=S.TEXT, color=S.DARK)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    S.save(fig, "setup_gantt", out=OUT,
           sources=[dict(commit="file", path="proposal/strategy/data/setup_tasks.csv",
                         what="tasks, owners, durations, predecessors"),
                    dict(commit="file", path="proposal/strategy/out/schedule.json", what="critical path")],
           numbers=dict(weeks_total=sch["weeks_total"], critical_path=sch["critical_path"],
                        validated_by_week=sch["validated_by_week"],
                        with_14_day_lead_time=sch["with_14_day_lead_time"]["weeks_total"]),
           notes="Blue bars are on the critical path (zero slack). Week 0 is the go-ahead; no dates.")


def cost_figure() -> None:
    cost = json.loads((OUT / "indenter_costs.json").read_text())
    recs = list(csv.DictReader((HERE / "data" / "commercial_prices.csv").open()))
    usd = [r for r in recs if r["cur"] == "USD" and int(r["year"]) >= 2016 and "share" not in r["note"]
           and "unconfirmed" not in r["basis"]]
    nano = sorted(float(r["price"]) for r in usd if r["kind"] == "nanoindenter")
    dma = sorted(float(r["price"]) for r in usd if r["kind"] == "DMA")
    tester = sorted(float(r["price"]) for r in usd if r["kind"].startswith("benchtop tester"))
    cu = cost["custom_at_line"]
    pair = cost["pair_nanoindenter_plus_dma"]
    title = (f"A commercial nanoindenter cost {money(nano[0])} to {money(nano[-1])}; "
             f"the custom station's parts and shop time, {money(cu['low'])} to {money(cu['high'])}")
    fig, ax = S.frame(title, tag="REAL: US contracts, NSF awards, list prices; custom from the BOM",
                      rect=(0.30, 0.20, 0.66, 0.58))
    rows = [
        ("Custom at-line station", [cu["low"], cu["high"]], None, True),
        ("Benchtop tester", tester, tester, False),
        ("Nanoindenter", nano, nano, False),
        ("DMA, for bending", dma, dma, False),
        ("Nanoindenter + DMA", [pair["low"], pair["high"]], None, False),
    ]
    n = len(rows)
    for i, (label, rng, dots, emph) in enumerate(rows):
        yy = n - 1 - i
        col = S.EMPH if emph else S.LIGHT
        ax.plot([min(rng), max(rng)], [yy, yy], color=col, lw=22, solid_capstyle="butt", zorder=1)
        if dots:
            ax.scatter(dots, [yy] * len(dots), s=260, color=S.DARK, zorder=2)
        txt = f"{money(min(rng))} to {money(max(rng))}" if max(rng) > min(rng) else money(rng[0])
        if dots:
            txt += f" ({len(dots)})"
        S.end_label(ax, max(rng), yy, txt, color=S.EMPH if emph else S.INK, dx_px=24)
    ax.set_xscale("log")
    ax.set_xlim(8e3, 6e6)
    ax.set_xticks([1e4, 3e4, 1e5, 3e5, 1e6])
    ax.set_xticklabels(["$10k", "$30k", "$100k", "$300k", "$1M"])
    ax.minorticks_off()
    ax.set_yticks(range(n))
    ax.set_yticklabels([r[0] for r in reversed(rows)])
    ax.set_ylim(-0.6, n - 0.4)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("Price, 2016 to 2026 (one dot per record)", fontsize=S.TEXT, color=S.DARK)
    S.save(fig, "indenter_cost", out=OUT,
           sources=[dict(commit="file", path="proposal/strategy/data/commercial_prices.csv",
                         what="published prices with sources"),
                    dict(commit="file", path="proposal/strategy/out/indenter_costs.json",
                         what="custom cost from design/mechanical/bom.csv and fab/bom-fab.csv FB2")],
           numbers=dict(custom=cu, nanoindenter=nano, dma=dma, tester=tester, pair=pair,
                        ratio_nanoindenter_to_custom=cost["ratio_nanoindenter_to_custom"]),
           notes="USD purchases from 2016 on, excluding NSF awards made with cost sharing and the unconfirmed "
                 "Hit 300 review. UK tenders are in the table only (pounds).")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    divisions_card()
    gantt()
    cost_figure()
