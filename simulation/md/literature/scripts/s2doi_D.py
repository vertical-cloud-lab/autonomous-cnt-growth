#!/usr/bin/env python3
"""Semantic Scholar lookup by DOI (section D fork). Usage: s2doi_D.py DOI [DOI ...]"""
import sys, json, time, datetime, requests
UA = "run8-lit-survey/0.1 (scholarly literature survey script; python-requests)"
for doi in sys.argv[1:]:
    for i in range(4):
        r = requests.get(f"https://api.semanticscholar.org/graph/v1/paper/DOI:{doi}", params={"fields": "title,year,abstract,openAccessPdf,externalIds,venue"}, headers={"User-Agent": UA}, timeout=60)
        time.sleep(1.2)
        if r.status_code != 429:
            break
        time.sleep(4 + 4 * i)
    with open("/tmp/run8-lit/parts/querylog.jsonl", "a") as f:
        f.write(json.dumps({"engine": "SemanticScholar", "query": f"paper DOI:{doi}", "date": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M"), "hits": 1 if r.status_code == 200 else 0, "note": f"status {r.status_code}"}) + "\n")
    if r.status_code != 200:
        print(doi, "status", r.status_code); print("-----"); continue
    p = r.json()
    print(doi, "|", p.get("year"), "|", p.get("title"), "|", p.get("venue"), "| oa:", (p.get("openAccessPdf") or {}).get("url"), "| ext:", p.get("externalIds"))
    print("abstract:", (p.get("abstract") or "")[:2500])
    print("-----")
