# Narrated status v5, 2026-12-16

> **Provisional (issue 72, 2026-12-25).** The Bayesian-optimization arms behind this video's twin cards (`twin_numbers.json`) had two faults: runs that had landed stayed pending in the twin's facility (`Policy.inflight()` matched by recipe, not by request), and the acquisition function was scored on a fixed candidate list instead of being optimized. Both are fixed now (the twin's arms in PR 107, the campaign engine behind the stand-ins on 2026-12-25), but most card numbers are not redone: the cell's year-5 best recipe and its 6 of 16 within 5 % need the stand-ins' 5- and 10-year rows, and the log-EI 96 % and 157 % need the engine's grid with the new search (planned for ORC). The exact cards and spoken lines that would change, with year one redone: [`twin/report/out_engine_fix/videos.md`](../../../twin/report/out_engine_fix/videos.md). Status and the full list: [`twin/PROVISIONAL.md`](../../../twin/PROVISIONAL.md).

For Rob Davis and Brian Jensen: where the autonomous CNT forest instrument stands, built from v4
([Z0ajEvhfwhA](https://www.youtube.com/watch?v=Z0ajEvhfwhA), script in [`../2026-12-13-v4/`](../2026-12-13-v4/)) and
from the three hand-offs on issue 84 that acted on the comments on v4:

- **Video fixes** (child 3, PR 85, `claude/v4-video-fixes` at dc3d76f): `media/narrated/v5-handoff/V5-HANDOFF.md`
  and `clips.json`, MP4s on the pre-release `v5-handoff-clips-2026-12-15`.
- **Mechanical fixes** (child 2, PR 86, `claude/v4-mechanical-fixes` at 9891533):
  `design/v4-mechanical-fixes/V5-HANDOFF.md`.
- **Hot wall against cold wall** (child 1, PR 87, `claude/hot-vs-cold-wall` at 232e6a8):
  `design/growth/options/V5-HANDOFF.md`.

No branch is merged here: `build_video.py` reads child 1's and child 2's committed clips and figures at those
commits with `git show`, and `fetch_clips.py` gets the uploads and release assets.

**Uploads** (unlisted, on the BYU Vertical Cloud Lab channel; adding them to the "design progression" playlist is
by hand, since the upload token can't edit playlists):

| Version | Video | Length | Notes |
|---|---|---|---|
| first complete v5 | [ji1BwoavwBE](https://www.youtube.com/watch?v=ji1BwoavwBE) | 25:52 | 113 beats, 14 chapters; uploaded 01:38 UTC; flicker check (63 small events, none failing), frame checks, Whisper round trip and by-eye sheets in [`out/complete/`](out/complete/). One line at 6:38 is wrong (the transfer-arm study is from the same group as Robofurnace, not another); the final corrects it |
| final | [b2hv5sJhPR4](https://www.youtube.com/watch?v=b2hv5sJhPR4) | 26:13 | 115 beats, 14 chapters; uploaded 02:10 UTC; flicker check (64 small events, none failing), frame checks, Whisper round trip and by-eye sheets in [`out/final/`](out/final/); what changed from the complete cut is below |

Nothing shown is built, ordered or approved. Every frame carries a REAL, RENDER or SIMULATED tag (the plan
cards say PLAN, the questions OPEN QUESTION). DEC-340, the hot-wall baseline, is agent-proposed; DEC-301 is Rob's
and Sterling's to settle, and the video says so.

## What changed from v4, comment by comment

Times are the final's (b2hv5sJhPR4), from [`out/final/timeline.json`](out/final/timeline.json).

| v4 time | Comment | What v5 does | Where in v5 |
|---|---|---|---|
| 2:14 | **Rob:** "I'm concerned about having a cold wall reactor … Cold wall reactors are pretty tricky compared to hot wall furnaces." | Answered in the opening and in its own chapter right after the chamber build. The closest published copy of our cell (Guzmán de Villoria 2009) grew sparse forests heated from below only; cold-wall reactors that worked preheated the gas at 775 to 1,120 °C (ours: 750 °C, 0.88 s). So v5 presents option C, a hot-wall tube with camera slots and a robot-loaded load lock, as the proposed baseline (DEC-340, agent-proposed), and the cell heated from both sides (option B) as the challenger; the extended POC-301 and POC-IS-01's stage T in Rob's tube furnace decide, with the rule set before the tests. DEC-301 is Rob's and Sterling's call. In that chapter, child 3's hot-wall preheater overlay shows how option C runs (the gas 4.2 s in the preheater against 0.88 s; over-cracking at 850 °C and above), and a card shows how much less run-to-run scatter one group saw with an automated furnace and with a transfer arm. The coupled model's comparison follows each of ping J's figures (15 mm coupon: A 12.1 K, B 33.6 K, C 1.9 K; windows; the gas's history), C's camera path follows the side viewport, its cycle time the cool-down, and questions 12 to 16 ask Rob what the study asks | 0:25 (opening card), 5:27 to 8:23 (chapter; option C's preheater 6:34, the scatter 7:10), 12:43, 13:31, 14:02, 15:00, 15:58, 25:29 to 26:01 |
| 0:53 | "Funny to see a MiR 250 coming out of a cardboard box. Would be a crate on a pallet." | Child 3's kit: the robot comes assembled on a pallet inside stacked pallet collars (Enabled Robotics' unboxing video), the MTI furnace in a crate on a pallet; the robot kit's summary board now plays (v4 held a still to avoid flicker) | 1:03, 1:18 |
| 1:33 | "You should be showing the machining with OpenCAM or similar software, similar to the custom LPBF machining visualizations." | Child 3's CAM clips: ping E's FreeCAD 1.0.2 CAM G-code cut on a voxel model of the stock, setup by setup, as in digital-alloy-lab's LPBF chapter: the cell stand where the stands first appear, then the stage post and the purge spacer. The clip still cuts the stand's first, round cradle, and the narration says so; the V-groove is the next shot | 1:59, 8:23, 8:36 |
| 1:58 | "Is this going to be fairly stable resting on it? … so that we don't overconstrain the system, potentially cracking a quartz tube" | Child 2's supports: a V-groove in each stand and four jack screws 0.15 mm off the bottom flange hold the cross once in each of its 6 directions; the roll chart shows why (the gate valve's 13.5 N m against 3.8 N m of friction on round cradles); the quartz tube is centered by feeler gauge and sees 2.1 MPa against 6.8 allowed; a spring hold-down keeps the inlet stand seated against the bellows' 77 N | 2:13 to 2:52, 4:21, 4:53 |
| 2:15 | "For the cooling water and copper coils, it doesn't look like these are actually connected to each other or connected to a source or sink." | Child 2's circuit: one copper tube with no joints on the cross, a flow switch under the deck on the heater's hardware interlock, hoses to a 400 W chiller on the floor; the load chart (235 W designed, 628 W hand upper bound) | 3:25, 3:51 |
| 2:21 | "That pneumatic gate valve being added would certainly tip it over if not supported by hand by someone." | Child 2's order: a rest carries the 5 kg valve while its four clamps go on, then slides out | 4:06 |
| 2:21 | (Sterling's request) the preheater's role where the tube furnace first appears | Child 3's overlay: the MTI furnace preheats the gas so it reaches the catalyst partly broken down, as in a hot-wall furnace, while the coupon keeps its own heater; acetylene at the catalyst 29 to 576 ppm in ping J's model; option C's version (child 3's hot-wall overlay) plays in Rob's chapter | 4:36, 6:34 |
| 4:26 | "Would be great if we could get the dimensions of the potential installation locations." | Child 2's site plan and checklist: the plan assumes a 6.0 × 4.65 m room, the chiller's gap is 97 mm short, 48 items per room for Facilities (`design/lab-layout/site-requirements.md`, a draft for Sterling to send); question 11 now points to it | 10:19, 25:23 |
| 4:59 | "These kinds of pick and place workflows could really use a step where it zooms in and then zooms back out for the cross module transfer." | Child 3's zooms: every grip and place in S1 (CAD and MuJoCo), S2 and S3 zooms in, holds 0.5 s past the event and zooms back out on one camera path; each span plays out in full | 10:39 to 11:44 |

Also changed: the opening now says this is the fifth update; the parts list and request read child 2's roll-up
(the chiller and supports add about $3.4k: $304k to $475k), and option C's parts are given (+$12k to +$43k,
mostly quote placeholders, about twice the bench length); the forests-a-year chapter says the tube's shorter runs
haven't been through the operations model yet. The other v4 lines are unchanged.

## From the complete cut to the final

The complete cut went up first, as asked; the final fixes what its checks, a second look at the sources and the
Whisper round trip found:

- **Corrected:** the complete cut (6:38) said a magnetic transfer arm cut "another group's" spread in forest height.
  Crossref's author lists show that Robofurnace, the manual study it is compared with, and the transfer-arm study all
  come from A. John Hart's group (Michigan, MIT), and the arm was compared with a sample left in the furnace, not with
  loading by hand. The final says "in one group" and shows both comparisons on a card (`c_scatter`, REAL, with the
  separate-study note). The card also replaces an 11 s hold on the end of the loading clip.
- **Added:** child 3's hot-wall preheater overlay (gmJlwYDGlGQ), which the hand-off offers "where v5 presents option
  C" and which the complete cut fetched but did not use. It now plays in Rob's chapter right after option C's
  overview (`c_gas`, up to its fade into the same still). The over-cracking limit is said as the model found it, at
  850 °C and above; the complete cut said "above 750".
- **Heard wrong:** Whisper found no mispronounced words, but "Ours runs at 750" came back as "Hours runs", so the
  final says "Our preheater runs at 750". The round trip also caught one of the final's own rewordings before it
  went in: "fed in directly" came back as "fed indirectly", the opposite, so the final says "fed straight in".
- **Doumont:** six lines no longer read their figure's title aloud (`cw_evidence`, `cw_preheat`, `preheater`,
  `poc_tests`, `poc_rule`, `chem_preheat`); `poc_tests` is split into a first and a second test.
- **Lint** (cringe-filter, tutorial context, 12 findings down to 3, none an error): the "X is what" cleft and "worse,
  not better" are gone, "in today's cell" is "in the cell as drawn", and three question lines no longer repeat
  earlier lines word for word. The three left are the length, the evaporator's "71 minutes in the model" (a real
  figure) and the opening's "This is the fifth status update".
- **Smaller:** the parts kit is "last week's list" (it predates the chiller and supports the cost chapter includes);
  Rob's card and the description point to the chapter's start as the chapter list gives it (rounded down).

## Files

| File | What it is |
|---|---|
| [`script.md`](script.md) | the narration, by chapter and scene, with each scene's sources |
| [`factcheck.md`](factcheck.md) | the new numbers recounted from the hand-offs' records, and the outside claims checked again (three lines corrected before the complete cut, two after it) |
| [`clips.json`](clips.json) | the uploads and release assets v5 cuts from (MP4s not committed) |
| [`fetch_clips.py`](fetch_clips.py) | downloads the clips (through the lab Pi when YouTube refuses the runner) and reads the release assets |
| [`build_video.py`](build_video.py) | the cut: shots, timing, 50 fps encode, chapters, contact sheet; `br:` sources read hand-off files at pinned commits |
| [`cards.py`](cards.py) | v4's cards plus Rob's comment, the evidence, the preheats, the run-to-run scatter (final), the two tests, the decision rule and questions 12 to 16, with a layout check |
| [`narrate.py`](narrate.py) | Kokoro `af_heart` narration, one WAV per beat |
| [`check_flicker.py`](check_flicker.py), [`check_frames.py`](check_frames.py), [`check_narration.py`](check_narration.py) | v4's checks, unchanged: flicker and cadence, every frame at 1080p, the Whisper round trip |
| [`upload.py`](upload.py) | unlisted upload with chapters and the numbered questions |
| [`twin_numbers.json`](twin_numbers.json) | v4's digital-twin numbers, unchanged |
| [`out/`](out/) | per cut: chapters, timeline, flicker, frame and narration reports, by-eye sheets |
| [`worklog.md`](worklog.md) | what this run did, when, and what it found |

## Rebuild

```bash
python3.12 -m venv /tmp/v5venv && /tmp/v5venv/bin/pip install -r ../2026-12-12-v3/requirements.txt opencv-python-headless yt-dlp
gh release download v5-handoff-clips-2026-12-15 -R vertical-cloud-lab/autonomous-cnt-growth -D work/release
python fetch_clips.py --raw work/raw --release work/release --out work/clips --proxy socks5://127.0.0.1:1080
python narrate.py script.md --out work/audio
python cards.py --out work/cards
python build_video.py --audio work/audio --cards work/cards --clips work/clips --work work --out work/video.mp4 --plan-only
python cards.py --out work/cards --timeline work/timeline.json   # the opening card's answer time, the closing card's example
python build_video.py --audio work/audio --cards work/cards --clips work/clips --work work --out work/video.mp4
python check_flicker.py work/video.mp4 --timeline work/timeline.json --out work/flicker.json
python check_frames.py work/video.mp4 --timeline work/timeline.json --out work/frames
python check_narration.py --audio work/audio --out work/narration_check.md
```

`build_video.py` needs the hand-off commits (232e6a8, 9891533) in the clone: `git fetch origin claude/hot-vs-cold-wall
claude/v4-mechanical-fixes`.
