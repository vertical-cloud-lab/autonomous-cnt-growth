# Hand-off to the v4 video re-cut: proposal strategy

Three stills are ready to cut in; this run made no clips and uploaded nothing. Each still is a whole
1920 × 1080 frame and passed the v3 checks (a title of at most 19 words at 64 px, all other text at least
48 px, nothing within 40 px of the edge, no overlapping text, a REAL, RENDER or SIMULATED tag). Each
figure's JSON next to it lists its sources and every number on it.

| Still | Shows | Tag | Where it fits in v4 | Time on screen |
|---|---|---|---|---|
| [`out/divisions_card.png`](out/divisions_card.png) | The three NSF managing units, ranked, with the MRI program managers on their recent awards | REAL | Question 6 ("the NSF division that would manage it"; v3 at 11:06) | 8 to 10 s |
| [`out/setup_gantt.png`](out/setup_gantt.png) | All three at-line tests set up in parallel: 15 weeks, critical path in blue | SIMULATED (a plan) | Question 3 ("the indenter can run all three tests"; v3 at 10:31) | 8 to 10 s |
| [`out/indenter_cost.png`](out/indenter_cost.png) | What commercial instruments cost against the custom station, one dot per purchase | REAL | The parts and request beat (v3 at 9:52) | 8 to 10 s |

## Numbers for the narration, with their sources

| Number | Value | Source |
|---|---|---|
| Recommended managing units | Materials Research first, CMMI second, CBET third (agent-proposed, DEC-184) | [`divisions.md`](divisions.md) |
| Science questions by unit | 9 of 21 growth-to-structure, 10 of 21 mechanics, 2 of 21 reactor | [`divisions.md`](divisions.md), from `requirements/questions.yaml` |
| MRI program managers on recent awards | Krystle Wilson and Beth Masimore; Lesley Sneed; Fangyu Cao | [`out/unit_stats.json`](out/unit_stats.json) |
| Development MRIs since 2022 | Materials Research 8 of 68, CMMI 7 of 61, CBET 2 of 36 | [`out/unit_stats.json`](out/unit_stats.json) |
| Setup time for all three tests | 15 weeks from the go-ahead (12 if the controller ships in 14 days) | [`out/schedule.json`](out/schedule.json) |
| Validated by | flat punch and bending week 12, cyclic loading week 13 | [`out/schedule.json`](out/schedule.json) |
| Effort | 22.9 person-weeks, 18.5 of them students' | [`out/schedule.json`](out/schedule.json) |
| Custom at-line station | $17,056 to $26,192 in parts and shop time | [`out/indenter_costs.json`](out/indenter_costs.json), from `design/mechanical/bom.csv` and `fab/bom-fab.csv` FB2 |
| Commercial nanoindenter, paid 2016 to 2026 | $114,800 to $600,678 in 11 purchases, median $295,000 | [`data/commercial_prices.csv`](data/commercial_prices.csv) |
| Nanoindenter plus a DMA (all three tests) | $235,520 to $733,978 | [`out/indenter_costs.json`](out/indenter_costs.json) |

## Narration, one line per still

- **Divisions card:** "NSF lets us name more than one managing unit. We'd pick Materials Research
  first, because 9 of our 21 questions ask how growth sets a forest's structure, and CMMI second, for
  the 10 questions on mechanics."
- **Gantt:** "Sterling asked to set up all three tests at once. That takes 15 weeks from the go-ahead,
  and the longest wait is six weeks for one motor controller, not the tests themselves."
- **Cost figure:** "Between 2016 and 2026, US agencies paid $115,000 to $601,000 for a commercial
  nanoindenter. Our station's parts and shop time come to $17,000 to $20,000. It can't resolve
  nanometers, but these forests are millimeters tall."
