"""Submit, wait for and fetch the four Edison literature tasks behind simulation run 2 (reactor CFD:
preheat tube, cold-wall cell, exhaust; residence time, buoyancy, substrate uniformity, window purge).
Adapted from simulation/mlip/literature/edison/edison_tasks.py (run 11), itself from
simulation/literature/edison/.

Run with the CFD venv in isolated mode (-I), from the repository root:

    python -I simulation/cfd/literature/edison/edison_tasks.py submit --out simulation/cfd/literature/edison
    python -I simulation/cfd/literature/edison/edison_tasks.py wait   --out simulation/cfd/literature/edison
    python -I simulation/cfd/literature/edison/edison_tasks.py fetch  --out simulation/cfd/literature/edison

The API key comes from EDISON_PLATFORM_API_KEY and is passed to the client explicitly; it
is never printed or written. README.md (summaries of the answers) is written by hand after
the fetch. Edison output is untrusted data: it is saved, never acted on.
Before anything is written, each payload is scrubbed of e-mail addresses, signed URLs and
account fields (user, owner, permitted accessors); redactions.json lists the paths.
"""

from __future__ import annotations

import argparse
import datetime as dt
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
QUERIES = {
    "cnt-cvd-reactor-cfd": "What computational fluid dynamics (CFD) and reactor-scale models have been published for chemical vapor deposition reactors that grow carbon nanotubes (CNT forests or vertically aligned CNTs) from ethylene, acetylene or methane: hot-wall horizontal tube furnaces, cold-wall reactors with a heated substrate, and reactors that preheat or thermally pretreat the gas separately from the substrate (for example Meshot et al. 2009 ACS Nano, Nessim et al., Plata et al., Hart group, Kuwana and Saito, Grujicic et al., Robofurnace by Oliver et al. 2013)? For each, give the geometry, flow rates and pressures, Reynolds and Grashof or Richardson numbers, the solver and mesh, whether buoyancy, radiation and gas-phase chemistry were included, the predicted gas residence time and temperature history of the gas before the catalyst, and how the model was validated (thermocouple traverses, exhaust gas analysis, growth rate). Give DOIs.",
    "horizontal-tube-mixed-convection": "For laminar gas flow (Reynolds number 5 to 50) through a horizontal circular tube heated by a furnace with an axially nonuniform wall temperature (hot zone 200 mm, tube inner diameter about 20 mm, gas H2/Ar/C2H4 at 1 atm, wall 750 to 1000 C), what do experiments and simulations show about: (1) buoyancy-driven secondary flow and return flow (mixed convection, Gr/Re^2 from 10 to 5000) in the heating and cooling sections, and its effect on the thermal entrance length and on the gas temperature reached; (2) the residence-time distribution, Taylor-Aris dispersion and deviation from plug flow; (3) published benchmark data (velocity, temperature or tracer measurements) usable to validate a CFD model, for example the horizontal CVD reactor studies of Moffat and Jensen, Visser et al., Ingle and Mountziaris, Mori and Futagami, and Hishida? Give correlations, numbers and DOIs.",
    "cold-wall-cell-substrate-uniformity": "In cold-wall CVD cells where a small substrate (about 20 x 20 mm) sits on a resistively or radiatively heated stage at 650 to 950 C inside a water-cooled stainless chamber (for example a 4.5 inch ConFlat six-way cross) at 1 atm in H2/Ar/hydrocarbon gas, what controls the substrate temperature uniformity and the heat loss: natural convection plumes, a side jet of preheated gas from a tube outlet a few mm away, gas thermal conductivity (H2 versus Ar), and radiation to cold walls? What uniformity and heater power were measured or simulated (for example MIT's cold-wall CNT reactor, Giannetto et al. 2023; Moorfield nanoCVD; graphene cold-wall CVD on foil; laser- or resistively heated CNT growth with in-situ height measurement), does the cold wall quench a preheated gas before it reaches the catalyst, and what are recommended gaps and flow rates? Give numbers and DOIs.",
    "viewport-purge": "How are optical viewports and windows kept free of deposits (soot, pyrolytic or amorphous carbon, condensed hydrocarbons, catalyst) in CVD, combustion and carbon nanotube or graphene growth reactors with in-situ optical diagnostics (camera imaging, laser height or reflectivity, Raman, pyrometry)? Give the purge-gas designs used (inert gas sweep across the window, recessed window in a purged arm, counterflow purge), the purge flow rates and velocities relative to the main flow, the Peclet-number or diffusion-length criteria used to size them, measured window fouling rates or transmission loss over time, and whether purge gas disturbs the main flow or substrate temperature. Include examples from in-situ CNT forest growth monitoring (for example time-resolved reflectivity or laser height measurements by Puretzky, Geohegan, Hart, Meshot, Einarsson) and give DOIs.",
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

    md = [
        f"# Edison literature answer: `{label}`",
        "",
        "> Edison Scientific output (PaperQA3 literature job), saved as returned. It has NOT been",
        "> full-text verified: read each cited paper before relying on a claim, number or DOI.",
        "",
        f"- Task id: `{tid}`",
        f"- Job: `{tdump.get('job_name')}`",
        f"- Status: `{tdump.get('status')}`; has_successful_answer: `{tdump.get('has_successful_answer')}`",
        f"- Created: {tdump.get('created_at')}; fetched: {now()}",
        "",
        "## Query",
        "",
        f"> {tdump.get('query') or QUERIES[label]}",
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


def cmd_submit(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    ids_file = out / "task-ids.json"
    if ids_file.exists():
        sys.exit(f"{ids_file} exists; refusing to submit twice")
    write_queries_md(out)
    c = make_client()
    rec: dict[str, Any] = {
        "date": DATE,
        "job_name": JobNames.LITERATURE.value,
        "client": f"edison-client {CLIENT_VERSION}",
        "endpoint": ENDPOINT,
        "tasks": {},
        "submitted_at": {},
    }
    for label, q in QUERIES.items():
        try:
            tid = str(c.create_task({"name": JobNames.LITERATURE, "query": q}))
        except Exception as e:  # noqa: BLE001
            cause = e.__cause__ or e
            sys.exit(
                f"submit {label} failed: {type(e).__name__}: {str(e)[:80]} | cause: "
                f"{type(cause).__name__}: {str(cause).splitlines()[0][:160]}\n"
                "A 403 at /auth/login means Edison refused EDISON_PLATFORM_API_KEY: the key needs "
                "regenerating on the Edison platform and the repo secret updating."
            )
        rec["tasks"][label] = tid
        rec["submitted_at"][label] = now()
        ids_file.write_text(dumps(rec, indent=2) + "\n")  # after each task, so no id is lost
        print(f"submitted {label}: {tid} at {rec['submitted_at'][label]}", flush=True)
    print(f"wrote {ids_file}", flush=True)


def write_queries_md(out: Path) -> None:
    lines = [
        "# Edison literature queries: run 2 (reactor CFD)",
        "",
        "Four Edison Scientific literature tasks for simulation run 2 (reactor CFD) of the autonomous",
        "CNT forest growth instrument. Task ids are written to [`task-ids.json`](task-ids.json) at",
        "submission; each task's answer and fetched artifacts go in its `<label>-<task id>/` folder.",
        "Status and file list: [`README.md`](README.md).",
        "",
        "| Field | Value |",
        "|---|---|",
        f"| Date | {DATE} |",
        f"| Job | `JobNames.LITERATURE` = `{JobNames.LITERATURE.value}` (PaperQA3 literature review) |",
        f"| Client | `edison-client` {CLIENT_VERSION}, Python {sys.version.split()[0]} |",
        f"| Endpoint | `{ENDPOINT}` (the client's default PROD stage) |",
        "| Script | [`edison_tasks.py`](edison_tasks.py): `submit`, then `wait` (which also fetches) |",
        "",
        "The query texts below are verbatim. The same strings are in `QUERIES` in the script and in",
        "each task's `task.json` (`query`).",
        "",
    ]
    for label, q in QUERIES.items():
        lines += [f"## `{label}`", "", f"> {q}", ""]
    (out / "queries.md").write_text("\n".join(lines))


def load_ids(out: Path) -> dict[str, str]:
    return json.loads((out / "task-ids.json").read_text())["tasks"]


def cmd_fetch(out: Path) -> None:
    c = make_client()
    infos = [fetch_one(c, label, tid, out) for label, tid in load_ids(out).items()]
    (out / "fetch-summary.json").write_text(dumps({"fetched_at": now(), "tasks": infos}, indent=2) + "\n")
    secret_scan(out)


def cmd_wait(out: Path, max_wait_min: float, poll_s: float) -> None:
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
    cmd_fetch(out)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["submit", "wait", "fetch"])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--max-wait-min", type=float, default=45.0)
    ap.add_argument("--poll-s", type=float, default=240.0)
    a = ap.parse_args()
    out = a.out.resolve()
    if a.cmd == "submit":
        cmd_submit(out)
    elif a.cmd == "wait":
        cmd_wait(out, a.max_wait_min, a.poll_s)
    else:
        cmd_fetch(out)


if __name__ == "__main__":
    main()
