"""Synthesize the narration of script.md (v5; v4's spoken forms plus the new names) with Kokoro TTS, one WAV per beat.

Usage (Python 3.12 venv with kokoro 0.9.4, torch CPU, soundfile):
    python narrate.py script.md --out work/audio [--voice af_heart] [--speed 1.0] [--only 3 12]

A beat is a line of script.md that starts with `[shot-key]`; its narration plays while that shot fills the
screen (see build_video.py). Writes work/audio/beat_SS_KK.wav (24 kHz mono, speech only, no padding) and
work/audio/beats.json with each beat's scene, key, written and spoken text and length. The audio is not
committed (large media stay out of git); rerun this to rebuild it.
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

# Spoken forms for the TTS only; the script keeps the written form. Each entry is checked by the
# round trip (check_narration.py), which transcribes the audio back.
SPOKEN = [
    (r"\bBYU's\b", "B Y U's"),
    (r"\bBYU\b", "B Y U"),
    (r"\bCVD\b", "C V D"),
    (r"\bNSF\b", "N S F"),
    (r"\bMIT\b", "M I T"),
    (r"\bCAD\b", "cad"),
    (r"\bco-PIs\b", "co P I's"),
    (r"\bUR12e\b", "U R twelve E"),
    (r"\bMiR250\b", "M I R two fifty"),
    (r"\bMiR's\b", "M I R's"),
    (r"\bMiR\b", "M I R"),
    (r"\bMTI\b", "M T I"),
    (r"\bFreeCAD\b", "Free cad"),
    (r"\bCMMI\b", "C M M I"),
    (r"\bFS-8\b", "F S eight"),
    (r"\bSwagelok\b", "Swage lock"),
    (r"\bThorlabs\b", "Thor labs"),
    (r"\bO-ring\b", "O ring"),
    (r"\bDIN\b", "din"),
    (r"\bNoda's\b", "Noda's"),
    (r"\bD405\b", "D four oh five"),
    (r"\bHand-E\b", "Hand E"),
    (r"\bAprilTag\b", "April Tag"),
    (r"\bMuJoCo\b", "Moo Joe Co"),
    (r"\bConFlat\b", "Con Flat"),
    (r"\bHeatWave\b", "Heat Wave"),
    (r"\bZaber\b", "Zayber"),
    (r"\bnanoindenter\b", "nano indenter"),
    (r"\bRobotiq\b", "Robotic"),
    (r"\bAlvium\b", "Al vee um"),
    (r"\bDesirée\b", "Desiree"),
    (r"\brequirement REQ-302\b", "requirement three oh two"),
    (r"\brequirement REQ-310\b", "requirement three ten"),
    (r"\b2:35\b", "two thirty-five"),
    (r"\b30-run\b", "thirty run"),
    (r"\b48 volt\b", "forty-eight volt"),
    (r"\bPOC-IS-01\b", "P O C I S oh one"),
    (r"\bPOC-301\b", "P O C three oh one"),
    (r"\bRobofurnace\b", "Robo furnace"),
]


def parse_script(path):
    """Return a list of scenes: dict(id, name, chapter, source, beats=[dict(key, text)])."""
    chapter = None
    scenes = []
    cur = None
    for line in Path(path).read_text().splitlines():
        if line.startswith("## "):
            chapter = line[3:].strip()
            continue
        if line.startswith("### "):
            m = re.match(r"(\d+)\.\s*(.*)", line[4:].strip())
            cur = dict(id=int(m.group(1)), name=m.group(2), chapter=chapter, source="", beats=[])
            scenes.append(cur)
            continue
        if cur is None:
            continue
        m = re.match(r"- \*\*Source:\*\*\s*(.*)", line)
        if m:
            cur["source"] = m.group(1).strip()
            continue
        m = re.match(r"\[([a-z0-9_]+)\]\s*(.*)", line.strip())
        if m:
            cur["beats"].append(dict(key=m.group(1), text=m.group(2).strip()))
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
    meta_path = out / "beats.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
    t0 = time.time()
    for sc in scenes:
        if a.only and sc["id"] not in a.only:
            continue
        for k, b in enumerate(sc["beats"]):
            say = spoken(b["text"])
            sha = hashlib.sha256(f"{a.voice}|{a.speed}|{say}".encode()).hexdigest()[:16]
            name = f"beat_{sc['id']:02d}_{k:02d}"
            fn = out / f"{name}.wav"
            if fn.exists() and meta.get(name, {}).get("sha") == sha:
                continue
            chunks = [np.asarray(audio, dtype=np.float32) for _, _, audio in
                      pipe(say, voice=a.voice, speed=a.speed, split_pattern=r"\n+")]
            speech = np.concatenate(chunks)
            sf.write(fn, speech, SR)
            meta[name] = dict(scene=sc["id"], beat=k, key=b["key"], chapter=sc["chapter"],
                              scene_name=sc["name"], text=b["text"], spoken=say,
                              words=len(b["text"].split()), speech_s=round(len(speech) / SR, 3),
                              voice=a.voice, speed=a.speed, sha=sha)
            print(f"{name} {len(speech)/SR:6.2f} s  [{b['key']}]", flush=True)
    # drop beats that no longer exist in the script
    names = {f"beat_{sc['id']:02d}_{k:02d}" for sc in scenes for k in range(len(sc["beats"]))}
    meta = {k: v for k, v in sorted(meta.items()) if k in names}
    meta_path.write_text(json.dumps(meta, indent=1))
    total = sum(v["speech_s"] for v in meta.values())
    words = sum(v["words"] for v in meta.values())
    print(f"speech {total:.1f} s ({total/60:.2f} min), {words} words; synthesis {time.time()-t0:.0f} s; "
          f"voice {a.voice}, speed {a.speed}", flush=True)


if __name__ == "__main__":
    sys.exit(main())
