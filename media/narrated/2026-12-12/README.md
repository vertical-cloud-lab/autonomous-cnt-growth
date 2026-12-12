# Narrated status video, 2026-12-12 (issue 63)

A walkthrough of where the autonomous CNT growth instrument stands, narrated for Rob Davis and
Brian Jensen. Every image in it is a render, a simulation or published data: nothing is built,
ordered or approved, and most numbers are agent-proposed. The videos are on the lab's YouTube
channel; no MP4 or audio is committed here.

| Cut | Video | Length | Notes |
|---|---|---|---|
| First cut | [7Iej98dSxaM](https://www.youtube.com/watch?v=7Iej98dSxaM) (unlisted) | 6:07 | Made in about 45 minutes so a link existed early; assembly clips from PR 46's 720p render with its BOM tables |
| Revised | VIDEO_V2 | LENGTH_V2 | REVISED_NOTES |

Chapters for each cut: [`chapters.md`](chapters.md).

## Files

| File | What |
|---|---|
| [`script.md`](script.md) | One paragraph of narration per scene, with its visual, on-screen title, tag and sources. The single source of the narration |
| [`narrate.py`](narrate.py) | Kokoro TTS (82M, voice `af_heart`), one WAV per scene, with each scene's length in `durations.json` |
| [`check_narration.py`](check_narration.py) | Round trip: transcribes each WAV with faster-whisper and diffs it against the script, to catch mispronounced words |
| [`charts.py`](charts.py) | The large-text charts (48 px labels, Okabe-Ito palette), each number with its source in `DATA` |
| [`build_video.py`](build_video.py) | Fetches every visual from git at a pinned commit, lays each shot under its title (64 px) and tag (48 px), gives each scene exactly its narration's length, joins the scenes and lays the narration under them; writes the chapter list |
| [`assembly_1080.py`](assembly_1080.py) | Re-films chosen assembly steps at 1920 x 1080 with issue 41's planned cameras, see-through parts and section cuts, without text on the frame (PR 46's script, patched on a copy at run time) |
| [`upload.py`](upload.py) | Uploads unlisted with the chapters in the description (the upload token can't edit or delete afterward) |

## Rebuild

```bash
# Kokoro and the builder (Python 3.12; the runner's default 3.14 has no wheels for torch here)
python3.12 -m venv /tmp/ttsvenv
/tmp/ttsvenv/bin/pip install torch --index-url https://download.pytorch.org/whl/cpu
/tmp/ttsvenv/bin/pip install "kokoro>=0.9.4" soundfile numpy pillow matplotlib faster-whisper
sudo apt-get install -y espeak-ng ffmpeg fonts-liberation
cd media/narrated/2026-12-12
/tmp/ttsvenv/bin/python narrate.py script.md --out work/audio --speed 1.08
/tmp/ttsvenv/bin/python check_narration.py --audio work/audio --out work/narration_check.md
/tmp/ttsvenv/bin/python charts.py --out work/charts
/tmp/ttsvenv/bin/python build_video.py --audio work/audio --charts work/charts --work work --out work/video.mp4
```

`build_video.py` reads the visuals with `git show` at the commits named in its `ASSETS` table
(main at 09c3963, PR 42's branch at 7820f96, PR 46's outputs at 4a87ace), so those commits must be
fetched. The 1080p assembly shots need the cad-and-visualization skill's CadQuery venv and a
checkout of PR 46's branch; see `assembly_1080.py`'s docstring. `work/` is scratch and is not
committed.

## Checks

- Narration: Whisper `small.en` round trip on every scene; the first pass found four misheard
  phrases ("mass during" heard as "mastering", "at-line" as "outline", "bought" as "bot", and a
  dropped "chemistry"), which were reworded and re-checked.
- Script: `cringe-filter lint --context any` on the narration, 0 findings; US spelling.
- Frames: a contact sheet of two frames per scene was checked by eye before each upload.
- Sync: each scene's video is cut to the frame from its WAV's length, and the joined video and
  narration lengths agree to within a frame.
