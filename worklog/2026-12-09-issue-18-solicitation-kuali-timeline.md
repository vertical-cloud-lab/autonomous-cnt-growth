# Work log entry: issue 18 (solicitation, Kuali and timeline)

A separate file so the nine parallel kickoff branches don't collide in a shared `worklog.md`; move it
into the shared log at the integration pass. Decisions are in
[`decisions/issue-18.csv`](../decisions/issue-18.csv) (DEC-181 onward, a block of its own for the same
reason).

## 2026-12-09: agent run, issue 18 ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48254334994))

- **Asked for:** [issue 18](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/18),
  task 2 of the issue 9 kickoff: NSF 27-500 in detail, BYU's Kuali routing steps and internal
  deadline from BYU's research office pages, `proposal/solicitation.md`, `proposal/timeline.md`, and a
  draft note to Taylor Sparks asking for example MRI proposals. Not a design task: no POC, renders or
  design-for-X.
- **Changed:**
  - `proposal/solicitation.md` (new): short answers, what the solicitation means for this
    instrument, a checklist by proposal part with section numbers and links, the review criteria
    verbatim, what changed from NSF 23-519, open questions.
  - `proposal/timeline.md` (new): fixed dates, BYU's internal deadline (three readings), the Kuali
    routing steps, a dated plan working back from Thursday, January 14, 2027, questions for BYU,
    schedule risks.
  - `outreach/taylor-sparks-mri-examples.txt` (new): draft for Sterling to send. Not sent.
  - `decisions/issue-18.csv` (new): DEC-181 to DEC-183, all agent-proposed.
- **Found:**
  - NSF 27-500 (posted November 6, 2026) eliminated tracks and organizational submission limits;
    requests run from $100,000 to $4 million, with extra requirements over $1.4 million; voluntary
    committed cost sharing is prohibited (as it already was in NSF 23-519, which also waived the
    statutory cost sharing for five years from FY 2023); 60 awards and $50 million expected, down from
    $75 million. Development: up to 60 months, earliest start October 1, 2027.
  - The solicitation tells PIs to discuss integrated-component instruments with an MRI program
    officer, since they "may be acquisition or development" (Introduction). That bears directly on
    this instrument.
  - "SI" in "SI-enabled workflows" is super intelligence: NSF's
    [Super Intelligence page](https://www.nsf.gov/focus-areas/si) cites Executive Order 14434 (September
    29, 2026) and says NSF is replacing its AI wording. This answers the first of PR 15's town hall
    questions.
  - PAPPG 24-1 still applies, with Supplements 1 and 2; the GFA is to replace it "in early 2027". The
    Data Management and Sharing Plan is now made in a Research.gov tool (since April 27, 2026). The
    equipment threshold is $10,000 (Supplement 1). Research security training must fall within 12
    months before submission (Important Notice 149).
  - BYU's pages (researchdevelopment.byu.edu, spo.byu.edu, hrs.byu.edu) return CloudFront 403 to the
    runner and to WebFetch. Read through the lab Pi with the blocked-site-search rig; the tunnel's exit
    network was BYU's. Plain fetches of nsf.gov and policy.byu.edu worked.
  - BYU Research Development's MRI page is stale (NSF 23-519 tracks, a July 23 one-page summary,
    October to November windows) but states the MRI rule: "complete and ready for internal approvals
    within Kuali Research 10 business days before the institutional deadline". SPO's rule for all
    proposals is five business days for routing and two for submission; its complex-proposal timeline
    starts six weeks out (Friday, December 18, 2026). Routing: SPO review, department chairs
    (simultaneously if the PI and co-PIs are in different departments), associate dean, AAVP, then SPO
    submits or authorizes the PI.
  - BYU holidays in the window: December 24, 25 and 31, 2026; January 1 and 18, 2027 (Holidays Policy;
    HR's rule that Friday holidays are observed Thursday and Friday).
  - NSF's award API finds two BYU MRI awards that started in 2022 to 2026 (2214708, 2407868), needed
    for the operations and maintenance letter, and no BYU award ending in 2022 or later with Rob Davis,
    Brian Jensen or Sterling Baird as PI or co-PI (145 BYU awards scanned).
  - BYU's Sponsored Projects Handbook (December 2022) puts capital equipment at over $5,000, exempt
    from indirect costs, and has a "Permission to fabricate capital equipment" procedure that expects
    fabrication within six months. SPO's FAQ gives a 51.5 % indirect cost rate on modified total direct
    costs (from January 1, 2022) and a SAM end date of March 4, 2027.
- **Decided (working):** BYU documents are cited by link and hash, not committed (BYU's copyright;
  public repo). Lines in `proposal/*.md` that must name cost sharing, or that give a deadline other
  than NSF's, carry `<!-- canonical: ignore -->` so `check_consistency.py` does not flag them; when
  `proposal/canonical.yaml` is created, these two files could instead go in its `files.exclude`. Staff
  at BYU's offices are named by role only.
- **Checks:** cringe-filter 0.2.0 `lint`: the email draft has no findings; the two docs carry only
  format warnings (checkbox lists and tables, which the task asked for), info-level repeats from
  verbatim quotes, and a length warning (the checklist follows the solicitation section by section).
  `check_consistency.py --strict`, run on a copy with the template `canonical.yaml`, reports no error
  or warning from these files. `check_all.py` has nothing to run on this branch (no requirements, BOM,
  CAD or manifests).
- **Accuracy pass:** every quote in the two docs re-checked against the fetched text. Fixed: the
  over-$1.4 million requirement is "should address" (not "must"); the operations and maintenance
  letter quote now runs to "obtained from each award"; the routing review and submission steps are the
  Research Administration Office's, per BYU's chart; the days left for approvals after a January 14
  routing are eight business days to SPO's January 27 target; a guess about Kuali's activity type was
  removed.
- **Unsure / blocked:** whether BYU's MRI rule applies under NSF 27-500 and which reading of
  "institutional deadline" BYU uses; whether SPO treats this as complex; the NSF town hall time zone
  (not stated); whether the GFA takes effect before January 29. All listed for Sterling to ask.
- **Next:** Sterling sends the Taylor Sparks note and the BYU questions, and starts the Kuali record;
  Rob settles the team, the request size and the managing unit before December 18.
- **Time:** agent about 1 h on reading and checking sources, 0.5 h on writing.

### Sources read (2026-12-09, SHA-256 prefix of the file as fetched)

| Source | SHA-256 (first 16) |
|---|---|
| NSF 27-500 solicitation (HTML) | `20fd3d80820509a7` |
| NSF MRI program page | `02c7bfdafa7d35fb` |
| NSF Research.gov steps for MRI (update 120539) | `9420cc01a473319a` |
| NSF town halls, December 9 and 10 | `d6e7e58b46ac4adc`, `9c7e2ebb6c52afa6` |
| NSF PAPPG page; Supplement 1; Supplement 2 | `7c30f55302caf8a1`; `5d3a2a9e2a20f3a5`; `f5a261fcdf1fe755` |
| NSF PAPPG 24-1, Chapter II | `bf4017bcc01da435` |
| NSF Important Notice 149 | `b9e9108484c47775` |
| NSF notice on generative AI | `2b93e0daf836e8aa` |
| NSF Super Intelligence page | `31355c26559edfff` |
| NSF 23-519 solicitation | `84eae71051e9cf11` |
| BYU Research Development, NSF MRI page (via the Pi) | `1c40de6bccec30d0` |
| BYU SPO Getting Started (via the Pi) | `fcbbbf6f720869a8` |
| BYU SPO standard and complex timelines, PDF (via the Pi) | `53ebae5f549863f7`, `a1a2abc622a79c11` |
| BYU SPO proposal life cycle handout, PDF | `eb2efeb6c3902e73` |
| BYU Kuali guide, Kuali FAQ, approver guide, PDF | `c4ba5f8ddd956624`, `f2d3005fc2916fae`, `4f81070773266608` |
| BYU Sponsored Projects Handbook, December 2022, DOCX | `09ce851ce0765035` |
| BYU SPO FAQ, training, documents, policies pages | `fab4987c9f9993b9`, `a087b0237a76559a`, `5cd4ca75c5551343`, `a96ca687aea080b4` |
| BYU HR Holiday Procedures; BYU Holidays Policy | `52a44937a73ccbdb`; `a707502a849873b6` |
| NSF award API queries (BYU MRI awards; BYU awards ending 2022 or later) | not hashed; rerun to check |

### How the dates were computed

```python
import datetime as dt
D = dt.date
holidays = {D(2026, 12, 24), D(2026, 12, 25), D(2026, 12, 31), D(2027, 1, 1), D(2027, 1, 18)}

def business_days_before(day, n):
    while n:
        day -= dt.timedelta(days=1)
        if day.weekday() < 5 and day not in holidays:
            n -= 1
    return day

due = D(2027, 1, 29)
print(business_days_before(due, 2))    # 2027-01-27, SPO's submission target
print(business_days_before(due, 5))    # 2027-01-22, SPO's routing deadline
print(business_days_before(due, 10))   # 2027-01-14, MRI rule read against NSF's deadline
print(business_days_before(business_days_before(due, 5), 10))  # 2027-01-07, stricter reading
print(due - dt.timedelta(weeks=6))     # 2026-12-18, complex-proposal notice
```
