#!/usr/bin/env python3
"""OSTI.gov public API search (section D fork). Usage: osti_D.py "query" [n]"""
import sys, json, time, datetime, requests
UA = "run8-lit-survey/0.1 (scholarly literature survey script; python-requests)"
q = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 10
r = requests.get("https://www.osti.gov/api/v1/records", params={"q": q, "rows": n}, headers={"User-Agent": UA, "Accept": "application/json"}, timeout=60)
time.sleep(1)
try:
    js = r.json()
except Exception:
    js = []
hits = r.headers.get("X-Total-Count")
with open("/tmp/run8-lit/parts/querylog.jsonl", "a") as f:
    f.write(json.dumps({"engine": "OSTI", "query": q, "date": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M"), "hits": hits, "note": f"status {r.status_code}"}) + "\n")
print(f"# OSTI hits={hits} status={r.status_code}")
for it in js if isinstance(js, list) else []:
    links = [l.get("href") for l in it.get("links", []) if l.get("rel") in ("fulltext", "citation_doe_pages")]
    print(f"{it.get('osti_id')} | {it.get('publication_date','')[:4]} | {(it.get('authors') or ['?'])[0]} | {it.get('title')} | {it.get('journal_name','')} | doi:{it.get('doi','')} | {links}")
