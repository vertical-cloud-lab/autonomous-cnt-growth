# Sources of the report's figures and video

Every figure and the video here are **Simulation** outputs: stand-in campaigns of the two labs on the campaign run's
virtual lab (PR 70), or (in `twin/fig/`) one year of child 5's twin engine run on the GitHub runner; none is a
measurement or the ORC grid. Each carries a gray "SIMULATED · PRELIMINARY" tag. The
video's two small pictures of the labs are **Renders** of this repo's CAD models, captioned "RENDER" in the frame.
Hashes of every file are in [`../MANIFEST.csv`](../MANIFEST.csv) and [`MANIFEST.json`](MANIFEST.json).

| File | Tag | What it shows | Made by |
|---|---|---|---|
| `fig/throughput.png` | Simulation | forests grown and tested a year in each lab, years 1 to 10 | `figures.py` from `summary.json` |
| `fig/quality.png` | Simulation | the model's error and its 90 % interval coverage on held-out furnace recipes, 5 years | `figures.py` |
| `fig/quality_all_inputs.png` | Simulation | the same error over all ten inputs | `figures.py` |
| `fig/time_to_optimum.png` | Simulation | the true height of each lab's recommended recipe, 10 years | `figures.py` |
| `fig/like_with_like.png` | Simulation | each lab with each policy at day 365: model error and best height | `figures.py` |
| `fig/cost_by_category.png` | Simulation | year-2 cost by category and per tested forest (child 3's `econ.annual`) | `figures.py` |
| `fig/labor.png` | Simulation | year-2 hours by role and by task | `figures.py` |
| `twin/fig/year1_arms.png` | Simulation | each arm of the twin engine at day 365: tested forests, model error, coverage, best tested recipe | `figures.py` from `twin/summary.json` |
| `twin/fig/cost_by_category.png` | Simulation | the twin's year-1 cost by category and per tested forest | `figures.py` |
| `twin/fig/labor.png` | Simulation | the twin's year-1 hours by role and by task | `figures.py` |
| `twin/fig/hours.png` | Simulation | where each instrument's hours go in the twin's first year, by child 1's facility states | `figures.py` |
| `twin/diag_sweeps/fig/year1_arms.png` | Simulation | a diagnostic: every arm at day 365 with child 4's sweeps fixed in both labs (each sweep's runs found by a tag) | `figures.py --diag-sweeps` from `twin/diag_sweeps/compare/summary.json` |
| `anim/campaign_side_by_side.mp4` | Simulation, two Render insets | one slice of each lab's model filling in over 10 years, seed 1 | `animate.py` |
| `anim/frame_000.png`, `frame_067.png`, `frame_200.png` | Simulation, two Render insets | the video's first, middle and last frames | `animate.py` |

The Render insets are crops of `design/robotics/out/cell_overview.png` (UR12e on a MiR250 serving the growth cell;
last changed in 80ee360, sha256 `f54b4ca32d360ff5...`) and `design/in-situ/cad/out/tube_overview.png` (the hot-wall
tube furnace; last changed in 1b20f26, sha256 `93d3f94b5b87dd18...`).

The video is on YouTube, unlisted: https://youtu.be/GZnuMW4sE18 (description in `anim/youtube_description.txt`). An
earlier cut, https://youtu.be/Y5r_zh-ujbE, showed "forests grown" (coupons with a stripe of 50 µm or more) beside
"tested" (any stripe indented, from 20 µm), so in year one the tested count ran above the grown one; it is
superseded and not linked from the report.
