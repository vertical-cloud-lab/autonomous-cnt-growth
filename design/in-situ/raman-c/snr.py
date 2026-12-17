"""Signal-to-noise of in-situ Raman on a growing CNT forest in option C (issue 84). Agent-built; nothing measured.

Question: at 725 to 775 C, how long must the spectrometer integrate to give the forest's G/D to +-5 % and the G band's
position to +-0.25 cm-1 (about +-10 K as a thermometer), for each place the probe could look from, each laser
wavelength, and over the runs between window bakes?

Physics (each number's source is in params.yaml and README.md):
- Raman photons from an optically thick forest: (laser photons/s) x beta_band x (collection solid angle) x
  transmissions. beta_band is the band's photons per incident photon per steradian. For a thick absorber
  beta = S / (alpha_in + alpha_out): the Raman efficiency per length and the absorption both scale with the forest's
  density, so beta does not depend on the density (or on alignment, to first order). beta scales with the laser's
  frequency to the fourth power (no resonance term is assumed for multiwall tubes), and I(D)/I(G) with the laser
  wavelength to the fourth power (Cancado et al. 2006).
- The forest's own glow: Planck photon radiance at the forest temperature x emissivity x the collected area x the
  collection solid angle. Only the glow inside the spectrometer's band window counts.
- Laser power: the most the forest takes before the Raman spot runs a set number of kelvin above the forest around it
  (heating.py, heating_line.py), capped by what the laser delivers through the head and the window.
- Extra backgrounds: the window's carbon film (out of focus), the gas's own Raman (ethylene's 1342 and 1623 cm-1
  bands lie on the D and G bands), fused silica's Raman and fluorescence, the detector's dark current and read noise.
  Each is shot noise on a baseline that the blank spectrum removes; the film and gas also bias G/D unless the blank is
  subtracted (README, "Calibration").
- Precision of a fitted band (background-limited Fisher information for a Gaussian line): the area's
  SNR = A / sqrt(A + 2 b W), with W = 1.505 FWHM (the matched-filter width) and the factor 2 for estimating the
  baseline; the center's standard error = sqrt(2) s / SNR with s = FWHM / 2.355.

Run:  python design/in-situ/raman-c/snr.py   (writes out/snr.json)
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
PAR = yaml.safe_load((HERE / "params.yaml").read_text())
H, C, KB = 6.62607015e-34, 2.99792458e8, 1.380649e-23


def planck_photons_per_nm(lam_nm: float, T_K: float) -> float:
    """Spectral photon radiance, photons s-1 m-2 sr-1 nm-1."""
    lam = lam_nm * 1e-9
    x = H * C / (lam * KB * T_K)
    return 2 * C / lam ** 4 / math.expm1(x) * 1e-9


def stokes_nm(lam0_nm: float, shift_cm: float) -> float:
    return 1.0 / (1.0 / (lam0_nm * 1e-7) - shift_cm) * 1e7


def nm_per_cm1(lam_nm: float) -> float:
    return lam_nm ** 2 * 1e-7


def band_table(lam0: float, T_C: float) -> dict:
    """Band positions, widths and relative areas at the forest temperature for laser wavelength lam0 (nm)."""
    B = PAR["bands"]
    dT = T_C - 20.0
    out = {}
    for name, b in B.items():
        if name.startswith("_"):
            continue
        pos = b["pos_cm1_rt"] + b["dpos_dT"] * dT + b.get("dpos_dEL", 0.0) * (1239.84 / lam0 - 1239.84 / 532.0)
        fwhm = b["fwhm_rt"] + b["dfwhm_dT"] * dT
        rel = b["area_rel_g_532"] * (lam0 / 532.0) ** b.get("area_lambda_exp", 0.0)
        out[name] = dict(pos=pos, fwhm=fwhm, rel=rel)
    return out


def detector_qe(lam_nm: float) -> float:
    d = PAR["detector"]["qe_curve"]
    xs, ys = zip(*d)
    return float(np.interp(lam_nm, xs, ys))


def film_T(lam_nm: float, d_nm: float, alpha470_per_nm: float) -> float:
    """Transmission of the window's carbon film: absorption coefficient falling as 1/lambda (k constant)."""
    return math.exp(-alpha470_per_nm * (470.0 / lam_nm) * d_nm)


def evaluate(place: dict, lam0: float, T_C: float, beta_g532: float, P_forest_mW: float, film_nm: float = 0.0,
             alpha470: float | None = None, t_s: float = 1.0) -> dict:
    """Counts per second for each band and its background in one placement."""
    S = PAR["system"]
    alpha470 = alpha470 if alpha470 is not None else PAR["fouling"]["alpha470_per_nm"][1]
    T_K = T_C + 273.15
    bands = band_table(lam0, T_C)
    nphot = P_forest_mW * 1e-3 / (H * C / (lam0 * 1e-9))                     # laser photons/s at the forest
    omega = math.pi * place["na_x"] * place["na_z"]                             # collection solid angle (elliptic)
    A_las = place["laser_area_mm2"] * 1e-6                                       # effective laser area, m^2
    A_bg = A_las * place["bg_area_factor"]
    temp_fac = PAR["forest"]["raman_intensity_at_T"]                             # intensity at temperature vs room
    res = {}
    for name, b in bands.items():
        lam_s = stokes_nm(lam0, b["pos"])
        bose = 1.0 / (1.0 - math.exp(-1.4388 * b["pos"] / T_K))                  # (n+1), Stokes
        bose_rt = 1.0 / (1.0 - math.exp(-1.4388 * b["pos"] / 293.15))
        beta = beta_g532 * (532.0 / lam0) ** 4 * b["rel"] * temp_fac * bose / bose_rt
        tw_ex = S["window_T"] * film_T(lam0, film_nm, alpha470) * S["slot_cover_T"]
        tw_s = S["window_T"] * film_T(lam_s, film_nm, alpha470) * S["slot_cover_T"]
        eta = tw_s * S["head_T"] * S["fiber_slit_T"] * S["spectrometer_T"] * detector_qe(lam_s)
        sig = nphot * beta * omega * place["spot_in_field"] * tw_ex * eta         # electrons/s in the band
        # glow: per cm-1 at the band, electrons/s
        L = planck_photons_per_nm(lam_s, T_K) * PAR["forest"]["emissivity"]
        glow_per_cm1 = L * A_bg * omega * nm_per_cm1(lam_s) * eta
        # film glow: the film sits on the window's inner face at about 650 C, absorptance (1 - T_film)
        Tw = PAR["fouling"]["window_inner_C"] + 273.15
        film_abs = 1.0 - film_T(lam_s, film_nm, alpha470)
        glow_film = planck_photons_per_nm(lam_s, Tw) * film_abs * A_bg * omega * nm_per_cm1(lam_s) * eta
        res[name] = dict(lam_nm=round(lam_s, 2), pos=b["pos"], fwhm=b["fwhm"], rel=b["rel"], signal_e_s=sig,
                         glow_e_s_cm1=glow_per_cm1 + glow_film, film_glow_frac=glow_film / max(glow_per_cm1, 1e-300))
    # detector: dark current per binned column and read noise per frame, spread per cm-1 by the dispersion
    D = PAR["detector"]
    cm1_per_px = (D["range_cm1"][1] - D["range_cm1"][0]) / D["pixels"]
    dark_per_cm1 = D["dark_e_s_per_column"] / cm1_per_px
    read_var_per_cm1_per_frame = D["read_noise_e"] ** 2 / cm1_per_px
    # extra baselines (silica, gas, film Raman): as fractions of the G band's signal, spread over the window
    extra_frac = PAR["system"]["extra_baseline_frac_of_G"]
    for name, r in res.items():
        W = 1.505 * math.sqrt(r["fwhm"] ** 2 + PAR["detector"]["resolution_cm1"] ** 2)
        b_rate = r["glow_e_s_cm1"] + dark_per_cm1 + extra_frac * res["G"]["signal_e_s"] / 200.0
        r["W_cm1"] = W
        r["bg_e_s_in_W"] = b_rate * W
        r["read_var_per_frame_in_W"] = read_var_per_cm1_per_frame * W
    return dict(bands=res, omega_sr=omega, P_mW=P_forest_mW)


def snr(r: dict, t: float, frames: int) -> float:
    A = r["signal_e_s"] * t
    var = A + 2 * r["bg_e_s_in_W"] * t + 2 * r["read_var_per_frame_in_W"] * frames
    return A / math.sqrt(var)


def time_to(res: dict, target: str, frame_s: float) -> float:
    """Integration time (s) to reach: 'gd5' G/D within +-5 % (1 sigma); 'pos' G center within +-0.25 cm-1."""
    G, Dd = res["bands"]["G"], res["bands"]["D"]
    for t in np.geomspace(0.05, 36000, 900):
        n = max(1, int(math.ceil(t / frame_s)))
        sg, sd = snr(G, t, n), snr(Dd, t, n)
        if target == "gd5" and math.hypot(1 / sg, 1 / sd) <= 0.05:
            return float(t)
        if target == "pos":
            s = math.sqrt(G["fwhm"] ** 2 + PAR["detector"]["resolution_cm1"] ** 2) / 2.355
            if math.sqrt(2) * s / sg <= 0.25:
                return float(t)
    return float("inf")


def laser_power(place: dict, kcase: str, limit_K: float) -> float:
    """mW at the forest: the heating limit for the placement's spot, capped by the laser through the optics."""
    hl = json.loads((HERE / "out" / "heating_line.json").read_text())["cases"]
    if place["spot"] == "line":
        row = [c for c in hl if c["view"] == "side" and c["shape"] == "line" and c["k_case"] == kcase
               and c["L_mm"] == place["line_mm"] and c["w_um"] == place["line_w_um"]][0]
    elif place["heating_view"] == "top":
        row = [c for c in hl if c["view"] == "top" and c["shape"] == "round" and c["k_case"] == kcase
               and c["a_um"] == place["spot_a_um"]][0]
    else:   # side view, round spot: heating.py's quadrature (spot center 0.3 mm above the coupon)
        hr = json.loads((HERE / "out" / "heating.json").read_text())["cases"]
        row = [c for c in hr if c["view"] == "side" and c["k_case"] == kcase and c["a_um"] == place["spot_a_um"]][0]
    cap = PAR["laser"]["power_mW"] * PAR["system"]["head_T"] * PAR["system"]["window_T"] * PAR["system"]["slot_cover_T"]
    return min(row[f"P_max_mW_at_{int(limit_K)}K"], cap)


def main() -> int:
    out = dict(doc=__doc__.split("\n\n")[0], placements={}, wavelengths={}, fouling={}, notes=[])
    frame = PAR["detector"]["frame_s"]
    T_mid = PAR["forest"]["T_C"][1] - PAR["forest"]["coupon_offset_K"]
    betas = PAR["forest"]["beta_g532_per_sr"]
    for pname, pl in PAR["placements"].items():
        rows = []
        for kcase in ("low", "mid", "high"):
            P = laser_power(pl, kcase, PAR["heating"]["limit_used_K"])
            for bname, beta in zip(("low", "mid", "high"), betas):
                r = evaluate(pl, 532.0, T_mid, beta, P)
                G = r["bands"]["G"]
                rows.append(dict(k_case=kcase, beta_case=bname, P_mW=round(P, 1), omega_sr=round(r["omega_sr"], 5),
                                 G_signal_e_s=round(G["signal_e_s"]), G_glow_e_s_in_W=round(G["bg_e_s_in_W"]),
                                 glow_to_signal=round(G["bg_e_s_in_W"] / G["signal_e_s"], 1),
                                 t_gd5_s=round(time_to(r, "gd5", frame), 1), t_pos_s=round(time_to(r, "pos", frame), 1)))
        out["placements"][pname] = dict(label=pl["label"], rows=rows)
    # wavelength comparison for the recommended placement, mid conductivity and mid beta
    pl = PAR["placements"][PAR["recommended_placement"]]
    P = laser_power(pl, "mid", PAR["heating"]["limit_used_K"])
    for lam in PAR["laser"]["compare_nm"]:
        r = evaluate(pl, float(lam), T_mid, betas[1], P)
        G = r["bands"]["G"]
        out["wavelengths"][str(lam)] = dict(G_nm=round(G["lam_nm"], 1), glow_to_signal=round(G["bg_e_s_in_W"] / G["signal_e_s"], 3),
                                            t_gd5_s=round(time_to(r, "gd5", frame), 2), t_pos_s=round(time_to(r, "pos", frame), 2),
                                            D_to_G_area=round(r["bands"]["D"]["rel"], 3))
    # temperatures across the window
    out["temperatures"] = {}
    for Tset in PAR["forest"]["T_C"]:
        r = evaluate(pl, 532.0, Tset - PAR["forest"]["coupon_offset_K"], betas[1], P)
        out["temperatures"][str(Tset)] = dict(t_gd5_s=round(time_to(r, "gd5", frame), 1), t_pos_s=round(time_to(r, "pos", frame), 1),
                                              glow_to_signal=round(r["bands"]["G"]["bg_e_s_in_W"] / r["bands"]["G"]["signal_e_s"], 1))
    # fouling: integration time against runs since the last bake, at the low, mid and high deposition rates
    F = PAR["fouling"]
    for rate_name, rate in zip(("low", "mid", "high"), F["nm_per_run"]):
        series = []
        for n in range(0, 21):
            d = rate * n
            T470_two = film_T(470.0, d, F["alpha470_per_nm"][1]) ** 2
            if T470_two < F["bake_trigger_backlight"]:
                break
            r = evaluate(pl, 532.0, T_mid, betas[1], P, film_nm=d)
            series.append(dict(runs=n, film_nm=round(d, 2), backlight=round(T470_two, 3),
                               t_gd5_s=round(time_to(r, "gd5", frame), 1),
                               film_glow_frac=round(r["bands"]["G"]["film_glow_frac"], 4)))
        out["fouling"][rate_name] = series
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "snr.json").write_text(json.dumps(out, indent=1))
    for k, v in out["placements"].items():
        print(k, v["label"])
        for row in v["rows"]:
            print("   ", row)
    print("wavelengths", json.dumps(out["wavelengths"], indent=0))
    print("temperatures", out["temperatures"])
    for k, v in out["fouling"].items():
        print("fouling", k, [(s["runs"], s["t_gd5_s"]) for s in v])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
