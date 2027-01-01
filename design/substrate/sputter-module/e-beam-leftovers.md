# What still says e-beam after the switch to sputtered iron

Issue 119, 2026-12-31. DEC-210 replaced the e-beam evaporator (DEC-203, DEC-204) with the sputter module in this
folder. This list says where the e-beam design still appears, and why. Found with
`git grep -l -i -E "e-beam|ebeam|evaporator"`; files that use "evaporator" for something else (the water
evaporator in the gas train, literature on thermal evaporation) are left out.

## 1. Changed in this run to the sputter module

The instrument roll-up ([`bom/`](../../../bom/cost.md), [`bom/budget.yaml`](../../../bom/budget.yaml)), the root
[`README.md`](../../../README.md), [`docs/overview.md`](../../../docs/overview.md) (sections 1, 3, 4, question 33 and a
new last section), [`docs/interfaces.md`](../../../docs/interfaces.md) (IF-01),
[`design/lab-layout/site-requirements.md`](../../lab-layout/site-requirements.md) (section 11),
[`metrology/`](../../../metrology/README.md) (DEC-211), DEC-210 to DEC-213, REQ-201, REQ-203, REQ-204, REQ-251,
the e-beam risks (RISK-201, RISK-203, RISK-205 and RISK-207, closed), RISK-202, RISK-206 and RISK-957 (rewritten),
RISK-208, RISK-209, RISK-211 and RISK-212 (new), and the outreach status lines below. [`control/`](../../../control/) never named the
evaporator, so its module interface and simulator need no change.

## 2. Records that stay as they are

Dated work that explains how the design got here. Each has a banner or status line pointing to DEC-210 where a
reader could mistake it for the live design.

| Where | What | Marked |
|---|---|---|
| [`design/substrate/`](../README.md) | the e-beam evaporator: README, CadQuery model and checks, STEP, BOM (no longer in the roll-up), research, figures, worklog, V4 hand-off | banner |
| [`design/substrate/catalyst-module/`](../catalyst-module/README.md) | the robot-served e-beam module: arrangements, schedule, lab fit, reach check, twin-lots study. Its `fit/fit.py` and `fit/arrangements.py` are imported by this module's lab fit, so they must keep running. Its `out/` (arrangements and the layout figure) priced the e-beam module against the roll-up of 2026-12-29; the roll-up no longer carries those lines, so its manifest reports stale. That is expected for a record, and it is not regenerated | banner |
| [`decisions/decisions.csv`](../../../decisions/decisions.csv) | DEC-202 to DEC-204 | DEC-203 and DEC-204 superseded by DEC-210 |
| [`requirements/risks.csv`](../../../requirements/risks.csv) | RISK-201, RISK-203, RISK-205, RISK-207 (10 kV shock, coupon flip, X-rays, room and three-phase) | closed |
| [`docs/overview.md`](../../../docs/overview.md) | "Added by the substrate run" and "Added by issue 84's run on Rob's call" | marked superseded |
| [`outreach/vendors/telemark-2026-12-12.md`](../../../outreach/vendors/telemark-2026-12-12.md), [`kurt-j-lesker-evaporator-2026-12-12.md`](../../../outreach/vendors/kurt-j-lesker-evaporator-2026-12-12.md) | quote drafts for the e-beam source and chamber | no longer needed, do not send |
| [`outreach/vendors/film-sense-2026-12-12.md`](../../../outreach/vendors/film-sense-2026-12-12.md) | the at-line Film Sense draft | superseded by PR 114's in-situ draft |
| [`outreach/rob-cold-wall-reply.md`](../../../outreach/rob-cold-wall-reply.md) | questions for Rob after the call of 2026-12-28 | partly outdated; the cold-wall questions stand |
| [`outreach/substrate/`](../../../outreach/substrate/) | the 2026-12-12 catalyst questions for Rob | as written |
| `worklog.md`, `operations/worklog.md`, `metrology/worklog.md`, `metrology/research/` | session logs and research notes | as written |
| `research/edison/2026-12-29-rob-call/` | Edison results on e-beam in situ, air exposure and heater failures | as written; still the evidence for DEC-204's history |
| [`design/growth/options/cold-wall-experience/README.md`](../../growth/options/cold-wall-experience/README.md) | names the evaporator's 10 kV gun as the one arcing risk in the project | as written: that risk is gone; the sputter gun's plasma is inside its own vacuum module, at up to 1,000 V DC |
| `design/growth/poc/POC-301`, `POC-303`, `requirements/questions.yaml` (POC-303's note) | BYU's cleanroom e-beam Al2O3 and Fe as today's catalyst for the first tests | still right: those tests use cleanroom catalyst |

## 3. Live models that still assume an evaporator (follow-ups)

| Where | What it assumes | What it needs | Why not here |
|---|---|---|---|
| `twin/` (`facility.py`, `campaign.py`, `battery.py`, `econ.py`, `acqopt.py`, `twin/data/`, and the outputs in `twin/out/`, `twin/report/`, `twin/econ_out/`) | coupon routes `cleanroom` (both films in lots) and `evaporator` (both films per coupon) | a `sputter` route: Al2O3 from 2 or 3 lots, Fe per coupon; times, costs, yields and lots as listed in [`README.md`](README.md) section 10 | another run is editing the optimizer; `twin/*.py`, `twin/report/` and `twin/orc/` are off limits for this run. `twin/econ_out/` prices runs from `bom/bom.csv` and `bom/budget.yaml`, so its manifest now reports stale until `twin.econ` re-prices them with the sputter module |
| `simulation/campaign/` | the twin's routes | the same route | off limits for this run |
| `operations/` (`model/params.py`, `model/costs.py`, `model/run_all.py`, `data/params.yaml`, `README.md`, `out/`) | the operations model's second case, "in-cell evaporator" (both films made in the cell) | a sputter case: cleanroom Al2O3 lots (people's time and cleanroom hours from [`alumina_supply.py`](alumina_supply.py)) and Fe in the cell; then re-run | a separate model with its own outputs and worklog; small, but it changes the forests-a-year numbers the overview quotes, so it should be its own reviewed change |
| `simulation/power-utilities/` (`data/devices.csv`, `model/inventory_scan.py`, `out/`) | today's cold-wall cell; it predates option C and both catalyst modules, and its inventory scan is already stale on `main` (356 BOM lines scanned, 711 now) | device rows for the sputter module (PD500X2, HiPace 300, IDP-7, the CA03 chiller, gauges, crystal monitor, flow controller, valves, the cover's sensor), then a re-run; [`site-requirements.md`](../../lab-layout/site-requirements.md) section 11 gives the circuits meanwhile | a separate model, stale before this run; it should be re-run for option C as a whole |
| [`metrology/cell-layout-notes.md`](../../../metrology/cell-layout-notes.md) | the at-line station between the evaporator's load lock and the hotel | nothing unless the at-line option (DEC-211) is bought | the station is an option now |

## 4. Videos and clips

None was re-rendered or uploaded in this run.

| Video | Where | E-beam content | Needs a new version? |
|---|---|---|---|
| Evaporator concept clip, 43 s (YouTube W8GmTF9kDoo, unlisted) | [`design/substrate/cad/out/clip/evaporator_concept.mp4`](../cad/out/clip/evaporator_concept.mp4) and its stills | the e-beam evaporator | no: a record of the superseded design |
| Coupon trade figure clip, 16 s (YouTube 4UJl51RczyE, unlisted) | [`design/substrate/figs/out/coupon_trade.mp4`](../figs/out/coupon_trade.mp4) | buy against build, with the evaporator | no: a record |
| Narrated status v4, final (Z0ajEvhfwhA) and first complete (MpSZt2qkWVc) | [`media/narrated/2026-12-13-v4/`](../../../media/narrated/2026-12-13-v4/README.md) | beats `evap_dep` (one e-beam gun lays down alumina then iron) and `q5` (the evaporator's $137k to $181k) | no: superseded by v5 |
| Narrated status v5, final (b2hv5sJhPR4) and first complete (ji1BwoavwBE) | [`media/narrated/2026-12-16-v5/`](../../../media/narrated/2026-12-16-v5/README.md) | the same two beats | **yes, in the next status video:** replace `evap_dep` and `q5` with the sputter module (stills in [`cad/out/stills/`](cad/out/stills/), the lab render in [`fit/out/`](fit/out/lab_render.png)), its cost and DEC-210 |
| Animated assembly (UNrAEQ3AlH4) | [`design/integrated/out/assembly.mp4`](../../integrated/out/assembly.mp4) | none: it never showed a catalyst module. But its captions read `bom/bom.csv` and `bom/cost.md` (the BOM callouts, each module's share of the parts total and the science case's request range), and those moved when the sputter module joined the baseline | **yes, when it is next rendered:** the same frames with the new numbers. Its manifest now reports it stale, which `check_all.py` shows as a failure until then |
| E-beam module's layout figure | [`catalyst-module/out/layout_flow.png`](../catalyst-module/out/layout_flow.png) | the e-beam module in the lab | no: a record; the lab render and plan in [`fit/out/`](fit/out/) replace it |
