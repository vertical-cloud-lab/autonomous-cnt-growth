"""Short-wave radiation through the viewport glass: a band correction to the gray cavity model.

Question: the cell model treats every cavity face as gray, so the Kodial glass (emissivity 0.90) absorbs 90 % of all
radiation that reaches it. Kodial (Corning 7056) is nearly clear at short wavelengths. How much of the heat the model
puts into the glass should pass through it, and how much does the glass's temperature difference (and so its thermal
stress, README section 6) drop?

Method:
- Take the converged temperature field of a steady case and the same closed view factors (.vwf).
- Solve a band radiosity, J = E + rho (F J), for the band lam1-lam2:
  - E_j = eps_j sigma T_j^4 [F(lam2 T_j) - F(lam1 T_j)] on every non-glass face, using the gray model's eps_j;
  - the glass emits nothing in the band (it is at under 400 K) and acts as a near sink: it reflects RHO_G and
    absorbs A_G, and the rest (TAU_G) leaves the cell.
- The gray model let the glass absorb eps_glass of the band irradiation G_i; really it absorbs A_G. So the flux to
  take back out of each glass face is q_i = -(eps_glass - A_G) G_i. run.py applies it as *DFLUX (case key glass_sw).
- One pass from the uncorrected field. The hot parts' temperatures barely change; the script reports the band
  irradiation recomputed from the corrected field (--check-from) as the size of a second pass.

Glass optical data (literature/notes.md):
- Accu-Glass catalog p. 140: the transmission curve for 1 mm (0.04 in.) 7056 is flat at about 92 % from about
  0.35 um to 2.0 um and rolls off at 2.1 um. It then swings between 27 and 54 % up to 2.8 um, and is about 11 % or
  less beyond, about 1 % near 4.7 um. The text says "375~1900nm >90%".
- Corning 7056 PI sheet: n_d 1.4864, so two surfaces reflect 2r/(1+r) = 0.074 (r = 0.0383); light absorption at
  most 1.5 %/cm (visible), 0.5 % over the 3.632 mm disc.
- The band 0.35-2.1 um is the best estimate. 0.35-2.8 um, with the 2.1-2.8 um part counted as fully clear, is a
  generous upper bound on what passes, because a 3.6 mm disc transmits less there than the 1 mm curve shows.
- Inside the band: RHO_G 0.075, A_G 0.03 (NIR iron and OH absorption allowed for), TAU_G 0.895.

Assumptions that make the correction small, so the stress stays on the high side:
- The other surfaces use their total emissivity in the band. Metals emit more at short wavelengths (stainless and
  Mo about 0.35-0.5 near 1 um, against 0.12-0.25 total), so their band emission is understated.
- The alumina (0.45) and quartz parts are taken as gray.

Run (system python3, after the steady case):
    python3 simulation/thermal-fea/cell/glass_sw.py --case h2ar60_950_bare --lam2 2.1
    python3 simulation/thermal-fea/cell/glass_sw.py --case h2ar60_950_bare --lam2 2.8
    python3 simulation/thermal-fea/cell/run.py --level coarse --cases glass_sw
    python3 simulation/thermal-fea/cell/glass_sw.py --case h2ar60_950_bare --lam2 2.1 --check-from h2ar60_950_bare_gsw21
    # sapphire window (cases "sapphire"): clear 0.17-5.0 um (Crystran: 0.17-5.5 um), n 1.75 so the two faces
    # reflect 0.14, absorptance 0.02 (agent-proposed)
    python3 simulation/thermal-fea/cell/glass_sw.py --case h2ar60_950_bare_sapphire --lam1 0.17 --lam2 5.0 --rho 0.14 --absorbed 0.02
"""
from __future__ import annotations

import argparse
import json
import math
import struct
import sys
import time
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import geometry as G  # noqa: E402
import run as R  # noqa: E402

C2 = 14387.77           # um K, second radiation constant
LAM1 = 0.35             # um, short edge of the clear band (the sources emit almost nothing below it)
RHO_G, A_G = 0.075, 0.03
TAU_G = 1.0 - RHO_G - A_G


def planck_fraction(lam_T):
    """F(0 -> lambda T), the blackbody fraction below lambda T (um K); series of Chang and Rhee (1984)."""
    z = C2 / np.asarray(lam_T, dtype=float)
    s = np.zeros_like(z)
    for n in range(1, 60):
        s += np.exp(-n * z) / n * (z ** 3 + 3 * z ** 2 / n + 6 * z / n ** 2 + 6 / n ** 3)
    return 15 / math.pi ** 4 * s


def check_planck():
    """Tabulated values (Siegel and Howell; Incropera Table 12.2): 0.066728 at 2000, 0.250108 at 2898, 0.633747 at
    5000 um K."""
    for lt, ref in ((2000.0, 0.066728), (2898.0, 0.250108), (5000.0, 0.633747)):
        got = float(planck_fraction(lt))
        assert abs(got - ref) < 2e-4, (lt, got, ref)
    return "F(2000, 2898, 5000 um K) match tables to 2e-4"


def read_vwf(path: Path, N: int) -> np.ndarray:
    """Full view-factor matrix from a .vwf written by fea/viewfactors.py write_vwf (CalculiX's layout)."""
    with open(path, "rb") as fh:
        (n,) = struct.unpack("<i", fh.read(4)); fh.seek(n + 4, 1)                   # version
        (n,) = struct.unpack("<i", fh.read(4)); diag = np.frombuffer(fh.read(n), "<f8"); fh.seek(4, 1)
        assert diag.size == N, (diag.size, N)
        (n,) = struct.unpack("<i", fh.read(4))
        assert n == 8 * N * (N - 1)
        au = np.fromfile(fh, dtype="<f8", count=N * (N - 1))
    F = np.zeros((N, N))
    F[np.arange(N), np.arange(N)] = diag
    off = 0
    for c in range(N - 1):
        k = N - 1 - c
        F[c + 1:, c] = au[off:off + k]; off += k
    for c in range(N - 1):
        k = N - 1 - c
        F[c, c + 1:] = au[off:off + k]; off += k
    return F


def mesh_nodes(path: Path):
    ids, xyz = [], []
    with open(path) as fh:
        on = False
        for line in fh:
            if line.startswith("*"):
                if on:
                    break
                on = line.upper().startswith("*NODE")
                continue
            if on:
                p = line.split(",")
                ids.append(int(p[0])); xyz.append([float(v) for v in p[1:4]])
    return np.array(ids), np.array(xyz) * 1e3          # mm


def face_temperatures(level: str, mesh_hash: str, case: str, verts, tri):
    """Mean temperature of each cavity face: the mean of its three mid-side nodes (exact for a quadratic field on a
    straight 6-node face). The mid-side nodes are found at the edge midpoints."""
    d = R.OUT / level
    ids, xyz = mesh_nodes(d / f"mesh_{level}_{mesh_hash}.inp")
    z = np.load(d / f"{case}_T.npz")
    Tmap = dict(zip(z["ids"].tolist(), z["T"].tolist()))
    tree = cKDTree(xyz)
    mids = np.stack([(verts[tri[:, a]] + verts[tri[:, b]]) / 2 for a, b in ((0, 1), (1, 2), (2, 0))], axis=1)
    dist, idx = tree.query(mids.reshape(-1, 3))
    assert dist.max() < 1e-6, f"mid-side node not found ({dist.max():.2e} mm)"
    Tm = np.array([Tmap[int(ids[i])] for i in idx]).reshape(-1, 3).mean(axis=1)
    return Tm


def face_emissivity(part, cm, case: dict):
    eps = dict(R.EPS_SOOT if case.get("soot") else R.EPS_CLEAN, **case.get("eps_override", {}))
    pm = dict(R.PART_MAT, **case.get("part_mat", {}))
    e = np.array([eps[pm[p]] for p in part])
    if case.get("plate_mo", True):
        on_shield = (part == "PLATE") & (np.hypot(cm[:, 0], cm[:, 1]) < G.SHIELD_R) & (cm[:, 2] > -40.0)
        e[on_shield] = eps["moly_foil"]
    return e


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", default="h2ar60_950_bare")
    ap.add_argument("--level", default="coarse")
    ap.add_argument("--lam2", type=float, default=2.1, help="long edge of the clear band (um)")
    ap.add_argument("--rays", type=int, default=2000)
    ap.add_argument("--lam1", type=float, default=LAM1, help="short edge of the clear band (um)")
    ap.add_argument("--rho", type=float, default=RHO_G, help="window reflectance in the band (both faces)")
    ap.add_argument("--absorbed", type=float, default=A_G, help="window absorptance in the band")
    ap.add_argument("--check-from", default=None, help="recompute the band irradiation from this case's field and "
                    "compare (second-pass size); writes no flux file")
    a = ap.parse_args()
    lam1, rho_g, a_g = a.lam1, a.rho, a.absorbed
    tau_g = 1.0 - rho_g - a_g
    t0 = time.time()
    d = R.OUT / a.level
    meta = json.loads((d / f"{a.case}.json").read_text())
    case, mesh_hash = meta["inputs"], meta["mesh_hash"]
    fz = np.load(d / f"faces_{mesh_hash}.npz")
    verts, tri, area_mm2, eid, lab, part = fz["verts"], fz["faces"], fz["area"], fz["eid"], fz["face"], fz["part"]
    N = len(eid)
    area = area_mm2 * 1e-6
    cm = verts[tri].mean(axis=1)
    field = a.check_from or a.case
    T = face_temperatures(a.level, mesh_hash, field, verts, tri)
    eps = face_emissivity(part, cm, case)
    glass = part == "VP_GLASS"
    F = read_vwf(d / f"vf_{mesh_hash}_mc{case.get('rays', a.rays)}.vwf", N)
    rows = F.sum(axis=1)
    recip = np.abs(area[:, None] * F - (area[:, None] * F).T).max() / (area[:, None] * F).max()

    band = planck_fraction(a.lam2 * T) - planck_fraction(lam1 * T)
    E = np.where(glass, 0.0, eps * R.SIG * T ** 4 * band)
    rho = np.where(glass, rho_g, 1.0 - eps)
    J = E.copy()
    for it in range(2000):
        Jn = E + rho * (F @ J)
        if np.abs(Jn - J).max() < 1e-9 * max(1.0, np.abs(Jn).max()):
            J = Jn
            break
        J = Jn
    Gb = F @ J
    eps_glass = eps[glass][0]
    q = -(eps_glass - a_g) * Gb[glass]
    # band energy check: emitted = absorbed by opaque faces + absorbed and passed by the glass
    emitted = float((E * area).sum())
    absorbed_opaque = float((eps * Gb * area)[~glass].sum())
    leaving_glass = float(((1 - rho_g) * Gb * area)[glass].sum())
    total_glass = dict(
        irradiation_W=round(float((Gb * area)[glass].sum()), 3),
        transmitted_W=round(float((tau_g * Gb * area)[glass].sum()), 3),
        removed_from_glass_W=round(float((-q * area[glass]).sum()), 3),
        gray_model_glass_absorbed_band_W=round(float((eps_glass * Gb * area)[glass].sum()), 3))
    # where the band irradiation of the glass comes from (direct share of each part's emission)
    src = {}
    Fg = F[glass]
    for p in np.unique(part):
        m = part == p
        src[str(p)] = round(float((area[glass][:, None] * Fg[:, m] * J[m][None, :]).sum()), 3)
    src = dict(sorted(((k, v) for k, v in src.items() if v > 1e-3), key=lambda kv: -kv[1]))
    rg = np.hypot(cm[glass][:, 0], cm[glass][:, 2])
    r_out = dict(
        question="radiation in the clear band of the Kodial glass that the gray model puts into the glass",
        case=a.case, field=field, level=a.level, mesh_hash=mesh_hash, band_um=[lam1, a.lam2],
        glass_band=dict(rho=rho_g, absorbed=a_g, tau=round(tau_g, 3), eps_gray_model=eps_glass),
        checks=dict(planck=check_planck(), view_factor_rows_min_max=[round(float(rows.min()), 6), round(float(rows.max()), 6)],
                    reciprocity_rel_max=float(f"{recip:.2e}"), radiosity_iterations=it + 1,
                    band_energy_balance_rel=float(f"{(emitted - absorbed_opaque - leaving_glass) / emitted:.2e}")),
        band_emitted_W=round(emitted, 3), glass=total_glass, glass_band_irradiation_by_source_W=src,
        glass_flux_W_m2=dict(center=round(float(-q[np.argmin(rg)]), 1), rim_mean=round(float(-q[rg > rg.max() - 5].mean()), 1),
                             mean=round(float((-q * area[glass]).sum() / area[glass].sum()), 1)),
        source_band_fraction=dict(
            **{p: round(float(np.average(band[part == p], weights=area[part == p])), 4)
               for p in ("ELEMENT", "BUTTON", "CARRIER", "SI", "FOREST", "SHIELD_UP") if (part == p).any()}),
        seconds=round(time.time() - t0, 1))
    tag = f"l{int(round(a.lam2 * 10))}"
    if a.check_from:
        ref = json.loads((d / f"glass_sw_{a.case}_{tag}.json").read_text())
        r_out["second_pass_change_pct"] = round(100 * (total_glass["irradiation_W"] / ref["glass"]["irradiation_W"] - 1), 2)
        out = d / f"glass_sw_{a.check_from}_{tag}_check.json"
    else:
        r_out["faces"] = [[int(e), int(f), round(float(v), 3)] for e, f, v in zip(eid[glass], lab[glass], q)]
        out = d / f"glass_sw_{a.case}_{tag}.json"
    out.write_text(json.dumps(r_out, indent=1) + "\n")
    show = {k: v for k, v in r_out.items() if k != "faces"}
    print(json.dumps(show, indent=1))


if __name__ == "__main__":
    main()
