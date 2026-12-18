#!/usr/bin/env python3
"""Gas-phase chemistry for an option B case: chem/loop.py's model unchanged (the preheat tube as an isothermal plug
flow when the gas enters hot, then the cell as a stirred tank whose gas reacts in temperature bins taken from the
CFD field), on the B case's latest gas field. Run options/b_post.py first (it writes the gas cell volumes).

    python options/b_chem.py optB2_top950_pre0     # writes options/out/b/optB2_top950_pre0_chem.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "chem"))
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "cht"))
import loop  # noqa: E402

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    loop.OUT = HERE / "out" / "b"
    r = loop.run(sys.argv[1], tag="_chem")
    print(json.dumps({k: r[k] for k in ("cell_residence_s", "tube_residence_s", "volume_above_700C_L",
                                        "chemical_heat_W", "carbon_species_ppm")}))
