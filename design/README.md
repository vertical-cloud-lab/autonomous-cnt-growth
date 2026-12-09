# Design

One folder per subsystem, each with its parametric CAD model (`cad/model.py`) and checks, its BOM
(`bom.csv`, rolled up by [`../bom/rollup.py`](../bom/rollup.py)), its design-for-X review and its work
log. The instrument as a whole, in the order of the LPBF README (where it stands, short answers, the
concept per subsystem, cost, open questions), is in [`../docs/overview.md`](../docs/overview.md).

| Folder | Subsystem | Start with |
|---|---|---|
| [`growth/`](growth/README.md) | Hybrid reactor: preheat tube furnace and cold-wall cell, gas handling, build steps | `README.md`, `build/ASSEMBLY.md` |
| [`in-situ/`](in-situ/options.md) | In-situ characterization: side-view height imaging, mass and Raman options | `options.md` |
| [`mechanical/`](mechanical/README.md) | In-situ probe and at-line indentation station | `README.md` |
| [`robotics/`](robotics/README.md) | UR12e on a MiR250, cell layout, one sample's path | `README.md` |
| [`safety/`](safety/README.md) | Gas safety, interlocks, room layout | `README.md`, `interlocks.md` |
| [`autonomy.md`](autonomy.md) | How the closed loop and the agent operate the instrument | |
| [`integrated/`](integrated/) | Interface check (`check_interfaces.py`, explained in [`../docs/interfaces.md`](../docs/interfaces.md)) and the animated assembly (`animate_assembly.py`, outputs in `out/`) | `out/assembly.mp4` |

Control software is in [`../control/`](../control/README.md) and simulation in
[`../simulation/`](../simulation/plan.md).
