#!/usr/bin/env python3
"""Check the proposal text and the BOM against proposal/canonical.yaml.

Standard library only; uses PyYAML when it is installed, otherwise a small parser for the YAML
subset the template uses (nested mappings, scalars, lists of scalars, comments).

    python check_consistency.py                     # run from the repo root; exit 1 on any error
    python check_consistency.py --md proposal/reviews/consistency.md
    python check_consistency.py --final             # placeholders and TBD facts become errors
    python check_consistency.py --strict            # warnings count as errors
    python check_consistency.py --no-pyyaml         # force the built-in parser

Errors: a tagged or phrase-matched value that differs from canonical.yaml; a tag naming an unknown
fact; a `sum_of` that does not add up; a BOM-linked total outside the BOM's low-high range; a
record id (SQ, REQ, RISK, DEC, POC) that does not exist; an NSF 27-500 rule broken (title prefix,
budget range, duration, Instrument Location line, required Project Description parts); contact
details in proposal text (public repo).
Warnings: a settled fact without a source; unpriced BOM lines under a BOM-linked total; URLs in the
Project Description; cost-sharing, commercialization-path or user-letter wording; British spelling.
Info: placeholders (TBD, TODO, XX) and facts that are not settled yet.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from datetime import date, datetime
from pathlib import Path

# NSF 27-500 (posted 2026-11-06, read 2026-12-09). Check the solicitation before changing these.
MRI = {
    "development": {"prefix": "MRI Development:", "max_months": 60,
                    "headings": ["Research Activities", "Broader Impacts",
                                 "Description of Instrument and Needs", "Instrument Management Plan"]},
    "acquisition": {"prefix": "MRI Acquisition:", "max_months": 36,
                    "headings": ["Research Activities", "Broader Impacts",
                                 "Description of Instrument and Needs", "Instrument Management Plan"]},
}
MRI_MIN_USD, MRI_MAX_USD, MRI_EXTERNAL_USERS_USD = 100_000, 4_000_000, 1_400_000
RESERVED = {"files", "terms"}
FACT_FIELDS = {"value", "kind", "source", "near", "tolerance", "bom", "sum_of", "unit", "note"}
RECORDS = {"SQ": "requirements/questions.yaml", "REQ": "requirements/requirements.yaml",
           "RISK": "requirements/risks.csv", "DEC": "decisions/decisions.csv", "POC": "poc"}
RECORD_ID = re.compile(r"\b(SQ|REQ|RISK|DEC|POC)-\d{2,}\b")

NUM = r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?"
MONEY_RE = re.compile(r"(?<![\w.])\\?\$\s*(" + NUM + r")\s*(k|K|M|million|thousand|B|billion)?(?![\w])")
NUMBER_RE = re.compile(r"(?<![\w.\-/])(" + NUM + r")(?![\d])")
MONTHS = {m: i + 1 for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"])}
MONTH = r"(Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\.?"
DATE_RES = [re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b"),
            re.compile(r"\b" + MONTH + r"\s+(\d{1,2}),?\s+(\d{4})\b"),
            re.compile(r"\b(\d{1,2})\s+" + MONTH + r",?\s+(\d{4})\b")]
MD_TAG = re.compile(r"<!--\s*canonical:\s*([\w.\-]+)\s*-->")
TEX_TAG = re.compile(r"(?<!\\)%\s*canonical:\s*([\w.\-]+)")
HEADING_RES = [re.compile(r"^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$"), re.compile(r"^\s*\*\*(.+?)\*\*\s*:?\s*$"),
               re.compile(r"\\(?:sub)*section\*?\{(.+?)\}"), re.compile(r"\\paragraph\*?\{(.+?)\}")]
PLACEHOLDER = re.compile(r"\bTBD\b|\bTODO\b|\bXX+\b|\?\?|\[citation needed\]|lorem ipsum", re.I)
EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")
PHONE = re.compile(r"(?<!\d)(?:\+1[\s.-]?)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}(?!\d)")
WORDING = [
    (re.compile(r"\bcost[- ]shar(?:e|ed|ing)\b|\bmatching funds?\b|\bin-kind\b", re.I),
     "NSF 27-500 prohibits voluntary committed cost sharing; list existing resources under Facilities instead"),
    (re.compile(r"path(?:way)? to commerciali[sz]ation|commerciali[sz]ation (?:plan|strategy|pathway)|go-to-market", re.I),
     "NSF 27-500: describe potential commercial impact, not a path to commercialization"),
    (re.compile(r"\bletters? of support\b|\bsupport letters?\b", re.I),
     "NSF 27-500 accepts no letters from potential users; key collaborators use the PAPPG commitment-letter format only"),
]
BRITISH = {
    "aluminium": "aluminum", "colour": "color", "colours": "colors", "coloured": "colored",
    "behaviour": "behavior", "behaviours": "behaviors", "behavioural": "behavioral", "favour": "favor",
    "favourable": "favorable", "labour": "labor", "vapour": "vapor", "vapours": "vapors",
    "centre": "center", "centres": "centers", "centred": "centered", "fibre": "fiber", "fibres": "fibers",
    "metre": "meter", "metres": "meters", "litre": "liter", "litres": "liters",
    "millimetre": "millimeter", "millimetres": "millimeters", "micrometre": "micrometer",
    "micrometres": "micrometers", "nanometre": "nanometer", "nanometres": "nanometers",
    "centimetre": "centimeter", "centimetres": "centimeters", "sulphur": "sulfur", "grey": "gray",
    "programme": "program", "programmes": "programs", "defence": "defense", "licence": "license",
    "ageing": "aging", "mould": "mold", "moulds": "molds", "moulded": "molded", "modelling": "modeling",
    "modelled": "modeled", "labelled": "labeled", "labelling": "labeling", "travelled": "traveled",
    "travelling": "traveling", "fuelled": "fueled", "signalling": "signaling", "whilst": "while",
    "amongst": "among", "learnt": "learned", "catalogue": "catalog", "enrolment": "enrollment",
    "fulfil": "fulfill", "judgement": "judgment", "acknowledgement": "acknowledgment",
    "practise": "practice", "practised": "practiced",
}
BRITISH_RE = re.compile(r"\b(" + "|".join(sorted(BRITISH, key=len, reverse=True)) + r")\b", re.I)
ISE_RE = re.compile(
    r"\b((?:characteri|optimi|organi|utili|minimi|maximi|recogni|reali|stabili|normali|visuali|"
    r"parameteri|crystalli|functionali|summari|prioriti|standardi|generali|speciali|polymeri|oxidi|"
    r"ioni|locali|initiali|customi|authori|harmoni|mobili|neutrali|categori|digiti|randomi|"
    r"discreti|seriali)s(?:e|ed|es|ing|ation|ations|er|ers)|(?:synthesi|emphasi|hypothesi)s(?:e|ed|ing)|"
    r"(?:analy|cataly|paraly)s(?:e|ed|ing))\b", re.I)


# --------------------------------------------------------------------------- YAML subset parser
def _strip_comment(line: str) -> str:
    quote = None
    for i, ch in enumerate(line):
        if quote:
            if ch == quote:
                quote = None
        elif ch in "'\"" and (i == 0 or line[i - 1] in " \t:[,-"):
            quote = ch
        elif ch == "#" and (i == 0 or line[i - 1] in " \t"):
            return line[:i]
    return line


def _split_flow(s: str) -> list[str]:
    parts, cur, quote = [], "", None
    for ch in s:
        if quote:
            cur += ch
            quote = None if ch == quote else quote
        elif ch in "'\"":
            cur += ch
            quote = ch
        elif ch == ",":
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    parts.append(cur)
    return [p.strip() for p in parts if p.strip()]


def _scalar(s: str):
    s = s.strip()
    if not s:
        return None
    if len(s) >= 2 and s[0] in "'\"" and s[-1] == s[0]:
        body = s[1:-1]
        return body.replace("''", "'") if s[0] == "'" else body.replace('\\"', '"').replace("\\\\", "\\")
    if s[0] == "[" and s[-1] == "]":
        return [_scalar(x) for x in _split_flow(s[1:-1])]
    if s[0] == "{":
        raise ValueError(f"flow mappings need PyYAML: {s!r}")
    low = s.lower()
    if low in ("true", "yes", "on"):
        return True
    if low in ("false", "no", "off"):
        return False
    if low in ("null", "~"):
        return None
    if re.fullmatch(r"[-+]?\d[\d_]*", s):
        return int(s.replace("_", ""))
    if re.fullmatch(r"[-+]?(?:\d[\d_]*)?\.\d+(?:[eE][-+]?\d+)?|[-+]?\d[\d_]*(?:\.\d*)?[eE][-+]?\d+", s):
        return float(s.replace("_", ""))
    return s


def parse_yaml_lite(text: str):
    lines = []
    for n, raw in enumerate(text.splitlines(), 1):
        line = _strip_comment(raw).rstrip()
        if not line.strip() or line.strip() in ("---", "..."):
            continue
        indent = len(line) - len(line.lstrip(" "))
        if line[indent:indent + 1] == "\t":
            raise ValueError(f"line {n}: tab in indentation")
        lines.append((indent, line.strip(), n))
    pos = 0

    def is_item(s):
        return s == "-" or s.startswith("- ")

    def block(indent):
        nonlocal pos
        if is_item(lines[pos][1]):
            out = []
            while pos < len(lines) and lines[pos][0] == indent and is_item(lines[pos][1]):
                item = lines[pos][1][1:].strip()
                if re.match(r"^[^'\"\[][^:]*:(\s|$)", item):
                    raise ValueError(f"line {lines[pos][2]}: lists of mappings need PyYAML")
                out.append(_scalar(item))
                pos += 1
            return out
        out = {}
        while pos < len(lines) and lines[pos][0] == indent and not is_item(lines[pos][1]):
            ind, s, n = lines[pos]
            m = re.match(r"^(\"[^\"]*\"|'[^']*'|[^:]+?)\s*:(?:\s+(.*))?$", s)
            if not m:
                raise ValueError(f"line {n}: cannot parse {s!r}")
            key, rest = m.group(1).strip("'\""), (m.group(2) or "").strip()
            pos += 1
            if rest in ("|", ">", "|-", ">-"):
                raise ValueError(f"line {n}: block scalars need PyYAML")
            if rest:
                out[key] = _scalar(rest)
            elif pos < len(lines) and (lines[pos][0] > ind or (lines[pos][0] == ind and is_item(lines[pos][1]))):
                out[key] = block(lines[pos][0])
            else:
                out[key] = None
        return out

    if not lines:
        return {}
    result = block(lines[0][0])
    if pos != len(lines):
        raise ValueError(f"line {lines[pos][2]}: unexpected indentation")
    return result


def load_yaml(path: Path, allow_pyyaml: bool = True):
    text = path.read_text(encoding="utf-8")
    data = None
    if allow_pyyaml:
        try:
            import yaml  # type: ignore
            data = yaml.safe_load(text)
        except ImportError:
            pass
    if data is None:
        data = parse_yaml_lite(text)

    def norm(x):
        if isinstance(x, dict):
            return {str(k): norm(v) for k, v in x.items()}
        if isinstance(x, list):
            return [norm(v) for v in x]
        if isinstance(x, (date, datetime)):
            return x.isoformat()[:10]
        return x
    return norm(data or {})


# --------------------------------------------------------------------------- facts
def flatten(node: dict, prefix: str = "") -> dict:
    facts = {}
    for k, v in node.items():
        if not prefix and k in RESERVED:
            continue
        key = prefix + k
        if isinstance(v, dict) and "value" in v:
            unknown = set(v) - FACT_FIELDS
            if unknown:
                raise ValueError(f"{key}: unknown field(s) {sorted(unknown)}")
            facts[key] = dict(v)
        elif isinstance(v, dict):
            facts.update(flatten(v, key + "."))
        else:
            facts[key] = {"value": v}
    for key, f in facts.items():
        f.setdefault("kind", infer_kind(key, f["value"]))
        if f["kind"] not in ("usd", "number", "date", "text", "list"):
            raise ValueError(f"{key}: kind must be usd, number, date, text or list")
        if f["kind"] in ("usd", "number") and not unsettled(f["value"]):
            if isinstance(f["value"], bool) or not isinstance(f["value"], (int, float)):
                raise ValueError(f"{key}: kind {f['kind']} needs a plain number, not {f['value']!r}")
        if isinstance(f.get("near"), str):
            f["near"] = [f["near"]]
    return facts


def infer_kind(key: str, value) -> str:
    if key.endswith("_usd"):
        return "usd"
    if isinstance(value, bool):
        return "text"
    if isinstance(value, (int, float)):
        return "number"
    if isinstance(value, list):
        return "list"
    if isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return "date"
    return "text"


def unsettled(value) -> bool:
    if value is None:
        return True
    if isinstance(value, str):
        return not value.strip() or bool(re.search(r"\bTBD\b", value))
    if isinstance(value, list):
        return not value or any(unsettled(v) for v in value)
    return False


def show(kind: str, v) -> str:
    if kind == "usd" and isinstance(v, (int, float)):
        return f"${v:,.0f}" if float(v).is_integer() else f"${v:,.2f}"
    return str(v)


# --------------------------------------------------------------------------- values in text
def find_values(kind: str, text: str):
    """Yield (value, decimals, multiplier, start, end, raw) for each value of `kind` in text."""
    if kind == "usd":
        mult = {"k": 1e3, "K": 1e3, "thousand": 1e3, "M": 1e6, "million": 1e6, "B": 1e9, "billion": 1e9}
        for m in MONEY_RE.finditer(text):
            mant = m.group(1).replace(",", "")
            dec = len(mant.split(".")[1]) if "." in mant else 0
            mu = mult.get(m.group(2) or "", 1.0)
            yield float(mant) * mu, dec, mu, m.start(), m.end(), m.group(0).strip().lstrip("\\")
    elif kind == "number":
        for m in NUMBER_RE.finditer(text):
            mant = m.group(1).replace(",", "")
            dec = len(mant.split(".")[1]) if "." in mant else 0
            yield float(mant), dec, 1.0, m.start(), m.end(), m.group(0)
    elif kind == "date":
        hits = []
        for i, rx in enumerate(DATE_RES):
            for m in rx.finditer(text):
                g = m.groups()
                try:
                    if i == 0:
                        d = date(int(g[0]), int(g[1]), int(g[2]))
                    elif i == 1:
                        d = date(int(g[2]), MONTHS[g[0][:3].lower()], int(g[1]))
                    else:
                        d = date(int(g[2]), MONTHS[g[1][:3].lower()], int(g[0]))
                except ValueError:
                    continue
                hits.append((d.isoformat(), 0, 1.0, m.start(), m.end(), m.group(0)))
        yield from sorted(hits, key=lambda h: h[3])


def same(kind: str, found, dec: int, mult: float, canon, tol) -> bool:
    if kind == "date":
        return found == str(canon)
    c = float(canon)
    if tol not in (None, ""):
        t = str(tol).strip()
        lim = abs(c) * float(t[:-1]) / 100 if t.endswith("%") else float(t)
        return abs(found - c) <= lim + 1e-9
    # A rounded mention ("$2.5M", "900") matches when the canonical value rounds to it.
    return abs(c / mult - found / mult) <= 0.5 * 10 ** -dec + 1e-9


def clean_text(seg: str) -> str:
    seg = re.sub(r"<!--.*?-->", "", seg)
    seg = re.sub(r"\\[A-Za-z]+\*?\{", "", seg).replace("}", "")
    seg = seg.strip().lstrip("#>-+* ").strip().strip("*_ ").rstrip(".,;:").strip()
    return " ".join(seg.split())


# --------------------------------------------------------------------------- checks
class Report:
    def __init__(self):
        self.items = {"ERROR": [], "WARN": [], "INFO": []}

    def add(self, level, msg):
        if msg not in self.items[level]:
            self.items[level].append(msg)


def heading_lines(text: str) -> list[str]:
    out = []
    for line in text.splitlines():
        for rx in HEADING_RES:
            m = rx.search(line)
            if m:
                out.append(clean_text(m.group(1)))
                break
    return out


def bom_totals(path: Path, select):
    low = high = 0.0
    unpriced, n = [], 0
    with path.open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            r = {k: (v or "").strip() for k, v in r.items() if k}
            if r.get("status") == "dropped":
                continue
            m = re.match(r"[A-Za-z]+", r.get("id", ""))
            if select not in (None, "all") and (not m or m.group(0) not in select):
                continue
            try:
                qty = float(r.get("qty") or 0)
            except ValueError:
                continue
            if qty <= 0:
                continue
            n += 1
            lo, hi = r.get("unit_low_usd", "").replace(",", ""), r.get("unit_high_usd", "").replace(",", "")
            lo, hi = lo or hi, hi or lo
            try:  # same rules as bom_check.py; "on request" or blank counts as unpriced
                lo, hi = float(lo), float(hi)
            except ValueError:
                unpriced.append(r.get("id", "?"))
                continue
            low += qty * lo
            high += qty * hi
    return low, high, unpriced, n


def check(root: Path, canonical: Path, bom: Path, final: bool, allow_pyyaml: bool) -> Report:
    rep = Report()
    data = load_yaml(canonical, allow_pyyaml)
    facts = flatten(data)
    files_cfg = data.get("files") or {}
    terms = data.get("terms") or {}
    sol_type = str((facts.get("solicitation.proposal_type") or {}).get("value") or "development").lower()
    rules = MRI.get(sol_type, MRI["development"])

    # Canonical file itself: sources, record ids, sums, BOM ranges, solicitation rules.
    open_keys = [k for k, f in facts.items() if unsettled(f["value"])]
    if open_keys and final:
        for k in open_keys:
            rep.add("ERROR", f"{canonical.name}: {k} is not settled ({facts[k]['value']!r})")
    elif open_keys:
        rep.add("INFO", f"{canonical.name}: {len(open_keys)} fact(s) not settled: {', '.join(open_keys)}")
    for key, f in facts.items():
        v = f["value"]
        if not unsettled(v) and not f.get("source"):
            rep.add("WARN", f"{canonical.name}: {key} = {show(f['kind'], v)} has no source")
        for rid in RECORD_ID.finditer(str(f.get("source") or "")):
            rec = root / RECORDS[rid.group(1)]
            if not rec.exists():
                rep.add("WARN", f"{canonical.name}: {key} cites {rid.group(0)} but {RECORDS[rid.group(1)]} does not exist yet")
            elif rid.group(1) == "POC":
                if not list(rec.glob(rid.group(0) + "*")):
                    rep.add("ERROR", f"{canonical.name}: {key} cites {rid.group(0)}, which has no folder in poc/")
            elif not re.search(r"\b" + re.escape(rid.group(0)) + r"\b", rec.read_text(encoding="utf-8")):
                rep.add("ERROR", f"{canonical.name}: {key} cites {rid.group(0)}, which is not in {RECORDS[rid.group(1)]}")
        if f.get("sum_of"):
            parts = list(f["sum_of"])
            missing = [p for p in parts if p not in facts]
            if missing:
                rep.add("ERROR", f"{canonical.name}: {key} sum_of names unknown fact(s) {missing}")
            elif not unsettled(v) and all(not unsettled(facts[p]["value"]) for p in parts):
                total = sum(float(facts[p]["value"]) for p in parts)
                if not same("number", total, 2, 1.0, v, f.get("tolerance")):
                    rep.add("ERROR", f"{canonical.name}: {key} = {show(f['kind'], v)} but {' + '.join(parts)} = {show(f['kind'], total)}")
        if f.get("bom") is not None:
            if not bom.exists():
                rep.add("WARN", f"{key}: linked to the BOM but {bom} does not exist")
            else:
                sel = f["bom"] if isinstance(f["bom"], list) else str(f["bom"])
                low, high, unpriced, n = bom_totals(bom, sel)
                where = f"BOM ({'all lines' if sel == 'all' else 'ids ' + ', '.join(sel)}, {n} lines)"
                if unpriced:
                    rep.add("WARN", f"{key}: {where} has unpriced lines {', '.join(unpriced)}; the range is incomplete")
                if unsettled(v):
                    rep.add("INFO", f"{key}: {where} ranges {show('usd', low)} to {show('usd', high)}")
                else:
                    t = str(f.get("tolerance") or "0")
                    pad = (float(t[:-1]) / 100 * high) if t.endswith("%") else float(t)
                    if not (low - pad - 0.5 <= float(v) <= high + pad + 0.5):
                        rep.add("ERROR", f"{key} = {show('usd', v)} is outside the {where} range {show('usd', low)} to {show('usd', high)}")

    def val(key):
        f = facts.get(key)
        return None if not f or unsettled(f["value"]) else f["value"]

    total = val("budget.total_usd")
    if total is not None and not (MRI_MIN_USD <= float(total) <= MRI_MAX_USD):
        rep.add("ERROR", f"budget.total_usd {show('usd', total)} is outside the MRI range $100,000 to $4,000,000 (NSF 27-500)")
    months = val("budget.duration_months")
    if months is not None and float(months) > rules["max_months"]:
        rep.add("ERROR", f"budget.duration_months {months} exceeds {rules['max_months']} for {sol_type} (NSF 27-500)")
    title = (facts.get("title") or {}).get("value")
    if isinstance(title, str) and not title.startswith(rules["prefix"]):
        rep.add("ERROR", f"title must begin with {rules['prefix']!r} (NSF 27-500): {title!r}")

    # Proposal text.
    scan = files_cfg.get("scan") or ["proposal/**/*.md", "proposal/**/*.tex"]
    exclude = files_cfg.get("exclude") or ["proposal/reviews/**"]
    paths = sorted({p for g in scan for p in root.glob(g) if p.is_file()} -
                   {p for g in exclude for p in root.glob(g)} - {canonical.resolve(), canonical})
    if not paths:
        rep.add("INFO", "no proposal text found (" + ", ".join(scan) + ")")
    pd_path = root / (files_cfg.get("project_description") or "proposal/project-description.md")
    ps_path = root / (files_cfg.get("project_summary") or "proposal/project-summary.md")
    term_res = [(canon_t, re.compile(r"(?<![\w-])" + re.escape(w) + r"(?![\w-])"))
                for canon_t, wrongs in terms.items() for w in (wrongs or [])]
    placeholders = 0

    for path in paths:
        rel = path.relative_to(root).as_posix()
        is_tex = path.suffix == ".tex"
        text = path.read_text(encoding="utf-8", errors="replace")
        for n, line in enumerate(text.splitlines(), 1):
            at = f"{rel}:{n}"
            if "canonical: ignore" in line:
                continue
            tag_rx = TEX_TAG if is_tex else MD_TAG
            tagged, start = set(), 0
            for m in tag_rx.finditer(line):
                key = m.group(1)
                seg = line[start:m.start()]
                start = m.end()
                tagged.add(key)
                f = facts.get(key)
                if f is None:
                    rep.add("ERROR", f"{at}: tag names {key!r}, which is not in {canonical.name}")
                    continue
                if unsettled(f["value"]):
                    continue
                if f["kind"] == "list":
                    missing = [str(x) for x in f["value"] if str(x).lower() not in seg.lower()]
                    if missing:
                        rep.add("ERROR", f"{at}: {key}: text before the tag does not name {missing}")
                    continue
                if f["kind"] == "text":
                    want = " ".join(str(f["value"]).split())
                    got = clean_text(seg)
                    if not got.endswith(want):
                        rep.add("ERROR", f"{at}: {key}: text says {got[-(len(want) + 20):]!r}, canonical is {want!r}")
                    continue
                hits = list(find_values(f["kind"], seg))
                if not hits:
                    rep.add("ERROR", f"{at}: {key} tag has no {f['kind']} value before it")
                    continue
                found, dec, mult, _, _, raw = hits[-1]
                if not same(f["kind"], found, dec, mult, f["value"], f.get("tolerance")):
                    rep.add("ERROR", f"{at}: {key}: text says {raw}, canonical is {show(f['kind'], f['value'])}")
            for key, f in facts.items():
                if key in tagged or not f.get("near") or unsettled(f["value"]) or f["kind"] not in ("usd", "number", "date"):
                    continue
                for phrase in f["near"]:
                    for pm in re.finditer(re.escape(phrase), line, re.I):
                        window = re.split(r"(?<=[.;])\s", line[pm.end():pm.end() + 160])[0]
                        hits = list(find_values(f["kind"], window))
                        if hits:
                            found, dec, mult, _, _, raw = hits[0]
                            if not same(f["kind"], found, dec, mult, f["value"], f.get("tolerance")):
                                rep.add("ERROR", f"{at}: {key} (after {phrase!r}): text says {raw}, canonical is {show(f['kind'], f['value'])}")
            plain = MD_TAG.sub("", line)
            if EMAIL.search(plain) or PHONE.search(plain):
                rep.add("ERROR", f"{at}: contact details in proposal text (public repo): remove them")
            for rx, why in WORDING:
                if rx.search(plain):
                    rep.add("WARN", f"{at}: {why}")
            for m in BRITISH_RE.finditer(plain):
                rep.add("WARN", f"{at}: {m.group(0)!r} is British spelling; use {BRITISH[m.group(0).lower()]!r}")
            for m in ISE_RE.finditer(plain):
                w = m.group(0)
                rep.add("WARN", f"{at}: {w!r} is British spelling; use {re.sub(r's(?=(e|ed|es|ing|ation|ations|er|ers)$)', 'z', w, count=1)!r}")
            for canon_t, rx in term_res:
                if rx.search(plain):
                    rep.add("WARN", f"{at}: write {canon_t!r} (terms in {canonical.name})")
            if PLACEHOLDER.search(plain):
                placeholders += 1
                if final:
                    rep.add("ERROR", f"{at}: placeholder left in: {plain.strip()[:100]!r}")
        if path == pd_path and re.search(r"https?://", text):
            rep.add("WARN", f"{rel}: URLs in the Project Description (the PAPPG says not to use them)")

    if placeholders and not final:
        rep.add("INFO", f"{placeholders} line(s) with placeholders (TBD, TODO, XX); --final turns them into errors")

    # Project Description structure (NSF 27-500 section V.A.b; PAPPG II.D.2.d).
    if pd_path.exists():
        text = pd_path.read_text(encoding="utf-8", errors="replace")
        heads = [h.lower() for h in heading_lines(text)]
        for h in files_cfg.get("required_headings") or rules["headings"]:
            if not any(h.lower() in x for x in heads):
                rep.add("ERROR", f"{pd_path.relative_to(root)}: no heading for {h!r} (NSF 27-500 Project Description)")
        if not any(x == "broader impacts" for x in heads):
            rep.add("WARN", f"{pd_path.relative_to(root)}: the PAPPG wants 'Broader Impacts' as a heading on its own line")
        if not any("results of prior nsf support" in x for x in heads):
            rep.add("INFO", f"{pd_path.relative_to(root)}: no 'Results of Prior NSF Support' heading (required if a PI or co-PI has NSF support)")
        loc = re.search(r"^[\s*_>#-]*Instrument Location:\s*(.*)$", text, re.M)
        if not loc:
            rep.add("ERROR", f"{pd_path.relative_to(root)}: no 'Instrument Location: ...' line (NSF 27-500)")
        elif val("instrument.location") is not None and clean_text(loc.group(1)) != " ".join(str(val("instrument.location")).split()):
            rep.add("ERROR", f"{pd_path.relative_to(root)}: Instrument Location is {clean_text(loc.group(1))!r}, canonical is {val('instrument.location')!r}")
        if total is not None and float(total) > MRI_EXTERNAL_USERS_USD and not re.search(r"external users?", text, re.I):
            rep.add("WARN", f"{pd_path.relative_to(root)}: requests over $1.4 million must address regional or national impact and external user access")
        words = len(re.findall(r"[A-Za-z0-9][\w'-]*", MD_TAG.sub("", text)))
        rep.add("INFO", f"{pd_path.relative_to(root)}: {words} words; the compiled PDF decides the 15-page limit")
    elif paths:
        rep.add("WARN", f"{pd_path.relative_to(root)} not found; Project Description checks skipped")
    if ps_path.exists():
        heads = [h.lower() for h in heading_lines(ps_path.read_text(encoding="utf-8", errors="replace"))]
        for h in ("Overview", "Intellectual Merit", "Broader Impacts"):
            if not any(h.lower() in x for x in heads):
                rep.add("WARN", f"{ps_path.relative_to(root)}: no {h!r} part (PAPPG Project Summary)")
    return rep


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, default=Path("."))
    ap.add_argument("--canonical", type=Path, default=None, help="default: <root>/proposal/canonical.yaml")
    ap.add_argument("--bom", type=Path, default=None, help="default: <root>/bom/bom.csv")
    ap.add_argument("--md", type=Path, help="also write the report as Markdown")
    ap.add_argument("--final", action="store_true", help="placeholders and unsettled facts are errors")
    ap.add_argument("--strict", action="store_true", help="warnings count as errors")
    ap.add_argument("--no-pyyaml", action="store_true", help="use the built-in YAML subset parser")
    a = ap.parse_args()
    root = a.root.resolve()
    canonical = (a.canonical or root / "proposal" / "canonical.yaml").resolve()
    bom = (a.bom or root / "bom" / "bom.csv").resolve()
    if not canonical.exists():
        print(f"no {canonical}: copy .claude/skills/proposal-consistency-check/templates/canonical.yaml there")
        return 2
    try:
        rep = check(root, canonical, bom, a.final, not a.no_pyyaml)
    except ValueError as e:
        print(f"ERROR reading {canonical}: {e}")
        return 2
    e, w, i = (len(rep.items[k]) for k in ("ERROR", "WARN", "INFO"))
    lines = [f"proposal-consistency-check: {e} error(s), {w} warning(s), {i} info"]
    for level in ("ERROR", "WARN", "INFO"):
        lines += [f"{level} {m}" for m in rep.items[level]]
    print("\n".join(lines))
    if a.md:
        md = [f"# Proposal consistency check ({date.today().isoformat()})", "",
              f"{e} error(s), {w} warning(s), {i} info.", ""]
        for level, title in (("ERROR", "Errors"), ("WARN", "Warnings"), ("INFO", "Info")):
            md += [f"## {title}", ""] + ([f"- {m}" for m in rep.items[level]] or ["none"]) + [""]
        a.md.parent.mkdir(parents=True, exist_ok=True)
        a.md.write_text("\n".join(md))
    return 1 if e or (a.strict and w) else 0


if __name__ == "__main__":
    sys.exit(main())
