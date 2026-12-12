# Work log: substrate and catalyst supply

Newest at the top. A work log entry records work and working decisions; it is not an approval (approvals are
quoted in `decisions/decisions.csv`).

## 2026-12-12: agent run (ping I on PR 70, [Actions run 49024076646](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/49024076646))

- **Asked for:** ping I from the super-Claude workflow (run 49023563513): can catalyst-coated coupons be bought
  with a chosen Fe thickness, or does the instrument need its own autonomous evaporator (thermal or e-beam, no
  lithography, robot-loaded, throughput against demand, cost against buying); the optimal coupon size and
  coupons per run (heater zone, robot handling, indenter seat, mask layout) as one IF-01 format; a render or
  clip and a coupon-size figure, uploaded unlisted. Sterling's comments on v3 (9ttOTTqbNMw) at 8:55, 10:46
  and 10:49.
- **Changed:** new folder `design/substrate/` (README, FE driver and fields, trade, CAD model and renderer,
  throughput, figures, BOM, V4-HANDOFF); `bom/rollup.py` (the substrate module) and `bom/budget.yaml` (a
  scenario with the evaporator); appended REQ-201 to REQ-203, RISK-201 to RISK-205, DEC-201 to DEC-203, an
  IF-01 paragraph in `docs/interfaces.md` and questions in `docs/overview.md`; drafts in `outreach/substrate/`.
- **Found:**
  - Vendors: none of 17 sells Fe/Al2O3/Si with a chosen Fe thickness off the shelf; all quote custom work.
    Cheapest route: self-run e-beam at the Utah Nanofab, $2.80 to $4.00 a 15 mm coupon
    (`research/vendor_survey_raw.md`).
  - BYU's process: e-beam (2008 to 2019) or sputtered (2020 to 2026) Al2O3, 4 nm thermal Fe in the group's
    evaporator JIM, lithography and lift-off, vacuum broken between films (`research/literature_raw.md`).
  - Thermal FE (wave model at f041611, rerun): 15 mm coupon 7.1 K across its 13 mm catalyst (medium mesh;
    7.4 K coarse); 20 mm coupon 39.6 K across 18 mm; polished Mo carrier 8.6 K at 20 mm (coarse, 16 mm forest).
  - CAD: the first check run failed on a real fit: a 4-pocket gun envelope (about 207 mm diagonal) does not
    fit a 10 in. CF tube (199 mm bore). Fixed with a 13.25 in. CF source well; also moved the shutter, the
    QCM and the arm rod, made the load-lock rails separate parts and shrank the line-of-sight targets 0.6 mm
    inside the window. All ten checks pass (closest travel 3.8 mm).
  - Throughput: 71 min a batch of 8 (7 coupons and a witness); 989 coupons a week at most against 154 (the
    cell's ceiling) or 113 (operations' simulated year).
  - Operations (ping H) already reads `out/throughput.md`: with the evaporator, $8.47 to $17.24 a tested
    forest against $12.05 to $23.59, and 193 person-hours a year less.
- **Decided (working):** e-beam over thermal (DEC-203); the evaporator as a budget option, DEC-304 kept for
  phase 1 (DEC-202); 15 mm coupon, one a run, on the 44 x 32 x 1.6 mm growth carrier with V-notches
  (DEC-201). All agent-proposed.
- **Unsure / blocked:** vendor CAD for the gun, gate valve, turbo and transfer arm was not used (envelopes
  only); several vendor pages blocked (listed in the survey); the flipper is not modeled; prices for the gun
  and its supply are estimates; the cited theses name students (public works; Sterling to confirm this fits
  the repo's rule on student information).
- **Next:** Rob's answers (`outreach/substrate/rob-questions-2026-12-12.md`); Sterling's call on DEC-201 to
  DEC-203; vendor drawings for the catalog parts; POC-201 (thickness calibration) and POC-203 (100 flips).
