# Work log: narrated status v4

Run started 03:26 UTC on 2026-12-13 (job 49061442247), from Sterling's request on PR 70 for a v4 built from
his 18 YouTube comments on v3. Worktree `/home/runner/work/v4wt` on the local branch `claude/video-v3-v4cut`,
rebased onto `claude/video-v3` and fast-forwarded into it for each push.

## 2026-12-13

- **03:26 to 03:45, setup and study.** Read the super-Claude ping that quotes Sterling's comments in full
  (comment 7659447943), the doumont-figures skill, v3's folder and the hand-offs of pings E, F, F-metrology,
  G, H, I, J and K. Fetched the 26 source uploads through the lab Pi's SOCKS tunnel (exit network BYU; YouTube
  refuses the runner); `lab_S2_mujoco` hit YouTube's bot check on a later retry and isn't used.
- **Flicker.** Wrote `check_flicker.py` and ran it on v3 (downloaded, 687.08 s at 25 fps): 209 flicker frames
  in 33 events, the large ones in ping A's robot clips (alternating camera framings), plus an uneven cadence
  from resampling 15 fps clips to 25 fps. Ran it on every source clip: ping F's re-renders flicker only during
  their fast camera moves between shots, so v4 cuts steady spans only; ping B's build clips show only 1 to 3
  patch events, which are fast-moving nuts (checked by eye at 0:40.56 of the reaction chamber clip). Made the
  check collapse held frames first, so it works at v4's 50 fps; it still finds v3's events.
- **03:45 to 04:00, script and cards.** Construction first. Read every figure the script names at full size
  before writing its line; corrected lines that didn't match (the viewport's one-way model, the indenter's
  benchtop alternatives, the termination counts, the groove against the shop's 3 mm blade, the cool-down's
  129 °C against the operations model's 60 °C). A fact-check agent checked eight outside claims; the Noda 2007
  reading was wrong and is fixed (see `factcheck.md`; REQ-251's source line still repeats it).
- **Digital twin.** Issue 72's comparison (child 6, PRELIMINARY, 364e669) had landed by 04:00, so v4 has a
  short twin chapter: two cards in house style from its tables (its own figures are 1800 x 1120 with small
  text), including where the cell doesn't win.
- **04:00 to 04:10, narration.** Kokoro `af_heart`: 17.9 min on the first pass, cut to 16.4 min (2,482 words)
  by tightening every long line; every topic Sterling asked for stays. Plan: 87 beats, 17:59.
- **04:10, first push** (751a1c7): script, tools, cards, fact-check.
- **04:10 to 04:20, first build.** 87 beats, 17:59 at 50 fps. The flicker check on it failed on two events
  (exit 1), with 45 small ones (moving nuts in the build clips):
  - 0:59 to 1:06, 83 pictures, up to 27 patches: ping G's robot-kit summary board, where the translucent
    MiR250 cover is drawn in a different depth order every frame. The source clip fails the same check
    (5:59 to 6:06 of the kit cut), so the fault is in the render, not in the cut.
  - 3:07, 1 picture, 26 patches: a CAM caption ("center drill") on screen for 0.1 s before the cut to the next
    CAM clip, which opens on the same "face" caption as the frame before it.
- **04:20 to 04:35, fixes.** A segment can now hold its last frame (`(start, end, hold)` in `build_video.py`).
  The robot kit holds its MC250 box while that line is spoken, then shows one steady frame of the finished
  summary board. Each CAM clip ends before its next change, and the stage post now comes on as the sentence
  about it starts (the cell stand had been on screen for it). The opening overview plays at 1x with its
  still start and end held, instead of slowed to 0.72x. A per-beat cache (keyed on the exact ffmpeg command
  and its input files) means a rebuild re-encodes only the beats that changed. The contact sheet was
  checked by eye: every frame is whole and uncropped.

## 2026-12-13, second run (resumed after the first run failed)

- 05:01 to 05:17: the first run's failure traced to its own cleanup command (it killed the ffmpeg's parent, which
  was the session; exit 143). Its last unpushed fixes were rebuilt from its log and pushed (b31c665). Set up the
  Python 3.12 venv; 25 of the 26 clips fetched through the lab Pi (exit network: Brigham Young University;
  `lab_S3_mujoco` refused with HTTP 403 and is not used). Narration: 87 beats, 983 s of speech.
- 05:19 to 05:29: first complete build, 17:58 (1,077.9 s) at 1080p50, 12 chapters.
- 05:29 to 05:43: flicker check passes (53,893 frames; 107 A-B-A pictures in 44 events, none reaching 5 blocks).
  check_frames.py (new): 1920 x 1080, no black, blank or over-long frozen frames, audio within one frame; it flags
  one frame missing at the very end (the mux's `-shortest`). Its sheet step crashed on the last frame's seek; the
  grab now stays two frames inside the end. Every beat's first, middle and last frame checked by eye on four
  sheets: all whole, titles and tags in place. Whisper round trip: 6.8 % of words differ, nearly all numbers
  written differently; "faults" heard as "false" in the forests-a-year line, to fix in the final.
- 05:44: first complete v4 uploaded, unlisted: MpSZt2qkWVc.
- 05:45 to 05:51: final cut. Child 3's ten-year costs added as `twin_3` (card and one sentence, 21.4 s of speech)
  and the forests-a-year line reworded ("anything that goes wrong waits for staffed hours"); the three new
  beats came back word for word from Whisper; cringe-filter lint on the new lines: 0 findings.
- 05:51 to 05:54: the frame count showed 2 frames more than the time line. Cause: each beat's first and last
  frame were rounded separately, so two pairs of beats overlapped by a frame and the picture ran up to 40 ms
  behind the speech (the first cut had one such overlap, at 2:22, so its picture ran 20 ms behind from there; `-shortest` then
  dropped its last two frames, which is why it showed one frame short rather than one over).
  Each beat now ends where the next starts, and the mux pads the narration and cuts at the planned length.
- 05:54 to 05:58: final checks: flicker check passes (55,026 frames; 0 of 44 A-B-A events reach 5 blocks);
  every frame passes (55,026 of 55,026, audio and picture both 1,100.52 s, no black, blank or over-long frozen
  frames); the changed beats checked by eye on the sheets in `out/final/`.
- 05:58: final uploaded, unlisted: Z0ajEvhfwhA (18:20).
