"""Two-band check of the heat-shield disc: the light a real fused-silica disc passes to the Kodial glass.

Question: the cell model treats every cavity face as gray, so the disc in the viewport arm (case
h2ar60_950_bare_hshield, run with --heat-shield) absorbs 75 % of everything that reaches it and the Kodial glass
behind it sees none of the hot parts. Clear fused quartz transmits from the UV to about 3.5-4 um (Momentive, in
literature/properties.yaml), and Kodial absorbs above about 2.1 um (glass_sw.py). So a real disc passes 2.1-3.5 um
light that the glass then absorbs, and the disc itself runs cooler. With that light passing, is the glass still
inside its 4-6 MPa allowable (README section 6)?

Method (the band radiosity of glass_sw.py, J = E + rho (F J), on converged steady fields and their closed view
factors), for band A (0.35-2.1 um, both clear) and band B (2.1-lam_d um, disc clear, glass opaque):
- Disc mesh, field h2ar60_950_bare_hshield: the hot faces emit eps sigma T^4 times the band fraction; the disc and
  the glass emit nothing in either band (both under 450 K). The disc reflects RHO_D and absorbs A_D, and the rest
  leaves this solve (it is followed below). The glass reflects RHO_G and absorbs A_G in band A, as in glass_sw.py,
  and is gray (eps 0.90) in band B. This gives the band irradiation of the disc (G_disc) and of the glass through the
  gap around the disc (G_gap).
- No-disc mesh at the same level, field h2ar60_950_bare: the same bands and glass give G_open, what reaches the glass
  with nothing in the arm.
- What passes through the disc and reaches the glass: TAU_D (G_open - G_gap), with G_open mapped face to face by
  nearest centroid (the glass is meshed alike in both; the disc's refinement box stops 22 mm short of it).
- Fluxes, W/m2 into the body (run.py applies them as *DFLUX through the case key glass_sw):
  - disc: -(eps_disc - A_D) G_disc over both bands (the gray model's excess absorption comes out);
  - glass: TAU_D (eps_glass dG_B + A_G dG_A) - (eps_glass - A_G) G_gap_A, that is the light through the disc that
    the glass absorbs, less glass_sw.py's band-A correction for the light through the gap.

Disc optics (agent-proposed from literature/properties.yaml, fused_quartz): n about 1.45, so the two faces reflect
2r/(1+r) = 0.065; A_D 0.03 (electrically fused, low OH: little absorption at 2.73 um); clear to lam_d = 3.5 um (best
estimate) or 4.0 um (Momentive's "about 4 um", the high side for the glass).

What this leaves out, and which way it leans:
- The gray model still lets the disc reflect 25 % in its clear band (a real one reflects 6.5 %). The extra goes back
  into the cell, a fraction of a watt of 123 W; the glass's share is set by TAU_D above, not by it.
- Light through the disc is followed with the open arm's view factors, so a ray that would reach the glass after
  passing the disc is counted with the disc's transmittance once. Disc-glass inter-reflection (0.065 x 0.10) is left
  out.
- The other surfaces use their total emissivity in the band, as in glass_sw.py: metals emit more at short
  wavelengths, so the light reaching the glass is on the low side there (the same lean as glass_sw.py).

Run (system python3, after both steady cases on the medium mesh):
    python3 simulation/thermal-fea/cell/shield_band.py --lam-d 3.5
    python3 simulation/thermal-fea/cell/shield_band.py --lam-d 4.0
    python3 simulation/thermal-fea/cell/run.py --level medium --cases heatshield_sw --heat-shield --threads 4
"""
from __future__ import annotations

import argparse
import gc
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import glass_sw as GS  # noqa: E402
import run as R  # noqa: E402

RHO_D, A_D = 0.065, 0.03
LAM_A = (0.35, 2.1)


def band_solve(F, E, rho):
    J = E.copy()
    for it in range(5000):
        Jn = E + rho * (F @ J)
        if np.abs(Jn - J).max() < 1e-10 * max(1.0, np.abs(Jn).max()):
            return F @ Jn, it + 1
        J = Jn
    raise RuntimeError("band radiosity did not converge")


def load(level: str, case: str, rays: int):
    d = R.OUT / level
    meta = json.loads((d / f"{case}.json").read_text())
    inputs, h = meta["inputs"], meta["mesh_hash"]
    fz = np.load(d / f"faces_{h}.npz")
    verts, tri, part = fz["verts"], fz["faces"], fz["part"]
    cm = verts[tri].mean(axis=1)
    T = GS.face_temperatures(level, h, case, verts, tri)
    eps = GS.face_emissivity(part, cm, inputs)
    N = len(fz["eid"])
    F = GS.read_vwf(d / f"vf_{h}_mc{inputs.get('rays', rays)}.vwf", N)
    return dict(h=h, eid=fz["eid"], lab=fz["face"], part=part, area=fz["area"] * 1e-6, cm=cm, T=T, eps=eps, F=F)


def solve_bands(m, lam_d, with_disc: bool):
    glass, disc = m["part"] == "VP_GLASS", m["part"] == "HEAT_SHIELD"
    eps_g = float(m["eps"][glass][0])
    out = {}
    for name, (l1, l2) in (("A", LAM_A), ("B", (LAM_A[1], lam_d))):
        band = GS.planck_fraction(l2 * m["T"]) - GS.planck_fraction(l1 * m["T"])
        E = np.where(glass | disc, 0.0, m["eps"] * R.SIG * m["T"] ** 4 * band)
        rho = 1.0 - m["eps"]
        rho[glass] = GS.RHO_G if name == "A" else 1.0 - eps_g
        if with_disc:
            rho[disc] = RHO_D
        G, it = band_solve(m["F"], E, rho)
        out[name] = dict(G=G, it=it, emitted_W=float((E * m["area"]).sum()))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--level", default="medium")
    ap.add_argument("--case", default="h2ar60_950_bare_hshield")
    ap.add_argument("--open-case", default="h2ar60_950_bare")
    ap.add_argument("--lam-d", type=float, default=3.5, help="long edge of the disc's clear band (um)")
    ap.add_argument("--rays", type=int, default=2000)
    a = ap.parse_args()
    t0 = time.time()

    o = load(a.level, a.open_case, a.rays)
    bo = solve_bands(o, a.lam_d, with_disc=False)
    go = o["part"] == "VP_GLASS"
    open_cm, open_area, open_hash = o["cm"][go], o["area"][go], o["h"]
    G_open = {k: v["G"][go] for k, v in bo.items()}
    open_tot = {k: float((G_open[k] * open_area).sum()) for k in G_open}
    rows_open = o["F"].sum(axis=1)
    del o["F"]; gc.collect()

    m = load(a.level, a.case, a.rays)
    bd = solve_bands(m, a.lam_d, with_disc=True)
    rows = m["F"].sum(axis=1)
    del m["F"]; gc.collect()
    glass, disc = m["part"] == "VP_GLASS", m["part"] == "HEAT_SHIELD"
    eps_g, eps_d = float(m["eps"][glass][0]), float(m["eps"][disc][0])
    tau_d = 1.0 - RHO_D - A_D
    ag, ad = m["area"][glass], m["area"][disc]

    dist, idx = cKDTree(open_cm).query(m["cm"][glass])
    G_gap = {k: v["G"][glass] for k, v in bd.items()}
    dG = {k: G_open[k][idx] - G_gap[k] for k in G_gap}
    q_glass = tau_d * (eps_g * dG["B"] + GS.A_G * dG["A"]) - (eps_g - GS.A_G) * G_gap["A"]
    G_disc = bd["A"]["G"][disc] + bd["B"]["G"][disc]
    q_disc = -(eps_d - A_D) * G_disc

    W = lambda g, ar: round(float((g * ar).sum()), 3)  # noqa: E731
    res = dict(
        question="light a real fused-silica heat-shield disc passes to the Kodial glass, and what the disc stops absorbing",
        case=a.case, open_case=a.open_case, level=a.level, mesh_hash=m["h"], open_mesh_hash=open_hash,
        bands_um=dict(A=list(LAM_A), B=[LAM_A[1], a.lam_d]),
        disc_optics=dict(rho=RHO_D, absorbed=A_D, tau=round(tau_d, 3), eps_gray_model=eps_d, basis="agent-proposed; "
                         "literature/properties.yaml fused_quartz (n about 1.45; Momentive: clear to about 4 um)"),
        glass_optics=dict(band_A=dict(rho=GS.RHO_G, absorbed=GS.A_G), band_B=dict(eps=eps_g)),
        checks=dict(planck=GS.check_planck(),
                    view_factor_rows_min_max=[round(float(rows.min()), 6), round(float(rows.max()), 6)],
                    open_view_factor_rows_min_max=[round(float(rows_open.min()), 6), round(float(rows_open.max()), 6)],
                    radiosity_iterations=dict(disc_A=bd["A"]["it"], disc_B=bd["B"]["it"], open_A=bo["A"]["it"],
                                              open_B=bo["B"]["it"]),
                    glass_map_max_distance_mm=round(float(dist.max()), 3),
                    open_glass_irradiation_mapped_over_native=dict(
                        A=round(W(G_open["A"][idx], ag) / open_tot["A"], 4), B=round(W(G_open["B"][idx], ag) / open_tot["B"], 4)),
                    negative_dG_faces=int((dG["B"] < 0).sum())),
        band_emitted_W=dict(disc_case=dict(A=round(bd["A"]["emitted_W"], 2), B=round(bd["B"]["emitted_W"], 2)),
                            open_case=dict(A=round(bo["A"]["emitted_W"], 2), B=round(bo["B"]["emitted_W"], 2))),
        glass_irradiation_W=dict(open_arm=dict(A=round(open_tot["A"], 3), B=round(open_tot["B"], 3)),
                                 through_gap=dict(A=W(G_gap["A"], ag), B=W(G_gap["B"], ag)),
                                 through_disc=dict(A=W(tau_d * dG["A"], ag), B=W(tau_d * dG["B"], ag))),
        disc_irradiation_W=dict(A=W(bd["A"]["G"][disc], ad), B=W(bd["B"]["G"][disc], ad)),
        added_to_glass_W=W(q_glass, ag), removed_from_disc_W=W(-q_disc, ad),
        glass_flux_W_m2=dict(mean=round(float((q_glass * ag).sum() / ag.sum()), 1),
                             center=round(float(q_glass[np.argmin(np.hypot(m["cm"][glass][:, 0], m["cm"][glass][:, 2]))]), 1)),
        seconds=round(time.time() - t0, 1))
    faces = [[int(e), int(f), round(float(v), 3)] for e, f, v in zip(m["eid"][glass], m["lab"][glass], q_glass)]
    faces += [[int(e), int(f), round(float(v), 3)] for e, f, v in zip(m["eid"][disc], m["lab"][disc], q_disc)]
    res["faces"] = faces
    out = R.OUT / a.level / f"shield_band_{a.case}_l{int(round(a.lam_d * 10))}.json"
    out.write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: v for k, v in res.items() if k != "faces"}, indent=1))


if __name__ == "__main__":
    main()
