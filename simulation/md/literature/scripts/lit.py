#!/usr/bin/env python3
"""Small scholarly-API helper for the run8 literature survey.

Usage examples (run with python3 -I):
  lit.py oa "reaxff iron carbon hydrogen" [n]        OpenAlex search
  lit.py oacites W123456 [n] [search terms]          OpenAlex works citing W123456
  lit.py oarefs W123456                              works referenced by W123456
  lit.py oawork 10.1021/jp101332k                    one work by DOI (abstract, OA links)
  lit.py s2 "query" [n]                              Semantic Scholar search
  lit.py cr "query" [n]                              Crossref search
  lit.py arxiv "query" [n]                           arXiv search
Every call is logged to /tmp/run8-lit/parts/querylog.jsonl.
"""
import json, sys, time, datetime, urllib.parse
import requests

UA = "run8-lit-survey/0.1 (scholarly literature survey script; python-requests)"
S = requests.Session()
S.headers["User-Agent"] = UA
LOG = "/tmp/run8-lit/parts/querylog.jsonl"


def log(engine, query, hits, note=""):
    with open(LOG, "a") as f:
        f.write(json.dumps({"engine": engine, "query": query,
                            "date": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M"),
                            "hits": hits, "note": note}) + "\n")


def get(url, params=None, pause=0.35, tries=3):
    for i in range(tries):
        r = S.get(url, params=params, timeout=60)
        time.sleep(pause)
        if r.status_code == 429:
            time.sleep(3 + 4 * i)
            continue
        return r
    return r


def inv_abstract(inv):
    if not inv:
        return ""
    pos = {}
    for w, idx in inv.items():
        for i in idx:
            pos[i] = w
    return " ".join(pos[i] for i in sorted(pos))


def oa_line(w):
    doi = (w.get("doi") or "").replace("https://doi.org/", "")
    au = w.get("authorships") or []
    first = au[0]["author"]["display_name"] if au else "?"
    src = ((w.get("primary_location") or {}).get("source") or {}) or {}
    oa = (w.get("open_access") or {}).get("oa_url") or ""
    return f"{w['id'].split('/')[-1]} | {w.get('publication_year')} | {first} et al. | {w.get('display_name')} | {src.get('display_name','')} | doi:{doi} | cites:{w.get('cited_by_count')} | oa:{oa}"


def oa(query, n=15, extra=None):
    p = {"search": query, "per-page": n}
    if extra:
        p["filter"] = extra
    r = get("https://api.openalex.org/works", p)
    js = r.json()
    hits = js.get("meta", {}).get("count")
    log("OpenAlex", query + (f" [filter={extra}]" if extra else ""), hits)
    print(f"# OpenAlex hits={hits}")
    for w in js.get("results", []):
        print(oa_line(w))


def oacites(wid, n=50, terms=None):
    p = {"filter": f"cites:{wid}", "per-page": n, "sort": "cited_by_count:desc"}
    if terms:
        p["search"] = terms
    r = get("https://api.openalex.org/works", p)
    js = r.json()
    hits = js.get("meta", {}).get("count")
    log("OpenAlex", f"cites:{wid}" + (f" search={terms}" if terms else ""), hits)
    print(f"# OpenAlex citing {wid} hits={hits}")
    for w in js.get("results", []):
        print(oa_line(w))


def oarefs(wid):
    r = get(f"https://api.openalex.org/works/{wid}")
    w = r.json()
    refs = [x.split('/')[-1] for x in w.get("referenced_works", [])]
    log("OpenAlex", f"refs of {wid}", len(refs))
    print(f"# {len(refs)} references of {wid}")
    for i in range(0, len(refs), 40):
        chunk = refs[i:i + 40]
        rr = get("https://api.openalex.org/works", {"filter": "openalex:" + "|".join(chunk), "per-page": 50})
        for x in rr.json().get("results", []):
            print(oa_line(x))


def oawork(doi):
    key = doi if doi.startswith("W") else "https://doi.org/" + doi
    r = get(f"https://api.openalex.org/works/{key}")
    if r.status_code != 200:
        print("status", r.status_code)
        log("OpenAlex", f"work {doi}", 0, f"status {r.status_code}")
        return
    w = r.json()
    log("OpenAlex", f"work {doi}", 1)
    print(oa_line(w))
    bib = w.get("biblio") or {}
    print("biblio:", bib, "| authors:", "; ".join(a["author"]["display_name"] for a in w.get("authorships", [])))
    print("locations:")
    for loc in w.get("locations", []):
        print("  ", loc.get("is_oa"), loc.get("landing_page_url"), loc.get("pdf_url"), (loc.get("source") or {}).get("display_name") if loc.get("source") else "")
    print("abstract:", inv_abstract(w.get("abstract_inverted_index"))[:2500])


def s2(query, n=15):
    r = get("https://api.semanticscholar.org/graph/v1/paper/search",
            {"query": query, "limit": n, "fields": "title,year,externalIds,openAccessPdf,venue,citationCount,authors"}, pause=1.2, tries=4)
    try:
        js = r.json()
    except Exception:
        print("status", r.status_code)
        log("SemanticScholar", query, 0, f"status {r.status_code}")
        return
    hits = js.get("total")
    log("SemanticScholar", query, hits, "" if r.status_code == 200 else f"status {r.status_code}")
    print(f"# S2 hits={hits} status={r.status_code}")
    for p in js.get("data", []) or []:
        ext = p.get("externalIds") or {}
        au = p.get("authors") or []
        oap = (p.get("openAccessPdf") or {}).get("url") or ""
        print(f"{p.get('year')} | {au[0]['name'] if au else '?'} | {p.get('title')} | {p.get('venue')} | doi:{ext.get('DOI','')} | arXiv:{ext.get('ArXiv','')} | cites:{p.get('citationCount')} | oa:{oap}")


def cr(query, n=15):
    r = get("https://api.crossref.org/works", {"query.bibliographic": query, "rows": n,
                                                "select": "DOI,title,author,container-title,published,volume,page,is-referenced-by-count"}, pause=0.5)
    js = r.json()["message"]
    hits = js.get("total-results")
    log("Crossref", query, hits)
    print(f"# Crossref hits={hits}")
    for it in js.get("items", []):
        au = it.get("author") or []
        y = (it.get("published") or {}).get("date-parts", [[None]])[0][0]
        print(f"{y} | {(au[0].get('family','?') if au else '?')} | {(it.get('title') or [''])[0]} | {(it.get('container-title') or [''])[0]} {it.get('volume','')}, {it.get('page','')} | doi:{it['DOI']} | cites:{it.get('is-referenced-by-count')}")


def arxiv(query, n=15):
    import xml.etree.ElementTree as ET
    r = get("http://export.arxiv.org/api/query", {"search_query": query, "max_results": n}, pause=3.1)
    ns = {"a": "http://www.w3.org/2005/Atom", "o": "http://a9.com/-/spec/opensearch/1.1/"}
    root = ET.fromstring(r.text)
    tot = root.find("o:totalResults", ns)
    hits = int(tot.text) if tot is not None else None
    log("arXiv", query, hits)
    print(f"# arXiv hits={hits}")
    for e in root.findall("a:entry", ns):
        t = " ".join(e.find("a:title", ns).text.split())
        i = e.find("a:id", ns).text
        y = e.find("a:published", ns).text[:4]
        au = e.find("a:author/a:name", ns)
        print(f"{y} | {au.text if au is not None else '?'} | {t} | {i}")


if __name__ == "__main__":
    cmd = sys.argv[1]
    a = sys.argv[2:]
    if cmd == "oa":
        oa(a[0], int(a[1]) if len(a) > 1 else 15, a[2] if len(a) > 2 else None)
    elif cmd == "oacites":
        oacites(a[0], int(a[1]) if len(a) > 1 else 50, a[2] if len(a) > 2 else None)
    elif cmd == "oarefs":
        oarefs(a[0])
    elif cmd == "oawork":
        for d in a:
            oawork(d)
            print("-----")
    elif cmd == "s2":
        s2(a[0], int(a[1]) if len(a) > 1 else 15)
    elif cmd == "cr":
        cr(a[0], int(a[1]) if len(a) > 1 else 15)
    elif cmd == "arxiv":
        arxiv(a[0], int(a[1]) if len(a) > 1 else 15)
