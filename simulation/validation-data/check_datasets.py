#!/usr/bin/env python3
"""Check every validation dataset in this folder against SCHEMA.md, and write the index table.

    python simulation/validation-data/check_datasets.py            # check, exit 1 on any error
    python simulation/validation-data/check_datasets.py --index    # also rewrite INDEX.csv

Checks per CSV (recursively, skipping out/ and private/):
  - the header block has every required key, and `dataset` equals the file name;
  - every column is listed in `units`, and every unit entry names a real column;
  - compiled tables (`per row`) carry source_key, doi, location, access, extraction on every row,
    and every source_key appears in a references.md (top level or a topic folder);
  - `access` and `extraction` use the allowed words;
  - DOIs look like DOIs; numeric columns parse; no row is entirely empty.
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REQUIRED = ["dataset", "title", "serves", "source", "doi", "location", "access", "extraction",
            "uncertainty", "verified", "units"]
ACCESS = ("oa", "byu-network", "vendor-page", "abstract-only", "per row", "repo")
EXTRACTION = ("table-transcribed", "text-transcribed", "vector-extracted", "digitized-raster",
              "computed", "per row")
PER_ROW_COLS = ["source_key", "doi", "location", "access", "extraction"]
DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$")


def parse(path: Path) -> tuple[dict[str, str], list[str], list[list[str]]]:
    meta: dict[str, str] = {}
    body: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            m = re.match(r"#\s*([A-Za-z_]+)\s*:\s*(.*)$", line)
            if m and not body:
                key, val = m.group(1).lower(), m.group(2).strip()
                meta[key] = (meta[key] + " " + val) if key in meta else val
            continue
        if line.strip():
            body.append(line)
    rows = list(csv.reader(io.StringIO("\n".join(body))))
    return meta, (rows[0] if rows else []), rows[1:]


def first_word(value: str) -> str:
    return value.strip().split(" ")[0].split("(")[0].rstrip(",;").lower() if value.strip() else ""


def check(path: Path, refs: str) -> tuple[list[str], dict]:
    errs: list[str] = []
    meta, cols, rows = parse(path)
    rel = path.relative_to(HERE)
    for k in REQUIRED:
        if not meta.get(k):
            errs.append(f"{rel}: header key '{k}' missing or empty")
    if meta.get("dataset") and meta["dataset"] != path.stem:
        errs.append(f"{rel}: dataset '{meta['dataset']}' differs from the file name '{path.stem}'")
    units = {}
    for part in meta.get("units", "").split(";"):
        if "=" in part:
            k, v = part.split("=", 1)
            units[k.strip()] = v.strip()
    for c in cols:
        if c not in units:
            errs.append(f"{rel}: column '{c}' has no entry in units")
    for k in units:
        if k not in cols:
            errs.append(f"{rel}: units names '{k}', which is not a column")
    per_row = meta.get("source", "").lower().startswith("multiple")
    acc = meta.get("access", "")
    if acc and not any(acc.lower().startswith(a) for a in ACCESS):
        errs.append(f"{rel}: access '{acc[:40]}' should start with one of {ACCESS}")
    ext = meta.get("extraction", "")
    if ext and not any(ext.lower().startswith(e) for e in EXTRACTION):
        errs.append(f"{rel}: extraction '{ext[:40]}' should start with one of {EXTRACTION}")
    doi = meta.get("doi", "")
    if doi and not per_row and not (DOI_RE.match(doi.split()[0]) or doi.startswith("http")):
        errs.append(f"{rel}: doi '{doi}' is neither a DOI nor a URL")
    if per_row:
        for c in PER_ROW_COLS:
            if c not in cols:
                errs.append(f"{rel}: compiled table lacks the per-row column '{c}'")
    idx = {c: i for i, c in enumerate(cols)}
    numeric_cols = [c for c in cols if units.get(c, "-") not in ("-", "text")]
    for n, r in enumerate(rows, start=2):
        if len(r) != len(cols):
            errs.append(f"{rel}: row {n} has {len(r)} cells, header has {len(cols)}")
            continue
        if not any(x.strip() for x in r):
            errs.append(f"{rel}: row {n} is empty")
        for c in numeric_cols:
            v = r[idx[c]].strip()
            if v:
                try:
                    float(v)
                except ValueError:
                    errs.append(f"{rel}: row {n} column '{c}' = '{v}' is not a number (unit {units[c]})")
        if per_row and all(c in idx for c in PER_ROW_COLS):
            for c in PER_ROW_COLS:
                if not r[idx[c]].strip():
                    errs.append(f"{rel}: row {n} has an empty '{c}'")
            key = r[idx["source_key"]].strip()
            if key and f"**{key}**" not in refs:
                errs.append(f"{rel}: row {n} source_key '{key}' is not in references.md")
            d = r[idx["doi"]].strip()
            if d and not (DOI_RE.match(d) or d.startswith("http")):
                errs.append(f"{rel}: row {n} doi '{d}' is neither a DOI nor a URL")
            a = r[idx["access"]].strip().lower()
            if a and not any(a.startswith(x) for x in ACCESS):
                errs.append(f"{rel}: row {n} access '{a}' not allowed")
            e = r[idx["extraction"]].strip().lower()
            if e and not any(e.startswith(x) for x in EXTRACTION):
                errs.append(f"{rel}: row {n} extraction '{e}' not allowed")
    info = {"file": str(rel), "dataset": meta.get("dataset", ""), "title": meta.get("title", ""),
            "serves": meta.get("serves", ""), "rows": len(rows),
            "access": first_word(acc), "extraction": first_word(ext)}
    if per_row and "access" in idx:
        info["access"] = "+".join(sorted({first_word(r[idx["access"]]) for r in rows if len(r) == len(cols)}))
        info["extraction"] = "+".join(sorted({first_word(r[idx["extraction"]]) for r in rows if len(r) == len(cols)}))
    return errs, info


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--index", action="store_true", help="rewrite INDEX.csv from the headers")
    a = ap.parse_args()
    refs = "\n".join(r.read_text(encoding="utf-8") for r in sorted(HERE.rglob("references.md")))
    files = sorted(p for p in HERE.rglob("*.csv")
                   if not {"out", "private", "work"} & set(p.relative_to(HERE).parts) and p.name != "INDEX.csv")
    all_errs: list[str] = []
    infos = []
    for p in files:
        e, info = check(p, refs)
        all_errs += e
        if not e:  # the index lists only passing datasets (failing ones are held back from a push)
            infos.append(info)
    for e in all_errs:
        print("FAIL", e)
    if a.index:
        with open(HERE / "INDEX.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(infos[0].keys()) if infos else ["file"])
            w.writeheader()
            w.writerows(infos)
        write_readme_table(infos)
    print(f"{len(files)} datasets, {len(infos)} passing ({sum(i['rows'] for i in infos)} rows), "
          f"{len(all_errs)} errors")
    return 1 if all_errs else 0


def write_readme_table(infos: list[dict]) -> None:
    """Replace the table between the index markers in README.md with one row per dataset."""
    readme = HERE / "README.md"
    if not readme.exists():
        return
    text = readme.read_text(encoding="utf-8")
    start, end = "<!-- index:start -->", "<!-- index:end -->"
    if start not in text or end not in text:
        return
    lines = ["| Dataset | What | Serves | Rows | Extraction | Access |", "|---|---|---|---|---|---|"]
    for i in infos:
        title = i["title"].replace("|", "/")
        lines.append(f"| [`{i['file']}`]({i['file']}) | {title} | {i['serves']} | {i['rows']} | "
                     f"{i['extraction']} | {i['access']} |")
    head, rest = text.split(start, 1)
    _, tail = rest.split(end, 1)
    text = head + start + "\n" + "\n".join(lines) + "\n" + end + tail
    bstart, bend = "<!-- byrun:start -->", "<!-- byrun:end -->"
    if bstart in text and bend in text:
        by_run: dict[int, list[str]] = {}
        for i in infos:
            for n in sorted({int(m) for m in re.findall(r"Run (\d+)", i["serves"])}):
                by_run.setdefault(n, []).append(f"[`{Path(i['file']).name}`]({i['file']})")
        blines = ["| Run | Datasets that name it in `serves` |", "|---|---|"]
        blines += [f"| {n} | {', '.join(v)} |" for n, v in sorted(by_run.items())]
        h2, r2 = text.split(bstart, 1)
        _, t2 = r2.split(bend, 1)
        text = h2 + bstart + "\n" + "\n".join(blines) + "\n" + bend + t2
    readme.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
