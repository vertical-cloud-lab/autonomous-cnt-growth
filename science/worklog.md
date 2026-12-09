# Work log: science case

Newest at the top. One entry per working session or agent run. A work log entry records work and
working decisions; it is not an approval (approvals are quoted in `decisions.csv` and in release notes).
This task keeps its own log while the kickoff's tasks run in parallel (DEC-171); merge it into the
shared `worklog.md` at the integration pass.

## 2026-12-09: agent run ([Actions run 48254331327](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48254331327))

- **Asked for:** task 1 of the kickoff (issue 9), in issue 17: open questions about forest growth that
  in-situ, closed-loop experiments could settle; precedent (ARES, AIST and since) and what it lacked;
  `requirements/questions.yaml` plus `science/questions.md` with 5 to 10 driving questions, each with why
  only this instrument answers it; a cited bibliography with DOIs.
- **Changed:** `requirements/questions.yaml` (SQ-01 to SQ-08, all `proposed`); `science/questions.md`;
  `science/bibliography.md`, `literature/bib.csv`, `literature/references.bib` and the Crossref cache,
  built by `literature/build_bib.py` (new; checks every DOI at Crossref, arXiv DOIs at DataCite);
  `literature/sources.md` (344 logged searches and lookups); `literature/edison/` (queries and runner);
  `insilico/` (simulation of the height and mass needs, outputs in `insilico/out/` with a manifest);
  `decisions.csv` (DEC-171 to DEC-177); `README.md`.
- **Found:**
  - Height plus deposited mass of one forest, in situ, is the measurement no precedent has. Density
    histories came from many forests weighed after growth (Bedewy et al. 2009); in a commercial Aixtron
    system the height rate drifted while the mass rate was steadier (Meshot et al. 2020); AIST's 2026
    preprint finds the height curve does not predict density (Muroga et al., arXiv:2611.00739).
  - ARES grows sparse nanotubes on micropillars and avoided forests on purpose (Waelder et al. 2024);
    its loop chooses between runs.
  - Growth under controlled load is not new: Dee et al. (2019) held a force on growing forests, without
    mass. SQ-05 was refocused (DEC-175).
  - A vendor will build height imaging and humidity logging into a custom reactor (CVD Equipment for
    Bedewy's group), so the commercial check names it (DEC-177).
  - NSF award 2026847 (Missouri, 2020 to 2024) funded an "intelligent autonomous research robot" for
    forests; its outcomes report shows in-situ SEM growth and machine learning on simulated forests, with
    no closed-loop growth or measured mechanics. Reviewers may know it.
  - Rob co-authored AIST's 330- and 340-forest studies (Chen et al. 2015, 2016); his group's 2026 paper
    reports no way to measure the density and deposition gradient in infiltrated forests (Roberts et al.).
  - In-silico check (simulation, not validated): about 10 µg mass noise per 1 Hz sample on 1 cm² (3 µg on
    0.25 cm²) and 0.3 µm height noise tell "each tube slows" from "tubes stop" within 10 s windows.
  - Checks: trace check 0 errors (8 questions, warnings for no requirements yet and agent-proposed
    numbers); memo quotes 7 checked, 0 errors; bibliography 64 entries, 0 errors, first author and year
    matched for all; cringe-filter (proposal context) 0 errors on `questions.md`.
- **Decided (working):** questions kept in `science/` and `requirements/questions.yaml` only; ranking
  SQ-01, SQ-03, SQ-04, SQ-02, SQ-08, SQ-05, SQ-07, SQ-06 (DEC-176); the in-silico outputs moved to
  `insilico/out/` so the manifest covers only generated files.
- **Unsure / blocked:** Edison's login returned 403 Forbidden all session, so the Edison comparison the
  literature-search skill asks for is still owed. Many key papers were read only as abstracts (tagged);
  ScienceDirect (captcha), AIP (security check), APS, Wiley, IOP and BYU ScholarsArchive refused the
  runner or the Pi. Everhart et al. 2022 and Futaba et al. 2009's design were not verified and are not
  cited. Every measurement number is agent-proposed.
- **Next:** Rob accepts, rewords or drops each question (questions.md, section 7); the in-situ task
  (issue 20) tests mass at temperature on a blank substrate; the mechanical task (issue 21) sets the
  force ranges; the simulation task (issue 22) compares a closed loop with a designed grid; a later run
  submits the Edison queries and compares.
- **Time:** agent about 1.5 h (reading, three parallel literature threads, in-silico check, writing,
  checks); person hands-on 0 h.
