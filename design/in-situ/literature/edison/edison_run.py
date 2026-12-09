#!/usr/bin/env python3
"""Submit, wait for and fetch the Edison literature tasks behind design/in-situ/options.md.

    python edison_run.py submit            # writes task_ids.json next to this file
    python edison_run.py wait [--max-min 45]  # ONE blocking foreground loop (CLAUDE.md, Edison section)
    python edison_run.py fetch             # writes <key>/answer.md and <key>/task.json per task

Needs EDISON_PLATFORM_API_KEY in the environment (never printed). Run with Python 3.12 and
edison-client (the runner's default Python fails to import it).
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
IDS = HERE / "task_ids.json"

QUESTIONS = {
    "insitu-methods": (
        "Which in-situ (during-growth) measurement methods have been used during chemical vapor deposition "
        "growth of vertically aligned carbon nanotube (CNT) forests or arrays, and what did each measure? "
        "Cover: forest height by laser triangulation or laser displacement sensors, time-resolved reflectivity "
        "or laser interferometry, side-view imaging or telecentric imaging or shadowgraphy; in-situ Raman "
        "spectroscopy; mass gain by microbalance, thermogravimetric analysis or quartz crystal microbalance; "
        "optical absorbance or transmission; in-situ X-ray scattering; gas-phase analysis by mass spectrometry "
        "or FTIR; electrical or other methods. For each, give the paper (DOI), the reactor type (hot-wall tube "
        "furnace or cold-wall), the substrate, the temperature, the reported resolution and sampling rate, "
        "how optical or mechanical access to the hot zone was arranged, and the main scientific finding "
        "(for example growth rate, catalyst lifetime, termination, density evolution). Include automated or "
        "closed-loop systems such as ARES (AFRL) and Robofurnace (Hart group)."
    ),
    "insitu-density": (
        "How has the mass density or porosity of vertically aligned carbon nanotube forests been measured as "
        "a function of growth time or forest height, and has anyone measured forest mass in situ during CVD "
        "growth (for example with a thermobalance, TGA, magnetic suspension balance or quartz crystal "
        "microbalance)? Report the methods (X-ray attenuation, SAXS mapping, weighing, optical absorbance), "
        "the measured density ranges (mg/cm3) and their evolution with time (densification and decay before "
        "self-termination), the measurement resolution, and how forest density and its gradient along the "
        "height relate to compressive mechanical behavior (buckling, modulus) measured by nanoindentation or "
        "compression tests. Give DOIs."
    ),
}


def client():
    from edison_client import EdisonClient
    return EdisonClient(api_key=os.environ["EDISON_PLATFORM_API_KEY"])


def submit() -> None:
    from edison_client import JobNames
    c = client()
    ids = json.loads(IDS.read_text()) if IDS.exists() else {}
    for key, q in QUESTIONS.items():
        if key in ids:
            continue
        tid = c.create_task({"name": JobNames.LITERATURE, "query": q})
        ids[key] = {"task_id": str(tid), "job": "LITERATURE", "query": q,
                    "submitted_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        print(key, "submitted")
    IDS.write_text(json.dumps(ids, indent=2) + "\n")


def status(c, tid: str) -> str:
    t = c.get_task(tid)
    return str(getattr(t, "status", "unknown"))


def wait(max_min: float) -> None:
    c = client()
    ids = json.loads(IDS.read_text())
    t0 = time.time()
    while True:
        st = {k: status(c, v["task_id"]) for k, v in ids.items()}
        print(time.strftime("%H:%M:%S"), st, flush=True)
        if all(s.lower() in ("success", "fail", "failed", "cancelled", "error", "truncated") for s in st.values()):
            return
        if time.time() - t0 > max_min * 60:
            print("time limit reached; fetch later", flush=True)
            return
        time.sleep(120)


def fetch() -> None:
    c = client()
    ids = json.loads(IDS.read_text())
    for key, v in ids.items():
        t = c.get_task(v["task_id"], verbose=True)
        d = t.model_dump(mode="json") if hasattr(t, "model_dump") else dict(t)
        out = HERE / key
        out.mkdir(exist_ok=True)
        (out / "task.json").write_text(json.dumps(d, indent=2, default=str) + "\n")
        env = d.get("environment_frame") or {}
        state = env.get("state", {}).get("state", {}) if isinstance(env, dict) else {}
        resp = state.get("response", {}) if isinstance(state, dict) else {}
        answer = (resp.get("answer", {}) or {}).get("formatted_answer") if isinstance(resp, dict) else None
        answer = answer or d.get("formatted_answer") or d.get("answer") or ""
        if not answer:
            lite = c.get_task(v["task_id"])
            answer = getattr(lite, "formatted_answer", None) or getattr(lite, "answer", "") or ""
        (out / "answer.md").write_text(f"# Edison {v['job']}: {key}\n\nTask `{v['task_id']}`, submitted "
                                       f"{v['submitted_utc']}.\n\n**Query.** {v['query']}\n\n---\n\n{answer}\n")
        print(key, "status", d.get("status"), "answer chars", len(answer))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "submit"
    if cmd == "submit":
        submit()
    elif cmd == "wait":
        m = float(sys.argv[sys.argv.index("--max-min") + 1]) if "--max-min" in sys.argv else 45
        wait(m)
    elif cmd == "fetch":
        fetch()
