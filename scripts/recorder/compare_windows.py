"""Word counts per time window across transcripts, to find prompt leaks and dropped speech.

    python -I scripts/recorder/compare_windows.py --window 20 --duration 622.3 \
        --source recorder=meetings/X/recorder-words.json \
        --source turbo=meetings/X/whisper-turbo-quick.txt \
        --source A=meetings/X/whisper-large-v3-prompted.json \
        --source B=meetings/X/whisper-large-v3-noprompt-novad.json \
        --prompted A --out meetings/X/window-word-counts.md

Source formats, chosen by extension and content:
- `.json` list of {start, end, word}: word-level (e.g. Recorder decoded by decode_mett.py)
- `.json` dict with `segments[].words[]`: word-level faster-whisper output from transcribe.py
- `.txt` with `[mm:ss.ss] text` lines: segment-level; each line's words are spread evenly from its
  start to the next line's start (capped at 0.5 s per word), so counts near a boundary are rough

A word is any run of letters, digits and apostrophes ("UR-10E" counts as two). Words go in the
window holding their midpoint.

Flags:
- `leak?`  the prompted source has at least max(4, 30%) more words than every unprompted one
- `drop:X` source X has at most 60% of the median of the others, and at least 5 fewer words
- `only:X` source X has words where every other source has none (often a hallucination in silence)
"""

import argparse
import json
import re
import statistics
from pathlib import Path

TOK = re.compile(r"[A-Za-z0-9']+")
LINE = re.compile(r"^\[(\d+):(\d+(?:\.\d+)?)\]\s*(.*)$")


def load(path: str) -> list[tuple[float, str]]:
    """Return (midpoint seconds, word) pairs."""
    p = Path(path)
    if p.suffix == ".json":
        d = json.loads(p.read_text())
        if isinstance(d, dict):
            ws = [w for s in d["segments"] for w in s["words"]]
        else:
            ws = d
        return [((w["start"] + w["end"]) / 2, t) for w in ws for t in TOK.findall(w["word"])]
    lines = []
    for ln in p.read_text().splitlines():
        m = LINE.match(ln.strip())
        if m:
            lines.append((int(m[1]) * 60 + float(m[2]), m[3]))
    out = []
    for k, (t0, text) in enumerate(lines):
        toks = TOK.findall(text)
        if not toks:
            continue
        t1 = lines[k + 1][0] if k + 1 < len(lines) else t0 + 0.4 * len(toks)
        step = min((t1 - t0) / len(toks), 0.5)
        out += [(t0 + (j + 0.5) * step, t) for j, t in enumerate(toks)]
    return out


def fmt(t: float) -> str:
    return f"{int(t // 60):02d}:{int(t % 60):02d}"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--source", action="append", required=True, help="name=path")
    ap.add_argument("--prompted", default=None, help="name of the source decoded with an initial prompt")
    ap.add_argument("--window", type=float, default=20.0)
    ap.add_argument("--duration", type=float, required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    names, words = [], {}
    for s in args.source:
        name, path = s.split("=", 1)
        names.append(name)
        words[name] = load(path)

    nwin = int(-(-args.duration // args.window))
    rows, flagged = [], []
    for k in range(nwin):
        a, b = k * args.window, (k + 1) * args.window
        counts = {n: sum(a <= t < b for t, _ in words[n]) for n in names}
        flags = []
        if args.prompted:
            others = [counts[n] for n in names if n != args.prompted]
            top = max(others)
            if counts[args.prompted] - top >= max(4, 0.3 * top):
                flags.append("leak?")
        for n in names:
            med = statistics.median(counts[m] for m in names if m != n)
            if counts[n] <= 0.6 * med and med - counts[n] >= 5:
                flags.append(f"drop:{n}")
            if counts[n] >= 1 and all(counts[m] == 0 for m in names if m != n):
                flags.append(f"only:{n}")
        rows.append((a, b, counts, flags))
        if flags:
            flagged.append((a, b, counts, flags))

    total = {n: len(words[n]) for n in names}
    md = [
        f"# Word counts per {args.window:g} s window",
        "",
        "Made by [`scripts/recorder/compare_windows.py`](../../scripts/recorder/compare_windows.py); see its "
        "docstring for how words are counted and what the flags mean.",
        "",
        "| Window | " + " | ".join(names) + " | Flags |",
        "|---|" + "---:|" * len(names) + "---|",
    ]
    for a, b, counts, flags in rows:
        md.append(f"| {fmt(a)}–{fmt(b)} | " + " | ".join(str(counts[n]) for n in names) + f" | {' '.join(flags)} |")
    md.append("| **Total** | " + " | ".join(f"**{total[n]}**" for n in names) + " | |")
    md += ["", "## Flagged windows", ""]
    if not flagged:
        md.append("None.")
    for a, b, counts, flags in flagged:
        md.append(f"### {fmt(a)}–{fmt(b)} ({' '.join(flags)})")
        md.append("")
        for n in names:
            text = " ".join(w for t, w in words[n] if a <= t < b)
            md.append(f"- **{n}** ({counts[n]}): {text}")
        md.append("")
    Path(args.out).write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
