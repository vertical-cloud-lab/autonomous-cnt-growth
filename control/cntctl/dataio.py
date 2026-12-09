"""Open a run record without this package's classes: validate it, and export it to CSV with a
Frictionless Data Package descriptor (data-format.md, sections 4 and 6).

Readers need only the standard library: `json` for documents.jsonl and `csv` for the exports.
"""
from __future__ import annotations

import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from .recipe import recipe_sha256

FRICTIONLESS_TYPES = {"number": "number", "integer": "integer", "string": "string", "boolean": "boolean", "array": "array"}


def read_documents(run_dir: Path) -> list[tuple[str, dict]]:
    out = []
    with (Path(run_dir) / "documents.jsonl").open(encoding="utf-8") as f:
        for line in f:
            name, doc = json.loads(line)
            out.append((name, doc))
    return out


def streams(docs: list[tuple[str, dict]]) -> dict[str, tuple[dict, list[dict]]]:
    """stream name -> (descriptor, events in order)."""
    by_uid, out = {}, {}
    for name, doc in docs:
        if name == "descriptor":
            by_uid[doc["uid"]] = doc
            out[doc["name"]] = (doc, [])
        elif name == "event":
            d = by_uid[doc["descriptor"]]
            out[d["name"]][1].append(doc)
    return out


def validate_run(run_dir: Path, use_event_model: bool = True) -> list[str]:
    """Return every problem found (empty list: valid). Rules in data-format.md section 5."""
    run_dir = Path(run_dir)
    problems: list[str] = []
    try:
        docs = read_documents(run_dir)
    except Exception as e:  # noqa: BLE001
        return [f"documents.jsonl unreadable: {e}"]
    if not docs or docs[0][0] != "start":
        problems.append("the first document is not a start document")
    if docs and docs[-1][0] != "stop":
        problems.append("the last document is not a stop document (run interrupted?)")
    if use_event_model:
        try:
            from event_model import DocumentNames, schema_validators
            for i, (name, doc) in enumerate(docs):
                try:
                    schema_validators[DocumentNames[name]].validate(doc)
                except Exception as e:  # noqa: BLE001
                    problems.append(f"line {i + 1} ({name}): event-model schema: {str(e).splitlines()[0]}")
        except ImportError:
            problems.append("event-model is not installed: community-schema validation skipped (pip install event-model)")
    start = docs[0][1] if docs else {}
    for key in ("run_id", "recipe", "recipe_sha256", "envelope_sha256", "software", "devices", "data_format", "t0_utc"):
        if key not in start:
            problems.append(f"start document lacks {key!r}")
    if "recipe" in start and recipe_sha256(start["recipe"]) != start.get("recipe_sha256"):
        problems.append("recipe_sha256 does not match the recipe in the start document")
    env_file = run_dir / "envelope.yaml"
    if env_file.exists() and hashlib.sha256(env_file.read_bytes()).hexdigest() != start.get("envelope_sha256"):
        problems.append("envelope.yaml does not match envelope_sha256")
    last_t, seen_desc, seq = 0.0, {}, {}
    for i, (name, doc) in enumerate(docs):
        t = doc.get("time", last_t)
        if t < last_t - 1e-6:
            problems.append(f"line {i + 1}: time goes backwards")
        last_t = max(last_t, t)
        if name == "descriptor":
            seen_desc[doc["uid"]] = doc
            seq[doc["uid"]] = 0
            has_unit_field = "unit" in doc["data_keys"]
            for k, dk in doc["data_keys"].items():
                if dk["dtype"] == "number" and "units" not in dk and not has_unit_field:
                    problems.append(f"stream {doc['name']!r} key {k!r}: a number without units")
                if dk["dtype"] == "number" and dk["source"].startswith("device:") and not k.endswith("_sigma") \
                        and f"{k}_sigma" not in doc["data_keys"] and dk.get("units") != "s":
                    problems.append(f"stream {doc['name']!r} key {k!r}: a measured number without {k}_sigma")
        elif name == "event":
            if doc["descriptor"] not in seen_desc:
                problems.append(f"line {i + 1}: event before its descriptor")
                continue
            seq[doc["descriptor"]] += 1
            if doc["seq_num"] != seq[doc["descriptor"]]:
                problems.append(f"line {i + 1}: seq_num {doc['seq_num']} out of order")
            if seen_desc[doc["descriptor"]]["name"] == "indentation":
                f = run_dir / doc["data"]["curve_file"]
                if not f.exists() or hashlib.sha256(f.read_bytes()).hexdigest() != doc["data"]["curve_sha256"]:
                    problems.append(f"line {i + 1}: {doc['data']['curve_file']} missing or its hash differs")
    return problems


def export_csv(run_dir: Path) -> Path:
    """Write streams/<stream>.csv (time_utc, t_s, seq_num, then the data keys) and
    datapackage.json (Frictionless Data Package v1 with field units). Returns the descriptor path."""
    run_dir = Path(run_dir)
    docs = read_documents(run_dir)
    start = docs[0][1]
    t0 = start["time"]
    (run_dir / "streams").mkdir(exist_ok=True)
    resources = []
    for name, (desc, events) in streams(docs).items():
        keys = list(desc["data_keys"])
        path = run_dir / "streams" / f"{name}.csv"
        with path.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["time_utc", "t_s", "seq_num", *keys])
            for ev in events:
                utc = datetime.fromtimestamp(ev["time"], tz=timezone.utc).isoformat().replace("+00:00", "Z")
                w.writerow([utc, f"{ev['time'] - t0:.3f}", ev["seq_num"], *[ev["data"][k] for k in keys]])
        fields = [{"name": "time_utc", "type": "datetime", "description": "UTC, ISO 8601"},
                  {"name": "t_s", "type": "number", "unit": "s", "description": "seconds since run start"},
                  {"name": "seq_num", "type": "integer"}]
        for k, dk in desc["data_keys"].items():
            fd = {"name": k, "type": FRICTIONLESS_TYPES[dk["dtype"]], "source": dk["source"]}
            if "units" in dk:
                fd["unit"] = dk["units"]
            fields.append(fd)
        resources.append({"name": name, "path": f"streams/{name}.csv", "profile": "tabular-data-resource",
                          "format": "csv", "mediatype": "text/csv", "encoding": "utf-8",
                          "hash": "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest(),
                          "schema": {"fields": fields}})
    for p in sorted((run_dir / "arrays").glob("*.csv")):
        resources.append({"name": p.stem, "path": f"arrays/{p.name}", "profile": "tabular-data-resource",
                          "format": "csv", "mediatype": "text/csv", "encoding": "utf-8",
                          "hash": "sha256:" + hashlib.sha256(p.read_bytes()).hexdigest(),
                          "schema": {"fields": [{"name": "t_s", "type": "number", "unit": "s"},
                                                {"name": "depth_um", "type": "number", "unit": "um"},
                                                {"name": "force_mN", "type": "number", "unit": "mN"}]}})
    pkg = {"profile": "tabular-data-package", "name": start["run_id"], "title": f"CNT growth run {start['run_id']}",
           "created": start["t0_utc"], "keywords": ["carbon nanotube forest", "chemical vapor deposition", "in situ",
                                                     "nanoindentation", "autonomous experimentation"],
           "licenses": [{"name": "CC-BY-4.0", "path": "https://creativecommons.org/licenses/by/4.0/",
                         "title": "Creative Commons Attribution 4.0 (proposed; set by the data plan)"}],
           "sources": [{"title": "documents.jsonl (Bluesky event-model documents; the record of truth)",
                        "path": "documents.jsonl"}],
           "resources": resources}
    out = run_dir / "datapackage.json"
    out.write_text(json.dumps(pkg, indent=1) + "\n")
    return out
