# Proposal strategy: NSF managing units, the parallel test setup, and commercial indenter prices

This folder answers three of Sterling's comments on the narrated status video v3
([9ttOTTqbNMw](https://www.youtube.com/watch?v=9ttOTTqbNMw)):

| Comment | Answer | File |
|---|---|---|
| 11:06 "figure out the best division (top three) including PMs." | Select **Materials Research** first and **CMMI** second; **CBET** is third. The MRI program managers on recent awards are Krystle Wilson and Beth Masimore (Materials Research), Lesley Sneed (CMMI) and Fangyu Cao (CBET). Agent-proposed, DEC-184. | [`divisions.md`](divisions.md) |
| 10:31 "assume we're going to do all of these, and shoot for setting each up in parallel." | Flat punch, cyclic loading and bending on foil, set up together: validated by week 12 or 13, and run from one recipe file by week 15. The critical path is the KDC101 controller's lead time. Recorded as Sterling's decision, DEC-525. | [`setup-plan.md`](setup-plan.md) |
| 9:52 "assume we'll build our own indenter, but it's good to know what the equivalent commercial price is" | A commercial nanoindenter cost $114,800 to $600,678 in 11 public purchases from 2016 to 2026, and a nanoindenter plus a DMA $235,520 to $733,978. The custom at-line station is $17,056 to $26,192 in parts and shop time. | [`commercial-indenters.md`](commercial-indenters.md) |

A draft introductory e-mail to the top-ranked program manager is in
[`outreach/nsf/`](../../outreach/nsf/README.md), for Sterling to send or not. Nothing was sent, and no
quote was requested.

## Files

| File | What it is |
|---|---|
| [`divisions.md`](divisions.md) | The ranking, the contacts (public NSF pages only, no e-mail or phone), the fit argument, the MRI statistics by unit, precedent awards, and the M-26-16 ties with page numbers |
| [`commercial-indenters.md`](commercial-indenters.md) | 32 published prices with sources, and what each kind of instrument can and can't do against the custom station |
| [`setup-plan.md`](setup-plan.md) | What each test needs (hardware, fixtures, software, calibration, validation), who does what, and the schedule with slack |
| [`V4-HANDOFF.md`](V4-HANDOFF.md) | Stills, numbers and narration lines for the v4 re-cut |
| [`worklog.md`](worklog.md) | What this run did, what failed and how it was fixed |
| `fetch_nsf_awards.py` | Pulls MRI awards since 2022 from NSF's public award API, writes `data/nsf_mri_awards.csv`, `data/analog_awards.csv`, `out/unit_stats.json` |
| `costs.py` | Reads `design/mechanical/bom.csv`, writes `data/commercial_prices.csv` and `out/indenter_costs.json` |
| `schedule.py` | Critical path over `data/setup_tasks.csv`, writes `out/schedule.json` |
| `figures.py` | `out/divisions_card.png`, `out/setup_gantt.png`, `out/indenter_cost.png` (with their JSON) |

## Rebuild

```bash
python proposal/strategy/fetch_nsf_awards.py   # needs the network; --offline re-summarizes the CSV
python proposal/strategy/costs.py
python proposal/strategy/schedule.py
python proposal/strategy/figures.py            # needs matplotlib and Pillow
```

## What needs a person

- **Rob and Sterling:** accept or change the ranking (DEC-184). It depends on which science questions
  Rob keeps. Then decide whether to send the draft e-mail, and who sends it.
- **Rob and Brian:** check the setup plan's durations, owners and pass criteria
  (`data/setup_tasks.csv`; the POC-501 and POC-503 criteria are agent-proposed), and name the students.
- **Brian and Sterling:** the BOM's alternative stage with a built-in controller (Zaber X-LSM025A)
  would take the KDC101 off the critical path. It is an option, not a change made here.
