#!/usr/bin/env python3
"""pack.py's runner-side scan: a bundle whose member holds a home path is flagged, and nothing from it is placed
in the repo. Used by run_fake_campaign.sh (section 4d).   python3 tests/check_runner_scan.py WORK_DIR"""
import hashlib
import io
import sys
import tarfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import pack  # noqa: E402

d = Path(sys.argv[1]) / "scan4d"
d.mkdir(parents=True, exist_ok=True)
data = b"loaded from /home/someone/.conda/envs/x\n"
info = ('{"files": [{"path": "j1/r/lmp.out", "sha256": "%s"}]}' % hashlib.sha256(data).hexdigest()).encode()
z = pack.Zstd(d / "t.tar.zst")
with tarfile.open(fileobj=z.stream, mode="w|") as tar:
    tar.addfile(pack.tarinfo("c/j.BUNDLE-01.json", len(info), 0), io.BytesIO(info))
    tar.addfile(pack.tarinfo("c/j1/r/lmp.out", len(data), 0), io.BytesIO(data))
z.close()
placed, problems, used = pack.extract_checked(d / "t.tar.zst", d / "files", 10**6, "c")
print("problems:", problems, "placed:", len(placed))
sys.exit(0 if problems and not placed else 1)
