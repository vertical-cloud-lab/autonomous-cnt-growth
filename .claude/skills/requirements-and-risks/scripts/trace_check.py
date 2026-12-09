#!/usr/bin/env python3
"""Check the trace from science questions to requirements, risks and the BOM.

Reads <dir>/questions.yaml (SQ-nn), <dir>/requirements.yaml (REQ-nnn) and <dir>/risks.csv
(RISK-nnn), and with --bom the project BOM (bom-and-sourcing skill). Prints errors and warnings,
the agent-proposed numbers still waiting for a person, the hazards that need a stronger review, and
with --bom the cost that traces to each science question. Exits 1 on any error (and on warnings
with --strict).

    python .claude/skills/requirements-and-risks/scripts/trace_check.py \\
        --dir requirements --bom bom/bom.csv --md requirements/trace.md

Needs PyYAML. The risk levels follow BYU's Safety & Health Risk Assessment Matrix (v2).
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    sys.exit("trace_check.py needs PyYAML: pip install pyyaml")

PROBABILITY = ["A", "B", "C", "D", "E"]  # unlikely, seldom, occasional, likely, frequent
MATRIX = {  # consequence -> level for probability A..E (BYU matrix v2)
    "no injury": ["I", "I", "I", "I", "I"],
    "slight injury": ["I", "I", "I", "I", "I"],
    "moderate injury": ["I", "I", "I", "II", "II"],
    "serious injury": ["I", "II", "II", "II", "III"],
    "1-3 deaths": ["II", "II", "III", "III", "III"],
    "many deaths": ["III", "III", "III", "III", "III"],
}
SAFETY_CLASSES = {"fire", "explosion", "exposure", "pressure", "elevated-temperature", "low-temperature",
                  "shock", "laser", "radiation", "crushing", "cutting", "entanglement", "noise",
                  "falling", "ergonomic", "other"}
PROJECT_CLASSES = {"schedule", "cost", "technical", "supplier", "approval", "people", "other"}
DEFAULT_REQUIRED = "fire,explosion,exposure,pressure,elevated-temperature,shock,laser,crushing"
ENABLING = {"safety", "facility", "operation", "regulatory", "proposal"}
VERIFICATION = {"test", "inspection", "analysis", "review"}
Q_STATUS = {"proposed", "accepted", "dropped"}
R_STATUS = {"open", "closed", "accepted", "transferred"}
RISK_COLUMNS = ["id", "kind", "hazard_class", "hazard_or_failure", "cause", "effect", "consequence",
                "probability", "level", "severity_1to5", "likelihood_1to5", "controls",
                "residual_consequence", "residual_probability", "residual_level", "verified_by",
                "status", "evidence"]


def ids_in(value) -> list[str]:
    if value is None:
        return []
    if isinstance(value, (list, tuple)):
        return [str(v).strip() for v in value if str(v).strip()]
    return [v for v in re.split(r"[;,\s]+", str(value)) if v]


def text(value) -> str:
    return "" if value is None else str(value).strip()


def level(consequence: str, probability: str) -> str | None:
    c = re.sub(r"\s+", " ", consequence.lower().strip())
    c = {"none": "no injury", "slight": "slight injury", "moderate": "moderate injury",
         "serious": "serious injury"}.get(c, c)
    p = probability.strip().upper()
    if c not in MATRIX or p not in PROBABILITY:
        return None
    return MATRIX[c][PROBABILITY.index(p)]


def load_yaml_list(path: Path, errors: list[str]) -> list[dict]:
    if not path.exists():
        errors.append(f"{path}: missing")
        return []
    data = yaml.safe_load(path.read_text()) or []
    if not isinstance(data, list) or not all(isinstance(d, dict) for d in data):
        errors.append(f"{path}: must be a YAML list of mappings")
        return []
    return data


def check_questions(qs, errors, warnings) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for i, q in enumerate(qs):
        qid = text(q.get("id"))
        where = qid or f"questions.yaml item {i + 1}"
        if not re.fullmatch(r"SQ-\d{2}", qid):
            errors.append(f"{where}: id must look like SQ-01")
        if qid in out:
            errors.append(f"{where}: duplicate id")
        out[qid] = q
        for f in ("question", "why_it_matters", "only_this_instrument", "source"):
            if not text(q.get(f)):
                errors.append(f"{where}: missing {f}")
        status = text(q.get("status"))
        if status not in Q_STATUS:
            errors.append(f"{where}: status '{status}' not in {sorted(Q_STATUS)}")
        if status == "accepted":
            for f in ("accepted_by", "accepted_date", "accepted_quote"):
                if not text(q.get(f)):
                    errors.append(f"{where}: accepted, but {f} is empty (quote the person verbatim)")
        if status == "dropped":
            continue
        if len(text(q.get("only_this_instrument")).split()) < 12:
            warnings.append(f"{where}: only_this_instrument is too short to say what a commercial "
                            "system cannot do")
        checks = q.get("commercial_check") or []
        if not checks:
            (errors if status == "accepted" else warnings).append(
                f"{where}: no commercial_check (which commercial systems were checked, and what each lacks)")
        for c in checks:
            if not isinstance(c, dict):
                errors.append(f"{where}: commercial_check entries must be mappings")
                continue
            for f in ("system", "link", "checked", "lacks"):
                if not text(c.get(f)):
                    errors.append(f"{where}: commercial_check entry missing {f}")
            if text(c.get("link")) and not text(c.get("link")).startswith("http"):
                errors.append(f"{where}: commercial_check link is not a URL")
            if "example.com" in text(c.get("link")):
                warnings.append(f"{where}: commercial_check still has the template's example link")
        if "EXAMPLE" in text(q.get("question")):
            warnings.append(f"{where}: example question from the template is still present")
    return out


def check_requirements(reqs, questions, errors, warnings, agent):
    out: dict[str, dict] = {}
    for i, r in enumerate(reqs):
        rid = text(r.get("id"))
        where = rid or f"requirements.yaml item {i + 1}"
        if not re.fullmatch(r"REQ-\d{3}", rid):
            errors.append(f"{where}: id must look like REQ-001")
        if rid in out:
            errors.append(f"{where}: duplicate id")
        out[rid] = r
        statement = text(r.get("statement"))
        if not statement:
            errors.append(f"{where}: missing statement")
        elif not re.search(r"\d", statement) and not r.get("pass_fail"):
            warnings.append(f"{where}: statement has no number; give a limit, or set pass_fail: true "
                            "and state the pass condition")
        traces = ids_in(r.get("traces_to"))
        enabling = text(r.get("enabling"))
        if not traces and not enabling:
            errors.append(f"{where}: traces to no science question and has no enabling reason "
                          "(remove it, or say why it is needed)")
        for t in traces:
            if t not in questions:
                errors.append(f"{where}: traces_to unknown question {t}")
            elif text(questions[t].get("status")) == "dropped":
                warnings.append(f"{where}: traces_to {t}, which is dropped")
        if enabling and enabling not in ENABLING:
            errors.append(f"{where}: enabling '{enabling}' not in {sorted(ENABLING)}")
        source = text(r.get("source"))
        if not source:
            errors.append(f"{where}: missing source (who each number came from)")
        elif "agent-proposed" in source.lower():
            agent.append((rid, statement))
        if text(r.get("verification")) not in VERIFICATION:
            errors.append(f"{where}: verification must be one of {sorted(VERIFICATION)}")
        if not text(r.get("verified_by")):
            warnings.append(f"{where}: no verified_by (the POC, test, analysis or review that shows it)")
        result = text(r.get("result"))
        if result:
            if result not in {"pass", "fail", "not verified"} and not result.startswith("accepted"):
                errors.append(f"{where}: result '{result}' not pass / fail / not verified / accepted: ...")
            if result in {"pass", "fail"} and not text(r.get("evidence")):
                errors.append(f"{where}: result {result} without evidence (path of the record)")
    for qid, q in questions.items():
        if text(q.get("status")) == "dropped":
            continue
        if not any(qid in ids_in(r.get("traces_to")) for r in out.values()):
            (errors if text(q.get("status")) == "accepted" else warnings).append(
                f"{qid}: no requirement traces to it, so nothing in the design serves it yet")
    return out


def check_risks(path: Path, reqs, required, errors, warnings, review):
    if not path.exists():
        errors.append(f"{path}: missing")
        return []
    with path.open(newline="") as fh:
        rows = list(csv.DictReader(fh))
        header = rows[0].keys() if rows else []
    missing = [c for c in RISK_COLUMNS if rows and c not in header]
    if missing:
        errors.append(f"{path}: missing columns {missing}")
        return rows
    seen: set[str] = set()
    for i, r in enumerate(rows):
        r = {k: text(v) for k, v in r.items() if k}
        rid = r["id"]
        where = rid or f"risks.csv row {i + 2}"
        if not re.fullmatch(r"RISK-\d{3}", rid):
            errors.append(f"{where}: id must look like RISK-001")
        if rid in seen:
            errors.append(f"{where}: duplicate id")
        seen.add(rid)
        kind = r["kind"]
        if kind == "safety":
            if r["hazard_class"] not in SAFETY_CLASSES:
                errors.append(f"{where}: hazard_class '{r['hazard_class']}' not in {sorted(SAFETY_CLASSES)}")
            lv = level(r["consequence"], r["probability"])
            if lv is None:
                errors.append(f"{where}: consequence/probability must be one of {list(MATRIX)} / A-E")
            elif r["level"] and r["level"] != lv:
                errors.append(f"{where}: level {r['level']} but the BYU matrix gives {lv}")
            if r["residual_consequence"] or r["residual_probability"]:
                rl = level(r["residual_consequence"], r["residual_probability"])
                if rl is None:
                    errors.append(f"{where}: residual consequence/probability not on the matrix")
                elif r["residual_level"] and r["residual_level"] != rl:
                    errors.append(f"{where}: residual_level {r['residual_level']} but the matrix gives {rl}")
            if lv in {"II", "III"}:
                if not r["controls"] or not r["verified_by"]:
                    errors.append(f"{where}: level {lv} needs controls and verified_by")
                review.append((rid, lv, r["hazard_or_failure"]))
        elif kind == "project":
            if r["hazard_class"] not in PROJECT_CLASSES:
                errors.append(f"{where}: hazard_class '{r['hazard_class']}' not in {sorted(PROJECT_CLASSES)}")
            try:
                sev, lik = int(r["severity_1to5"]), int(r["likelihood_1to5"])
                if not (1 <= sev <= 5 and 1 <= lik <= 5):
                    raise ValueError
                if sev >= 4 and not r["controls"]:
                    errors.append(f"{where}: severity {sev} needs a control")
            except ValueError:
                errors.append(f"{where}: project risks need severity_1to5 and likelihood_1to5 (1 to 5)")
        else:
            errors.append(f"{where}: kind must be safety or project")
        for ref in ids_in(r["verified_by"]):
            if ref.startswith("REQ-") and ref not in reqs:
                errors.append(f"{where}: verified_by unknown requirement {ref}")
        status = r["status"]
        if status not in R_STATUS:
            errors.append(f"{where}: status '{status}' not in {sorted(R_STATUS)}")
        elif status != "open" and not r["evidence"]:
            errors.append(f"{where}: {status} needs evidence (date, record, and who accepted it)")
        if "EXAMPLE" in r["hazard_or_failure"]:
            warnings.append(f"{where}: example row from the template is still present")
    present = {text(r.get("hazard_class")) for r in rows if text(r.get("kind")) == "safety"}
    for c in required:
        if c not in present:
            warnings.append(f"risks.csv: no safety row for hazard class '{c}' (add one, or a row "
                            "closed as not applicable with the reason as evidence)")
    return rows


def bom_trace(path: Path, reqs, errors, warnings):
    buckets = defaultdict(lambda: [0, 0.0, 0.0, 0])  # lines, low, high, unpriced
    with path.open(newline="") as fh:
        for i, r in enumerate(csv.DictReader(fh)):
            r = {k: text(v) for k, v in r.items() if k}
            if r.get("status") == "dropped":
                continue
            where = f"BOM {r.get('id') or 'row ' + str(i + 2)}"
            traces = re.findall(r"REQ-\d{3}", r.get("traces_to", ""))
            if not traces:
                errors.append(f"{where}: traces_to names no requirement")
                continue
            sqs, enabling = set(), set()
            for t in traces:
                if t not in reqs:
                    errors.append(f"{where}: traces_to unknown requirement {t}")
                    continue
                sqs.update(ids_in(reqs[t].get("traces_to")))
                if text(reqs[t].get("enabling")):
                    enabling.add(text(reqs[t].get("enabling")))
            if sqs:
                key = "shared: " + " + ".join(sorted(sqs)) if len(sqs) > 1 else next(iter(sqs))
            elif enabling:
                key = "enabling: " + ", ".join(sorted(enabling))
            else:
                continue
            b = buckets[key]
            b[0] += 1
            try:
                qty = float(r.get("qty") or 0)
                lo, hi = float(r["unit_low_usd"]), float(r["unit_high_usd"])
                b[1] += qty * lo
                b[2] += qty * hi
            except (KeyError, ValueError):
                b[3] += 1
    return dict(sorted(buckets.items()))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", type=Path, default=Path("requirements"))
    ap.add_argument("--bom", type=Path)
    ap.add_argument("--md", type=Path, help="write a markdown trace summary here")
    ap.add_argument("--required-hazards", default=DEFAULT_REQUIRED,
                    help="safety hazard classes that must each have a row (comma-separated)")
    ap.add_argument("--strict", action="store_true", help="fail on warnings too")
    a = ap.parse_args()

    errors: list[str] = []
    warnings: list[str] = []
    agent: list[tuple[str, str]] = []
    review: list[tuple[str, str, str]] = []
    questions = check_questions(load_yaml_list(a.dir / "questions.yaml", errors), errors, warnings)
    reqs = check_requirements(load_yaml_list(a.dir / "requirements.yaml", errors), questions,
                              errors, warnings, agent)
    required = [c.strip() for c in a.required_hazards.split(",") if c.strip()]
    check_risks(a.dir / "risks.csv", reqs, required, errors, warnings, review)
    buckets = bom_trace(a.bom, reqs, errors, warnings) if a.bom else {}

    lines = ["# Trace summary", "",
             f"{len(questions)} science questions, {len(reqs)} requirements; "
             f"{len(errors)} errors, {len(warnings)} warnings.", "",
             "| Question | Status | Requirements | Verified |", "|---|---|---|---|"]
    for qid, q in questions.items():
        rs = [rid for rid, r in reqs.items() if qid in ids_in(r.get("traces_to"))]
        done = sum(text(reqs[x].get("result")) == "pass" for x in rs)
        lines.append(f"| {qid} | {text(q.get('status'))} | {', '.join(rs) or 'none'} | {done} of {len(rs)} |")
    if agent:
        lines += ["", "## Agent-proposed numbers waiting for a person", ""]
        lines += [f"- {rid}: {s}" for rid, s in agent]
    if review:
        lines += ["", "## Hazards at level II or III (need what-if, HAZOP or fault tree, and review)", ""]
        lines += [f"- {rid} (level {lv}): {h}" for rid, lv, h in review]
    if buckets:
        lines += ["", "## BOM cost by science question", "",
                  "| Serves | Lines | Low (USD) | High (USD) | Unpriced lines |", "|---|---|---|---|---|"]
        lines += [f"| {k} | {b[0]} | {b[1]:,.0f} | {b[2]:,.0f} | {b[3]} |" for k, b in buckets.items()]
    report = "\n".join(lines) + "\n"
    if a.md:
        a.md.write_text(report)
    print(report)
    for e in errors:
        print(f"ERROR {e}")
    for w in warnings:
        print(f"WARN  {w}")
    return 1 if errors or (a.strict and warnings) else 0


if __name__ == "__main__":
    sys.exit(main())
