#!/usr/bin/env python3
"""OSTI title search (section D fork). Usage: ostit_D.py "title words" [n]"""
import sys, json, time, datetime, requests
UA = "run8-lit-survey/0.1 (scholarly literature survey script; python-requests)"
q = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 5
r = requests.get("https://www.osti.gov/api/v1/records", params={"title": q, "rows": n}, headers={"User-Agent": UA, "Accept": "application/json"}, timeout=60)
time.sleep(1)
js = r.json() if r.status_code == 200 else []
hits = r.headers.get("X-Total-Count")
with open("/tmp/run8-lit/parts/querylog.jsonl", "a") as f:
    f.write(json.dumps({"engine": "OSTI (title)", "query": q, "date": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M"), "hits": hits, "note": f"status {r.status_code}"}) + "\n")
print(f"# OSTI title hits={hits} status={r.status_code}")
for it in js:
    links = [l.get("href") for l in it.get("links", []) if l.get("rel") in ("fulltext",)]
    print(f"{it.get('osti_id')} | {it.get('publication_date','')[:4]} | {(it.get('authors') or ['?'])[0][:40]} | {it.get('title')} | {it.get('journal_name','')} | doi:{it.get('doi','')} | {links}")
