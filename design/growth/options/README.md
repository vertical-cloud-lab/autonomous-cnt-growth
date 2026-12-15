# Reactor options B and C (issue 84, child 1): work in progress

Rob's comment on the v4 video at 2:14 ("cold wall reactors are pretty tricky compared to hot wall furnaces")
and the cold- versus hot-wall study (`research/edison/2026-12-15-cold-vs-hot-wall/README.md`) recommend
**option C**, a hot-wall tube with in-situ imaging and automated transfer, as the baseline for the first build,
and **option B**, today's cell heated from both sides, as the challenger. This folder develops both to the
depth of today's cell. [`params.yaml`](params.yaml) holds the numbers the CAD, the heat-flow cases, the loading
check and the cycle-time model share. Everything here is agent-proposed; DEC-301 stays with Rob and Sterling.

## Status (2026-12-15, 20:20 UTC)

- **Decision record:** [DEC-340](../../../decisions/decisions.csv) proposes option C as the baseline the first build
  designs to and option B as the challenger, agent-proposed. DEC-301 stays open for Rob and Sterling; the BOM keeps
  today's lines and will carry C's and B's lines as qty 0 options.
- **Option C model:** [`cad/model_c.py`](cad/model_c.py), 18 checks pass ([`cad/out/report_c.md`](cad/out/report_c.md)):
  interference in the growth, load-lock and hand-off positions; the sled's clearance along both transfer moves; the
  camera's and backlight's views through the slots; the lens's working distance; the O-rings' distance from the
  furnaces; the arms' strokes and the rods' sag. STEP: [`cad/out/option_c_revA.step.gz`](cad/out/option_c_revA.step.gz).

![Option C overview](cad/img/c_overview.png)
