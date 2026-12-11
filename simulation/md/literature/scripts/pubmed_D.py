#!/usr/bin/env python3
"""PubMed efetch abstracts (section D fork). Usage: pubmed_D.py PMID [PMID ...]"""
import sys, json, time, datetime, requests
UA = "run8-lit-survey/0.1 (scholarly literature survey script; python-requests)"
ids = ",".join(sys.argv[1:])
r = requests.get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi", params={"db": "pubmed", "id": ids, "rettype": "abstract", "retmode": "text"}, headers={"User-Agent": UA}, timeout=60)
time.sleep(1)
with open("/tmp/run8-lit/parts/querylog.jsonl", "a") as f:
    f.write(json.dumps({"engine": "PubMed efetch", "query": f"id={ids}", "date": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M"), "hits": len(sys.argv) - 1, "note": f"status {r.status_code}"}) + "\n")
print(r.text[:12000])
