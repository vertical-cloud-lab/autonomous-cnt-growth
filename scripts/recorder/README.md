# Transcribing Pixel Recorder memos

The pipeline used for the [2026-12-08 debrief](../../meetings/2026-12-08-davis-jensen-debrief/), following
the "Transcribing recordings" notes in [CLAUDE.md](../../CLAUDE.md). On the 2-vCPU runner, each full
`large-v3` int8 pass over the 10 min 22 s memo took about 7.7 min of wall time (0.73–0.75x real time).

```bash
# Setup (faster-whisper 1.2.1, ctranslate2 4.9.2, PyAV 19; ffmpeg from apt)
python3 -m venv /tmp/venv && /tmp/venv/bin/pip install "faster-whisper==1.2.1"
sudo apt-get install -y ffmpeg

# Audio: release asset into /tmp, never into the checkout
gh release download recordings-2026-12-08 --pattern '*.m4a' --dir /tmp/audio
M4A=/tmp/audio/2026-12-08-davis-jensen-debrief.m4a
D=meetings/2026-12-08-davis-jensen-debrief

# Decode to float32 16 kHz mono (faster-whisper 1.2.1 + PyAV 19 break on file paths)
ffmpeg -nostdin -i $M4A -map 0:a:0 -ac 1 -ar 16000 -f f32le /tmp/work/audio16k.f32

# Recorder's own word-level transcript lives in metadata track 1
ffmpeg -nostdin -i $M4A -map 0:1 -c copy -f data /tmp/work/mett1.bin
python -I scripts/recorder/decode_mett.py /tmp/work/mett1.bin $D/recorder-words.json

# Pass A: one-sentence context prompt, VAD on
python -I scripts/recorder/transcribe.py /tmp/work/audio16k.f32 $D/whisper-large-v3-prompted --vad \
  --prompt "Debrief after meeting Rob Davis and Brian Jensen about carbon nanotube forest growth by CVD with ethylene, nanoindentation, Vickers hardness, three-point bend tests, ALD, AVS, MRS, an MRI proposal, Don Futaba, Taylor Sparks, Tailscale, Claude, a UR10e or UR12e on a MiR250, DigiKey, McMaster-Carr and LPBF."

# Pass B: no prompt, no VAD
python -I scripts/recorder/transcribe.py /tmp/work/audio16k.f32 $D/whisper-large-v3-noprompt-novad

# Word counts per 20 s window; flags prompt leaks, dropped speech, one-source-only words
python -I scripts/recorder/compare_windows.py --window 20 --duration 622.3 \
  --source recorder=$D/recorder-words.json --source turbo=$D/whisper-turbo-quick.txt \
  --source A=$D/whisper-large-v3-prompted.json --source B=$D/whisper-large-v3-noprompt-novad.json \
  --prompted A --out $D/window-word-counts.md

# Re-run a flagged or disputed stretch (seconds) with no prompt and no VAD
python -I scripts/recorder/transcribe.py /tmp/work/audio16k.f32 $D/reruns/noprompt-novad-0115-0145 --clip 75 105

# Score competing readings of disputed phrases
python -I scripts/recorder/score_alternatives.py /tmp/work/audio16k.f32 $D/alternatives/cases.json $D/alternatives/scores.json
```

All settings in every pass: `language="en"`, `beam_size=5`, `condition_on_previous_text=False`,
`word_timestamps=True`, `compute_type="int8"`, `cpu_threads=2`. Each `.json` records its parameters,
package versions and timing under `meta`.

## Notes

- **Recorder's metadata track.** Each sample is a 4-byte big-endian length and a protobuf message;
  field 1 repeats once per word (text, display text, start ms, end ms). One sample is one line of
  Recorder's transcript. The decoded stream keeps repeated words ("Don Don", "Benji Benji") that the
  earlier `recorder-transcript.txt` collapses.
- **Scoring readings.** `score_alternatives.py` teacher-forces Whisper through each candidate and sums
  the token log-probabilities. The raw score mixes acoustics with the decoder's preference for common
  words; the silence-baseline difference (PMI) removes most of that preference but rewards candidates
  with more tokens. Compare candidates of similar length, and read margins of a few nats as weak.
- **Hallucinations.** With VAD off, Whisper added "Thank you." in the trailing silence (no-speech
  probability 0.87); the `only:X` flag in `compare_windows.py` catches words that just one source has.
