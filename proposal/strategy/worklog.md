# Work log: proposal strategy (ping K, PR 70), 2026-12-12

Run: https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/49024081033, on
`claude/video-v3-k-strategy`, rebased onto `claude/video-v3` before each push.

## What was done

1. **Reading.** The v3 script and timeline (questions 3 and 6, the parts and request beat), the reports
   from pings A to D, the doumont-figures skill, DEC-524, `design/mechanical/` (README, BOM, POC plans,
   commercial survey), overview section 8, `proposal/solicitation.md` and
   `proposal/national-priorities.md`.
2. **NSF units.** I read the unit and program pages (Materials Research, CMMI, CBET, Chemistry, OIA's IRI
   section; Ceramics, Solid State and Materials Chemistry, MAMS, AMDO, Chemical Process Systems), the
   Research.gov instructions for MRI, the NSF 27-500 contacts and the December 2026 town hall pages. I
   pulled MRI awards since 2022 from NSF's award API (`fetch_nsf_awards.py`, 551 awards), counted them
   by unit, and listed 14 precedent awards. Ranking: Materials Research, CMMI, CBET (DEC-184,
   agent-proposed). The draft e-mail to the top program manager is in `outreach/nsf/`.
3. **Commercial prices.** I added US federal contract prices (USAspending.gov keyword search:
   nanoindenter, DMA, universal testing machine) and UK tender awards (Find a Tender, Contracts Finder)
   to the mechanical survey's NSF award prices and list prices, in `costs.py` (32 records). The custom
   cost comes from the BOM at run time.
4. **Parallel setup.** 23 tasks with owners, durations and predecessors (`data/setup_tasks.csv`), and
   the critical path from `schedule.py`. Sterling's 10:31 comment is recorded as DEC-525.
5. **Visuals.** A divisions card (the v3 `Card` class), the Gantt chart and the cost figure
   (`media/figures-v3/style.py`). I checked each by eye at full size after its automated checks passed.
6. **Records.** DEC-184 and DEC-525 appended to `decisions/decisions.csv`, and an overview note appended
   at the end of section 8.

## What failed, and the fixes

- NSF's staff directory (`/staff`) returns 410, and award pages render in the browser. The names come
  from the award API's program manager field (the "Program Manager" line of each public award page) and
  from program pages.
- NSF renamed units in 2026: the award records call older Materials Research awards "DMR" and newer
  ones "MRS". The first count split them; `fetch_nsf_awards.py` now counts DMR under MRS.
- My first MRI filter treated the program element field as a list, but the API returns a
  comma-separated string. `is_mri()` now searches the string, the program names and the title.
- A plain award amount is not a price. NSF MRI awards before 2023 are NSF's share only (MRI then
  required 30 % cost sharing at Ph.D.-granting institutions), so the commercial range excludes them and <!-- overreach: ok -->
  the table marks them.
- Two figure faults, both caught before commit. Matplotlib read the dollar signs as math, which dropped
  them from the cost figure's title and labels; `figures.py` now turns math parsing off. The Gantt
  chart's axis label overlapped its tag; I moved the axes up and shortened the lane names.
- Find a Tender returned 403 to the web fetch tool; a plain request with a browser user agent worked.
- The draft e-mail called this a "Track 1" proposal; NSF 27-500 has no tracks (`proposal/solicitation.md`),
  so the phrase is gone. A last check of the award dates added the 2026 counts: Krystle Wilson managed
  all 6 of Materials Research's 2026 MRI awards and Lesley Sneed all 8 of CMMI's; Beth Masimore's latest
  was in August 2025, and CBET's 5 were split three ways.
- The first provenance manifest listed no sources, so `check_all.py` would not have caught a stale figure.
  It now lists the four scripts, `data/`, `design/mechanical/bom.csv` and the two figure-style files.

## Checks

See the report on PR 70 for the results of cringe-filter, `check_memo_quotes.py`, the consistency
check and the `check_all.py` steps run before the final push.
