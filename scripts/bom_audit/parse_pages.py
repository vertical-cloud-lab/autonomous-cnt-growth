#!/usr/bin/env python3
"""Pull the facts out of the page texts the readers saved (issue 51): title, price lines, stock or lead text.

    python scripts/bom_audit/parse_pages.py /tmp/audit/worklist.tsv /tmp/audit/pages > /tmp/audit/reads.csv

Vendor-specific patterns for McMaster-Carr, Thorlabs, Lesker, DigiKey and AutomationDirect, a generic
pattern for the rest. The output is reviewed line by line against the BOM before anything is written
back; nothing here decides whether a part is right.
"""
import csv
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

MONEY = re.compile(r"\$\s?\d[\d,]*(?:\.\d{1,5})?")
STOCK = re.compile(r"(delivers\s+\w+|ships?\s+(today|tomorrow|in\s+[\w\- ]+|within[\w\- ]+)|in[- ]stock[:\s]*[\d,]*|"
                   r"available\s*(today|now)?|out of stock|backorder\w*|lead[- ]time[^\n]{0,60}|"
                   r"\d[\d,]*\s+available|ready to ship|call for (availability|price|pricing)|"
                   r"request a quote|quote|discontinued|no longer available|obsolete|sold out|"
                   r"usually ships[^\n]{0,40}|estimated ship[^\n]{0,60}|factory (stock|lead)[^\n]{0,40})", re.I)


def lines_of(p: Path):
    t = p.read_text(errors="ignore") if p.exists() else ""
    return [x.strip() for x in t.splitlines() if x.strip()]


def around(ls, i, a=2, b=4):
    return " | ".join(ls[max(0, i - a):i + b])


def parse(host, pn, ls):
    title, price, stock = "", [], []
    low = [x.lower() for x in ls]
    if host.endswith("mcmaster.com"):
        idx = [i for i, x in enumerate(ls) if x.upper() == pn.upper()]
        if idx:
            title = " / ".join(ls[idx[0] + 1:idx[0] + 3])
        for i, x in enumerate(ls):
            if MONEY.search(x) and len(x) < 80:
                price.append(around(ls, i, 0, 3))
            if re.match(r"^(delivers|ships|this item ships|in stock|not in stock|estimated)", x, re.I):
                stock.append(x)
    elif host.endswith("thorlabs.com"):
        idx = [i for i, x in enumerate(ls) if x.upper() == pn.upper()]
        if len(idx) >= 1:
            j = idx[-1] if len(idx) > 1 else idx[0]
            title = ls[j + 1] if j + 1 < len(ls) else ""
        for i, x in enumerate(ls):
            if x.startswith("$") and len(x) < 30:
                price.append(x)
            if x in ("Available", "Lead Time", "Ships", "Availability") or x.lower().startswith(("available", "lead time", "ships", "on order", "contact")):
                stock.append(around(ls, i, 0, 2))
    elif host.endswith("lesker.com"):
        for i, x in enumerate(ls):
            if x.startswith("Unit Price"):
                price.append(around(ls, i, 0, 2))
            if x.startswith("Availability"):
                stock.append(around(ls, i, 0, 2))
            if x.upper() == pn.upper() and not title and i + 1 < len(ls):
                title = ls[i + 1]
            if "price breaks" in x.lower() or re.match(r"^\d+\s*-\s*\d+$", x):
                price.append(around(ls, i, 0, 2))
    elif host.endswith("digikey.com"):
        for i, x in enumerate(ls):
            if re.match(r"^(in[- ]stock|lead time|manufacturer standard lead time|ships from|will ship)", x, re.I) or "in-stock" in x.lower():
                stock.append(around(ls, i, 0, 2))
            if re.match(r"^\d[\d,]*\s*\$", x) or (x.startswith("$") and len(x) < 20):
                price.append(around(ls, i, 1, 2))
            if x.lower().startswith("description") and not title:
                title = around(ls, i, 0, 2)
    else:
        for i, x in enumerate(ls):
            if MONEY.search(x) and len(x) < 120:
                price.append(around(ls, i, 1, 2))
            m = STOCK.search(x)
            if m and len(x) < 160:
                stock.append(x)
        h1 = [x for x in ls if pn and pn.split()[0].lower() in x.lower()]
        title = h1[0][:160] if h1 else (ls[0][:160] if ls else "")
    dedup = lambda xs: list(dict.fromkeys(xs))
    return title[:200], " || ".join(dedup(price)[:6])[:600], " || ".join(dedup(stock)[:4])[:300]


def main():
    wl, pages = sys.argv[1], Path(sys.argv[2])
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["id", "vendor", "pn", "qty", "url", "bytes", "title", "price_text", "stock_text"])
    for r in csv.DictReader(open(wl), delimiter="\t"):
        p = pages / f"{r['id']}.txt"
        if not p.exists():
            continue
        host = urlparse(r["url"]).netloc.lower().removeprefix("www.")
        ls = lines_of(p)
        t, pr, st = parse(host, (r["pn"].split(";")[0].split() or [""])[0], ls)
        w.writerow([r["id"], r["vendor"], r["pn"], r["qty"], r["url"], p.stat().st_size, t, pr, st])


if __name__ == "__main__":
    main()
