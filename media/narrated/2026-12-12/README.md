# Narrated status video, 2026-12-12 (issue 63)

> **Superseded; kept as the record of v2.** Later cuts rebuilt this one: v3 in
> [`../2026-12-12-v3/`](../2026-12-12-v3/), v4 in [`../2026-12-13-v4/`](../2026-12-13-v4/) and the current v5 in
> [`../2026-12-16-v5/`](../2026-12-16-v5/). The v2 outreach draft
> ([`outreach/2026-12-12-narrated-status-rob-brian.txt`](../../../outreach/2026-12-12-narrated-status-rob-brian.txt)) is
> likewise kept only as a record. (Merged at the 2026-12-18 integration.)

A walkthrough of where the autonomous CNT growth instrument stands, narrated for Rob Davis and
Brian Jensen. Every image in it is a render, a simulation or published data: nothing is built,
ordered or approved, and most numbers are agent-proposed. The videos are on the lab's YouTube
channel; no MP4 or audio is committed here.

| Cut | Video | Length | Notes |
|---|---|---|---|
| First cut | [7Iej98dSxaM](https://www.youtube.com/watch?v=7Iej98dSxaM) (unlisted) | 6:07 | Made in about 45 minutes so a link existed early; assembly clips from PR 46's 720p render with its BOM tables |
| Revised | [kiKcnP2ZDz8](https://www.youtube.com/watch?v=kiKcnP2ZDz8) (unlisted) | 6:00 | Assembly shots re-filmed at 1080p with no text on the frame; three new charts (the substrate's offset below the heater thermocouple, preheat residence against the 1 s target, the cool-down with its pick points); the first cut's residence sentence compared the heated-zone time at today's flow with the near-set-point time at the top flow, now fixed; scene 10 adds the hot pick near 130 °C and the stage heater supply growing from 10 to 20 A; each shot carries its own tag |

Chapters for each cut: [`chapters.md`](chapters.md).

![One frame from the middle of each scene of the revised cut](contact_sheet.jpg)

One frame from the middle of each of the 20 scenes of the revised cut ([`contact_sheet.jpg`](contact_sheet.jpg)).

## Files

| File | What |
|---|---|
| [`script.md`](script.md) | One paragraph of narration per scene, with its visual, on-screen title, tag and sources. The single source of the narration |
| [`narrate.py`](narrate.py) | Kokoro TTS (82M, voice `af_heart`), one WAV per scene, with each scene's length in `durations.json` |
| [`check_narration.py`](check_narration.py) | Round trip: transcribes each WAV with faster-whisper and diffs it against the script, to catch mispronounced words |
| [`charts.py`](charts.py) | The large-text charts (48 px labels, Okabe-Ito palette), each number with its source in `DATA` |
| [`build_video.py`](build_video.py) | Fetches every visual from git at a pinned commit, lays each shot under its title (64 px) and tag (48 px), gives each scene exactly its narration's length, joins the scenes and lays the narration under them; writes the chapter list |
| [`assembly_1080.py`](assembly_1080.py) | Re-films chosen assembly steps at 1920 x 1080 with issue 41's planned cameras, see-through parts and section cuts, without text on the frame (PR 46's script, patched on a copy at run time) |
| [`sources.py`](sources.py), [`SOURCES.md`](SOURCES.md) | Every shot, the tag it carries on screen and the commit and file it came from, generated from the builder's tables |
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
fetched. `work/` is scratch and is not committed.

The 1080p assembly shots (`work/asm1080/*.mp4`) need the cad-and-visualization skill's CadQuery venv
(`/tmp/cadvenv`) and a worktree of PR 46's branch at 5922f58. The first run does the motion check
(about 18 minutes) and caches it in `/tmp/assembly_check.json`; the others reuse it. Each run takes
roughly 2 s a frame at 1080p on the runner:

```bash
git worktree add --detach /tmp/pr46 5922f58
R=$PWD; mkdir -p work/asm1080
film() {  # film <name> <animate_assembly.py arguments>
  (cd /tmp/pr46 && CNT_VENDOR_CAD=off xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python \
    "$R/assembly_1080.py" --tree /tmp/pr46 --out "/tmp/asm_$1" -- "${@:2}") &&
  cp "/tmp/asm_$1/assembly.mp4" "work/asm1080/$1.mp4"
}
film a8 --steps 8 --parts A
film a15 --steps 15 --parts A --reuse-check
film b --parts B --reuse-check
film c --parts C --reuse-check
```

Two runs at once need separate worktrees: each writes its patched copy of the script into its tree
and deletes it at the end.

## Checks

- Narration: Whisper `small.en` round trip on every scene; the first pass found four misheard
  phrases ("mass during" heard as "mastering", "at-line" as "outline", "bought" as "bot", and a
  dropped "chemistry"), which were reworded and re-checked.
- Script: `cringe-filter lint --context any` on the narration, 0 findings; US spelling.
- Frames: a contact sheet of two frames per scene was checked by eye before each upload.
- Sync: each scene's video is cut to the frame from its WAV's length, and the joined video and
  narration lengths agree to within a frame.
