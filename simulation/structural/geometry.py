#!/usr/bin/env python3
"""Run 4 (structural): geometry, masses and supports of the growth bench, taken from the growth model's build().

    /tmp/sv/bin/python simulation/structural/geometry.py      # writes out/geometry.json and out/masses.md

One geometry (simulation skill, rule 3): every part, its volume, center of mass and bounding box come from
design/growth/cad/model.py build(Params()) and groups/frame.py layout(), not from typed-in numbers. Parts the CAD
draws as envelopes or "not modeled" get their mass from the maker's data in MASS_OVERRIDES (each with its source);
the rest are volume x density (the growth model's DENSITY table, plus a few materials it lacks).

Each part is then assigned to the support that carries it (cell stands, furnace platform, deck, gas panel, shelf,
controls hangers, frame), by position and by what the CAD says it stands on. Coordinates are the growth model's:
mm, origin at the cell center, +X along the gas flow, -Y toward the robot (front), +Z up.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MODEL = ROOT / "design" / "growth" / "cad" / "model.py"

# extra densities (g/cm3) for materials the growth model's table lacks
EXTRA_DENSITY = {"stainless 18-8": 8.0, "stainless 316": 8.0, "316 SS": 8.0, "316L SS": 8.0, "304L SS": 8.0,
                 "18-8 SS": 8.0, "aluminum": 2.70, "aluminum 5052 / 6061": 2.68, "alumina": 3.9, "PEEK": 1.32,
                 "Kodial glass": 2.23, "stainless flow body": 8.0}

# maker masses for parts drawn as envelopes or not modeled (kg). Agent-proposed values say so; the rest are sourced.
# The furnace: MTI's product page (read 2026-12-11, literature/findings_B.md section 3) gives "Net Weight 35kg" for the
# OTF-1200X-S, whose closed envelope (350 x 390 x 400 mm) matches the CAD; the repo's part.yaml has 18 kg from the
# manual of a sister model (OTF-1200X-S50-LVT). 35 kg is the design value here; 18 kg is run as the low case
# (CNT_FURNACE_KG=18 python geometry.py).
FURNACE_KG = float(os.environ.get("CNT_FURNACE_KG", "35.0"))
MASS_OVERRIDES = {
    # name: (kg, source, confidence)
    "furnace": (FURNACE_KG * 0.70, f"MTI OTF-1200X-S product page, net weight 35 kg (repo part.yaml: 18 kg from the S50-LVT "
                f"manual); {FURNACE_KG:g} kg used, split 70 % base and controls, 20 % chamber, 10 % lid (agent-proposed split)",
                "medium"),
    "furnace_chamber": (FURNACE_KG * 0.20, "as furnace", "medium"),
    "furnace_lid": (FURNACE_KG * 0.10, "as furnace", "medium"),
    "pump": (9.5, "Agilent IDP-3 user manual 699904350 H.00 (2023) Table 1: pump only 9.5 kg (21 lb)", "high"),
    "gate_valve": (5.0, "Lesker AGV0250PVIF product page: 11.0 lb (5.00 kg)", "high"),
    "gate_valve_gate": (0.2, "agent-proposed", "low"),
    "viewport_glass": (0.026, "11.5 cm3 x 2.23 g/cm3 (Kodial)", "high"),
    "pressure_gauge": (0.25, "KJL275808 convection gauge, agent-proposed 0.25 kg", "low"),
    "hygrometer": (0.3, "agent-proposed", "low"),
    "hygrometer_flange": (0.12, "14.8 cm3 x 8.0", "high"),
    "pump_valve": (1.45, "Edwards PV40PKA / Lesker C41411000 manual, 1.45 kg (cad/library/kurt-j-lesker/C41411000/part.yaml)", "high"),
    "pump_valve_solenoid": (0.15, "agent-proposed", "low"),
    "controls_box": (9.0, "Saginaw SCE-16H1208LP: AutomationDirect shipping weight 22 lb (10.0 kg) less about 1 kg of packing; "
                     "the 14-gauge shell's area gives 8.6 kg (agent estimate)", "medium"),
    "controls_subpanel": (1.6, "198.9 cm3 steel x 7.85", "high"),
    "controls_din": (0.21, "26.9 cm3 x 7.85", "high"),
    "contactors": (4 * 0.30, "four WEG CWBS12 safety contactors, about 0.3 kg each (agent-proposed)", "low"),
    "breakers": (0.4, "agent-proposed", "low"),
    "psu_24v": (0.6, "Mean Well HDR-150-24, 0.6 kg class (agent-proposed)", "low"),
    "terminal_blocks": (0.3, "agent-proposed", "low"),
    "limit_controllers": (0.3, "two Omron E5CC, about 0.15 kg each (agent-proposed)", "low"),
    "limit_controller_adapters": (0.02, "agent-proposed", "low"),
    "heater_supply": (1.9, "TDK-Lambda Z+ shortform datasheet: 200 W and 400 W standard body 1.9 kg", "high"),
    "daq": (0.35, "LabJack T7 class, agent-proposed", "low"),
    "gas_manual_valves": (5 * 0.25, "agent-proposed", "low"),
    "gas_valves_sw": (0.9, "agent-proposed", "low"),
    "gas_valves": (0.9, "agent-proposed", "low"),
    "gas_valves_no": (0.45, "agent-proposed", "low"),
    "gas_valves_deck": (0.45, "agent-proposed", "low"),
    "gas_valves_no_deck": (0.45, "agent-proposed", "low"),
    "vent_valve": (1.5, "Lesker ASVQF25-24DC solenoid vent valve: agent-proposed 1.5 kg (the CAD envelope is solid, 5.9 kg)", "low"),
    "exhaust_line": (0.45, "Lesker MH-QF-B24 hydroformed bellows, 24 in., 1 in. ID, 0.008 in. wall, with KF25 flanges: agent-proposed "
                     "0.45 kg (the CAD check envelope is solid)", "low"),
    "gas_lines": (0.365, "45.6 cm3 of 316 tubing x 8.0 g/cm3", "high"),
    "gas_kf_ring": (0.02, "agent-proposed", "low"),
}
for _m in ("mfc_c2h4", "mfc_h2", "mfc_o2mix", "mfc_he", "mfc_ar"):
    MASS_OVERRIDES[_m] = (0.544, "Alicat MC table, about 1.2 lb for 100 SCCM to 20 SLPM (cad/library/alicat/*/part.yaml mass_g 544); "
                          "the CAD body is solid", "high")
# what each support group carries (by name prefix); parts not listed are placed by position in assign()
SUPPORTS = {
    "cell_stands": ["cell_cross", "inlet_adapter", "hw_inlet_kf", "tube_seal", "gate_adapter", "gate_ring", "gate_valve",
                    "gate_valve_gate", "gate_claws", "viewport", "top_", "hw_", "cooling_coil", "heater", "stage_",
                    "carrier", "substrate", "exhaust_adapter", "exhaust_cross", "pressure_gauge", "exhaust_blank",
                    "hygrometer", "vent_", "inlet_cap", "preheat_tube"],
    "furnace_platform": ["furnace"],
    "gas_panel": ["mfc_", "gas_"],
    "shelf": ["pump", "heater_supply", "daq"],
    "controls_hangers": ["controls_", "contactors", "breakers", "psu_24v", "terminal_blocks", "limit_controller"],
}


def load_model():
    spec = importlib.util.spec_from_file_location("growth_model", MODEL)
    m = importlib.util.module_from_spec(spec)
    sys.modules["growth_model"] = m
    spec.loader.exec_module(m)
    return m


def assign(name: str, bom: str | None) -> str:
    if name.startswith(("frame", "deck", "shelf", "gas_panel_posts", "gas_panel_screws", "cell_stand", "furnace_riser",
                        "furnace_shims", "controls_hangers", "controls_hanger_screws", "shelf_screws", "deck_screws")):
        return "structure"
    if name in ("gas_panel",):
        return "structure"
    if name.startswith(("pump_valve", "drop_reducer", "pump_reducer", "exhaust_line", "hw_drop_kf")):
        return "exhaust_drop"           # hangs between the cell's exhaust cross and the pump (bellows)
    for sup, prefixes in SUPPORTS.items():
        if any(name.startswith(pp) for pp in prefixes):
            if sup == "gas_panel" and name.endswith("_deck"):
                return "deck"
            if sup == "cell_stands" and name.startswith("heater_supply"):
                continue
            return sup
    return "deck"


def main():
    t0 = time.time()
    m = load_model()
    p = m.Params()
    P = m.build(p)
    dens = dict(m.DENSITY)
    dens.update(EXTRA_DENSITY)
    parts = []
    for name, d in P.items():
        wp = d["shape"]
        sols = [s for v in wp.vals() for s in (v.Solids() if hasattr(v, "Solids") else [v])]
        V = sum(s.Volume() for s in sols)                      # mm3
        if V <= 0:
            continue
        # volume-weighted center of mass of the solids
        cx = cy = cz = 0.0
        for s in sols:
            c = s.Center()
            w = s.Volume()
            cx, cy, cz = cx + c.x * w, cy + c.y * w, cz + c.z * w
        com = (cx / V, cy / V, cz / V)
        bb = wp.val().BoundingBox() if len(wp.vals()) == 1 else None
        if bb is None:
            import cadquery as cq
            bb = cq.Compound.makeCompound(sols).BoundingBox()
        mat = d.get("material")
        if name in MASS_OVERRIDES:
            kg, src, conf = MASS_OVERRIDES[name]
        elif mat in dens:
            kg, src, conf = V / 1000.0 * dens[mat] / 1000.0, f"CAD volume x {dens[mat]} g/cm3 ({mat})", "high"
        else:
            kg, src, conf = None, f"no density for '{mat}'", "none"
        parts.append(dict(name=name, bom=d.get("bom"), material=mat, volume_cm3=round(V / 1000, 2),
                          mass_kg=None if kg is None else round(kg, 4), mass_source=src, confidence=conf,
                          com_mm=[round(v, 1) for v in com],
                          bbox_mm=[round(v, 1) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)],
                          support=assign(name, d.get("bom"))))
    frame = m.load_group("frame")
    lay = frame.layout(p, P)
    fp = frame.FP
    ctrl = m.load_group("controls")
    geo = dict(
        params=dict(z_deck=p.z_deck, deck_t=p.deck_t, deck_x0=p.deck_x0, deck_x1=p.deck_x1, deck_y=p.deck_y,
                    leg_h=p.leg_h, shelf_z=p.shelf_z, cross_c2f=p.cross_c2f, cf45_od=p.cf45_od),
        frame=dict(s=fp.s, x_mid=fp.x_mid, x_cross=list(fp.x_cross), x_cross_shelf=list(fp.x_cross_shelf),
                   x_seam=fp.x_seam, plate_t_shelf=fp.plate_t_shelf, plate_t_panel=fp.plate_t_panel,
                   panel_x=list(fp.panel_x), panel_top=fp.panel_top, stand_w=fp.stand_w, stand_d=fp.stand_d,
                   stand_top=fp.stand_top, riser_t=fp.riser_t, foot_gap=fp.foot_gap,
                   legs=[list(v) for v in lay.legs], rails=[list(r) for r in lay.rails],
                   riser_posts=[list(v) for v in lay.riser_posts], riser_size=list(lay.riser_size),
                   furnace_shim=lay.furnace_shim, brackets=lay.brackets, tnuts=lay.tnuts, screws=lay.screws),
        controls=dict(ENCL=list(getattr(ctrl, "ENCL", ())), Y_RAIL_FACE=getattr(ctrl, "Y_RAIL_FACE", None)),
        parts=parts,
    )
    git = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True).stdout.strip()
    geo["provenance"] = dict(model=str(MODEL.relative_to(ROOT)), commit=git,
                             model_sha256=hashlib.sha256(MODEL.read_bytes()).hexdigest()[:16],
                             frame_sha256=hashlib.sha256((MODEL.parent / "groups" / "frame.py").read_bytes()).hexdigest()[:16],
                             run_s=round(time.time() - t0, 1))
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    (out / "geometry.json").write_text(json.dumps(geo, indent=1))
    # summary by support
    from collections import defaultdict
    tot = defaultdict(float)
    for q in parts:
        if q["mass_kg"]:
            tot[q["support"]] += q["mass_kg"]
    lines = ["# Masses by support (geometry.py)", "",
             f"From `{geo['provenance']['model']}` build() at {git}; simulation input, not measured.", "",
             "| Support | Mass (kg) |", "|---|---|"]
    lines += [f"| {k} | {v:.2f} |" for k, v in sorted(tot.items(), key=lambda kv: -kv[1])]
    lines += [f"| **total** | **{sum(tot.values()):.2f}** |", "", "| Part | Support | Mass (kg) | CoM x, y, z (mm) | Source |",
              "|---|---|---|---|---|"]
    for q in sorted(parts, key=lambda q: (q["support"], -(q["mass_kg"] or 0))):
        lines.append(f"| {q['name']} | {q['support']} | {q['mass_kg']} | {q['com_mm']} | {q['mass_source']} ({q['confidence']}) |")
    (out / "masses.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:16]))
    print(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
