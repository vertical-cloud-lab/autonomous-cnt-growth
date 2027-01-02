#!/usr/bin/env python3
"""How accurately can the in-chamber ellipsometer read iron after calibration against RBS? (SIMULATED, draft)

Targets for absolute accuracy (Rob, 2027-01-01): "Maybe 10% of the thickness below 1 nm and within 0.1 nm above", relaxed
the same day to 0.2 nm above 4 nm, because reliability matters more than absolute accuracy. So the second part asks how much
the reading scatters from run to run, where an error shared by every run cancels.

Calibration films are read on the FS-8 (70 degrees, bare alumina first, then iron) and sent for RBS. A new film is then
read with what the calibration taught. One linear Gaussian fit holds every unknown: each film's iron, alumina and tilt,
the iron's n and k at every wavelength, and an error common to all RBS results. n and k start unknown to +-100 % and may
drift with thickness (5 % or 10 %, correlated over a factor of e in thickness). Thickness means RBS iron atoms per area at
bulk density, so it is defined for islands too. Optics and noise: metrology/analysis/thin_film_optics.py.
Not included: bulk starting constants being far wrong, window strain, lamp drift between calibrations.

    python design/substrate/sputter-module/iron_calibration.py      # writes out/iron_calibration.{json,md}
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "metrology/analysis"))
import thin_film_optics as t  # noqa: E402

W = np.array([370.0, 450, 525, 595, 660, 735, 850, 950])   # Film Sense FS-8
M, AOI, AL, TILT = len(W), 70.0, 50.0, 0.02                # wavelengths, degrees, nm of alumina, degrees of tilt per film
FE0 = t.NK["Fe"](W)
SW = np.r_[np.full(M, 1 / t.SIGMA_PSI_DEG), np.full(M, 1 / t.SIGMA_DELTA_DEG)]
FILMS = [0.3, 0.5, 1.0, 2.0, 4.0, 8.0, 10.0]
TEST = [0.3, 0.5, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0]
# name: films, RBS common error, RBS error per film, drift of n and k with thickness (all fractions, 1 sigma)
CASES = {"RBS 1 % common and 1 % per film": (FILMS, 0.01, 0.01, 0.05),
         "the same, each film made twice": (FILMS * 2, 0.01, 0.01, 0.05),
         "the same, n and k drift 10 %": (FILMS, 0.01, 0.01, 0.10),
         "RBS 1.5 % common and 1 % per film": (FILMS, 0.015, 0.01, 0.05),
         "RBS 2 % common and 1 % per film": (FILMS, 0.02, 0.01, 0.05),
         "RBS 3 % common and 2 % per film": (FILMS, 0.03, 0.02, 0.05),
         "two labs averaged, 0.7 % and 0.7 %": (FILMS, 0.007, 0.007, 0.05)}


def meas(d, nk, al, aoi):
    t.NK["FeFit"] = lambda _: nk
    return np.concatenate(t.psi_delta(([("FeFit", d)] if d > 0 else []) + [("Al2O3", al), ("SiO2", t.NATIVE_SIO2_NM)], "Si", W, aoi))


def jac(f, x0):
    cols = []
    for i in range(len(x0)):
        h = np.zeros(len(x0))
        h[i] = 1e-4
        cols.append(((f(x0 + h) - f(x0 - h) + 180) % 360 - 180) / 2e-4)
    return np.array(cols).T * SW[:, None]


def limit(d):
    """Rob's target (nm)."""
    return 0.1 * d if d < 1 else 0.1 if d <= 4 else 0.2


def sigma(films, d, common, each, drift):
    """1-sigma error (nm) of a new film of thickness d, read with the calibrated ellipsometer."""
    films = [*films, d]
    n = len(films)
    nk0, P = 3 * n, 3 * n + 2 * M * n + 1           # iron, alumina and tilt per film; n and k per film; RBS common error
    A = np.zeros((P, P))
    bare = jac(lambda x: meas(0, FE0, x[0], x[1]), np.array([AL, AOI]))
    for i, f in enumerate(films):
        J = jac(lambda x: meas(x[0], FE0 + x[3:3 + M] + 1j * x[3 + M:], x[1], x[2]), np.r_[f, AL, AOI, np.zeros(2 * M)])
        k = np.r_[3 * i:3 * i + 3, nk0 + 2 * M * i + np.arange(2 * M)]
        A[np.ix_(k, k)] += J.T @ J
        A[np.ix_(k[1:3], k[1:3])] += bare.T @ bare
        A[k[2], k[2]] += 1 / TILT ** 2
        if i < n - 1:
            v = np.zeros(P)
            v[3 * i], v[-1] = 1, f
            A += np.outer(v, v) / np.hypot(each * f, 0.005) ** 2
    A[-1, -1] += 1 / common ** 2
    x = np.log(films)
    K = np.linalg.inv(1.0 + drift ** 2 * np.exp(-0.5 * (x[:, None] - x[None]) ** 2) + 1e-9 * np.eye(n))
    for j, s in enumerate(np.r_[FE0.real, FE0.imag]):
        k = nk0 + 2 * M * np.arange(n) + j
        A[np.ix_(k, k)] += K / s ** 2
    q = 1 / np.sqrt(np.diag(A))
    i = 3 * (n - 1)
    return float(q[i] * np.sqrt(np.linalg.inv(A * q[:, None] * q)[i, i]))


def repeat(d):
    """Run-to-run scatter of the reading, 1 sigma (nm), with n and k held fixed: from noise, tilt and alumina; and the
    extra scatter if the films' own n and k differ by 1 % from run to run (n and k independent, all wavelengths together)."""
    J = jac(lambda x: meas(x[0], FE0, x[1], x[2]), np.r_[d, AL, AOI])
    b = jac(lambda x: meas(0, FE0, x[0], x[1]), np.array([AL, AOI]))
    A = J.T @ J
    A[1:, 1:] += b.T @ b
    A[2, 2] += 1 / TILT ** 2
    C = np.linalg.inv(A)
    g = []
    for s in (FE0.real, 1j * FE0.imag):
        r = (meas(d, FE0 + 1e-3 * s, AL, AOI) - meas(d, FE0 - 1e-3 * s, AL, AOI) + 180) % 360 - 180
        g.append((C @ (J.T @ (r / 2e-3 * SW)))[0] * 0.01)
    return float(np.sqrt(C[0, 0])), float(np.hypot(*g))


def repeat_target(d):
    """Working target, agent-proposed (nm, 1 sigma)."""
    return 0.01 if d < 1 else max(0.02, 0.01 * d)


if __name__ == "__main__":
    res = {name: [2 * sigma(c[0], d, *c[1:]) for d in TEST] for name, c in CASES.items()}
    (HERE / "out/iron_calibration.json").write_text(json.dumps(
        dict(films_nm=FILMS, test_nm=TEST, limit_nm=[limit(d) for d in TEST], two_sigma_nm=res,
             repeat=[dict(fe_nm=d, noise=repeat(d)[0], constants_1pct=repeat(d)[1], target=repeat_target(d)) for d in TEST]), indent=1) + "\n")
    L = ["# Iron accuracy after calibration against RBS (SIMULATED)", "",
         "Generated by `iron_calibration.py`; its header lists the assumptions.",
         f"Calibration films: {', '.join(f'{f:g}' for f in FILMS)} nm. Entries are two standard errors of a new film's reading, in nm.",
         "Bold entries miss Rob's target.", "",
         "| Case | " + " | ".join(f"{d:g} nm" for d in TEST) + " |", "|---" * (len(TEST) + 1) + "|",
         "| Target | " + " | ".join(f"{limit(d):.3g}" for d in TEST) + " |"]
    for name, r in res.items():
        L.append(f"| {name} | " + " | ".join(f"**{e:.3f}**" if round(e, 2) > limit(d) + 1e-9 and e > limit(d) else f"{e:.3f}" for d, e in zip(TEST, r)) + " |")
    L += ["", "## Run-to-run scatter of the reading (one standard error, nm)", "",
          "The targets are working numbers, not a proven need: what iron reproducibility the forests need is for the instrument to find out.", "",
          "| Iron | Working target | From noise, tilt and alumina | Added if the iron's n and k differ by 1 % from run to run | Largest n and k scatter that meets the target |",
          "|---|---|---|---|---|"]
    for d in TEST:
        a, b = repeat(d)
        L.append(f"| {d:g} nm | {repeat_target(d):.2f} | {a:.4f} | {b:.3f} | {np.sqrt(repeat_target(d) ** 2 - a ** 2) / b:.1f} % |")
    (HERE / "out/iron_calibration.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
