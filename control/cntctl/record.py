"""The run record: Bluesky event-model documents, one (name, document) pair per line.

Layout and rules are in control/data-format.md. In short:
  runs/<run_id>/documents.jsonl   start, descriptor, event and stop documents, written and flushed
                                  line by line so a crash keeps everything up to it
  runs/<run_id>/recipe.yaml       the recipe exactly as checked (its hash is in the start document)
  runs/<run_id>/envelope.yaml     the envelope file exactly as checked (its hash too)
  runs/<run_id>/arrays/           bulk arrays (indentation curves) as CSV, referenced by path and hash
  runs/<run_id>/summary.json      one screen: status, exit code, hashes, key results

Each line is `json.dumps([name, doc])`, the layout suitcase-jsonl 0.2.2 writes. Times are UNIX
epoch seconds from one clock: the run's monotonic clock anchored to UTC at the start.
"""
from __future__ import annotations

import hashlib
import json
import math
import uuid
from pathlib import Path
from typing import Any

DATA_FORMAT = "cntctl-run/0.1"
NAMESPACE = uuid.UUID("6f1c3c1e-6a59-4d0c-9a8e-2c1b0e7f3a11")   # fixed: uids derive from run_id

# UCUM unit codes by key-name suffix (data-format.md, section 2). Longest suffix wins.
UNIT_SUFFIX = {
    "_C": "Cel", "_C_per_min": "Cel/min", "_sccm": "cm3/min", "_kPa": "kPa", "_s": "s", "_min": "min",
    "_um": "um", "_um_per_min": "um/min", "_mN": "mN", "_mN_per_um": "mN/um", "_mg": "mg",
    "_mg_per_cm2": "mg/cm2", "_mg_per_cm3": "mg/cm3", "_MPa": "MPa", "_fraction": "1", "_volumes": "1",
}


def unit_for(key: str) -> str | None:
    base = key[:-6] if key.endswith("_sigma") else key
    best = None
    for suf, unit in UNIT_SUFFIX.items():
        if base.endswith(suf) and (best is None or len(suf) > len(best[0])):
            best = (suf, unit)
    return best[1] if best else None


def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _clean(x: Any) -> Any:
    if isinstance(x, float) and not math.isfinite(x):
        raise ValueError("non-finite number in a record: a lost signal must be a fault, not a value")
    if isinstance(x, dict):
        return {k: _clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_clean(v) for v in x]
    return x


class RunRecord:
    def __init__(self, run_dir: Path, run_id: str, clock):
        self.dir = Path(run_dir)
        self.dir.mkdir(parents=True, exist_ok=False)
        (self.dir / "arrays").mkdir()
        self.run_id = run_id
        self.clock = clock
        self._f = (self.dir / "documents.jsonl").open("w", encoding="utf-8")
        self._n = 0
        self.start_uid: str | None = None
        self.descriptors: dict[str, dict] = {}
        self.seq: dict[str, int] = {}
        self.closed = False

    # -- low level ------------------------------------------------------------------------------
    def _uid(self) -> str:
        self._n += 1
        return str(uuid.uuid5(NAMESPACE, f"{self.run_id}/{self._n}"))

    def _emit(self, name: str, doc: dict) -> None:
        self._f.write(json.dumps([name, _clean(doc)], ensure_ascii=False, separators=(",", ":")) + "\n")
        self._f.flush()

    # -- documents ------------------------------------------------------------------------------
    def start(self, **metadata) -> str:
        self.start_uid = self._uid()
        doc = {"uid": self.start_uid, "time": self.clock.epoch(), "data_format": DATA_FORMAT, "run_id": self.run_id,
               "t0_utc": self.clock.utc_iso(),
               "time_base": "seconds since run start on one monotonic clock, anchored to UTC at t0_utc; "
                            "document times are UNIX epoch seconds on that clock"}
        doc.update(metadata)
        self._emit("start", doc)
        return self.start_uid

    def declare(self, stream: str, keys: dict[str, dict]) -> None:
        """keys: name -> {dtype, source, [shape], [units], [choices]}; units default from the suffix,
        and a '<key>_sigma' companion is added for every measured number (source starts 'device:')."""
        data_keys = {}
        for k, spec in keys.items():
            dk = {"dtype": spec["dtype"], "shape": spec.get("shape", []), "source": spec["source"]}
            units = spec.get("units", unit_for(k))
            if spec["dtype"] in ("number", "integer") and units:
                dk["units"] = units
            if "choices" in spec:
                dk["choices"] = spec["choices"]
            data_keys[k] = dk
            if spec["dtype"] == "number" and spec["source"].startswith("device:") and not spec.get("no_sigma"):
                sk = {"dtype": "number", "shape": [], "source": spec["source"]}
                if units:
                    sk["units"] = units
                data_keys[f"{k}_sigma"] = sk
        uid = self._uid()
        desc = {"uid": uid, "time": self.clock.epoch(), "run_start": self.start_uid, "name": stream,
                "data_keys": data_keys, "configuration": {}, "object_keys": {}, "hints": {}}
        self.descriptors[stream] = desc
        self.seq[stream] = 0
        self._emit("descriptor", desc)

    def event(self, stream: str, data: dict[str, Any]) -> None:
        desc = self.descriptors[stream]
        missing = set(desc["data_keys"]) - set(data)
        extra = set(data) - set(desc["data_keys"])
        if missing or extra:
            raise KeyError(f"stream {stream!r}: missing {sorted(missing)}, undeclared {sorted(extra)}")
        self.seq[stream] += 1
        when = self.clock.epoch()
        doc = {"uid": self._uid(), "time": when, "descriptor": desc["uid"], "seq_num": self.seq[stream],
               "data": data, "timestamps": {k: when for k in data}, "filled": {}}
        self._emit("event", doc)

    def write_array_csv(self, name: str, columns: dict[str, list]) -> tuple[str, str]:
        """Write a bulk array as CSV under arrays/ and return (relative path, sha256)."""
        rel = f"arrays/{name}.csv"
        keys = list(columns)
        n = len(columns[keys[0]])
        lines = [",".join(keys)]
        for r in range(n):
            lines.append(",".join(repr(float(columns[k][r])) for k in keys))
        p = self.dir / rel
        p.write_text("\n".join(lines) + "\n")
        return rel, sha256_file(p)

    def stop(self, exit_status: str, reason: str = "", **extra) -> None:
        if self.closed:
            return
        doc = {"uid": self._uid(), "time": self.clock.epoch(), "run_start": self.start_uid,
               "exit_status": exit_status, "reason": reason, "num_events": dict(self.seq)}
        doc.update(extra)
        self._emit("stop", doc)
        self._f.close()
        self.closed = True
