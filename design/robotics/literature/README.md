# Robotics precedent: mobile manipulators and robot-loaded furnaces in autonomous labs

**Status (2026-12-09):** a first pass for the robotics task (issue 23). The science-case task
(issue 17) owns the CNT-growth precedent (ARES and AIST); this file covers only what bears on the
robot: how accurately a mobile arm places samples after docking, how other labs load furnaces with
robots, and how mobile robots share instruments with people.

**Edison was not available in this run.** The literature job was refused at login (HTTP 403 Forbidden
from `api.platform.edisonscientific.com/auth/login`, four tries at 07:54 to 07:55 UTC). So this pass
is manual: OpenAlex for metadata and open-access copies, then the full text read for each claim
used. Queries and results are in [`sources.md`](sources.md). A follow-up run should repeat the Edison
query saved there.

## What the precedent says, and what it means here

| Claim used in the design | Source | How read |
|---|---|---|
| A mobile manipulator (KUKA KMR: arm with 14 kg payload and 820 mm reach, on a base carrying up to 200 kg) navigated by laser scanning to better than ±10 mm and ±2.5° over 563 movements in a working lab. That "does not allow fine manipulations, such as placement of sample vials". | Burger et al. 2020, Methods | verified-full-text (green OA accepted manuscript) |
| A touch-sensitive 6-point calibration on a cube at each station brought placement to ±0.12 mm and ±0.005°. The robot used no vision system. | Burger et al. 2020, main text and Methods | verified-full-text |
| The robot ran 688 experiments in 8 days, and up to 21.6 h per day counting recharge time. | Burger et al. 2020 | verified-full-text |
| Mobile robots carried samples from a synthesis platform to an LC-MS and a benchtop NMR shared with people, "without monopolizing it or requiring extensive redesign"; electric actuators were added to the synthesizer door for the robots. | Dai et al. 2024 | verified-full-text (OA) |
| A robotic arm loads alumina crucibles into one of four box furnaces; after the samples cool, another arm moves them on to grinding and XRD. | Szymanski et al. 2023 (A-Lab), main text | verified-full-text (OA). The current PDF reports 36 of 57 targets made over 17 days; the abstract indexed by OpenAlex still says 41 of 58 (the article was corrected). Cite the current version |
| Three multipurpose robots run a 12-step solid-state workflow for powder XRD. | Lunt et al. 2024 | abstract-only (the publisher returned 403 to the runner) |
| ARES ran closed-loop growth of single-walled CNTs with in-situ characterization. | Nikolaev et al. 2016 | abstract-only here; the science-case task reads it in full |

**What it means for this cell:**

1. Docking alone isn't enough, which matches the MiR figure (±3 mm, ±0.5°) and the model's
   clearance check (8.2 mm raw error at 600 mm reach). Every mobile manipulator that places samples
   adds a station-level correction. POC-702 tests a camera correction; Burger et al.'s touch calibration
   is the proven fallback. The UR12e's built-in force-torque sensor (±5 N precision) can do the
   touch-off without extra hardware.
2. Robots load furnaces in practice, but only after the parts cool, and through a designed door
   (A-Lab's box furnaces, Dai et al.'s actuated synthesizer door). That supports the hand-off design
   here: the growth system presents a cooled tray outside its enclosure.
3. Sharing existing instruments with people is the strongest argument for a mobile base (Dai et al.).
   For this instrument it applies if the robot also serves instruments outside the cell (an open
   question for Rob).

## References

See [`references.bib`](references.bib). DOIs:

- Burger, B. et al. A mobile robotic chemist. *Nature* 583, 237-241 (2020).
  [doi:10.1038/s41586-020-2442-2](https://doi.org/10.1038/s41586-020-2442-2)
- Dai, T. et al. Autonomous mobile robots for exploratory synthetic chemistry. *Nature* 635, 890-897
  (2024). [doi:10.1038/s41586-024-08173-7](https://doi.org/10.1038/s41586-024-08173-7)
- Szymanski, N. J. et al. An autonomous laboratory for the accelerated synthesis of inorganic
  materials (title as indexed by OpenAlex; first published as "... of novel materials"). *Nature* 624,
  86-91 (2023). [doi:10.1038/s41586-023-06734-w](https://doi.org/10.1038/s41586-023-06734-w)
- Lunt, A. M. et al. Modular, multi-robot integration of laboratories: an autonomous workflow for
  solid-state chemistry. *Chem. Sci.* 15, 2456-2463 (2024).
  [doi:10.1039/D3SC06206F](https://doi.org/10.1039/D3SC06206F)
- Nikolaev, P. et al. Autonomy in materials research: a case study in carbon nanotube growth.
  *npj Comput. Mater.* 2, 16031 (2016). [doi:10.1038/npjcompumats.2016.31](https://doi.org/10.1038/npjcompumats.2016.31)
- MacLeod, B. P. et al. Self-driving laboratory for accelerated discovery of thin-film materials.
  *Sci. Adv.* 6, eaaz8867 (2020). [doi:10.1126/sciadv.aaz8867](https://doi.org/10.1126/sciadv.aaz8867)
  (abstract-only; listed as a modular robotic thin-film platform, not used for a claim)

Volume and page numbers are from the publishers' citations and still need checking against
Crossref before they go into the proposal.
