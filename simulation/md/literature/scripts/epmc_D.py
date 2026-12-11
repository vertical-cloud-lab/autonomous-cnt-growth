#!/usr/bin/env python3
"""Europe PMC: find PMCID for a DOI and save full-text XML as plain text (section D fork).
Usage: epmc_D.py DOI NAME"""
import sys, json, time, datetime, re, requests
UA = "run8-lit-survey/0.1 (scholarly literature survey script; python-requests)"
doi, name = sys.argv[1], sys.argv[2]
r = requests.get("https://www.ebi.ac.uk/europepmc/webservices/rest/search", params={"query": f'DOI:"{doi}"', "format": "json", "resultType": "core"}, headers={"User-Agent": UA}, timeout=60)
time.sleep(1)
res = (r.json().get("resultList") or {}).get("result", [])
with open("/tmp/run8-lit/parts/querylog.jsonl", "a") as f:
    f.write(json.dumps({"engine": "Europe PMC", "query": f'DOI:"{doi}"', "date": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M"), "hits": len(res), "note": f"status {r.status_code}"}) + "\n")
if not res:
    print("no Europe PMC record"); sys.exit()
pmcid = res[0].get("pmcid")
print("pmcid", pmcid, "| title", res[0].get("title"))
if not pmcid:
    print("abstract:", (res[0].get("abstractText") or "")[:2500]); sys.exit()
url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML"
x = requests.get(url, headers={"User-Agent": UA}, timeout=90)
time.sleep(1)
rec = {"url": url, "path": f"/tmp/run8-lit/dl/D/{name}.xml", "status": x.status_code, "size": len(x.content), "date": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")}
with open("/tmp/run8-lit/parts/downloads.jsonl", "a") as f:
    f.write(json.dumps(rec) + "\n")
if x.status_code == 200:
    open(rec["path"], "wb").write(x.content)
    txt = re.sub(r"<[^>]+>", " ", x.text)
    txt = re.sub(r"[ \t]+", " ", txt)
    open(rec["path"] + ".txt", "w").write(txt)
print(json.dumps(rec))
