"""The tallest forest a hot-wall tube furnace can grow on the campaign run's truth, with and without water control.

The furnace heats the gas with the substrate (preheat tied to the substrate temperature) and has no He line. Whether
it can set water decides its ceiling, so the twin report compares both (DEC-681).

    python twin/report/furnace_ceiling.py      # -> twin/report/out/standin/furnace_ceilings.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import standin as SI  # noqa: E402

OUT = HERE / "out" / "standin" / "furnace_ceilings.json"
CASES = {
    "water not set (10 ppm), no He": {"f_He": 0.0, "water": 10.0},
    "water set by a bubbler, no He": {"f_He": 0.0},
    "water and He both set": {},
}


def main():
    base = dict(SI.CONV_FIXED)
    res = {}
    try:
        for name, fixed in CASES.items():
            SI.CONV_FIXED = fixed
            r = SI.furnace_max(cache=OUT.parent / f"_furnace_max_{abs(hash(name)) % 10 ** 8}.json")
            res[name] = dict(H_max_um=round(r["H_max_um"], 1), x_star={k: round(v, 4) for k, v in r["x_star"].items()},
                             fixed=fixed, tied=SI.CONV_TIED)
    finally:
        SI.CONV_FIXED = base
        for p in OUT.parent.glob("_furnace_max_*.json"):
            p.unlink()
    out = dict(truth="simulation/campaign/virtual_lab.py (PR 70)",
               true_max_um=round(SI.C.true_max()["H_max_um"], 1), method=SI.furnace_max.__doc__.strip(), cases=res)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1))
    for k, v in res.items():
        print(f"{k}: {v['H_max_um']:,.1f} um")


if __name__ == "__main__":
    main()
