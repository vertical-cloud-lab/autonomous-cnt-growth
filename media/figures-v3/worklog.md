# Work log: figures v3

Newest at the top. This folder's own log: ping C was scoped to new files under `media/figures-v3/`, so the
top-level `worklog.md` (shared with pings A and B on the same PR) was not edited.

## 2026-12-12: agent run ([Actions run 48950673355](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48950673355)), PR 70 ping C

- **Asked for:** Sterling's "Ping C" comment on PR 70: replot every figure of the narrated video (PR 65) with the
  doumont-figures skill, each paired with a close-up animation of what is physically happening; plain wording;
  a before/after table; unlisted video IDs for the playlist.
- **Changed:** [`style.py`](style.py) (house style and checks; `save()` refuses a failing figure),
  [`sources.py`](sources.py), 20 figure scripts in [`figs/`](figs/) with their PNG and JSON in [`out/`](out/) and
  data in [`data/`](data/), [`compare.py`](compare.py) with [`before/`](before/) and [`compare/`](compare/),
  [`growth_closeup/closeup.py`](growth_closeup/closeup.py) and its clips, [`README.md`](README.md). Commits on
  `claude/video-v3`: 7f201e5, 299715d, 64bc9a6, 777b1c5, 745d7c6, 40414da, 2eedc2b, 1bbf053, b914258 and
  9eec48c (the close-up's clips).
- **Found:** the recount differs from the video in places, each listed in the README's table and its list for the
  next cut. The main ones: CAD fidelity is 32 of 113 parts (the video said 31 of 112; PR 62 added a part); the
  runs-per-day chart drew REQ-310 at 32 runs a day, which REQ-310 does not say; the $1.4M line is NSF's point for
  asking about regional or national impact, not a limit; the narration's preheater window (770 to 810 °C) is a
  different comparison from its figure's (744 to 792 °C); the indent comes 49.5 min after growth, not "minutes
  later"; the thermal README's 809 °C under the carrier is 805.6 °C in the re-run field (the CalculiX re-run
  matched the committed case byte for byte). The animation also shows a design gap: the growth cell's 44 × 32 mm
  carrier with a 20 mm coupon does not fit the at-line station's 8 mm chip on a kinematic disc.
- **Decided (working):** title each figure with its message as a sentence with its numbers; draw requirements as
  labeled lines; tag each figure REAL, RENDER or SIMULATED; keep the old figures' wording out of the new ones
  where the recount does not support it. In the close-up, follow the thermal model's 950 °C case (the only one
  with a simulated heat-up and cool-down) and the in-situ design's illustrative growth curve, and say so on screen.
  Leave out the residence chart's 649 sccm bar, which measured a different quantity.
- **Unsure / blocked:** the growth curve in the close-up is illustrative, not BYU data; the thermal and flow
  models are not validated. The video IDs cannot be put into the playlist from here (the upload token has no
  playlist scope); Sterling adds them. The close-up went up unlisted as `Tlc5su6YeC0`.
- **Next:** ping D uses the clips and replots in the next cut and fixes the narration lines the README lists;
  ping A decides how a forest moves from the growth carrier to the at-line specimen mount.
- **Time:** agent about 2.5 h on replots, recounts, the close-up and its renders; person hands-on 0 h.
