"""Round-trip check of the narration: transcribe each scene's WAV and diff it against the script.

A word Kokoro mispronounces usually comes back from Whisper as a different word, so every
replaced or dropped word is listed for a person (or the next run) to judge. Fix one by adding a
spoken form to narrate.py's SPOKEN table, never by changing the written script.

    python check_narration.py --audio work/audio --model small.en --out work/narration_check.md
"""
import argparse
import difflib
import json
import re
import subprocess
from pathlib import Path

import numpy as np

SR = 16000


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def words(text):
    text = text.lower().replace("-", " ").replace("’", "'")
    text = re.sub(r"(?<!\d)\.|\.(?!\d)", " ", text)
    text = re.sub(r"[^a-z0-9.' %$]", " ", text)
    return text.split()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--audio", default="work/audio")
    ap.add_argument("--model", default="small.en")
    ap.add_argument("--out", default="work/narration_check.md")
    a = ap.parse_args()

    from faster_whisper import WhisperModel

    meta = json.loads((Path(a.audio) / "durations.json").read_text())
    model = WhisperModel(a.model, device="cpu", compute_type="int8")
    rows, total_ref, total_bad = [], 0, 0
    for sid in sorted(meta, key=int):
        segs, _ = model.transcribe(load(Path(a.audio) / f"scene_{int(sid):02d}.wav"),
                                   language="en", beam_size=5,
                                   condition_on_previous_text=False, vad_filter=False)
        hyp = " ".join(s.text.strip() for s in segs)
        ref_w, hyp_w = words(meta[sid]["text"]), words(hyp)
        sm = difflib.SequenceMatcher(a=ref_w, b=hyp_w, autojunk=False)
        diffs = []
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op != "equal":
                diffs.append(f"{' '.join(ref_w[i1:i2]) or '(none)'} -> "
                             f"{' '.join(hyp_w[j1:j2]) or '(none)'}")
                total_bad += max(i2 - i1, j2 - j1)
        total_ref += len(ref_w)
        rows.append((sid, meta[sid]["name"], len(ref_w), diffs, hyp))
        print(f"scene {int(sid):2d}: {len(diffs)} differences", flush=True)
    lines = ["# Narration round-trip check", "",
             f"Whisper `{a.model}` (int8, beam 5) on each scene's WAV, diffed word by word against "
             "the script. Differences in how a number is written are expected; anything else is a "
             "candidate mispronunciation.", "",
             f"Words in the script: {total_ref}; words in differing spans: {total_bad} "
             f"({100 * total_bad / max(1, total_ref):.1f} %).", ""]
    for sid, name, n, diffs, hyp in rows:
        lines.append(f"## Scene {sid}: {name} ({n} words)")
        lines.append("")
        lines += [f"- {d}" for d in diffs] or ["- no differences"]
        lines.append("")
    Path(a.out).write_text("\n".join(lines))
    print(f"{total_bad} of {total_ref} words differ; report {a.out}")


if __name__ == "__main__":
    main()
