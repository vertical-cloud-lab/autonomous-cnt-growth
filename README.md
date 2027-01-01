# autonomous-cnt-growth

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25076913.svg)](https://doi.org/10.5281/zenodo.25076913)

An autonomous instrument for growing vertically aligned carbon nanotube (CNT) forests, with in-situ
characterization and mechanical testing built in, plus the proposal to fund it (likely NSF MRI; PI Rob
Davis, with Sterling Baird).

What the instrument should do, from the [Dec 8 debrief](meetings/2026-12-08-davis-jensen-debrief/corrected.md):

- **Growth:** CVD of CNT forests with autonomous control of ethylene and other gas ratios, deposition
  thickness and substrate type.
- **In-situ characterization:** optical and laser-based measurements during growth; porosity from
  deposited weight.
- **Mechanical testing:** nanoindentation with custom indenter shapes ("piercing the forest" while it
  grows), oscillatory or cyclic loading, three-point bending of forests grown on thin stainless foil,
  infiltrated and un-infiltrated specimens.
- **Simulation:** models of CNT growth alongside the experiments.
- **AI native and robotic:** Claude with SSH access to the instrument over Tailscale; a UR10e/UR12e arm
  on a MiR250 mobile base; autonomous prototyping and assembly.

Commercial systems can't do the in-situ characterization and automation this needs, which is the case
for a custom build. The open question to settle first is which scientific questions only this
instrument can answer.

## Where it stands (2026-12-18)

The kickoff's ten tasks (2026-12-09) and the runs since are merged into one concept; the latest
integration was on 2026-12-18. The proposed growth reactor is option C: a hot-wall 50 mm quartz tube
through two MTI furnaces, with flat windows fused into its sides for side-view height imaging during
growth, loaded by the robot through a load lock (DEC-340 and DEC-390, agent-proposed). The cold-wall cell
(DEC-301) stays open for Rob and Sterling, and the BOM and most renders still show it. Around the reactor:
an in-situ probe, a custom at-line indentation station (DEC-524), a UR12e arm on a
MiR250 mobile base (DEC-711; the mobile manipulator is settled, DEC-717), an open control stack that runs end to end on simulated devices, a digital
twin of the lab, and the gas safety and facility plan. Start with
**[`docs/overview.md`](docs/overview.md)**: what it is, the eight driving questions, one render per subsystem, cost, the schedule against BYU's Kuali and NSF's dates, the national-priorities
fit, and every open question for Rob and Brian.

- Animated assembly, rendered from the CAD with every bought part drawn from our reconstructions, each step filmed from the view that shows it best and measured frame by frame (issue 41; it shows the cold-wall cell, not option C): [YouTube (unlisted)](https://www.youtube.com/watch?v=UNrAEQ3AlH4) or [`design/integrated/out/assembly.mp4`](design/integrated/out/assembly.mp4); per-step visibility in [`design/integrated/out/visibility.md`](design/integrated/out/visibility.md)
- Catalyst (2026-12-31): a small sputter gun on the instrument adds the iron to alumina coupons made beforehand in BYU's
  cleanroom, replacing the e-beam evaporator (DEC-210, proposed by Rob and agreed by Sterling). Its CAD, checks, lab fit
  and costs are in [`design/substrate/sputter-module/`](design/substrate/sputter-module/README.md)
- Shared load lock (2027-01-01): Rob and Sterling agreed that the sputter chamber and the tube share one load lock, so
  the iron goes from deposition to growth without meeting air (DEC-214 option B). Drawn and checked, with its transfer,
  pumps, safety and a maintenance study, in [`design/substrate/shared-lock/`](design/substrate/shared-lock/README.md)
- Baseline parts $455,746 to $685,517 ([`bom/cost.md`](bom/cost.md), rolled up on 2027-01-01 with the sputter module
  on the shared load lock, the bench balance and the droplet station, without Raman, DEC-424); with the hot-wall tube
  (option C), the MRI request is $936,390 to $1,365,313 with placeholder personnel rates, $34,687 under $1.4M at the
  high end
- Interfaces between the subsystems, 18 still open (8 checked by script, 10 noted) and three proposed (IF-13, and the
  shared lock's IF-26 and IF-27): [`docs/interfaces.md`](docs/interfaces.md)
- Every check: `python .claude/skills/autonomous-prototyping/scripts/check_all.py`

## Layout

| Path | What |
|---|---|
| `meetings/` | Recordings' transcripts (audio is in Releases) and notes |
| `CLAUDE.md` | Project context and rules for `@claude` runs |
| `.claude/skills/` | Agent skills for prototyping the instrument and writing the proposal; start with `autonomous-prototyping`, which also gives the folders the design work will use (`requirements/`, `design/`, `poc/`, `bom/`, `build/` and others) |
| `reference/policy/` | National R&D priorities: the FY 2028 memo (M-26-16) NSF's MRI page links, NSF's own priority documents, and the source check |
| `proposal/` | The MRI proposal; [`national-priorities.md`](proposal/national-priorities.md) maps the memo to the instrument |
| `requirements/` | Science questions, requirements and risks, one file each for the whole instrument (requirements-and-risks skill) |
| `science/` | The science case: driving questions, precedent, bibliography |
| `design/` | One folder per subsystem (`growth`, `in-situ`, `mechanical`, `robotics`, `safety`, and `substrate` for the coupons and the sputter module) with its CAD model, checks, BOM and review; `integrated/` holds the interface check and the animated assembly |
| `control/` | Instrument control (`cntctl`): recipes, operating envelope, supervisor, simulated devices, interlock check |
| `simulation/` | Growth-kinetics model, reactor hand calculations, supercomputer job scripts |
| `twin/` | The lab's digital twin (issue 72): facility, truth models, policies, economics and the autonomous-versus-conventional comparison; start at [`twin/INTERFACES.md`](twin/INTERFACES.md) |
| `media/` | The narrated status videos (scripts, sources, fact-checks) and their figures and clips |
| `bom/` | `rollup.py` rolls the subsystem BOMs into `bom.csv` and `cost.md` (per module, per driving question, MRI scenarios) |
| `facility/`, `vendors/` | Facility requirements; vendor landscape and quote drafts |
| `docs/overview.md`, `docs/interfaces.md` | The instrument at a glance; the interfaces between subsystems |
| `decisions/`, `worklog.md` | Decision log and work log (provenance skill) |
| `outreach/` | Drafts for Sterling to send; nothing is sent from the repo |
| `docs/skills-inventory.md` | What byu-vcl, digital-alloy-lab and Kelvin Chow's minimalQMS repos already have for agent-built hardware, the gaps, and upstream fixes |
| `.github/workflows/claude.yml` | `@claude` runs, load-balanced across the lab's Claude seats |
| `.github/workflows/claude-super.yml` | `@claude-super`: plans `@claude` hand-offs that post only after Sterling approves the run |

## Citation

Cite the software archive on Zenodo, [doi:10.5281/zenodo.25076913](https://doi.org/10.5281/zenodo.25076913). It's the concept DOI, which always resolves to the latest release. GitHub's **Cite this repository** button gives the same from [`CITATION.cff`](CITATION.cff).

```bibtex
@software{davis2026autonomouscntgrowth,
  title     = {Autonomous carbon nanotube forest growth, in-situ characterization and testing},
  author    = {Davis, Robert and
               Baird, Sterling G.},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.25076913},
  url       = {https://doi.org/10.5281/zenodo.25076913}
}
```
