# Work log: fabrication, electronics and tools (ping E)

Newest at the top. One entry per working session or agent run. A work log entry records work and working
decisions; it is not an approval (approvals are quoted in `decisions/decisions.csv`).

## 2026-12-12: agent run, ping E, CAM, electronics and tools ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/49023343403))

- **Asked for:** Sterling's "Ping E" comment on [PR 70](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/70):
  make the build real.
  - Open-source CAM for every machined piece in ping B's inventory, following digital-alloy-lab's fast-track
    `fab/`: every setup posted to G-code, with stock, fixturing, tools, feeds and speeds, setup sheets, a gouge
    check and shop hours per piece folded into the BOM; say which pieces BYU machines, which go to Xometry or
    SendCutSend, and which are bought.
  - Electronics: wiring diagrams and a harness list (power, safety chain, heater, thermocouples, MFCs, PLC and
    I/O, cameras, robot and charger), with gauges, fuses, connectors, crimp or solder, labels and ferrules, any
    custom PCB as a KiCad project, and every pinout checked against the makers' datasheets.
  - Tools for assembly and maintenance, with models, prices and whether BYU has them; a maintenance schedule; tools
    and consumables in the BOM as their own categories.
  - Clips of the chamber pieces' toolpaths and of the harness, unlisted, with every frame whole.
- **Changed:** new folders `fab/`, `electronics/` and `tools/`; `bom/rollup.py` (four new BOMs, and an "operating"
  group kept out of the baseline for the consumables); `bom/bom.csv` and `bom/cost.md` (regenerated);
  `design/growth/bom.csv` X2 and `design/mechanical/bom.csv` XM1 set to dropped (replaced by `fab/bom-fab.csv`);
  `decisions/decisions.csv` DEC-990 to DEC-996 (agent-proposed); `check_all.py` reads every `*/bom-*.csv`.
- **Found:**
  - Routes for 63 pieces: 39 BYU shop (29 milled, 5 turned, 5 turned and milled), 12 SendCutSend, 3 glass shop,
    7 by hand, 1 McMaster cut-to-length, 1 with no model part yet. Nothing is bought instead yet; the purge
    spacer (FP-26) is the candidate.
  - FreeCAD 1.0.2's CAM posted every setup of the 39 shop pieces; `lathe.py` programs the 10 turned pieces, and
    its 2-D check finds no gouge.
  - The voxel check found four ways the first programs cut into pieces, all fixed in `cam.py`: FreeCAD's
    ClearEdges pushed face passes past walls; the outside pass used one face's outline instead of the
    silhouette; counterbores were drilled from the wrong side, and drill points went below flat floors; and
    floors with posts or overhangs over them were milled through the posts.
  - Two pieces (FP-37, FP-40) have counterbores modeled behind their clearance holes, which no tool or screw head
    can reach; FP-35 and FP-52 have material overhanging a floor. Design changes proposed in `fab/README.md`.
  - The programs had always assumed a 6 mm holding skin under each bar piece, so 15 of the 25 bar pieces were
    programmed on stock thicker than the bar named for them. The skin is now what the bar leaves (at least 4 mm),
    and 13 pieces name a thicker bar (`fab/README.md`, design change 11). A pad around FP-34's M6 hole was milled
    away because the island test looked at the pad's center, which is the hole; the test now measures the metal
    inside the wire.
  - The CAM recognizes faces, steps, pockets and round holes only. Openings seen only from a side and curved
    surfaces (FP-07's cradle, FP-22's arch) are not programmed; the voxel check shows them as stock left, and
    `hours.py` prices that stock at a cautious roughing rate plus an hour of hand programming.
  - Electronics: 638 conductor records in seven harnesses and a fuse schedule. All 607 connector pins used have a
    row in `pinouts.md`; of its 122 rows, 82 are verified against makers' documents, 18 partly, 17 not and 5 n/a.
    The pages that blocked the runner were read through the lab Pi (no sign-ins), which turned 13 rows to verified
    and 6 to partly. Of the 17 left, 10 are parts not yet chosen, 2 are retired parts, the furnace's 2 are not
    published, and 3 pages blocked both routes (IDP3B01, HW1B-M1F10-S, USB-RS485-WE-1800-BT). No custom PCB is
    needed (DEC-995). The wiring forced 37 proposed changes (terminal count, breakers, fuses, supplies, a second
    safety relay; from the datasheets: the gas detector's alarm contacts, one close switch on the gate valve, and a
    convection gauge on a flammable foreline, proposed as RISK-984).
  - Tools: 49 tools (13 to buy, 25 likely on hand at BYU), 58 maintenance tasks, about 268 person-hours a year.
- **Decided (working):** the CAM's hours replace the X2 and XM1 guesses (DEC-991); consumables stay out of the
  baseline (DEC-996); bar pieces get the bar their program needs (DEC-997); FP-07's stock, FP-26, FP-51 and FP-52 are left to their owners as proposals.
- **Checks:** a full rerun of `run_cam.sh` with the committed `cam.py` reproduces every piece's operations, tools,
  depths and stock (FreeCAD's Adaptive paths differ in point placement between runs); provenance manifests in
  `fab/gcode`, `fab/out`, `fab/img`, `fab/setup_sheets`, `fab/sheet` and `electronics/out`. The trace check found 38
  lines of this ping's electronics, tools and consumables BOMs tracing to no requirement (14 of them, MC9 to MC30,
  were at first misread as control-BOM lines); each now names the requirement it serves (a consumable takes its
  parent part's), and the trace check passes with 0 errors. A first `check_all.py` hit its 40-minute limit inside the CAD model checks; the
  whole run, CAD included, took 52 minutes at 2f89108: 46 checks pass, 12 fail. The failures not caused by this
  ping are the growth assembly replay (step 3's DAQ screws hit the LabJack model; steps from PR 40, part from
  PR 57) and nine manifests other pings' library and script changes made stale. This ping's are the trace (fixed
  at b3676d8), `proposal/strategy/out` (stale since XM1 was dropped) and, after the run, `operations/out` (stale
  since the trace fix; only `traces_to` changed, which its model does not read). Both folders are left to their
  owners.
- **Clips (unlisted):** FP-02 x36m7t2XLv8, FP-07 DRpKVtLv0sU, FP-26 _5DYZqFcQRU, FP-01 O4VFE1SYSoY, harnesses
  DQHplrCvWH8. FP-03 qaH6yFpivFw and FP-04 neFKMrLDUfo replace KGoRObB3XCg and MS2v0uTSRfA, which showed the
  old 14 mm stock. C65B3X23EuY is a duplicate of the FP-01 clip (a retry after the first
  upload printed no link); the upload token cannot delete it. A first FP-26 upload failed on YouTube's 100-character
  title limit.
- **Unsure:** NFPA 79 ampacities were recalled, not read (nfpa.org was down); 17 pinout rows are not verified (parts not
  chosen, retired parts, unpublished pinouts and three pages that blocked both routes); the shop allowances are digital-alloy-lab's, not BYU's.
- **Next:** the CAD owners decide the proposed changes; the BYU shop reviews the programs on its control and dry
  runs them; SendCutSend quotes the plates on upload; the unverified pinouts are checked on receipt (the list at the end of `electronics/pinouts.md`); Brian and BYU EHS decide RISK-984; the X3 junction box needs an enclosure line (AutomationDirect's listings load by script and Hammond's pages refuse the runner).
- **Time:** 20:40 UTC on 2026-12-12 to about 01:30 UTC on 2026-12-13 (plan: six hours, to 02:40).
