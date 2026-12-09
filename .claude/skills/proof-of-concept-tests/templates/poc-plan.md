# POC-nnn: <short title>

| | |
|---|---|
| Subsystem | growth / in-situ characterization / mechanical testing / gas handling and safety / robotics / control |
| Status | planned / running / passed / failed / inconclusive / abandoned |
| Owner | <person who runs it>; plan drafted by <agent or person>, <date> |
| Traces to | SQ-nn, REQ-nnn, RISK-nnn, DEC-nnn |

## Decision this de-risks

<The decision, its cost to reverse, and what we do on pass and on fail.>

## Question and hypothesis

- Question: <one sentence>
- Hypothesis: <with numbers>

## Pass/fail criteria (set before running)

| Criterion | Limit | Source of the limit |
|---|---|---|
| <quantity> | <number and unit> | <REQ-nnn / datasheet URL / Rob, date / agent-proposed> |

## Setup

- Equipment (existing first): <where, whose, booked how>
- Parts to get (same columns as `bom/bom.csv`, `notes` = `poc`): <path to a small CSV, or "none">
- Estimated cost and time: <$, hours>

## Method

1. <step>
2. <step>

Repeats: <n>. Held constant: <list>.

## Safety

| Hazard (BYU checklist category) | Consequence | Probability (A–E) | BYU level (I/II/III) | Control |
|---|---|---|---|---|
| <e.g. flammable gas: fire or explosion> | | | | |

A person approves the lab SOP before any test with flammable gas, hot surfaces, lasers above Class 2
or robot motion near people: <who, date, where recorded>.

## Data and analysis

- Raw data: `poc/POC-nnn-<slug>/data/<YYYY-MM-DD>_<run>.csv` (metadata in the header or a sidecar YAML)
- Analysis: `poc/POC-nnn-<slug>/analyze.py`, producing `<plot>.png`

## Results (after running)

**What we learned:** <two or three sentences, first>

| Criterion | Limit | Result | Pass/fail |
|---|---|---|---|

Updated in the same pull request: <DEC, REQ source, RISK status, design files, findings>
