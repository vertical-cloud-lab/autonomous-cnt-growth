# Background documents for the MRI proposal

*Status, 2026-12-31: drafts by Claude for Rob Davis and Sterling Baird. Nothing here is an accepted decision or requirement, and Rob has not picked a lead question. Calculated numbers are labeled and have not been measured.*

Start with the porosity test if you are working on [issue 122](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/122), and with the lead questions otherwise.

| Document | What it gives |
| --- | --- |
| [`porosity-test.md`](porosity-test.md) | How to get porosity and pore size from every run: weighing, and an oil test on a plain twin |
| [`lead-questions.md`](lead-questions.md) | Four candidate science questions, with tests, run counts and objections. Claude recommends leading with run-to-run repeatability |
| [`davis-papers.md`](davis-papers.md) | What 134 papers and more than 40 theses from the BYU group show, with page numbers. Details: [growth recipes](davis-papers-growth-recipes.md), [all 135 entries](davis-papers-entries.md) |
| [`infiltration-vocabulary.md`](infiltration-vocabulary.md) | Terms and ideas for carbon filling, from Yanguas-Gil's 2017 book, paraphrased with page numbers, and five printed equations that look wrong |
| [`federal-priorities-fit.md`](federal-priorities-fit.md) | Lead claim, close competitors, what is safe to claim, and quotes from the July 2026 memo and report |
| [`hot-wall-science-gaps.md`](hot-wall-science-gaps.md) | What the ranked science questions can still do in the hot-wall tube, where reviewers may press, and tests the existing furnace could run |

## Load lock concepts

Two pictures of one load lock shared by the sputter chamber and the growth tube. They are ideas, not to scale, and not chosen. [PR 121](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/121) compares a shared lock with the alternatives.

| [Two arms move a sample without room air](figures/shared-load-lock-moves.png) | [A two-seat tray swaps samples without stopping to pump](figures/two-seat-tray.png) |
| --- | --- |
| ![Two motorized arms move each sample from load lock to sputter chamber to growth tube](figures/shared-load-lock-moves.png) | ![A sliding tray with two seats swaps a finished forest for a new sample](figures/two-seat-tray.png) |

## How to regenerate

Python with numpy, scipy, pandas and matplotlib. Run from `models/`; each script prints its numbers.

| Script | Behind |
| --- | --- |
| `porosity-oil-test.py` | Errors of the weighing and oil test, and `figures/porosity-oil-test.png` |
| `twin-gas-model.py` | How much the plain twin changes its neighbor's gas (the slowest, several minutes) |
| `cause-separation-simulation.py` | Whether the proposed runs can tell iron, loading and furnace apart |
| `draw-paper-charts.py` | The two charts in the papers review, from `data/` (values read off published figures) |
| `draw-shared-load-lock-moves.py`, `draw-two-seat-tray.py` | The load lock concepts |
