"""Cross-check of the simulation wave's thermal, flow and power runs against each other and against run 10's data.

Runs read: 1 (thermal FEA, simulation/thermal-fea), 2 (CFD, simulation/cfd), 3 (gas chemistry,
simulation/gas-chemistry), 4 (structural, simulation/structural), 5 (power and utilities,
simulation/power-utilities), the earlier reactor hand calculation (simulation/reactor), run 10's validation data
(simulation/validation-data) and the design records (requirements, interfaces, envelope, safety, growth CAD).

Every number in the tables is read from a committed output (JSON, CSV, YAML) where one exists. Numbers that exist
only in prose or as a script default are read with a regular expression from the line that states them (`prose()`),
so each carries its file:line and fails loudly if the line changes. The few inputs this script adds itself are in
the block marked HAND-CALCULATION INPUTS, each with its basis.

Writes, next to this file:
    out/crosscheck.json   every row (values, sources, kinds, verdicts) and the hand calculations
    out/tables.md         the tables, also written into README.md between the TABLES markers
    out/fig_crosscheck.png the summary figure (labeled "simulation")

    python simulation/integration/xcheck-thermal-flow-power/crosscheck.py   (numpy, matplotlib)

Kinds: [sim] simulation result, [hand] hand calculation (here or in a run), [pub] published or maker's data,
[design] design record (requirement, interface, CAD parameter). Nothing here is a measurement.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import re
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / "out"

R1 = "simulation/thermal-fea"
R2 = "simulation/cfd"
R3 = "simulation/gas-chemistry"
R4 = "simulation/structural"
R5 = "simulation/power-utilities"
R10 = "simulation/validation-data"


# ----------------------------------------------------------------------------------------------------- reading helpers
def text(path: str) -> list[str]:
    return (ROOT / path).read_text().splitlines()


def jload(path: str):
    return json.loads((ROOT / path).read_text())


def line_of(path: str, pattern: str, after: str | None = None, last: bool = False) -> int:
    """1-based line of the first match of `pattern`, searching from the first (or last) match of `after` if given."""
    lines = text(path)
    start = 0
    if after is not None:
        hits = [i for i, l in enumerate(lines) if re.search(after, l)]
        start = hits[-1] if last else hits[0]
    for i in range(start, len(lines)):
        if re.search(pattern, lines[i]):
            return i + 1
    raise KeyError(f"{pattern!r} not found in {path}")


def ref(path: str, pattern: str, after: str | None = None, last: bool = False) -> str:
    return f"{path}:{line_of(path, pattern, after, last)}"


def prose(path: str, pattern: str, group: int = 1, cast=float, after: str | None = None):
    """PROSE CONSTANT: a number that exists only in a README, a script default or a design record."""
    lines = text(path)
    start = 0
    if after is not None:
        start = next(i for i, l in enumerate(lines) if re.search(after, l))
    for i in range(start, len(lines)):
        m = re.search(pattern, lines[i])
        if m:
            return cast(m.group(group).replace(",", "")), f"{path}:{i + 1}"
    raise KeyError(f"{pattern!r} not found in {path}")


def sha256(path: str) -> str:
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def read_csv(path: str) -> list[dict]:
    with open(ROOT / path) as f:
        return list(csv.DictReader(l for l in f if not l.startswith("#")))


# -------------------------------------------------------------------------------------------------------- table model
class V:
    """A value with its unit, source (file:line) and kind (sim, hand, pub, design)."""

    def __init__(self, value, unit: str, src: str, kind: str, note: str = ""):
        self.value, self.unit, self.src, self.kind, self.note = value, unit, src, kind, note

    def show(self) -> str:
        v = self.value
        if v is None:
            s = "-"
        elif isinstance(v, float):
            s = f"{v:.3g}" if abs(v) < 10 else f"{v:,.1f}" if abs(v) < 1000 else f"{v:,.0f}"
            s = s.rstrip("0").rstrip(".") if "." in s and abs(v) >= 10 else s
        else:
            s = str(v)
        u = f" {self.unit}" if self.unit else ""
        n = f" ({self.note})" if self.note else ""
        src = f" `{self.src}`" if self.src and self.src != "-" else ""
        return f"{s}{u}{n} [{self.kind}]{src}"

    def js(self) -> dict:
        return {"value": self.value, "unit": self.unit, "src": self.src, "kind": self.kind, "note": self.note}


TABLES: dict[str, dict] = {}


def VP(pr: tuple, unit: str, kind: str, note: str = "") -> V:
    """V from a prose() result (value, file:line)."""
    return V(pr[0], unit, pr[1], kind, note)


def table(key: str, title: str, x: str, y: str, intro: str = ""):
    TABLES[key] = {"title": title, "x": x, "y": y, "intro": intro, "rows": []}


def row(key: str, quantity: str, xv: V, yv: V, within: str, verdict: str, diff: str | None = None):
    if diff is None:
        if isinstance(xv.value, (int, float)) and isinstance(yv.value, (int, float)) and xv.unit == yv.unit:
            d = yv.value - xv.value
            pct = 100 * d / xv.value if xv.value else float("nan")
            diff = f"{d:+.3g} {xv.unit} ({pct:+.0f} %)"
        else:
            diff = "see verdict"
    TABLES[key]["rows"].append({"quantity": quantity, "x": xv, "y": yv, "diff": diff, "within": within,
                                "verdict": verdict})


HAND: dict[str, dict] = {}     # hand calculations done here, with their inputs and results


def hand(key: str, **kw):
    HAND[key] = kw
    return kw


# ===================================================================================================== HAND-CALCULATION
# INPUTS added by this cross-check (everything else is read from the runs' files)
T_ROOM = 22.0                      # C, room (run 1's and run 5's value)
ALPHA_STEEL_SHELL = 12e-6          # 1/K, painted carbon-steel furnace shell (agent-proposed; not in run 10's tables)
STACK_TOTAL_MM = 106.1 - 12.0      # stage flange center face (z = -106.1) to button face (z = -12): run 1 geometry.py
FURNACE_AXIS_ABOVE_FEET_MM = 282.8  # design/growth/cad/groups/frame.py comment (MTI tube axis above its feet)
GROWTH_WINDOW_S = (557.0 + 300.0, 557.0 + 300.0 + 600.0)  # run 1's ramp end + 5 min reduce, then 10 min growth


# ======================================================================================================================
def main():
    OUT.mkdir(exist_ok=True)

    # ------------------------------------------------------------------------------------------------ run 1 numbers
    c950 = f"{R1}/out/cell/coarse/h2ar60_950_bare.json"
    c750 = f"{R1}/out/cell/coarse/h2ar60_750_bare.json"
    c550 = f"{R1}/out/cell/coarse/h2ar60_550_bare.json"
    cA750 = f"{R1}/out/cell/coarse/byuA_750_bare.json"
    cA750RH = f"{R1}/out/cell/coarse/byuA_750_bare_RH.json"
    c950RH = f"{R1}/out/cell/coarse/h2ar60_950_bare_RH.json"
    c1100 = f"{R1}/out/cell/coarse/h2ar60_1100_bare.json"
    c1200 = f"{R1}/out/cell/coarse/h2ar60_1200_bare.json"
    cinf = f"{R1}/out/cell/coarse/infil_900_bare.json"
    r1 = {k: jload(p) for k, p in dict(c950=c950, c750=c750, c550=c550, cA750=cA750, cA750RH=cA750RH,
                                         c950RH=c950RH, c1100=c1100, c1200=c1200, cinf=cinf).items()}

    def r1_src(case_path, key, sub=None):
        if sub is None:
            return ref(case_path, rf'"{key}"')
        return ref(case_path, rf'"{sub}"', after=rf'"{key}"')

    # substrate center and heater power against set point (H2/Ar 60/40), for interpolation
    sp = np.array([550.0, 750.0, 950.0, 1100.0, 1200.0])
    sub = np.array([r1[k]["result"]["substrate"]["center"] for k in ("c550", "c750", "c950", "c1100", "c1200")])
    pw = np.array([r1[k]["result"]["energy_W"]["heater"] for k in ("c550", "c750", "c950", "c1100", "c1200")])
    coil = np.array([r1[k]["result"]["energy_W"]["coil"] for k in ("c550", "c750", "c950", "c1100", "c1200")])
    sp_for_750 = float(np.interp(750.0, sub, sp))
    p_for_750 = float(np.interp(750.0, sub, pw))
    coil_for_750 = float(np.interp(750.0, sub, coil))
    sp_for_900 = float(np.interp(900.0, sub, sp))
    p_for_900 = float(np.interp(900.0, sub, pw))
    R1_INTERP = f"{R1}/out/cell/coarse/h2ar60_{{550,750,950,1100,1200}}_bare.json"
    hand("run1_interpolated_750C_substrate",
         basis="linear interpolation of run 1's H2/Ar 60/40 steady cases (set points 550-1200 C) in substrate temperature",
         set_point_C=sp_for_750, heater_W=p_for_750, coil_W=coil_for_750,
         set_point_for_900C_substrate_C=sp_for_900, heater_for_900C_substrate_W=p_for_900,
         sources=[c550, c750, c950, c1100, c1200])

    # ------------------------------------------------------------------------------------------------ run 2 numbers
    s2 = f"{R2}/cell3d/out/summary_base-m4.json"
    S2 = jload(s2)
    cc2 = f"{R2}/cell3d/out/coupon_conduction_base-m4.json"
    CC2 = jload(cc2)
    btn2_c = CC2["runs"]["coupon centered on the button (y = 0)"]["T_button_K"] - 273.15
    btn2_off = CC2["runs"]["nominal (CFD h, coupon at y = 4 mm)"]["T_button_K"] - 273.15
    rng2_c = CC2["runs"]["coupon centered on the button (y = 0)"]["coupon_range_K"]
    rng2_off = CC2["runs"]["nominal (CFD h, coupon at y = 4 mm)"]["coupon_range_K"]
    ex2 = f"{R2}/tube/out/exposure_byuA-1200sccm-750C-medium.json"
    EX2 = jload(ex2)
    prof = f"{R2}/out/profiles.csv"
    htc2 = f"{R2}/cell3d/out/htc_base-m4.csv"
    q_gas2 = S2["heat_to_gas_W"]
    q_stage2 = q_gas2["heater"] + q_gas2["carrier"] + q_gas2["substrate"]
    T_btn2, src_btn2 = prose(f"{R2}/README.md", r"heater button (\d+) K", after=r"Boundary conditions")
    T_car2, src_car2 = prose(f"{R2}/README.md", r"carrier (\d+) K", after=r"Boundary conditions")
    T_wall2, src_wall2 = prose(f"{R2}/README.md", r"top blank (\d+) K", after=r"Boundary conditions")
    T_win2, src_win2 = prose(f"{R2}/README.md", r"the window (\d+) K", after=r"Boundary conditions")
    T_tubewall2, src_tubewall2 = prose(f"{R2}/README.md", r"tube's outer wall (\d+) K", after=r"Boundary conditions")

    # film coefficients from run 2's CSV (face means; faces are of near-equal size on the 1 mm refinement)
    hs = {0: [], 1: []}
    with open(ROOT / htc2) as f:
        for l in f:
            if l.startswith("#") or not l.strip():
                continue
            parts = l.strip().split(",")
            hs[int(parts[0])].append(float(parts[6]))
    h_coupon2 = float(np.mean(hs[0]))
    h_carrier2 = float(np.mean(hs[1]))

    # tube outlet gas temperature from profiles.csv
    P = read_csv(prof)
    rows750 = [r for r in P if r["case"] == "byuA-1200sccm-750C"]
    T_out_tube = float(rows750[-1]["T_bulk_K"]) - 273.15
    x_out_tube = float(rows750[-1]["x_mm"])
    out_line = line_of(prof, rf"^byuA-1200sccm-750C,.*,{rows750[-1]['x_mm']},")

    # ------------------------------------------------------------------------------------------------ run 3 numbers
    cr3 = f"{R3}/out/cfd_rerun/cfd_rerun.json"
    CR3 = jload(cr3)
    rtd3 = f"{R3}/out/cfd_rerun/tube_rtd.json"
    RTD3 = jload(rtd3)
    var3 = f"{R3}/out/cfd_rerun/tube_variants.json"
    cex3 = f"{R3}/out/cell/cell_exposure.json"
    CEX3 = jload(cex3)

    # hash audit: every (file, sha256) pair run 3 recorded against the file as committed now
    audit = []
    def walk(o):
        if isinstance(o, dict):
            f = o.get("file") or o.get("path") or (o.get("source") if isinstance(o.get("source"), str) else None)
            if f and "sha256" in o and isinstance(o["sha256"], str):
                audit.append((f, o["sha256"]))
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    for p in (cr3, rtd3, var3, cex3):
        walk(jload(p))
    audit = sorted(set(audit))
    audit_res = [{"file": f, "recorded": h[:12], "now": sha256(f)[:12] if (ROOT / f).exists() else "missing",
                  "match": (ROOT / f).exists() and sha256(f) == h} for f, h in audit]
    n_match = sum(a["match"] for a in audit_res)
    # for the stale cell summaries: did the hot-exposure times run 3 copied change?
    stale_ok = []
    for case in ("base", "purge200"):
        src = CEX3["sources"][case]["path"]
        cur = jload(src)["hot_exposure"]
        tops = [100, 200, 300, 400, 500, 600, 700]
        now = {(float(lo), float(lo + 100 if lo < 700 else 750)): cur[f"above_{lo}C"]["mean_time_s"]
               - (cur[f"above_{lo + 100}C"]["mean_time_s"] if lo < 700 else 0.0) for lo in tops}
        used = {(b["lo_C"], b["hi_C"]): b["time_s"] for b in CEX3["bands"][case]}
        stale_ok.append(max(abs(now[k] - used[k]) for k in used))
    stale_note = (f"{len(audit_res) - n_match} stale: run 2 rewrote summary_base-m4 and summary_purge200-m4 at "
                  "893347f after run 3 read them at 70cf57f; the hot-exposure times run 3 used are unchanged "
                  f"(largest difference {max(stale_ok):.1e} s, checked here); only the purge case's tracer fields "
                  "changed, which run 3 does not use")

    cfdcsv3 = f"{R3}/out/cfd_rerun/cfd_rerun.csv"
    own3 = next(r for r in read_csv(cfdcsv3) if r["case"] == "byuA-1200sccm-750C" and r["mech"] == "creck"
                and r["reading"] == "D own nominal")
    own3_line = line_of(cfdcsv3, r"^byuA-1200sccm-750C,creck,D own nominal")
    s2flow3 = f"{R3}/out/sweeps/S2_flow.csv"
    s2r = next(r for r in read_csv(s2flow3) if r["mech"] == "creck" and r["bracket"] == "nominal"
               and float(r["sccm"]) == 1200.0 and float(r["t_pre_C"]) == 750.0)
    s2r_line = line_of(s2flow3, r"^creck,nominal,3.66,750.0,750.0,0.2,1200.0,")

    # ------------------------------------------------------------------------------------------------ run 5 numbers
    sh5 = f"{R5}/out/stage_heater_nominal.json"
    SH5 = jload(sh5)
    tab5 = SH5["table"]
    grow750 = next(r for r in tab5 if r["case"].startswith("grow") and r["t_sub_c"] == 750.0)
    byu750 = next(r for r in tab5 if r["case"].startswith("BYU-type") and r["t_sub_c"] == 750.0)
    inf900 = next(r for r in tab5 if r["case"].startswith("infiltrate") and r["t_sub_c"] == 900.0)
    grow_src = ref(sh5, r'"p_el_w"', after=r'"case": "grow Ar 400 / H2 200 / C2H4 100"')
    btn_src = ref(sh5, r'"t_btn_c"', after=r'"case": "grow Ar 400 / H2 200 / C2H4 100"')
    cur_src = ref(sh5, r'"current_a"', after=r'"case": "grow Ar 400 / H2 200 / C2H4 100"')
    rm5 = f"{R5}/out/run_model.json"
    RM5 = jload(rm5)
    out5 = f"{R5}/out/output.json"
    O5 = jload(out5)
    fur5 = f"{R5}/out/furnace_nominal.json"
    F5 = jload(fur5)
    C_stage5, src_C5 = prose(f"{R5}/model/stage_heater.py", r"heat_capacity: float = ([\d.]+)")
    gap5, src_gap5 = prose(f"{R5}/model/stage_heater.py", r"gap: float = ([\d.e-]+)")
    p5, src_p5 = prose(f"{R5}/model/stage_heater.py", r"p_pa: float = ([\d.e]+)")
    imax5, src_imax5 = prose(f"{R5}/model/stage_heater.py", r"i_max: float = ([\d.]+)")
    vol5, src_vol5 = prose(f"{R5}/model/run_model.py", r"^CELL_VOLUME_L = ([\d.]+)")
    cool_to5, src_coolto5 = prose(f"{R5}/model/run_model.py", r"cool_to: float = ([\d.]+)")
    fw_lo5, src_fw5 = prose(f"{R5}/README.md", r"Share of stage power into the water \| ([\d.]+) to")
    fw_hi5, _ = prose(f"{R5}/README.md", r"Share of stage power into the water \| [\d.]+ to ([\d.]+)")
    fw_nom5 = RM5["settings_nominal"]["f_water"]
    ts5 = f"{R5}/out/timeseries_run_fast.csv"
    TS5 = read_csv(ts5)
    cool5 = [(float(r["t_min"]), float(r["stage_T_c"])) for r in TS5 if r["phase"] == "cool"]
    cool5_raw = [r["t_min"] for r in TS5 if r["phase"] == "cool"]
    t0c = cool5[0][0] - (cool5[1][0] - cool5[0][0])
    cool5 = [(t - t0c, T) for t, T in cool5]
    grow5 = [float(r["stage_T_c"]) for r in TS5 if r["phase"] == "grow"]

    def t_below(series, thr):
        for t, T in series:
            if T <= thr:
                return t
        return float("nan")

    def ts5_ref(thr):
        for (t, T), raw in zip(cool5, cool5_raw):
            if T <= thr:
                return ref(ts5, rf"^{re.escape(raw)},cool,")
        return ts5

    # ------------------------------------------------------------------------------------------------ run 1 transients
    tr1 = f"{R1}/out/cell/transients.json"
    TR1 = jload(tr1)
    cd1p = f"{R1}/out/cell/coarse/cooldown_950_ar_dt30.json"
    CD1 = jload(cd1p)["history"]
    cd1 = [(0.0, r1["c950"]["result"]["substrate"]["center"])] + [(h["t_s"] / 60, h["substrate"]["center"]) for h in CD1]
    # late-time fit T = T_inf + A exp(-t/tau) over the last 12 min (T_inf = room), extrapolated to 50 C
    tl = np.array([t for t, _ in cd1 if t >= 18.0])
    Tl = np.array([T for t, T in cd1 if t >= 18.0])
    slope, icpt = np.polyfit(tl, np.log(Tl - T_ROOM), 1)
    tau1 = -1 / slope
    t50_1 = (math.log(50.0 - T_ROOM) - icpt) / slope
    t60_1 = (math.log(60.0 - T_ROOM) - icpt) / slope
    hand("run1_cooldown_extrapolation",
         basis="least-squares fit of ln(T - 22 C) against t over run 1's cool-down history from 18 to 30 min "
               "(Ar, heater off, from the 950 C set point), extrapolated",
         tau_min=tau1, t_to_60C_min=t60_1, t_to_50C_min=t50_1, source=cd1p)

    # ------------------------------------------------------------------------------------------------ run 4 numbers
    ma4 = f"{R4}/out/masses.md"
    m_fur4, src_mfur4 = prose(ma4, r"\| furnace_platform \| ([\d.]+) \|")
    ck4 = f"{R4}/out/checks.json"
    CK4 = jload(ck4)
    coll = {(r["config"], r["case"]): r["relative_mm"] for r in CK4["tube"]}
    clear4 = CK4["tube"][0]["clearance_mm"]
    coll_src = ref(ck4, r'"relative_mm"', after=r'"config": "recommended",')

    # stage masses from run 4's CAD mass table (for the heat capacity check)
    def mass(name):
        return prose(ma4, rf"\| {name} \| cell_stands \| ([\d.]+) \|")

    m_btn, src_mbtn = mass("heater_body")
    m_car, src_mcar = mass("carrier")
    m_clx, _ = mass("stage_clamp_px")
    m_clm, _ = mass("stage_clamp_mx")
    m_scr, _ = mass("stage_screws")
    m_pl, src_mpl = mass("stage_plate")
    m_po, src_mpo = mass("stage_posts")

    # ------------------------------------------------------------------------------------------------ run 10 numbers
    pr10 = f"{R10}/thermal/part_ratings_compiled.csv"
    PR10 = read_csv(pr10)
    vend = {}
    for T in (800, 1000, 1200):
        for q in ("voltage", "current", "power"):
            rr = next(r for r in PR10 if r["bom_id"] == "G11" and r["property"] == f"estimated operation at {T} C: {q}")
            vend[(T, q)] = float(rr["limit_value"])
    vend_src = ref(pr10, r"estimated operation at 800 C: current")
    becu_I, src_becu = prose(pr10, r"101470-03 inline power connection \(BeCu\),connector,maximum current,(\d+)")
    pins_I, src_pins = prose(pr10, r"power pins \(Ni-Fe alloy, Au plated\)\",current rating,(\d+)")
    rating_T, src_rating = prose(pr10, r"102746-01 1.0 in. button heater,heater,rated temperature,(\d+)")
    # vendor resistance R(T) = V/I, quadratic fit (as run 5 does), to turn power into current
    Tv = np.array([800.0, 1000.0, 1200.0])
    Rv = np.array([vend[(T, "voltage")] / vend[(T, "current")] for T in Tv])
    Rfit = np.polyfit(Tv, Rv, 2)

    def R_of(T):
        return float(np.polyval(Rfit, T))

    def I_of(Pw, T):
        return math.sqrt(Pw / R_of(T))

    # CTE tables from run 10
    al = read_csv(f"{R10}/thermal/materials_al6061t6.csv")
    al_T = np.array([float(r["T_C"]) for r in al if r.get("CTE_mean_um_mK")])
    al_a = np.array([float(r["CTE_mean_um_mK"]) for r in al if r.get("CTE_mean_um_mK")])
    ss = [r for r in read_csv(f"{R10}/thermal/materials_ss304_316.csv")
          if r.get("CTE_mean_um_mK") and r["grade"].startswith("304L")]
    ss_T = np.array([float(r["T_C"]) for r in ss])
    ss_a = np.array([float(r["CTE_mean_um_mK"]) for r in ss])
    a_al = lambda T: float(np.interp(T, al_T, al_a)) * 1e-6          # noqa: E731
    a_ss_kim = lambda T: float(np.interp(T, ss_T, ss_a)) * 1e-6      # noqa: E731 (Kim 1975, run 10; low)
    ss_hi, src_ss_hi = prose(f"{R1}/literature/properties.yaml", r"at_300_800_1200K: \[null, ([\d.]+), null\]",
                             after=r"cte_mean_clf2021")                 # CLF 2021 at 800 K (run 1's table; high)
    al2o3 = read_csv(f"{R10}/thermal/materials_alumina.csv")
    a_alu = {float(r["temp_high_c"]): float(r["value"]) for r in al2o3
             if r["property"] == "cte_mean" and r["grade"] == "CoorsTek AD-995-I2"}
    a_alumina = lambda T: float(np.interp(T, sorted(a_alu), [a_alu[k] for k in sorted(a_alu)])) * 1e-6  # noqa: E731

    # ================================================================================================= TABLE A
    table("A", "Run 2 (CFD) into run 3 (gas chemistry)", "Run 2", "Run 3",
          "Which run 2 outputs run 3's final results used, and the residence and hold-up each assumed.")
    hdr = text(prof)[0]
    ver2 = re.search(r"VERSION ([\d.]+)", hdr).group(1)
    ver3 = re.search(r"VERSION ([\d.]+)", CR3["header"]).group(1)
    row("A", "profiles.csv version used", V(ver2, "", f"{prof}:1", "sim"), V(ver3, "", ref(cr3, r'"header"'), "sim"),
        "yes", "Same version (1.1, 13 cases).", diff="none")
    row("A", "profiles.csv SHA-256", V(sha256(prof)[:12], "", prof, "sim", "hashed now"),
        V(CR3["sha256"][:12], "", ref(cr3, r'"sha256"'), "sim", "recorded by run 3"),
        "yes", "Identical: run 3's chemistry on run 2's field ran on the committed file.", diff="none")
    row("A", f"Run 2 files run 3 recorded by hash ({len(audit_res)} files: tube profiles, exposure walks, cell summaries)",
        V(f"{len(audit_res)} committed", "", f"{R2}/", "sim"), V(f"{n_match} of {len(audit_res)} match", "",
                                                                    f"{rtd3}, {var3}, {cex3}", "sim"),
        "yes (values)" if max(stale_ok) < 1e-9 else "no",
        ("Every hash matches the committed file." if n_match == len(audit_res) else
         stale_note + ". Rerun `cell_exposure.py` to refresh the hashes; no number moves."),
        diff="none" if n_match == len(audit_res) else f"{len(audit_res) - n_match} hashes differ")
    row("A", "Preheat: gas time in the 200 mm heated zone, 1200 sccm BYU A, 750 C",
        V(EX2["heated"]["mean"], "s", ref(ex2, r'"mean"', after=r'"heated"'), "sim", "exposure walk"),
        V(66.0 / (1200 / 60 * (750 + 273.15) / 273.15), "s",
          ref("requirements/requirements.yaml", r"66.0 cm3 heated, so 0.88 s"), "hand",
          "66.0 cm3 over the flow at 750 C, 1 atm; REQ-302 note and simulation/reactor method"),
        "yes (2.6 %)", "Agree: plug flow over the heated volume misses only the profile ends (run 2's own reading).")
    meth3 = prose(f"{R3}/README.md", r"^\| run 2 field v1\.1, bulk \| (\S+) \|", cast=str)
    row("A", "Preheat: time within 50 K of the set point",
        V(EX2["w50"]["mean"], "s", ref(ex2, r'"mean"', after=r'"w50"'), "sim", "exposure walk, with diffusion"),
        V(float(own3["t_within_50K_s"]), "s", f"{cfdcsv3}:{own3_line}", "sim", "run 3's own nominal plug flow"),
        "yes", f"Run 3's nominal wall model holds the gas "
               f"{100 * (float(own3['t_within_50K_s']) / EX2['w50']['mean'] - 1):.0f} % longer than run 2's walk and "
               f"{100 * (float(own3['t_within_50K_s']) / float(own3['run2_t_bulk_within_50K_s']) - 1):.0f} % longer "
               f"than run 2's bulk ({float(own3['run2_t_bulk_within_50K_s']):.3f} s in the same row); run 3 carries "
               f"the difference as a stated {meth3[0]} decade term on methane (`{meth3[1]}`). No change.")
    row("A", "Preheat: time within 25 K of the set point (REQ-302's 1 s)",
        V(EX2["w25"]["mean"], "s", ref(ex2, r'"mean"', after=r'"w25"'), "sim"),
        V(0.88, "s", ref("requirements/requirements.yaml", r"66.0 cm3 heated, so 0.88 s"), "hand",
          "REQ-302 note counts the heated zone, not 25 K"),
        "n/a (different definitions)", "Both say REQ-302 fails at 1200 sccm; quote 0.66 s (within 25 K) or 0.90 s "
                                       "(heated zone), not 0.88 s, with the definition stated.", diff="-")
    row("A", "Tube transit, inlet to cell (gas switch delay, REQ-304)",
        V(EX2["transit"]["mean"], "s", ref(ex2, r'"mean"', after=r'"transit"'), "sim"),
        V(float(s2r["t_tube_s"]), "s", f"{s2flow3}:{s2r_line}", "sim", "run 3 plug flow, S2 sweep"),
        "yes", "Agree within 2 %.")
    row("A", "Gas temperature entering the cell (tube outlet, x = -32 mm)",
        V(T_out_tube, "C", f"{prof}:{out_line}", "sim"),
        V("run 2's cell field", "", ref(f"{R3}/README.md", r"Here the tube's exit gas is held for each band"), "sim",
          "run 3 holds the tube's exit gas in run 2's cell temperature bands; no inlet temperature of its own"),
        "yes", "Consistent: run 3 takes the cell's temperatures from run 2. Run 1's 250 C tube tip (table B) would "
               "warm it to 60 to 90 C (run 2's estimate), below any band run 3 counts (100 C and up).", diff="-")
    bands3 = {(b["lo_C"], b["hi_C"]): b["time_s"] for b in CEX3["bands"]["base"]}
    he2 = S2["hot_exposure"]
    row("A", "Cell: time above 600 C per parcel",
        V(he2["above_600C"]["mean_time_s"], "s", ref(s2, r'"mean_time_s"', after=r'"above_600C"'), "sim"),
        V(bands3[(600.0, 700.0)] + bands3[(700.0, 750.0)], "s", ref(cex3, r'"lo_C": 600.0', after=r'"bands"'), "sim",
          "600-700 plus 700-750 band"),
        "yes", "Run 3 took run 2's bands exactly.")
    row("A", "Cell: hold-up (mass of gas over mass flow) at 1200 sccm",
        V(he2["hold_up_over_throughput_s"], "s", ref(s2, r'"hold_up_over_throughput_s"'), "sim"),
        V(CEX3["sources"]["base"]["hold_up_over_throughput_s"], "s", ref(cex3, r'"hold_up_over_throughput_s"'), "sim"),
        "yes", "Same file (hash matches).")
    row("A", "Cell gas volume",
        V(S2["cell_gas_volume_L"], "L", ref(s2, r'"cell_gas_volume_L"'), "sim", "meshed domain"),
        VP(prose(f"{R3}/README.md", r"of the ([\d.]+) L cell"), "L", "sim", "quoted from run 2"),
        "yes", "Same domain. See table F for the other volumes in the records.", diff="rounding")
    row("A", "Substrate temperature the cell field assumes",
        V(S2["T_sub_K"] - 273.15, "C", ref(s2, r'"T_sub_K"'), "sim", "coupon held at 750 C"),
        V(CEX3["coupon_C"], "C", ref(cex3, r'"coupon_C"'), "sim"),
        "yes", f"Same. But run 2 held the button at {T_btn2 - 273.15:.0f} C, while a 750 C coupon needs about "
               f"{btn2_c:.0f} to {btn2_off:.0f} C (runs 1 and 2, table B): a hotter stage lengthens the cell's hot "
               "exposure (not recomputed).")
    row("A", "Cell pressure", V(101325.0, "Pa", ref(f"{R2}/cell3d/cell_case.py", r'"uniform 101325"'), "sim"),
        V(101325.0, "Pa", ref(f"{R3}/scripts/pfr.py", r"P_ATM = ct.one_atm"), "sim"),
        "yes", "Both 1 atm. Run 5 uses 88 kPa (table C): if the cell vents to Provo ambient, every run 2 and run 3 time shrinks by 13 %.",
        diff="0")

    # ================================================================================================= TABLE B
    table("B", "Run 2 (CFD) against run 1 (thermal FEA of the cell)", "Run 1", "Run 2",
          "Run 1 treats the cell gas as a stagnant conductor (natural convection only as a Raithby-Hollands "
          "multiplier on k); run 2 solves the buoyant flow with the stage at fixed temperatures.")
    rh950 = r1["c950RH"]["result"]["energy_W"]["heater"] - r1["c950"]["result"]["energy_W"]["heater"]
    rhA = r1["cA750RH"]["result"]["energy_W"]["heater"] - r1["cA750"]["result"]["energy_W"]["heater"]
    fA = r1["cA750RH"]["inputs"]["f_conv"]
    f950 = r1["c950RH"]["inputs"]["f_conv"]
    q_gas1_lo_A = rhA / (fA - 1)
    q_gas1_lo_950 = rh950 / (f950 - 1)
    # run 2's per-part convective heat scaled to run 1's part temperatures, (T - T_gas)^1.25
    Tg2 = S2["T_in_K"] - 273.15

    def scale2(case):
        res = r1[case]["result"]
        f = lambda Tn, To: ((Tn - Tg2) / (To - Tg2)) ** 1.25    # noqa: E731
        return (q_gas2["heater"] * f(res["BUTTON"]["mean"], T_btn2 - 273.15)
                + q_gas2["carrier"] * f(res["CARRIER"]["mean"], T_car2 - 273.15)
                + q_gas2["substrate"] * f(res["SI"]["mean"], S2["T_sub_K"] - 273.15))

    q2_at_950 = scale2("c950")
    q2_at_750 = scale2("c750")
    # run 1's own gas share in H2/Ar 60/40: the 950 C lower bound, scaled to other set points by the button's
    # (T - 42 C)^1.25 (its only other Raithby-Hollands case, at 750 C, is in BYU A)
    def gas1_lo(case):
        b, b0 = r1[case]["result"]["BUTTON"]["mean"], r1["c950"]["result"]["BUTTON"]["mean"]
        return q_gas1_lo_950 * ((b - Tg2) / (b0 - Tg2)) ** 1.25

    p950_corr = (r1["c950"]["result"]["energy_W"]["heater"] - q_gas1_lo_950 + q2_at_950)
    p750_corr = (r1["c750"]["result"]["energy_W"]["heater"] - gas1_lo("c750") + q2_at_750)

    # the same correction at the 1100 and 1200 C set points, then a 950 C substrate (REQ-301 top)

    hi = ("c950", "c1100", "c1200")
    sub_hi = [r1[k]["result"]["substrate"]["center"] for k in hi]
    pc_hi = [r1[k]["result"]["energy_W"]["heater"] - gas1_lo(k) + scale2(k) for k in hi]
    sp_950sub = float(np.interp(950.0, sub_hi, [950.0, 1100.0, 1200.0]))
    p1_950sub = float(np.interp(950.0, sub_hi, [r1[k]["result"]["energy_W"]["heater"] for k in hi]))
    p_corr_950sub = float(np.interp(950.0, sub_hi, pc_hi))
    p_corr_900sub = float(np.interp(900.0, sub_hi, pc_hi))
    hand("run2_convection_on_run1_stage",
         basis="run 2's per-part stage-to-gas heat (button and stem, carrier, coupon) scaled to run 1's part mean "
               "temperatures by (T - 42 C)^1.25 (laminar natural convection); run 1's own gas share bounded below by "
               "its Raithby-Hollands increment over (f - 1)",
         run2_parts_W=q_gas2, run2_BC_K={"button": T_btn2, "carrier": T_car2, "coupon": S2["T_sub_K"]},
         run2_convection_scaled_to_run1_950_W=q2_at_950, run2_convection_scaled_to_run1_750_W=q2_at_750,
         run1_gas_share_lower_bound_950_W=q_gas1_lo_950, run1_gas_share_lower_bound_750_byuA_W=q_gas1_lo_A,
         run1_heater_if_run2_convection_950_W=p950_corr, run1_heater_if_run2_convection_750_W=p750_corr,
         run1_set_point_for_950C_substrate_C=sp_950sub, run1_heater_for_950C_substrate_W=p1_950sub,
         run1_heater_if_run2_convection_950C_substrate_W=p_corr_950sub,
         run1_heater_if_run2_convection_900C_substrate_W=p_corr_900sub,
         corrected_by_set_point_W=dict(zip(("950", "1100", "1200"), pc_hi)))
    row("B", "Heat from the hot stage to the gas",
        V(round(q_gas1_lo_A, 1), "W", r1_src(cA750RH, "f_conv"), "hand",
          f"lower bound: run 1's Raithby-Hollands increment {rhA:.1f} W over (f-1) = {fA - 1:.2f}, BYU A, 750 C set point"),
        V(q_stage2, "W", ref(s2, r'"heater"', after=r'"heat_to_gas_W"'), "sim",
          f"button and stem {q_gas2['heater']:.1f}, carrier {q_gas2['carrier']:.1f}, coupon {q_gas2['substrate']:.1f}; "
          f"button {T_btn2 - 273.15:.0f} C, carrier {T_car2 - 273.15:.0f} C"),
        "no", f"Run 1 should move. Its stagnant-gas model (+{rh950:.1f} W for convection at 950 C) cannot carry the "
              f"plume run 2 resolves (mesh +-1.5 %). Run 2's per-part heat scaled to run 1's part temperatures, "
              f"(T - 42 C)^1.25: {q2_at_750:.0f} W at the 750 C set point and {q2_at_950:.0f} W at 950 C. "
              f"Corrected heater power = run 1's power - its own gas share (H2/Ar, >= {gas1_lo('c750'):.0f} / "
              f"{q_gas1_lo_950:.0f} W) + that: "
              f"about {p750_corr:.0f} W at 750 C and {p950_corr:.0f} W at 950 C (against 82 and 124 W). At a fixed "
              "set point this is an upper estimate (the carrier and coupon would run cooler); holding the substrate "
              "temperature instead needs a higher set point and more power.")
    btns2 = [v["T_button_K"] - 273.15 for k, v in CC2["runs"].items()
             if not k.startswith("design option") and "centered" not in k]
    row("B", "Heater button for a 750 C coupon",
        V(sp_for_750, "C", r1_src(c950, "substrate"), "sim",
          "thermocouple set point, interpolated in run 1's steady cases (hand)"),
        V(btn2_c, "C", ref(cc2, r'"T_button_K"', after=r'"coupon centered on the button'), "sim",
          f"run 2's coupon model, coupon centered as in run 1; {btn2_off:.0f} C with the coupon at y = 4 mm"),
        "yes", f"Agree within {abs(btn2_c - sp_for_750):.0f} K like for like (run 2's contact and emissivity "
               f"brackets span {min(btns2):.0f} to {max(btns2):.0f} C, coupon off center). The design's 4 mm offset adds "
               f"{btn2_off - btn2_c:.0f} K in run 2. Both are far above the 800 C button run 2's CFD used (README "
               f"section 6 already says so) and above run 5's {grow750['t_btn_c']:.0f} C (table C).")
    cp300 = jload(f"{R1}/out/handcalc/handcalc.json")["gas"]["BYU growth A (42 % H2, 58 % C2H4)"][0]["cp"]
    q_adv = S2["inlet_mass_flow_kg_s"] * cp300 * (S2["T_in_K"] - S2["outlet_T_massavg"])
    row("B", "Gas entering the cell, and the heat the through-flow carries",
        V("no inflow", "", ref(f"{R1}/README.md", r"Gas flow and forced convection are not modeled"), "sim",
          "stagnant gas; Re about 10 at 1200 sccm"),
        V(S2["T_in_K"] - 273.15, "C", ref(s2, r'"T_in_K"'), "sim",
          f"exhaust {S2['outlet_T_massavg'] - 273.15:.1f} C: the through-flow takes {q_adv:.2f} W "
          f"(mdot cp dT, cp {cp300:.0f} J/kg K from run 1's handcalc)"),
        "yes", "Run 1's neglect of the through-flow is justified: it carries well under 1 W. What run 1 misses is "
               "the plume inside the cell (row 1).", diff="-")
    sic = r1["c950"]["result"]["SI"]
    row("B", "Coupon temperature range, coupon centered on the button",
        V(sic["max"] - sic["min"], "K", r1_src(c950, "SI", "max"), "sim", "950 C set point, coupon at 779 C"),
        V(CC2["runs"]["coupon centered on the button (y = 0)"]["coupon_range_K"], "K",
          ref(cc2, r'"coupon_range_K"', after=r'"coupon centered on the button'), "sim", "coupon mean 750 C"),
        "yes", "Agree within 4 %. Run 2's statement that the two are 'the same order' holds only for this "
               "like-for-like pair.")
    fa = r1["c950"]["result"]["substrate"]
    fa7 = r1["c750"]["result"]["substrate"]
    sic_fp = fa["forest_area_max"] - fa["forest_area_min"]
    row("B", "Spread over the central 16 mm (forest footprint), coupon centered",
        V(sic_fp, "K", r1_src(c950, "substrate", "forest_area_max"), "sim",
          f"950 C set point, {fa['center']:.0f} C coupon; "
          f"{fa7['forest_area_max'] - fa7['forest_area_min']:.1f} K at the 750 C set point"),
        V(CC2["runs"]["coupon centered on the button (y = 0)"]["coupon_central_16mm_range_K"], "K",
          ref(cc2, r'"coupon_central_16mm_range_K"', after=r'"coupon centered on the button'), "sim"),
        "no", "Neither should be quoted alone for REQ-301 (10 K band): the two stage models differ in how the button "
              "heats the carrier (run 1: a 1.35 mm gas-filled recess and a rim contact; run 2: full-face contact at "
              "1500 W/m2K). POC-302's carrier thermocouples decide.")
    row("B", "Coupon position (y, toward the viewport)",
        V(0.0, "mm", ref(f"{R1}/cell/geometry.py", r'add\("SI", _box'), "sim", "centered"),
        V(4.0, "mm", ref(f"{R2}/README.md", r"centered at y = \+4 mm"), "sim",
          "as in design/growth/cad/model.py (forest at y = 4)"),
        "no", "Run 1 should move (or say so): the design puts the coupon 4 mm toward the viewport, which run 2 "
              f"finds widens the coupon range from {rng2_c:.0f} to {rng2_off:.0f} K and raises the button "
              f"{btn2_off - btn2_c:.0f} K. Run 1's {sic_fp:.0f} K footprint spread is for a centered coupon.",
        diff="4 mm")
    row("B", "Quartz tube tip temperature (gas side of the cell inlet)",
        V(r1["c950"]["result"]["QUARTZ_TUBE"]["max"], "C", r1_src(c950, "QUARTZ_TUBE", "max"), "sim",
          "950 C set point, irradiated by the stage, preheater off"),
        V(T_tubewall2 - 273.15, "C", src_tubewall2, "sim", "fixed wall in the cell CFD"),
        "no (bounded)", "Run 2 already bounds it: 60 to 90 C gas in the tube's last 25 mm. No design consequence.")
    row("B", "Cell walls (cross)",
        V(r1["c950"]["result"]["CROSS"]["mean"], "C", r1_src(c950, "CROSS", "mean"), "sim",
          f"range {r1['c950']['result']['CROSS']['min']:.0f}-{r1['c950']['result']['CROSS']['max']:.0f} C"),
        V(T_wall2 - 273.15, "C", src_wall2, "sim", "fixed"),
        "no (small effect)", f"Run 2's fixed walls are {r1['c950']['result']['CROSS']['mean'] - (T_wall2 - 273.15):.0f} K "
                             "below run 1's mean; plume speed scales with the root of the stage-to-wall difference "
                             f"({100 * (math.sqrt((T_btn2 - T_wall2) / (T_btn2 - 273.15 - r1['c950']['result']['CROSS']['mean'])) - 1):.1f} %). "
                             "No change needed.")
    row("B", "Viewport glass",
        V(r1["c950"]["result"]["glass"]["max"], "C", r1_src(c950, "glass", "max"), "sim",
          f"min {r1['c950']['result']['glass']['min']:.0f} C"),
        V(T_win2 - 273.15, "C", src_win2, "sim", "fixed"),
        "no (small effect)", "Affects only the purge study's near-window buoyancy; the purged-sleeve verdict "
                             "(below 1e-6) has decades of margin.")
    sl1 = next(x for x in jload(f"{R1}/out/handcalc/handcalc.json")["stage_loss"]
               if x["gas"].startswith("BYU growth A") and x["lo"]["T_C"] == 750)["lo"]
    T_wall_hc1, src_Twall_hc1 = prose(f"{R1}/handcalc.py", r"T_wall: float = ([\d.]+)")
    q_hc1, A_hc1 = sl1["q_gas"], sl1["A_cm2"]
    h_hc1 = q_hc1 / (A_hc1 * 1e-4 * (750.0 + 273.15 - T_wall_hc1))
    hand("run1_handcalc_stage_to_gas_750C_byuA", q_gas_W=q_hc1, area_cm2=A_hc1, T_wall_K=T_wall_hc1, h_W_m2K=h_hc1)
    row("B", "Film coefficient on the coupon top (referred to the 42 C inlet gas)",
        V(None, "", ref(f"{R1}/README.md", r"The gas is a meshed, conducting, radiatively transparent solid"), "sim",
          "run 1 uses gas conduction, not a film coefficient"),
        V(h_coupon2, "W/m2K", htc2, "sim", f"face mean; carrier {h_carrier2:.1f} W/m2K"),
        "n/a", f"Run 1's hand calculation (`{R1}/out/handcalc/handcalc.json`, stage_loss) puts {q_hc1:.0f} W into "
               f"the gas at 750 C in BYU A (with Raithby-Hollands, walls at {T_wall_hc1 - 273.15:.0f} C, "
               f"`{src_Twall_hc1}`), {h_hc1:.0f} W/m2K over its {A_hc1:.0f} cm2: the same size as run 2's. "
               "Run 1's FEA uses neither, which is row 1's gap.", diff="n/a")
    row("B", "KF O-ring on the quartz tube",
        V(r1["c950"]["result"]["seals"]["tube_oring"], "C", r1_src(c950, "seals", "tube_oring"), "sim",
          "preheater off"),
        V(50.0, "C", ref(f"{R2}/README.md", r"The quartz at the KF O-ring runs at 30 to 50"), "sim",
          "30 to 50 C, preheater at 600 to 1000 C"),
        "yes", "Both far below the 204 to 210 C FKM ratings (run 10). Agree.")
    row("B", "Tube outlet position", V(-32.0, "mm", ref(f"{R1}/cell/geometry.py", r"x_out = -CARRIER\[0\] / 2 - TUBE_GAP"),
                                       "sim", "-44/2 - 10"),
        V(x_out_tube, "mm", f"{prof}:{out_line}", "sim"), "yes", "Same geometry.", diff="0")

    # ================================================================================================= TABLE C
    table("C", "Run 1 (thermal FEA) against run 5 (power and utilities)", "Run 1", "Run 5",
          f"Run 5's 750 C is a substrate temperature (its table's `t_sub_c`, button {grow750['t_btn_c']:.0f} C); run 1's "
          "750 and 950 C are heater thermocouple set points (substrate "
          f"{r1['c750']['result']['substrate']['center']:.0f} and {r1['c950']['result']['substrate']['center']:.0f} C). "
          "Rows compare at the same substrate "
          "temperature by interpolating run 1's steady cases.")
    p_corr_750sub = float(np.interp(750.0, [r1["c750"]["result"]["substrate"]["center"],
                                            r1["c950"]["result"]["substrate"]["center"]], [p750_corr, p950_corr]))
    row("C", "What '750 C' means",
        V("set point (thermocouple)", "", r1_src(c750, "T_set_C"), "sim",
          f"substrate {r1['c750']['result']['substrate']['center']:.0f} C"),
        V("substrate", "", ref(sh5, r'"t_sub_c": 750.0', after=r'"case": "grow Ar 400'), "sim",
          f"button {grow750['t_btn_c']:.0f} C"),
        "-", "Different quantities: compare at equal substrate temperature (next rows). Recipes, REQ-301 and run 2 "
             "mean the substrate.", diff="-")
    row("C", "Stage power to hold a 750 C substrate",
        V(p_for_750, "W", R1_INTERP, "sim",
          f"H2/Ar 60/40, set point {sp_for_750:.0f} C, interpolated here"),
        V(grow750["p_el_w"], "W", grow_src, "sim", f"Ar 400/H2 200/C2H4 100; BYU-type 1200 sccm: {byu750['p_el_w']:.0f} W"),
        "yes (between themselves)", "Agree within 7 % on different gases, but both rest on weak convection "
                                    f"(run 5's gas share {grow750['gas_frac']:.0%}; run 1 stagnant). With run 2's "
                                    f"convection (table B): about {p_corr_750sub:.0f} W (uncertain both ways, see table B).")
    I1 = I_of(p_for_750, sp_for_750)
    HAND["run2_convection_on_run1_stage"]["run1_heater_if_run2_convection_750C_substrate_W"] = p_corr_750sub
    HAND["run2_convection_on_run1_stage"]["current_750C_substrate_A"] = I_of(p_corr_750sub, sp_for_750)
    I950c = I_of(p_corr_950sub, sp_950sub)
    HAND["run2_convection_on_run1_stage"]["current_950C_substrate_A"] = I950c
    row("C", "Supply current for a 750 C substrate",
        V(I1, "A", vend_src, "hand", f"run 1's {p_for_750:.0f} W through HeatWave's R(T) at {sp_for_750:.0f} C"),
        V(grow750["current_a"], "A", cur_src, "sim"),
        "yes", f"Both exceed G84's {imax5:.0f} A. With run 2's convection: about {p_corr_750sub:.0f} W and "
               f"{I_of(p_corr_750sub, sp_for_750):.1f} A (interpolated between the corrected 750 and 950 C set "
               "points); a 950 C substrate "
               f"(set point {sp_950sub:.0f} C; run 1's {p1_950sub:.0f} W, {p_corr_950sub:.0f} W with run 2's "
               f"convection): {I950c:.1f} A at {I950c * R_of(sp_950sub):.1f} V. Run 5's 20 V 20 A supply "
               f"covers all; the BeCu connector's {becu_I:.0f} A rating too; HeatWave's 9.5 A (vacuum, 1200 C) does "
               "not, so the button's current limit is the open question.")
    I750sp = I_of(r1["c750"]["result"]["energy_W"]["heater"], 750.0)
    spg = np.linspace(550.0, 950.0, 801)
    deficit = np.interp(spg, sp, pw) - np.array([imax5 ** 2 * R_of(t) for t in spg])
    sp_stall = float(spg[np.argmax(deficit > 0)])
    sub_stall = float(np.interp(sp_stall, sp, sub))
    row("C", "Where the BOM's 10 A supply runs out (substrate temperature)",
        V(sub_stall, "C", R1_INTERP, "hand",
          f"run 1's power meets 10 A x R(T) at a {sp_stall:.0f} C set point; {I750sp:.1f} A needed at the 750 C set point"),
        V(float(re.search(r"stalled at (\d+) C", O5["stage_bom_supply_10A"][0]).group(1)), "C",
          ref(out5, r'"stage_bom_supply_10A"'), "sim", "stalls"),
        "no", "Run 5's model loses more heat at low temperature than run 1's, so it stalls about 100 K lower; "
              "both say G84 (Z20-10-U) cannot hold REQ-301's 750 C substrate, so the disagreement changes no "
              "decision.")
    row("C", "Button (thermocouple) minus substrate at a 750 C substrate",
        V(sp_for_750 - 750.0, "K", R1_INTERP, "sim", "1.35 mm gas-filled recess; interpolated here"),
        V(grow750["t_btn_c"] - 750.0, "K", btn_src, "sim", f"flat face, gas gap {gap5 * 1e3:.2f} mm ({src_gap5})"),
        "no", f"Run 5 should move: its gap ({gap5 * 1e3:.2f} mm, 0.02 to 0.5) leaves out the button's 1.35 mm recess "
              f"that run 1 found carries most of the drop; run 2's coupon model gives {btn2_c - 750:.0f} K centered and "
              f"{btn2_off - 750:.0f} K at y = 4 mm. Corrected button for a "
              f"750 C substrate: about {sp_for_750:.0f} C. Effect on current small (R rises 1 %).")
    row("C", "Button for a 900 C substrate (REQ-312 infiltration)",
        V(sp_for_900, "C", R1_INTERP, "sim", f"H2/Ar 60/40, {p_for_900:.0f} W; interpolated here"),
        V(inf900["t_btn_c"], "C", ref(sh5, r'"t_btn_c"', after=r'"case": "infiltrate Ar 400 / C2H4 100"', last=True),
          "sim", f"Ar/C2H4, {inf900['p_el_w']:.0f} W"),
        "yes", f"Agree within 2 K at 900 C (run 5's low-conductivity Ar/C2H4 widens its gap drop), "
               f"{rating_T - sp_for_900:.0f} K under the button's {rating_T:.0f} C rating.")
    row("C", "Heat to the cooling water at a 750 C substrate (hold)",
        V(coil_for_750, "W", R1_INTERP, "sim", "bare coil, interpolated here"),
        V(fw_nom5 * grow750["p_el_w"], "W", ref(rm5, r'"f_water"'), "sim",
          f"{fw_nom5} x {grow750['p_el_w']:.0f} W; peak in run_model {RM5['run_fast']['heat_water_peak_w']:.0f} W"),
        "no", f"Run 5 should move its share: run 1's coil takes {coil_for_750 / p_for_750:.0%} of the heater power "
              f"(bare; {r1['c950']['result']['energy_W']['coil'] / r1['c950']['result']['energy_W']['heater']:.0%} at 950 C), "
              f"not {fw_lo5:.2f} to {fw_hi5:.2f}; the rest leaves the cell's outside to the room.")
    shares = {}
    for nm in ("bare", "solder", "epoxy", "bare_stagecoil2", "bare_stagecoil4", "bare_soot"):
        e = jload(f"{R1}/out/cell/coarse/h2ar60_950_{nm}.json")["result"]["energy_W"]
        shares[nm] = e["coil"] / e["heater"]
    sh_lo, sh_hi_name = shares["bare"], max(shares, key=shares.get)
    sh_hi = shares[sh_hi_name]
    sh_hi_name = {"bare_stagecoil4": "four turns on the stage arm", "solder": "coil soldered"}.get(sh_hi_name, sh_hi_name)
    HAND["coil_share_run1_950"] = shares
    row("C", "Chiller (IF-13) rating each run recommends",
        VP(prose(f"{R1}/README.md", r"supply rated \*\*(\d+) W at 1 L/min"), "W", "sim", "covers 129 W worst case"),
        VP(prose(f"{R5}/README.md", r"a chiller of at least (\d+) W"), "W", "sim", "covers 127 W peak"),
        "no (if run 2 is right)", f"Run 1's 150 W should move. With run 2's convection the heater power rises to "
                                  f"about {p_corr_900sub:.0f} W for a 900 C substrate (REQ-312, 30 to 120 min) and "
                                  f"{p_corr_950sub:.0f} W for 950 C (REQ-301's top); at run 1's coil shares "
                                  f"({sh_lo:.0%} bare to {sh_hi:.0%}, {sh_hi_name}) the water takes "
                                  f"{sh_lo * p_corr_900sub:.0f} to {sh_hi * p_corr_900sub:.0f} W and "
                                  f"{sh_lo * p_corr_950sub:.0f} to {sh_hi * p_corr_950sub:.0f} W. Run 5's 200 W (the "
                                  "integration pass's IF-13 figure) is at its limit; about 250 W at 20 C leaves "
                                  "margin, or POC-302 measures the stage's convective loss first.")
    row("C", "Stage heat capacity (first column: hand calculation from run 4's CAD masses)",
        V(round(m_btn * 1000 * 1.10 + m_car * 1000 * 1.10 + (m_clx + m_clm + m_scr) * 1000 * 0.55
                + 0.47 * 0.85, 1), "J/K", src_mbtn, "hand",
          "button, carrier, clamps, screws, coupon from run 4's CAD masses x cp near 700 C (alumina, quartz 1.1; "
          f"steel 0.55 J/g K); plate and posts add {(m_pl + m_po) * 1000 * 0.52:.0f} J/K more"),
        V(C_stage5, "J/K", src_C5, "hand", "20 to 35 J/K, agent-proposed"),
        "partly", "The button-plus-carrier lump is at the top of run 5's range; the plate and posts (in run 1's model, "
                  "not run 5's) double it and set the slow tail of the cool-down (next rows).")
    t400_5, t200_5, t100_5, t50_5 = (t_below(cool5, x) for x in (400, 200, 100, 50))
    row("C", "Cool-down, heater off in Ar: time to 200 C",
        V(TR1["cooldown"]["substrate_below_200C_t_s"] / 60, "min", ref(tr1, r'"substrate_below_200C_t_s"'), "sim",
          "from the 950 C set point (779 C substrate)"),
        V(t200_5, "min", ts5_ref(200), "sim", "from the 750 C substrate, 1000 sccm Ar"),
        "no", "Run 5's lump cools about twice as fast once the stage is below about 300 C.")
    row("C", "Cool-down: time to 100 C",
        V(TR1["cooldown"]["substrate_below_100C_t_s"] / 60, "min", ref(tr1, r'"substrate_below_100C_t_s"'), "sim"),
        V(t100_5, "min", ts5_ref(100), "sim"), "no", "Run 5 should move (it lumps 27 J/K; run 1 resolves the posts, plate and "
                                            "shield that feed heat back).")
    row("C", f"Cool-down: time to {cool_to5:.0f} C (the recipe's unload condition, REQ-310)",
        V(t50_1, "min", cd1p, "hand", f"run 1's tail extrapolated (tau {tau1:.1f} min; {CD1[-1]['substrate']['center']:.1f} C "
                                      f"at {CD1[-1]['t_s'] / 60:.0f} min)"),
        V(t50_5, "min", ts5_ref(50), "sim", f"recipe until below {cool_to5:.0f} C ({src_coolto5})"),
        "no", "Run 5 should move: the cool step is set by the stage, not by the 14.1 min purge-out. Run 1's "
              "stagnant gas makes its tail slow by an unknown amount (natural convection in Ar is left out); the two "
              "runs bracket the step.")
    cyc5 = RM5["run_fast"]["cell_min"]
    cool_step5 = next(p["minutes"] for p in RM5["run_fast"]["phases"] if p["step"] == "cool")
    cyc_corr = cyc5 - cool_step5 + max(cool_step5, t50_1)
    cyc_corr100 = cyc5 - cool_step5 + max(cool_step5, TR1["cooldown"]["substrate_below_100C_t_s"] / 60)
    # the hottest pick that still meets 45 min: the cool step may last 45 - (cycle - cool step) minutes
    t_allow = 45.0 - (cyc5 - cool_step5)
    T_pick_45 = float(np.interp(t_allow, [t for t, _ in cd1], [T for _, T in cd1]))
    hand("req310_cycle_corrected", basis="run 5's S8 cycle with its cool step replaced by run 1's cool-down",
         run5_cycle_min=cyc5, run5_cool_step_min=cool_step5, run1_t50_min=t50_1,
         cycle_if_unload_below_50C_min=cyc_corr, cycle_if_unload_below_100C_min=cyc_corr100,
         cool_step_allowed_for_45min_min=t_allow, run1_substrate_at_that_time_C=T_pick_45,
         run5_purge_out_at_101325Pa_min=cool_step5 * 101325 / p5)
    row("C", "REQ-310 cell time per run (limit 45 min)",
        V(cyc_corr, "min", cd1p, "hand", f"run 5's cycle with run 1's cool-down to 50 C; {cyc_corr100:.0f} min "
                                         f"if the robot may pick at 100 C; 45 min needs a pick at {T_pick_45:.0f} C "
                                         f"({t_allow:.1f} min of cooling)"),
        V(cyc5, "min", ref(rm5, r'"cell_min"', after=r'"run_fast"'), "sim",
          f"cool step {cool_step5:.1f} min; {O5['req310_frac_over_45min']:.1%} of samples over 45 min"),
        "no", f"With run 1's cool-down REQ-310 fails by {cyc_corr100 - 45:.0f} to {cyc_corr - 45:.0f} min (pick at 100 or "
              f"50 C) unless the robot may pick at about {T_pick_45:.0f} C or hotter, or the stage is cooled (gas jet, "
              "lighter carrier, cooled posts). Natural convection in Ar, which run 1 leaves out, would have to make "
              f"the cool-down {t50_1 / t_allow:.1f} times faster than run 1's for a 50 C pick, or "
              f"{TR1['cooldown']['substrate_below_100C_t_s'] / 60 / t_allow:.1f} times for a 100 C pick; a heater-off "
              "cool-down in POC-302 settles it. Run 1 starts 29 K hotter (779 C substrate), worth under a minute. "
              "The unload limit (envelope `robot_pick_below_C` 60, a placeholder; overview question 91) is the number "
              "to settle.")
    rm5py_ = f"{R5}/model/run_model.py"
    # the recipe file against the S8 cycle that REQ-310 rests on, and run 1's settling after the ramp
    rcp = "control/recipes/baseline-grow-and-indent.yaml"
    ramp_rcp, src_ramp_rcp = prose(rcp, r"ramp_C_per_min: (\d+)")
    grow_rcp, src_grow_rcp = prose(rcp, r"duration_min: (\d+)", after=r"kind: grow")
    cyc_base5 = RM5["run_baseline"]["cell_min"]
    heat_fast5 = next(p["minutes"] for p in RM5["run_fast"]["phases"] if p["step"] == "heat")
    H1s = [(x["t_s"], x["substrate"]["center"]) for x in jload(f"{R1}/out/cell/coarse/heatup_950_dt20.json")["history"]]
    T_ss = r1["c950"]["result"]["substrate"]["center"]
    t_within5 = next(t for t, T in H1s if abs(T - T_ss) <= 5.0)
    row("C", "Heat step: the recipe file against run 5's S8 cycle (REQ-301 ramp, REQ-310 growth)",
        V(f"{ramp_rcp:.0f} C/min ramp, {grow_rcp:.0f} min growth", "", src_ramp_rcp, "design",
          f"run 5's baseline cycle with these steps: {cyc_base5:.1f} min in the cell"),
        V(f"{prose(rm5py_, r'S8: .*?(\d+) C/min ramp')[0]:.0f} C/min ramp, "
          f"{prose(rm5py_, r'S8: .*?(\d+) min growth')[0]:.0f} min growth", "", ref(rm5py_, r'if name == "fast"'), "sim",
          f"S8 heat step {heat_fast5:.2f} min (ramp plus 60 s settle); cycle {cyc5:.1f} min"),
        "no", f"The recipe file should move to S8's steps: its {ramp_rcp:.0f} C/min is under REQ-301's 100 C/min and its "
              f"{grow_rcp:.0f} min growth (`{src_grow_rcp}`) over REQ-310's 10 min, and it still names the furnace boat. "
              f"Run 1 supports S8's settle: its substrate is within 5 K of steady at {t_within5:.0f} s, the first output "
              "after its 100 C/min ramp ends.", diff="-")
    row("C", "Cell pressure",
        V(101325.0, "Pa", ref(f"{R1}/literature/properties.yaml", r"pressure_Pa: 101325"), "sim", "gas tables"),
        V(p5, "Pa", src_p5, "sim", "Provo ambient plus the check valve"),
        "no", "The records decide, and they disagree with the BOM: REQ-306 says 760 Torr by default "
              f"(`{ref('requirements/requirements.yaml', r'Run at 760 Torr by default')}`) and REQ-301 1 atm, but the "
              "downstream pressure valve G46 is an option at quantity 0 "
              f"(`{ref('bom/bom.csv', r'^G46,')}`), so the cell vents through the check valve at about 88 kPa, as "
              f"run 5 assumes. If G46 is built, run 5 should move: its purge-out at 1000 sccm lengthens from "
              f"{cool_step5:.1f} to {cool_step5 * 101325 / p5:.1f} min and its cycle from {cyc5:.1f} to "
              f"{cyc5 - cool_step5 + max(t50_5, cool_step5 * 101325 / p5):.1f} min. If the cell runs at ambient, REQ-306 "
              f"should say so and runs 2 and 3 move: residence and hold-up times shrink {1 - p5 / 101325:.0%} (REQ-302's "
              f"0.66 s becomes {0.664 * p5 / 101325:.2f} s; the hold-up {he2['hold_up_over_throughput_s']:.0f} s becomes "
              f"{he2['hold_up_over_throughput_s'] * p5 / 101325:.0f} s) and run 3's partial pressures by the same "
              "factor. Run 1's temperatures barely change (gas conduction does not depend on pressure).")
    ups5 = [c["runtime_end_of_life_with_margin_h"] for c in RM5["ups"]["cases"]
            if not c["case"].startswith("safety loads, normal")]
    row("C", "Stage cools below 60 C after a mains loss (REQ-932 UPS)",
        V(t60_1, "min", cd1p, "hand", "run 1's tail extrapolated"),
        VP(prose(f"{R5}/README.md", r"below 60 C in (\d+) min with the heater off"), "min", "sim"),
        "no", f"Run 5 should move; the UPS hold times ({min(ups5):.1f} to {max(ups5):.1f} h at end of life with margin, "
              f"`{ref(rm5, r'runtime_end_of_life_with_margin_h')}`) still exceed it, so no change to SF12.")

    # ================================================================================================= TABLE D
    table("D", "Run 1 temperatures into run 4 (structural): thermal growth and drift", "Run 1 / hand", "Run 4",
          "Run 4 applied no thermal load; it lists thermal drift as not modeled and asks run 1 for it. Estimated "
          "here from run 1's part temperatures (steady means and the heat-up history of part maxima, scaled to "
          "means by each part's steady mean-to-max ratio) and run 10's expansion coefficients.")
    h1p = f"{R1}/out/cell/coarse/heatup_950_dt20.json"
    H1 = jload(h1p)["history"]
    ss_lo = a_ss_kim(150.0)
    ss_hi_v = ss_hi * 1e-6
    a_ss_nom = 0.5 * (ss_lo + ss_hi_v)
    res950 = r1["c950"]["result"]
    L_post = prose(f"{R1}/cell/geometry.py", r"POST_R, POST_L, POST_RC = [^,]+, ([\d.]+),")[0]
    L_plate = prose(f"{R1}/cell/geometry.py", r"PLATE_R, PLATE_T = [^,]+, ([\d.]+) \* 25.4")[0] * 25.4
    L_btn = prose(f"{R1}/cell/geometry.py", r"BTN_R, BTN_T = [^,]+, ([\d.]+) \* 25.4")[0] * 25.4
    L_stem = STACK_TOTAL_MM - L_post - L_plate - L_btn
    L_arm = prose(f"{R1}/cell/geometry.py", r"^C = ([\d.]+)")[0]

    def ratio(part):
        r = res950[part]
        return (r["mean"] - T_ROOM) / (r["max"] - T_ROOM)

    def growth(parts_T: dict, a_ss: float) -> dict:
        """Vertical growth (um) of the stage stack above the stage flange, and of the cross's -Z arm."""
        g_post = a_ss * L_post * (parts_T["POSTS"] - T_ROOM)
        g_plate = a_ss * L_plate * (parts_T["PLATE"] - T_ROOM)
        g_stem = a_alumina(parts_T["STEM"]) * L_stem * (parts_T["STEM"] - T_ROOM)
        g_btn = a_alumina(parts_T["BUTTON"]) * L_btn * (parts_T["BUTTON"] - T_ROOM)
        g_arm = a_ss * L_arm * (parts_T["ARM"] - T_ROOM)
        up = (g_post + g_plate + g_stem + g_btn) * 1e3
        return {"stack_um": up, "arm_um": g_arm * 1e3, "net_um": up - g_arm * 1e3,
                "post_um": g_post * 1e3, "stem_um": g_stem * 1e3, "button_um": g_btn * 1e3}

    arm_ss = 0.5 * (res950["STAGE_FLANGE"]["mean"] + res950["CROSS"]["mean"])
    steady = growth({"POSTS": res950["POSTS"]["mean"], "PLATE": res950["PLATE"]["mean"], "STEM": res950["STEM"]["mean"],
                     "BUTTON": res950["BUTTON"]["mean"], "ARM": arm_ss}, a_ss_nom)
    k_arm = (arm_ss - T_ROOM) / (res950["STAGE_FLANGE"]["max"] - T_ROOM)
    # two ways to turn run 1's part maxima into means: (a) each part's steady mean-to-max ratio; (b) for the posts,
    # the mean of their hot top (max) and the slow stage flange at their foot, calibrated to the steady mean
    k_post_b = (res950["POSTS"]["mean"] - T_ROOM) / (0.5 * (res950["POSTS"]["max"] + res950["STAGE_FLANGE"]["max"]) - T_ROOM)
    hist, hist_b = [], []
    for h in H1:
        pm = h["parts"]
        T = {p: T_ROOM + ratio(p) * (pm[p] - T_ROOM) for p in ("POSTS", "PLATE", "STEM", "BUTTON")}
        T["ARM"] = T_ROOM + k_arm * (pm["STAGE_FLANGE"] - T_ROOM)
        hist.append((h["t_s"], growth(T, a_ss_nom)["net_um"]))
        Tb = dict(T)
        Tb["POSTS"] = T_ROOM + k_post_b * (0.5 * (pm["POSTS"] + pm["STAGE_FLANGE"]) - T_ROOM)
        hist_b.append((h["t_s"], growth(Tb, a_ss_nom)["net_um"]))
    th = np.array([t for t, _ in hist])
    gh = np.array([g for _, g in hist])
    gh_b = np.array([g for _, g in hist_b])

    def window(gg):
        return float(np.interp(GROWTH_WINDOW_S[1], th, gg) - np.interp(GROWTH_WINDOW_S[0], th, gg))

    drift_window = window(gh)
    drift_window_b = window(gh_b)
    rate_mid = float(np.interp(np.mean(GROWTH_WINDOW_S), th[1:], np.diff(gh) / np.diff(th))) * 60
    rate_mid_b = float(np.interp(np.mean(GROWTH_WINDOW_S), th[1:], np.diff(gh_b) / np.diff(th))) * 60
    hand("stage_thermal_drift",
         basis="vertical growth of the stage stack (posts SS304, plate, alumina stem and button) above the stage flange "
               "minus the cross's -Z arm, from run 1's 950 C steady means and heat-up history; CTE from run 10 (Al2O3 "
               "CoorsTek, SS304 Kim 1975 low) and run 1's properties.yaml (SS304 CLF 2021, high)",
         lengths_mm={"posts": L_post, "plate": L_plate, "stem_effective": L_stem, "button": L_btn, "arm": L_arm},
         alpha_ss_used=a_ss_nom, alpha_ss_bounds=[ss_lo, ss_hi_v], steady=steady,
         growth_window_s=GROWTH_WINDOW_S, drift_in_window_um=drift_window, rate_mid_window_um_per_min=rate_mid,
         variant_b_posts_from_max_and_flange={"drift_in_window_um": drift_window_b,
                                              "rate_mid_window_um_per_min": rate_mid_b},
         history=[{"t_s": t, "net_um_a": g, "net_um_b": gb} for (t, g), (_, gb) in zip(hist, hist_b)])
    row("D", "Thermal loads applied in the structural model",
        V("not applicable", "", "-", "sim"), V("none", "", ref(f"{R4}/README.md", r"Thermal expansion and thermal drift of the camera post"), "sim"),
        "-", "Run 4 should add the drift below to its imaging budget (or run 1 to its hand-off).", diff="-")
    row("D", "Substrate rise relative to the cross center, steady 950 C set point",
        V(steady["net_um"], "um", r1_src(c950, "POSTS", "mean"), "hand",
          f"posts {steady['post_um']:.0f}, stem {steady['stem_um']:.0f}, button {steady['button_um']:.0f} up; "
          f"-Z arm {steady['arm_um']:.0f} down; CTE +-{100 * (ss_hi_v - ss_lo) / (2 * a_ss_nom):.0f} %"),
        V(None, "", "-", "sim", "not modeled"),
        "-", "Each run moves the forest's base about a quarter of a millimeter relative to the cell, and hence "
             "relative to a reference edge on the cell (run 4's handoff No. 8).", diff="-")
    row("D", "Substrate drift during a 10 min growth step (S8 cycle)",
        V(drift_window, "um", h1p, "hand", f"t = {GROWTH_WINDOW_S[0]:.0f} to {GROWTH_WINDOW_S[1]:.0f} s of run 1's "
                                          f"heat-up; {rate_mid:.1f} um/min mid-window; {drift_window_b:.0f} um and "
                                          f"{rate_mid_b:.1f} um/min if the posts follow their slow foot"),
        VP(prose("requirements/requirements.yaml", r"during growth to (\d+) um or better"), "um", "design", "REQ-401, 1 sigma"),
        "no", f"Against REQ-401's 2 um the drift is {drift_window / 2:.1f} to {drift_window_b / 2:.1f} times too large if height is read against "
              "a cell-fixed reference; it cancels if the forest's base (the coupon's top edge) is in every frame. "
              f"REQ-405 (0.5 um over the first 5 um): {rate_mid:.1f} to {rate_mid_b:.1f} um per minute uses the 0.5 um "
              "within a minute of incubation. Run 4's reference edge should be on the carrier or coupon, not the cell. "
              f"The drift is largest during the ramp ({float(np.interp(600.0, th, gh)):.0f} um in the first 10 min).",
        diff=f"{drift_window / 2:.1f} to {drift_window_b / 2:.1f} x REQ-401")
    stand_top = max(res950["IN_ADAPTER"]["max"], res950["EX_ADAPTER"]["max"])
    stand_h = -40.0 - (-300.0)
    stand_g = a_al(30.0) * stand_h * 0.5 * (stand_top - T_ROOM) * 1e3
    # the same stand through run 1's heat-up: the adapter maxima (proxy for the stand's top) at the growth window
    def hist_part(part, t):
        return float(np.interp(t, [x["t_s"] for x in H1], [x["parts"][part] for x in H1]))
    top_w = [max(hist_part("IN_ADAPTER", t), hist_part("EX_ADAPTER", t)) for t in GROWTH_WINDOW_S]
    stand_g_window = a_al(30.0) * stand_h * 0.5 * (top_w[1] - top_w[0]) * 1e3
    bracket_um_per_K_100mm = a_al(30.0) * 100.0 * 1e3
    hand("stand_growth", basis="6061 stand block (deck top z = -300 to stand top z = -40, frame.py), linear from "
                               "the hotter KF adapter flange (run 1 max) at the top to room at the deck",
         stand_height_mm=stand_h, top_C=stand_top, growth_um=stand_g,
         top_C_at_growth_window=top_w, growth_in_window_um=stand_g_window,
         bracket_6061_um_per_K_per_100mm=bracket_um_per_K_100mm)
    row("D", "Cell stand vertical growth (camera on the deck vs on the stands)",
        V(stand_g, "um", r1_src(c950, "EX_ADAPTER", "max"), "hand",
          f"260 mm 6061, top at {stand_top:.0f} C (the KF adapters; upper bound, stands not in run 1)"),
        V("camera carried by the stands", "", ref(f"{R4}/HANDOFF.md", r"Compute the thermal drift of a camera bracket"),
          "sim", "run 4's recommendation"),
        "-", "Common to cell and a stand-carried camera, so run 4's choice removes it; a deck-mounted camera would "
             f"see it, {stand_g_window:.1f} um of it during the 10 min growth (the adapters warm "
             f"{top_w[1] - top_w[0]:.1f} K then; run 1's heat-up). A stand-carried bracket grows "
             f"{bracket_um_per_K_100mm:.1f} um per K per 100 mm of 6061 between the cradle and the camera's axis, so "
             "it must change by well under 1 K during a growth, or the height is read against the coupon's edge "
             "(run 4's hand-off No. 9; bracket geometry not drawn yet).", diff="-")
    shell5 = F5["table"]["shell_max_c_at_750"]
    fur_g = ALPHA_STEEL_SHELL * FURNACE_AXIS_ABOVE_FEET_MM * (shell5 - T_ROOM) * 1e3
    plat_g = a_al(40.0) * 12.7 * (shell5 - T_ROOM) * 1e3      # 1/2 in. 6061 platform at the shell's rise (bound)
    fur_g += plat_g
    rel_tot = coll[("recommended", "C1")] * 1e3 + fur_g - stand_g
    hand("furnace_axis_rise", basis="furnace body from feet to tube axis (282.8 mm) and the 1/2 in. 6061 platform, "
                                    "both at run 5's shell temperature rise (carbon steel 12e-6/K, agent-proposed; "
                                    "run 10's 6061 CTE): an upper bound; minus the cell stand's growth", shell_C=shell5,
         rise_um=fur_g, platform_um=plat_g, stand_um=stand_g, collision_recommended_um=coll[("recommended", "C1")] * 1e3,
         sum_um=rel_tot, clearance_um=clear4 * 1e3)
    shim = prose("design/growth/cad/groups/frame.py", r"the shims set the axis \(\+-([\d.]+) mm\)")
    row("D", "Furnace bore axis against the cell axis (0.5 mm tube clearance)",
        V(fur_g - stand_g, "um", ref(fur5, r'"shell_max_c_at_750"'), "hand",
          f"furnace body and 1/2 in. platform rise {fur_g:.0f} um (shell {shell5:.0f} C, run 5; platform "
          f"{plat_g:.0f} um) minus the stand's {stand_g:.0f} um; upper bound"),
        V(coll[("recommended", "C1")] * 1e3, "um", coll_src, "sim", "500 N collision, recommended bench"),
        "yes (margin shrinks)", f"Sum {coll[('recommended', 'C1')] * 1e3 + fur_g - stand_g:.0f} um against "
                                f"{clear4 * 1e3:.0f} um: still clear on the recommended bench, about "
                                f"{clear4 * 1e3 - coll[('recommended', 'C1')] * 1e3 - (fur_g - stand_g):.0f} um left. "
                                f"The furnace stays hot all day, so this offset is set once; the shims (+-{shim[0]:.1f} mm, "
                                f"`{shim[1]}`) should be set with the furnace hot. As designed "
                                f"({coll[('as designed', 'C1')]:.2f} mm collision) it fails anyway.",
        diff=f"sum {coll[('recommended', 'C1')] * 1e3 + fur_g - stand_g:.0f} of {clear4 * 1e3:.0f} um")
    cshell5 = prose(f"{R5}/model/furnace.py", r"c_shell: float = ([\d.]+)")
    row("D", "Furnace mass",
        VP(prose("cad/library/mti/OTF-1200X-S/RECONSTRUCTION.md", r"net weight (\d+) kg"), "kg", "pub",
          "MTI manual, S50-LVT (same family); also run 5's furnace.py"),
        V(m_fur4, "kg", src_mfur4, "pub", "MTI product page, used by run 4"),
        "no", "Run 4's 35 kg is the maker's page for this model; the CAD library and run 5 still say 18 kg. Only "
              f"run 5's heat-up and cool-down of the shell ({cshell5[0]:.0f} J/K, `{cshell5[1]}`) would change; holding power does "
              "not. Update the CAD library (run 4's handoff No. 20).")

    # ================================================================================================= TABLE E
    table("E", "Run 5 (power) against run 4 (structural) and run 10 (validation data)", "Run 5", "Run 4 / Run 10")
    row("E", "Scroll pump model and line frequency",
        VP(prose(f"{R5}/data/devices.csv", r"(Agilent IDP-3 \(IDP3B01\))", cast=str), "", "pub", "115 V 60 Hz, 2.0 A running"),
        VP(prose(f"{R4}/README.md", r"runs at (3200 rpm \([\d.]+ Hz)", cast=lambda x: x + ")"), "", "pub", "IDP-3 manual, 60 Hz"),
        "yes", "Same pump on 60 Hz mains; 53.3 Hz forcing is consistent with run 5's 115 V 60 Hz nameplate.",
        diff="none")
    # run 5's vendor table, parsed from its script: VENDOR = [(T, V, I, P), ...]
    vend5_line = text(f"{R5}/model/stage_heater.py")[line_of(f"{R5}/model/stage_heater.py", r"^VENDOR = ") - 1]
    vend5 = [tuple(float(x) for x in t.split(",")) for t in re.findall(r"\(([^()]*)\)", vend5_line)]
    p5v = {int(t[0]): t[3] for t in vend5}
    same = all(abs(p5v[T] - float(vend[(T, "power")])) < 1e-9 for T in (800, 1000, 1200))
    # run 1's own vacuum check of the button, and the alumina emissivity that would match the maker's 1000 C point
    vac = {n: jload(f"{R1}/out/cell/coarse/{n}.json")["result"]["energy_W"]["heater"]
           for n in ("vacuum_1000_button", "vacuum_1000_button_epsAl20", "vacuum_1000_button_epsAl30")}
    eps_match = float(np.interp(float(vend[(1000, "power")]),
                                [vac["vacuum_1000_button_epsAl20"], vac["vacuum_1000_button_epsAl30"]], [0.20, 0.30]))
    d_eps30 = (r1["c950"]["result"]["energy_W"]["heater"]
               - jload(f"{R1}/out/cell/coarse/h2ar60_950_bare_epsAl30.json")["result"]["energy_W"]["heater"])
    hand("run1_vacuum_check", vacuum_1000C_W=vac, maker_1000C_W=float(vend[(1000, "power")]),
         alumina_emissivity_matching_maker=eps_match, cell_950_setpoint_drop_with_eps030_W=d_eps30)
    row("E", "HeatWave 102746 vacuum operating points (800, 1000, 1200 C)",
        V(", ".join(f"{p5v[T]:g}" for T in (800, 1000, 1200)), "W", ref(f"{R5}/model/stage_heater.py", r"^VENDOR = "), "pub"),
        V(f"{vend[(800, 'power')]}, {vend[(1000, 'power')]}, {vend[(1200, 'power')]}", "W", vend_src, "pub"),
        "yes" if same else "no",
        f"{'Identical' if same else 'Differ'} (run 10 checked 10 of 10). Run 5's fit is within "
        f"{jload(f'{R5}/out/stage_heater_checks.json')['vacuum_fit']['max_dev_pct']:.1f} % "
        f"(`{ref(f'{R5}/out/stage_heater_checks.json', r'max_dev_pct')}`); run 1's vacuum "
        f"check runs hot ({vac['vacuum_1000_button']:.1f} W at 1000 C, `{R1}/out/cell/coarse/vacuum_1000_button.json`) "
        f"unless the alumina emissivity is about {eps_match:.2f}, so run 1's powers are upper bounds on radiation; "
        f"its emissivity-0.30 cell case is {d_eps30:.1f} W lower at the 950 C set point.", diff="0" if same else "-")
    row("E", "Stage current against the inline connector (G11b) and heater rating",
        V(grow750["current_a"], "A", cur_src, "sim", f"BYU-type 1200 sccm {byu750['current_a']:.1f} A; "
                                                    f"infiltration 900 C {inf900['current_a']:.1f} A"),
        V(becu_I, "A", src_becu, "pub", f"BeCu connector; heater rated {rating_T:.0f} C ({src_rating})"),
        "yes", f"Under the connector's rating ({100 * (1 - byu750['current_a'] / becu_I):.0f} % margin at the "
               f"BYU-type flow; with run 2's convection {I_of(p_corr_750sub, sp_for_750):.1f} A for a 750 C substrate "
               f"and {I950c:.1f} A for 950 C, {100 * (1 - I_of(p_corr_750sub, sp_for_750) / becu_I):.0f} and "
               f"{100 * (1 - I950c / becu_I):.0f} % margin; the feedthrough's power pins (G12) are also rated "
               f"{pins_I:.0f} A, `{src_pins}`); the button element's own current "
               "limit is not published (HeatWave's 9.5 A at 1200 C is for vacuum).",
        diff=f"{becu_I - grow750['current_a']:.1f} A margin")
    row("E", "Furnace holding power at 750 C",
        V(F5["table"]["steady"][1]["p_hold_w"], "W", ref(fur5, r'"p_hold_w"', after=r'"t_set_c": 750.0'), "sim"),
        VP(prose(f"{R5}/README.md", r"Carbolite-based (\d+ to \d+) W", cast=str), "W", "hand",
           "no MTI figure; run 5's check against Carbolite's holding ratios scaled to the MTI"),
        "-", "No second model of the furnace in the wave; only its gas load can be checked (next row).", diff="-")
    # the furnace's gas load: run 5's formula (constant molar cp, 300-1000 K means) applied to the BYU A feed,
    # against run 1's cp(T) table for BYU A integrated from room to 750 C at run 2's mass flow
    rm5py = f"{R5}/model/run_model.py"
    cpm_line = text(rm5py)[line_of(rm5py, r"^CP_MOLAR = ") - 1]
    cpm = {k: float(v) for k, v in re.findall(r'"(\w+)": ([\d.]+)', cpm_line)}
    std_molar = prose(rm5py, r"^STD_MOLAR = ([\d.e-]+)")[0]
    byuA = {"H2": 0.42, "C2H4": 0.58}
    sccm_A = 1200.0
    q5_gas = sum(sccm_A * x * 1e-6 / 60.0 / std_molar * cpm[sp] for sp, x in byuA.items()) * (750.0 - T_ROOM)
    gtab = jload(f"{R1}/out/handcalc/handcalc.json")["gas"]["BYU growth A (42 % H2, 58 % C2H4)"]
    Tg = np.array([g["T"] for g in gtab], float)
    cpg = np.array([g["cp"] for g in gtab], float)
    TT = np.linspace(T_ROOM + 273.15, 750.0 + 273.15, 400)
    dh = float(np.trapezoid(np.interp(TT, Tg, cpg), TT)) if hasattr(np, "trapezoid") else float(np.trapz(np.interp(TT, Tg, cpg), TT))
    mdot2 = S2["inlet_mass_flow_kg_s"]
    q12_gas = mdot2 * dh
    hand("furnace_gas_load_byuA_1200sccm_750C", run5_formula_W=q5_gas, run1_cp_table_run2_mdot_W=q12_gas,
         mdot_kg_s=mdot2, dh_J_kg=dh)
    row("E", "Furnace gas load: 1200 sccm BYU A heated to 750 C",
        V(q5_gas, "W", ref(rm5py, r"^CP_MOLAR = "), "hand",
          "run 5's formula (constant molar cp) applied here to BYU A"),
        V(q12_gas, "W", ref(s2, r'"inlet_mass_flow_kg_s"'), "hand",
          "run 2's mass flow x run 1's cp(T) for BYU A, integrated from room to 750 C"),
        "yes", f"Agree within {abs(q12_gas / q5_gas - 1):.0%} (ethylene's cp rises with temperature). Either adds "
               f"{q5_gas / F5['table']['steady'][1]['p_hold_w']:.0%} to {q12_gas / F5['table']['steady'][1]['p_hold_w']:.0%} "
               "to the furnace's 750 C hold; the gas gives the heat up again before the cell (run 2: 42 C at the "
               "tube outlet), so it is furnace and tube load, not cell or chiller load.")

    # ================================================================================================= TABLE G
    table("F", "Cell gas volume in the records", "Value", "Where",
          "Volumes for the cell (with or without lines) that different files use.")
    vols = [
        (S2["cell_gas_volume_L"], ref(s2, r'"cell_gas_volume_L"'), "sim",
         "run 2 CFD domain: cross, gate nipple to the closed gate, top nipple, exhaust adapter; stage and tube removed"),
        (*prose(f"{R3}/README.md", r"of the ([\d.]+) L cell"), "sim", "run 3, from run 2"),
        (vol5, src_vol5, "design", "run 5's purge-out (6 volumes), = IF-12's text"),
        (*prose("docs/interfaces.md", r"The growth module holds about ([\d.]+) L"), "design",
         "IF-12 text: cross 1.48, gate valve 0.60, tube 0.25, exhaust 0.20, top 0.10, lines 0.3"),
        (*prose("design/safety/README.md", r"growth module's ([\d.]+) L"), "design", "safety README"),
        (*prose("docs/interfaces.md", r"fixed in the integration pass: ([\d.]+) L"), "design",
         "IF-12 table, DEC-983: the purge calculation"),
        (*prose("control/envelope.yaml", r"volume_L: \{value: ([\d.]+)"), "design",
         "control envelope: placeholder for a 46 mm x 1 m hot-wall tube"),
        (*prose("requirements/requirements.yaml", r"about 1e-4 mbar L/s in ([\d.]+) L"), "design",
         "REQ-306 leak-rate conversion"),
    ]
    for v, s, k, note in vols:
        TABLES["F"]["rows"].append({"quantity": note, "x": V(v, "L", s, k), "y": V("", "", s, k),
                                    "diff": f"{v / S2['cell_gas_volume_L']:.2f} x run 2", "within": "-",
                                    "verdict": ""})
    TABLES["F"]["rows"][0]["verdict"] = "Cell only, as meshed: right for the plume, hold-up and switching."
    TABLES["F"]["rows"][1]["verdict"] = "Same as run 2."
    TABLES["F"]["rows"][2]["verdict"] = (f"Consistent with run 2: {S2['cell_gas_volume_L']:.2f} L plus the gate valve "
                                         "body, preheat tube, tee and lines (IF-12's components) is about 2.9 L. Keep "
                                         "for REQ-310's purge-out.")
    TABLES["F"]["rows"][3]["verdict"] = "The component estimate; keep."
    TABLES["F"]["rows"][4]["verdict"] = "Within 1 % of IF-12's 2.92 L; keep."
    TABLES["F"]["rows"][5]["verdict"] = (f"A conservative bound ({vols[5][0] / vols[3][0]:.2f} x IF-12's component sum) "
                                         "for the flammable-gas purge; fine for safety, but state that REQ-310's cycle "
                                         f"uses {vols[3][0]:.2f} L (run 5: {RM5['run_fast_volume_4p31L']['cell_min']:.1f} "
                                         f"min with {vols[5][0]:.2f} L).")
    TABLES["F"]["rows"][6]["verdict"] = "Should move to IF-12's value (the hot-wall tube is gone)."
    TABLES["F"]["rows"][7]["verdict"] = "Should move to the cell's volume (it sizes the leak check)."

    # ================================================================================================= write out
    write_tables()
    fig(cd1, cool5, t50_1, tau1, sp, sub, pw, tab5, p750_corr, p950_corr, th, gh, gh_b,
        extra=dict(sub750sp=r1["c750"]["result"]["substrate"]["center"],
                   sub950sp=r1["c950"]["result"]["substrate"]["center"],
                   p_corr_750sub=p_corr_750sub, p_corr_950sub=p_corr_950sub,
                   p_imax=[imax5 ** 2 * R_of(t) for t in sp], imax=imax5,
                   t_allow=t_allow, T_pick_45=T_pick_45,
                   drift=(drift_window, drift_window_b)))
    payload = {"status": "simulation cross-check, not validated by measurement",
               "tables": {k: {**{kk: vv for kk, vv in t.items() if kk != "rows"},
                              "rows": [{**r, "x": r["x"].js(), "y": r["y"].js()} for r in t["rows"]]}
                          for k, t in TABLES.items()},
               "hand_calculations": HAND, "hash_audit_run3": audit_res}
    (OUT / "crosscheck.json").write_text(json.dumps(payload, indent=1, default=float))
    print(f"wrote {OUT / 'crosscheck.json'}, tables.md, fig_crosscheck.png; README tables updated")


def write_tables():
    md = []
    for key, t in TABLES.items():
        md.append(f"### {key}. {t['title']}\n")
        if t["intro"]:
            md.append(t["intro"] + "\n")
        if key == "F":
            md.append("| Volume | Value (file:line) | Ratio | Which should move |")
            md.append("|---|---|---|---|")
            for r in t["rows"]:
                md.append(f"| {r['quantity']} | {r['x'].show()} | {r['diff']} | {r['verdict']} |")
        else:
            md.append(f"| Quantity | {t['x']} value (file:line) | {t['y']} value (file:line) | Difference | "
                      "Within the stated uncertainties? | If not, which should move, and the corrected value |")
            md.append("|---|---|---|---|---|---|")
            for r in t["rows"]:
                md.append(f"| {r['quantity']} | {r['x'].show()} | {r['y'].show()} | {r['diff']} | {r['within']} | "
                          f"{r['verdict']} |")
        md.append("")
    body = "\n".join(md)
    (OUT / "tables.md").write_text("<!-- generated by crosscheck.py; do not edit by hand -->\n\n" + body)
    readme = HERE / "README.md"
    if readme.exists():
        s = readme.read_text()
        a, b = "<!-- BEGIN TABLES (crosscheck.py) -->", "<!-- END TABLES -->"
        if a in s and b in s:
            s = s[: s.index(a) + len(a)] + "\n\n" + body + "\n" + s[s.index(b):]
            readme.write_text(s)


def fig(cd1, cool5, t50_1, tau1, sp, sub, pw, tab5, p750c, p950c, th, gh, gh_b, extra):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ink, c1, c2, c3 = "#222222", "#1f77b4", "#d62728", "#7f7f7f"
    fig_, ax = plt.subplots(1, 3, figsize=(15, 5.8))
    # cool-down
    a = ax[0]
    a.plot([t for t, _ in cd1], [T for _, T in cd1], "-o", ms=3, color=c1, label="Run 1 FEA, substrate (Ar, from 950 C set point)")
    tt = np.linspace(cd1[-1][0], t50_1 + 2, 50)
    T_end = cd1[-1][1]
    a.plot(tt, T_ROOM + (T_end - T_ROOM) * np.exp(-(tt - cd1[-1][0]) / tau1), "--", color=c1,
           label=f"Run 1 tail extrapolated (tau {tau1:.0f} min)")
    a.plot([t for t, _ in cool5], [T for _, T in cool5], "-", color=c2, label="Run 5 lumped stage (Ar 1000 sccm, from 750 C)")
    a.axhline(50, color=c3, lw=0.8, ls=":")
    a.text(t50_1 + 1.5, 52, "unload\nbelow 50 C", color=c3, fontsize=7, va="bottom", ha="right")
    a.axvline(extra["t_allow"], color=ink, lw=0.8, ls="-.")
    a.annotate(f"45 min run needs the pick here:\n{extra['t_allow']:.1f} min, {extra['T_pick_45']:.0f} C (run 1)",
               xy=(extra["t_allow"], extra["T_pick_45"]), xytext=(extra["t_allow"] + 2, 330), fontsize=7, color=ink,
               arrowprops=dict(arrowstyle="->", color=ink, lw=0.7))
    a.set_xlabel("minutes after heater off")
    a.set_ylabel("temperature (C)")
    a.set_title("Cool-down (REQ-310)", fontsize=10)
    a.legend(fontsize=7)
    # power against substrate temperature
    a = ax[1]
    a.plot(sub, pw, "-o", color=c1, label="Run 1 FEA, H2/Ar 60/40, set points 550-1200 C (stagnant gas)")
    g = [r for r in tab5 if r["case"].startswith("grow")]
    b = [r for r in tab5 if r["case"].startswith("BYU-type")]
    a.plot([r["t_sub_c"] for r in g], [r["p_el_w"] for r in g], "-s", color=c2, label="Run 5, Ar/H2/C2H4 700 sccm")
    a.plot([r["t_sub_c"] for r in b], [r["p_el_w"] for r in b], "--s", color=c2, mfc="none", label="Run 5, BYU-type 1200 sccm")
    a.plot([extra["sub750sp"], extra["sub950sp"]], [p750c, p950c], "^", color=ink, ms=7, mfc="none",
           label="Run 1 + run 2's convection, at run 1's 750 and 950 C set points (hand)")
    a.plot([750.0, 950.0], [extra["p_corr_750sub"], extra["p_corr_950sub"]], "^", color=ink, ms=8,
           label="the same, at 750 and 950 C substrate (hand)")
    a.plot(sub, extra["p_imax"], ":", color=c3, lw=1.2,
           label=f"BOM supply G84 ({extra['imax']:.0f} A) through HeatWave's R(T) at run 1's button temperature")
    a.set_xlabel("substrate temperature (C)")
    a.set_ylabel("stage heater power (W)")
    a.set_title("Stage power (G84 sizing)", fontsize=10)
    a.legend(fontsize=6.5, loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=1, frameon=False)
    # drift
    a = ax[2]
    a.plot(th / 60, gh, "-", color=c1, label="part means from maxima (a)")
    a.plot(th / 60, gh_b, "--", color=c1, label="posts follow their slow foot (b)")
    a.axvspan(GROWTH_WINDOW_S[0] / 60, GROWTH_WINDOW_S[1] / 60, color=c3, alpha=0.2, label="10 min growth step")
    a.text(GROWTH_WINDOW_S[0] / 60 + 0.3, 120,
           f"{extra['drift'][0]:.1f} to {extra['drift'][1]:.1f} um\nduring growth;\nREQ-401: 2 um",
           fontsize=7, color=ink)
    a.set_xlabel("minutes after heater on (100 C/min to 950 C)")
    a.set_ylabel("substrate rise relative to the cell (um)\nhand calculation on run 1's temperatures")
    a.set_title("Stage thermal growth (REQ-401, REQ-405)", fontsize=10)
    a.legend(fontsize=7)
    for a in ax:
        a.grid(alpha=0.3)
    fig_.suptitle("Simulation cross-check (runs 1, 2, 5; hand calculations on their outputs). Simulation, not measured.",
                  fontsize=10, x=0.01, ha="left")
    fig_.tight_layout(rect=(0, 0, 1, 0.94))
    fig_.savefig(OUT / "fig_crosscheck.png", dpi=130)


if __name__ == "__main__":
    main()
