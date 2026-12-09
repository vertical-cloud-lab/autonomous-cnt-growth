#!/usr/bin/env python3
"""Build and check the science-case bibliography from bib.csv, Crossref and the question files.

    python science/literature/build_bib.py            # check, then write bibliography.md and references.bib
    python science/literature/build_bib.py --offline  # use only the committed Crossref cache

Reads science/literature/bib.csv (one row per paper: key, doi, topic, access, route, supports, where,
used_in). route says how the text was read: oa (open access), byu-network (BYU's subscription,
through the lab Pi browser) or abstract (abstract or publisher summary only). For each DOI it fetches the Crossref record (cached in crossref-cache.json, so a rebuild
needs no network) and writes:

  science/bibliography.md            grouped by topic, each entry with its DOI link, access tag,
                                     what it supports and where in the paper
  science/literature/references.bib  BibTeX built from the Crossref records

It exits 1 when:
  - a DOI does not resolve at Crossref (arXiv DOIs, 10.48550/..., at DataCite), or a key or DOI
    appears twice;
  - the access tag is not verified-full-text, abstract-only or metadata-only;
  - a row's used_in names a question id that is not in requirements/questions.yaml;
  - a DOI cited in science/questions.md or requirements/questions.yaml is not in bib.csv.
The User-Agent is a generic client name (no contact details).
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LIT = ROOT / "science" / "literature"
CACHE = LIT / "crossref-cache.json"
ACCESS = {"verified-full-text", "abstract-only", "metadata-only"}
ROUTES = {"oa": "open access", "byu-network": "BYU network", "abstract": "abstract only", "": ""}
TOPICS = [
    ("precedent", "Precedent: automated, high-throughput and closed-loop CNT synthesis"),
    ("autonomy", "Self-driving laboratories and autonomous experimentation"),
    ("kinetics", "Growth kinetics, catalyst lifetime and termination"),
    ("structure", "Density, alignment and population evolution"),
    ("variability", "Run-to-run variability"),
    ("insitu", "In-situ measurements during growth"),
    ("mechanics", "Forest mechanics"),
    ("load", "Growth under load and growth-induced stress"),
    ("porosity", "Porosity and mass density"),
    ("infiltration", "Coated and infiltrated forests; BYU's CNT-templated microfabrication"),
    ("substrates", "Growth on metal substrates"),
    ("review", "Reviews"),
]
DOI_RE = re.compile(r"10\.\d{4,9}/[^\s\"'<>\]\)|,;]+", re.I)
UA = "science-bib-check/0.1"


def clean_doi(d: str) -> str:
    return d.strip().rstrip(".").lower()


def fetch_datacite(doi: str) -> dict | None:
    """arXiv DOIs (10.48550/...) are registered with DataCite, not Crossref: map to Crossref's fields."""
    url = "https://api.datacite.org/dois/" + urllib.parse.quote(doi, safe="/")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            a = json.load(r)["data"]["attributes"]
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise SystemExit(f"DataCite error {e.code} for {doi}")
    return {
        "DOI": a["doi"],
        "title": [t["title"] for t in a.get("titles", [])][:1],
        "author": [{"family": c.get("familyName", c.get("name", "")), "given": c.get("givenName", "")}
                   for c in a.get("creators", [])],
        "issued": {"date-parts": [[a.get("publicationYear")]]},
        "container-title": [a.get("publisher") or "arXiv"],
        "type": "posted-content",
        "registration-agency": "DataCite",
    }


def fetch(doi: str) -> dict | None:
    if doi.startswith("10.48550/"):
        return fetch_datacite(doi)
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)["message"]
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(3 + 5 * attempt)
        except (urllib.error.URLError, TimeoutError):
            time.sleep(3 + 5 * attempt)
    raise SystemExit(f"Crossref unreachable for {doi}; rerun later or use --offline")


def authors(m: dict, n: int = 99) -> list[str]:
    out = []
    for a in m.get("author", []):
        if "family" in a:
            out.append(f"{a['family']}, {a.get('given', '')}".strip(", "))
        elif "name" in a:
            out.append(a["name"])
    return out[:n]


def year(m: dict) -> str:
    for k in ("published-print", "published-online", "issued", "created"):
        parts = (m.get(k) or {}).get("date-parts") or [[None]]
        if parts and parts[0] and parts[0][0]:
            return str(parts[0][0])
    return "n.d."


def short_authors(m: dict) -> str:
    a = [x.split(",")[0] for x in authors(m)]
    if not a:
        return "Anon."
    if len(a) == 1:
        return a[0]
    if len(a) == 2:
        return f"{a[0]} and {a[1]}"
    return f"{a[0]} et al."


def journal(m: dict) -> str:
    ct = m.get("container-title") or []
    return ct[0] if ct else (m.get("publisher") or "")


def locator(m: dict) -> str:
    vol, page = m.get("volume"), m.get("page") or m.get("article-number")
    s = f" {vol}" if vol else ""
    if page:
        s += f", {page}"
    return s


def title(m: dict) -> str:
    t = (m.get("title") or [""])[0]
    return re.sub(r"<[^>]+>", "", re.sub(r"\s+", " ", t)).strip()


def bibtex(key: str, m: dict) -> str:
    kind = "article" if m.get("type") == "journal-article" else "misc"
    fields = {
        "author": " and ".join(authors(m)),
        "title": "{" + title(m) + "}",
        "journal": journal(m),
        "year": year(m),
        "volume": m.get("volume", ""),
        "pages": m.get("page") or m.get("article-number", ""),
        "doi": m.get("DOI", ""),
    }
    body = ",\n".join(f"  {k} = {{{v}}}" if not v.startswith("{") else f"  {k} = {v}"
                      for k, v in fields.items() if v)
    return f"@{kind}{{{key},\n{body}\n}}\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--offline", action="store_true")
    a = ap.parse_args()
    errors: list[str] = []
    rows = list(csv.DictReader((LIT / "bib.csv").open(newline="")))
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}

    import yaml  # PyYAML
    qfile = ROOT / "requirements" / "questions.yaml"
    qids = {q["id"] for q in (yaml.safe_load(qfile.read_text()) or [])} if qfile.exists() else set()

    seen_keys, seen_dois = set(), set()
    for r in rows:
        key, doi = r["key"].strip(), clean_doi(r["doi"])
        if key in seen_keys:
            errors.append(f"duplicate key {key}")
        if doi in seen_dois:
            errors.append(f"duplicate DOI {doi}")
        seen_keys.add(key)
        seen_dois.add(doi)
        if r["access"].strip() not in ACCESS:
            errors.append(f"{key}: access '{r['access']}' not in {sorted(ACCESS)}")
        if r.get("route", "").strip() not in ROUTES:
            errors.append(f"{key}: route '{r.get('route')}' not in {sorted(k for k in ROUTES if k)}")
        if r["access"].strip() == "verified-full-text" and r.get("route", "").strip() not in ("oa", "byu-network"):
            errors.append(f"{key}: verified-full-text needs route oa or byu-network")
        if r["topic"].strip() not in dict(TOPICS):
            errors.append(f"{key}: topic '{r['topic']}' not in {[t for t, _ in TOPICS]}")
        for q in [x for x in re.split(r"[;\s]+", r.get("used_in", "")) if x]:
            if q.startswith("SQ-") and q not in qids:
                errors.append(f"{key}: used_in {q}, which is not in requirements/questions.yaml")
        if doi not in cache:
            if a.offline:
                errors.append(f"{key}: {doi} not in the Crossref cache (run without --offline)")
                continue
            cache[doi] = fetch(doi)
            time.sleep(1.0)  # about one request per second: Crossref rate-limits faster loops
        if cache[doi] is None:
            errors.append(f"{key}: DOI {doi} does not resolve at Crossref")
    CACHE.write_text(json.dumps(dict(sorted(cache.items())), indent=1, sort_keys=True) + "\n")

    cited: set[str] = set()
    for f in [ROOT / "science" / "questions.md", qfile]:
        if f.exists():
            cited |= {clean_doi(d) for d in DOI_RE.findall(f.read_text())}
    for d in sorted(cited - seen_dois):
        errors.append(f"DOI {d} is cited in the question files but missing from bib.csv")

    by_topic: dict[str, list[tuple[str, dict, dict]]] = {t: [] for t, _ in TOPICS}
    for r in rows:
        m = cache.get(clean_doi(r["doi"]))
        if m:
            by_topic[r["topic"].strip()].append((r["key"].strip(), r, m))
    lines = [
        "# Bibliography: science case and precedent",
        "",
        "Generated by [`literature/build_bib.py`](literature/build_bib.py) from",
        "[`literature/bib.csv`](literature/bib.csv) and Crossref; edit the CSV, not this file. DOIs only:",
        "no publisher PDFs are kept in this repository. Access tags: **verified-full-text** (the claim was",
        "checked in the paper's full text), **abstract-only** (only the abstract or publisher",
        "summary could be read; a key claim resting on it says so) and **metadata-only** (cited for its",
        "existence or topic, claim not checked). Full text came either open access or through BYU's",
        "subscriptions, read in the lab Pi browser one paper at a time. The search log is in",
        "[`literature/sources.md`](literature/sources.md).",
        "",
        f"{len(rows)} papers.",
        "",
    ]
    for t, heading in TOPICS:
        items = sorted(by_topic[t], key=lambda x: (year(x[2]), short_authors(x[2])))
        if not items:
            continue
        lines += [f"## {heading}", ""]
        for key, r, m in items:
            doi = m.get("DOI", r["doi"]).lower()
            used = f" Used in: {r['used_in']}." if r.get("used_in", "").strip() else ""
            where = f" ({r['where'].strip()})" if r.get("where", "").strip() else ""
            route = ROUTES.get(r.get("route", "").strip(), "")
            route = f" ({route})" if route and r["access"].strip() == "verified-full-text" else ""
            lines.append(
                f"- <a id=\"{key}\"></a>**{short_authors(m)} ({year(m)})**, {title(m)}. "
                f"*{journal(m)}*{locator(m)}. [doi:{doi}](https://doi.org/{doi}). "
                f"`{r['access'].strip()}`{route}. {r['supports'].strip()}{where}.{used}"
            )
        lines.append("")
    (ROOT / "science" / "bibliography.md").write_text("\n".join(lines))
    (LIT / "references.bib").write_text("".join(
        bibtex(r["key"].strip(), cache[clean_doi(r["doi"])]) for r in rows if cache.get(clean_doi(r["doi"]))))
    print(f"{len(rows)} entries, {len(cited)} DOIs cited in the question files, {len(errors)} errors")
    for e in errors:
        print("ERROR", e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
