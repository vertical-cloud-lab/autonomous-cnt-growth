"""Table of every steady cell case (out/cell/<level>/*.json) for the README.

    python3 simulation/thermal-fea/cell/summarize.py      # writes out/cell/summary.md and out/cell/summary.json
"""
from __future__ import annotations

import json
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "out" / "cell"
COLS = [("case", "case"), ("level", "mesh"), ("P", "heater W"), ("sub", "substrate center C"),
        ("forest", "forest footprint C (min-max)"), ("glass", "glass max C"), ("gdT", "glass max-min K"),
        ("peek", "PEEK connector C"), ("ft", "feedthrough flange C"), ("cf", "hottest CF joint C"),
        ("kf", "KF FKM rings C"), ("iso", "ISO63 FKM ring C"), ("gate", "gate C"), ("tube", "tube O-ring C"),
        ("coil", "coil W"), ("dTw", "water rise K"), ("out", "convection + radiation W"), ("res", "balance W")]


def row(d):
    r = d["result"]
    e = r["energy_W"]
    s = r.get("substrate", {})
    se = r["seals"]
    j = r["gasket_joint_max"]
    return dict(case=d["case"], level=d["level"], P=e["heater"], sub=s.get("center"),
                forest=f"{s['forest_area_min']}-{s['forest_area_max']}" if s else "-",
                glass=r["glass"]["max"], gdT=r["glass"]["dT_max_min"], peek=se["connector_peek"],
                ft=se["feedthrough_flange"], cf=max(v for v in j.values() if v is not None),
                kf=max(se["inlet_kf_ring"], se["exhaust_kf_ring"]), iso=se["iso63_ring"], gate=se["gate"],
                tube=se["tube_oring"], coil=round(e["coil"], 1), dTw=r["coil_water_rise_K"],
                out=round(e["outside_convection"] + e["outside_radiation"], 1), res=e["residual"])


def main():
    rows = []
    for lvl in ("coarse", "medium", "fine"):
        for f in sorted((OUT / lvl).glob("*.json")):
            d = json.loads(f.read_text())
            if "result" in d and "energy_W" in d.get("result", {}):
                rows.append(row(d))
    lines = ["| " + " | ".join(h for _, h in COLS) + " |", "|" + "---|" * len(COLS)]
    for r in rows:
        lines.append("| " + " | ".join(str(r[k]) for k, _ in COLS) + " |")
    (OUT / "summary.md").write_text("# Steady cases (simulation)\n\n" + "\n".join(lines) + "\n")
    (OUT / "summary.json").write_text(json.dumps(rows, indent=1) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
