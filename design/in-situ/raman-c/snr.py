"""Signal-to-noise of in-situ Raman on a growing CNT forest in option C (issue 84). Agent-built; nothing measured.

Question: at 725 to 775 C, how long must the spectrometer integrate to give the forest's G/D to +-5 % and the G band's
position to +-0.25 cm-1 (about +-10 K as a thermometer), from each place the probe could look, at each laser
wavelength, and over the runs between window bakes? And how does that compare with Raman after growth (at-line)?

Physics (each number's source is in params.yaml and README.md):
- Raman photons from an optically thick forest: (laser photons/s) x beta_band x (collection solid angle) x
  transmissions. beta_band is the band's photons per incident photon per steradian. For a thick absorber
  beta = S / (alpha_in + alpha_out): the Raman efficiency per length and the absorption both scale with the forest's
  density, so beta does not depend on the density. beta scales with the laser's frequency to the fourth power (no
  resonance term for multiwall tubes), and I(D)/I(G) with the laser wavelength to the fourth power (Cancado et al.
  2006). The Stokes bands gain the Bose factor (n + 1) at the forest's temperature.
- The forest's own glow: Planck photon radiance x emissivity x the collected area x the solid angle (etendue), counted
  per cm-1 at each band. The carbon film on the window glows too, out of focus (same etendue, its own temperature and
  absorptance).
- Laser power: the most the forest takes before the Raman-weighted spot runs 20 K above the forest around it
  (heating.py, heating_line.py), capped by what the laser delivers through the head, the dichroic and the windows.
- Other backgrounds: the window silica's Raman and fluorescence and the gas's ethylene Raman (ethylene's 1342 and
  1623 cm-1 bands lie on D and G), each seen out of focus through the line's confocal strip; the detector's dark
  current and read noise.
- Precision of a fitted band (background-limited Fisher information for a Gaussian line): the area's
  SNR = A / sqrt(A + 2 b W), W = 1.505 x the band's width (the matched filter) and the factor 2 for estimating the
  baseline; the center's standard error is sqrt(2) s / SNR with s = width / 2.355.
- Frames: sub-exposures are short enough that the hottest detector column (the red end of the short-pass filter's
  band) stays below half its full well; read noise is paid per frame.

Run:  python design/in-situ/raman-c/snr.py   (after placement.py, heating.py, heating_line.py; writes out/snr.json)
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
C2 = 1.438777                                   # hc/k in cm K
CASES = ("low", "mid", "high")                  # pessimistic, central, optimistic


def planck_photons_per_nm(lam_nm: float, T_K: float) -> float:
    """Spectral photon radiance, photons s-1 m-2 sr-1 nm-1."""
    lam = lam_nm * 1e-9
    x = H * C / (lam * KB * T_K)
    if x > 700:
        return 0.0
    return 2 * C / lam ** 4 / math.expm1(x) * 1e-9


def stokes_nm(lam0_nm: float, shift_cm: float) -> float:
    return 1.0 / (1.0 / (lam0_nm * 1e-7) - shift_cm) * 1e7


def nm_per_cm1(lam_nm: float) -> float:
    return lam_nm ** 2 * 1e-7


def detector_qe(lam_nm: float) -> float:
    xs, ys = zip(*PAR["detector"]["qe_curve"])
    return float(np.interp(lam_nm, xs, ys))


def film_T(d_nm: float, N: complex, lam_nm: float, n0: float | None = None, n2: float = 1.0) -> float:
    """Transmittance of quartz | absorbing film d | gas at normal incidence, relative to the bare quartz | gas face.
    Same formula and film indices as transient-c's deposition.py (PR 93); the index is held at its 460 nm value."""
    n0 = PAR["fouling"]["n_quartz"] if n0 is None else n0
    if d_nm <= 0:
        return 1.0
    r01, t01 = (n0 - N) / (n0 + N), 2 * n0 / (n0 + N)
    r12, t12 = (N - n2) / (N + n2), 2 * N / (N + n2)
    delta = 2 * np.pi * N * d_nm / lam_nm
    t = t01 * t12 * np.exp(1j * delta) / (1 + r01 * r12 * np.exp(2j * delta))
    T = (n2 / n0) * abs(t) ** 2
    T0 = (n2 / n0) * abs(2 * n0 / (n0 + n2)) ** 2
    return float(T / T0)


def film_index(name: str) -> complex:
    n, k = PAR["fouling"]["films"][name]
    return complex(n, k)


def band_table(lam0: float, T_C: float) -> dict:
    """Band positions, widths and relative areas at the forest temperature for laser wavelength lam0 (nm)."""
    out = {}
    dT = T_C - 20.0
    for name, b in PAR["bands"].items():
        if name.startswith("_"):
            continue
        pos = b["pos_cm1_rt"] + b["dpos_dT"] * dT + b.get("dpos_dEL", 0.0) * (1239.84 / lam0 - 1239.84 / 532.0)
        fwhm = b["fwhm_rt"] + b["dfwhm_dT"] * dT
        rel = b["area_rel_g_532"] * (lam0 / 532.0) ** b.get("area_lambda_exp", 0.0)
        out[name] = dict(pos=pos, fwhm=fwhm, rel=rel)
    return out


def aperture(pname: str) -> dict:
    pl = json.loads((HERE / "out" / "placement.json").read_text())
    src = PAR["placements"][pname].get("aperture_from", pname)
    return pl[src]


def laser_area_m2(place: dict) -> float:
    if place["spot"] == "line":
        return place["line_mm"] * 1e-3 * math.sqrt(math.pi) * place["line_w_um"] * 1e-6
    return math.pi * (place["spot_a_um"] * 1e-6) ** 2


def heating_limit_mW(place: dict, kcase: str, limit_K: float) -> float:
    """Absorbed power (mW) that keeps the Raman-weighted spot limit_K above the forest around it."""
    if place["spot"] == "line":
        rows = json.loads((HERE / "out" / "heating_line.json").read_text())["cases"]
        row = [c for c in rows if c["view"] == "side" and c["shape"] == "line" and c["k_case"] == kcase
               and c["L_mm"] == place["line_mm"] and c["w_um"] == place["line_w_um"]][0]
        return 1e3 * limit_K / row["mean_K_per_W"]
    if place["heating_view"] == "top":
        rows = json.loads((HERE / "out" / "heating_line.json").read_text())["cases"]
        row = [c for c in rows if c["view"] == "top" and c["shape"] == "round" and c["k_case"] == kcase
               and c["a_um"] == place["spot_a_um"]][0]
        return 1e3 * limit_K / row["mean_K_per_W"]
    rows = json.loads((HERE / "out" / "heating.json").read_text())["cases"]
    row = [c for c in rows if c["view"] == "side" and c["k_case"] == kcase and c["a_um"] == place["spot_a_um"]][0]
    return 1e3 * limit_K / row["mean_K_per_W"]


def excitation_T(place: dict, film_nm: float, film: str, lam0: float) -> float:
    S = PAR["system"]
    t = S["head_T"] * S["dichroic_T"]
    if place.get("windows", 1):
        t *= S["window_T"] * S["slot_cover_T"] * film_T(film_nm, film_index(film), lam0)
    return t


def emission_T(place: dict, film_nm: float, film: str, lam: float, fiber_T: float) -> float:
    S = PAR["system"]
    t = S["head_T"] * S["dichroic_T"] * fiber_T * S["spectrometer_T"] * detector_qe(lam)
    if place.get("windows", 1):
        t *= S["window_T"] * S["slot_cover_T"] * film_T(film_nm, film_index(film), lam)
    return t


def confocal_length_mm(w_strip_mm: float, na_z: float, d_max_mm: float) -> float:
    """Integral of min(1, w / (2 NA d)) over d from 0 to d_max: how much of the beam's path the strip sees."""
    d1 = w_strip_mm / (2 * na_z)
    if d_max_mm <= d1:
        return d_max_mm
    return d1 * (1 + math.log(d_max_mm / d1))


def evaluate(pname: str, lam0: float, T_C: float, beta_g532: float, kcase: str, fiber_T: float,
             film_nm: float = 0.0, film: str = "soot-like", window_case: int = 1, limit_K: float | None = None) -> dict:
    """Electron rates for each band and every background, for one placement and one set of assumptions."""
    place = PAR["placements"][pname]
    ap = aperture(pname)
    limit_K = PAR["heating"]["limit_used_K"] if limit_K is None else limit_K
    T_K = T_C + 273.15
    omega = math.pi * ap["na_x"] * ap["na_z"]
    A_las = laser_area_m2(place)
    A_bg = A_las * place["bg_area_factor"]
    ex = excitation_T(place, film_nm, film, lam0)
    P_cap = PAR["laser"]["power_mW"] * PAR["laser"]["sm_fiber_coupling"] * ex
    P_heat = heating_limit_mW(place, kcase, limit_K) / PAR["heating"]["absorptance"]
    P = min(P_cap, P_heat)
    nphot = P * 1e-3 / (H * C / (lam0 * 1e-9))
    bands = band_table(lam0, T_C)
    temp_fac = PAR["forest"]["raman_intensity_at_T"]
    WB = PAR["window_background"]
    Tw = PAR["fouling"]["window_inner_C"] + 273.15
    w_strip_mm = A_bg / (place.get("line_mm", 1.0) * 1e-3) * 1e3 if place["spot"] == "line" else 2 * place["spot_a_um"] * 1e-3 * place["bg_area_factor"] ** 0.5
    res = {}
    for name, b in bands.items():
        lam_s = stokes_nm(lam0, b["pos"])
        bose = 1.0 / (1.0 - math.exp(-C2 * b["pos"] / T_K))
        bose_rt = 1.0 / (1.0 - math.exp(-C2 * b["pos"] / 293.15))
        beta = beta_g532 * (532.0 / lam0) ** 4 * b["rel"] * temp_fac * bose / bose_rt
        eta = emission_T(place, film_nm, film, lam_s, fiber_T)
        sig = nphot * beta * omega * place["spot_in_field"] * eta
        dl = nm_per_cm1(lam_s)
        glow = planck_photons_per_nm(lam_s, T_K) * PAR["forest"]["emissivity"] * A_bg * omega * dl * eta
        film_abs = 1.0 - film_T(film_nm, film_index(film), lam_s) if place.get("windows", 1) else 0.0
        glow_film = planck_photons_per_nm(lam_s, Tw) * film_abs * A_bg * omega * dl * eta
        # window silica: Raman plus fluorescence per cm-1, from the incident photons, through the confocal strip
        win = 0.0
        if place.get("windows", 1):
            dens = WB["raman_density_per_mm_sr_cm1"][window_case] + WB["fluor_density_per_mm_sr_cm1"][window_case]
            for t_mm, d_mm in ((WB["flat_thickness_mm"], WB["flat_distance_mm"]),
                               (WB["cover_thickness_mm"], WB["cover_distance_mm"])):
                conf = min(1.0, w_strip_mm / (2 * ap["na_z"] * (d_mm + t_mm / 2)))
                n_at_glass = nphot / max(ex, 1e-12) * PAR["system"]["head_T"] * PAR["system"]["dichroic_T"]  # at the cover
                win += n_at_glass * dens * t_mm * conf * omega * eta
        res[name] = dict(lam_nm=lam_s, pos=b["pos"], fwhm=b["fwhm"], rel=b["rel"], signal_e_s=sig, eta=eta,
                         glow_e_s_cm1=glow, film_glow_e_s_cm1=glow_film, window_e_s_cm1=win)
    # gas Raman (ethylene nu2 under G, nu3 under D): a narrow line, as a fraction of the band it sits on
    G_ = PAR["gas_raman"]
    n_gas = G_["x_c2h4"] * 101325.0 / (KB * T_K) * 1e-6             # cm-3
    L_eff = confocal_length_mm(w_strip_mm, ap["na_z"], WB["flat_distance_mm"] if place.get("windows", 1) else 700.0) * 0.1
    gas = {}
    for name, sig_key, band in (("nu2_1623", "sigma_nu2_cm2_sr", "G"), ("nu3_1342", "sigma_nu3_cm2_sr", "D")):
        rate = nphot * n_gas * G_[sig_key] * (532.0 / lam0) ** 4 * L_eff * omega * res[band]["eta"]
        gas[name] = dict(e_s=rate, frac_of_band=rate / max(res[band]["signal_e_s"], 1e-30))
    # detector: dark current per binned column and read noise per frame, spread per cm-1 by the dispersion
    D = PAR["detector"]
    cm1_per_px = (D["range_cm1"][1] - D["range_cm1"][0]) / D["pixels"]
    dark_per_cm1 = D["dark_e_s_per_column"] / cm1_per_px
    read_var_per_cm1_per_frame = D["read_noise_e"] ** 2 / cm1_per_px
    for name, r in res.items():
        W = 1.505 * math.sqrt(r["fwhm"] ** 2 + D["resolution_cm1"] ** 2)
        b_rate = r["glow_e_s_cm1"] + r["film_glow_e_s_cm1"] + r["window_e_s_cm1"] + dark_per_cm1
        r["W_cm1"] = W
        r["bg_e_s_in_W"] = b_rate * W
        r["read_var_per_frame_in_W"] = read_var_per_cm1_per_frame * W
        r["dark_e_s_cm1"] = dark_per_cm1
    # frame time: the hottest column inside the short-pass filter's band stays under half the full well
    lam_hi = min(D["shortpass_nm"], stokes_nm(lam0, D["range_cm1"][1]))
    eta_hi = emission_T(place, film_nm, film, lam_hi, fiber_T)
    hot = (planck_photons_per_nm(lam_hi, T_K) * PAR["forest"]["emissivity"] * A_bg * omega * nm_per_cm1(lam_hi) * eta_hi
           + dark_per_cm1) * cm1_per_px
    frame = min(D["frame_s"], 0.5 * D["column_full_well_e"] / max(hot, 1e-9))
    return dict(bands=res, gas=gas, omega_sr=omega, P_mW=P, P_cap_mW=P_cap, P_heat_mW=P_heat, frame_s=frame,
                hot_column_e_s=hot, lam_hi_nm=lam_hi)


def snr(r: dict, t: float, frames: int) -> float:
    A = r["signal_e_s"] * t
    var = A + 2 * r["bg_e_s_in_W"] * t + 2 * r["read_var_per_frame_in_W"] * frames
    return A / math.sqrt(var)


def time_to(res: dict, target: str, frame_s: float | None = None, goal: float | None = None) -> float:
    """Integration time (s) to reach: 'gd' G/D within +-goal (1 sigma, default 5 %); 'pos' G center within
    +-goal cm-1 (default 0.25)."""
    frame_s = res["frame_s"] if frame_s is None else frame_s
    G, Dd = res["bands"]["G"], res["bands"]["D"]
    goal = (0.05 if target == "gd" else 0.25) if goal is None else goal
    s = math.sqrt(G["fwhm"] ** 2 + PAR["detector"]["resolution_cm1"] ** 2) / 2.355
    lo, hi = 1e-3, 1e6

    def ok(t):
        n = max(1, int(math.ceil(t / frame_s)))
        sg = snr(G, t, n)
        if target == "gd":
            return math.hypot(1 / sg, 1 / snr(Dd, t, n)) <= goal
        return math.sqrt(2) * s / sg <= goal

    if not ok(hi):
        return float("inf")
    for _ in range(80):
        mid = math.sqrt(lo * hi)
        lo, hi = (lo, mid) if ok(mid) else (mid, hi)
    return hi


def case_args(case: str) -> dict:
    i = CASES.index(case)
    return dict(beta_g532=PAR["forest"]["beta_g532_per_sr"][i], kcase=case,
                fiber_T=PAR["system"]["fiber_slit_T"][i], window_case=2 - i)


def atline(beta_g532: float, fiber_T: float) -> dict:
    """At-line after growth: C22b's probe over the forest at room temperature, no window, no glow."""
    A = PAR["atline"]
    lam0 = 532.0
    bands = band_table(lam0, A["T_C"])
    nphot = A["power_mW"] * 1e-3 / (H * C / (lam0 * 1e-9))
    omega = math.pi * A["na"] ** 2
    D = PAR["detector"]
    cm1_per_px = (D["range_cm1"][1] - D["range_cm1"][0]) / D["pixels"]
    res = {}
    for name, b in bands.items():
        lam_s = stokes_nm(lam0, b["pos"])
        eta = A["probe_T"] * A["fiber_T"] * PAR["system"]["spectrometer_T"] * detector_qe(lam_s)
        sig = nphot * beta_g532 * b["rel"] * omega * eta
        W = 1.505 * math.sqrt(b["fwhm"] ** 2 + D["resolution_cm1"] ** 2)
        # a weak broad photoluminescence baseline from disordered carbon: 2 % of G's peak density (assumed)
        base = 0.02 * sig / (1.0645 * bands["G"]["fwhm"])
        res[name] = dict(lam_nm=lam_s, pos=b["pos"], fwhm=b["fwhm"], rel=b["rel"], signal_e_s=sig, W_cm1=W,
                         bg_e_s_in_W=(base + D["dark_e_s_per_column"] / cm1_per_px) * W,
                         read_var_per_frame_in_W=D["read_noise_e"] ** 2 / cm1_per_px * W)
    out = dict(bands=res, frame_s=1.0, P_mW=A["power_mW"], omega_sr=omega)
    t_gd = time_to(out, "gd")
    t_point = max(t_gd, 1.0) + A["move_s"]
    out.update(t_gd5_s=t_gd, t_pos_s=time_to(out, "pos"), side_scan_min=A["points_side_scan"] * t_point / 60.0)
    return out


def summarize(r: dict) -> dict:
    G, Dd = r["bands"]["G"], r["bands"]["D"]
    bg = G["bg_e_s_in_W"] / G["W_cm1"]
    return dict(P_mW=round(r["P_mW"], 1), P_cap_mW=round(r["P_cap_mW"], 1), P_heat_mW=round(r["P_heat_mW"], 1),
                omega_sr=round(r["omega_sr"], 5), frame_s=round(r["frame_s"], 2),
                G_signal_e_s=round(G["signal_e_s"]), D_signal_e_s=round(Dd["signal_e_s"]),
                glow_to_G=round(G["glow_e_s_cm1"] * G["W_cm1"] / G["signal_e_s"], 2),
                background_share=dict(forest_glow=round(G["glow_e_s_cm1"] / bg, 4),
                                      film_glow=round(G["film_glow_e_s_cm1"] / bg, 4),
                                      window_silica=round(G["window_e_s_cm1"] / bg, 5),
                                      dark=round(G["dark_e_s_cm1"] / bg, 5)),
                gas_nu2_frac_of_G=round(r["gas"]["nu2_1623"]["frac_of_band"], 4),
                gas_nu3_frac_of_D=round(r["gas"]["nu3_1342"]["frac_of_band"], 4),
                t_gd5_s=round(time_to(r, "gd"), 2), t_pos_s=round(time_to(r, "pos"), 1),
                t_pos_0p1_s=round(time_to(r, "pos", goal=0.1), 1))


def main() -> int:
    out = dict(doc=__doc__.split("\n\n")[0], cases=list(CASES), placements={}, wavelengths={}, temperatures={},
               fouling={}, atline={}, heating={}, notes=[])
    T_set = PAR["forest"]["T_C"]
    off = PAR["forest"]["coupon_offset_K"]
    T_mid = T_set[1] - off
    rec = PAR["recommended_placement"]
    for pname, pl in PAR["placements"].items():
        rows = {}
        for case in CASES:
            r = evaluate(pname, 532.0, T_mid, **case_args(case))
            rows[case] = summarize(r)
        out["placements"][pname] = dict(label=pl["label"], **rows)
    for lam in PAR["laser"]["compare_nm"]:
        rows = {}
        for case in CASES:
            r = evaluate(rec, float(lam), T_mid, **case_args(case))
            s = summarize(r)
            rows[case] = dict(G_nm=round(r["bands"]["G"]["lam_nm"], 1), glow_to_G=s["glow_to_G"],
                              t_gd5_s=s["t_gd5_s"], t_pos_s=s["t_pos_s"], frame_s=s["frame_s"],
                              D_to_G_area=round(r["bands"]["D"]["rel"], 3))
        out["wavelengths"][str(lam)] = rows
    for Ts in T_set:
        rows = {}
        for case in CASES:
            r = evaluate(rec, 532.0, Ts - off, **case_args(case))
            s = summarize(r)
            rows[case] = dict(t_gd5_s=s["t_gd5_s"], t_pos_s=s["t_pos_s"], glow_to_G=s["glow_to_G"],
                              coupon_C=Ts - off)
        out["temperatures"][str(Ts)] = rows
    # fouling: integration time against runs since the last bake (mid assumptions), each deposition rate and film
    F = PAR["fouling"]
    for film in F["films"]:
        N = film_index(film)
        for rate_name, rate in zip(CASES, F["nm_per_run"]):
            series = []
            for n in range(0, 41):
                d = rate * n
                backlight = film_T(d, N, F["backlight_nm"]) ** 2
                if backlight < F["bake_trigger_backlight"] - 1e-9:
                    break
                r = evaluate(rec, 532.0, T_mid, film_nm=d, film=film, **case_args("mid"))
                series.append(dict(runs=n, film_nm=round(d, 2), backlight=round(backlight, 3),
                                   raman_round_trip=round(film_T(d, N, 532.0) * film_T(d, N, r["bands"]["G"]["lam_nm"]), 3),
                                   t_gd5_s=round(time_to(r, "gd"), 2),
                                   film_glow_share=round(r["bands"]["G"]["film_glow_e_s_cm1"] /
                                                         (r["bands"]["G"]["bg_e_s_in_W"] / r["bands"]["G"]["W_cm1"]), 4)))
            out["fouling"][f"{film}|{rate_name}"] = series
    for case in CASES:
        a = case_args(case)
        r = atline(a["beta_g532"], PAR["atline"]["fiber_T"])
        out["atline"][case] = dict(t_gd5_s=round(r["t_gd5_s"], 3), t_pos_s=round(r["t_pos_s"], 3),
                                   side_scan_min=round(r["side_scan_min"], 2), P_mW=r["P_mW"],
                                   G_signal_e_s=round(r["bands"]["G"]["signal_e_s"]))
    # heating at the operating point of the recommended placement
    for case in CASES:
        r = evaluate(rec, 532.0, T_mid, **case_args(case))
        P_abs = r["P_mW"] * PAR["heating"]["absorptance"]
        rows = json.loads((HERE / "out" / "heating_line.json").read_text())["cases"]
        pl = PAR["placements"][rec]
        row = [c for c in rows if c["view"] == "side" and c["shape"] == "line" and c["k_case"] == case
               and c["L_mm"] == pl["line_mm"] and c["w_um"] == pl["line_w_um"]][0]
        out["heating"][case] = dict(P_forest_mW=round(r["P_mW"], 1), mean_rise_K=round(P_abs * 1e-3 * row["mean_K_per_W"], 1),
                                    peak_rise_K=round(P_abs * 1e-3 * row["peak_K_per_W"], 1))
    out["notes"] = [
        "glow_to_G: the forest's glow inside the G band's matched width over the G signal",
        "t_gd5_s: time for G/D to +-5 % (1 sigma); t_pos_s: G center to +-0.25 cm-1; t_pos_0p1_s: to +-0.1 cm-1",
        "cases: low = low Raman yield, low forest conductivity, low fiber coupling, high window background; high = the "
        "opposite",
    ]
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "snr.json").write_text(json.dumps(out, indent=1))
    for k, v in out["placements"].items():
        m = v["mid"]
        print(f"{k:20s} P {m['P_mW']:5.1f} mW  omega {m['omega_sr']:.4f}  glow/G {m['glow_to_G']:7.1f}  "
              f"t_gd5 {v['low']['t_gd5_s']:.1f} / {m['t_gd5_s']:.1f} / {v['high']['t_gd5_s']:.2f} s   "
              f"t_pos {v['low']['t_pos_s']:.0f} / {m['t_pos_s']:.0f} / {v['high']['t_pos_s']:.1f} s  frame {m['frame_s']} s")
    print("background share (mid, recommended):", out["placements"][rec]["mid"]["background_share"],
          "gas:", out["placements"][rec]["mid"]["gas_nu2_frac_of_G"], out["placements"][rec]["mid"]["gas_nu3_frac_of_D"])
    for lam, v in out["wavelengths"].items():
        print("lambda", lam, {c: (v[c]["glow_to_G"], v[c]["t_gd5_s"]) for c in CASES})
    for T, v in out["temperatures"].items():
        print("T", T, {c: v[c]["t_gd5_s"] for c in CASES})
    for k, v in out["fouling"].items():
        print("fouling", k, [(s["runs"], s["t_gd5_s"]) for s in v][:12], "... runs to trigger:", v[-1]["runs"])
    print("atline", out["atline"])
    print("heating", out["heating"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
