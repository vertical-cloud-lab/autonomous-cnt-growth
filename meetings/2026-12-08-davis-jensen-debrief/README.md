# 2026-12-08 debrief: Rob Davis and Brian Jensen

Sterling's 10-minute voice memo right after an impromptu meeting with Rob Davis and Brian Jensen.
Audio: release `recordings-2026-12-08`, asset `2026-12-08-davis-jensen-debrief.m4a` (Pixel Recorder,
one AAC track plus three timed-metadata tracks; track 1 holds Recorder's transcript).

| File | What |
|---|---|
| [`corrected.md`](corrected.md) | Context- and intent-corrected text, with a table of every guess |
| [`recorder-transcript.txt`](recorder-transcript.txt) | Recorder's own on-device transcript, decoded from the metadata track |
| [`whisper-turbo-quick.txt`](whisper-turbo-quick.txt) | Quick faster-whisper `large-v3-turbo` pass (CPU int8, beam 5, VAD, no conditioning) |

Still to do (handed to an `@claude` run): a full `large-v3` pass, a reconciliation of all three
transcripts, and a second correction pass that updates `corrected.md`.
