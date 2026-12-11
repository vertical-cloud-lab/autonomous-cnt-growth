#!/usr/bin/env python3
"""Re-check the references behind the five validation datasets that batch 2 held back.

    python simulation/validation-data/verification/check_held_back_refs.py               # full check
    python simulation/validation-data/verification/check_held_back_refs.py --no-network  # keys and doi cells only

Batch 2 (commit 4907071) listed five datasets in INDEX.csv whose CSVs were not in the tree until batch 3
(commit 6d7ab57) wrote their missing references. For each of the five, this script

1. lists every source_key, the rows that use it and the row's doi cell;
2. finds the references.md entries (bullets that start `- **key**:`) holding the key and says in which
   folder. check_datasets.py accepts a key if `**key**` appears anywhere in any references.md, so the
   script also flags a key found only in another topic folder, or only as a bold word that is not an
   entry head (a match by accident);
3. checks the doi cell against the first link of each matching entry;
4. asks Crossref (public API, no key, at most about one request per second) about every DOI in the rows,
   in the matching entries and in the CSV header, and compares title, authors, year, journal, volume
   and pages with the entry; a DOI cited in passing (a journal version of a thesis, a paper named in the
   header notes) is compared with the text just before it;
5. fetches each BYU ScholarsArchive landing page used as a source and compares its citation metadata
   (title, author, year, degree, department) with the entry.

It prints Markdown tables and exits 1 if anything does not match or could not be checked. It only
requests public pages and reads no secret.
"""
from __future__ import annotations

import argparse
import html
import re
import sys
import time
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
VD = HERE.parent
sys.path.insert(0, str(VD))
from check_datasets import parse  # noqa: E402  (the checker's own header and row parser)

DATASETS = [
    "forest-mechanics/forest_mechanics_anisotropy.csv",
    "forest-mechanics/forest_mechanics_temperature.csv",
    "growth/byu_baseline_growth.csv",
    "growth/byu_forest_density.csv",
    "growth/run_to_run_variation.csv",
]
CROSSREF = "https://api.crossref.org/works/"
UA_API = {"User-Agent": "validation-data-check/1.0"}
UA_WEB = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/124.0 Safari/537.36"}
DOI_RE = re.compile(r"10\.\d{4,9}/[^\s,;)\"]+")
LINK_RE = re.compile(r"https?://[^\s,;)\"]+")
ENTRY_RE = re.compile(r"^- \*\*(?P<key>[^*]+)\*\*:\s*(?P<body>.*)$")
YEAR_RE = re.compile(r"(?<![\w-])(?:19|20)\d{2}(?![\w-])")
VOLPAGE_RE = re.compile(r"(?<![\w.])(\d+),\s*([A-Za-z]?\d+(?:[-\u2013]\d+)?)(?![\w-])")
STOP = {"of", "the", "and", "in", "for", "on", "a", "an"}
_last_request = {"crossref": 0.0, "web": 0.0}


# ----------------------------------------------------------------------------- text helpers
def fold(s: str) -> str:
    """Lower case, accents removed, dashes unified, HTML tags dropped."""
    s = re.sub(r"<[^>]+>", "", s or "")
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub("[\u2010-\u2015\u2212]", "-", s).lower()


def norm_title(s: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9]+", " ", fold(s)).split())


def norm_name(s: str) -> str:
    return re.sub(r"[^a-z]", "", fold(s))


def words(s: str) -> list[str]:
    return [w for w in re.findall(r"[a-z0-9]+", fold(s).replace(".", "")) if w not in STOP]


def is_subsequence(a: str, b: str) -> bool:
    it = iter(b)
    return all(ch in it for ch in a)


def abbrev_matches(abbrev: str, full: str) -> bool:
    """'Rev. Sci. Instrum.' matches 'Review of Scientific Instruments' (each word, in order)."""
    aw, fw = words(abbrev), words(full)
    j = 0
    for w in aw:
        while j < len(fw) and not (fw[j][0] == w[0] and is_subsequence(w, fw[j])):
            j += 1
        if j == len(fw):
            return False
        j += 1
    return bool(aw)


def first_page(page: str | None) -> str | None:
    return re.split(r"[-\u2013]", page)[0] if page else None


# ----------------------------------------------------------------------------- network
def get(url: str, headers: dict, kind: str, pause: float):
    import requests  # imported here so --no-network runs without it

    wait = pause - (time.time() - _last_request[kind])
    if wait > 0:
        time.sleep(wait)
    try:
        r = requests.get(url, headers=headers, timeout=45)
    except requests.RequestException as e:
        _last_request[kind] = time.time()
        return None, f"request failed: {type(e).__name__}"
    _last_request[kind] = time.time()
    return r, None


_crossref_cache: dict[str, dict] = {}


def crossref(doi: str) -> dict:
    if doi in _crossref_cache:
        return _crossref_cache[doi]
    r, err = get(CROSSREF + doi, UA_API, "crossref", 1.1)
    if err:
        out = {"error": err}
    elif r.status_code != 200 or not r.headers.get("content-type", "").startswith("application/json"):
        out = {"error": f"HTTP {r.status_code}: {r.text[:80].strip()}"}
    else:
        m = r.json()["message"]

        def year(k):
            v = (m.get(k) or {}).get("date-parts") or [[None]]
            return v[0][0]

        container = (m.get("container-title") or [""])[0]
        vol = m.get("volume")
        if not vol:
            mv = re.match(r"Volume (\d+)\b", container)
            vol = mv.group(1) if mv else None
        out = {
            "title": (m.get("title") or [""])[0],
            "families": [a.get("family") or a.get("name") or "" for a in m.get("author", [])],
            "givens": [a.get("given", "") for a in m.get("author", [])],
            "years": {k: year(k) for k in ("issued", "published-print", "published-online", "created")},
            "container": container,
            "short": (m.get("short-container-title") or [""])[0],
            "volume": vol,
            "page": m.get("page") or m.get("article-number"),
            "type": m.get("type", ""),
        }
    _crossref_cache[doi] = out
    return out


_landing_cache: dict[str, dict] = {}


def landing(url: str) -> dict:
    if url in _landing_cache:
        return _landing_cache[url]
    r, err = get(url, UA_WEB, "web", 2.0)
    if err:
        out = {"error": err}
    else:
        text = r.text
        page_title = re.search(r"<title>(.*?)</title>", text, re.S)
        page_title = " ".join(html.unescape(page_title.group(1)).split()) if page_title else ""
        if r.status_code != 200 or page_title.startswith("Just a moment"):
            out = {"error": f"HTTP {r.status_code}, page title '{page_title[:60]}'"}
        else:
            meta: dict[str, list[str]] = {}
            for k, v in re.findall(r'<meta name="bepress_citation_([a-z_]+)" content="([^"]*)"', text):
                meta.setdefault(k, []).append(html.unescape(v))

            def field(div_id):
                m = re.search(rf"<div id='{div_id}' class='element'>.*?<p>(.*?)</p>", text, re.S)
                return " ".join(html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).split()) if m else ""

            out = {"status": r.status_code, "title": (meta.get("title") or [""])[0],
                   "authors": meta.get("author", []), "date": (meta.get("date") or [""])[0],
                   "degree": (meta.get("dissertation_name") or [""])[0] or field("degree_name"),
                   "department": field("college_department"), "submitted": field("publication_date")}
    _landing_cache[url] = out
    return out


# ----------------------------------------------------------------------------- references.md
def load_entries():
    """key -> entries [{file, line, body}], and key -> places where **key** is not an entry head."""
    entries: dict[str, list[dict]] = {}
    stray: dict[str, list[str]] = {}
    for f in sorted(VD.rglob("references.md")):
        rel = f.relative_to(VD).as_posix()
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            head = ENTRY_RE.match(line)
            if head:
                entries.setdefault(head["key"], []).append({"file": rel, "line": n, "body": head["body"]})
            for b in re.finditer(r"\*\*([^*]+)\*\*", line):
                if not (head and b.start() == 2 and b.group(1) == head["key"]):
                    stray.setdefault(b.group(1), []).append(f"{rel}:{n}")
    return entries, stray


def split_entry(body: str) -> dict:
    """Authors, quoted title, citation text before the first link, first link, and DOIs with context."""
    m = re.match(r'(?P<authors>[^"]*?),?\s*"(?P<title>[^"]+)",?\s*(?P<rest>.*)$', body)
    if not m:
        return {"authors": "", "title": "", "cite": body, "link": "", "dois": []}
    rest = m["rest"]
    link = LINK_RE.search(rest)
    cite = rest[: link.start()] if link else rest
    first = link.group(0).rstrip(".") if link else ""
    dois = []
    for d in DOI_RE.finditer(body):
        doi = d.group(0).rstrip(".")
        start = body.rfind("https://doi.org/", 0, d.start() + 1)
        start = start if start >= 0 and d.start() - start == len("https://doi.org/") else d.start()
        ctx = body[max(0, start - 160): start]
        dois.append((doi, ctx[ctx.rfind("; ") + 2:] if "; " in ctx else ctx))
    return {"authors": m["authors"], "title": m["title"], "cite": cite, "link": first, "dois": dois}


def entry_surnames(authors: str) -> tuple[list[str], bool]:
    s = authors.strip().rstrip(",")
    etal = bool(re.search(r"\bet al\.?$", s))
    s = re.sub(r",?\s*et al\.?$", "", s)
    out = []
    for a in (x.strip() for x in s.split(",")):
        if not a:
            continue
        parts = a.split()
        out.append(" ".join(parts[:-1]) if len(parts) > 1 and re.fullmatch(r"[A-Z][A-Z-]*", parts[-1]) else a)
    return out, etal


def link_id(s: str) -> str:
    s = s.strip().rstrip("/.")
    s = re.sub(r"^https?://(dx\.)?doi\.org/", "", s)
    return s.lower() if s.startswith("10.") else re.sub(r"^http://", "https://", s)


# ----------------------------------------------------------------------------- comparisons
def compare_article(e: dict, cr: dict) -> tuple[list[str], list[str]]:
    """Problems and notes for a journal or proceedings entry against its Crossref record."""
    probs, notes = [], []
    if norm_title(e["title"]) != norm_title(cr["title"]):
        probs.append(f"title differs (Crossref: '{cr['title'][:70]}')")
    sur, etal = entry_surnames(e["authors"])
    fam = cr["families"]
    for i, s in enumerate(sur):
        if i >= len(fam):
            probs.append(f"author {i + 1} '{s}' not in Crossref ({len(fam)} authors)")
        elif norm_name(s) != norm_name(fam[i]):
            probs.append(f"author {i + 1} '{s}' vs Crossref family name '{fam[i]}'")
    if etal and len(sur) >= len(fam):
        probs.append("'et al.' but every Crossref author is listed")
    if not etal and len(sur) != len(fam):
        probs.append(f"{len(sur)} authors listed, Crossref has {len(fam)}")
    notes.append(f"{len(sur)}{' + et al.' if etal else ''} / {len(fam)} authors")
    ys = {y for k, y in cr["years"].items() if k != "created" and y}
    years = [int(y) for y in YEAR_RE.findall(e["cite"])]
    if not years:
        probs.append("no year in the entry")
    elif years[0] not in ys:
        probs.append(f"year {years[0]} not in Crossref {sorted(ys)}")
    for y in years[1:]:
        if y not in ys:
            notes.append(f"entry also gives {y}; Crossref record created {cr['years']['created']}")
    vp = VOLPAGE_RE.search(e["cite"])
    if vp:
        journal = e["cite"][: vp.start()].strip(" ,")
        if not (abbrev_matches(journal, cr["container"]) or abbrev_matches(journal, cr["short"])):
            probs.append(f"journal '{journal}' vs Crossref '{cr['container']}'")
        if cr["volume"] and vp.group(1) != str(cr["volume"]):
            probs.append(f"volume {vp.group(1)} vs Crossref {cr['volume']}")
        if cr["page"]:
            ep = vp.group(2).replace("\u2013", "-")
            cp = cr["page"].replace("\u2013", "-")
            if ("-" in ep and ep != cp) or first_page(ep) != first_page(cp):
                probs.append(f"pages {ep} vs Crossref {cp}")
    else:
        mv = re.search(r"\bVol\. (\d+)", e["cite"])
        if mv and cr["volume"] and mv.group(1) != str(cr["volume"]):
            probs.append(f"Vol. {mv.group(1)} vs Crossref {cr['volume']}")
        notes.append(f"no 'volume, pages' in the entry; Crossref: {cr['container']}, {cr['page']}")
    return probs, notes


def compare_context(ctx: str, cr: dict) -> tuple[list[str], list[str]]:
    """A DOI cited in passing: compare with the text just before it."""
    probs, notes = [], []
    fam = cr["families"]
    if fam and norm_name(fam[0]) not in norm_name(ctx):
        probs.append(f"first author '{fam[0]}' not in the citing text")
    found = sum(1 for f in fam if f and norm_name(f) in norm_name(ctx))
    notes.append(f"{found} of {len(fam)} Crossref surnames in the citing text")
    ys = {y for k, y in cr["years"].items() if k != "created" and y}
    years = [int(y) for y in YEAR_RE.findall(ctx)]
    if years and years[-1] not in ys:
        probs.append(f"year {years[-1]} not in Crossref {sorted(ys)}")
    if not years:
        notes.append("no year stated")
    vp = VOLPAGE_RE.search(ctx)
    if vp:
        if cr["volume"] and vp.group(1) != str(cr["volume"]):
            probs.append(f"volume {vp.group(1)} vs Crossref {cr['volume']}")
        if cr["page"] and first_page(vp.group(2)) != first_page(cr["page"]):
            probs.append(f"page {vp.group(2)} vs Crossref {cr['page']}")
    else:
        notes.append("no 'volume, page' stated")
    return probs, notes


def compare_thesis(e: dict, lp: dict) -> list[str]:
    probs = []
    if norm_title(e["title"]) != norm_title(lp["title"]):
        probs.append(f"title differs (landing page: '{lp['title'][:70]}')")
    sur, _ = entry_surnames(e["authors"])
    if not lp["authors"]:
        probs.append("no author on the landing page")
    else:
        fam, _, given = lp["authors"][0].partition(",")
        initials = "".join(w[0] for w in given.split() if w[:1].isalpha()).upper()
        e_init = e["authors"].split()[-1] if e["authors"].split() else ""
        if norm_name(sur[0] if sur else "") != norm_name(fam):
            probs.append(f"author '{e['authors']}' vs '{lp['authors'][0]}'")
        elif e_init and initials and e_init != initials:
            probs.append(f"initials {e_init} vs {initials} ('{lp['authors'][0]}')")
    years = YEAR_RE.findall(e["cite"])
    if not years or years[0] != lp["date"][:4]:
        probs.append(f"year {years[0] if years else 'none'} vs landing page {lp['date']}")
    deg = "PhD" if re.search(r"PhD|dissertation", e["cite"]) else "MS" if "MS thesis" in e["cite"] else ""
    if deg and lp["degree"] and deg != lp["degree"]:
        probs.append(f"degree {deg} vs {lp['degree']}")
    dept = re.search(r"thesis \(([^)]+)\)", e["cite"])
    if dept and dept.group(1) not in lp["department"]:
        probs.append(f"department '{dept.group(1)}' vs '{lp['department']}'")
    return probs


def entries_disagree(ents: list[dict]) -> list[str]:
    """The same key in several references.md files: title, authors, year, link and PDF page count must agree."""
    def facts(e):
        p = split_entry(e["body"])
        pages = re.search(r"\((\d+) PDF pages", p["cite"])
        years = YEAR_RE.findall(p["cite"])
        return {"title": norm_title(p["title"]), "first author": entry_surnames(p["authors"])[0][:1],
                "year": years[:1], "link": link_id(p["link"]), "PDF pages": pages.group(1) if pages else None}
    out = []
    base = facts(ents[0])
    for e in ents[1:]:
        f = facts(e)
        for k, v in f.items():
            if v != base[k] and v is not None and base[k] is not None:
                out.append(f"entries disagree on {k}: {ents[0]['file']}:{ents[0]['line']} '{base[k]}' vs "
                           f"{e['file']}:{e['line']} '{v}'")
    return out


# ----------------------------------------------------------------------------- main
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--no-network", action="store_true", help="skip Crossref and landing pages")
    a = ap.parse_args()
    entries, stray = load_entries()
    failures = 0
    key_rows, passing_rows = [], []
    checked_entries: dict[tuple[str, int], tuple[str, list[str]]] = {}
    doi_counts = {}
    for ds in DATASETS:
        meta, cols, rows = parse(VD / ds)
        folder = ds.split("/")[0]
        idx = {c: i for i, c in enumerate(cols)}
        pairs: dict[tuple[str, str], list[int]] = {}
        for n, r in enumerate(rows, start=2):
            pairs.setdefault((r[idx["source_key"]].strip(), r[idx["doi"]].strip()), []).append(n)
        doi_counts[ds] = (len({k for k, _ in pairs}), len({d for _, d in pairs if d.startswith("10.")}),
                          len({d for _, d in pairs if not d.startswith("10.")}))
        for (key, cell), ns in pairs.items():
            ents = entries.get(key, [])
            files = sorted({e["file"] for e in ents})
            flags = []
            if not ents:
                flags.append("NO ENTRY" + (f" (only stray **{key}** at {', '.join(stray[key])})" if key in stray else ""))
            elif not any(f.startswith(folder + "/") for f in files):
                flags.append(f"no entry in {folder}/references.md (resolves only through {', '.join(files)})")
            if key in stray:
                flags.append(f"also bold outside an entry head: {', '.join(stray[key])}")
            for e in ents:
                parts = split_entry(e["body"])
                if link_id(parts["link"]) != link_id(cell):
                    flags.append(f"doi cell '{cell}' differs from {e['file']}:{e['line']} first link '{parts['link']}'")
            if len(ents) > 1:
                flags += entries_disagree(ents)
            if flags:
                failures += 1
            key_rows.append(f"| `{ds}` | {key} | {len(ns)} | {cell} | {', '.join(files) or '-'} | "
                            f"{'; '.join(flags) or 'ok'} |")
            for e in ents:
                checked_entries.setdefault((e["file"], e["line"]), (key, []))[1].append(ds)
        hdr = " ".join(f"{k}: {v}" for k, v in meta.items())
        for d in DOI_RE.finditer(hdr):
            ctx = hdr[max(0, d.start() - 160): d.start()]
            passing_rows.append((ds, d.group(0).rstrip("."), ctx))
    print("## Source keys\n")
    print("| Dataset | source_key | Rows | doi cell | Entry in | Key resolution and doi cell |")
    print("|---|---|---|---|---|---|")
    print("\n".join(key_rows))
    print("\n| Dataset | Source keys | DOIs | URLs |\n|---|---|---|---|")
    for ds, (k, d, u) in doi_counts.items():
        print(f"| `{ds}` | {k} | {d} | {u} |")
    if a.no_network:
        print(f"\n--no-network: Crossref and landing pages skipped. {failures} problem(s).")
        return 1 if failures else 0

    print("\n## Entries against Crossref and the landing pages\n")
    print("| Entry (file:line) | Key | DOI or URL | Role | Crossref or landing page: title / first author / year | Result |")
    print("|---|---|---|---|---|---|")
    for (file, line), (key, _) in sorted(checked_entries.items()):
        e = next(x for x in entries[key] if x["file"] == file and x["line"] == line)
        parts = split_entry(e["body"])
        primary = parts["link"]
        if primary.startswith("https://doi.org/"):
            doi = link_id(primary)
            cr = crossref(doi)
            if "error" in cr:
                res, summ = f"could not check: {cr['error']}", "-"
                failures += 1
            else:
                probs, notes = compare_article(parts, cr)
                failures += bool(probs)
                ys = cr["years"]
                summ = (f"{cr['title'][:60]}{'...' if len(cr['title']) > 60 else ''} / "
                        f"{cr['families'][0] if cr['families'] else '-'} / {ys['issued']} "
                        f"(print {ys['published-print']}, online {ys['published-online']})")
                res = ("MISMATCH: " + "; ".join(probs) if probs else "match") + f" ({'; '.join(notes)})"
            print(f"| {file}:{line} | {key} | {doi} | primary | {summ} | {res} |")
        elif "scholarsarchive.byu.edu" in primary:
            lp = landing(primary)
            if "error" in lp:
                res, summ = f"could not check: {lp['error']}", "-"
                failures += 1
            else:
                probs = compare_thesis(parts, lp)
                failures += bool(probs)
                summ = (f"{lp['title'][:60]}{'...' if len(lp['title']) > 60 else ''} / "
                        f"{lp['authors'][0] if lp['authors'] else '-'} / {lp['date']} "
                        f"({lp['degree']}; {lp['department']})")
                res = "MISMATCH: " + "; ".join(probs) if probs else f"match (HTTP {lp['status']})"
            print(f"| {file}:{line} | {key} | {primary} | primary | {summ} | {res} |")
        else:
            print(f"| {file}:{line} | {key} | {primary or '-'} | primary | - | not checked (no DOI or "
                  f"ScholarsArchive link) |")
            failures += 1
        for doi, ctx in parts["dois"]:
            if link_id(primary) == doi.lower():
                continue
            passing_rows.append((f"{file}:{line}", doi, ctx))
    for where, doi, ctx in passing_rows:
        cr = crossref(doi)
        if "error" in cr:
            failures += 1
            print(f"| {where} | - | {doi} | cited in passing | - | could not check: {cr['error']} |")
            continue
        probs, notes = compare_context(ctx, cr)
        failures += bool(probs)
        summ = (f"{cr['title'][:60]}{'...' if len(cr['title']) > 60 else ''} / "
                f"{cr['families'][0] if cr['families'] else '-'} / {cr['years']['issued']}")
        res = ("MISMATCH: " + "; ".join(probs) if probs else "match") + f" ({'; '.join(notes)})"
        print(f"| {where} | - | {doi} | cited in passing | {summ} | {res} |")
    print(f"\n{len(_crossref_cache)} Crossref records and {len(_landing_cache)} landing pages fetched; "
          f"{failures} problem(s).")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
