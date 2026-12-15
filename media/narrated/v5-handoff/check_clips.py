#!/usr/bin/env python3
"""Run the v4 cut's own checks on each v5 replacement clip, as Sterling asked on issue 84 ("run the v4
check_flicker.py and check_frames.py on every new clip").

    /tmp/cadvenv/bin/python media/narrated/v5-handoff/check_clips.py CLIP.mp4 [CLIP.mp4 ...]

The two checks are media/narrated/2026-12-13-v4/check_flicker.py and check_frames.py, unchanged. check_frames.py
checks a whole cut against its timeline and wants an audio stream, so each clip is first copied with a silent
track of its own length, and checked against a one-row timeline whose shot is a clip (`s1_cad`: judged frame by
frame, no planned holds). Results go to out/checks/<clip>/ (frames.json, flicker.json, beats_1.jpg, the sheet for
the eye) and a summary to checks.json here.

A clip listed in clips.json (by its file name) is also checked span by span: check_flicker.py --from/--to on each
of its `segments`, the spans the v5 cut uses (segments.json next to flicker.json). The robot clips' whole-clip runs
include ping A's fast pans between station shots, which the v4 cut did not use either. Exit 1 if any clip fails
check_frames.py, or check_flicker.py on its segments (on the whole clip if it has none listed).
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
V4 = HERE.parent / "2026-12-13-v4"
OUT = HERE / "out" / "checks"


def probe(path: Path) -> tuple[float, int, float]:
    s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
                                   "-show_entries", "stream=avg_frame_rate,nb_read_frames,duration", "-of", "json",
                                   str(path)], capture_output=True, text=True, check=True).stdout)["streams"][0]
    a, b = s["avg_frame_rate"].split("/")
    return float(a) / float(b), int(s["nb_read_frames"]), float(s["duration"])


def check(clip: Path) -> dict:
    fps, n, dur = probe(clip)
    d = OUT / clip.stem
    d.mkdir(parents=True, exist_ok=True)
    muxed = d / "with_silence.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(clip), "-f", "lavfi", "-t", f"{n / fps:.4f}", "-i",
                    "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
                    str(muxed)], check=True)     # no -shortest: AAC's priming cut S2's picture 3 frames short
    tl = d / "timeline.json"
    tl.write_text(json.dumps([dict(key="s1_cad", name=clip.stem, f0=0, f1=n)]))
    fr = subprocess.run([sys.executable, str(V4 / "check_frames.py"), str(muxed), "--timeline", str(tl), "--out",
                         str(d), "--fps", f"{fps:g}"], capture_output=True, text=True, cwd=V4)
    fl = subprocess.run([sys.executable, str(V4 / "check_flicker.py"), str(clip), "--out", str(d / "flicker.json")],
                        capture_output=True, text=True, cwd=V4)
    segs = []
    plan = json.loads((HERE / "clips.json").read_text()) if (HERE / "clips.json").exists() else {}
    for key, c in plan.items():
        if isinstance(c, dict) and c.get("file") == clip.name:
            for t0, t1 in c.get("segments", []):
                r_ = subprocess.run([sys.executable, str(V4 / "check_flicker.py"), str(clip), "--from", f"{t0}",
                                     "--to", f"{t1}"], capture_output=True, text=True, cwd=V4)
                first = (r_.stdout.strip().splitlines() or [""])[0].split(": ", 1)[-1]
                segs.append(dict(clip_key=key, t0=t0, t1=t1, rc=r_.returncode, summary=first,
                                 events=[ln.strip() for ln in r_.stdout.strip().splitlines()[1:]]))
            (d / "segments.json").write_text(json.dumps(segs, indent=1) + "\n")
    frames = json.loads((d / "frames.json").read_text()) if (d / "frames.json").exists() else {}
    if (d / "flicker.json").exists():      # the record names the clip, not this runner's folders
        fj = json.loads((d / "flicker.json").read_text())
        fj["video"] = clip.name
        (d / "flicker.json").write_text(json.dumps(fj, indent=1))
    muxed.unlink(missing_ok=True)
    return dict(clip=str(clip), fps=fps, frames=n, seconds=round(n / fps, 2),
                check_frames=dict(rc=fr.returncode, fails=frames.get("fails"), black=frames.get("black"),
                                  blank=frames.get("blank"), frozen=frames.get("frozen")),
                check_flicker=dict(rc=fl.returncode, summary=[s.replace(str(clip), clip.name) for s in (
                    fl.stdout.strip().splitlines()[:1] if fl.stdout else fl.stderr.strip().splitlines()[-1:])]),
                segments=[dict(t0=g["t0"], t1=g["t1"], rc=g["rc"], summary=g["summary"]) for g in segs],
                passed=fr.returncode == 0 and (all(g["rc"] == 0 for g in segs) if segs else fl.returncode == 0))


def main() -> int:
    clips = [Path(p).resolve() for p in sys.argv[1:]]
    if not clips:
        print(__doc__)
        return 2
    summary = HERE / "checks.json"
    old = json.loads(summary.read_text()) if summary.exists() else {}
    bad = 0
    for c in clips:
        r = check(c)
        old[c.name] = r
        bad += not r["passed"]
        print(f"{c.name}: {r['frames']} frames at {r['fps']:g} fps; check_frames rc {r['check_frames']['rc']}"
              f" {r['check_frames']['fails'] or ''}; check_flicker rc {r['check_flicker']['rc']}"
              f" {r['check_flicker']['summary']}")
        for g in r["segments"]:
            print(f"  segment {g['t0']} to {g['t1']} s: check_flicker rc {g['rc']}; {g['summary']}")
    for v in old.values():                 # paths relative to the repo, so the record reads the same anywhere;
        p = Path(v["clip"])                # a clip rendered outside it (fab's scratch folder) by its name only
        if p.is_absolute():
            v["clip"] = str(p.resolve().relative_to(HERE.parents[2])) if HERE.parents[2] in p.resolve().parents \
                else f"(scratch) {p.name}"
    summary.write_text(json.dumps(old, indent=1) + "\n")
    print("PASS" if not bad else f"FAIL ({bad} clips)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
