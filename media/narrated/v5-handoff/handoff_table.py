"""Write the clip table in V5-HANDOFF.md from clips.json and checks.json, so the table and the checks never disagree.

    python media/narrated/v5-handoff/handoff_table.py           # rewrite the table between the markers
    python media/narrated/v5-handoff/handoff_table.py --check   # exit 1 if the table is stale

One row per clip in clips.json: the v4 beat it replaces and that beat's time in the v4 cut, the clip (a release asset
of the same name), its unlisted YouTube id, the spans the v5 cut should use, and what check_clips.py found: v4's
check_frames.py on the whole clip, and v4's check_flicker.py on each span and on the whole clip.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOC = HERE / "V5-HANDOFF.md"
START, END = "<!-- clip table: start (handoff_table.py) -->", "<!-- clip table: end -->"
RELEASE = "https://github.com/vertical-cloud-lab/autonomous-cnt-growth/releases/download/v5-handoff-clips-2026-12-15"


def fails_in(summary: str) -> str:
    m = re.search(r"(\d+) of them 5 blocks or more", summary or "")
    return m.group(1) if m else "?"


def row(key: str, e: dict, checks: dict) -> str:
    ck = checks.get(e.get("file", ""), {})
    yt = e.get("id", "")
    yt_md = f"[{yt}](https://www.youtube.com/watch?v={yt})" if yt and " " not in yt else (yt or "")
    f = e.get("file", "")
    f_md = f"[`{f}`]({RELEASE}/{f})" if f and yt and " " not in yt else (f"`{f}`" if f else "")
    spans = ", ".join(f"{a:g} to {b:g}" for a, b in e.get("segments", []))
    if not ck:
        res = "not checked yet"
    else:
        segs = ck.get("segments", [])
        seg_ok = all(s.get("rc") == 0 for s in segs)
        fr = "frames OK" if ck.get("check_frames", {}).get("rc") == 0 else "check_frames FAILS"
        if segs:
            sp = ("each span passes check_flicker" if seg_ok
                  else "span FAILS: " + "; ".join(f"{s['t0']:g} to {s['t1']:g} s ({fails_in(s.get('summary'))} failing)"
                                                    for s in segs if s.get("rc") != 0))
        else:
            sp = "no spans listed"
        whole = ck.get("check_flicker", {})
        wn = fails_in(" ".join(whole.get("summary", [])))
        wh = ("whole clip passes" if whole.get("rc") == 0
              else f"whole clip: {wn} failing event{'' if wn == '1' else 's'}" + (", all outside the spans" if segs and seg_ok else ""))
        res = f"**{'PASS' if ck.get('passed') else 'FAIL'}**: {fr}; {sp}; {wh}"
    rep = re.sub(r"\b((?:kit|rc|cam|lab|s\d)_[\w-]*\w)", r"`\1`", e.get("replaces", ""))
    return f"| {e.get('v4_time') or 'not in v4'} | {rep} | {key}: {f_md} | {yt_md} | {spans} | {res} |"


def table() -> str:
    clips = json.loads((HERE / "clips.json").read_text())
    checks = json.loads((HERE / "checks.json").read_text()) if (HERE / "checks.json").exists() else {}
    lines = ["| v4 time | Replaces (v4 beat) | New clip (release asset) | YouTube, unlisted | Spans to cut (s) | Checks |",
             "|---|---|---|---|---|---|"]
    lines += [row(k, e, checks) for k, e in clips.items() if not k.startswith("_")]
    return "\n".join(lines)


def main() -> int:
    doc = DOC.read_text()
    i, j = doc.index(START), doc.index(END)
    new = doc[:i] + START + "\n" + table() + "\n" + doc[j:]
    if "--check" in sys.argv:
        if new != doc:
            print("V5-HANDOFF.md: the clip table is stale; run handoff_table.py")
            return 1
        print("V5-HANDOFF.md: the clip table matches clips.json and checks.json")
        return 0
    DOC.write_text(new)
    print(f"wrote the clip table: {table().count(chr(10)) - 1} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
