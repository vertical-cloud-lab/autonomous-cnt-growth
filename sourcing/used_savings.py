"""Tables for the used-market report, built from sourcing/used-candidates.csv and bom/bom.csv.

    python sourcing/used_savings.py              # savings of each id's rank-1 candidate, and the totals
    python sourcing/used_savings.py --tables     # one ranked table per BOM id (top 3 by default)
    python sourcing/used_savings.py --tables --top 5 --ids G40,G44

Savings compare the used total (price + shipping + adders such as recalibration or missing parts) with the BOM's
new unit price, low and high, and are multiplied by the BOM quantity for the line. Ids with qty 0 in the BOM are
options and stay out of the total. A `search-snippet` price was read in a search result or a listing mirror,
not on the listing itself; the totals keep those apart from prices read on the listing page.
"""
import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def num(x):
    try:
        return float(str(x).replace(",", "").replace("$", ""))
    except ValueError:
        return None


def money(x):
    return "n/a" if x is None else f"{x:,.0f}"


def rank_key(r):
    k = num(r["rank"])
    return (k is None, k or 0)


def load():
    bom = {r["id"]: r for r in csv.DictReader(open(ROOT / "bom/bom.csv"))}
    rows = list(csv.DictReader(open(ROOT / "sourcing/used-candidates.csv")))
    return bom, rows


def savings(bom, rows):
    best = {}
    for r in rows:
        if r["rank"].strip() == "1":
            best.setdefault(r["bom_id"], r)
    out = ["| BOM id | Item | Qty | Rank-1 candidate | Used total per unit ($) | Saving per unit vs new low / high ($) "
           "| Line saving vs new low / high ($) | Price basis |", "|---|---|---|---|---|---|---|---|"]
    tot = {"listing": [0.0, 0.0], "other": [0.0, 0.0]}
    for bid in dict.fromkeys(r["bom_id"] for r in rows):
        r = best.get(bid)
        if not r:
            continue
        qty = num(bom.get(bid, {}).get("qty", "")) or 0
        ut, lo, hi = num(r["used_total_usd"]), num(r["savings_vs_new_low_usd"]), num(r["savings_vs_new_high_usd"])
        if ut is None or lo is None or hi is None:
            line = "n/a (price on request or unknown)"
        elif qty == 0:
            line = "option (qty 0)"
        else:
            key = "listing" if r["price_basis"] == "listing" else "other"
            tot[key][0] += lo * qty
            tot[key][1] += hi * qty
            line = f"{lo * qty:,.0f} / {hi * qty:,.0f}"
        per = "n/a" if lo is None or hi is None else f"{lo:,.0f} / {hi:,.0f}"
        out.append(f"| {bid} | {r['bom_item'][:48]} | {qty:g} | {r['candidate'][:70]} | {money(ut)} | {per} | {line} "
                   f"| {r['price_basis']} |")
    out += ["",
            f"Total line savings, prices read on the listing page: ${tot['listing'][0]:,.0f} to ${tot['listing'][1]:,.0f} "
            "(against the BOM's low and high new prices).",
            f"Total line savings, search-snippet, mirror or sold prices: ${tot['other'][0]:,.0f} to ${tot['other'][1]:,.0f}.",
            f"All rank-1 candidates together: ${tot['listing'][0] + tot['other'][0]:,.0f} to "
            f"${tot['listing'][1] + tot['other'][1]:,.0f}."]
    return "\n".join(out)


def tables(bom, rows, top, ids):
    out = []
    order = list(dict.fromkeys(r["bom_id"] for r in rows))
    for bid in order:
        if ids and bid not in ids:
            continue
        b = bom.get(bid, {})
        cands = sorted([r for r in rows if r["bom_id"] == bid and r["rank"].strip()], key=rank_key)[:top]
        if not cands:
            continue
        lt = f"{b.get('lead_time_days_low', '')}-{b.get('lead_time_days_high', '')}".strip("-") or "n/a"
        out.append(f"**{bid}, {b.get('item', cands[0]['bom_item'])}** (qty {b.get('qty', '?')}; new "
                   f"${num(b.get('unit_low_usd')) or 0:,.0f} to ${num(b.get('unit_high_usd')) or 0:,.0f} per unit, "
                   f"lead time {lt} days)")
        out.append("")
        out.append("| Rank | Candidate | Fits spec | Condition | Price + shipping ($) | Used total ($) "
                   "| Saving vs new low / high ($) | Basis, read (UTC) | Listing |")
        out.append("|---|---|---|---|---|---|---|---|---|")
        for r in cands:
            ps = money(num(r["price_usd"]))
            sh = num(r["shipping_usd"])
            ps += "" if sh is None else f" + {sh:,.0f}"
            sv = f"{money(num(r['savings_vs_new_low_usd']))} / {money(num(r['savings_vs_new_high_usd']))}"
            link = f"[{r['site'].split(' ')[0]}]({r['url']})" if r["url"].startswith("http") else r["site"]
            out.append(f"| {r['rank']} | {r['candidate'][:110]} | {r['spec_match'][:40]} | {r['condition'][:60]} | {ps} "
                       f"| {money(num(r['used_total_usd']))} | {sv} | {r['price_basis']}, {r['read_utc'][-5:]} | {link} |")
        out.append("")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tables", action="store_true")
    ap.add_argument("--top", type=int, default=3)
    ap.add_argument("--ids", default="")
    ap.add_argument("--md")
    a = ap.parse_args()
    bom, rows = load()
    ids = {i.strip() for i in a.ids.split(",") if i.strip()}
    text = tables(bom, rows, a.top, ids) if a.tables else savings(bom, rows)
    if a.md:
        Path(a.md).write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
