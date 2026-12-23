"""Poll issue 84 every ~2 min for new comments by sgbaird that start with "Follow-up for the running job".
Writes each new one to /tmp/orcwork/followups/<id>.md, records it in seen.json, and exits as soon as one is found
(printing its id and first lines), or after --minutes with "none". Reads with DEFAULT_WORKFLOW_TOKEN (lasts the job);
never prints a token."""
import argparse, json, os, re, time, urllib.request
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--minutes", type=float, default=50)
ap.add_argument("--every", type=float, default=120)
ap.add_argument("--since", default="2026-12-23T03:30:00Z")
a = ap.parse_args()
d = Path("/tmp/orcwork/followups"); d.mkdir(parents=True, exist_ok=True)
seen_f = d / "seen.json"
seen = set(json.loads(seen_f.read_text())) if seen_f.exists() else set()
tok = os.environ.get("DEFAULT_WORKFLOW_TOKEN") or os.environ.get("GH_TOKEN")
url = f"https://api.github.com/repos/vertical-cloud-lab/autonomous-cnt-growth/issues/84/comments?since={a.since}&per_page=100"
pat = re.compile(r"^[\s*_>#`@a-z-]*follow-?up for the running job", re.I)
t0 = time.time(); polls = 0
while True:
    polls += 1
    try:
        req = urllib.request.Request(url, headers={"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json"})
        page = json.loads(urllib.request.urlopen(req, timeout=60).read())
    except Exception as e:
        page = []
        print(f"poll {polls}: error {type(e).__name__}", flush=True)
    new = [c for c in page if c.get("user", {}).get("login") == "sgbaird" and str(c["id"]) not in seen
           and pat.search(c.get("body", "")[:300])]
    if new:
        for c in new:
            (d / f"{c['id']}.md").write_text(f"id: {c['id']}\ncreated: {c['created_at']}\nupdated: {c['updated_at']}\n\n{c['body']}\n")
            seen.add(str(c["id"]))
            print(f"NEW FOLLOW-UP {c['id']} created {c['created_at']}:\n{c['body'][:1500]}", flush=True)
        seen_f.write_text(json.dumps(sorted(seen)))
        raise SystemExit(0)
    if time.time() - t0 > a.minutes * 60:
        print(f"none after {polls} polls ({a.minutes:.0f} min)", flush=True)
        raise SystemExit(0)
    time.sleep(a.every)
