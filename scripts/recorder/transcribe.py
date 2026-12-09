"""Transcribe a recording with faster-whisper and write `.txt` + `.json`.

The audio must already be decoded to raw float32, 16 kHz mono (faster-whisper 1.2.1 passes
`av.open(metadata_errors=...)`, which PyAV 19 rejects, so never hand it a file path):

    ffmpeg -nostdin -i in.m4a -map 0:a:0 -ac 1 -ar 16000 -f f32le /tmp/work/audio16k.f32

Examples (see README.md in this folder):

    python -I scripts/recorder/transcribe.py /tmp/work/audio16k.f32 out/whisper-large-v3-prompted \
        --prompt "One punctuated sentence naming the context." --vad
    python -I scripts/recorder/transcribe.py /tmp/work/audio16k.f32 out/whisper-large-v3-noprompt-novad
    python -I scripts/recorder/transcribe.py /tmp/work/audio16k.f32 out/rerun-0540 --clip 335 350

`--clip START END` transcribes only that stretch (seconds); timestamps in the output stay in the
time base of the full recording.
"""

import argparse
import json
import platform
import time
from importlib.metadata import version
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel

SR = 16000


def fmt(t: float) -> str:
    m, s = divmod(t, 60)
    return f"{int(m):02d}:{s:05.2f}"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audio_f32", help="raw float32 little-endian, 16 kHz mono")
    ap.add_argument("out_stem", help="output path without extension; writes .txt and .json")
    ap.add_argument("--model", default="large-v3")
    ap.add_argument("--compute-type", default="int8")
    ap.add_argument("--beam-size", type=int, default=5)
    ap.add_argument("--cpu-threads", type=int, default=2)
    ap.add_argument("--prompt", default=None, help="initial_prompt (one short punctuated sentence)")
    ap.add_argument("--vad", action="store_true", help="enable Silero VAD (default: off)")
    ap.add_argument("--clip", nargs=2, type=float, metavar=("START", "END"), default=None)
    args = ap.parse_args()

    audio = np.fromfile(args.audio_f32, dtype=np.float32)
    offset = 0.0
    if args.clip:
        a, b = args.clip
        audio = audio[int(a * SR) : int(b * SR)]
        offset = a

    params = dict(
        language="en",
        beam_size=args.beam_size,
        condition_on_previous_text=False,
        word_timestamps=True,
        initial_prompt=args.prompt,
        vad_filter=args.vad,
    )

    t0 = time.time()
    model = WhisperModel(args.model, device="cpu", compute_type=args.compute_type, cpu_threads=args.cpu_threads)
    t_load = time.time() - t0
    segments, info = model.transcribe(audio, **params)

    seg_out, lines = [], []
    for s in segments:  # generator: decoding happens here
        words = [
            dict(start=round(w.start + offset, 3), end=round(w.end + offset, 3), word=w.word, probability=round(w.probability, 4))
            for w in (s.words or [])
        ]
        seg_out.append(
            dict(
                id=s.id,
                start=round(s.start + offset, 3),
                end=round(s.end + offset, 3),
                text=s.text.strip(),
                avg_logprob=round(s.avg_logprob, 4),
                no_speech_prob=round(s.no_speech_prob, 4),
                compression_ratio=round(s.compression_ratio, 3),
                temperature=s.temperature,
                words=words,
            )
        )
        lines.append(f"[{fmt(s.start + offset)}] {s.text.strip()}")
        print(lines[-1], flush=True)
    t_total = time.time() - t0

    audio_s = len(audio) / SR
    meta = dict(
        model=args.model,
        compute_type=args.compute_type,
        cpu_threads=args.cpu_threads,
        clip=args.clip,
        audio_seconds=round(audio_s, 2),
        load_seconds=round(t_load, 1),
        wall_seconds=round(t_total, 1),
        realtime_factor=round(t_total / audio_s, 3),
        params={**params},
        versions={p: version(p) for p in ("faster-whisper", "ctranslate2", "numpy")} | {"python": platform.python_version()},
        language=info.language,
        duration_after_vad=round(info.duration_after_vad, 2),
    )
    out = Path(args.out_stem)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.with_suffix(".txt").write_text("\n".join(lines) + "\n")
    out.with_suffix(".json").write_text(json.dumps(dict(meta=meta, segments=seg_out), indent=1) + "\n")
    print(json.dumps(meta, indent=1))


if __name__ == "__main__":
    main()
