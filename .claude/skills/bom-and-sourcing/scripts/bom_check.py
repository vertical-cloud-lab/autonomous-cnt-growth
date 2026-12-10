#!/usr/bin/env python3
"""Check a BOM CSV and summarize its cost, lead times and vendors. Standard library only.

    python bom_check.py bom/bom.csv                       # report; exit 1 on errors
    python bom_check.py bom/bom.csv --md bom/summary.md   # also write a Markdown summary
    python bom_check.py bom/bom.csv --vendor-csv /tmp/req # one draft upload file per vendor
    python bom_check.py bom/bom.csv --model-parts parts.txt   # BOM <-> CAD completeness
    python bom_check.py bom/bom.csv --strict              # warnings count as errors

Errors: missing columns, duplicate ids, bad numbers, a family/search/configurator link on a line
that has a part number, a link that does not name the part, low > high, a quote line without a
quote reference, unknown status or price basis. Warnings: prices older than --max-age days, missing
lead times or traces, vendors with few lines (consolidation candidates).
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

COLUMNS = ["id", "subsystem", "item", "spec", "qty", "unit", "vendor", "vendor_pn", "manufacturer",
           "manufacturer_pn", "link", "unit_low_usd", "unit_high_usd", "price_basis", "price_date",
           "lead_time_days_low", "lead_time_days_high", "lead_time_basis", "status", "quote_ref",
           "alternative", "traces_to", "cad_part", "notes"]
STATUS = {"to-source", "candidate", "chosen", "quote-draft", "quote-requested", "quote-received",
          "ordered", "received", "dropped"}
PRICE_BASIS = {"fetched", "quote", "quote-placeholder", "estimate", "search-snippet", "agent-sourced", ""}
NEEDS_PART = {"chosen", "quote-draft", "quote-requested", "quote-received", "ordered", "received"}
# URL fragments that mean a family, search, category or configurator page, not one part.
FAMILY_HINTS = ["search", "keyword", "?q=", "&q=", "/category", "/categories", "/filter", "/c/",
                "configurator", "configure", "objectgroup_id", "newgrouppage", "/collections/",
                "/products/en?", "/browse", "/catalog/", "/family"]
# Per-vendor rules for a fully specified product page.
VENDOR_RULES = {
    "mcmaster.com": lambda u, pn: bool(pn) and u.path.strip("/").upper() == pn.upper(),
    "digikey.com": lambda u, pn: "/products/detail/" in u.path,
    "mouser.com": lambda u, pn: "/productdetail/" in u.path.lower(),
    "thorlabs.com": lambda u, pn: "partnumber=" in u.query.lower(),
    "swagelok.com": lambda u, pn: "/p/" in u.path,
    "automationdirect.com": lambda u, pn: "/pn/" in u.path.lower(),
    # Thermo Fisher's single-product pages live under /order/catalog/product/<catalog number>
    "thermofisher.com": lambda u, pn: bool(pn) and u.path.rstrip("/").lower().endswith("/order/catalog/product/" + pn.lower()),
}


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


def num(row, col, errors, where, required=False):
    v = row.get(col, "").strip()
    if not v:
        if required:
            errors.append(f"{where}: {col} is empty")
        return None
    try:
        return float(v.replace(",", ""))
    except ValueError:
        errors.append(f"{where}: {col} is not a number ({v!r})")
        return None


def check_link(row, where, errors, warnings):
    link, pn, mpn = row["link"].strip(), row["vendor_pn"].strip(), row["manufacturer_pn"].strip()
    if not link:
        if row["status"] in NEEDS_PART:
            errors.append(f"{where}: status {row['status']} but no link")
        return
    u = urlparse(link)
    if u.scheme not in ("http", "https") or not u.netloc:
        errors.append(f"{where}: link is not a URL ({link})")
        return
    host = u.netloc.lower().removeprefix("www.")
    low = link.lower()
    hint = next((h for h in FAMILY_HINTS if h in low), None)
    rule = next((r for d, r in VENDOR_RULES.items() if host.endswith(d)), None)
    if rule is not None:     # a vendor rule knows that vendor's single-part URLs better than the generic hints
        if not rule(u, pn):
            errors.append(f"{where}: {host} link is not a single-part page for {pn or '(no vendor_pn)'}: {link}")
    elif hint and (pn or mpn):
        errors.append(f"{where}: link looks like a family, search or configurator page ({hint!r}): {link}")
    elif (pn or mpn) and rule is None and norm(pn) not in norm(link) and norm(mpn) not in norm(link):
        warnings.append(f"{where}: link does not contain the part number {pn or mpn}; check it is the exact part")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("bom", type=Path)
    ap.add_argument("--md", type=Path, help="write a Markdown summary here")
    ap.add_argument("--vendor-csv", type=Path, help="write one draft upload CSV per vendor into this folder")
    ap.add_argument("--model-parts", type=Path, help="text file, one CAD part name per line")
    ap.add_argument("--max-age", type=int, default=90, help="warn on prices older than this many days")
    ap.add_argument("--long-lead", type=int, default=56, help="days; lines above this are listed as long lead")
    ap.add_argument("--today", default=date.today().isoformat())
    ap.add_argument("--preferred", default="McMaster-Carr,DigiKey",
                    help="comma-separated vendors to consolidate on (not flagged as few-line vendors)")
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()

    rows = list(csv.DictReader(a.bom.open(newline="", encoding="utf-8")))
    errors, warnings = [], []
    header = list(rows[0].keys()) if rows else []
    missing = [c for c in COLUMNS if c not in header]
    if missing:
        print(f"ERROR: missing columns: {', '.join(missing)}")
        return 1
    today = date.fromisoformat(a.today)
    seen = Counter(r["id"].strip() for r in rows)
    for d in [i for i, n in seen.items() if n > 1]:
        errors.append(f"id {d} appears {seen[d]} times")

    tot = defaultdict(lambda: [0.0, 0.0])
    vendors, basis, status, long_lead, unpriced = Counter(), Counter(), Counter(), [], []
    origin = Counter()  # optional column: country of manufacture (REQ-106)
    for i, r in enumerate(rows, start=2):
        r = {k: (v or "").strip() for k, v in r.items()}
        where = f"line {i} ({r['id'] or 'no id'})"
        if not re.fullmatch(r"[A-Z]{1,3}\d+[a-z]?", r["id"]):
            errors.append(f"{where}: id should look like G1, MT12 or R3a")
        if r["status"] not in STATUS:
            errors.append(f"{where}: status {r['status']!r} not in {sorted(STATUS)}")
        if r["price_basis"] not in PRICE_BASIS:
            errors.append(f"{where}: price_basis {r['price_basis']!r} not in {sorted(PRICE_BASIS - {''})}")
        if r["status"] == "dropped":
            continue
        qty = num(r, "qty", errors, where, required=True) or 0.0
        lo = num(r, "unit_low_usd", errors, where)
        hi = num(r, "unit_high_usd", errors, where)
        if lo is not None and hi is None:
            hi = lo
        if hi is not None and lo is None:
            lo = hi
        if lo is not None and hi is not None and lo > hi:
            errors.append(f"{where}: unit_low_usd {lo} > unit_high_usd {hi}")
        if lo is None:
            unpriced.append(r["id"])
        elif qty > 0:
            tot[r["subsystem"] or "(none)"][0] += qty * lo
            tot[r["subsystem"] or "(none)"][1] += qty * hi
        if r["status"] in NEEDS_PART and not (r["vendor"] and (r["vendor_pn"] or r["manufacturer_pn"])):
            errors.append(f"{where}: status {r['status']} needs vendor and a part number")
        check_link(r, where, errors, warnings)
        if r["price_basis"] == "quote" and not r["quote_ref"]:
            errors.append(f"{where}: price_basis quote needs quote_ref (a public summary, or private/...)")
        if r["price_basis"] == "quote-placeholder":
            warnings.append(f"{where}: price is a placeholder, not a received quote")
        if lo is not None and r["price_basis"] in ("fetched", "quote", "search-snippet", "agent-sourced"):
            try:
                age = (today - date.fromisoformat(r["price_date"])).days
                if age > a.max_age:
                    warnings.append(f"{where}: price is {age} days old (limit {a.max_age})")
            except ValueError:
                errors.append(f"{where}: price_date {r['price_date']!r} is not YYYY-MM-DD")
        llo = num(r, "lead_time_days_low", errors, where)
        lhi = num(r, "lead_time_days_high", errors, where)
        if llo is not None and lhi is not None and llo > lhi:
            errors.append(f"{where}: lead_time_days_low > lead_time_days_high")
        if lhi is None and r["status"] in NEEDS_PART:
            warnings.append(f"{where}: no lead time")
        elif lhi is not None:
            if not r["lead_time_basis"]:
                warnings.append(f"{where}: lead time has no basis")
            if lhi > a.long_lead:
                long_lead.append((lhi, r["id"], r["item"], r["vendor"]))
        if not re.fullmatch(r"(REQ-\d{3}(;\s*)?)+", r["traces_to"] or "x"):
            warnings.append(f"{where}: traces_to should name REQ-nnn (one or more, ';'-separated)")
        if r["vendor"] and qty > 0:
            vendors[r["vendor"]] += 1
        basis[r["price_basis"] or "(none)"] += 1
        status[r["status"]] += 1
        if "origin" in r and qty > 0 and r["status"] != "dropped":
            origin[r["origin"] or "(blank)"] += 1

    if a.model_parts:
        model = {l.strip() for l in a.model_parts.read_text().splitlines() if l.strip()}
        bom_parts = {p.strip() for r in rows for p in (r.get("cad_part") or "").split(";") if p.strip()}
        for m in sorted(model - bom_parts):
            errors.append(f"CAD part {m!r} has no BOM line (cad_part)")
        for b in sorted(bom_parts - model):
            errors.append(f"BOM cad_part {b!r} is not in the model")

    preferred = {norm(v) for v in a.preferred.split(",")}
    few = sorted(v for v, n in vendors.items() if n <= 2 and norm(v) not in preferred)
    if few:
        warnings.append(f"{len(vendors)} vendors; with 1-2 lines (consolidation candidates): {', '.join(few)}")

    low = sum(v[0] for v in tot.values())
    high = sum(v[1] for v in tot.values())
    out = [f"# BOM summary: {a.bom}", "", f"Checked {a.today}. {len(rows)} lines, {len(vendors)} vendors.", "",
           f"**Total (qty > 0, priced lines): ${low:,.0f} to ${high:,.0f}.** Unpriced lines: "
           f"{', '.join(unpriced) or 'none'}.", "", "| Subsystem | Low (USD) | High (USD) |", "|---|---|---|"]
    out += [f"| {s} | {v[0]:,.0f} | {v[1]:,.0f} |" for s, v in sorted(tot.items())]
    out += ["", "| Vendor | Lines |", "|---|---|"] + [f"| {v} | {n} |" for v, n in vendors.most_common()]
    out += ["", f"Long lead (over {a.long_lead} days): " +
            ("; ".join(f"{i} {it} ({v}, up to {int(d)} d)" for d, i, it, v in sorted(long_lead, reverse=True)) or "none"),
            "", "Price basis: " + ", ".join(f"{k} {n}" for k, n in basis.most_common()),
            "", "Status: " + ", ".join(f"{k} {n}" for k, n in status.most_common()), ""]
    if origin:
        out += ["Country of manufacture (REQ-106; lines with qty > 0): " +
                ", ".join(f"{k} {n}" for k, n in origin.most_common()), ""]
    out += ["## Errors", ""] + ([f"- {e}" for e in errors] or ["none"]) + ["", "## Warnings", ""]
    out += [f"- {w}" for w in warnings] or ["none"]
    text = "\n".join(out) + "\n"
    print(text)
    if a.md:
        a.md.write_text(text)
    if a.vendor_csv:
        a.vendor_csv.mkdir(parents=True, exist_ok=True)
        by_vendor = defaultdict(list)
        for r in rows:
            if r.get("status", "").strip() in ("chosen", "quote-received") and float(r.get("qty") or 0) > 0:
                by_vendor[r["vendor"].strip()].append(r)
        for v, rs in by_vendor.items():
            p = a.vendor_csv / f"DRAFT-{norm(v)}-{a.today}.csv"
            with p.open("w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["vendor_pn", "description", "qty", "unit_usd", "link", "for"])
                for r in rs:
                    w.writerow([r["vendor_pn"], r["item"], r["qty"], r["unit_high_usd"] or r["unit_low_usd"],
                                r["link"], f"{r['id']} {r['traces_to']}"])
            print(f"draft (not an order): {p}")
    bad = errors + (warnings if a.strict else [])
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
