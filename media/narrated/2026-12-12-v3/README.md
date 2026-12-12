# Narrated status v3, 2026-12-12

For Rob Davis and Brian Jensen. It replaces v2 ([kiKcnP2ZDz8](https://www.youtube.com/watch?v=kiKcnP2ZDz8),
built from PR 65's `media/narrated/2026-12-12/`) and answers Sterling's notes on v2 (ping D on PR 70): the real
UR12e on a MiR250, how the reaction chamber is built, a close-up of one growth run beside each figure, tools
and parts named on screen, plain wording, forests per year, no deadlines for Rob and Brian, and how to
comment with a timestamp.

| Cut | Video (unlisted) | Length | Built from |
|---|---|---|---|
| First complete cut | [qvVafBbGQEw](https://www.youtube.com/watch?v=qvVafBbGQEw) | 11:21 | this folder at the commit that adds this line |
| Final | added at upload | | |

Chapters are in [`chapters.md`](chapters.md). The YouTube token can't edit or delete, so each cut's title,
description and privacy stay as uploaded; Sterling adds the videos to a playlist by hand.

## How many forests a year

Shown once on screen (the `forests_per_year` card, made by `cards.py` from
`media/figures-v3/out/runs_per_day.json`):

| Step | Value |
|---|---|
| Run time (thermal model, PR 42's cross-check T1; pick at 100 °C or 50 °C) | 51.84 to 71.35 min |
| Runs a day, 24 h | 20 to 28 (27.78 and 20.18 exact) |
| Weekdays: 5 a week for 50 weeks | 250 days |
| Planned maintenance, 1 day in 10 (cleaning the cell, swapping cylinders) | −25 days |
| Faults and repairs, 1 day in 10 | −25 days |
| Running days | 200 |
| **Forests a year, one per run: 200 × 20 to 28** | **4,000 to 5,600** |
| One attended 8 h shift instead: 200 × 6 to 9 whole runs | 1,200 to 1,800 |

The schedule is agent-proposed. The indenter tests each forest while the next grows (three flat-punch indents
take 5.5 min in the control software's simulated run, `media/figures-v3/out/baseline_run.json`), so testing
doesn't lower the count; the 24-pocket hotel needs
restocking about daily. Runs with no one present need BYU's approval (RISK-953); REQ-708 asks for 8 h unattended.

## Files

| File | What it does |
|---|---|
| [`script.md`](script.md) | The narration: `##` chapters, `###` scenes with their sources, and one `[shot] text` line per beat |
| [`narrate.py`](narrate.py) | Kokoro 82M, voice `af_heart`, speed 1.0: one WAV per beat, `beats.json`; its `SPOKEN` table says names the way people do (UR12e, MiR250, MuJoCo, ConFlat, Zaber, Robotiq) |
| [`cards.py`](cards.py) | The forests-per-year card, the six question cards (overview section 8) and the closing comment card, in `media/figures-v3`'s house style |
| [`build_video.py`](build_video.py) | Lays every beat on one time line, cuts the clips, holds the figures and cards, mixes the narration, writes the chapters, `timeline.json` and a contact sheet |
| [`fetch_clips.py`](fetch_clips.py) | Fetches pings A and B's clips from the lab's channel (through the lab Pi on a runner) and re-encodes them so they cut cleanly |
| [`step_titles.py`](step_titles.py) | Reads the step title (build clips) or caption (robot clips) on screen over time with Tesseract; used to choose each cut and to check the finished video |
| [`check_narration.py`](check_narration.py) | Whisper `small.en` round trip of every beat against the script |
| [`upload.py`](upload.py) | Unlisted upload with chapters and the same example timestamp as the closing card |
| [`factcheck.md`](factcheck.md) | Every technical statement in the narration against its maker's page or paper |
| [`SOURCES.md`](SOURCES.md) | Where each shot comes from, with commits and video ids |

## Rebuild

Python 3.12 venv with `kokoro soundfile numpy pillow faster-whisper cringe-filter`, plus `ffmpeg`, `espeak-ng`,
`tesseract-ocr` and Liberation fonts from apt. Then:

```bash
python fetch_clips.py --raw work/raw --out work/clips --proxy socks5://127.0.0.1:1080  # lab Pi tunnel on a runner
python narrate.py script.md --out work/audio
python build_video.py --audio work/audio --cards work/cards --clips work/clips --work work --plan-only
python cards.py --out work/cards --timeline work/timeline.json   # the example comment's time comes from the plan
python build_video.py --audio work/audio --cards work/cards --clips work/clips --work work --out work/video.mp4
python check_narration.py --audio work/audio --out work/narration_check.md
python upload.py work/video.mp4 --chapters work/chapters.txt --timeline work/timeline.json [--title-suffix " (final)"]
```

## Checks on each cut

- **The right step on screen.** The first test build cut the chamber clip at times read from frames that `-ss`
  had seeked to stale pictures (the downloaded streams lack reference frames), and some beats showed the wrong
  step. The clips are now re-encoded once (`fetch_clips.py`), every cut was chosen from the titles Tesseract
  read at 8 frames a second, and the finished video was read again: each chamber beat shows exactly the steps
  its narration names (stands 1 to 4, stage 5 to 7, gaskets 8 to 10, inlet 16 and exhaust 18, coil 20, gate
  valve 25 and 26, furnace 29 and 30, gauges 33 and 35, pump and leak check 39 and 40), and each robot beat the
  captions it describes.
- **Narration heard back.** Whisper `small.en` on every beat: 81 of 1,769 words differ, all of them numbers
  written as digits, acronyms run together (BYU, MIT, MiR250) or one-word forms (cooldown). Fixed from the
  first pass: "nanoindenter", "Robotiq" and "attended eight-hour" (heard as "nano and enter", "aerobatic" and
  "a tower").
- **Plain wording.** `cringe-filter lint` (third-party context): no errors. Two "X, not Y" lines are kept on
  purpose: the custom indenter is the settled alternative to a commercial nanoindenter (DEC-524), and the growth
  curve is illustrative, not BYU data. US spelling throughout. The narrator never reads a title.
- **Frames.** Every shot is a whole 1920 × 1080 frame from pings A, B or C or from `cards.py`, with no crop, zoom
  or overlay, and each carries its REAL, RENDER or SIMULATED tag. A contact sheet (the middle frame of each beat)
  was checked by eye; `blackdetect` finds no black frames; the only frozen spans are the figures and cards,
  held for their narration.

## What the video turned up (for Sterling)

1. **Who lifts the carrier off the heater.** Ping C's close-up phase 8 labels a "robot fork" under the carrier.
   REQ-704 keeps every robot part outside the enclosure face, and IF-02/IF-03 leave open a transfer on the growth
   module (fork or load-lock tray) that the robot meets outside. The narration says only that the carrier
   "comes out through the gate valve to the robot".
2. **ConFlat bolt order.** Ping B's chamber captions say "Star pattern, small steps, until the flanges meet".
   Lesker's ConFlat note says to go around the flange, a little and equally at a time, until the faces meet
   (`factcheck.md` row 12). The narration says "drawn up evenly, a little at a time, until the flanges meet",
   which fits both; the captions and `design/growth/build/ASSEMBLY.md` may want Lesker's wording.
3. **Heater in hydrogen.** HeatWave rates the 102746 button heater at 1200 °C in oxygen and publishes no
   hydrogen rating (`factcheck.md` row 9); POC-302 already asks this. The narration never calls it
   hydrogen-rated.
4. **Lu 2012.** The paper gives the indentation plateau as 0.56 MPa (p. 1553 in the repo's full-text notes); the
   figure's "0.50 to 0.60" is the repo's reading of the noise band in its Fig. 2. The narration says the
   prediction (0.58 MPa) comes "within a few percent" of what Lu and coworkers measured.
5. **Pick temperature.** Ping A's S2 caption says the carrier is cooled to 60 °C or less; the cool-down figure
   says a 45 min run needs the pick at 129 °C. The v3 cut doesn't show that caption.
6. **One carrier (IF-01).** The robot cell's carrier is 60 × 30 × 3 mm with side notches; the growth cell's is
   44 × 32 × 1.6 mm; the indenter seats a 25.4 mm disc. Question 4 on screen asks for the coupon size.
7. **Used parts.** The larger used-parts saving assumes a used UR10e on a new MiR250 (BOM R1 option), not the
   UR12e in the design.

The robot cell clips are ping A's (`design/robotics/cell/`), the build clips ping B's
(`design/build-animations/`), and the close-up and figures ping C's (`media/figures-v3/`). Nothing here is
built, ordered or approved, and no MP4 or WAV is committed.
