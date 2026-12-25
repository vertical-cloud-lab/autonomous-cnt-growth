# Narrated status v4, 2026-12-13

> **Provisional (issue 72, 2026-12-25).** The Bayesian-optimization arms behind this video's twin cards (`twin_numbers.json`) had two faults: runs that had landed stayed pending in the twin's facility (`Policy.inflight()` matched by recipe, not by request), and the acquisition function was scored on a fixed candidate list instead of being optimized. Both are fixed now (the twin's arms in PR 107, the campaign engine behind the stand-ins on 2026-12-25), but most card numbers are not redone: the cell's year-5 best recipe and its 6 of 16 within 5 % need the stand-ins' 5- and 10-year rows, and the log-EI 96 % and 157 % need the engine's grid with the new search (planned for ORC). The exact cards and spoken lines that would change, with year one redone: [`twin/report/out_engine_fix/videos.md`](../../../twin/report/out_engine_fix/videos.md). Status and the full list: [`twin/PROVISIONAL.md`](../../../twin/PROVISIONAL.md).

For Rob Davis and Brian Jensen: where the autonomous CNT forest instrument stands, built from Sterling's 18
timestamped YouTube comments on v3 ([9ttOTTqbNMw](https://www.youtube.com/watch?v=9ttOTTqbNMw), script in
[`../2026-12-12-v3/`](../2026-12-12-v3/)) and from everything the runs on PR 70 produced since.

**Uploads** (unlisted, on the BYU Vertical Cloud Lab channel; the upload token can't edit playlists, so adding
them to "Autonomous CNT growth instrument: design progression" is by hand):

| Version | Video | Length | Notes |
|---|---|---|---|
| first complete v4 | [MpSZt2qkWVc](https://www.youtube.com/watch?v=MpSZt2qkWVc) | 17:58 | 87 beats, 12 chapters; uploaded 05:44 UTC; flicker check and frame checks in [`out/complete/`](out/complete/) |
| final | [Z0ajEvhfwhA](https://www.youtube.com/watch?v=Z0ajEvhfwhA) | 18:20 | 88 beats, 12 chapters; uploaded 05:58 UTC; flicker check, frame checks and by-eye sheets in [`out/final/`](out/final/) |

**From the first complete cut to the final:** child 3's ten-year cost result added to the twin section (one
card and one sentence, 22 s); "faults wait for staffed hours", which Whisper heard as "false wait", now reads
"anything that goes wrong waits for staffed hours"; in the first cut one pair of beats overlapped by a frame,
so from 2:22 the picture ran one frame (20 ms) behind the narration, and its mux dropped the closing card's
last two frames: beats now end exactly where the next begins; the description links the twin animation.

Nothing shown is built, ordered or approved. Every frame carries a REAL, RENDER or SIMULATED tag; the twin
section is also marked PRELIMINARY.

## What changed from v3, comment by comment

| v3 time | Sterling's comment | What v4 does | Where in v4 |
|---|---|---|---|
| 4:40 | The lab tables looked lazy and idealized; tighter spacing, like two long lab benches and a fume hood | Ping F's lab layout: two Uline benches, the fume hood, the growth module and gas cabinet, the charger; every robot trip re-checked on it | chapters "What it is for" and "The lab and the robot" |
| 4:49 | "Annoying flickering", here and elsewhere | Cause found and removed (below); the finished cut passes `check_flicker.py` | whole video |
| 5:24 | More close-ups of things happening | Unboxing, build steps, shop programs, the nine-phase close-up of one run, the coupled heat-up, the evaporator | throughout |
| 5:58 | "13 mm short? Why not fix this?" | The MiR250 now docks as MiR specifies: its pads rest on the charger's contacts, 5.4 mm inside them, 2.4 mm at MiR's ±3 mm docking error | scene 10 |
| 6:45 | Lead with the construction before the simulations and transfers | The parts kit and the chamber build come first, before the lab, the robot and the models | chapters 2 and 3 |
| 7:56 | Parts laid out or unboxed, with vendor, part number and price | Ping G's parts kit: 309 bought lines from 34 vendors, each out of its box with its part number and BOM price | scene 2 |
| 8:31 | Manual steps, stocking, buy versus make, costs by category, person-hours (8 to 5 on weekdays, no holidays), reliability, maintenance, uptime | Ping H's operations model: 200 simulated years, the year line by line, a typical week, costs by category, person-hours split into undergraduate and graduate time | chapter "How many forests a year" |
| 8:55 | A bigger sample hotel; where the samples come from, maybe an autonomous thermal evaporator | 72-pocket hotel (a weekend needs 61); ping I's robot-loaded evaporator concept (e-beam, because a thermal source can't make the alumina film) | scenes 16 and 20 |
| 9:11 | The MLIP work needs a bit more context and motivation | A new card: each way growth can stop and the mark it leaves in this instrument's data, then what the potentials are for and what runs next | scene 22 |
| 9:43 | Threads and labels should be highly accurate | Library parts carry real threads and makers' marks; 54 of 113 vendor-CAD checks pass, up from 32 | scene 3 |
| 9:52 | Fine to build our own indenter, but know the commercial price | Purchase records: commercial nanoindenter $115k to $601k, benchtop tester $12k to $77k; our station $17k to $20k | scene 26 |
| 10:15 | Show each open question on screen for about 5 s, numbered | Eleven numbered question cards, each at least 6 s; listed with their times in the description | scene 28 |
| 10:26 | "It's not about the science needing fewer, it's about what we can realistically do in terms of stock" | The hotel is sized from what a weekend uses (61 pockets, so 72), and the typical week shows who restocks it and when | scene 20 |
| 10:31 | Set up all the tests in parallel | Ping K's plan: flat punch, cyclic loading and bending on foil set up together, 15 weeks from the go-ahead | scene 27 |
| 10:46 | Lithography: flat samples or macro masks instead? | Flat films; a wedge or stripes from the evaporator's aperture edge, no lithography (question 4) | scenes 16 and 28 |
| 10:49 | Optimize coupon size and coupons per run; worried about uneven heating (heater underneath, preheated gas) | Ping J's coupled model: 20 mm spans 60 K, 15 mm 12 K, 10 mm 7.5 K; the preheater changes chemistry, not the coupon's temperature; one 15 mm coupon per carrier, a 10 to 12 mm catalyst square | scenes 11 to 13 and 17 |
| 11:06 | Which NSF division is best, top three, with program managers | Materials Research first, CMMI second, CBET third, program officers on the card (question 10) | scenes 27 and 28 |
| 11:08 | Reduce the floor area; Rob's lab as the default, a tidy room as an option | 27.9 m² against 35.0 m², 20 % less; the tidy room is only 25 mm narrower, because the robot's turning circles set the size | scene 7 |

Also from the request: no deadlines or dates in the narration; numbers given with what they are compared
with; US spelling; a short digital-twin section from issue 72's finished children, preliminary: child 6's year
of the cell against a hand-run furnace (`twin_1`, `twin_2`) and, in the final cut, child 3's ten years priced by
category (`twin_3`: 11 times as many tested forests for 1.7 times the cost, $31 against $205 a tested forest).

## The flicker (v3 at 4:49 and elsewhere)

[`check_flicker.py`](check_flicker.py) looks for a patch of the picture (60 x 60 px at full size) that changes
and then changes back (A-B-A), after collapsing held frames so it works at any frame rate. On v3 it found two
causes:

1. **Ping A's robot renders alternate between two camera framings frame by frame** (the whole view and its
   labels jump back and forth): 4:45 to 5:04 (S1 in CAD and in MuJoCo), 5:20 to 5:24 (S2, up to 131 patches)
   and 5:33 to 5:38 (S3).
2. **v3 resampled every clip to 25 fps**, so the 15 fps robot clips played with an uneven 2-2-1 cadence (1,576 of
   5,692 moving frames repeated), and most build steps were sped up 1.2 to 1.3 times, which drops frames unevenly.

v4 uses ping F's re-rendered robot clips, cuts only their steady-camera spans (their camera swoops between
shots also fail the check), plays every clip at its own speed, and outputs 50 fps: the 25 fps clips show each
frame exactly twice, the 15 fps clips 3-3-4 times. The remaining events the check reports in the build clips
are under 5 patches: nuts and screws flying in, which differ from both neighbors because they moved (checked
by eye at 0:40.56 of the reaction chamber clip).

The check on v4's first build found two more, both fixed before the first upload:

- **The robot-kit summary board in ping G's kit clip** (v4 0:59 to 1:06, 83 pictures, up to 27 patches): the
  translucent MiR250 cover is drawn in a different depth order every frame, so its shading flips back and
  forth. v4 shows one steady frame of the finished board, held, instead of playing that span.
- **A CAM caption on screen for 0.1 s** (v4 3:07): the stage-post clip switched to its "center drill" caption
  just before the cut to the next CAM clip, which opens on the same "face" caption as before. Both CAM clips
  now end before their next change. The same fix moved the switch from the cell stand to the stage post to
  the sentence that names the post.

Clips that are too short for their line hold a steady frame (a still opening or end, or a finished board)
rather than slowing down, so no clip plays at other than 1x; the opening overview had been slowed to 0.72x.

## Files

| File | What it is |
|---|---|
| [`script.md`](script.md) | the narration, by chapter and scene, with each scene's sources |
| [`factcheck.md`](factcheck.md) | the claims checked against outside sources (one corrected: Noda 2007), and the repo records behind each number |
| [`clips.json`](clips.json) | the lab's uploads v4 cuts from (MP4s not committed) |
| [`twin_numbers.json`](twin_numbers.json) | the digital-twin numbers on the twin cards, with their files (child 6 at 364e669, child 3 at bb1cd83) |
| [`fetch_clips.py`](fetch_clips.py) | downloads the clips (through the lab Pi when YouTube refuses the runner) and keeps each clip's own frame rate |
| [`step_titles.py`](step_titles.py) | reads each clip's step titles with OCR, to choose the segments |
| [`check_flicker.py`](check_flicker.py) | the flicker and cadence check every cut must pass |
| [`check_frames.py`](check_frames.py) | every frame at 1080p: size and count, black or blank frames, frozen stretches, audio length; then sheets of every beat's first, middle and last frame for the eye |
| [`cards.py`](cards.py) | the cards (questions, MLIP context, costs, evaporator, twin, feedback), with a layout check |
| [`narrate.py`](narrate.py) | Kokoro `af_heart` narration, one WAV per beat |
| [`build_video.py`](build_video.py) | the cut: shots, timing, 50 fps encode, chapters, contact sheet |
| [`check_narration.py`](check_narration.py) | Whisper round trip of the narration |
| [`upload.py`](upload.py) | unlisted upload with chapters and the numbered questions |
| [`out/`](out/) | per cut ([`complete/`](out/complete/), [`final/`](out/final/)): chapters, timeline, flicker, frame and narration reports; the final's by-eye sheets |
| [`worklog.md`](worklog.md) | what each run did, when, and what it found |

## Rebuild

```bash
python3.12 -m venv /tmp/v4venv && /tmp/v4venv/bin/pip install -r ../2026-12-12-v3/requirements.txt opencv-python-headless yt-dlp
python fetch_clips.py --out work/clips            # through the lab Pi's SOCKS tunnel when YouTube refuses the runner
python narrate.py script.md --out work/audio
python cards.py --out work/cards
python build_video.py --audio work/audio --cards work/cards --clips work/clips --work work --out work/video.mp4 --plan-only
python cards.py --out work/cards --timeline work/timeline.json   # the closing card's example time
python build_video.py --audio work/audio --cards work/cards --clips work/clips --work work --out work/video.mp4
python check_flicker.py work/video.mp4 --timeline work/timeline.json --out work/flicker.json
python check_frames.py work/video.mp4 --timeline work/timeline.json --out work/frames
python check_narration.py --audio work/audio --out work/narration_check.md
```
