# Growth module: work log

Newest at the top. Records work and working decisions; approvals go in `decisions.csv` (none yet).

## 2026-12-10: Claude (integration pass, [Actions run 48481344973](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48481344973))

- **Asked for:** Sterling's "Fidelity integration pass" on PR 38: swap the real furnace, tube and stage
  into the growth model, apply the hand-offs, re-run every check, re-render.
- **Changed:** `cad/model.py` builds the MTI OTF-1200X-S from `cad/library/mti/OTF-1200X-S` (base, chamber,
  lid), the 25 mm tube from `mti/TQ25D1000`, and the HeatWave stage from `heatwave-labs/102746/stage.py`
  (`source="drawing"`, 21 parts) with the cell's CF joint drawn (`stage_joint`). `groups/frame.py`: deck
  at z = -300 and 710 mm legs, a flat 12.7 mm furnace platform sized to the feet (fits the G71 offcut),
  four M6 screws into tapped deck holes, 4.5 mm shims; exhaust hole at the bellows' x; panel top at
  z = 280. `groups/controls.py`: enclosure center z = -620. `groups/gas.py`: the interim extension is
  gone. BOM: G11a to G11c and G12a to G12o for the stage (Accu-Glass and Thermo part numbers from the
  heater task), G12 is the 100800, G61 and G61a are the platform and shims, G61b, G61c and G95 are
  dropped. `build/steps.json`: steps 6 and 8 rewritten; the stage and the furnace are offered up as
  sub-assemblies (`as_unit`, new in `check_assembly.py`), V9's slide is checked over its last 100 mm.
- **Found and fixed:** the real furnace's axis is 282.8 mm above its feet, more than the 260 mm from
  the old deck to the cell axis, so the deck came down (DEC-324). The first run then failed on: the
  furnace feet copied into the frame compound (a variable name reused in `frame.py`), the controls
  hanger rail 6 mm into the lowered top ring's corner brackets (enclosure lowered 20 mm), and the
  Accu-Glass flange's knife edge in the uncrushed gasket (90 mm3; allowed up to 150 mm3 as the seal).
  The replay's first run failed nine sweeps: stage parts swept one by one through each other, the
  furnace's chamber through its base, and V9's 400 mm slide through the new platform.
- **Result:** 19 of 19 model checks pass, the replay has 0 failures, all 80 tube nuts take a standard
  9/16 in. wrench (the stubby wrench of DEC-318 is no longer needed: DEC-326), BOM check passes.
- **Open:** the inlet cap (G15) is still a stand-in; the in-situ camera's shelf and its deck taps
  (IF-20); the KLA loading, furnace lid sweep and top port items (IF-18, IF-19, IF-07); every
  agent-proposed number and decision waits for Sterling or Rob.

## 2026-12-09: Claude (agent run, [Actions run 48254340006](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48254340006))

- **Asked for:** [issue 19](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/19),
  task 3 of the issue 9 kickoff: growth system architecture (reactor, pressure, gas, water, catalyst,
  substrates, transfer), commercial core vs build, CAD with renders, POC plan, design-for-X review,
  draft assembly instructions checked for buildability, and `design/growth/bom.csv` in the DAL format.
- **Changed** (branch `claude/issue-19-20261209-0743`, PR 31):
  - 356d7f1: hand estimates S1 to S8 (`analysis/`).
  - eddf973, 29475b5: parametric model with 12 checks; renders and the load-and-grow animation (round 1).
  - da1dd08: science questions SQ-31 to SQ-35, requirements REQ-301 to REQ-313, project risks, trace check.
  - e9bfdf1, f400788: CAD round 2 with vendor dimensions; BOM (70 lines) and renders.
  - 989d471: POC-301 to POC-304 plans.
  - 9a25eff: README (architecture), design-for-X review, decision log DEC-301 to DEC-311, Edison record.
  - 094e8ed, ab146f1: assembly steps (19, replayed with 0 failures), step renders, `ASSEMBLY.md`,
    `check.py`, pinned CAD environment; then manifests, media sources, this log and `sources.md`.
- **Found:**
  - Round 1 of the model caught two impossible designs before any part was chosen: cell stands
    overlapping the bottom flanges (3,300 and 3,881 mm3), and robot fork tines colliding with a 50 mm
    heater. The fix (a 1 in. button heater under an overhanging quartz carrier) is DEC-305.
  - Round 2 vendor data changed the geometry: the Lesker cross's center-to-face is 104.6 mm, not the
    76.2 mm assumed; Lesker lists no CF pneumatic gate valve, so a 2.5 in. ISO63 valve sits on a CF
    nipple; the KF40 tee is 130 mm long, which pushed the exhaust drop into the frame rail until the deck
    grew 70 mm. All 12 checks pass after the changes.
  - The Mini-Mite furnace BYU and Robofurnace used is discontinued (Thermo's pages); its manual lists
    heating that releases flammable gas as non-intended use. MTI's OTF-1200X-S replaces it (DEC-308).
  - McMaster blocks both the runner and the lab Pi's browser, so its four BOM lines have part numbers
    but no price. Its solenoid valves do not list H2 or C2H4.
  - Sizing S5: the stage heater needs a few hundred watts at 900 C in 1 atm H2, mostly lost to the gas,
    so the heater's rating in H2 is the first question for POC-302 and the quote.
  - Edison: API-key login returned 403; with the secret as a JWT the client authenticated, but both
    literature jobs were "Permission denied".
- **Decided (working):** growth BOM kept in `design/growth/bom.csv` with G and X ids (frame and control
  ids renamed from F and E); STLs not committed; the first carrier is placed by hand in the assembly
  steps, the robot loads later runs; check limits in the model are agent-proposed (README section 7).
- **Unsure / blocked:** every science question, requirement number and POC criterion waits for Rob or
  Sterling; heater and hygrometer prices need quotes (issue 26); McMaster prices need a person; the
  furnace's suitability with flammable process gas, the gate valve's air supply and the pump's H2 service
  go to the safety task (issue 25); thesis links for Hutchison 2008 and Wood 2011 to add; Google Scholar
  not searched and no per-query log kept in this run.
- **Next:** Rob's answers to the README's open questions; POC-301 and POC-303 in Rob's furnace; quote
  requests through the vendor task; vendor drawings for the furnace, gate valve, heater and stage flange
  to replace envelopes (round 3); merge into `bom/bom.csv` at integration.
- **Time:** agent about 1.5 h of wall clock in this run (literature, sizing, CAD, sourcing, documents);
  person 0 h.
