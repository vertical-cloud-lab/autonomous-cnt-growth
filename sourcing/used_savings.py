"""Tables for the used-market report, built from sourcing/used-candidates.csv and bom/bom.csv.

    python sourcing/used_savings.py              # savings of each id's rank-1 candidate, and the totals
    python sourcing/used_savings.py --tables     # one ranked table per BOM id (top 3 by default)
    python sourcing/used_savings.py --tables --top 5 --ids G40,G44

Savings compare the used total (price + shipping + adders such as recalibration or missing parts) with the BOM's
new unit price, low and high, and are multiplied by the units the line needs (the BOM quantity, or fewer if the
listing offers fewer, `qty_available`). Only rank-1 candidates marked `consider` or `check-first` count; `stay-new`,
`no-saving`, `avoid` and `reference` rows are shown in the tables but never counted. Ids with qty 0 in the BOM are options and
stay out of the total. A `search-snippet` price was read in a search result or a listing mirror (eBay through
PicClick), not on the listing itself; the totals say how much rests on prices read on the listing page.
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


def cut(text, n):
    text = " ".join(str(text).split())
    if len(text) <= n:
        return text
    return text[:n].rsplit(" ", 1)[0].rstrip(",;:(") + " ..."


def label(r):
    host = r["url"].split("/")[2] if r["url"].startswith("http") else r["site"]
    host = host.removeprefix("www.")
    return "eBay" if host.endswith("ebay.com") else host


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
    out = ["| BOM id | Item | Units | Rank-1 candidate | Rec. | Used total per unit ($) | Saving per unit vs new low / high ($) "
           "| Line saving vs new low / high ($) | Price basis |", "|---|---|---|---|---|---|---|---|---|"]
    tot = {c: {"listing": [0.0, 0.0], "other": [0.0, 0.0]} for c in ("consider", "check-first")}
    for bid in dict.fromkeys(r["bom_id"] for r in rows):
        r = best.get(bid)
        if not r:
            continue
        qty = num(bom.get(bid, {}).get("qty", "")) or 0
        avail = num(r.get("qty_available", ""))
        units = min(qty, avail) if avail is not None else qty
        ut, lo, hi = num(r["used_total_usd"]), num(r["savings_vs_new_low_usd"]), num(r["savings_vs_new_high_usd"])
        rec = r.get("recommend", "consider")
        if ut is None or lo is None or hi is None:
            line = "n/a (price on request or unknown)"
        elif qty == 0:
            line = "option (qty 0)"
        elif rec not in tot:
            line = f"not counted ({rec})"
        else:
            key = "listing" if r["price_basis"] == "listing" else "other"
            tot[rec][key][0] += lo * units
            tot[rec][key][1] += hi * units
            line = f"{lo * units:,.0f} / {hi * units:,.0f}"
        per = "n/a" if lo is None or hi is None else f"{lo:,.0f} / {hi:,.0f}"
        out.append(f"| {bid} | {cut(r['bom_item'], 48)} | {units:g} of {qty:g} | {cut(r['candidate'], 70)} | {rec} | {money(ut)} | {per} "
                   f"| {line} | {r['price_basis']} |")
    c, f = tot["consider"], tot["check-first"]
    out += ["",
            f"- Rank-1 candidates marked `consider`: **${c['listing'][0] + c['other'][0]:,.0f} to "
            f"${c['listing'][1] + c['other'][1]:,.0f}** against the BOM's low and high new prices "
            f"(${c['listing'][0]:,.0f} to ${c['listing'][1]:,.0f} of it on prices read on the listing page).",
            f"- Rank-1 candidates marked `check-first` (an open question decides whether they fit): a further "
            f"**${f['listing'][0] + f['other'][0]:,.0f} to ${f['listing'][1] + f['other'][1]:,.0f}** "
            f"(${f['listing'][0]:,.0f} to ${f['listing'][1]:,.0f} on listing-page prices).",
            f"- Both together: ${c['listing'][0] + c['other'][0] + f['listing'][0] + f['other'][0]:,.0f} to "
            f"${c['listing'][1] + c['other'][1] + f['listing'][1] + f['other'][1]:,.0f}."]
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
        lt = f"{b.get('lead_time_days_low', '')}-{b.get('lead_time_days_high', '')}".strip("-")
        lt = f"lead time {lt} days" if lt else "no lead time in the BOM"
        low, high = num(b.get("unit_low_usd")), num(b.get("unit_high_usd"))
        if low is None:
            new = "no new price in the BOM"
        elif high is None or high == low:
            new = f"new ${low:,.0f} per unit"
        else:
            new = f"new ${low:,.0f} to ${high:,.0f} per unit"
        out.append(f"**{bid}, {b.get('item', cands[0]['bom_item'])}** (qty {b.get('qty', '?')}; {new}, {lt})")
        out.append("")
        out.append("| Rank | Candidate | Fits spec | Rec. | Condition | Price + shipping ($) | Used total ($) "
                   "| Saving vs new low / high ($) | Basis, read (UTC) | Listing |")
        out.append("|---|---|---|---|---|---|---|---|---|---|")
        for r in cands:
            ps = money(num(r["price_usd"]))
            sh = num(r["shipping_usd"])
            ps += "" if sh is None else f" + {sh:,.0f}"
            lo_s, hi_s = money(num(r["savings_vs_new_low_usd"])), money(num(r["savings_vs_new_high_usd"]))
            sv = lo_s if lo_s == hi_s else f"{lo_s} / {hi_s}"
            link = f"[{label(r)}]({r['url']})" if r["url"].startswith("http") else cut(r["site"], 30)
            out.append(f"| {r['rank']} | {cut(r['candidate'], 110)} | {cut(r['spec_match'], 40)} | {r.get('recommend', '')} "
                       f"| {cut(r['condition'], 60)} | {ps} "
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
