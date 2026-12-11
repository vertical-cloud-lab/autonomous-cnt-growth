#!/usr/bin/env python3
"""For each title query (one per line on stdin), print OpenAlex top hit with abstract snippet.
Usage: printf 'title1\ntitle2\n' | python3 -I oatop.py [chars]"""
import sys, json, time, datetime
import requests
UA = "run8-lit-survey/0.1 (scholarly literature survey script; python-requests)"
n = int(sys.argv[1]) if len(sys.argv) > 1 else 900
log = open("/tmp/run8-lit/parts/querylog.jsonl", "a")


def inv(ix):
    if not ix:
        return ""
    pos = {}
    for w, idx in ix.items():
        for i in idx:
            pos[i] = w
    return " ".join(pos[i] for i in sorted(pos))


for q in sys.stdin.read().splitlines():
    q = q.strip()
    if not q:
        continue
    r = requests.get("https://api.openalex.org/works", params={"search": q, "per-page": 1}, headers={"User-Agent": UA}, timeout=60)
    time.sleep(0.4)
    js = r.json()
    res = js.get("results", [])
    log.write(json.dumps({"engine": "OpenAlex", "query": q, "date": datetime.date.today().isoformat(), "hits": js.get("meta", {}).get("count"), "note": "top hit + abstract"}) + "\n")
    if not res:
        print("=== NO HIT:", q)
        continue
    w = res[0]
    au = "; ".join(a["author"]["display_name"] for a in w.get("authorships", [])[:6])
    b = w.get("biblio") or {}
    src = ((w.get("primary_location") or {}).get("source") or {}) or {}
    print(f"=== {w.get('publication_year')} | {au} | {w.get('display_name')} | {src.get('display_name','')} {b.get('volume')}, {b.get('first_page')}-{b.get('last_page')} | {w.get('doi')} | {w['id'].split('/')[-1]} | oa:{(w.get('open_access') or {}).get('oa_url')}")
    print("   ", inv(w.get("abstract_inverted_index"))[:n])
