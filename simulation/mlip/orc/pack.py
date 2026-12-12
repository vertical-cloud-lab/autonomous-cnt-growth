#!/usr/bin/env python3
"""Bundles, MANIFEST.csv and the data table for run 11's ORC campaigns (CLAUDE.md, "ORC provenance and data
retention"; README.md, "Data kept"). Standard library only, plus the zstd command (or the zstandard module) and,
on the runner, age.

On ORC, from orc_mlip.sh pack CAMPAIGN:

    pack.py pack CAMPAIGN_DIR --out FETCH_DIR [--max-bytes 4.5e9] [--all]

Every finished run directory (PROVENANCE.json says finished, pass, fail or failed, and no segment is still open)
and the campaign's own files (Slurm logs, jobs.csv) that are not in a bundle yet go into per-job bundles,
FETCH_DIR/<campaign>_<job>_<NN>.tar.zst, of at most --max-bytes before compression. Text files are scrubbed of
the username, home paths, the numeric user id and full hostnames, and every file is scanned again after
scrubbing; a file that still holds one is left out and the manifest says so. Symlinks (the model files) are not
packed: their targets are inputs, hashed in PROVENANCE.json and models.json. --all also packs unfinished runs
(a snapshot, marked as such). Writes FETCH_DIR/bundles.csv and CAMPAIGN_DIR/MANIFEST.csv: every file, its size
and sha256 on ORC, the sha256 of the copy that left ORC (different only when scrubbed), and where copies live.

On the runner, from orc_mlip.sh fetch CAMPAIGN (over the session's open `ssh orc` connection):

    pack.py fetch CAMPAIGN [--remote WORK_REL] [--results DIR] [--outbox DIR] [--repo-budget 45e6]

Copies bundles.csv and MANIFEST.csv, then bundle by bundle while the runner's disk has room (df before each):
scp, sha256 check, every member checked against the bundle's own list, the small files into the repo
(results/CAMPAIGN/files/, at most --repo-budget bytes per campaign), and the copies (CLAUDE.md, "Encryption
rules for ORC bundles"):
- **Actions artifact:** age-encrypted to two keys, the lab's ORC-data key (repo variable ORC_DATA_AGE_RECIPIENT,
  which orc-data.yml decrypts with) and the transcript key, into an artifact slot (OUTBOX/slot-NN/, uploaded by
  the workflow's "Upload ORC data slot NN" steps). Each slot also gets MANIFEST.csv.age, this campaign's
  MANIFEST.csv (a byte copy of results/CAMPAIGN/MANIFEST.csv, with a row per bundle: its plain sha256), which
  orc-data.yml checks every decrypted bundle against.
- **Box and OneDrive,** when BOX_ORC_UPLOAD_LINK or ONEDRIVE_ORC_UPLOAD_LINK is set: the plain bundle (both
  folders are private and upload-only), through request_upload.py, Box first. A service that fails once is not
  tried again in the same fetch.
Every member is scanned on the runner for home paths, /run/user ids and BYU hostnames first; a bundle that fails
any check is not uploaded, and nothing from it goes into the repo. A bundle that does not fit is left on ORC for a
later fetch. A bundle fetched before that lacks a copy (no Box copy, say, or an artifact copy made for the
transcript key alone, before 2026-12-12) is copied from ORC again for that copy only: its sha256 and the scan are
checked again, and nothing new goes into the repo. The plain copy on the runner is deleted after each bundle.
Writes results/CAMPAIGN/MANIFEST.csv, bundles.csv, artifacts.csv (each artifact slot filled: run, name and the
sha256 of the MANIFEST.csv inside), DATA.md (the data table) and MANIFEST.json.

    pack.py table RESULTS_CAMPAIGN_DIR      DATA.md again, from bundles.csv and MANIFEST.csv
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from provenance import NAME, NUMERIC_DATA, PROV_DIR, Scrubber, is_binary, sha256  # noqa: E402

TERMINAL = {"finished", "ok", "pass", "fail", "failed"}
FATAL = {"home path", "/home path", "/run/user", "username", "full hostname", "private (test)"}
MANIFEST_COLS = ["path", "job", "state", "bytes", "sha256", "scrubbed", "kept_bytes", "kept_sha256", "bundle",
                 "orc", "repo", "artifact", "box", "onedrive", "note"]
BUNDLE_COLS = ["bundle", "job", "files", "bytes_in", "bytes", "sha256", "created_utc", "orc", "fetched_utc",
               "age_file", "age_bytes", "age_sha256", "artifact", "box", "onedrive", "repo_files", "age_recipients",
               "artifact_earlier"]
# one row per Actions artifact slot a fetch filled: what orc-data.yml needs to archive it (the run, the artifact's
# name, and the sha256 of the MANIFEST.csv inside it, which is REVIEW.json's manifest_sha256)
ARTIFACT_COLS = ["run", "artifact", "bundles", "bytes", "keys", "manifest_sha256", "written_utc"]
LINKS = {"box": "BOX_ORC_UPLOAD_LINK", "onedrive": "ONEDRIVE_ORC_UPLOAD_LINK"}   # request_upload.py
# what the runner looks for in every member before anything is uploaded (ORC's own username, home and host are
# checked on ORC by pack; these catch any home path, user id path or BYU hostname that got through)
GENERIC_PRIVATE = [("/home path", re.compile(rb"/home/[^/\s\"'<>]+/")), ("/run/user", re.compile(rb"/run/user/\d+")),
                   ("full hostname", re.compile(rb"\b[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.byu\.edu\b"))]
# Every Actions artifact copy is encrypted to both (public keys; CLAUDE.md, "Encryption rules for ORC bundles").
# The environment can name newer ones: ORC_DATA_AGE_RECIPIENT and CLAUDE_TRANSCRIPT_AGE_RECIPIENT (repo variables).
ORC_DATA_RECIPIENT = "age1uunvyuy2s9en30qpe4hvxcnuvan24uq7qz5dtujgtccvfsxtagyslxq73p"   # orc-data.yml decrypts
TRANSCRIPT_RECIPIENT = "age1kf0wgmqu2h03tmr3v5q48ql4dwafyhf7m7fdamhlns7kdlqv03kq2e69pf"   # Sterling's archive
KEY_NAMES = {ORC_DATA_RECIPIENT: "ORC-data key", TRANSCRIPT_RECIPIENT: "transcript key"}
HEX64 = re.compile(r"\b([0-9a-f]{16})[0-9a-f]{48}\b")
# small files that go into the repo, most useful first; trajectories, restarts, frames and data files never do
REPO_TIERS = [
    re.compile(r"(^|/)(PROVENANCE\.json|BUNDLE\.json|summary\.json|check_[^/]+\.(json|md)|jobs\.csv)$"),
    re.compile(r"(^|/)(\.prov/segment-[^/]+\.json|env_lock-[0-9a-f]+\.txt|slurm_script-[^/]+\.sh)$"),
    re.compile(r"(^|/)(logs/[^/]+\.out|analyze\.out|make_data\.out|in\.csupply\.lmp)$"),
    re.compile(r"(^|/)md_src/out/[^/]+\.json$"),
    re.compile(r"(^|/)log\.lammps\.[0-9T]+$"),
    re.compile(r"(^|/)lmp\.out$"),
]
REPO_NEVER = re.compile(r"(\.lammpstrj|\.extxyz|\.xyz|\.data|\.npy|\.npz|(^|/)restart\.\d+|\.pb|\.pt|\.model)$")
REPO_MAX_FILE = 5_000_000


def utc() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


def write_csv(path: Path, rows: list[dict], cols: list[str]) -> None:
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in cols})
    os.replace(tmp, path)


def human(n: float) -> str:
    for unit in ("B", "kB", "MB", "GB", "TB"):
        if abs(n) < 1000 or unit == "TB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1000
    return str(n)


# ------------------------------------------------------------------------------------------------------ on ORC
def walk_files(cdir: Path) -> tuple[list[Path], list[Path]]:
    """Regular files and .prov directories under CDIR, never through a symlink (smoke/latest, model links)."""
    files, provs = [], []
    for root, dirs, names in os.walk(cdir, followlinks=False):
        r = Path(root)
        dirs[:] = sorted(d for d in dirs if not (r / d).is_symlink())
        if r.name == PROV_DIR:
            provs.append(r)
        files += [r / n for n in sorted(names) if (r / n).is_file() and not (r / n).is_symlink()]
    return files, provs


def run_dirs(provs: list[Path]) -> dict[Path, dict]:
    """Every run directory (one with .prov/) and its PROVENANCE.json (or {} if it has none yet)."""
    out = {}
    for prov in provs:
        if prov.is_dir():
            rec = {}
            f = prov.parent / NAME
            if f.exists():
                try:
                    rec = json.loads(f.read_text())
                except json.JSONDecodeError:
                    rec = {}
            open_seg = False
            for s in prov.glob("segment-*.json"):
                try:
                    open_seg |= "end_utc" not in json.loads(s.read_text())
                except json.JSONDecodeError:
                    open_seg = True
            rec["_open"] = open_seg
            out[prov.parent] = rec
    return out


def scan_hash(path: Path, sc: Scrubber, limit: int | None = None) -> tuple[str, list[str]]:
    """sha256 and the private-string kinds found, in one pass, over the first LIMIT bytes (a Slurm log of a
    running job grows while it is read; tar takes the same LIMIT bytes)."""
    numeric = path.name.endswith(NUMERIC_DATA) or re.match(r"restart\.\d+$", path.name) is not None
    pats = sc.patterns(numeric)
    h = hashlib.sha256()
    found: list[str] = []
    left = path.stat().st_size if limit is None else limit
    with open(path, "rb") as fh:
        tail = b""
        for chunk in iter(lambda: fh.read(min(1 << 22, left)) if left > 0 else b"", b""):
            left -= len(chunk)
            h.update(chunk)
            buf = tail + chunk
            for kind, pat in pats:
                if kind not in found and pat.search(buf):
                    found.append(kind)
            tail = buf[-256:]
    return h.hexdigest(), found


class Zstd:
    """A write stream that compresses into OUT: the zstd command if there is one, else the zstandard module."""

    def __init__(self, out: Path, level: int = 6, threads: int = 4) -> None:
        self.fh = open(out, "wb")
        exe = shutil.which("zstd")
        self.proc = None
        if exe:
            self.proc = subprocess.Popen([exe, "-q", f"-{level}", f"-T{threads}", "-c"], stdin=subprocess.PIPE,
                                         stdout=self.fh)
            self.stream = self.proc.stdin
        else:
            try:
                import zstandard  # type: ignore
            except ImportError:
                self.fh.close()
                raise SystemExit("no zstd command and no zstandard module: `module load zstd`, or activate a conda "
                                 "environment that has one (the miniforge base has zstandard)")
            self.stream = zstandard.ZstdCompressor(level=level, threads=threads).stream_writer(self.fh, closefd=False)

    def close(self) -> None:
        self.stream.close()
        if self.proc is not None and self.proc.wait() != 0:
            self.fh.close()
            raise RuntimeError("zstd failed")
        self.fh.close()


def unzstd(path: Path):
    """A read stream of the decompressed bytes of PATH (tar r| reads it)."""
    exe = shutil.which("zstd")
    if exe:
        p = subprocess.Popen([exe, "-q", "-d", "-c", str(path)], stdout=subprocess.PIPE)
        return p.stdout, p
    import zstandard  # type: ignore
    return zstandard.ZstdDecompressor().stream_reader(open(path, "rb")), None


def tarinfo(name: str, size: int, mtime: float) -> tarfile.TarInfo:
    ti = tarfile.TarInfo(name)
    ti.size, ti.mtime, ti.mode = size, int(mtime), 0o644
    ti.uid = ti.gid = 0
    ti.uname = ti.gname = ""   # no username in the tar headers
    return ti


def cmd_pack(a) -> int:
    cdir = Path(a.campaign_dir).resolve()
    campaign = cdir.name
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    work = Path(os.environ.get("MLIP_WORK", cdir.parent.parent)).resolve()
    sc = Scrubber()
    man_path = cdir / "MANIFEST.csv"
    manifest = read_csv(man_path)
    have = {(r["path"], r["sha256"]) for r in manifest if r.get("bundle") or r.get("note", "").startswith("left out")}
    bundles = read_csv(out / "bundles.csv")
    files, provs = walk_files(cdir)
    runs = run_dirs(provs)
    # the candidates, per job
    todo: dict[str, list[tuple[str, Path, dict]]] = {}
    skipped_runs = []
    caches = 0
    for p in files:
        if p.name.endswith((".scrub", ".tmp")) or p == man_path:
            continue
        if p.suffix == ".pyc" or "__pycache__" in p.parts:
            caches += 1   # Python's bytecode cache: rebuilt from the source, and it holds absolute paths
            continue
        rel = p.relative_to(cdir).as_posix()
        rd = next((q for q in p.parents if q in runs), None)
        if rd is not None:
            rec = runs[rd]
            st = rec.get("state") or "unknown"
            finished = st in TERMINAL and not rec["_open"]
            if not finished and not a.all:
                if rd not in skipped_runs:
                    skipped_runs.append(rd)
                continue
            job = rec.get("job") or rel.split("/")[0]
            meta = {"state": st if finished else f"snapshot ({st})"}
        else:
            job, meta = "campaign", {"state": ""}
        todo.setdefault(str(job), []).append((rel, p, meta))
    new_rows, made = [], []
    tmpdir = Path(tempfile.mkdtemp(prefix=".pack-", dir=out))
    try:
        for job in sorted(todo):
            entries = []
            for rel, p, meta in todo[job]:
                size = p.stat().st_size
                h, found = scan_hash(p, sc, size)
                if (rel, h) in have:
                    continue
                row = {"path": rel, "job": job, "state": meta["state"], "bytes": size, "sha256": h, "scrubbed": "no",
                       "kept_bytes": size, "kept_sha256": h, "orc": f"work:{p.relative_to(work).as_posix()}"
                       if str(p).startswith(str(work) + "/") else "", "note": ""}
                src = p
                fatal = [k for k in found if k in FATAL]
                if fatal:
                    if is_binary(p):
                        row.update(kept_bytes="", kept_sha256="", note=f"left out: binary with {', '.join(fatal)}")
                        new_rows.append(row)
                        continue
                    src = tmpdir / f"{len(entries):06d}"
                    with open(p, encoding="utf-8", errors="surrogateescape", newline="") as fi, \
                            open(src, "w", encoding="utf-8", errors="surrogateescape", newline="") as fo:
                        for line in fi:
                            fo.write(sc.text(line))
                    h2, left = scan_hash(src, sc)
                    left = [k for k in left if k in FATAL]
                    if left:
                        row.update(kept_bytes="", kept_sha256="", note=f"left out: {', '.join(left)} after scrubbing")
                        new_rows.append(row)
                        src.unlink()
                        continue
                    row.update(scrubbed="yes", kept_bytes=src.stat().st_size, kept_sha256=h2)
                if "uid" in found:
                    row["note"] = "a number equal to the uid, left as data"
                entries.append((row, src, p.stat().st_mtime))
            if not entries:
                continue
            # split into bundles of at most max_bytes before compression
            chunks, cur, cur_b = [], [], 0
            for e in entries:
                b = int(e[0]["kept_bytes"])
                if cur and cur_b + b > a.max_bytes:
                    chunks.append(cur)
                    cur, cur_b = [], 0
                cur.append(e)
                cur_b += b
            if cur:
                chunks.append(cur)
            for chunk in chunks:
                n = 1 + sum(1 for b in bundles + made if b["job"] == job)
                name = f"{campaign}_{job}_{n:02d}.tar.zst"
                path = out / name
                files = [{"path": r["path"], "bytes": int(r["kept_bytes"]), "sha256": r["kept_sha256"],
                          "scrubbed": r["scrubbed"]} for r, _, _ in chunk]
                info = {"bundle": name, "campaign": campaign, "job": job, "created_utc": utc(), "files": files,
                        "packed_by": "simulation/mlip/orc/pack.py", "commit": os.environ.get("MLIP_COMMIT", "")}
                info_b = json.dumps(info, indent=1).encode()
                z = Zstd(path, a.level, a.threads)
                with tarfile.open(fileobj=z.stream, mode="w|", format=tarfile.PAX_FORMAT) as tar:
                    tar.addfile(tarinfo(f"{campaign}/{job}.BUNDLE-{n:02d}.json", len(info_b), time.time()),
                                io.BytesIO(info_b))
                    for row, src, mtime in chunk:
                        with open(src, "rb") as fh:
                            tar.addfile(tarinfo(f"{campaign}/{row['path']}", int(row["kept_bytes"]), mtime), fh)
                z.close()
                for row, _, _ in chunk:
                    row["bundle"] = name
                    new_rows.append(row)
                made.append({"bundle": name, "job": job, "files": len(chunk),
                             "bytes_in": sum(int(r["kept_bytes"]) for r, _, _ in chunk),
                             "bytes": path.stat().st_size, "sha256": sha256(path), "created_utc": info["created_utc"],
                             "orc": f"work:{path.relative_to(work).as_posix()}"
                             if str(path).startswith(str(work) + "/") else ""})
                print(f"{name}: {len(chunk)} files, {human(made[-1]['bytes_in'])} -> {human(made[-1]['bytes'])}")
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)
    write_csv(man_path, manifest + new_rows, MANIFEST_COLS)
    write_csv(out / "bundles.csv", bundles + made, BUNDLE_COLS)
    shutil.copyfile(man_path, out / "MANIFEST.csv")
    left = [r for r in new_rows if r["note"].startswith("left out")]
    print(f"pack {campaign}: {len(made)} new bundle(s), {len(new_rows)} new file rows ({len(left)} left out), "
          f"{len(skipped_runs)} run(s) not finished yet (a later pack takes them), {caches} bytecode cache "
          f"file(s) skipped")
    for rd in skipped_runs:
        print(f"  not finished: {rd.relative_to(cdir).as_posix()} ({runs[rd].get('state') or 'running'})")
    for r in left:   # they stay on ORC only; the manifest and DATA.md list them
        print(f"  WARNING left out: {r['path']} ({r['note']})")
    return 0


# --------------------------------------------------------------------------------------------------- on the runner
def strip_banner(s: str) -> str:
    return re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", s)


def ssh(cmd: str) -> subprocess.CompletedProcess:
    return subprocess.run(["ssh", "orc", f'bash -lc "{cmd}"'], capture_output=True, text=True)


def scp(remote_rel: str, dest: Path) -> None:
    subprocess.run(["scp", "-q", f"orc:{remote_rel}", str(dest)], check=True)


def artifact_step_present(repo: Path) -> bool:
    """Whether this run's workflow uploads the artifact slots (workflow-artifacts.yml added to the claude-orc job)."""
    want = os.environ.get("ORC_ARTIFACTS", "auto")
    if want in ("0", "1"):
        return want == "1"
    for ref in (os.environ.get("GITHUB_WORKFLOW_SHA"), os.environ.get("GITHUB_SHA"), "origin/main"):
        if not ref:
            continue
        r = subprocess.run(["git", "-C", str(repo), "show", f"{ref}:.github/workflows/claude.yml"],
                           capture_output=True, text=True)
        if r.returncode == 0:
            return "orc-artifacts/slot-" in r.stdout
    return False


def free_bytes(path: Path) -> int:
    st = os.statvfs(path)
    return st.f_bavail * st.f_frsize


def repo_pick(path: str, size: int) -> int | None:
    """The tier of a file that may go into the repo, or None."""
    if size > REPO_MAX_FILE or REPO_NEVER.search(path):
        return None
    for i, pat in enumerate(REPO_TIERS):
        if pat.search(path):
            return i
    return None


def extract_checked(bundle: Path, dest: Path, budget_left: int, campaign: str,
                    place: bool = True) -> tuple[dict, list[str], int]:
    """Read the bundle once: check every member against its BUNDLE json and scan it for private strings, and
    (PLACE) put the small files (by tier, within the budget) under dest. Returns {path: repo path}, problems,
    bytes put in the repo."""
    stream, proc = unzstd(bundle)
    want, seen, problems = {}, {}, []
    staged = Path(tempfile.mkdtemp(prefix=".x-", dir=bundle.parent))
    try:
        with tarfile.open(fileobj=stream, mode="r|") as tar:
            for m in tar:
                if not m.isfile():
                    continue
                name = m.name.split("/", 1)[1] if "/" in m.name else m.name
                data_f = tar.extractfile(m)
                h = hashlib.sha256()
                tier = 0 if ".BUNDLE-" in name else repo_pick(name, m.size) if place else None
                out = staged / f"{len(seen):06d}" if tier is not None else None
                fo = open(out, "wb") if out else None
                tail = b""
                for chunk in iter(lambda: data_f.read(1 << 22), b""):
                    h.update(chunk)
                    buf = tail + chunk
                    for kind, pat in GENERIC_PRIVATE:
                        if pat.search(buf):
                            problems.append(f"{kind} in {name}")
                    tail = buf[-256:]
                    if fo:
                        fo.write(chunk)
                if fo:
                    fo.close()
                if ".BUNDLE-" in name:
                    want = {f["path"]: f["sha256"] for f in json.loads(out.read_bytes())["files"]}
                    seen[name] = (h.hexdigest(), out, 0, m.size)
                    continue
                seen[name] = (h.hexdigest(), out, tier, m.size)
    finally:
        if proc is not None:
            proc.wait()
    for p, s in want.items():
        if p not in seen:
            problems.append(f"missing from the bundle: {p}")
        elif seen[p][0] != s:
            problems.append(f"sha256 differs: {p}")
    placed, used = {}, 0
    if problems or not place:   # nothing from a bundle that fails a check goes into the repo
        shutil.rmtree(staged, ignore_errors=True)
        return placed, sorted(set(problems)), used
    order = sorted((v[2], k) for k, v in seen.items() if v[1] is not None)
    for tier, name in order:
        h, out, _, size = seen[name]
        if used + size > budget_left:
            continue
        target = dest / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(out), target)
        placed[name] = target
        used += size
    shutil.rmtree(staged, ignore_errors=True)
    return placed, problems, used


def age_recipients(a) -> list[str]:
    """The keys every artifact copy is encrypted to: the ORC-data key and the transcript key."""
    keys = a.recipient or [os.environ.get("ORC_DATA_AGE_RECIPIENT") or ORC_DATA_RECIPIENT,
                           os.environ.get("CLAUDE_TRANSCRIPT_AGE_RECIPIENT") or TRANSCRIPT_RECIPIENT]
    keys = [k.strip() for k in keys]
    if len(keys) < 2 or len(set(keys)) != len(keys) or not all(re.fullmatch(r"age1[0-9a-z]{20,}", k) for k in keys):
        raise SystemExit("the artifact copies need two different age recipients (ORC-data key and transcript key)")
    return keys


def key_names(keys: str) -> str:
    """'ORC-data key and transcript key' for a recorded recipient list; empty means a copy made before
    2026-12-12, which was encrypted to the transcript key alone."""
    ks = keys.split() if keys else [TRANSCRIPT_RECIPIENT]
    return " and ".join(KEY_NAMES.get(k, f"key {k[:9]}...{k[-4:]}") for k in ks)


def encrypt(src: Path, dst: Path, keys: list[str]) -> None:
    cmd = ["age"]
    for k in keys:
        cmd += ["-r", k]
    subprocess.run(cmd + ["-o", str(dst), str(src)], check=True)


def bundle_rows(bundles: list[dict]) -> list[dict]:
    """MANIFEST.csv rows for the bundles themselves: the file the archive workflow gets, with its plain sha256
    (orc-data.yml checks each decrypted bundle against this row), and where each copy of it lives."""
    rows = []
    for b in bundles:
        note = f"bundle of {b['files']} files, {b['bytes_in']} bytes unpacked"
        if b.get("age_sha256"):
            note += f"; artifact copy {b['age_file']} (to the {key_names(b.get('age_recipients', ''))}) " \
                    f"sha256 {b['age_sha256']}"
        if not b.get("fetched_utc"):
            note += "; not fetched yet"
        rows.append({"path": b["bundle"], "job": b["job"], "state": "bundle", "bytes": b["bytes"],
                     "sha256": b["sha256"], "scrubbed": "", "kept_bytes": b["bytes"], "kept_sha256": b["sha256"],
                     "bundle": "", "orc": b.get("orc", ""), "repo": "", "artifact": b.get("artifact", ""),
                     "box": b.get("box", ""), "onedrive": b.get("onedrive", ""), "note": note})
    return rows


def cmd_fetch(a) -> int:
    camp = a.campaign
    top = Path(subprocess.run(["git", "-C", str(Path(__file__).parent), "rev-parse", "--show-toplevel"],
                              capture_output=True, text=True).stdout.strip())
    res = Path(a.results or top / "simulation/mlip/orc/results" / camp).resolve()
    top = top.resolve()
    res.mkdir(parents=True, exist_ok=True)
    files_dir = res / "files"
    if subprocess.run(["ssh", "-O", "check", "orc"], capture_output=True).returncode != 0:
        print("fetch runs on the runner, where the ORC connection is open (ssh -O check orc failed)")
        return 2
    arts = artifact_step_present(top)
    links = {c: bool(os.environ.get(v)) for c, v in LINKS.items()}
    if arts and not shutil.which("age"):
        print("age is not on PATH, and the artifact copies need it; nothing fetched. `orc_mlip.sh fetch` installs "
              "the pinned age itself; or fetch without the artifact copies with ORC_ARTIFACTS=0")
        return 2
    keys = age_recipients(a) if arts else []
    if arts:
        print(f"artifact copies: encrypted to the {key_names(' '.join(keys))}")
    else:
        up = [n for c, n in (("box", "Box"), ("onedrive", "OneDrive")) if links[c]]
        print("note: this run's workflow has no artifact step (workflow-artifacts.yml), so there is no Actions "
              "artifact copy; " + (f"the bundles go to {' and '.join(up)} only (plain), and stay on ORC"
                                   if up else "fetching the small files only, and the bundles stay on ORC")
              + " (ORC_ARTIFACTS=1 forces the outbox)")
    remote = f"{a.remote}/fetch/{camp}"
    tmp = Path(a.tmp) / camp if a.tmp else Path(os.environ.get("RUNNER_TEMP", "/tmp")) / "orc-fetch" / camp
    tmp.mkdir(parents=True, exist_ok=True)
    for f in ("bundles.csv", "MANIFEST.csv"):
        scp(f"{remote}/{f}", tmp / f"orc-{f}")
    orc_bundles = read_csv(tmp / "orc-bundles.csv")
    orc_manifest = read_csv(tmp / "orc-MANIFEST.csv")
    old_bundles = {b["bundle"]: b for b in read_csv(res / "bundles.csv")}
    old_manifest = {(r["path"], r["kept_sha256"]): r for r in read_csv(res / "MANIFEST.csv")
                    if r.get("state") != "bundle"}
    used = sum(int(r["kept_bytes"] or 0) for r in old_manifest.values() if r.get("repo"))
    outbox = Path(a.outbox or Path(os.environ.get("RUNNER_TEMP", "/tmp")) / "orc-artifacts")
    slots = sorted(outbox.glob("slot-*")) if outbox.exists() else []
    slot_use = {s.name: sum(f.stat().st_size for f in s.iterdir()) for s in slots}
    run_id = os.environ.get("GITHUB_RUN_ID", "local")
    py = os.environ.get("UPLOAD_PYTHON", sys.executable)   # a Python with Playwright
    merged_b = []
    fetched = again = left = 0
    stopped: dict[str, str] = {}
    for b in orc_bundles:
        rec = {**b, **{k: v for k, v in old_bundles.get(b["bundle"], {}).items() if v and not b.get(k)}}
        first = not rec.get("fetched_utc")
        remake = arts and bool(rec.get("artifact")) and set(rec.get("age_recipients", "").split()) != set(keys)
        need_art = arts and (not rec.get("artifact") or remake)
        want = [c for c in LINKS if links[c] and not rec.get(c)]
        if not first and not need_art and not want:
            merged_b.append(rec)
            continue
        size = int(b["bytes"])
        need = (2 * size if need_art else size) + a.reserve
        if free_bytes(tmp) < need or fetched + again >= a.max_bundles:
            merged_b.append(rec)
            left += 1
            continue
        why = []
        if not first:   # what this second copy is for
            why = ([f"an artifact copy to the {key_names(' '.join(keys))}"] if need_art else []) \
                + [{"box": "Box", "onedrive": "OneDrive"}[c] for c in want]
        local = tmp / b["bundle"]
        print(f"{b['bundle']}: copying {human(size)}" + (f" again, for {' and '.join(why)}" if why else "") + " ...",
              flush=True)
        scp(f"{remote}/{b['bundle']}", local)
        if sha256(local) != b["sha256"]:
            print(f"{b['bundle']}: sha256 differs from ORC's; left for a later fetch")
            local.unlink()
            merged_b.append(rec)
            left += 1
            continue
        placed, problems, used_now = extract_checked(local, files_dir, a.repo_budget - used, camp, place=first)
        used += used_now
        for p in problems:
            print(f"{b['bundle']}: {p}")
        if problems:
            print(f"{b['bundle']}: not uploaded anywhere and nothing put in the repo; it stays on ORC")
            local.unlink()
            merged_b.append(rec)
            left += 1
            continue
        if first:
            rec.update(fetched_utc=utc(), repo_files=len(placed))
            for name, target in placed.items():
                where = target.relative_to(top) if top in target.parents else target.relative_to(res.parent)
                for r in orc_manifest:
                    if r["path"] == name and r["bundle"] == b["bundle"]:
                        r["repo"] = where.as_posix()
        if need_art:
            slot = next((s for s in sorted(slot_use) if slot_use[s] + size < a.slot_bytes), None)
            if slot is None:
                slot = f"slot-{len(slot_use) + 1:02d}"
                slot_use[slot] = 0
            if int(slot.split("-")[1]) > a.slots:
                print(f"{b['bundle']}: all {a.slots} artifact slots are full; the artifact copy waits for a later fetch")
            else:
                (outbox / slot).mkdir(parents=True, exist_ok=True)
                enc = outbox / slot / (b["bundle"] + ".age")
                encrypt(local, enc, keys)
                slot_use[slot] += enc.stat().st_size
                if remake:   # the earlier copy stays where it is (its artifact, until it expires); keep its record
                    rec["artifact_earlier"] = "; ".join(filter(None, [
                        rec.get("artifact_earlier"), f"{rec['artifact']}, {rec.get('age_file', '')} to the "
                        f"{key_names(rec.get('age_recipients', ''))}, age sha256 {rec.get('age_sha256', '')}"]))
                # age encrypts with a fresh file key each time, so each encrypted copy has its own sha256
                rec.update(age_file=enc.name, age_bytes=enc.stat().st_size, age_sha256=sha256(enc),
                           age_recipients=" ".join(keys), artifact=f"run {run_id}, orc-data-{slot.split('-')[1]}")
        for c in want:   # Box first (the raw-data archive), then OneDrive (the second copy); the plain bundle
            if not links[c]:
                continue   # stopped earlier in this fetch
            r = subprocess.run([py, "-I", str(Path(__file__).with_name("request_upload.py")), str(local),
                                "--service", c], capture_output=True, text=True)
            for line in (r.stdout.strip() or f"{c}: no answer (exit {r.returncode})").splitlines():
                print(line if line.startswith(" ") else f"{b['bundle']}: {line}")
            if r.returncode == 0:
                rec[c] = f"uploaded {utc()}, plain"
            else:   # don't spend the next bundle's time on a page that just failed; a later fetch tries again
                links[c] = False
                stopped[c] = f"exit {r.returncode} on {b['bundle']}"
        local.unlink()
        if first:
            fetched += 1
        else:
            again += 1
        merged_b.append(rec)
        done = [f"checked, {len(placed)} small files into the repo" if first else "checked again"]
        if need_art and rec.get("artifact", "").startswith(f"run {run_id},"):
            done.append(f"encrypted into {rec['artifact']}")
        done += [f"{c} copy" for c in want if rec.get(c)]
        print(f"{b['bundle']}: {', '.join(done)}", flush=True)
    by_bundle = {r["bundle"]: r for r in merged_b}
    rows = []
    for r in orc_manifest:
        old = old_manifest.get((r["path"], r["kept_sha256"]), {})
        r = {**r, **{k: v for k, v in old.items() if v and not r.get(k)}}
        bb = by_bundle.get(r.get("bundle", ""), {})
        if bb.get("artifact"):
            r["artifact"] = bb["artifact"]
        for c in LINKS:
            if bb.get(c):
                r[c] = "yes"
        rows.append(r)
    write_csv(res / "MANIFEST.csv", rows + bundle_rows(merged_b), MANIFEST_COLS)
    write_csv(res / "bundles.csv", merged_b, BUNDLE_COLS)
    # each artifact slot of this run carries the campaign's MANIFEST.csv (orc-data.yml checks the bundles against
    # it), as a byte copy of the one written above, renewed by every fetch in the run; artifacts.csv records its
    # sha256 per artifact (REVIEW.json's manifest_sha256), since a later run's fetch changes MANIFEST.csv again
    man_sha = sha256(res / "MANIFEST.csv")
    arows = [r for r in read_csv(res / "artifacts.csv") if r["run"] != run_id]
    for s in sorted(outbox.glob("slot-*")) if keys and outbox.exists() else []:
        encs = sorted(s.glob("*.tar.zst.age"))
        if encs:
            encrypt(res / "MANIFEST.csv", s / "MANIFEST.csv.age", keys)
            arows.append({"run": run_id, "artifact": f"orc-data-{s.name.split('-')[1]}", "bundles": len(encs),
                          "bytes": sum(f.stat().st_size for f in s.iterdir()), "keys": key_names(" ".join(keys)),
                          "manifest_sha256": man_sha, "written_utc": utc()})
            print(f"{s.name}: {len(encs)} bundle(s) and MANIFEST.csv.age (MANIFEST.csv sha256 {man_sha})")
    if arows:
        write_csv(res / "artifacts.csv", arows, ARTIFACT_COLS)
    (res / "DATA.md").write_text(table(res))
    # the repo's own record of the committed folder (provenance skill), which check_all.py re-hashes; pack.py
    # writes every file in it, so a change to pack.py is what makes it stale
    mpy = top / ".claude/skills/provenance/scripts/manifest.py"
    if mpy.exists() and top in res.parents:
        subprocess.run([sys.executable, str(mpy), "write", str(res.relative_to(top)), "--cmd",
                        f"bash simulation/mlip/orc/orc_mlip.sh fetch {camp}", "--sources",
                        "simulation/mlip/orc/pack.py"], cwd=top, capture_output=True)
    print(f"fetch {camp}: {fetched} bundle(s) brought back and checked, {again} copied again for missing copies, "
          f"{left} left on ORC for a later fetch; {human(used)} of the campaign's {human(a.repo_budget)} repo "
          f"budget used")
    for c, why in stopped.items():
        print(f"{c}: stopped after a failed upload ({why}); the bundles without a {c} copy wait for the next fetch")
    print((res / "DATA.md").read_text())
    return 0


def short(s: str) -> str:
    """Each sha256 in a cell cut to its first 16 hex digits (the full ones are in bundles.csv)."""
    return HEX64.sub(r"\1...", s)


def table(res: Path) -> str:
    bundles = read_csv(res / "bundles.csv")
    rows = [r for r in read_csv(res / "MANIFEST.csv") if r.get("state") != "bundle"]
    repo_files = [r for r in rows if r.get("repo")]
    out = [f"# Data kept: campaign {res.name}", "",
           "Written by `pack.py`; one line per bundle. ORC paths are under the work directory "
           "(`~/cnt_hpc/mlip` by default). Every file with its own sha256 is in `MANIFEST.csv`. Actions artifact "
           "copies are encrypted with age; the Box and OneDrive copies are plain, except where the cell names an "
           "`.age` file (OneDrive copies made before 2026-12-12).", "",
           "| bundle | what | files | size | sha256 | where |", "|---|---|---|---|---|---|"]
    for b in bundles:
        where = [f"ORC `{b['orc'].removeprefix('work:')}`" if b.get("orc") else "ORC"]
        if b.get("artifact"):
            where.append(f"Actions artifact ({b['artifact']}; `{b['age_file']}` to the "
                         f"{key_names(b.get('age_recipients', ''))}, age sha256 `{b['age_sha256'][:16]}...`)")
        if b.get("artifact_earlier"):
            where.append(f"earlier artifact copy ({short(b['artifact_earlier'])})")
        if b.get("box"):
            where.append(f"Box, VCL ORC data ({short(b['box'])})")
        if b.get("onedrive"):
            where.append(f"OneDrive ({short(b['onedrive'])})")
        if b.get("repo_files") not in (None, "", "0"):
            where.append(f"repo ({b['repo_files']} small files)")
        if not b.get("fetched_utc"):
            where.append("not fetched yet")
        out.append(f"| `{b['bundle']}` | {b['job']} | {b['files']} | {human(int(b['bytes']))} "
                   f"({human(int(b['bytes_in']))} unpacked) | `{b['sha256']}` | {'; '.join(where)} |")
    tot = sum(int(b["bytes"]) for b in bundles)
    out.append(f"| total | | {sum(int(b['files']) for b in bundles)} | {human(tot)} | | |")
    left = [r for r in rows if r.get("note", "").startswith("left out")]
    out += ["", f"Repo copies: {len(repo_files)} files, {human(sum(int(r['kept_bytes'] or 0) for r in repo_files))}, "
            f"under `simulation/mlip/orc/results/{res.name}/files/`."]
    if (res / "MANIFEST.csv").exists():
        out += ["", f"`MANIFEST.csv` sha256: `{sha256(res / 'MANIFEST.csv')}`."]
    arts = read_csv(res / "artifacts.csv")
    if arts:
        out += ["", "Actions artifacts (kept 90 days) with this campaign's bundles and `MANIFEST.csv.age`, a copy of "
                "`MANIFEST.csv` as the run's last fetch left it: the archive workflow (`orc-data.yml`) decrypts them "
                "and checks every bundle against its row, and REVIEW.json's `manifest_sha256` is the sha256 below.",
                "", "| run | artifact | bundles | size | encrypted to | MANIFEST.csv inside, sha256 |",
                "|---|---|---|---|---|---|"]
        out += [f"| {r['run']} | `{r['artifact']}` | {r['bundles']} | {human(int(r['bytes']))} | {r['keys']} | "
                f"`{r['manifest_sha256']}` |" for r in arts]
    if left:
        out += ["", "Left out of the bundles (they stay on ORC only):", ""]
        out += [f"- `{r['path']}`: {r['note']}" for r in left]
    return "\n".join(out) + "\n"


def cmd_table(a) -> int:
    print(table(Path(a.results)))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pack")
    p.add_argument("campaign_dir")
    p.add_argument("--out", required=True)
    p.add_argument("--max-bytes", type=float, default=float(os.environ.get("PACK_MAX_BYTES", 4.5e9)))
    p.add_argument("--all", action="store_true", help="also unfinished runs, as a snapshot")
    p.add_argument("--level", type=int, default=6)
    p.add_argument("--threads", type=int, default=4)
    f = sub.add_parser("fetch")
    f.add_argument("campaign")
    f.add_argument("--remote", default=os.environ.get("ORC_WORK_REL", "cnt_hpc/mlip"),
                   help="the work directory on ORC, relative to the home directory")
    f.add_argument("--results", default=os.environ.get("MLIP_RESULTS"))
    f.add_argument("--outbox", default=os.environ.get("ORC_OUTBOX"))
    f.add_argument("--tmp", default=os.environ.get("ORC_FETCH_TMP"))
    f.add_argument("--repo-budget", type=float, default=45e6)
    f.add_argument("--reserve", type=float, default=4e9, help="bytes left free on the runner")
    f.add_argument("--slots", type=int, default=12, help="artifact slots in workflow-artifacts.yml")
    f.add_argument("--slot-bytes", type=float, default=4.9e9)
    f.add_argument("--max-bundles", type=int, default=1000)
    f.add_argument("--recipient", action="append",
                   help="an age recipient for the artifact copies, given once per key (tests); default the ORC-data "
                        "key and the transcript key")
    t = sub.add_parser("table")
    t.add_argument("results")
    a = ap.parse_args(argv)
    if a.cmd == "fetch":
        a.repo_budget, a.reserve, a.slot_bytes = int(a.repo_budget), int(a.reserve), int(a.slot_bytes)
    return {"pack": cmd_pack, "fetch": cmd_fetch, "table": cmd_table}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
