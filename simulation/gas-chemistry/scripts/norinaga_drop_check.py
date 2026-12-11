"""Does dropping five reactions from the Norinaga-Deutschmann mechanism change the answer?

detchem2ck.py drops five reactions whose forward rate, as written, is thermodynamically impossible
(DROP there). In DETCHEM they run in partial equilibrium far on the reactant side, so they should carry
almost no net flux. Cantera cannot integrate them with their reverse rates (checked: fails at rtol
1e-9 to 1e-6). Worst case checked here: keep them, irreversible in the direction written (their whole
forward rate and none of the reverse), all five together and one at a time, and rerun V1, V1b and V3.
A reaction whose worst case barely moves the model values cannot matter; for one that does, the
partial-equilibrium argument above is all there is, and the README says so.

    python simulation/gas-chemistry/scripts/norinaga_drop_check.py
"""
from __future__ import annotations

import json
import math
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import detchem2ck
import mechanisms as M
import pfr
import validate as V

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out" / "validation" / "norinaga_drop_check.json"
CASES = ("V1", "V1b", "V3")


def variant_yaml(mode: str) -> Path:
    base = Path(M.yaml_path("norinaga"))
    out = base.parent / f"norinaga_{mode.replace(':', '_')}.yaml"
    if not out.exists():
        src = M.CACHE / "norinaga"
        files = {role: src / url.rsplit("/", 1)[-1] for role, (url, _) in M.REGISTRY["norinaga"]["files"].items()}
        detchem2ck.convert(files["detchem"], files["thermo"], out, dropped_as=mode)
    return out


def job(args):
    tag, path, case = args
    t0 = time.time()
    r = V.CASES[case]({"norinaga": pfr.Model(str(path))})
    return tag, case, r["points"], time.time() - t0


def main():
    paths = {"dropped": Path(M.yaml_path("norinaga")), "kept forward": variant_yaml("forward")}
    for line in sorted(detchem2ck.DROP):
        paths[f"kept forward: line {line} only"] = variant_yaml(f"forward:{line}")
    jobs = [(t, p, c) for t, p in paths.items() for c in CASES]
    with ProcessPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(job, jobs))
    pts = {}
    for tag, case, points, _ in res:
        for p in points:
            key = (case, p["variant"], p.get("T_K", p.get("T_C")), p["species"])
            pts.setdefault(key, {})[tag] = p
    rows, worst = [], {}
    for key, d in pts.items():
        base = d.get("dropped")
        if not base or not base["model"]:
            continue
        for tag, p in d.items():
            if tag == "dropped" or not p["model"]:
                continue
            dl = math.log10(p["model"] / base["model"])
            rows.append({"variant_of_mechanism": tag, "case": key[0], "variant": key[1], "T": key[2],
                         "species": key[3], "model_dropped": base["model"], "model_variant": p["model"],
                         "measured": base.get("measured"), "delta_log10": dl})
            w = worst.setdefault(tag, {})
            w[key[3]] = max(w.get(key[3], 0.0), abs(dl))
    summ = {}
    for tag in paths:
        for case in CASES:
            sub = [d[tag] for k, d in pts.items() if k[0] == case and tag in d and d[tag].get("log10_ratio") is not None]
            by = {}
            for p in sub:
                by.setdefault((p["variant"], p["species"]), []).append(abs(p["log10_ratio"]))
            per = {}
            for (var, sp), v in by.items():
                per.setdefault(var, []).append(sorted(v)[len(v) // 2] if len(v) % 2 else 0.5 * (sorted(v)[len(v) // 2 - 1] + sorted(v)[len(v) // 2]))
            summ.setdefault(tag, {})[case] = {var: float(sorted(v)[len(v) // 2]) if len(v) % 2 else
                                              float(0.5 * (sorted(v)[len(v) // 2 - 1] + sorted(v)[len(v) // 2]))
                                              for var, v in per.items()}
    OUT.write_text(json.dumps({"dropped_reactions": detchem2ck.DROP, "max_abs_delta_log10_by_variant_and_species": worst,
                               "summary_median_abs_log10": summ, "points": rows,
                               "wall_s": {f"{t} {c}": w for t, c, _, w in res}}, indent=1, default=float))
    for tag, w in worst.items():
        print(f"max |delta log10| vs dropped, {tag}:", {k: round(v, 3) for k, v in sorted(w.items(), key=lambda kv: -kv[1])})
    for tag, d in summ.items():
        print(tag, {c: {v: round(x, 3) for v, x in vv.items()} for c, vv in d.items()})


if __name__ == "__main__":
    main()
