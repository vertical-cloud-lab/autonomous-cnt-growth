"""Synthesize the narration of script.md with Kokoro TTS, one WAV per scene.

Usage (Python 3.12 venv with kokoro 0.9.4, torch CPU, soundfile):
    python narrate.py script.md --out work/audio [--voice af_heart] [--speed 1.0]

Writes work/audio/scene_NN.wav (24 kHz mono) and work/audio/durations.json with each scene's
length, chapter, title and tag. Each scene gets LEAD s of silence before the speech and TAIL s
after, so cuts between scenes don't clip a word. The audio is not committed (large media stay
out of git); rerun this to rebuild it.
"""
import argparse
import hashlib
import json
import re
import sys
import time
from pathlib import Path

import numpy as np
import soundfile as sf

SR = 24000
LEAD, TAIL = 0.25, 0.45

# Spoken forms for the TTS only; the script keeps the written form. Each entry was added after a
# round-trip check (transcribing the audio back) found the written form misread.
SPOKEN = [
    (r"\bBYU's\b", "B Y U's"),
    (r"\bBYU\b", "B Y U"),
    (r"\bCVD\b", "C V D"),
    (r"\bMTI\b", "M T I"),
    (r"\bDFT\b", "D F T"),
    (r"\bGPU\b", "G P U"),
    (r"\bNSF's\b", "N S F's"),
    (r"\bNSF\b", "N S F"),
    (r"\bCAD\b", "cad"),
]


def parse_script(path):
    """Return a list of scenes: dict(id, name, chapter, title, tag, text)."""
    chapter = None
    scenes = []
    cur = None
    for line in Path(path).read_text().splitlines():
        if line.startswith("## "):
            chapter = line[3:].strip()
            continue
        if line.startswith("### "):
            name = line[4:].strip()
            m = re.match(r"(\d+)\.\s*(.*)", name)
            cur = dict(id=int(m.group(1)), name=m.group(2), chapter=chapter, title="", tag="",
                       visual="", text="")
            scenes.append(cur)
            continue
        if cur is None:
            continue
        m = re.match(r"- \*\*(\w+):\*\*\s*(.*)", line)
        if m:
            key = m.group(1).lower()
            if key in cur:
                cur[key] = m.group(2).strip()
            continue
        if line.strip():
            cur["text"] = (cur["text"] + " " + line.strip()).strip()
    return scenes


def spoken(text):
    for pat, rep in SPOKEN:
        text = re.sub(pat, rep, text)
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("--out", default="work/audio")
    ap.add_argument("--voice", default="af_heart")
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--only", type=int, nargs="*", help="scene ids to (re)synthesize")
    a = ap.parse_args()

    from kokoro import KPipeline

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    scenes = parse_script(a.script)
    pipe = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M")
    meta_path = out / "durations.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
    t0 = time.time()
    for sc in scenes:
        if a.only and sc["id"] not in a.only:
            continue
        say = spoken(sc["text"])
        chunks = [np.asarray(audio, dtype=np.float32) for _, _, audio in
                  pipe(say, voice=a.voice, speed=a.speed, split_pattern=r"\n+")]
        speech = np.concatenate(chunks)
        wav = np.concatenate([np.zeros(int(LEAD * SR), np.float32), speech,
                              np.zeros(int(TAIL * SR), np.float32)])
        fn = out / f"scene_{sc['id']:02d}.wav"
        sf.write(fn, wav, SR)
        meta[str(sc["id"])] = dict(
            name=sc["name"], chapter=sc["chapter"], title=sc["title"], tag=sc["tag"],
            words=len(sc["text"].split()), speech_s=round(len(speech) / SR, 3),
            duration_s=round(len(wav) / SR, 3), text=sc["text"], spoken=say,
            text_sha256=hashlib.sha256(sc["text"].encode()).hexdigest()[:16])
        print(f"scene {sc['id']:2d} {len(wav)/SR:6.2f} s  {sc['name']}", flush=True)
    meta_path.write_text(json.dumps(meta, indent=1))
    total = sum(v["duration_s"] for v in meta.values())
    print(f"total {total:.1f} s ({total/60:.2f} min); synthesis {time.time()-t0:.0f} s; "
          f"voice {a.voice}, speed {a.speed}", flush=True)


if __name__ == "__main__":
    sys.exit(main())
