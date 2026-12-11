#!/usr/bin/env python3
"""Is calibrate_byu.py's capping precursor a real gas-phase species? Ethylene pyrolysis in BYU's hot-wall
tube furnace with Run 3's chosen mechanism (simulation).

What: Run 7's fit to BYU's carbon-infiltrated forest beams (Sypherd 2019, Snow 2020) needed, besides
first-order deposition from C2H4, a lumped "capping precursor" made in the hot zone that deposits fast at
the beam's outer surface and seals it: mole fraction at the sample x_M(900 C) = 7.3e-5 (natural-log SD
0.19), x_M proportional to exp(-E_M/RT) with E_M = 389 +/- 33 kJ/mol (benzene transport properties,
reaction probability 1e-3 fixed; out/calibrate_byu.json). This script asks whether any species or lumped
group predicted by CRECK C1-C3 HT (Run 3's choice, simulation/gas-chemistry/literature/mechanisms.md) has
that level and that temperature dependence at BYU's conditions, and cross-checks with CRECK's soot
mechanism (TOT_HT_SOOT_452_24041), which carries PAH beyond naphthalene and soot-particle lumps (BINs), and
with the Norinaga-Deutschmann mechanism (DETCHEM 2005), the one built for carbon CVD from ethylene.

How: the furnace is an isothermal, isobaric plug flow, i.e. a Lagrangian gas parcel at constant T and P
(Cantera IdealGasConstPressureMoleReactor, energy off) at 86 kPa (Provo, 1390 m). The hot-zone temperature
is 800 to 950 C in 25 C steps and the composition is read at 1.0, 1.5 and 3.0 s of hot residence (the
sample sits about 1.5 s into the hot zone; the bracket covers the furnace's unknown wall profile and gas
heating length). Feed: BYU's H2 311 + C2H4 338 sccm (x_C2H4 = 0.521), the held-out H2 396.5 and 492.4 sccm
rows (x_C2H4 = 0.460 and 0.407) and the
instrument's REQ-312 recipe (199.5 sccm Ar + 189.9 sccm C2H4). Each candidate's apparent activation energy
is a least-squares Arrhenius fit of ln x against 1/T over 850 to 950 C (5 points). Solver: CVODES through
Cantera 3.2.0, rtol 1e-9, atol 1e-20, sparse adaptive preconditioner (Run 3's pfr.Model settings); the
convergence check reruns 900 C with looser and tighter tolerances, a direct dense solver and a 1 ms maximum
step. Sanity checks: Norinaga 2008 Fig. 5 at 1173 K (Run 3's V1 case, against Run 3's stored model values
and the measurements) and Norinaga and Deutschmann 2007 Fig. 8 (pure C2H4 at 900 C, 2 to 15 kPa, 0.24 to
0.95 s; simulation/validation-data/gas-chemistry/).

Mechanisms are fetched at run time and never committed: CRECK C1-C3 HT through Run 3's
simulation/gas-chemistry/scripts/mechanisms.py (its registry and SHA-256 pins, imported read-only with the
cache pointed at --cache), the soot mechanism with the same logic (pinned commit and SHA-256 below). The
soot mechanism's thermo file writes 66 BIN element counts as decimals ("C 160.00"), which ck2yaml rejects,
so a copy with the same counts written as integers is converted; its transport file fails Cantera's
validation (CSOLID declared nonlinear) and is not needed for kinetics, so it is left out.

Run:
    /tmp/venv-infil/bin/python simulation/infiltration/precursor_chem.py [--cache /tmp/cnt-mech-cache] [--no-soot] [--no-norinaga]

Writes out/precursor_chem.json, out/precursor_chem.md and out/fig_precursor_chem.png. Run time on the
runner: about 50 to 80 s with the mechanisms already in --cache (load-dependent), about 70 s from an empty cache (downloads plus
about 17 s converting the soot mechanism); the soot-mechanism runs take about 30 s of the total.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SIM = HERE.parent
GASCHEM_SCRIPTS = SIM / "gas-chemistry" / "scripts"
V1_JSON = SIM / "gas-chemistry" / "out" / "validation" / "V1.json"
NOR2007 = SIM / "validation-data" / "gas-chemistry" / "Norinaga2007_c2h4_pyrolysis_1173K_vs_time_pressure.csv"
CAL_JSON = HERE / "out" / "calibrate_byu.json"

R_KJ = 8.314462618e-3          # kJ/(mol K)
P_PROVO = 86.0e3               # Pa: standard atmosphere at 1390 m (calibrate_byu.py P_PROVO, params.P_CELL)
T_SWEEP_C = [800, 825, 850, 875, 900, 925, 950]
T_FIT_C = [850, 875, 900, 925, 950]
TIMES_S = [0.5, 1.0, 1.5, 3.0]          # 0.5 s: a short effective residence (steep wall ramp), extra
REPORT_TIMES = [1.0, 1.5, 3.0]
T_REF_C = 900
INERTS = ("AR", "HE", "N2")

# Feeds (sccm at 0 C and 1 atm as in Run 3's pfr.py; the mole fractions do not depend on the standard)
FEEDS = {
    "BYU H2 311": {"C2H4": 338.0, "H2": 311.0},
    "BYU H2 396.5": {"C2H4": 338.0, "H2": 396.5},
    "BYU H2 492.4": {"C2H4": 338.0, "H2": 492.4},
    "REQ-312 Ar": {"C2H4": 189.9, "AR": 199.5},
}
BASE = "BYU H2 311"
DILUTION = ["BYU H2 311", "BYU H2 396.5", "BYU H2 492.4"]

# Fitted capping precursor (calibrate_byu.py --gamma 0.001); read from out/calibrate_byu.json when present
FIT_DEFAULT = {"x900": 7.31e-5, "sd_ln": 0.19, "E": 389.0, "E_sd": 33.0}

# CRECK soot mechanism, same repository and commit as Run 3's CRECK C1-C3 HT entry
SOOT_BASE = ("https://raw.githubusercontent.com/CRECKMODELING/Kinetic-Mechanisms/"
             "e70c7b72cb27b6ab7a9c36916d325fc197bdeee5/Gas-Phase/Diesel-Biodiesel/Soot-NOx/TOT_HT_SOOT_452_24041/")
SOOT_FILES = {"kinetics": ("kinetics.CHEMKIN.CKI", "a6bbec7a30ee3b8bad1bb7c0961b9de634c936f0f2385b6f178912cbed94591b"),
              "thermo": ("thermo.CHEMKIN.CKT", "31a9e107f586cf6f07a85e5ef7f3c861be5b16e6d458fe76ee41dbb4292e044f")}
SOOT_CITE = ("Pejpichestakul et al. 2019, doi:10.1016/j.proci.2018.06.104 "
             "(CRECK TOT_HT_SOOT_452_24041; Run 3's mechanisms.md lists it with the CVI-CVD release)")

# Name lists (CRECK naming): C>=6 and H/C<=1.2 species that are not aromatic, and alkylbenzenes the
# H/C rule misses (soot mechanism); cyclic C5/C6 non-aromatics
NONAROMATIC = {"FULVENE", "LC6H6", "LC6H5", "C6H2", "C6H3", "C6H4", "C8H2", "FC10H10",
               # Norinaga-Deutschmann names: linear and branched C6, C6H, and the cyclohexadienyl ring radical
               "L-C6H4", "L-C6H6", "N-C6H5", "N-C6H7", "I-C6H5", "I-C6H7", "C6H", "C-C6H7"}
ALKYLBENZENES = ["C6H5C2H5", "XYLENE", "TMBENZ", "NPBENZ", "RC9H11", "C6H5C4H9", "RC6H5C4H8"]
CYCLIC_NONAROM = ["FULVENE", "C5H6", "C5H5", "MCPTD"]
CARBENES = {"C", "CH2", "CH2(S)", "C3H2"}

# Candidate single species: label -> species names (those present are summed)
SPECIES = [
    ("acetylene C2H2", ["C2H2"]), ("vinylacetylene C4H4", ["C4H4"]), ("1,3-butadiene C4H6", ["C4H6"]),
    ("propyne C3H4-P", ["C3H4-P"]), ("allene C3H4-A", ["C3H4-A"]), ("diacetylene C4H2", ["C4H2"]),
    ("propene C3H6", ["C3H6"]), ("H atom", ["H"]), ("methyl CH3", ["CH3"]), ("vinyl C2H3", ["C2H3"]),
    ("propargyl C3H3", ["C3H3"]), ("C4H3", ["C4H3"]), ("C4H5", ["C4H5"]),
    ("cyclopentadiene C5H6", ["C5H6"]), ("cyclopentadienyl C5H5", ["C5H5"]), ("fulvene", ["FULVENE"]),
    ("benzene C6H6", ["C6H6"]), ("phenyl C6H5", ["C6H5"]), ("naphthalene C10H8", ["C10H8"]),
]
FIG_SERIES = [  # (label, Okabe-Ito color, marker)
    ("acetylene C2H2", "#0072B2", "o"),
    ("C4H4 + C4H6 + C3H4", "#E69F00", "s"),
    ("aromatics (benzene and heavier)", "#009E73", "D"),
    ("naphthalene C10H8", "#CC79A7", "^"),
    ("all radicals", "#D55E00", "v"),
    ("H atom", "#56B4E9", "P"),
    ("phenyl C6H5", "#6A4CE2", "X"),
]
OFFSET = {"naphthalene C10H8": (-38, 6), "acetylene C2H2": (8, -10)}
PAH_LAB, PAH_COL = "PAH (2+ rings, C >= 10)", "#8C564B"
SHORT = {"acetylene C2H2": "C2H2", "C4H4 + C4H6 + C3H4": "C4H4+C4H6+C3H4", "aromatics (benzene and heavier)": "aromatics",
         "naphthalene C10H8": "C10H8", "all radicals": "radicals", "H atom": "H", "phenyl C6H5": "C6H5"}


# ---------------------------------------------------------------------------------------- mechanisms
def load_creck(cache: Path) -> tuple[str, str, dict]:
    """CRECK C1-C3 HT through Run 3's registry (fallback AramcoMech 3.0, then ABF), cache at `cache`."""
    sys.dont_write_bytecode = True           # nothing written into simulation/gas-chemistry/
    sys.path.insert(0, str(GASCHEM_SCRIPTS))
    import mechanisms as M                   # Run 3's script, read-only
    sys.path.pop(0)
    M.CACHE = cache
    errors = {}
    for name in ("creck", "aramco3", "abf"):
        try:
            y = M.fetch(name)
            files = {role: {"url": u, "sha256": h} for role, (u, h) in M.REGISTRY[name]["files"].items()}
            return name, str(y), {"label": M.REGISTRY[name]["label"], "cite": M.REGISTRY[name]["cite"],
                                  "files": files, "fetch_errors": errors}
        except Exception as e:  # noqa: BLE001 - record and try the next mechanism
            errors[name] = repr(e)[:300]
    raise SystemExit(f"no mechanism could be fetched: {errors}")


def load_norinaga(cache: Path) -> tuple[str, dict]:
    """Norinaga-Deutschmann carbon-CVD mechanism through Run 3's registry and DETCHEM converter (cache at `cache`)."""
    sys.dont_write_bytecode = True           # nothing written into simulation/gas-chemistry/
    sys.path.insert(0, str(GASCHEM_SCRIPTS))
    import mechanisms as M                   # Run 3's script, read-only
    sys.path.pop(0)
    M.CACHE = cache
    y = M.fetch("norinaga")
    e = M.REGISTRY["norinaga"]
    files = {role: {"url": u, "sha256": h} for role, (u, h) in e["files"].items()}
    return str(y), {"label": e["label"], "cite": e["cite"], "files": files}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_soot(cache: Path) -> tuple[str, dict]:
    d = cache / "creck_soot"
    d.mkdir(parents=True, exist_ok=True)
    paths = {}
    for role, (fn, want) in SOOT_FILES.items():
        p = d / fn
        if not p.exists():
            req = urllib.request.Request(SOOT_BASE + fn, headers={"User-Agent": "cantera-mechanism-fetch (research use)"})
            with urllib.request.urlopen(req, timeout=180) as r, open(p, "wb") as f:
                f.write(r.read())
        got = sha256(p)
        if got != want:
            raise RuntimeError(f"{fn}: SHA-256 {got} differs from the pinned {want}")
        paths[role] = p
    # integer element counts on the continuation lines (after a line ending in '&'); same values
    patched = d / "thermo.intcounts.CKT"
    if not patched.exists():
        lines = paths["thermo"].read_text(encoding="latin-1").splitlines(keepends=True)
        out = []
        for i, ln in enumerate(lines):
            if i > 0 and lines[i - 1].rstrip().endswith("&"):
                tok = ln.split()
                new = []
                for j in range(0, len(tok), 2):
                    c = float(tok[j + 1])
                    if c != int(c):
                        raise RuntimeError(f"non-integer element count in {ln!r}")
                    new += [tok[j], str(int(c))]
                ln = " ".join(new) + "\n"
            out.append(ln)
        patched.write_text("".join(out), encoding="latin-1")
    y = cache / "creck_soot.yaml"
    if not y.exists():
        cmd = [sys.executable, "-I", "-m", "cantera.ck2yaml", f"--input={paths['kinetics']}",
               f"--thermo={patched}", f"--output={y}", "--permissive", "--quiet"]
        subprocess.run(cmd, check=True, cwd=str(d))
    return str(y), {"label": "CRECK TOT_HT_SOOT_452_24041 (soot, PAH and BIN lumps)", "cite": SOOT_CITE,
                    "files": {r: {"url": SOOT_BASE + fn, "sha256": h} for r, (fn, h) in SOOT_FILES.items()},
                    "notes": "thermo element counts rewritten as integers (same values); transport file not used"}


# ---------------------------------------------------------------------------------------- chemistry
def feed_X(feed: dict) -> dict:
    tot = sum(feed.values())
    return {k: v / tot for k, v in feed.items()}


def run_iso(gas, T_C: float, P: float, X0: dict, times, rtol=1e-9, atol=1e-20, precon=True, max_dt=None):
    """Constant T and P parcel; returns {t: X} at the requested times."""
    import cantera as ct
    gas.TPX = T_C + 273.15, P, X0
    r = ct.IdealGasConstPressureMoleReactor(gas, energy="off", clone=False)
    net = ct.ReactorNet([r])
    net.rtol, net.atol = rtol, atol
    if precon:
        net.preconditioner = ct.AdaptivePreconditioner()
        net.derivative_settings = {"skip-third-bodies": True, "skip-falloff": True}
    if max_dt:
        net.max_time_step = max_dt
    ph = getattr(r, "phase", None) or r.thermo
    out = {}
    for t in sorted(set(times)):
        net.advance(t)
        out[round(t, 6)] = np.array(ph.X, copy=True)
    return out


def classify(gas) -> dict:
    """Group membership from composition (and CRECK names where composition cannot tell)."""
    el = gas.element_names
    def n(s, e):
        return gas.n_atoms(s, e) if e in el else 0.0
    names = gas.species_names
    ch = [s for s in names if all(n(s, e) == 0 for e in el if e not in ("C", "H")) and n(s, "H") + n(s, "C") > 0]
    binl = [s for s in ch if s.startswith("BIN")]
    mol = [s for s in ch if s not in binl]
    arom = [s for s in mol if n(s, "C") >= 6 and n(s, "H") / n(s, "C") <= 1.2 and s not in NONAROMATIC]
    arom += [s for s in ALKYLBENZENES if s in names and s not in arom]
    rad = [s for s in mol if (int(round(n(s, "H"))) % 2 == 1) or s in CARBENES] + [s for s in binl if s.endswith("J")]
    groups = {
        "C3H4 (propyne + allene)": [s for s in ("C3H4-P", "C3H4-A") if s in names],
        "C4H4 + C4H6 + C3H4": [s for s in ("C4H4", "C4H6", "C3H4-P", "C3H4-A") if s in names],
        "aromatics (benzene and heavier)": arom,
        "PAH (2+ rings, C >= 10)": [s for s in arom if n(s, "C") >= 10],
        "ring species (aromatics, fulvene, C5 rings)": arom + [s for s in CYCLIC_NONAROM if s in names],
        "all radicals": rad,
        "soot-particle lumps (BIN)": binl,
        "everything except C2H4, H2, CH4, C2H6": [s for s in names if s not in ("C2H4", "H2", "CH4", "C2H6") + INERTS],
    }
    return {k: v for k, v in groups.items() if v}


def candidates(gas) -> dict:
    names = set(gas.species_names)
    c = {lab: [s for s in sp if s in names] for lab, sp in SPECIES}
    c = {k: v for k, v in c.items() if v}
    c.update(classify(gas))
    return c


def value(gas, X, members) -> float:
    return float(sum(X[gas.species_index(s)] for s in members))


def arrhenius(T_C, x) -> dict:
    """ln x = a - E/(R T): least squares over the points; E and its standard error (kJ/mol)."""
    T = np.asarray(T_C, float) + 273.15
    y = np.log(np.asarray(x, float))
    A = np.vstack([np.ones_like(T), 1.0 / T]).T
    coef = np.linalg.lstsq(A, y, rcond=None)[0]
    resid = y - A @ coef
    dof = max(1, len(y) - 2)
    cov = float(resid @ resid) / dof * np.linalg.inv(A.T @ A)
    def loc(i, j):
        return -R_KJ * math.log(x[j] / x[i]) / (1.0 / T[j] - 1.0 / T[i])
    return {"E_kJ_mol": float(-coef[1] * R_KJ), "E_se_kJ_mol": float(math.sqrt(cov[1, 1]) * R_KJ),
            "E_local_lo_kJ_mol": float(loc(0, len(T) // 2)), "E_local_hi_kJ_mol": float(loc(len(T) // 2, len(T) - 1)),
            "rms_ln_resid": float(math.sqrt(float(resid @ resid) / len(y)))}


# ---------------------------------------------------------------------------------------- sanity checks
def read_csv_commented(path: Path) -> list[dict]:
    with open(path) as f:
        lines = [ln for ln in f if not ln.lstrip().startswith("#") and ln.strip()]
    return list(csv.DictReader(lines))


def sanity_v1(gas, mech: str = "creck") -> dict:
    """Norinaga 2008 Fig. 5, 1173 K: pure C2H4, 8 kPa, isothermal 0.5 s (Run 3's V1, isothermal variant)."""
    X = run_iso(gas, 1173.0 - 273.15, 8000.0, {"C2H4": 1.0}, [0.5])[0.5]
    pts = []
    if V1_JSON.exists():
        for p in json.load(open(V1_JSON))["points"]:
            if p["mech"] == mech and p["T_K"] == 1173 and p["species"] in gas.species_names:
                mine = float(X[gas.species_index(p["species"])])
                pts.append({"species": p["species"], "measured": p["measured"], "run3_model": p["model"], "this_model": mine,
                            "rel_diff_vs_run3": (mine - p["model"]) / p["model"] if p["model"] else None,
                            "log10_model_over_measured": math.log10(mine / p["measured"]) if mine > 0 and p["measured"] > 0 else None})
    return {"case": "Norinaga et al. 2008 Fig. 5 (doi:10.1002/kin.20302), pure C2H4, 8 kPa, 1173 K, isothermal 0.5 s; "
                    "Run 3's V1 (simulation/gas-chemistry/out/validation/V1.json)", "points": pts}


def sanity_v1_E(gas) -> dict:
    """Apparent E over 1123-1223 K (850-950 C) in Norinaga 2008 Fig. 5 (8 kPa, 0.5 s): measured and model."""
    if not V1_JSON.exists():
        return {}
    pts = [p for p in json.load(open(V1_JSON))["points"] if p["mech"] == "creck" and p["T_K"] in (1123, 1173, 1223)]
    TK = [1123, 1173, 1223]
    Xm = {T: run_iso(gas, T - 273.15, 8000.0, {"C2H4": 1.0}, [0.5])[0.5] for T in TK}
    out = {}
    for sp in sorted({p["species"] for p in pts}):
        meas = {p["T_K"]: p["measured"] for p in pts if p["species"] == sp}
        if sorted(meas) != TK or sp not in gas.species_names or min(meas.values()) <= 0:
            continue
        mod = [float(Xm[T][gas.species_index(sp)]) for T in TK]
        out[sp] = {"E_measured": arrhenius([T - 273.15 for T in TK], [meas[T] for T in TK])["E_kJ_mol"],
                   "E_model": arrhenius([T - 273.15 for T in TK], mod)["E_kJ_mol"]}
    return out


def sanity_nor2007(gas) -> dict:
    """Norinaga and Deutschmann 2007 Fig. 8: 1173 K, 2-15 kPa, feed 0.994 C2H4 / 0.002 CH4 / 0.004 C2H6."""
    rows = read_csv_commented(NOR2007)
    smap = {"1,3-C4H6": "C4H6"}
    out = []
    for P_kPa in sorted({float(r["pressure_kPa"]) for r in rows}):
        sub = [r for r in rows if float(r["pressure_kPa"]) == P_kPa]
        ts = sorted({float(r["time_s"]) for r in sub})
        Xs = run_iso(gas, 900.0, P_kPa * 1e3, {"C2H4": 0.994, "CH4": 0.002, "C2H6": 0.004}, ts)
        for r in sub:
            sp = smap.get(r["species"], r["species"])
            if sp not in gas.species_names:
                continue
            m = float(Xs[round(float(r["time_s"]), 6)][gas.species_index(sp)])
            meas = float(r["mole_fraction"])
            out.append({"species": sp, "P_kPa": P_kPa, "t_s": float(r["time_s"]), "measured": meas, "model": m,
                        "log10_ratio": math.log10(m / meas)})
    summ = {}
    for sp in sorted({p["species"] for p in out}):
        lr = [p["log10_ratio"] for p in out if p["species"] == sp]
        summ[sp] = {"n": len(lr), "median_log10": float(np.median(lr)), "median_abs_log10": float(np.median(np.abs(lr)))}
    return {"case": "Norinaga and Deutschmann 2007 Fig. 8 (doi:10.1021/ie061207p), pure C2H4 (Table 1 feed), 1173 K, "
                    "2, 4, 8, 15 kPa, isothermal constant-P parcel at the effective residence time", "points": out, "summary": summ}


# ---------------------------------------------------------------------------------------- analysis
def analyze_mech(gas, cands, feeds, temps, times, extra_times=None) -> dict:
    """Run every feed x temperature; returns values[feed][label][T][t] and cpu times."""
    res, cpu = {}, {}
    for fname in feeds:
        X0 = feed_X(FEEDS[fname])
        res[fname] = {lab: {} for lab in cands}
        for T in temps:
            tt = list(times) + (extra_times(T) if extra_times and fname == BASE else [])
            c0 = time.process_time()
            Xs = run_iso(gas, T, P_PROVO, X0, tt)
            cpu[f"{fname}|{T}"] = time.process_time() - c0
            for lab, mem in cands.items():
                res[fname][lab][T] = {f"{t:g}": value(gas, X, mem) for t, X in Xs.items()}
            if fname == BASE and T == T_REF_C:
                res.setdefault("_full_900", {f"{t:g}": {s: float(X[i]) for i, s in enumerate(gas.species_names) if X[i] > 1e-15}
                                             for t, X in Xs.items()})
    return {"values": res, "cpu_s": cpu}


def t_geo(T_C: float) -> float:
    """Residence at fixed flows and hot length: 1.5 s at 900 C, scaling as 1/T (gas expansion)."""
    return round(1.5 * (T_REF_C + 273.15) / (T_C + 273.15), 6)


def score(x900, fitres, fit) -> dict:
    dl = math.log(x900 / fit["x900"]) / fit["sd_ln"] if x900 > 0 else float("inf")
    dE = (fitres["E_kJ_mol"] - fit["E"]) / math.hypot(fit["E_sd"], fitres["E_se_kJ_mol"])
    return {"level_ratio": x900 / fit["x900"], "level_z": dl, "E_z": dE, "distance": math.hypot(dl, dE)}


def stats_for(values_feed, labels, t, fit, temps_fit=T_FIT_C):
    out = {}
    for lab in labels:
        v = values_feed[lab]
        xs = [v[T][f"{t:g}"] for T in temps_fit]
        if min(xs) <= 0:
            continue
        a = arrhenius(temps_fit, xs)
        x900 = v[T_REF_C][f"{t:g}"]
        out[lab] = {"x": {str(T): v[T][f"{t:g}"] for T in v}, "x900": x900, **a, **score(x900, a, fit)}
    return out


def fit_band(T_K, fit, nsd=1.0):
    x = fit["x900"] * np.exp(-fit["E"] / R_KJ * (1.0 / T_K - 1.0 / (T_REF_C + 273.15)))
    sd = np.sqrt(fit["sd_ln"] ** 2 + (fit["E_sd"] / R_KJ * (1.0 / T_K - 1.0 / (T_REF_C + 273.15))) ** 2)
    return x, x * np.exp(-nsd * sd), x * np.exp(nsd * sd)


# ---------------------------------------------------------------------------------------- output
def sig(o, n=5):
    """Round every float to n significant figures for the JSON (keeps the committed file small)."""
    if isinstance(o, dict):
        return {str(k): sig(v, n) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [sig(v, n) for v in o]
    if isinstance(o, (float, np.floating)):
        x = float(o)
        return float(f"{x:.{n}g}") if math.isfinite(x) else None
    if isinstance(o, np.integer):
        return int(o)
    return o


def fmt(x, d=2):
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return "n/a"
    return f"{x:.{d}e}" if (abs(x) < 1e-2 or abs(x) >= 1e4) and x != 0 else f"{x:.{d + 1}g}"


def make_figure(path: Path, st15, st10, st30, soot15, fit, mech_label, nor15=None, fit_alt=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch, Rectangle
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11.0, 5.4), gridspec_kw={"width_ratios": [1.1, 1.0]})
    Ts = np.array(T_SWEEP_C, float) + 273.15
    Tf = np.array(T_FIT_C, float) + 273.15
    Tg = np.linspace(Ts.min(), Ts.max(), 100)
    xf, lo, hi = fit_band(Tg, fit)
    ax.fill_between(1000.0 / Tg, lo, hi, color="0.82", lw=0)
    ax.plot(1000.0 / Tg, xf, color="black", lw=2.2)
    handles = [(Line2D([], [], color="black", lw=2.2), "fitted capping precursor (calibrate_byu.py)"),
               (Patch(color="0.82"), "fit, 1 SD band (a) / 2 SD box (b)")]
    for lab, col, mk in FIG_SERIES:
        if lab not in st15:
            continue
        xs = [st15[lab]["x"][str(T)] for T in T_SWEEP_C]
        ax.plot(1000.0 / Ts, xs, color=col, lw=2.0, marker=mk, ms=6, mec="white", mew=0.8)
        if soot15 and lab in soot15:
            ax.plot(1000.0 / Tf, [soot15[lab]["x"][str(T)] for T in T_FIT_C], color=col, lw=1.5, ls="--")
        handles.append((Line2D([], [], color=col, lw=2.0, marker=mk, ms=6, mec="white"), lab))
    handles += [(Line2D([], [], color="0.3", lw=1.5, ls="--"), "dashed (a) / open (b): CRECK soot mechanism"),
                (Line2D([], [], color="0.3", lw=1.0), "thin line (b): residence 1.0 to 3.0 s")]
    if nor15:
        handles.append((Line2D([], [], color="0.6", marker="o", ms=6, mec="black", mew=1.3, ls="none"),
                        "black edge (b): Norinaga-Deutschmann mechanism"))
        if PAH_LAB in nor15:
            handles.append((Line2D([], [], color=PAH_COL, marker="h", ms=8, mec="black", mew=1.3, ls="none"),
                            "PAH with 2+ rings (Norinaga-Deutschmann)"))
    if fit_alt:
        handles.append((Rectangle((0, 0), 1, 1, fill=False, ec="black", ls="--", lw=1.0),
                        "dashed box (b): beam refit, reaction probability 2.5e-5 (2 SD)"))
    ax.set_yscale("log")
    ax.set_xlabel("1000 / T (1/K)")
    ax.set_ylabel("mole fraction at the sample")
    top = ax.secondary_xaxis("top", functions=(lambda u: 1000.0 / np.maximum(u, 1e-6) - 273.15,
                                                lambda c: 1000.0 / np.maximum(np.asarray(c, float) + 273.15, 1e-6)))
    top.set_xticks(T_SWEEP_C[::2])
    top.set_xlabel("hot-zone temperature (C)", fontsize=9)
    ax.set_title(f"(a) {mech_label}, 1.5 s, 86 kPa, x_C2H4 0.521", fontsize=9.5, loc="left", pad=28)
    ax.grid(True, which="major", color="0.9", lw=0.6)
    # (b) level against apparent E, with the fitted 2 SD box
    f = fit
    bx.add_patch(Rectangle((f["x900"] * math.exp(-2 * f["sd_ln"]), f["E"] - 2 * f["E_sd"]),
                           f["x900"] * (math.exp(2 * f["sd_ln"]) - math.exp(-2 * f["sd_ln"])), 4 * f["E_sd"], color="0.82", lw=0))
    bx.plot([f["x900"]], [f["E"]], marker="*", ms=13, color="black", ls="none")
    bx.annotate("fit", (f["x900"], f["E"]), xytext=(8, 6), textcoords="offset points", fontsize=8)
    for lab, col, mk in FIG_SERIES:
        if lab not in st15:
            continue
        s = st15[lab]
        bx.errorbar([s["x900"]], [s["E_kJ_mol"]], yerr=[[s["E_se_kJ_mol"]]], color=col, marker=mk, ms=7, mec="white",
                    mew=0.8, ls="none", capsize=2)
        if lab in st10 and lab in st30:
            bx.plot([st10[lab]["x900"], st30[lab]["x900"]], [st10[lab]["E_kJ_mol"], st30[lab]["E_kJ_mol"]], color=col, lw=1.0)
        if soot15 and lab in soot15:
            bx.plot([soot15[lab]["x900"]], [soot15[lab]["E_kJ_mol"]], color=col, marker=mk, ms=7, mfc="white", ls="none")
        bx.annotate(SHORT.get(lab, lab), (s["x900"], s["E_kJ_mol"]), xytext=OFFSET.get(lab, (7, -3)), textcoords="offset points",
                    fontsize=7.5, color="0.15")
        if nor15 and lab in nor15:
            bx.plot([nor15[lab]["x900"]], [nor15[lab]["E_kJ_mol"]], color=col, marker=mk, ms=6, mec="black", mew=1.3, ls="none")
    if nor15 and PAH_LAB in nor15:
        q = nor15[PAH_LAB]
        bx.errorbar([q["x900"]], [q["E_kJ_mol"]], yerr=[[q["E_se_kJ_mol"]]], color=PAH_COL, marker="h", ms=8, mec="black",
                    mew=1.3, ls="none", capsize=2)
        bx.annotate("PAH 2+ rings", (q["x900"], q["E_kJ_mol"]), xytext=(8, -3), textcoords="offset points", fontsize=7.5,
                    color="0.15")
    if fit_alt:
        fa = fit_alt
        bx.add_patch(Rectangle((fa["x900"] * math.exp(-2 * fa["sd_ln"]), fa["E"] - 2 * fa["E_sd"]),
                               fa["x900"] * (math.exp(2 * fa["sd_ln"]) - math.exp(-2 * fa["sd_ln"])), 4 * fa["E_sd"],
                               fill=False, ec="black", ls="--", lw=1.0))
        bx.plot([fa["x900"]], [fa["E"]], marker="*", ms=10, color="white", mec="black", ls="none")
        bx.annotate("refit, 2.5e-5", (fa["x900"], fa["E"] + 2 * fa["E_sd"]), xytext=(-30, 5), textcoords="offset points",
                    fontsize=7.5)
    bx.set_xscale("log")
    bx.set_xlim(1e-8, 0.3)
    bx.set_xlabel("mole fraction at 900 C")
    bx.set_ylabel("apparent activation energy, 850-950 C (kJ/mol)")
    bx.set_title("(b) level and temperature dependence, 1.5 s", fontsize=9.5, loc="left", pad=28)
    bx.axhline(0, color="0.6", lw=0.6)
    bx.grid(True, which="major", color="0.9", lw=0.6)
    fig.legend([h for h, _ in handles], [t for _, t in handles], loc="lower center", ncol=3, fontsize=7.5, frameon=False)
    fig.text(0.995, 0.005, "Simulation", ha="right", va="bottom", fontsize=9, style="italic", color="0.25")
    fig.tight_layout(rect=(0, 0.14, 1, 1))
    fig.savefig(path, dpi=160)
    plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cache", type=Path, default=Path("/tmp/cnt-mech-cache"), help="mechanism cache (not in the repo)")
    ap.add_argument("--out", type=Path, default=HERE / "out")
    ap.add_argument("--no-soot", action="store_true", help="skip the CRECK soot-mechanism cross-check")
    ap.add_argument("--no-norinaga", action="store_true", help="skip the Norinaga-Deutschmann mechanism cross-check")
    a = ap.parse_args()
    t_start = time.time()
    import cantera as ct
    a.out.mkdir(parents=True, exist_ok=True)
    a.cache.mkdir(parents=True, exist_ok=True)

    fit = dict(FIT_DEFAULT)
    if CAL_JSON.exists():
        cf = json.load(open(CAL_JSON))["fit"]
        fit = {"x900": cf["xM900"], "sd_ln": cf["xM900_sd_log"], "E": cf["EM_kJ_mol"], "E_sd": cf["EM_sd_kJ_mol"],
               "gamma": cf["gamma_M_fixed"]}

    mname, myaml, minfo = load_creck(a.cache)
    gas = ct.Solution(myaml)
    cands = candidates(gas)
    mech_label = {"creck": "CRECK C1-C3 HT", "aramco3": "AramcoMech 3.0", "abf": "ABF"}[mname]

    # ---- main sweeps
    t0 = time.time()
    run = analyze_mech(gas, cands, list(FEEDS), T_SWEEP_C, TIMES_S, extra_times=lambda T: [t_geo(T)])
    t_main = time.time() - t0
    V = run["values"]
    labels = list(cands)
    st = {t: stats_for(V[BASE], labels, t, fit) for t in REPORT_TIMES}
    st_short = stats_for(V[BASE], labels, 0.5, fit)
    # fixed flows and hot length: t = 1.5 s (1173.15 K / T)
    geo = {}
    for lab in labels:
        xs = [V[BASE][lab][T][f"{t_geo(T):g}"] for T in T_FIT_C]
        if min(xs) > 0:
            geo[lab] = arrhenius(T_FIT_C, xs)
    # scaling: residence time (1 to 3 s) and C2H4 fraction (H2 dilution) at 900 C, 1.5 s; REQ-312 ratio
    xc = {f: feed_X(FEEDS[f])["C2H4"] for f in FEEDS}
    scal = {}
    for lab in labels:
        b = V[BASE][lab][T_REF_C]
        if b["1"] <= 0 or b["3"] <= 0:
            continue
        n_t = math.log(b["3"] / b["1"]) / math.log(3.0)
        lx = np.log([xc[f] for f in DILUTION])
        ly = np.log([max(V[f][lab][T_REF_C]["1.5"], 1e-300) for f in DILUTION])
        n_x = float(np.polyfit(lx, ly, 1)[0])
        req = V["REQ-312 Ar"][lab][T_REF_C]["1.5"]
        scal[lab] = {"time_exponent_1_to_3s": n_t, "xC2H4_exponent": n_x,
                     "x900_by_feed_1.5s": {f: V[f][lab][T_REF_C]["1.5"] for f in FEEDS},
                     "REQ312_over_BYU_900C_1.5s": req / b["1.5"] if b["1.5"] > 0 else None,
                     "REQ312_x_800C_1.5s": V["REQ-312 Ar"][lab][800]["1.5"]}
    req_expected = xc["REQ-312 Ar"] / xc[BASE]

    # ---- convergence at 900 C, base feed
    X0 = feed_X(FEEDS[BASE])
    variants = {"default: rtol 1e-9, atol 1e-20, preconditioned GMRES": dict(),
                "looser: rtol 1e-7, atol 1e-16": dict(rtol=1e-7, atol=1e-16),
                "tighter: rtol 1e-11, atol 1e-24": dict(rtol=1e-11, atol=1e-24),
                "direct dense solver (no preconditioner)": dict(precon=False),
                "maximum step 1 ms": dict(max_dt=1e-3)}
    conv_vals, conv_cpu = {}, {}
    for k, kw in variants.items():
        c0 = time.process_time()
        Xs = run_iso(gas, T_REF_C, P_PROVO, X0, REPORT_TIMES, **kw)
        conv_cpu[k] = time.process_time() - c0
        conv_vals[k] = {lab: {f"{t:g}": value(gas, Xs[t], m) for t in REPORT_TIMES} for lab, m in cands.items()}
    ref = conv_vals["tighter: rtol 1e-11, atol 1e-24"]
    conv = {}
    for k in variants:
        diffs = [abs(conv_vals[k][lab][t] / ref[lab][t] - 1.0) for lab in cands for t in ref[lab] if ref[lab][t] > 1e-12]
        conv[k] = {"max_rel_diff_vs_tighter": float(max(diffs)), "cpu_s": conv_cpu[k]}
    # Arrhenius E with tighter tolerances for the key groups
    conv_E = {}
    for lab in ("acetylene C2H2", "aromatics (benzene and heavier)", "all radicals", "naphthalene C10H8"):
        if lab in cands:
            xs = []
            for T in T_FIT_C:
                X = run_iso(gas, T, P_PROVO, X0, [1.5], rtol=1e-11, atol=1e-24)[1.5]
                xs.append(value(gas, X, cands[lab]))
            conv_E[lab] = {"E_tight": arrhenius(T_FIT_C, xs)["E_kJ_mol"], "E_default": st[1.5][lab]["E_kJ_mol"]}

    # ---- sanity checks
    san_v1 = sanity_v1(gas)
    san_n7 = sanity_nor2007(gas)
    san_E = sanity_v1_E(gas)

    # ---- soot mechanism cross-check
    soot = None
    if not a.no_soot:
        try:
            c0 = time.time()
            syaml, sinfo = load_soot(a.cache)
            t_conv = time.time() - c0
            sgas = ct.Solution(syaml)
            scands = candidates(sgas)
            c0 = time.time()
            srun = analyze_mech(sgas, scands, [BASE, "REQ-312 Ar"], T_FIT_C, REPORT_TIMES)
            sv = srun["values"]
            sst = {t: stats_for(sv[BASE], list(scands), t, fit) for t in REPORT_TIMES}
            sn7 = sanity_nor2007(sgas)
            pah = sorted(((s, srun["values"]["_full_900"]["1.5"].get(s, 0.0)) for s in scands.get("PAH (2+ rings, C >= 10)", [])),
                         key=lambda kv: -kv[1])[:8]
            soot = {"info": sinfo, "n_species": sgas.n_species, "n_reactions": sgas.n_reactions,
                    "convert_or_load_s": t_conv, "run_s": time.time() - c0, "stats": {f"{t:g}": sst[t] for t in REPORT_TIMES},
                    "REQ312_900C_1.5s": {lab: sv["REQ-312 Ar"][lab][T_REF_C]["1.5"] for lab in scands},
                    "groups": {k: v for k, v in scands.items() if k in classify(sgas)},
                    "top_PAH_900C_1.5s": pah, "sanity_nor2007_summary": sn7["summary"], "cpu_s": srun["cpu_s"]}
        except Exception as e:  # noqa: BLE001 - the cross-check is optional; record why it failed
            soot = {"error": repr(e)[:500]}

    # ---- Norinaga-Deutschmann cross-check: the one mechanism built for carbon CVD from C2H4 (Run 3's converter)
    nor = None
    if not a.no_norinaga:
        try:
            c0 = time.time()
            nyaml, ninfo = load_norinaga(a.cache)
            t_conv = time.time() - c0
            ngas = ct.Solution(nyaml)
            ncands = candidates(ngas)
            c0 = time.time()
            nrun = analyze_mech(ngas, ncands, [BASE, "REQ-312 Ar"], T_FIT_C, REPORT_TIMES)
            nv = nrun["values"]
            nst = {t: stats_for(nv[BASE], list(ncands), t, fit) for t in REPORT_TIMES}
            nor = {"info": ninfo, "n_species": ngas.n_species, "n_reactions": ngas.n_reactions,
                   "convert_or_load_s": t_conv, "run_s": time.time() - c0, "stats": {f"{t:g}": nst[t] for t in REPORT_TIMES},
                   "REQ312_900C_1.5s": {lab: nv["REQ-312 Ar"][lab][T_REF_C]["1.5"] for lab in ncands},
                   "groups": {k: v for k, v in ncands.items() if k in classify(ngas)},
                   "sanity_V1": sanity_v1(ngas, "norinaga"), "sanity_nor2007_summary": sanity_nor2007(ngas)["summary"],
                   "sanity_temperature_dependence_Norinaga2008": sanity_v1_E(ngas),
                   "cpu_s": nrun["cpu_s"]}
        except Exception as e:  # noqa: BLE001 - the cross-check is optional; record why it failed
            nor = {"error": repr(e)[:500]}

    # ---- matches
    def matches(stt):
        lvl = [lab for lab, s in stt.items() if abs(s["level_z"]) <= 2]
        en = [lab for lab, s in stt.items() if abs(s["E_z"]) <= 2]
        return lvl, en
    match = {}
    for t in REPORT_TIMES:
        lvl, en = matches(st[t])
        match[f"{t:g}"] = {"level_within_2SD": lvl, "E_within_2SD": en, "both": [x for x in lvl if x in en]}
    # every single species, ranked
    rank_rows = []
    # ranking needs x(T) for every species: rerun the five temperatures once, storing every species
    every = {T: run_iso(gas, T, P_PROVO, X0, [1.5])[1.5] for T in T_FIT_C}
    for s in gas.species_names:
        if s in INERTS:
            continue
        i = gas.species_index(s)
        xs = [float(every[T][i]) for T in T_FIT_C]
        if min(xs) <= 1e-14:
            continue
        ar = arrhenius(T_FIT_C, xs)
        rank_rows.append({"species": s, "x900": xs[2], **ar, **score(xs[2], ar, fit)})
    rank_rows.sort(key=lambda r: r["distance"])
    rank_E = sorted([r for r in rank_rows if r["x900"] > 1e-8], key=lambda r: abs(r["E_z"]))

    wall = time.time() - t_start
    js = {"what": "Simulation: gas-phase species from C2H4 pyrolysis in BYU's hot-wall furnace compared with the "
                  "capping precursor fitted by calibrate_byu.py",
          "mechanism": {"name": mname, **minfo, "n_species": gas.n_species, "n_reactions": gas.n_reactions},
          "cantera": ct.__version__, "fit": fit, "pressure_Pa": P_PROVO, "temperatures_C": T_SWEEP_C, "fit_temperatures_C": T_FIT_C,
          "feeds": {k: {"flows": v, "x": feed_X(v)} for k, v in FEEDS.items()},
          "candidates": cands, "values": {k: v for k, v in V.items() if k != "_full_900"},
          "full_composition_900C_base": V["_full_900"],
          "stats": {f"{t:g}": st[t] for t in REPORT_TIMES}, "fixed_geometry_E": geo, "scaling": scal,
          "REQ312_expected_ratio_from_params_x_matured": req_expected, "matches": match,
          "ranking_level_and_E": rank_rows[:25], "ranking_E_only_x_gt_1e-8": rank_E[:25],
          "convergence": conv, "convergence_E": conv_E, "sanity_V1": san_v1, "sanity_Norinaga2007": san_n7,
          "sanity_temperature_dependence_Norinaga2008": san_E, "stats_0.5s": st_short,
          "soot": soot, "norinaga": nor, "cpu_s": run["cpu_s"], "wall_s": wall}
    (a.out / "precursor_chem.json").write_text(json.dumps(sig(js), indent=1))
    fit_alt = None
    alt_json = HERE / "out" / "calibrate_byu_gamma2.5e-5.json"
    if alt_json.exists():
        cf2 = json.load(open(alt_json))["fit"]
        fit_alt = {"x900": cf2["xM900"], "sd_ln": cf2["xM900_sd_log"], "E": cf2["EM_kJ_mol"], "E_sd": cf2["EM_sd_kJ_mol"]}
    make_figure(a.out / "fig_precursor_chem.png", st[1.5], st[1.0], st[3.0],
                (soot or {}).get("stats", {}).get("1.5") if soot and "error" not in soot else None, fit, mech_label,
                nor15=(nor or {}).get("stats", {}).get("1.5") if nor and "error" not in nor else None, fit_alt=fit_alt)
    md = write_md(js, st, geo, scal, conv, conv_E, san_v1, san_n7, soot, rank_rows, rank_E, match, fit, mech_label, wall,
                  req_expected, st_short, san_E, nor=nor)
    (a.out / "precursor_chem.md").write_text(md)
    print(f"done in {wall:.0f} s -> {a.out / 'precursor_chem.md'}")


def write_md(js, st, geo, scal, conv, conv_E, san_v1, san_n7, soot, rank_rows, rank_E, match, fit, mech_label, wall,
             req_expected, st_short, san_E, nor=None) -> str:
    f = fit
    L = []
    L.append("# Is the capping precursor a real gas-phase species? (simulation)")
    L.append("")
    L.append(f"Simulation, not a measurement. Gas-phase chemistry of BYU's hot-wall C2H4/H2 furnace computed with {mech_label} "
             f"(Run 3's choice) and cross-checked with CRECK's soot mechanism, compared with the capping precursor that "
             f"`calibrate_byu.py` fitted to BYU's beam densities: x_M(900 C) = {f['x900']:.3g} (natural-log SD {f['sd_ln']:.2f}), "
             f"E_M = {f['E']:.0f} +/- {f['E_sd']:.0f} kJ/mol, reaction probability {f.get('gamma', 1e-3):g} fixed. "
             f"Produced by `precursor_chem.py`.")
    L.append("")
    L.append("## Conclusion")
    L.append("")
    L += conclusion(st, scal, soot, rank_rows, rank_E, match, fit, req_expected, st_short, san_n7, san_E, nor=nor)
    L.append("")
    L.append("## Setup and assumptions")
    L.append("")
    L.append("| Item | Value | Source |")
    L.append("|---|---|---|")
    L.append("| Reactor model | isothermal, isobaric plug flow: a gas parcel at the hot-zone temperature for 1.0, 1.5 or 3.0 s (Cantera IdealGasConstPressureMoleReactor, energy off) | assumption; the bracket stands in for the unknown wall profile and gas-heating length |")
    L.append("| Furnace | 24 mm i.d. quartz tube, hot zone about 30 cm, sample at its center | params.MATURED (simulation/infiltration/params.py) |")
    L.append("| Residence before the sample | about 1.5 s; for reference, 15 cm at 900 C and 649 sccm gives 1.24 s with sccm at 0 C and 1 atm, 1.35 s at 25 C and 1 atm | params.MATURED; this script's arithmetic (86 kPa, plug flow) |")
    L.append("| Temperatures | 800 to 950 C in 25 C steps; Arrhenius fits over 850 to 950 C (5 points) | BYU plateau data at 850, 900, 950 C (calibrate_byu.py) |")
    L.append(f"| Pressure | {P_PROVO/1e3:.0f} kPa | standard atmosphere at Provo's 1390 m (calibrate_byu.py P_PROVO; theses say atmospheric) |")
    L.append("| Feed, BYU recipe | H2 311 + C2H4 338 sccm, x_C2H4 = 0.521 | Sypherd 2019 Table 2.1 via calibrate_byu.py |")
    L.append("| H2 dilutions | H2 396.5 and 492.4 sccm with 338 sccm C2H4 give x_C2H4 = 0.460 and 0.407 (as calibrate_byu.py computes them) | Snow 2020 via calibrate_byu.py |")
    L.append("| REQ-312 recipe | 199.5 sccm Ar + 189.9 sccm C2H4, no H2 (x_C2H4 = 0.488), same 86 kPa | requirements.yaml REQ-312 (Wood 2011) |")
    L.append("| sccm convention | mole fractions do not depend on it; only the time-to-length conversion does (0 C, as Run 3's pfr.py; 25 C makes residence 9 % longer) | Run 3 pfr.py docstring |")
    L.append(f"| Mechanism | {js['mechanism']['label']}; fetched and SHA-256-checked by Run 3's mechanisms.py into a cache outside the repo | {js['mechanism']['cite']} |")
    if soot and "error" not in soot:
        L.append(f"| Cross-check mechanism | {soot['info']['label']}; {soot['n_species']} species, {soot['n_reactions']} reactions; thermo element counts rewritten as integers, transport file not used | {soot['info']['cite']} |")
    L.append("| Solver | CVODES (Cantera " + js["cantera"] + "), rtol 1e-9, atol 1e-20, adaptive preconditioner (GMRES) | Run 3 pfr.Model |")
    L.append("| Radicals | C/H species with an odd H count, plus the carbenes CH2, CH2(S), C3H2 and atomic C; BIN species with a J suffix in the soot mechanism | composition |")
    L.append("| Aromatics | non-BIN C/H species with at least 6 C and H/C at most 1.2, without fulvene, linear C6 and polyynes, plus alkylbenzenes; in CRECK C1-C3 HT: C6H6, C6H5, C10H8 (the heaviest species; Run 3's species map notes it stands for heavier PAH) | composition and CRECK names |")
    L.append("")
    L.append(f"## Candidates, {mech_label}, BYU recipe, 1.5 s, 86 kPa")
    L.append("")
    L.append("x_fit = the fitted precursor level at 900 C. E = Arrhenius fit of ln x over 850-950 C with its standard error "
             "(curvature only, not mechanism error); local E over 850-900 and 900-950 C. z = distance from the fit in "
             "combined standard deviations (level: natural log over 0.19; E: over the root sum of squares of 33 and the SE).")
    L.append("")
    L.append("| Candidate | x 850 C | x 900 C | x 950 C | x900 / x_fit | E (kJ/mol) | local E 850-900 / 900-950 | z level | z E |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    s15 = st[1.5]
    for lab in s15:
        s = s15[lab]
        L.append(f"| {lab} | {fmt(s['x']['850'])} | {fmt(s['x']['900'])} | {fmt(s['x']['950'])} | {fmt(s['level_ratio'])} | "
                 f"{s['E_kJ_mol']:.0f} +/- {s['E_se_kJ_mol']:.0f} | {s['E_local_lo_kJ_mol']:.0f} / {s['E_local_hi_kJ_mol']:.0f} | "
                 f"{s['level_z']:+.1f} | {s['E_z']:+.1f} |")
    L.append(f"| **fitted precursor** | {fmt(fit_band(np.array([1123.15]), f)[0][0])} | {fmt(f['x900'])} | {fmt(fit_band(np.array([1223.15]), f)[0][0])} | 1 | {f['E']:.0f} +/- {f['E_sd']:.0f} | | 0 | 0 |")
    L.append("")
    L.append("## Residence bracket, fixed-geometry residence, dilution and REQ-312")
    L.append("")
    L.append("The 0.5 s columns are an extra, shorter effective residence (a steep wall ramp would shorten the time at the "
             "plateau temperature); the match criteria use 1.0 to 3.0 s only. "
             "Time exponent: d ln x / d ln t between 1.0 and 3.0 s at 900 C (calibrate_byu/params assume 1). x_C2H4 exponent: "
             "slope of ln x against ln x_C2H4 over the five dilutions at 900 C, 1.5 s (params assume 1). Fixed geometry: "
             "residence 1.5 s x 1173 K / T, as for fixed flows and hot length. REQ-312 ratio: x in the Ar recipe over x in "
             f"BYU's recipe, 900 C, 1.5 s (params.x_matured scales by x_C2H4 only: {req_expected:.2f}).")
    L.append("")
    L.append("| Candidate | x900 0.5 / 1.0 / 3.0 s | E 0.5 s | E 1.0 s | E 3.0 s | E fixed geometry | time exponent | x_C2H4 exponent | x900 at x_C2H4 0.460 / 0.407 | REQ-312 / BYU | REQ-312 x at 800 C |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for lab in s15:
        if lab not in scal:
            continue
        sc = scal[lab]
        e1 = st[1.0].get(lab, {}).get("E_kJ_mol", float("nan"))
        e3 = st[3.0].get(lab, {}).get("E_kJ_mol", float("nan"))
        eg = geo.get(lab, {}).get("E_kJ_mol", float("nan"))
        fb = sc["x900_by_feed_1.5s"]
        e05 = st_short.get(lab, {}).get("E_kJ_mol", float("nan"))
        x05 = st_short.get(lab, {}).get("x900", float("nan"))
        L.append(f"| {lab} | {fmt(x05)} / {fmt(st[1.0][lab]['x900'])} / {fmt(st[3.0][lab]['x900'])} | {e05:.0f} | {e1:.0f} | {e3:.0f} | {eg:.0f} | "
                 f"{sc['time_exponent_1_to_3s']:.2f} | {sc['xC2H4_exponent']:.2f} | {fmt(fb['BYU H2 396.5'])} / {fmt(fb['BYU H2 492.4'])} | "
                 f"{fmt(sc['REQ312_over_BYU_900C_1.5s'])} | {fmt(sc['REQ312_x_800C_1.5s'])} |")
    L.append("")
    if soot and "error" not in soot:
        L.append("## Cross-check: CRECK soot mechanism (PAH and soot lumps), BYU recipe, 1.5 s")
        L.append("")
        L.append("| Candidate | x 850 C | x 900 C | x 950 C | x900 / x_fit | E (kJ/mol) | z level | z E | REQ-312 x 900 C |")
        L.append("|---|---|---|---|---|---|---|---|---|")
        for lab, s in soot["stats"]["1.5"].items():
            L.append(f"| {lab} | {fmt(s['x']['850'])} | {fmt(s['x']['900'])} | {fmt(s['x']['950'])} | {fmt(s['level_ratio'])} | "
                     f"{s['E_kJ_mol']:.0f} +/- {s['E_se_kJ_mol']:.0f} | {s['level_z']:+.1f} | {s['E_z']:+.1f} | {fmt(soot['REQ312_900C_1.5s'][lab])} |")
        L.append("")
        L.append("Most abundant PAH with 10 or more C at 900 C, 1.5 s (soot mechanism): " +
                 ", ".join(f"{n} {fmt(x)}" for n, x in soot["top_PAH_900C_1.5s"]) + ".")
        e10 = soot["stats"]["1"]; e30 = soot["stats"]["3"]
        L.append("")
        L.append("Apparent E at 1.0 / 3.0 s (soot mechanism): " + "; ".join(
            f"{lab} {e10[lab]['E_kJ_mol']:.0f} / {e30[lab]['E_kJ_mol']:.0f}" for lab in soot["stats"]["1.5"] if lab in e10 and lab in e30) + " kJ/mol.")
        L.append("")
    elif soot:
        L.append(f"Soot-mechanism cross-check failed: {soot['error']}")
        L.append("")
    if nor and "error" not in nor:
        L.append("## Cross-check: Norinaga-Deutschmann mechanism (built for carbon CVD from C2H4), BYU recipe, 1.5 s")
        L.append("")
        L.append(f"{nor['info']['label']}; {nor['n_species']} species and {nor['n_reactions']} reactions as loaded. "
                 f"Fetched and converted by Run 3's mechanisms.py and detchem2ck.py into the cache outside the repo. {nor['info']['cite']}.")
        L.append("")
        L.append("| Candidate | x 850 C | x 900 C | x 950 C | x900 / x_fit | E (kJ/mol) | z level | z E | REQ-312 x 900 C |")
        L.append("|---|---|---|---|---|---|---|---|---|")
        for lab, s in nor["stats"]["1.5"].items():
            L.append(f"| {lab} | {fmt(s['x']['850'])} | {fmt(s['x']['900'])} | {fmt(s['x']['950'])} | {fmt(s['level_ratio'])} | "
                     f"{s['E_kJ_mol']:.0f} +/- {s['E_se_kJ_mol']:.0f} | {s['level_z']:+.1f} | {s['E_z']:+.1f} | {fmt(nor['REQ312_900C_1.5s'][lab])} |")
        L.append("")
        e10 = nor["stats"]["1"]; e30 = nor["stats"]["3"]
        L.append("Apparent E at 1.0 / 3.0 s (Norinaga-Deutschmann): " + "; ".join(
            f"{lab} {e10[lab]['E_kJ_mol']:.0f} / {e30[lab]['E_kJ_mol']:.0f}" for lab in nor["stats"]["1.5"] if lab in e10 and lab in e30) + " kJ/mol.")
        L.append("")
    elif nor:
        L.append(f"Norinaga-Deutschmann cross-check failed: {nor['error']}")
        L.append("")
    L.append(f"## Closest single species ({mech_label}, 1.5 s)")
    L.append("")
    L.append("Ranked by the combined distance in level and E: " + "; ".join(
        f"{r['species']} (x900 {fmt(r['x900'])}, E {r['E_kJ_mol']:.0f}, z {r['level_z']:+.1f} / {r['E_z']:+.1f})" for r in rank_rows[:8]) + ".")
    L.append("")
    L.append("Ranked by E alone (any level above 1e-8, since the fitted level is tied to the assumed reaction probability): " + "; ".join(
        f"{r['species']} (E {r['E_kJ_mol']:.0f} +/- {r['E_se_kJ_mol']:.0f}, x900 {fmt(r['x900'])})" for r in rank_E[:8]) + ".")
    L.append("")
    L.append("## Convergence check (900 C, BYU recipe)")
    L.append("")
    L.append("Every candidate and group at 1.0, 1.5 and 3.0 s against a run with rtol 1e-11 and atol 1e-24:")
    L.append("")
    L.append("| Variant | max relative difference | CPU (s) |")
    L.append("|---|---|---|")
    for k, v in conv.items():
        L.append(f"| {k} | {v['max_rel_diff_vs_tighter']:.1e} | {v['cpu_s']:.2f} |")
    L.append("")
    L.append("Apparent E with the tighter tolerances (default in brackets): " + "; ".join(
        f"{k} {v['E_tight']:.1f} ({v['E_default']:.1f})" for k, v in conv_E.items()) + " kJ/mol. The batch formulation has no "
             "spatial step; CVODES picks its own steps within the tolerances, and the 1 ms cap shows the result does not depend on them.")
    L.append("")
    L.append("## Sanity check: is the mechanism used correctly?")
    L.append("")
    pts = san_v1["points"]
    if pts:
        mx = max(abs(p["rel_diff_vs_run3"]) for p in pts if p["rel_diff_vs_run3"] is not None)
        L.append(f"1. {san_v1['case']}: this script's numbers match Run 3's stored model values to a relative {mx:.1e} "
                 "(same mechanism, same conditions). Against the measurements, log10(model/measured): " +
                 ", ".join(f"{p['species']} {p['log10_model_over_measured']:+.2f}" for p in pts) + ".")
    s7 = san_n7["summary"]
    L.append(f"2. {san_n7['case']}, {sum(v['n'] for v in s7.values())} points: median log10(model/measured) " +
             ", ".join(f"{k} {v['median_log10']:+.2f} (median abs {v['median_abs_log10']:.2f}, n {v['n']})" for k, v in s7.items()) +
             ". Stated measurement errors: 9 % for gases, 28 % for benzene (p. 3548).")
    if soot and "error" not in soot:
        s7s = soot["sanity_nor2007_summary"]
        L.append("   Soot mechanism on the same points: " + ", ".join(
            f"{k} {v['median_log10']:+.2f}" for k, v in s7s.items()) + ".")
    if nor and "error" not in nor:
        s7n = nor["sanity_nor2007_summary"]
        L.append("   Norinaga-Deutschmann mechanism on the same points: " + ", ".join(
            f"{k} {v['median_log10']:+.2f}" for k, v in s7n.items()) + ".")
        npts = nor["sanity_V1"]["points"]
        if npts:
            nmx = max(abs(q["rel_diff_vs_run3"]) for q in npts if q["rel_diff_vs_run3"] is not None)
            L.append(f"   Norinaga-Deutschmann on Run 3's V1 (1173 K): matches Run 3's stored values to a relative {nmx:.1e}; "
                     "log10(model/measured): " + ", ".join(f"{q['species']} {q['log10_model_over_measured']:+.2f}" for q in npts) + ".")
        nE = nor.get("sanity_temperature_dependence_Norinaga2008") or {}
        if nE:
            L.append("   Norinaga-Deutschmann, apparent E over 1123-1223 K in Norinaga 2008 Fig. 5, measured / model: " +
                     ", ".join(f"{k} {v['E_measured']:.0f} / {v['E_model']:.0f}" for k, v in nE.items()) + " kJ/mol.")
    if san_E:
        L.append("3. Temperature dependence, Norinaga 2008 Fig. 5 (8 kPa, 0.5 s), apparent E over 1123-1223 K, measured / "
                 f"{mech_label}: " + ", ".join(f"{k} {v['E_measured']:.0f} / {v['E_model']:.0f}" for k, v in san_E.items()) +
                 " kJ/mol (3 points each; different pressure and dilution from BYU's furnace, so this checks the mechanism's "
                 "temperature dependence, not the BYU numbers).")
    L.append("")
    L.append(f"Run time {wall:.0f} s (wall). Command: `/tmp/venv-infil/bin/python simulation/infiltration/precursor_chem.py`.")
    L.append("")
    return "\n".join(L)


def conclusion(st, scal, soot, rank_rows, rank_E, match, fit, req_expected, st_short, san_n7, san_E, nor=None) -> list[str]:
    """Data-driven statements, then the interpretation built from the same numbers."""
    L = []
    s15 = st[1.5]
    both = sorted({lab for t in match for lab in match[t]["both"]})
    lvl = sorted({lab for t in match for lab in match[t]["level_within_2SD"]})
    en = sorted({lab for t in match for lab in match[t]["E_within_2SD"]})
    if both:
        L.append(f"- Level and temperature dependence both within 2 SD of the fit (at 1.0, 1.5 or 3.0 s): {', '.join(both)}.")
    else:
        L.append("- No species or group matches both the fitted level and the fitted temperature dependence (2 SD) at 1.0, 1.5 or 3.0 s.")
    L.append(f"- Level within 2 SD (any of the three residences): {', '.join(lvl) if lvl else 'none'}.")
    L.append(f"- Apparent E within 2 SD of {fit['E']:.0f} kJ/mol (any of the three residences): {', '.join(en) if en else 'none'}.")
    ok_soot = soot and "error" not in soot
    if ok_soot:
        sb = sorted({lab for t, sst in soot["stats"].items() for lab, s in sst.items() if abs(s["level_z"]) <= 2 and abs(s["E_z"]) <= 2})
        se = sorted({lab for t, sst in soot["stats"].items() for lab, s in sst.items() if abs(s["E_z"]) <= 2})
        L.append(f"- Soot mechanism: both within 2 SD: {', '.join(sb) if sb else 'none'}; E within 2 SD: {', '.join(se) if se else 'none'}.")
    if nor and "error" not in nor:
        nb = sorted({lab for t, sst in nor["stats"].items() for lab, s in sst.items() if abs(s["level_z"]) <= 2 and abs(s["E_z"]) <= 2})
        ne = sorted({lab for t, sst in nor["stats"].items() for lab, s in sst.items() if abs(s["E_z"]) <= 2})
        L.append(f"- Norinaga-Deutschmann mechanism (built for carbon CVD from C2H4): both within 2 SD: {', '.join(nb) if nb else 'none'}; "
                 f"E within 2 SD: {', '.join(ne) if ne else 'none'}.")
    L.append("")
    g = lambda lab, k="x900": s15.get(lab, {}).get(k, float("nan"))  # noqa: E731
    ar, ac, c4, rad, ph, hh = ("aromatics (benzene and heavier)", "acetylene C2H2", "C4H4 + C4H6 + C3H4", "all radicals",
                               "phenyl C6H5", "H atom")
    inv_ph = float(f"{1.0 / g(ph, 'level_ratio'):.2g}")
    mx_err = max(abs(v["median_log10"]) for k, v in san_n7["summary"].items() if k != "C2H4")
    tdep = ", ".join(f"{k} {v['E_model']:.0f} against {v['E_measured']:.0f} kJ/mol" for k, v in san_E.items()
                     if k in ("C6H6", "C2H2", "C4H4"))
    txt = (f"**Plain answer (simulation).** At BYU's conditions the gas-phase chemistry does not produce a species with the "
           f"fitted precursor's level and temperature dependence. The abundant closed-shell products are 100 to 1000 times the "
           f"fitted level at 900 C and 1.5 s (acetylene {fmt(g(ac))}, aromatics {fmt(g(ar))}, C4H4 + C4H6 + C3H4 {fmt(g(c4))}) "
           f"and rise far more slowly with temperature than 389 kJ/mol: E = {g(ac, 'E_kJ_mol'):.0f} kJ/mol for acetylene, "
           f"{g(ar, 'E_kJ_mol'):.0f} for the aromatics, and {g(c4, 'E_kJ_mol'):.0f} for the C4/C3H4 group, which is consumed as "
           f"temperature rises (the C5 rings and fulvene behave the same way). ")
    if ok_soot:
        ss = soot["stats"]["1.5"]
        txt += (f"The soot mechanism, which reproduces Norinaga's benzene better, flattens these further: aromatics "
                f"{ss.get(ar, {}).get('E_kJ_mol', float('nan')):.0f}, PAH with 2+ rings "
                f"{ss.get('PAH (2+ rings, C >= 10)', {}).get('E_kJ_mol', float('nan')):.0f} and soot-particle lumps "
                f"{ss.get('soot-particle lumps (BIN)', {}).get('E_kJ_mol', float('nan')):.0f} kJ/mol (the BINs at "
                f"{fmt(ss.get('soot-particle lumps (BIN)', {}).get('x900', float('nan')))}). ")
    txt += (f"The radical pool as a whole sits at the fitted level ({fmt(g(rad))}, {g(rad, 'level_ratio'):.2f} times) but falls "
            f"with temperature (E = {g(rad, 'E_kJ_mol'):.0f} +/- {g(rad, 'E_se_kJ_mol'):.0f} kJ/mol): the pool "
            f"is mostly cyclopentadienyl ({fmt(g('cyclopentadienyl C5H5'))}), which is consumed as temperature rises; H atoms rise (E = {g(hh, 'E_kJ_mol'):.0f}) but at {fmt(g(hh))}. "
            f"The only single species with E near 389 kJ/mol is phenyl ({g(ph, 'E_kJ_mol'):.0f} +/- {g(ph, 'E_se_kJ_mol'):.0f}"
            + (f"; {soot['stats']['1.5'][ph]['E_kJ_mol']:.0f} in the soot mechanism" if ok_soot and ph in soot["stats"]["1.5"] else "")
            + f"), at {fmt(g(ph))}, about 1/{inv_ph:.0f} of the fitted level. Shortening the effective residence "
            f"to 0.5 s steepens the aromatics (E = {st_short.get(ar, {}).get('E_kJ_mol', float('nan')):.0f}) but leaves them "
            f"{st_short.get(ar, {}).get('level_ratio', float('nan')):.0f} times too abundant. The mechanism's errors in the sanity "
            f"checks (per-species medians up to {mx_err:.2f} in log10, a factor of {10 ** mx_err:.1f}, on Norinaga's products at "
            f"900 C) are much "
            f"smaller than these gaps, and where Norinaga's data test the temperature dependence the mechanism is steeper than "
            f"measured ({tdep}), so the real species are, if anything, flatter still. ")
    ok_nor = nor and "error" not in nor
    if ok_nor:
        pah = "PAH (2+ rings, C >= 10)"
        ns, n1, n3 = nor["stats"]["1.5"], nor["stats"]["1"], nor["stats"]["3"]
        b7 = nor["sanity_nor2007_summary"].get("C6H6", {}).get("median_log10", float("nan"))
        txt += (f"The Norinaga-Deutschmann mechanism, the one built for carbon CVD from ethylene (benzene within "
                f"{abs(b7):.2f} in log10 of Norinaga's measurements, against {abs(san_n7['summary'].get('C6H6', {}).get('median_log10', float('nan'))):.2f} for CRECK), "
                f"is steeper: aromatics {ns[ar]['E_kJ_mol']:.0f}, PAH with 2+ rings {ns[pah]['E_kJ_mol']:.0f} kJ/mol "
                f"({n1[pah]['E_kJ_mol']:.0f} at 1.0 s, within 2 SD of the fit) and the radical pool {ns[rad]['E_kJ_mol']:.0f}. But the "
                f"PAH sit at {n1[pah]['level_ratio']:.0f} to {n3[pah]['level_ratio']:.0f} times the fitted level (1.0 to 3.0 s) and the "
                f"radicals at {ns[rad]['level_ratio']:.1f} times with too flat a rise. ")
    txt += ("So the capping precursor, read literally as a gas-phase species whose mole fraction rises 30-fold from 850 to 950 C "
            "at about 7e-5 with the assumed reaction probability, is not chemically plausible on this evidence"
            + ("; the closest candidates are the PAH with two or more rings, which would need a reaction probability lower by the "
               "same factor (next paragraph)." if ok_nor else "; no candidate species can be named."))
    L.append(txt)
    L.append("")
    # what could carry the steep temperature dependence instead
    gam = fit.get("gamma", 1e-3)
    def rms_of(tag):  # beam-fit RMS (kg/m3) from calibrate_byu.py runs with the given output tag, if present
        pth = HERE / "out" / f"calibrate_byu{tag}.json"
        return json.load(open(pth))["fit"]["rms_kg_m3"] if pth.exists() else float("nan")
    need = lambda lab: (gam * fit["x900"] / g(lab), fit["E"] - g(lab, "E_kJ_mol"))  # noqa: E731
    ga, ea = need(ar)
    gc, ec = need(ac)
    L.append("**What could carry the 389 kJ/mol instead (refits in alt_precursor.md).** (1) The surface step. The fit "
             "fixes the precursor's reaction probability, so its E is all in the gas-phase level. If the capping species were an "
             "abundant closed-shell molecule whose uptake is reaction-limited, the deposition rate would go as gamma(T) x(T): "
             f"the aromatics would need gamma of about {ga:.0e} at 900 C with an activation energy near {ea:.0f} kJ/mol, acetylene "
             f"about {gc:.0e} and {ec:.0f} kJ/mol (for comparison, the same fit's C2H4 deposition has Ea = 244 +/- 21 kJ/mol). "
             f"But a species that reacts {gam / ga:.0f} times more slowly than the fitted one penetrates about "
             f"{math.sqrt(gam / ga):.0f} times deeper (the penetration depth goes as gamma^-1/2), so it would infiltrate the beam "
             "rather than cap it. Refitting the beams with gamma fixed lower (calibrate_byu.py --gamma) bears this out: "
             f"2.5e-5 still fits (RMS {rms_of('_gamma2.5e-5'):.0f} against {rms_of(''):.0f} kg/m3) and 5e-6 does not "
             f"(RMS {rms_of('_gamma5e-6'):.0f})."
             + (f" The PAH with two or more rings in the Norinaga-Deutschmann mechanism are the closest case: gamma of about "
                f"{gam * fit['x900'] / nor['stats']['1.5']['PAH (2+ rings, C >= 10)']['x900']:.1e} with about "
                f"{fit['E'] - nor['stats']['1.5']['PAH (2+ rings, C >= 10)']['E_kJ_mol']:.0f} kJ/mol in the uptake, so "
                f"{math.sqrt(nor['stats']['1.5']['PAH (2+ rings, C >= 10)']['x900'] / fit['x900']):.0f} times deeper, inside the "
                "range that still fits. Both mechanisms rise more steeply with temperature than Norinaga 2008's measured benzene "
                "(sanity check 3), so the real PAH may be flatter, which would leave more of the 389 kJ/mol to the uptake."
                if nor and "error" not in nor else "")
             + " (2) A temperature-dependent step that the lumped precursor absorbs, for example the "
             "closure porosity, which the fit holds at 0.05 for every temperature.")
    L.append("")
    # scaling consequences for params.x_matured
    sa, sc_ = scal.get(ar, {}), scal.get(ac, {})
    L.append("**Consequences for params.x_matured (linear in residence and in x_C2H4).** No real candidate scales that way: "
             f"between 1 and 3 s the aromatics grow as t^{sa.get('time_exponent_1_to_3s', float('nan')):.2f}, acetylene as "
             f"t^{sc_.get('time_exponent_1_to_3s', float('nan')):.2f} and the radical pool as "
             f"t^{scal.get(rad, {}).get('time_exponent_1_to_3s', float('nan')):.2f}; with H2 dilution the aromatics go as "
             f"x_C2H4^{sa.get('xC2H4_exponent', float('nan')):.2f} and acetylene as x_C2H4^{sc_.get('xC2H4_exponent', float('nan')):.2f}. "
             f"In REQ-312's H2-free Ar recipe at 900 C and 1.5 s the aromatics are {fmt(sa.get('REQ312_over_BYU_900C_1.5s'))} times "
             f"and acetylene {fmt(sc_.get('REQ312_over_BYU_900C_1.5s'))} times their BYU-recipe levels, against "
             f"{req_expected:.2f} from x_C2H4 alone.")
    return L


if __name__ == "__main__":
    main()
