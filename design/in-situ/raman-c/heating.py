"""Laser heating of a CNT forest by an in-situ Raman spot (issue 84, in-situ Raman for option C).

Question: how much laser power can the forest take before the Raman spot runs hotter than the forest around it?
That power sets the Raman signal, because the forest's own glow at 725 to 775 C does not depend on the laser.

Model (agent-proposed, hand-built; nothing measured):
- The forest is a homogeneous, anisotropic conductor: k_ax along the nanotubes (vertical), k_tr across them.
- The laser is absorbed at the illuminated face (the forest is black; the absorption depth of a few micrometers is
  much smaller than the spot), as a Gaussian of 1/e intensity radius a.
- The illuminated face is insulated except for linearized radiation (handled as a correction, see below).
- The silicon coupon under the forest is an isothermal plane: silicon conducts heat about 100 times better than the
  forest, and the coupon is a 15 x 15 x 0.5 mm plate that loses heat by radiation to the furnace (its own rise from a
  few mW is below 0.3 K; see coupon_rise()).
- Green's function of a point source P on the surface of an anisotropic half-space (conductivities k1, k2 in the
  surface, kn into it):  T(r) = P / (2 pi sqrt(k1 k2 kn)) / sqrt(x1^2/k1 + x2^2/k2 + xn^2/kn).
  The isothermal silicon plane is met by images (one for the side view, an alternating series for the top view).
- Reported: the Raman-weighted mean rise (what the spectrum reports: the spot's own intensity profile weights the
  temperature it sees) and the peak rise.

Side view: the spot sits on the forest's side face, its center h above the coupon top; the face's in-plane directions
are across the tubes (k_tr) and along them (k_ax, toward the coupon); into the forest is across the tubes (k_tr).
Top view: the spot sits on the forest's top; in-plane both across the tubes (k_tr); into the forest along the tubes
(k_ax); the coupon is a depth H below.

Run:  python design/in-situ/raman-c/heating.py   (writes out/heating.json)
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
PAR = yaml.safe_load((HERE / "params.yaml").read_text())
SIGMA = 5.670374419e-8


def _quad_gauss(fun, s: float, n: int = 400) -> float:
    """E[fun(u, v)] for (u, v) independent normal with standard deviation s, by a tensor grid out to 6 s."""
    x = np.linspace(-6 * s, 6 * s, n)
    w = np.exp(-x ** 2 / (2 * s * s))
    w /= w.sum()
    U, V = np.meshgrid(x, x, indexing="ij")
    return float(np.sum(w[:, None] * w[None, :] * fun(U, V)))


def _self_term(k1: float, k2: float, kn: float, s: float) -> float:
    """E[1/sqrt(u^2/k1 + v^2/k2)] for (u, v) ~ N(0, s^2) each, in closed radial form, times the Green's prefactor's
    1/(2 pi sqrt(k1 k2 kn)). Polar coordinates remove the 1/r singularity: E = sqrt(pi/2)/(2 pi s) * I(phi)."""
    phi = np.linspace(0.0, 2 * math.pi, 4001)
    f = 1.0 / np.sqrt(np.cos(phi) ** 2 / k1 + np.sin(phi) ** 2 / k2)
    I = np.trapezoid(f, phi)
    return math.sqrt(math.pi / 2) / (2 * math.pi * s) * I / (2 * math.pi * math.sqrt(k1 * k2 * kn))


def _image_term(k1: float, k2: float, kn: float, s: float, off2: float = 0.0, offn: float = 0.0) -> float:
    """E[G] for a source displaced by off2 along in-plane axis 2 and offn along the normal (no singularity)."""
    def g(u, v):
        return 1.0 / np.sqrt(u * u / k1 + (v + off2) ** 2 / k2 + offn * offn / kn)
    return _quad_gauss(g, s) / (2 * math.pi * math.sqrt(k1 * k2 * kn))


def rise_per_watt(view: str, a: float, k_ax: float, k_tr: float, h: float = 0.3e-3, H: float = 1.0e-3,
                  emissivity: float = 0.97, T_K: float = 1023.0) -> dict:
    """Temperature rise per absorbed watt (K/W) of a Gaussian spot of 1/e intensity radius a (m).

    Mean = Raman-weighted mean over the spot: source and observation both Gaussian, so their difference has standard
    deviation a (each coordinate, for exp(-r^2/a^2) profiles). Peak = at the spot's center: standard deviation a/sqrt 2.
    """
    if view == "side":
        k1, k2, kn = k_tr, k_ax, k_tr            # in-plane: across the tubes, along the tubes; normal: across
        def total(s):
            return _self_term(k1, k2, kn, s) - _image_term(k1, k2, kn, s, off2=2 * h)
    elif view == "top":
        k1, k2, kn = k_tr, k_tr, k_ax
        def total(s):
            t = _self_term(k1, k2, kn, s)
            for m in range(1, 400):              # alternating images at depths 2 m H (isothermal plane at depth H)
                t += 2 * (-1) ** m * _image_term_axial(k1, kn, s, 2 * m * H)
            return t
    else:
        raise ValueError(view)
    # exp(-r^2/a^2) has standard deviation a/sqrt(2) per coordinate; the source-minus-observer difference has a
    mean = total(a)
    peak = total(a / math.sqrt(2))
    # Linearized radiation from the face: a parallel conductance over the region within one conduction length of the
    # spot. It is a correction (about 10 %), applied as a series factor on the conduction resistance.
    k_face = math.sqrt(k1 * k2) if view == "top" else math.sqrt(k_tr * k_ax)
    h_rad = 4 * emissivity * SIGMA * T_K ** 3
    corr = 1.0 / (1.0 + a * h_rad / math.sqrt(k_face * (kn)))
    return dict(mean_K_per_W=mean * corr, peak_K_per_W=peak * corr, rad_factor=corr)


def _image_term_axial(k_t: float, k_n: float, s: float, depth: float) -> float:
    """E[G] at the surface for an image a depth `depth` along the normal (top view), radially symmetric in-plane."""
    r = np.linspace(0, 8 * s, 2000)
    w = r * np.exp(-r * r / (2 * s * s)) / (s * s)          # Rayleigh density of the in-plane distance
    g = 1.0 / np.sqrt(r * r / k_t + depth * depth / k_n)
    return float(np.trapezoid(w * g, r)) / (2 * math.pi * math.sqrt(k_t * k_t * k_n))


def coupon_rise(P_abs: float, T_K: float = 1023.0) -> dict:
    """The silicon coupon's own rise: mean (radiation from both faces to the furnace) plus spreading from the edge."""
    side, t = 15e-3, 0.5e-3
    k_si = 31.0                                            # W/m/K near 750 C (Glassbrenner and Slack 1964: about 30)
    g_rad = 2 * side * side * 4 * 0.7 * SIGMA * T_K ** 3     # emissivity 0.7 for oxidized Si at 1000 K (estimate)
    mean = P_abs / g_rad
    spread = P_abs / (math.pi * k_si * t) * math.log((side / 2) / 0.3e-3)   # heat entering along a 0.3 mm strip
    return dict(mean_K=mean, spreading_K=spread)


def main() -> int:
    hp = PAR["heating"]
    out = dict(model=__doc__.split("\n\n")[0], cases=[])
    for view in ("side", "top"):
        for kname, (k_ax, k_tr) in hp["conductivity_cases"].items():
            for a_um in hp["spot_radius_um"]:
                a = a_um * 1e-6
                r = rise_per_watt(view, a, k_ax, k_tr, h=hp["side_height_mm"] * 1e-3, H=hp["top_forest_height_mm"] * 1e-3)
                row = dict(view=view, k_case=kname, k_ax=k_ax, k_tr=k_tr, a_um=a_um, **{k: round(v, 3) for k, v in r.items()})
                for lim in hp["limits_K"]:
                    row[f"P_max_mW_at_{lim}K"] = round(1e3 * lim / r["mean_K_per_W"] / hp["absorptance"], 2)
                out["cases"].append(row)
    out["coupon_rise_per_10mW"] = {k: round(v, 3) for k, v in coupon_rise(10e-3).items()}
    # check against the isotropic closed form P/(2 sqrt(pi) k a) for the peak and P/(2 sqrt(2 pi) k a) for the mean
    k, a = 1.0, 100e-6
    r = rise_per_watt("side", a, k, k, h=1.0)   # image far away
    out["isotropic_check"] = dict(peak_model=round(r["peak_K_per_W"] / r["rad_factor"], 2),
                                  peak_closed=round(1 / (2 * math.sqrt(math.pi) * k * a), 2),
                                  mean_model=round(r["mean_K_per_W"] / r["rad_factor"], 2),
                                  mean_closed=round(1 / (2 * math.sqrt(2 * math.pi) * k * a), 2))
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "heating.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out["isotropic_check"]))
    for c in out["cases"]:
        print(c)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
