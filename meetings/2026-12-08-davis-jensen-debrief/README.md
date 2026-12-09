# 2026-12-08 debrief: Rob Davis and Brian Jensen

Sterling's 10-minute voice memo right after an impromptu meeting with Rob Davis and Brian Jensen.
Audio: release `recordings-2026-12-08`, asset `2026-12-08-davis-jensen-debrief.m4a` (Pixel Recorder,
one AAC track plus three timed-metadata tracks; track 1 holds Recorder's transcript).

| File | What |
|---|---|
| [`corrected.md`](corrected.md) | Context- and intent-corrected text (v2, reconciling all transcripts), with a table of every correction and guess |
| [`actions.md`](actions.md) | Who said they'd do what, open questions (Rob's first) and dates |
| [`recorder-transcript.txt`](recorder-transcript.txt) | Recorder's own on-device transcript, decoded from the metadata track |
| [`recorder-words.json`](recorder-words.json) | The same, word by word with start and end times ([`decode_mett.py`](../../scripts/recorder/decode_mett.py)) |
| [`whisper-turbo-quick.txt`](whisper-turbo-quick.txt) | Quick faster-whisper `large-v3-turbo` pass (CPU int8, beam 5, VAD, no conditioning) |
| [`whisper-large-v3-prompted.txt`](whisper-large-v3-prompted.txt) / [`.json`](whisper-large-v3-prompted.json) | `large-v3`, int8, beam 5, no conditioning, word timestamps, one-sentence context prompt, VAD |
| [`whisper-large-v3-noprompt-novad.txt`](whisper-large-v3-noprompt-novad.txt) / [`.json`](whisper-large-v3-noprompt-novad.json) | Same, with no prompt and no VAD |
| [`window-word-counts.md`](window-word-counts.md) | Word counts per 20 s window across the four full transcripts, with flags for prompt leaks and dropped speech |
| [`reruns/`](reruns/) | No-prompt, no-VAD `large-v3` re-runs of the flagged window and five disputed stretches |
| [`alternatives/`](alternatives/) | Competing readings of disputed phrases scored with Whisper's decoder ([`score_alternatives.py`](../../scripts/recorder/score_alternatives.py)) |

How the passes were run: [`scripts/recorder/README.md`](../../scripts/recorder/README.md).
