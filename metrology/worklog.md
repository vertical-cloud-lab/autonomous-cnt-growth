# Work log: metrology

Newest at the top. One entry per working session or agent run; approvals live in `decisions/decisions.csv`.

## 2026-12-12: ping F-metrology on PR 70 ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/49024864466))

- **Asked for:** Sterling's "Ping F" comment on [PR 70](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/70):
  - compare ways to measure the Fe and Al2O3 catalyst layers (custom, interferometry, profilometry,
    ellipsometry, stylus, XRR, QCM and optical monitors);
  - recommend in situ, at-line or both, and add the choice to the BOM and the cell notes, logged as a proposed
    decision;
  - as a side note, survey benchtop SEMs and say whether to build one.
  - Coordinate with child 4 (substrate supply and the evaporator, ping I).
- **Changed:** everything under `metrology/` (README, research notes, used-market CSV, thin-film model, BOM,
  station CAD and checks, two figures, SEM survey, cell layout notes), `bom/rollup.py` (seventh BOM),
  `bom/bom.csv` and `bom/cost.md` (regenerated), `requirements/requirements.yaml` (REQ-251),
  `requirements/trace.md` (regenerated), `decisions/decisions.csv` (DEC-251, DEC-252, agent-proposed), and
  `outreach/vendors/film-sense-2026-12-12.md` (a draft, not sent). Commits 5626835, b186e42 and the next one.
- **Found:**
  - The target is about 0.05 nm of Fe. Noda et al. 2007 saw different forests from 0.45, 0.50 and 0.55 nm.
  - Our model (SIMULATED, bulk constants):
    - spectroscopic ellipsometry is precise to 0.001 to 0.011 nm on 0.5 to 2 nm of oxidized Fe, but the
      wrong iron oxide in the model biases it by 0.14 to 0.85 nm;
    - a white-light interferometer misreads a 1 nm Fe step by 0.58 nm;
    - a 633 nm witness monitor reads metallic Fe to about 0.01 nm.
  - BYU, read through the lab Pi:
    - the cleanroom ellipsometer is a Gaertner 1169-AK;
    - the Electron Microscopy Facility charges $30/h for the Physical Sciences, Engineering and Life Sciences
      colleges;
    - iron is banned in the cleanroom's e-beam evaporators (facilities agent, from BYU pages).
  - A 2022 group procedure set the QCM for Fe with density 7.200 and Z-ratio 0.305.
  - Used market (lab Pi): 31 listings; no complete Film Sense, Woollam alpha or M-2000 for sale.
  - The station's ten checks pass (`metrology/cad/out/report.md`). The first pass found the arms through
    their posts and the cover, and the arms too wide for the board as first oriented; both were fixed.
- **Decided (working):**
  - Station layout: fixed head, moving coupon, plane of incidence across the wedge.
  - Breadboard turned with its 600 mm side along the arms.
  - XRF left out of the price figure, because its precision figures and its prices come from different
    instruments.
  - The DIY-SEM example that came from my own prompt (not from Sterling) was removed from the SEM survey
    because it could not be found.
- **Unsure / blocked:**
  - No public price for any Film Sense, Woollam or Phenom instrument. The FS-8 line is a $25,000 to $60,000
    placeholder.
  - The Zaber and Film Sense envelopes are estimates until their drawings are read.
  - XRR, XRF and XPS at BYU were not verified.
  - Rob's 2019 AVS and 2025 APS ellipsometry work is known only by title.
  - Edison returned 403 at about 21:00 UTC (as on 2026-12-09), so the queries in `literature/edison/` did not
    run; the key needs regenerating.
  - The web-search budget ran out partway through.
- **Next:**
  - Sterling sends the Film Sense draft.
  - Rob confirms the 0.05 nm target and the oxide model.
  - The layout run places the station.
  - Child 4 adopts the QCM settings and the Al2O3-only strip, or explains why not.
- **Time:** agent about 2.5 h (research with four helper agents, model, BOM, CAD, report); person hands-on 0 h.
