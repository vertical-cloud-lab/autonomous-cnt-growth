#!/usr/bin/env python3
"""Submit, wait for and fetch the Edison literature jobs for the science case (issue 17).

    python run_edison.py submit   # one task per entry in queries.json; writes <slug>/_task_id.json
    python run_edison.py wait     # ONE blocking foreground call; polls every 240 s until all are final
    python run_edison.py fetch    # writes <slug>/task.json (verbose) and <slug>/answer.md

Runs in a Python 3.12 environment (edison-client's dependencies fail to import on Python 3.14).
The API key comes from EDISON_PLATFORM_API_KEY and is never printed.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

from edison_client import EdisonClient, JobNames

HERE = Path(__file__).resolve().parent
FINAL = {"success", "fail", "failed", "cancelled", "error"}


def client() -> EdisonClient:
    # Constructing the client sends no request, so check the credentials before submitting anything.
    # On 2026-12-09 the login (POST /auth/login) returned 403 Forbidden on every try.
    for attempt in range(3):
        c = EdisonClient(api_key=os.environ["EDISON_PLATFORM_API_KEY"])
        try:
            c.check_credentials()
            return c
        except Exception as e:  # noqa: BLE001 - the client raises a bare Exception
            cause = e.__cause__ or e
            print(f"login attempt {attempt + 1} failed: {type(cause).__name__}", flush=True)
            time.sleep(30)
    raise SystemExit("Edison login failed three times; see README.md")


def queries() -> list[dict]:
    return json.loads((HERE / "queries.json").read_text())


def submit() -> None:
    c = client()
    for q in queries():
        d = HERE / q["slug"]
        d.mkdir(exist_ok=True)
        f = d / "_task_id.json"
        if f.exists():
            print(q["slug"], "already submitted")
            continue
        job = getattr(JobNames, q["job"])
        tid = c.create_task({"name": job, "query": q["query"]})
        f.write_text(json.dumps({"task_id": str(tid), "job": q["job"], "query": q["query"],
                                 "submitted_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())},
                                indent=2) + "\n")
        print(q["slug"], "submitted", tid)


def status(c: EdisonClient, tid: str) -> str:
    return str(c.get_task(task_id=tid).status).split(".")[-1].lower()


def wait(max_s: float = 3300) -> None:
    c = client()
    t0 = time.time()
    while True:
        states = {}
        for q in queries():
            tid = json.loads((HERE / q["slug"] / "_task_id.json").read_text())["task_id"]
            states[q["slug"]] = status(c, tid)
        print(time.strftime("%H:%M:%S"), states, flush=True)
        if all(s in FINAL for s in states.values()) or time.time() - t0 > max_s:
            break
        time.sleep(240)


def fetch() -> None:
    c = client()
    for q in queries():
        d = HERE / q["slug"]
        meta = json.loads((d / "_task_id.json").read_text())
        task = c.get_task(task_id=meta["task_id"], verbose=True)
        data = task.model_dump(mode="json") if hasattr(task, "model_dump") else dict(task)
        (d / "task.json").write_text(json.dumps(data, indent=2, default=str) + "\n")
        env = data.get("environment_frame") or {}
        state = (env.get("state") or {}).get("state") or {}
        resp = state.get("response") or {}
        answer = (resp.get("answer") or {}) if isinstance(resp, dict) else {}
        text = (answer.get("formatted_answer") or answer.get("answer")
                or data.get("formatted_answer") or data.get("answer") or "")
        (d / "answer.md").write_text(f"# Edison {meta['job']}: {q['slug']}\n\nTask `{meta['task_id']}`, "
                                     f"status {data.get('status')}.\n\n**Query:** {q['query']}\n\n---\n\n{text}\n")
        print(q["slug"], data.get("status"), len(text), "chars")


if __name__ == "__main__":
    {"submit": submit, "wait": wait, "fetch": fetch}[sys.argv[1]]()
