"""Score competing readings of one stretch of audio with Whisper's own decoder.

For each candidate sentence, Whisper is teacher-forced through the text and reports the
probability of every token given the audio and the tokens before it (CTranslate2's `align`, the
same call faster-whisper uses for word timestamps). The sum of log-probabilities says how well
the whole candidate explains the clip; higher is better.

Each candidate is also scored against the same length of silence. That baseline is mostly the
decoder's language prior, so `pmi` = score - baseline is a rough measure of how much the audio
itself supports the candidate, which helps when a rare word (a name) competes with a common one.

This mixes acoustics with the decoder's language prior, so rare words (names, jargon) start at a
disadvantage, and two readings that sound the same ("two"/"too") can't be told apart. Treat a
margin of a few nats as weak evidence, and a reading that wins despite being rarer as stronger.

    python -I scripts/recorder/score_alternatives.py /tmp/work/audio16k.f32 cases.json out.json

`cases.json` is a list of {"id", "start", "end", "candidates": [text, ...]} (times in seconds of the
full recording; keep a clip under 30 s and give each candidate the whole clip's speech).
"""

import json
import math
import sys

import ctranslate2
import numpy as np
from faster_whisper import WhisperModel
from faster_whisper.audio import pad_or_trim
from faster_whisper.tokenizer import Tokenizer

SR = 16000


def main() -> None:
    audio_path, cases_path, out_path = sys.argv[1:4]
    audio = np.fromfile(audio_path, dtype=np.float32)
    cases = json.load(open(cases_path))
    model = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=2)
    tok = Tokenizer(model.hf_tokenizer, True, task="transcribe", language="en")

    results = []
    for case in cases:
        clip = audio[int(case["start"] * SR) : int(case["end"] * SR)]
        feats = model.feature_extractor(clip)  # (n_mels, frames), 100 frames per second
        num_frames = min(feats.shape[-1], 3000)
        enc = model.encode(pad_or_trim(feats))  # the encoder always sees a 30 s window
        enc0 = model.encode(pad_or_trim(model.feature_extractor(np.zeros_like(clip))))
        rows = []
        for text in case["candidates"]:
            tokens = tok.encode(" " + text.strip())
            res = model.model.align(enc, tok.sot_sequence, [tokens], num_frames)[0]
            res0 = model.model.align(enc0, tok.sot_sequence, [tokens], num_frames)[0]
            lp = [math.log(max(p, 1e-12)) for p in res.text_token_probs]
            lp0 = [math.log(max(p, 1e-12)) for p in res0.text_token_probs]
            pieces = [tok.decode([t]) for t in tokens]
            weakest = sorted(zip(lp, pieces))[:3]
            rows.append(
                dict(
                    text=text,
                    tokens=len(tokens),
                    sum_logprob=round(sum(lp), 2),
                    mean_logprob=round(sum(lp) / len(lp), 3),
                    silence_logprob=round(sum(lp0), 2),
                    pmi=round(sum(lp) - sum(lp0), 2),
                    weakest_tokens=[(p, round(v, 2)) for v, p in weakest],
                )
            )
        best = max(r["sum_logprob"] for r in rows)
        for r in rows:
            r["margin_vs_best"] = round(r["sum_logprob"] - best, 2)
        rows.sort(key=lambda r: -r["sum_logprob"])
        results.append(dict(id=case["id"], start=case["start"], end=case["end"], ranked=rows))
        print(f"\n## {case['id']} ({case['start']}-{case['end']} s)")
        for r in rows:
            print(f"  {r['sum_logprob']:8.2f}  ({r['margin_vs_best']:+.2f})  pmi {r['pmi']:7.2f}  {r['text']}")
    meta = dict(model="large-v3", compute_type="int8", ctranslate2=ctranslate2.__version__)
    json.dump(dict(meta=meta, cases=results), open(out_path, "w"), indent=1)


if __name__ == "__main__":
    main()
