#!/usr/bin/env python3
"""Check the vendor landscape table and the unsent vendor inquiry drafts.

    python vendors/check_vendors.py            # check vendors/vendors.csv and outreach/vendors/*.txt
    python vendors/check_vendors.py --selftest # plant faults in temporary drafts and show each is caught
    python vendors/check_vendors.py --write-tables  # regenerate the vendor tables inside landscape.md

What it checks:

vendors/vendors.csv (one row per vendor)
  - required columns present; no duplicate vendor names or draft numbers
  - price band: numbers, low <= high; the basis is from a fixed vocabulary; ISO date
  - lead time: numbers in weeks, low <= high, with a basis
  - made_in filled in; contact_url is https
  - a row with a draft number points at an existing outreach/vendors/<NN>-<slug>.txt

outreach/vendors/*.txt (the drafts, in issue 9's format)
  - file name <NN>-<slug>.txt and listed in vendors.csv
  - line 1 "To:", line 2 "Subject:", line 3 blank, then the body
  - the body asks what Rob and Sterling want asked (debrief 08:04): what they sell, what they
    could do, cost, capabilities, lead time, precedent; plus the three questions from the national
    priorities mapping (interface, raw data export, where made) and says it is not an order
  - signed by Sterling; no email address, phone number or salutation to a named person anywhere;
    no leftover placeholders; US spelling; not too long

vendors/landscape.md
  - names every vendor in vendors.csv and links every draft
  - the per-category tables between <!-- table:KEY --> and <!-- /table:KEY --> match vendors.csv
    (they are generated from it: edit the CSV, then run --write-tables)

Exits 1 on any error. Warnings do not fail the check.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
import tempfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "vendors" / "vendors.csv"
DRAFTS = ROOT / "outreach" / "vendors"
LANDSCAPE = ROOT / "vendors" / "landscape.md"

COLUMNS = [
    "no", "vendor", "category", "capability", "sells", "models",
    "price_low_usd", "price_high_usd", "price_basis", "price_note", "price_date",
    "lead_weeks_low", "lead_weeks_high", "lead_basis",
    "precedent", "made_in", "us_presence", "interface", "contact_url", "draft", "sources",
]
PRICE_BASIS = {"fetched", "public-record", "listing", "search-snippet", "estimate", "quote", "not-found"}
LEAD_BASIS = {"stated", "public-record", "search-snippet", "estimate", "quote", "not-found"}

# Questions every draft must ask (debrief 08:04, plus proposal/national-priorities.md section 7).
REQUIRED_ASKS = {
    "what they sell": r"\b(which|what)\b[^.?\n]{0,60}\b(products?|systems?|instruments?|models?|configurations?|sensors?|detectors?|controllers?|robots?)\b",
    "what they could do (custom)": r"\bcustom|\bcould (you )?(build|supply|make|modify|adapt)|\bmodif(y|ied|ication)",
    "cost": r"budgetary (quote|price)|itemized (quote|price)|\bprice|\bcost",
    "capabilities": r"specification|capabilit|datasheet|data sheet|performance",
    "lead time": r"lead time",
    "precedent": r"precedent|similar|done (anything|something|this)|examples? of|references?",
    "interface (REQ-101)": r"\b(API|SDK|interface|protocol)s?\b",
    "raw data export (REQ-102)": r"raw data|\bexport",
    "where made (REQ-106)": r"(where|country)[^.?\n]{0,80}(made|manufactur|assembl|built)",
    "not an order": r"not a purchase order|no commitment|not a commitment|does not commit|makes no commitment",
}
BRITISH = [
    "colour", "colours", "aluminium", "centre", "centres", "grey", "modelling", "modelled", "licence",
    "organise", "organised", "organisation", "realise", "realised", "optimise", "optimised", "optimisation",
    "characterise", "characterised", "characterisation", "analyse", "analysed", "catalogue", "programme",
    "behaviour", "favour", "labour", "metre", "metres", "millimetre", "micrometre", "nanometre", "fibre",
    "litre", "litres", "vapour", "sulphur", "utilise", "utilised", "minimise", "maximise", "standardised",
    "authorise", "authorised", "recognise", "prioritise", "summarise", "defence", "travelled", "enquiry",
]
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = re.compile(r"(\+\d[\d\s().-]{8,}\d)|(\(?\b\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}\b)")
NAMED_SALUTATION = re.compile(r"^\s*(Dear|Hi|Hello)\s+(Mr|Ms|Mrs|Dr|Prof)\.?\s", re.I | re.M)
PLACEHOLDER = re.compile(r"<[^>\n]{1,60}>|\bTBD\b|\bTODO\b|\bXX+\b|\[\s*(name|address|vendor|date)[^\]]*\]", re.I)
NAME_RE = re.compile(r"^(\d{2})-([a-z0-9]+(?:-[a-z0-9]+)*)\.txt$")
MAX_WORDS, WARN_WORDS = 650, 520


def check_draft(path: Path, errors: list[str], warnings: list[str]) -> None:
    rel = path.relative_to(path.parents[2]) if len(path.parents) > 2 else path
    if not NAME_RE.match(path.name):
        errors.append(f"{rel}: file name must be <NN>-<slug>.txt (two digits, lowercase slug)")
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    if len(lines) < 4:
        errors.append(f"{rel}: too short to be a draft")
        return
    if not lines[0].startswith("To:"):
        errors.append(f"{rel}: line 1 must start with 'To:'")
    if not lines[1].startswith("Subject:") or len(lines[1].strip()) < 15:
        errors.append(f"{rel}: line 2 must be a 'Subject:' line with a subject")
    if lines[2].strip():
        errors.append(f"{rel}: line 3 must be blank")
    body = "\n".join(lines[3:])
    for label, pat in REQUIRED_ASKS.items():
        if not re.search(pat, body, flags=re.I):
            errors.append(f"{rel}: the body does not ask about {label}")
    tail = "\n".join(l for l in lines[-6:])
    if "Sterling Baird" not in tail:
        errors.append(f"{rel}: not signed by Sterling Baird (last lines)")
    if EMAIL.search(text):
        errors.append(f"{rel}: contains an email address (public repo: use roles and contact pages)")
    if PHONE.search(text):
        errors.append(f"{rel}: contains a phone number")
    if NAMED_SALUTATION.search(text):
        errors.append(f"{rel}: salutation names a person; address the role instead")
    m = PLACEHOLDER.search(text)
    if m:
        errors.append(f"{rel}: leftover placeholder {m.group(0)!r}")
    for w in BRITISH:
        if re.search(rf"\b{w}\b", text, flags=re.I):
            errors.append(f"{rel}: British spelling '{w}' (use US spelling)")
    n = len(body.split())
    if n > MAX_WORDS:
        errors.append(f"{rel}: body is {n} words (max {MAX_WORDS})")
    elif n > WARN_WORDS:
        warnings.append(f"{rel}: body is {n} words; consider trimming (warn above {WARN_WORDS})")


def num(s: str) -> float | None:
    s = (s or "").strip().replace(",", "")
    if not s:
        return None
    return float(s)


def check_csv(errors: list[str], warnings: list[str]) -> list[dict]:
    if not CSV_PATH.exists():
        errors.append("vendors/vendors.csv is missing")
        return []
    with CSV_PATH.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing = [c for c in COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            errors.append(f"vendors.csv: missing columns {missing}")
            return []
        rows = list(reader)
    seen_vendor, seen_no = set(), set()
    for i, r in enumerate(rows, start=2):
        tag = f"vendors.csv line {i} ({r['vendor']})"
        if not r["vendor"].strip():
            errors.append(f"vendors.csv line {i}: empty vendor")
        if r["vendor"] in seen_vendor:
            errors.append(f"{tag}: duplicate vendor")
        seen_vendor.add(r["vendor"])
        try:
            lo, hi = num(r["price_low_usd"]), num(r["price_high_usd"])
            if lo is not None and hi is not None and lo > hi:
                errors.append(f"{tag}: price low {lo} > high {hi}")
            if (lo is None) != (hi is None):
                errors.append(f"{tag}: give both ends of the price band or neither")
        except ValueError:
            errors.append(f"{tag}: price band is not numeric")
        if r["price_basis"] not in PRICE_BASIS:
            errors.append(f"{tag}: price_basis {r['price_basis']!r} not in {sorted(PRICE_BASIS)}")
        if r["price_basis"] != "not-found" and not r["price_low_usd"].strip():
            errors.append(f"{tag}: price_basis says {r['price_basis']} but no price is given")
        if r["price_basis"] not in ("not-found", "estimate") and not r["price_note"].strip():
            warnings.append(f"{tag}: price has no note saying where it came from")
        try:
            if r["price_date"].strip():
                date.fromisoformat(r["price_date"].strip())
        except ValueError:
            errors.append(f"{tag}: price_date {r['price_date']!r} is not YYYY-MM-DD")
        try:
            llo, lhi = num(r["lead_weeks_low"]), num(r["lead_weeks_high"])
            if llo is not None and lhi is not None and llo > lhi:
                errors.append(f"{tag}: lead time low > high")
        except ValueError:
            errors.append(f"{tag}: lead time is not numeric")
        if r["lead_basis"] not in LEAD_BASIS:
            errors.append(f"{tag}: lead_basis {r['lead_basis']!r} not in {sorted(LEAD_BASIS)}")
        if not r["made_in"].strip():
            errors.append(f"{tag}: made_in is empty (write 'not found' if unknown)")
        if not r["contact_url"].startswith("https://"):
            errors.append(f"{tag}: contact_url must be an https URL")
        for col in COLUMNS:
            if EMAIL.search(r.get(col, "") or ""):
                errors.append(f"{tag}: column {col} contains an email address")
        no = r["no"].strip()
        if no:
            if not re.fullmatch(r"\d{2}", no):
                errors.append(f"{tag}: draft number {no!r} must be two digits")
            if no in seen_no:
                errors.append(f"{tag}: duplicate draft number {no}")
            seen_no.add(no)
            d = r["draft"].strip()
            if not d.startswith(f"outreach/vendors/{no}-") or not d.endswith(".txt"):
                errors.append(f"{tag}: draft path {d!r} must be outreach/vendors/{no}-<slug>.txt")
            elif not (ROOT / d).exists():
                errors.append(f"{tag}: draft {d} does not exist")
        elif r["draft"].strip():
            errors.append(f"{tag}: a draft path needs a draft number")
    return rows


# The landscape's per-category tables are generated from vendors.csv, never edited by hand.
SECTIONS = {
    "cvd": ("cvd-system", "hot-zone"),
    "nano": ("nanoindentation", "micromechanical-frame", "indenter-tips", "frame-parts"),
    "optics": ("height-sensor", "imaging", "thin-film-metrology", "raman", "pyrometer", "mass-balance"),
    "robots": ("robot", "robot-accessory"),
    "gas": ("gas-detection", "gas-safety-hardware", "gas-cabinet", "gas-supply", "mfc", "h2-generator"),
}
TABLE_RE = re.compile(r"(<!-- table:(\w+) -->\n)(.*?)(<!-- /table:\2 -->)", re.S)


def _usd(x: float) -> str:
    if x >= 10000:
        return f"${x / 1000:,.0f}k"
    if x >= 1000:
        return f"${x / 1000:.1f}k"
    return f"${x:,.0f}"


def _cell(s: str) -> str:
    return " ".join(s.replace("|", "/").split()) or "not found"


def render_table(rows: list[dict], key: str) -> str:
    cats = SECTIONS[key]
    out = ["| Draft | Vendor | Sells | Price band (basis) | Lead time (basis) | Precedent | Made in | Interface |",
           "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        if r["category"] not in cats:
            continue
        d = r["draft"].strip()
        draft = f"[{r['no']}](../{d})" if d else "none"
        lo, hi = num(r["price_low_usd"]), num(r["price_high_usd"])
        if lo is None:
            price = "not found"
        else:
            band = _usd(lo) if lo == hi else f"{_usd(lo)} to {_usd(hi)}"
            price = f"{band} ({r['price_basis']})"
        llo, lhi = num(r["lead_weeks_low"]), num(r["lead_weeks_high"])
        if llo is None:
            lead = "not found"
        else:
            span = f"{llo:g}" if llo == lhi else f"{llo:g} to {lhi:g}"
            lead = f"{span} wk ({r['lead_basis']})"
        out.append("| " + " | ".join([draft, _cell(r["vendor"]), _cell(r["sells"]), price, lead,
                                      _cell(r["precedent"]), _cell(r["made_in"]), _cell(r["interface"])]) + " |")
    return "\n".join(out) + "\n"


def check_tables(rows: list[dict], text: str, errors: list[str]) -> str:
    """Return the text with regenerated tables; record an error for each stale or missing one."""
    covered = {c for cats in SECTIONS.values() for c in cats}
    for r in rows:
        if r["category"] not in covered:
            errors.append(f"vendors.csv: category {r['category']!r} ({r['vendor']}) has no landscape table")
    found = set()

    def sub(m: re.Match) -> str:
        key = m.group(2)
        found.add(key)
        if key not in SECTIONS:
            errors.append(f"landscape.md: unknown table {key!r}")
            return m.group(0)
        new = render_table(rows, key)
        if m.group(3) != new:
            errors.append(f"landscape.md: table {key!r} is stale; run check_vendors.py --write-tables")
        return m.group(1) + new + m.group(4)

    text = TABLE_RE.sub(sub, text)
    for key in SECTIONS:
        if key not in found:
            errors.append(f"landscape.md: missing table markers for {key!r}")
    return text


def run(errors: list[str], warnings: list[str], write_tables: bool = False) -> None:
    rows = check_csv(errors, warnings)
    listed = {r["draft"].strip() for r in rows if r["draft"].strip()}
    files = sorted(DRAFTS.glob("*.txt")) if DRAFTS.exists() else []
    for p in files:
        check_draft(p, errors, warnings)
        rel = str(p.relative_to(ROOT))
        if rel not in listed:
            errors.append(f"{rel}: not listed in vendors.csv")
    if LANDSCAPE.exists():
        text = LANDSCAPE.read_text(encoding="utf-8")
        table_errors: list[str] = []
        new_text = check_tables(rows, text, table_errors)
        if write_tables:
            LANDSCAPE.write_text(new_text, encoding="utf-8")
            print("rewrote the tables in vendors/landscape.md")
            table_errors = [e for e in table_errors if "is stale" not in e]
            text = new_text
        errors.extend(table_errors)
        for r in rows:
            if r["vendor"] not in text:
                errors.append(f"landscape.md does not name {r['vendor']}")
        for d in sorted(listed):
            if Path(d).name not in text:
                errors.append(f"landscape.md does not link {d}")
    else:
        errors.append("vendors/landscape.md is missing")
    print(f"vendors.csv: {len(rows)} vendors, {len(listed)} with drafts; {len(files)} draft files")


GOOD = """To: Sales, Example Corp (contact page: https://example.com/contact)
Subject: Budgetary quote and lead time for an example sensor (BYU, NSF instrumentation proposal)

Hello,

Which of your sensors fits this, and could you build a custom version? Please send the
specifications, an itemized budgetary quote (this is not a purchase order and makes no commitment),
the lead time, whether you have done anything similar, whether there is a documented API or
protocol, whether raw data can be exported, and where the product is made.

Thank you,

Sterling Baird
Mechanical Engineering, Brigham Young University
"""
FAULTS = {
    "no Subject line": lambda t: t.replace("Subject:", "Re:", 1),
    "email address": lambda t: t.replace("Hello,", "Hello, (reply to someone@example.com)"),
    "phone number": lambda t: t.replace("Hello,", "Hello, call 801-555-0100"),
    "British spelling": lambda t: t.replace("specifications", "specifications and colour options"),
    "no lead-time question": lambda t: t.replace("the lead time, ", ""),
    "no where-made question": lambda t: t.replace(", and where the product is made", ""),
    "not signed": lambda t: t.replace("Sterling Baird", "The team"),
    "placeholder": lambda t: t.replace("Hello,", "Hello <name>,"),
    "named salutation": lambda t: t.replace("Hello,", "Dear Dr. Smith,"),
}


def selftest() -> int:
    bad = 0
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp) / "outreach" / "vendors"
        d.mkdir(parents=True)
        p = d / "01-example.txt"
        p.write_text(GOOD, encoding="utf-8")
        e, w = [], []
        check_draft(p, e, w)
        print(f"clean draft: {'pass' if not e else 'FAIL ' + str(e)}")
        bad += bool(e)
        for label, fault in FAULTS.items():
            p.write_text(fault(GOOD), encoding="utf-8")
            e, w = [], []
            check_draft(p, e, w)
            caught = bool(e)
            print(f"planted fault '{label}': {'caught' if caught else 'MISSED'}")
            bad += not caught
        p2 = d / "1-Example.txt"
        p2.write_text(GOOD, encoding="utf-8")
        e, w = [], []
        check_draft(p2, e, w)
        print(f"planted fault 'bad file name': {'caught' if e else 'MISSED'}")
        bad += not e
    row = {c: "" for c in COLUMNS}
    row.update(no="01", vendor="Example Corp", category="robot", sells="arms", price_low_usd="100",
               price_high_usd="200", price_basis="estimate", lead_basis="not-found", made_in="US",
               draft="outreach/vendors/01-example.txt")
    fresh = "<!-- table:robots -->\n" + render_table([row], "robots") + "<!-- /table:robots -->"
    e = []
    check_tables([row], fresh, e)
    stale_ok = not any("robots" in x for x in e)
    e = []
    check_tables([row], fresh.replace("$100 to $200", "$100 to $900"), e)
    stale_caught = any("is stale" in x for x in e)
    print(f"fresh table: {'pass' if stale_ok else 'FAIL'}; planted fault 'stale table': {'caught' if stale_caught else 'MISSED'}")
    bad += (not stale_ok) + (not stale_caught)
    print("selftest:", "pass" if not bad else f"FAIL ({bad})")
    return 1 if bad else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true", help="plant faults in temporary drafts and check each is caught")
    ap.add_argument("--write-tables", action="store_true", help="regenerate the vendor tables in landscape.md from vendors.csv")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    errors: list[str] = []
    warnings: list[str] = []
    run(errors, warnings, write_tables=a.write_tables)
    for w in warnings:
        print("WARN", w)
    for e in errors:
        print("ERROR", e)
    print("result:", "pass" if not errors else f"FAIL ({len(errors)} errors)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
