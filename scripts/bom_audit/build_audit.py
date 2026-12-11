#!/usr/bin/env python3
"""Build the line-by-line audit record of issue 51 and write it back to the subsystem BOMs.

    python scripts/bom_audit/build_audit.py                 # write bom/audit/audit-2026-12-11.csv only
    python scripts/bom_audit/build_audit.py --write-boms    # also update the six subsystem BOMs

Inputs: the six subsystem BOMs (as they were before the audit: `--before <git ref>`, default the merge base
with main), the page texts in /tmp/audit/pages (read by the readers in this folder; optional once the
record exists), and `bom/audit/review-2026-12-11.csv`, the hand review: one row per line that needed a
judgment (part check, fixes, prices the page gives in another form, quote lines). A review value always
wins over what the page reader found.

New BOM columns: `verified_url`, `verified_date`, `part_check` (yes, fixed, short list, quote, drawn,
service, option), `price_breaks` (the list price as the page shows it, with packs and breaks) and
`geometry_class` (C maker's CAD, D drawing or datasheet, S standard or estimate, P photos, own for the
project's drawn parts and stock cut to them, U with a reason for intentionally unmodeled lines).
"""
from __future__ import annotations

import argparse
import csv
import io
import math
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import extract  # noqa: E402

SOURCES = [("growth", "design/growth/bom.csv"), ("in-situ", "design/in-situ/bom.csv"),
           ("mechanical", "design/mechanical/bom.csv"), ("robotics", "design/robotics/bom.csv"),
           ("control", "control/bom-control.csv"), ("safety", "design/safety/bom.csv")]
NEW_COLS = ["verified_url", "verified_date", "part_check", "price_breaks", "geometry_class"]
DATE = "2026-12-11"
PAGES = Path("/tmp/audit/pages")
REVIEW = ROOT / "bom/audit/review-2026-12-11.csv"
RECORD = ROOT / "bom/audit/audit-2026-12-11.csv"
FIDELITY = ROOT / "design/integrated/fidelity/sources_pr40.csv"


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def read_csv_text(text):
    rd = csv.DictReader(io.StringIO(text))
    return list(rd.fieldnames), [r for r in rd]


def git_show(ref, rel):
    return subprocess.run(["git", "show", f"{ref}:{rel}"], cwd=ROOT, capture_output=True, text=True,
                          check=True).stdout


def geometry_classes():
    cls = {}
    for s in csv.DictReader(open(FIDELITY, newline="")):
        p = s["part"].split("/")[-1].replace("nofolder:", "")
        p = re.sub(r"^(HeatWave|AccuGlass)-", "", p)
        cls.setdefault(norm(p), set()).add(s["class"])
    return cls


def class_of(r, cls):
    keys = [norm(x) for x in re.split(r"[;,]| kit", r["vendor_pn"] + ";" + r["manufacturer_pn"]) if x.strip()]
    found = set()
    for k in keys:
        if k in cls:
            found |= cls[k]
        else:
            for kk in cls:
                if k and len(k) > 5 and (kk.startswith(k) or k.startswith(kk)):
                    found |= cls[kk]
    order = "PSDC"  # report the weakest class when a line maps to several parts
    if found:
        return next(c for c in order if c in found)
    return "own" if r["cad_part"].strip() else "none"


def page_facts(r, link):
    """What the saved page says, through the vendor's reader."""
    pid = r["id"]
    p = PAGES / f"{pid}.txt"
    if not p.exists() or not link:
        return {}
    lines = [x.strip() for x in p.read_text(errors="ignore").splitlines() if x.strip()]
    h = PAGES / f"{pid}.html"
    html = h.read_text(errors="ignore") if h.exists() else ""
    pn = (r["vendor_pn"] or r["manufacturer_pn"]).split(";")[0].replace(" kit", "").strip()
    try:
        qty = float(r["qty"] or 0)
    except ValueError:
        qty = 0
    host = urlparse(link).netloc.lower()
    if "mcmaster" in host:
        return extract.mcmaster(lines, pn, qty, r["unit"])
    if "thorlabs" in host:
        return extract.thorlabs(lines, pn, qty, r["unit"])
    if "lesker" in host:
        return extract.lesker(lines, pn, qty, r["unit"])
    if "edmundoptics" in host:
        return extract.edmund(html, lines, pn, qty, r["unit"])
    if "accuglass" in host:
        return extract.accuglass(html, lines, pn, qty, r["unit"])
    if "digikey" in host and hasattr(extract, "digikey"):
        return extract.digikey(lines, pn, qty, r["unit"])
    if "automationdirect" in host and hasattr(extract, "automationdirect"):
        return extract.automationdirect(lines, pn, qty, r["unit"])
    return {}


def unit_at_qty(r, f):
    """List price per BOM unit at the BOM quantity, and a note on packs or lengths."""
    try:
        qty = float(r["qty"] or 0)
    except ValueError:
        qty = 0
    if "pack" in f:
        price, pack = f["pack"]
        if r["unit"].lower() in ("pack", "pk", "pkg", "package"):
            return price, f"; BOM counts packs"
        n = max(qty, 1)
        packs = math.ceil(n / pack)
        return round(packs * price / n, 4), f"; {n:g} needed = {packs} pack{'s' if packs > 1 else ''} (${packs * price:,.2f})"
    if "tiers" in f:
        mm = re.search(r"cut to (\d+(?:\.\d+)?)\s*mm", r["item"])
        if mm and "cm" in f["tiers"][0][0]:
            cm = float(mm.group(1)) / 10
            per = extract.tier_price(f["tiers"], math.ceil(cm))
            return round(cm * per, 2), f"; {cm:g} cm at ${per:.2f}/cm"
        per = extract.tier_price(f["tiers"], max(int(qty), 1))
        return per, ""
    if "unit_price" in f:
        return f["unit_price"], ""
    return None, ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write-boms", action="store_true")
    ap.add_argument("--before", default=None, help="git ref of the BOMs before the audit (default: merge base with origin/main)")
    a = ap.parse_args()
    before_ref = a.before or subprocess.run(["git", "merge-base", "HEAD", "origin/main"], cwd=ROOT,
                                            capture_output=True, text=True).stdout.strip()
    review = {}
    if REVIEW.exists():
        for rv in csv.DictReader(open(REVIEW, newline="")):
            review[rv["id"]] = {k: v for k, v in rv.items() if v not in ("", None)}
    cls = geometry_classes()
    record, per_file = [], {}
    for module, rel in SOURCES:
        cols, rows = read_csv_text(git_show(before_ref, rel))
        cur_cols, cur_rows = read_csv_text((ROOT / rel).read_text())
        cur = {r["id"]: r for r in cur_rows}
        out_cols = [c for c in cols if c not in NEW_COLS] + NEW_COLS
        out_rows = []
        # a review row with new_after adds a line after that id (a line that named two parts is split in two);
        # its "before" side is blank, and every field comes from the review
        added = {}
        for i, x in review.items():
            if x.get("new_after"):
                added.setdefault(x["new_after"], []).append(i)
        seq = []
        for b in rows:
            seq.append(b)
            for nid in added.get(b["id"], []):
                nb = {k: "" for k in b}
                nb.update({k: b[k] for k in ("subsystem", "traces_to", "origin") if k in b})
                nb.update({"id": nid, "status": "(new line)"})
                seq.append(nb)
        for b in seq:
            if not b["id"].strip():
                continue
            r = dict(cur.get(b["id"], b))
            rv = review.get(b["id"], {})
            # fixes to the part itself come first, so the page is read for the fixed part
            for k in ("vendor", "vendor_pn", "manufacturer", "manufacturer_pn", "link", "item", "spec", "qty", "unit",
                      "alternative", "cad_part", "status", "traces_to"):
                if k in rv:
                    r[k] = "" if rv[k] == "-" else rv[k]
            link = rv.get("verified_url", r["link"] or (f"https://www.mcmaster.com/{r['vendor_pn']}/"
                                                       if "mcmaster" in r["vendor"].lower() and r["vendor_pn"] else ""))
            f = page_facts(r, link) if rv.get("use_page", "yes") != "no" else {}
            unit, note = unit_at_qty(r, f)
            breaks = (f.get("breaks", "") + note).strip("; ")
            stock = f.get("stock", "")
            lead = f.get("lead")
            vend = r["vendor"].split(" (")[0] or "page"
            if unit is not None:
                r["unit_low_usd"] = r["unit_high_usd"] = f"{unit:.2f}" if unit >= 1 else f"{unit:.4f}".rstrip("0")
                r["price_basis"], r["price_date"] = "fetched", DATE
            if lead:
                r["lead_time_days_low"], r["lead_time_days_high"] = str(lead[0]), str(lead[1])
            if stock:
                r["lead_time_basis"] = f"{vend} page: {stock} (read {DATE})"
            # the hand review overrides
            for k in ("unit_low_usd", "unit_high_usd", "price_basis", "price_date", "lead_time_days_low",
                      "lead_time_days_high", "lead_time_basis", "quote_ref"):
                if k in rv:
                    r[k] = "" if rv[k] == "-" else rv[k]
            if "price_breaks" in rv:
                breaks = rv["price_breaks"]
            if rv.get("notes_add") and rv["notes_add"] not in r["notes"]:  # rows start from the current BOM: add once
                r["notes"] = (r["notes"].rstrip() + " " + rv["notes_add"]).strip()
            if "price_basis" not in rv and unit is None and r["price_basis"] == "fetched" and r["price_date"] < DATE:
                pass  # an earlier fetched price that this audit could not re-read keeps its own date
            r["verified_url"] = link if (f or rv.get("verified_url")) else rv.get("verified_url", "")
            r["verified_date"] = DATE if r["verified_url"] else ""
            r["part_check"] = rv.get("part_check", "yes" if f else "")
            r["price_breaks"] = breaks
            g_before = class_of(b, cls)
            r["geometry_class"] = rv.get("geometry_class", g_before)
            out_rows.append(r)
            record.append({
                "id": b["id"], "module": module, "item": r["item"][:80], "vendor": r["vendor"], "part": r["vendor_pn"] or r["manufacturer_pn"],
                "qty": r["qty"], "unit": r["unit"], "part_check": r["part_check"], "verified_url": r["verified_url"],
                "verified_date": r["verified_date"],
                "price_basis_before": b["price_basis"], "unit_low_before": b["unit_low_usd"], "unit_high_before": b["unit_high_usd"],
                "price_basis_after": r["price_basis"], "unit_low_after": r["unit_low_usd"], "unit_high_after": r["unit_high_usd"],
                "price_breaks": breaks, "stock_as_shown": stock or rv.get("stock_as_shown", ""),
                "lead_low_after": r["lead_time_days_low"], "lead_high_after": r["lead_time_days_high"],
                "lead_time_basis_after": r["lead_time_basis"], "lead_time_basis_before": b["lead_time_basis"],
                "status_before": b["status"], "status_after": r["status"],
                "geometry_before": g_before, "geometry_after": r["geometry_class"],
                "cad_part_before": b["cad_part"], "cad_part_after": r["cad_part"],
            })
        per_file[rel] = (out_cols, out_rows)
    RECORD.parent.mkdir(parents=True, exist_ok=True)
    with open(RECORD, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(record[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(record)
    print(f"{RECORD.relative_to(ROOT)}: {len(record)} lines")
    if a.write_boms:
        for rel, (cols, rows) in per_file.items():
            with open(ROOT / rel, "w", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n", extrasaction="ignore")
                w.writeheader()
                w.writerows(rows)
            print(f"wrote {rel} ({len(rows)} lines)")


if __name__ == "__main__":
    main()
