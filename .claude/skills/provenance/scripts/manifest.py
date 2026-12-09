#!/usr/bin/env python3
"""Record and check where a folder of generated files came from.

`write` hashes every file in a folder of outputs (STEP, STL, renders, BOM summaries, plots) and
saves MANIFEST.json beside them: the git commit and whether the tree was dirty, the command that
made them, the Python and package versions, and each file's size and SHA-256. `check` re-hashes the
folder and reports files that changed, went missing or appeared, and, with --sources, whether the
source files changed since the recorded commit (so the outputs are stale and must be regenerated).

    python .claude/skills/provenance/scripts/manifest.py write design/growth/out \\
        --cmd "python design/growth/cad/model.py --out design/growth/out --render" \\
        --packages cadquery,cadquery-ocp,pyvista
    python .claude/skills/provenance/scripts/manifest.py check design/growth/out \\
        --sources design/growth/cad

Standard library only. Exits 1 when `check` finds a difference.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import subprocess
import sys
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path

NAME = "MANIFEST.json"


def git(*args: str) -> str:
    try:
        return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return ""


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def files(folder: Path) -> dict[str, Path]:
    return {p.relative_to(folder).as_posix(): p for p in sorted(folder.rglob("*"))
            if p.is_file() and p.name != NAME}


def write(a) -> int:
    packages = {}
    for name in filter(None, (s.strip() for s in a.packages.split(","))):
        try:
            packages[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            packages[name] = "not installed"
    manifest = {
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "git_commit": git("rev-parse", "HEAD"),
        # Dirty means uncommitted changes in the sources; the outputs themselves are new at this point.
        "git_dirty": bool(git("status", "--porcelain", "--", *(a.sources or [".", f":(exclude){a.folder}"]))),
        "sources": a.sources,
        "command": a.cmd,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "packages": packages,
        "files": [{"path": k, "bytes": p.stat().st_size, "sha256": sha256(p)}
                  for k, p in files(a.folder).items()],
    }
    (a.folder / NAME).write_text(json.dumps(manifest, indent=2) + "\n")
    dirty = " (sources had uncommitted changes: commit them, then write the manifest again)" if manifest["git_dirty"] else ""
    print(f"wrote {a.folder / NAME}: {len(manifest['files'])} files at {manifest['git_commit'][:7]}{dirty}")
    return 0


def check(a) -> int:
    path = a.folder / NAME
    if not path.exists():
        print(f"FAIL {path} missing: run `write` after generating the files")
        return 1
    m = json.loads(path.read_text())
    recorded = {f["path"]: f["sha256"] for f in m["files"]}
    found = files(a.folder)
    problems = []
    for k, digest in recorded.items():
        if k not in found:
            problems.append(f"missing {k}")
        elif sha256(found[k]) != digest:
            problems.append(f"changed {k}")
    problems += [f"not in manifest {k}" for k in found if k not in recorded]
    if m.get("git_dirty"):
        problems.append("generated from uncommitted sources, so what made it is not in git")
    commit = m.get("git_commit", "")
    for src in a.sources or m.get("sources") or []:
        if commit and git("diff", "--name-only", commit, "--", src):
            problems.append(f"stale: {src} changed since {commit[:7]}; regenerate with: {m.get('command')}")
    for p in problems:
        print(f"FAIL {p}")
    if not problems:
        print(f"ok {a.folder}: {len(recorded)} files match {commit[:7]}")
    return 1 if problems else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="action", required=True)
    w = sub.add_parser("write")
    w.add_argument("folder", type=Path)
    w.add_argument("--cmd", required=True, help="the exact command that regenerates the folder")
    w.add_argument("--packages", default="", help="comma-separated distributions to record")
    w.add_argument("--sources", nargs="*", default=[], help="source paths (default: the repo except the folder)")
    c = sub.add_parser("check")
    c.add_argument("folder", type=Path)
    c.add_argument("--sources", nargs="*", default=[], help="source paths whose changes make the outputs stale")
    a = ap.parse_args()
    return write(a) if a.action == "write" else check(a)


if __name__ == "__main__":
    sys.exit(main())
