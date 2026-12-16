# Work log: narrated status v5

Run started 00:51 UTC on 2026-12-16 (job 49687279327), from Sterling's request on issue 84 for a v5 that answers
Rob's cold-wall comment on v4 (2:14) and Sterling's seven notes, from the three hand-offs on that issue. Worktree
`/home/runner/work/wt-v5` on the local branch `v5-video-local`, from `origin/claude/video-v3` at 81bb6a0, pushed as
`claude/v5-video`.

## 2026-12-16

- **00:52 to 01:00, reading.** The three hand-offs (child 3's `V5-HANDOFF.md` and `clips.json`, child 2's and
  child 1's `V5-HANDOFF.md`), v4's README, script, build tools and work log, the Edison synthesis on cold and hot
  walls, and the doumont-figures skill. Copied v4's tools into this folder.
- **01:00 to 01:20, clips, script and cards.** Fetched v4's 14 remaining sources and child 2's five uploads through the
  lab Pi's SOCKS tunnel (exit network: Brigham Young University; three got HTTP 403 on the first pass and came through
  on a one-at-a-time retry), and child 3's 16 release assets from GitHub (sha256 match the hand-off's table). Child 1's
  clips and stills, and child 2's figures, are read at their pinned commits (232e6a8, 9891533) with `git show`
  (`br:` sources in `build_video.py`), so no branch is merged. Script: v4's order and lines, Rob's answer in the
  opening and in its own chapter right after the chamber build, every hand-off clip at its v4 time, questions 12 to
  16 from the cold- versus hot-wall study. New cards: Rob's comment, the closest published copy of the cell, the
  preheats that worked against ours, the two tests and the decision rule. The cost cards read `bom/cost.md` at
  9891533 (with the chiller and supports: $303,549 to $475,050).
- **01:00 to 01:20, narration.** Kokoro `af_heart`, split across two processes to use all four cores (scenes 1 to 15
  and 16 to 30; the first was stopped by its exact PID after scene 15 and the two folders merged from the WAVs on
  disk). 113 beats. Four figure lines were reworded so the narrator no longer reads the figure's title
  (`cooling_load`, `hf_coupons`, `hf_window`, `hf_gas`, `cycle_time`), and only those beats were voiced again.
- **01:05 to 01:20, fact check.** A helper checked 13 outside claims against the papers and makers' pages
  (`factcheck.md`). Three lines changed: the transfer-arm study (Li 2016) had no moisture control, so `c_loading`
  now credits the magnetic arm alone, and says "spread" (the paper's standard deviation); Robofurnace's 15 % and its
  group's manual 31 % come from separate studies, so the line says "the same group's manual runs"; de Villoria's
  gas also held helium, and its authors note their tube recipe had years of tuning behind it, which the card and
  the line now say. The robot's crate is credited to Enabled Robotics' unboxing video (child 3's `packaging.md`),
  the one source that shows it. Not in the narration, for the records' owners: Laird Thermal Systems is now Tark
  Thermal Solutions, and the NRC400's 400 W is with Boost Mode on at 20 °C ambient (348 W without); the Gems FS-380
  is a piston flow switch; Momentive recommends 6.8 MPa for fused quartz directly, rather than as a stated safety
  factor on 48 MPa.
- **01:20 to 01:38, the complete cut.** `build_video.py` rendered the 113 beats in 12 minutes (four cores): 25:52 at
  50 fps, 14 chapters. Flicker check: 63 A-B-A events, all small (at most 4 blocks; the threshold for a fail is
  5), none failing. Frame checks: 77,602 frames at 1920 x 1080 as planned, audio and video both 1,552.04 s, no
  black or blank frames, no frozen stretch past its beat. The five by-eye sheets (first, middle and last frame of
  every beat) show every frame whole. Holds over 3 s, where a clip ends before its line: `c_loading` 11.2 s,
  `preheater` and `hf_gas` 8.3 s, `hf_coupons` 7.7 s, `hf_window` 7.1 s, `site` 6.1 s, `c4` 5.9 s, `c7` 5.5 s,
  and five more between 3.1 and 4.7 s. The upload text now gives v5's own times for each v4 note (computed from
  the cut's timeline) instead of v4's. Uploaded unlisted at 01:38 UTC: `ji1BwoavwBE`. Outputs in `out/complete/`.
- **Lint of the narration** (cringe-filter, tutorial context): no errors; warnings on one "X is what" cleft
  (`supports_roll`), one "worse, not better" (`hf_coupons`), "in today's cell" twice, one 43-word sentence
  (`poc_tests`), and question lines that repeat earlier lines word for word. For the final.
- **01:38 to 01:47, the Whisper round trip** (`small.en`, int8, beam 5) on all 113 beats: 227 of 3,822 words in
  differing spans, nearly all number formats ("$50000" for "50 thousand dollars") and possessives. No word needed a
  spoken form. Two flagged words were checked again with `medium.en`, which heard them right: "acetylene"
  (small.en: "a settling") and "Noda's" ("notice"). Report: `out/complete/narration_check.md`.
- **01:40 to 01:55, a second look at the sources, for the final.** Crossref's author lists for the three papers
  behind the scatter line (Oliver 2013 in Rev. Sci. Instrum. and in ACS Nano, Li 2016) show all three are from A.
  John Hart's group, and Li 2016's abstract (Semantic Scholar) compares the transfer arm with a sample left in the
  furnace throughout. The complete cut's "another group's spread" at 6:38 was wrong. The final splits the line:
  `c_loading` keeps the loading, and a new REAL card, `c_scatter`, shows both comparisons (CV 15 % in 26 automated
  runs against 31 % in the group's separate 70-run manual study; standard deviation 0.04 mm with the arm against
  0.17 mm left in the furnace), which also replaces the loading clip's 11 s hold. `factcheck.md` has the row.
- **Child 3's hot-wall preheater overlay** (gmJlwYDGlGQ) had been fetched and listed in the description's sources
  but not cut in. Its hand-off offers it "where v5 presents option C", so the final plays it as `c_gas` right after
  option C's overview, 0 to 17.96 s (its picture changes at 6.0, 9.0, 12.5 and 15.4 s and fades to the option C
  still at 18.0 s; the narration follows those changes). RISK-349 has the model at 750, 850 and 950 °C only, so the
  over-cracking limit is now said as "850 degrees and above" (the complete cut's `hf_gas` said "above 750"), and
  `hf_gas` now says how to read its curves instead of repeating the numbers.
- **Lines a listener could mishear,** from the round trip: "Ours runs at 750" came back as "Hours runs", and the
  first rewording, "fed in directly", came back as "fed indirectly", the opposite meaning; the final says "Our
  preheater runs at 750" and "fed straight in". Six lines that read their figure's title aloud were reworded
  (`cw_evidence`, `cw_preheat`, `preheater`, `poc_tests`, `poc_rule`, `chem_preheat`). Lint: 12 findings down to 3
  (the length, a real "71 minutes in the model", and the opening's "This is").
- **01:55 to 02:10, the final.** 20 beats voiced again: 2 new, 17 reworded, and 1 only renamed by the new beats
  (Kokoro gave it the same length to the sample); each new or reworded one checked with Whisper. Cards against the planned
  timeline: Rob's card points to 5:27, the chapter's start as the chapter list gives it. Build 115 beats, 26:13.
  Flicker check: 64 events, all small, none failing. Frame checks: 78,681 frames at 1920 x 1080, audio and video
  both 1,573.62 s, no black, blank or frozen frames. By-eye sheets: every frame whole. The description gives the
  final's own times for each v4 note, and a line saying the final replaces the complete cut and why; trimmed to
  4,772 characters. Uploaded unlisted at 02:10 UTC: `b2hv5sJhPR4`. Outputs in `out/final/`.

