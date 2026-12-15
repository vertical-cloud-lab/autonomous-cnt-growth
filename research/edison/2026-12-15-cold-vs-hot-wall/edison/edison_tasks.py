"""Submit, wait for and fetch the five Edison tasks behind the cold-wall versus hot-wall study
(Rob Davis's comment on the v4 video at 2:14; PR 70, 2026-12-15).

Adapted from simulation/coupled-cht/literature/edison/edison_tasks.py (same scrub, fetch and
secret scan), with one job name per query (LITERATURE or PRECEDENT).
Run with a Python 3.12 venv holding edison-client, in isolated mode (-I), from anywhere:

    python -I edison_tasks.py login  --out research/edison/2026-12-15-cold-vs-hot-wall/edison
    python -I edison_tasks.py submit --out research/edison/2026-12-15-cold-vs-hot-wall/edison
    python -I edison_tasks.py wait   --out research/edison/2026-12-15-cold-vs-hot-wall/edison --max-wait-min 45
    python -I edison_tasks.py fetch  --out research/edison/2026-12-15-cold-vs-hot-wall/edison

The API key comes from EDISON_PLATFORM_API_KEY and is passed to the client explicitly; it
is never printed or written. Edison output is untrusted data: it is saved, never acted on.
Before anything is written, each payload is scrubbed of e-mail addresses, signed URLs and
account fields (user, owner, permitted accessors); redactions.json lists the paths.

After the fetch, files that hold verbatim full-text chunks or page images of the papers Edison
read (the agent-state dumps and the PaperQA Docs pickle) are moved out of the repo to --raw-dir
(default /tmp/edison-raw), because this repo is public and may not carry long passages of
copyrighted papers; the pickles also hold e-mail addresses and exceed GitHub's 100 MB file
limit. withheld.json lists each one with its size and sha256, and trajectory-steps.json keeps
the trajectory's own steps (tool names, search arguments, the agent's text, and which papers and
pages each tool result came from) without the papers' text.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import sys
import time
from pathlib import Path
from typing import Any

from edison_client import EdisonClient, JobNames
from edison_client.version import __version__ as CLIENT_VERSION

DATE = dt.datetime.now(dt.timezone.utc).date().isoformat()  # submission date (UTC)
ENDPOINT = "https://api.platform.edisonscientific.com"  # the client's default (PROD) stage

CONTEXT = (
    "Context: we are designing an autonomous instrument that grows vertically aligned carbon nanotube "
    "(CNT) forests on 15 mm silicon coupons (Fe about 1 nm on Al2O3 about 10 nm; ethylene, hydrogen and "
    "argon near 1 atm; about 750 C at the substrate), measures forest height in situ by imaging, and loads "
    "samples with a robot. The current concept is a cold-wall cell (a 1 in. resistive button heater under "
    "the coupon, a tube furnace upstream as a gas preheater, and purged windows), while the PI's group "
    "grows its forests in a hot-wall quartz tube furnace and reports that cold-wall reactors gave them "
    "many problems. "
)

# label -> (job, query). Labels are short and stable; they name the artifact folders.
QUERIES: dict[str, tuple[JobNames, str]] = {
    "q1-cold-vs-hot": (
        JobNames.LITERATURE,
        CONTEXT
        + "Question: what direct comparisons exist between cold-wall chemical vapor deposition reactors "
        "(only the substrate or a small stage heated: resistive button or stage heaters, Joule-heated "
        "suspended silicon platforms, laser or lamp heating, susceptors; walls near room temperature) and "
        "hot-wall tube furnaces for growing vertically aligned CNT forests from Fe/Al2O3 thin-film catalysts "
        "with ethylene or acetylene and hydrogen, in forest height, growth rate, areal density, alignment, "
        "defect level (Raman G/D or D/G ratio) and run-to-run reproducibility? Which failure modes are "
        "specific to cold-wall reactors: missing gas-phase thermal treatment of the precursor, vertical and "
        "lateral temperature gradients, soot, wall and window deposition, catalyst ripening and deactivation, "
        "sensitivity to water, oxygen and leaks, offsets between the heater thermocouple and the substrate "
        "surface, and buoyancy-driven recirculation? Give quantitative numbers and the key papers with DOIs.",
    ),
    "q2-cold-wall-success": (
        JobNames.LITERATURE,
        CONTEXT
        + "Question: what made cold-wall CVD growth of vertically aligned CNT forests work where it did? "
        "Cover decoupled gas preheating (for example Meshot, Plata, Hart et al. 2009 ACS Nano; Nessim et al. "
        "2009 Nano Letters; Plata et al. on alkynes formed by thermal treatment of ethylene), substrate heater "
        "designs (resistive button or stage heaters, Joule-heated suspended silicon platforms such as van "
        "Laake, Hart and Slocum, laser heating, induction, Joule-heated metal foils, commercial cold-wall "
        "systems such as the Aixtron Black Magic), how the substrate temperature and its uniformity were "
        "measured (pyrometer, thermocouple on the substrate, resistance thermometry, Raman), the forest "
        "heights and growth rates reached, and which recipe changes (temperature, precursor partial pressure, "
        "acetylene addition, water, hydrogen, flow) were needed relative to a hot-wall tube furnace baseline. "
        "Give numbers with DOIs.",
    ),
    "q3-insitu-hot-wall": (
        JobNames.LITERATURE,
        CONTEXT
        + "Question: which systems measured vertically aligned CNT forest height or growth kinetics in real "
        "time inside hot-wall tube furnaces, through the ends or side windows of a quartz tube (time-resolved "
        "laser reflectivity or interferometry, optical absorption through a transparent substrate, telecentric "
        "or long-working-distance camera imaging of the forest, laser triangulation or displacement sensors, "
        "in-situ Raman, synchrotron X-ray scattering)? For each, report the optical access geometry and "
        "working distance, the window and purge arrangement, the growth temperature (700 to 800 C and above), "
        "the height or image resolution and time resolution, any window fogging or deposit problems and how "
        "they were solved, and the key papers with DOIs (for example Geohegan and Puretzky at Oak Ridge, the "
        "Maruyama group, the Hart group, Meshot, Bedewy, Stadermann and Noy).",
    ),
    "q4-autonomous-precedents": (
        JobNames.PRECEDENT,
        CONTEXT
        + "Question: has anyone built an autonomous, closed-loop or high-throughput system for carbon nanotube "
        "growth, and which reactor type did each choose? Include ARES at the Air Force Research Laboratory "
        "(Maruyama, Nikolaev, Rao et al.: laser-heated silicon micropillars in a cold-wall chamber with "
        "in-situ Raman), combinatorial or gradient catalyst libraries for CNT forests (for example Noda et al. "
        "combinatorial masked deposition), robotic or automated loading of hot-wall tube furnaces (for example "
        "Robofurnace, Oliver et al. 2013, Review of Scientific Instruments), and any automated CVD platform "
        "since 2016. For each: cold-wall or hot-wall and why, experiments per day, how growth was measured, "
        "what the reactor choice cost them (transfer of results to conventional furnaces, sample size, "
        "temperature measurement, reproducibility), and the run-to-run variation they reported. Give DOIs.",
    ),
    "q5-hybrid-options": (
        JobNames.LITERATURE,
        CONTEXT
        + "Question: what evidence exists on hybrid reactor designs for CNT forest CVD that keep hot-wall gas "
        "and substrate heating while adding optical access or fast cycling: a hot-wall tube furnace growth "
        "zone viewed through a cold, gas-purged end window or periscope; rapid thermal CVD (lamp-heated, or a "
        "moving or sliding furnace); 'fast-heating' CVD where the sample is pushed quickly into a preheated hot "
        "zone (for example Huang, Liu et al. 2004 Nano Letters); a short hot zone with fast sample transfer by a "
        "load lock or magnetic transfer rod; hot-wall micro-reactors? Report growth quality (height, density, "
        "alignment, Raman G/D), temperature gradients along and across the sample, window fouling, and cycle "
        "time per sample (heat-up, growth, cool-down, purge), with numbers and DOIs.",
    ),
}
FINAL = {"success", "fail", "cancelled", "truncated"}
SPLIT_BYTES = 2_000_000  # a top-level field larger than this goes to its own JSON file

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
SIGNED_RE = re.compile(
    r"X-Goog-Signature|X-Goog-Credential|X-Amz-Signature|X-Amz-Credential|[?&](?:sig|signature|token|access_token)=",
    re.IGNORECASE,
)
URL_RE = re.compile(r"https?://\S+")
SENSITIVE_KEYS = {
    "user", "user_id", "user_email", "email", "build_owner", "owner", "created_by",
    "permitted_accessors", "api_key", "apikey", "jwt", "token", "access_token",
    "refresh_token", "authorization", "signed_url", "download_url",
}


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def make_client() -> EdisonClient:
    return EdisonClient(api_key=os.environ["EDISON_PLATFORM_API_KEY"])


def scrub(obj: Any, path: str, log: list[dict[str, str]]) -> Any:
    """Return a copy of obj without e-mails, signed URLs or account fields."""
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if isinstance(k, str) and k.lower() in SENSITIVE_KEYS and v not in (None, "", [], {}):
                out[k] = "[redacted]"
                log.append({"path": f"{path}/{k}", "kind": "account-field"})
            else:
                out[k] = scrub(v, f"{path}/{k}", log)
        return out
    if isinstance(obj, list):
        return [scrub(v, f"{path}[{i}]", log) for i, v in enumerate(obj)]
    if isinstance(obj, str):
        s = obj
        if SIGNED_RE.search(s):
            s = URL_RE.sub(lambda m: "[redacted-signed-url]" if SIGNED_RE.search(m.group(0)) else m.group(0), s)
            log.append({"path": path, "kind": "signed-url"})
        if EMAIL_RE.search(s):
            s = EMAIL_RE.sub("[redacted-email]", s)
            log.append({"path": path, "kind": "email"})
        return s
    return obj


def dumps(obj: Any, indent: int | None = 1) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=indent, default=str)


def write_split(obj: dict, d: Path, stem: str) -> list[str]:
    """Write obj to <stem>.json; any top-level field over SPLIT_BYTES goes to <stem>.<field>.json."""
    written, top = [], {}
    for k, v in obj.items():
        s = dumps(v)
        n = len(s.encode())
        if n > SPLIT_BYTES:
            fn = f"{stem}.{k}.json"
            (d / fn).write_text(s)
            top[k] = {"$saved_separately": fn, "bytes": n}
            written.append(fn)
        else:
            top[k] = v
    (d / f"{stem}.json").write_text(dumps(top))
    return [f"{stem}.json", *written]


def collect_docs(obj: Any, acc: dict[str, dict]) -> None:
    """Collect PaperQA document records (anything with a docname and a citation)."""
    if isinstance(obj, dict):
        if "docname" in obj and ("citation" in obj or "formatted_citation" in obj):
            key = str(obj.get("dockey") or obj.get("docname"))
            if key not in acc:
                acc[key] = {
                    k: obj.get(k)
                    for k in (
                        "docname", "dockey", "citation", "formatted_citation", "title", "year",
                        "authors", "journal", "volume", "pages", "doi", "doi_url", "url",
                        "publication_date", "citation_count", "source", "is_retracted",
                    )
                    if k in obj
                }
        for v in obj.values():
            collect_docs(v, acc)
    elif isinstance(obj, list):
        for v in obj:
            collect_docs(v, acc)


def find_entry_ids(obj: Any, acc: list[str]) -> None:
    """Find data-storage entry ids in a list_files() provenance listing."""
    if isinstance(obj, dict):
        ds = obj.get("data_storage")
        if isinstance(ds, dict) and ds.get("id") and str(ds["id"]) not in acc:
            acc.append(str(ds["id"]))
        for v in obj.values():
            find_entry_ids(v, acc)
    elif isinstance(obj, list):
        for v in obj:
            find_entry_ids(v, acc)


def safe_name(name: str) -> str:
    base = Path(str(name)).name or "file"
    return re.sub(r"[^A-Za-z0-9._-]+", "_", base)[:120]


def size(p: Path) -> str:
    return f"{p.stat().st_size / 1024:.1f} kB"


def fetch_one(c: EdisonClient, label: str, tid: str, out: Path) -> dict[str, Any]:
    d = out / f"{label}-{tid}"
    d.mkdir(parents=True, exist_ok=True)
    log: list[dict[str, str]] = []
    info: dict[str, Any] = {"label": label, "task_id": tid, "dir": d.name, "files": []}

    t = c.get_task(tid)  # job-specific response (PQATaskResponse for literature jobs)
    tdump = scrub(t.model_dump(mode="json"), "task", log)
    (d / "task.json").write_text(dumps(tdump, indent=2))
    info["files"].append("task.json")
    info["status"] = tdump.get("status")
    info["has_successful_answer"] = tdump.get("has_successful_answer")

    v = c.get_task(tid, verbose=True)  # full verbose response
    vdump = scrub(v.model_dump(mode="json"), "response", log)
    info["files"] += write_split(vdump, d, "response")

    try:  # every historical agent state, not just the latest
        h = c.get_task(tid, verbose=True, history=True)
        hstates = scrub(h.model_dump(mode="json").get("agent_state"), "agent_state_history", log)
        if hstates:
            (d / "agent_state_history.json").write_text(dumps(hstates))
            info["files"].append("agent_state_history.json")
            info["history_states"] = len(hstates)
    except Exception as e:  # noqa: BLE001
        print(f"[{label}] history fetch failed: {type(e).__name__}: {str(e)[:200]}", flush=True)

    try:  # files the trajectory created in Edison's data storage
        listing = c.list_files(tid)
        ids: list[str] = []
        find_entry_ids(listing, ids)
        if listing:
            (d / "files.json").write_text(dumps(scrub(listing, "files", log), indent=2))
            info["files"].append("files.json")
        for eid in ids:
            got = c.fetch_data_from_storage(eid)
            fdir = d / "files"
            fdir.mkdir(exist_ok=True)
            paths = got if isinstance(got, list) else [got]
            for p in paths:
                if p is None:
                    continue
                if isinstance(p, Path):
                    dest = fdir / safe_name(p.name)
                    (shutil.copytree if p.is_dir() else shutil.copy2)(p, dest)
                else:  # RawFetchResponse
                    dest = fdir / safe_name(str(p.filename or p.entry_name or eid))
                    dest.write_text(p.content)
                info["files"].append(f"files/{dest.name}")
        info["data_entries"] = len(ids)
    except Exception as e:  # noqa: BLE001
        print(f"[{label}] list_files/fetch failed: {type(e).__name__}: {str(e)[:200]}", flush=True)

    docs: dict[str, dict] = {}
    collect_docs(vdump.get("environment_frame"), docs)
    fa = tdump.get("formatted_answer") or ""
    refs = []
    for rec in docs.values():
        rec = dict(rec)
        rec["cited_in_answer"] = bool(rec.get("docname")) and str(rec["docname"]) in fa
        refs.append(rec)
    refs.sort(key=lambda r: (not r["cited_in_answer"], str(r.get("docname"))))
    (d / "references.json").write_text(dumps(refs, indent=2))
    info["files"].append("references.json")
    info["docs_found"] = len(refs)
    info["docs_cited"] = sum(r["cited_in_answer"] for r in refs)

    job, query = QUERIES[label]
    md = [
        f"# Edison answer: `{label}`",
        "",
        "> Edison Scientific output, saved as returned. It has NOT been full-text verified: read each",
        "> cited paper before relying on a claim, number or DOI.",
        "",
        f"- Task id: `{tid}`",
        f"- Job: `{tdump.get('job_name')}` (requested `{job.name}`)",
        f"- Status: `{tdump.get('status')}`; has_successful_answer: `{tdump.get('has_successful_answer')}`",
        f"- Created: {tdump.get('created_at')}; fetched: {now()}",
        "",
        "## Query",
        "",
        f"> {tdump.get('query') or query}",
        "",
        "## Answer (formatted, with references)",
        "",
        fa or tdump.get("answer") or "(no answer returned)",
        "",
    ]
    if tdump.get("answer_reasoning"):
        md += ["## Answer reasoning (as returned)", "", tdump["answer_reasoning"], ""]
    (d / "answer.md").write_text("\n".join(md))
    info["files"].insert(0, "answer.md")

    (d / "redactions.json").write_text(dumps(log, indent=2))
    info["files"].append("redactions.json")
    info["redactions"] = len(log)
    for f in info["files"]:
        p = d / f
        if p.is_file():
            print(f"[{label}] {f}: {size(p)}", flush=True)
    return info


RAW_NAMES = ("agent_state_history.json", "response.agent_state.json")
CHUNK_HEAD_RE = re.compile(r"^## \d+\. (\S+) pages? ([^\n(]+?)\s*\(Context ID: ([^)]+)\)", re.MULTILINE)


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def text_of(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(str(c.get("text", "")) for c in content if isinstance(c, dict) and c.get("type") == "text")
    return ""


def step_trace(history: list) -> list[dict[str, Any]]:
    """The conversation in the last agent state, with tool results reduced to what they cite."""
    last = None
    for step in history or []:
        tr = (step or {}).get("state", {}).get("transition", {}) if isinstance(step, dict) else {}
        for key in ("next_agent_state", "agent_state"):
            st = tr.get(key) if isinstance(tr, dict) else None
            if isinstance(st, dict) and isinstance(st.get("messages"), list):
                if last is None or len(st["messages"]) >= len(last):
                    last = st["messages"]
                break
    trace = []
    for i, m in enumerate(last or []):
        if not isinstance(m, dict):
            continue
        role = m.get("role")
        body = text_of(m.get("content"))
        rec: dict[str, Any] = {"i": i, "role": role}
        if role == "tool":
            rec["tool_call_id"] = m.get("tool_call_id")
            rec["chars"] = len(body)
            rec["sha256"] = hashlib.sha256(body.encode()).hexdigest()
            rec["cites"] = [{"doc": a, "pages": b.strip(), "context_id": c} for a, b, c in CHUNK_HEAD_RE.findall(body)]
            if not rec["cites"]:  # short status messages (search hits, counts) carry no paper text
                rec["text"] = body[:600]
        else:
            rec["text"] = body
            images = [c for c in (m.get("content") or []) if isinstance(c, dict) and c.get("type") == "image_url"]
            if images:
                rec["images_omitted"] = len(images)
        calls = m.get("tool_calls") or []
        if calls:
            rec["tool_calls"] = [
                {"id": c.get("id"), "name": (c.get("function") or {}).get("name"),
                 "arguments": (c.get("function") or {}).get("arguments")}
                for c in calls if isinstance(c, dict)
            ]
        trace.append(rec)
    return trace


def withhold_raw(out: Path, raw_dir: Path) -> None:
    """Move paper-text-bearing files out of the repo and record them (see the module docstring)."""
    for d in sorted(x for x in out.iterdir() if x.is_dir() and x.name.startswith("q")):
        rows: list[dict[str, Any]] = []
        rdir = raw_dir / d.name
        rdir.mkdir(parents=True, exist_ok=True)
        resp = d / "response.json"
        if resp.is_file():  # an agent_state small enough to stay inline still holds paper text
            r = json.loads(resp.read_text())
            if isinstance(r.get("agent_state"), (list, dict)):
                (d / "response.agent_state.json").write_text(dumps(r["agent_state"]))
                r["agent_state"] = {"$saved_separately": "response.agent_state.json"}
                resp.write_text(dumps(r))
        hist = d / "agent_state_history.json"
        if hist.is_file():
            (d / "trajectory-steps.json").write_text(dumps(step_trace(json.loads(hist.read_text())), indent=1))
        cands = [d / n for n in RAW_NAMES] + sorted((d / "files").glob("*.pkl"))
        for p in cands:
            if not p.is_file():
                continue
            reason = (
                "PaperQA Docs pickle: full-text chunks of the papers read, e-mail addresses, over GitHub's 100 MB limit"
                if p.suffix == ".pkl"
                else "agent messages hold verbatim full-text chunks and page images of copyrighted papers"
            )
            rows.append({"file": str(p.relative_to(d)), "bytes": p.stat().st_size, "sha256": sha256(p),
                         "reason": reason, "kept_at": "not in this repo; re-fetch from Edison by task id"})
            dest = rdir / p.relative_to(d)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(p), dest)
        if rows:
            old = json.loads((d / "withheld.json").read_text()) if (d / "withheld.json").is_file() else []
            seen = {r["file"] for r in rows}
            rows += [r for r in old if r["file"] not in seen]
            (d / "withheld.json").write_text(dumps(rows, indent=2))
            print(f"[{d.name[:28]}] withheld {len(rows)} file(s) to {raw_dir}", flush=True)


def secret_scan(out: Path) -> None:
    """Fail loudly (without printing any value) if the key, a signed URL or an e-mail was written."""
    key = os.environ.get("EDISON_PLATFORM_API_KEY", "").encode()
    bad = 0
    for p in sorted(out.rglob("*")):
        if not p.is_file() or p.name == Path(__file__).name:  # skip this script (it holds the patterns)
            continue
        data = p.read_bytes()
        text = data.decode("utf-8", errors="ignore")
        hits = []
        if key and key in data:
            hits.append("api-key")
        if SIGNED_RE.search(text):
            hits.append("signed-url")
        if EMAIL_RE.search(text):
            hits.append("email")
        if hits:
            bad += 1
            print(f"secret-scan: {p.relative_to(out)} contains {', '.join(hits)}", flush=True)
    print(f"secret-scan: {'clean' if not bad else f'{bad} file(s) flagged'}", flush=True)


def describe_error(e: BaseException) -> str:
    """Type, HTTP status and server message of an error, without any request headers or key."""
    parts = []
    for x in (e, e.__cause__, e.__context__):
        if x is None:
            continue
        resp = getattr(x, "response", None)
        code = getattr(resp, "status_code", None)
        body = ""
        if resp is not None:
            try:
                body = resp.text[:200]
            except Exception:  # noqa: BLE001
                body = ""
        msg = str(x).splitlines()[0][:200] if str(x) else ""
        parts.append(f"{type(x).__name__}" + (f" HTTP {code}" if code else "") + (f": {msg}" if msg else "")
                     + (f" | body: {body}" if body else ""))
    text = " <- ".join(parts)
    key = os.environ.get("EDISON_PLATFORM_API_KEY", "")
    if key and key in text:
        text = text.replace(key, "[key]")
    return EMAIL_RE.sub("[redacted-email]", text)


def cmd_login(out: Path) -> None:
    """Log in only, and record the outcome (for the README's status table)."""
    out.mkdir(parents=True, exist_ok=True)
    rec = {"at": now(), "client": f"edison-client {CLIENT_VERSION}", "endpoint": ENDPOINT}
    try:
        make_client()
        rec["result"] = "login ok"
    except Exception as e:  # noqa: BLE001
        rec["result"] = describe_error(e)
    print(f"login: {rec['result']}", flush=True)
    log = out / "login-log.json"
    prev = json.loads(log.read_text()) if log.exists() else []
    log.write_text(dumps(prev + [rec], indent=2) + "\n")


def cmd_submit(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    ids_file = out / "task-ids.json"
    if ids_file.exists():
        sys.exit(f"{ids_file} exists; refusing to submit twice")
    write_queries_md(out)
    c = make_client()
    rec: dict[str, Any] = {
        "date": DATE,
        "client": f"edison-client {CLIENT_VERSION}",
        "endpoint": ENDPOINT,
        "jobs": {},
        "tasks": {},
        "submitted_at": {},
        "errors": {},
    }
    for label, (job, q) in QUERIES.items():
        try:
            tid = str(c.create_task({"name": job, "query": q}))
        except Exception as e:  # noqa: BLE001
            rec["errors"][label] = describe_error(e)
            print(f"submit {label} failed: {rec['errors'][label]}", flush=True)
            ids_file.write_text(dumps(rec, indent=2) + "\n")
            continue
        rec["jobs"][label] = job.value
        rec["tasks"][label] = tid
        rec["submitted_at"][label] = now()
        ids_file.write_text(dumps(rec, indent=2) + "\n")  # after each task, so no id is lost
        print(f"submitted {label} ({job.name}): {tid} at {rec['submitted_at'][label]}", flush=True)
    print(f"wrote {ids_file}", flush=True)


def write_queries_md(out: Path) -> None:
    lines = [
        "# Edison queries: cold-wall versus hot-wall CVD for CNT forests",
        "",
        "Five Edison Scientific tasks behind the cold-wall versus hot-wall study (Rob Davis's comment on the",
        "v4 video at 2:14). Task ids are written to [`task-ids.json`](task-ids.json) at submission; each",
        "task's answer and fetched artifacts go in its `<label>-<task id>/` folder.",
        "",
        "| Field | Value |",
        "|---|---|",
        f"| Date | {DATE} |",
        f"| Client | `edison-client` {CLIENT_VERSION}, Python {sys.version.split()[0]} |",
        f"| Endpoint | `{ENDPOINT}` (the client's default PROD stage) |",
        "| Script | [`edison_tasks.py`](edison_tasks.py): `submit`, then `wait` (which also fetches) |",
        "",
        "The query texts below are verbatim; the same strings are in `QUERIES` in the script and in",
        "each task's `task.json` (`query`).",
        "",
    ]
    for label, (job, q) in QUERIES.items():
        lines += [f"## `{label}` (`JobNames.{job.name}` = `{job.value}`)", "", f"> {q}", ""]
    (out / "queries.md").write_text("\n".join(lines))


def load_ids(out: Path) -> dict[str, str]:
    return json.loads((out / "task-ids.json").read_text())["tasks"]


def cmd_fetch(out: Path, raw_dir: Path = Path("/tmp/edison-raw"), only_final: bool = False) -> None:
    c = make_client()
    infos = []
    for label, tid in load_ids(out).items():
        if only_final and str(c.get_task(tid, lite=True).status).lower() not in FINAL:
            print(f"[{label}] not final yet: skipped", flush=True)
            continue
        infos.append(fetch_one(c, label, tid, out))
    old = json.loads((out / "fetch-summary.json").read_text()).get("tasks", []) if (out / "fetch-summary.json").is_file() else []
    got = {i["label"] for i in infos}
    infos += [i for i in old if i.get("label") not in got]
    infos.sort(key=lambda i: i["label"])
    (out / "fetch-summary.json").write_text(dumps({"fetched_at": now(), "tasks": infos}, indent=2) + "\n")
    withhold_raw(out, raw_dir)
    secret_scan(out)


def cmd_wait(out: Path, max_wait_min: float, poll_s: float, raw_dir: Path = Path("/tmp/edison-raw")) -> None:
    ids = load_ids(out)
    c = make_client()
    start = time.monotonic()
    deadline = start + max_wait_min * 60
    status: dict[str, str] = {}
    print(f"[{now()}] waiting on {len(ids)} tasks, poll {poll_s:.0f} s, budget {max_wait_min:.0f} min", flush=True)
    while True:
        for label, tid in ids.items():
            if status.get(label) in FINAL:
                continue
            try:
                status[label] = str(c.get_task(tid, lite=True).status).lower()
            except Exception as e:  # noqa: BLE001
                status[label] = f"poll-error:{type(e).__name__}"
        mins = (time.monotonic() - start) / 60
        print(f"[{now()}] +{mins:.1f} min " + ", ".join(f"{k}={v}" for k, v in status.items()), flush=True)
        if all(s in FINAL for s in status.values()):
            print("all tasks final", flush=True)
            break
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            print(f"giving up after {max_wait_min:.0f} min: follow-up fetch needed for non-final tasks", flush=True)
            break
        time.sleep(min(poll_s, remaining))
    (out / "wait-log.json").write_text(
        dumps({"ended_at": now(), "waited_min": round((time.monotonic() - start) / 60, 1), "status": status}, indent=2) + "\n"
    )
    cmd_fetch(out, raw_dir)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["login", "submit", "wait", "fetch"])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--max-wait-min", type=float, default=45.0)
    ap.add_argument("--poll-s", type=float, default=240.0)
    ap.add_argument("--raw-dir", type=Path, default=Path("/tmp/edison-raw"), help="where withheld raw files go")
    ap.add_argument("--only-final", action="store_true", help="fetch: skip tasks that are still running")
    a = ap.parse_args()
    out = a.out.resolve()
    if a.cmd == "login":
        cmd_login(out)
    elif a.cmd == "submit":
        cmd_submit(out)
    elif a.cmd == "wait":
        cmd_wait(out, a.max_wait_min, a.poll_s, a.raw_dir)
    else:
        cmd_fetch(out, a.raw_dir, a.only_final)


if __name__ == "__main__":
    main()
