#!/usr/bin/env python3
"""Write the twin's campaign data record from this session's bundle copies and the fetched MANIFEST.csv files:

    twin/out/bench/orc/BUNDLES.csv   one line a bundle: plan, job, sizes, sha256 (plain .tar.zst and the fetched
                                     .tar.gz it was repacked from), the encrypted artifact copy, Box, OneDrive
    twin/out/bench/orc/MANIFEST.csv  every file of every bundle, with its sha256 (plain) and every place a copy lives

usage: python twin/orc/records.py COPIES_CSV REPO_ROOT ARTIFACT_NAME RUN_ID

COPIES_CSV has one line a bundle, as the session that made the copies wrote it: name (cnt-twin-<plan>_<job>_NN.tar.zst),
bytes, sha256 of the .tar.zst, sha256 of the fetched .tar.gz it was repacked from, sha256 of the .age artifact copy,
"box ok", "onedrive ok", and optionally the run id and artifact name that hold that bundle's encrypted copy (when
bundles from more than one session's runs are listed; otherwise RUN_ID and ARTIFACT_NAME). The ORC session of
2026-12-14 repacked each fetched bundle as .tar.zst (the upload tool's names), encrypted it with age to both keys
into its artifact slot, and uploaded it plain with run 11's request_upload.py (simulation/mlip/orc on
claude/simulation-wave, at 4dd9957 or later).
"""
import csv
import sys
from pathlib import Path

copies_csv, root, artifact, run = sys.argv[1], Path(sys.argv[2]), sys.argv[3], sys.argv[4]
orc = root / "twin/out/bench/orc"
bundles, where_art = [], {}
for row in csv.reader(open(copies_csv)):
    if not row or row[0] == "bundle":
        continue
    name, size, sha, src_sha, age_sha, box, od = row[:7]
    b_run, b_art = (row[7], row[8]) if len(row) >= 9 and row[7] else (run, artifact)
    where_art[name] = (b_run, b_art)
    stem = name[len("cnt-twin-"):-len("_01.tar.zst")]
    plan, job = stem.rsplit("_", 1)
    # the fetch folder whose bundle.sha256 is the source tarball's
    fetch = None
    for d in sorted((orc / plan).glob("*/")):
        f = d / "bundle.sha256"
        if f.exists() and src_sha in f.read_text():
            fetch = d
    bundles.append(dict(bundle=name, plan=plan, job=job, bytes=size, sha256=sha, fetched_targz_sha256=src_sha,
                        repo_files=str(fetch.relative_to(root)) if fetch else "",
                        age_file=name + ".age", age_sha256=age_sha,
                        artifact=f"run {b_run}, {b_art} (encrypted to the ORC-data key and the archive key)",
                        box="yes" if box.endswith("ok") else "no", onedrive="yes" if od.endswith("ok") else "no"))
cols = list(bundles[0])
with open(orc / "BUNDLES.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, cols)
    w.writeheader()
    w.writerows(bundles)
rows = []
for b in bundles:   # the bundle itself first, so a check of the artifact's bundles finds its sha256
    b_run, b_art = where_art[b["bundle"]]
    rows.append(dict(path=b["bundle"], bundle=b["bundle"], plan=b["plan"], job=b["job"], bytes=b["bytes"],
                     sha256=b["sha256"], copies=f"artifact {b_art} (run {b_run}, encrypted as {b['age_file']}); "
                     + ("Box (VCL ORC data); " if b["box"] == "yes" else "")
                     + ("OneDrive (lab folder); " if b["onedrive"] == "yes" else "") + "repo: not kept whole (its files are)"))
for b in bundles:
    if not b["repo_files"]:
        continue
    for r in csv.DictReader(open(root / b["repo_files"] / "MANIFEST.csv")):
        b_run, b_art = where_art[b["bundle"]]
        where = [f"bundle {b['bundle']}", f"artifact {b_art} (run {b_run}, encrypted)"]
        where += ["Box (VCL ORC data)"] if b["box"] == "yes" else []
        where += ["OneDrive (lab folder)"] if b["onedrive"] == "yes" else []
        where += [f"repo twin/out/bench (folded rows), {b['repo_files']}"]
        rows.append(dict(path=r.get("file") or r["path"], bundle=b["bundle"], plan=b["plan"], job=b["job"], bytes=r["bytes"],
                         sha256=r["sha256"], copies="; ".join(where)))
with open(orc / "MANIFEST.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, ["path", "bundle", "plan", "job", "bytes", "sha256", "copies"])
    w.writeheader()
    w.writerows(rows)
print(f"{len(bundles)} bundles, {len(rows)} files")
