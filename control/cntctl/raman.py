"""Raman stream for option C (issue 84): the laser's interlock loop, a simulated spectrometer, and the D/G fit.

Agent-proposed; no hardware exists. Three parts:

1. `laser_chain`: the intended wiring of the Raman laser's remote interlock loop and its two shutters (the in-situ head
   on option C's backlight-side flat, the at-line probe), written as one function so `check_laser_chain` can test every
   input combination, as `interlocks.py` does for the gas and heat chain. Like that chain, this is a model of wiring,
   not the safety function: the loop is a series string of cover switches through a safety relay into the laser's
   interlock connector, and it works with the computer off. design/safety/interlocks.md lists `laser_cover_ok`;
   this adds the rest of the loop.
2. `SimRaman`: a simulated 532 nm spectrometer on the in-situ head whose rates come from
   design/in-situ/raman-c/snr.py's middle case (G band 782 e/s, the forest's glow 44 times the G band under it),
   so the control software, the record and the fit can run on the runner. Pure Python (the package has no numpy).
3. `fit_bands`: a weighted linear least-squares fit of D, G and 2D (Lorentzians at positions set by the forest
   temperature) on a glow background (Planck shape times a quadratic), returning I(D)/I(G) with its 1-sigma error.

The record layout of the `raman` stream is in control/data-format.md ("Raman stream").
"""
from __future__ import annotations

import itertools
import math
import random
from dataclasses import dataclass, field

# ------------------------------------------------------------------------------------------- 1. laser interlock loop
LASER_INPUTS = ("estop_ok", "key_on", "laser_cover_ok", "lid_closed", "shield_on", "doors_closed", "sled_at_growth",
                "atline_lid_closed", "watchdog_ok", "reset", "latched", "laser_req", "sel_insitu", "shutter_req")
LASER_OUTPUTS = ("latched_next", "laser_enable", "shutter_insitu_open", "shutter_atline_open")
INSITU_ENCLOSURE = ("laser_cover_ok", "lid_closed", "shield_on", "doors_closed")


def laser_chain(i: dict[str, bool]) -> dict[str, bool]:
    """One scan. Inputs are True when healthy (closed, present, requested). `sel_insitu` is the fiber switch's
    position (False: the at-line probe). `latched` is the loop's relay before the scan; `reset` is a person's reset at
    the laser controller. A cover opened on the selected path drops the loop until a person resets it; the sled away
    from the growth position only closes the in-situ shutter (a transfer is routine, not a fault)."""
    insitu_enclosed = all(i[k] for k in INSITU_ENCLOSURE)
    path_ok = insitu_enclosed if i["sel_insitu"] else i["atline_lid_closed"]
    trip_ok = i["estop_ok"] and i["key_on"] and path_ok
    latched_next = trip_ok and (i["latched"] or i["reset"])
    laser_enable = latched_next and i["watchdog_ok"] and i["laser_req"]
    return {"latched_next": latched_next, "laser_enable": laser_enable,
            "shutter_insitu_open": laser_enable and i["sel_insitu"] and i["sled_at_growth"] and i["shutter_req"],
            "shutter_atline_open": laser_enable and not i["sel_insitu"] and i["shutter_req"]}


def _imp(a: bool, b: bool) -> bool:
    return (not a) or b


LASER_PROPERTIES = {
    "L1 emission needs the E-stop, the key, the selected path enclosed, the watchdog and a request":
        lambda i, o: _imp(o["laser_enable"], i["estop_ok"] and i["key_on"] and i["watchdog_ok"] and i["laser_req"]
                          and (all(i[k] for k in INSITU_ENCLOSURE) if i["sel_insitu"] else i["atline_lid_closed"])),
    "L2 the in-situ shutter opens only with every in-situ cover, the lid, the camera shield, the doors and the sled home":
        lambda i, o: _imp(o["shutter_insitu_open"], all(i[k] for k in INSITU_ENCLOSURE) and i["sled_at_growth"]
                          and i["sel_insitu"]),
    "L3 the at-line shutter opens only with the at-line lid closed":
        lambda i, o: _imp(o["shutter_atline_open"], i["atline_lid_closed"] and not i["sel_insitu"]),
    "L4 never both shutters open": lambda i, o: not (o["shutter_insitu_open"] and o["shutter_atline_open"]),
    "L5 software cannot re-arm the loop: no emission without a latch or a person's reset":
        lambda i, o: _imp(not i["latched"] and not i["reset"], not o["laser_enable"]),
    "L6 a reset does not arm the loop while the selected path is open":
        lambda i, o: _imp(i["sel_insitu"] and not all(i[k] for k in INSITU_ENCLOSURE), not o["latched_next"]),
    "L7 a shutter is open only while the laser is enabled":
        lambda i, o: _imp(o["shutter_insitu_open"] or o["shutter_atline_open"], o["laser_enable"]),
}


def check_laser_chain() -> list[str]:
    """Every property over every input combination (2^14); returns the failures, empty if none."""
    bad = []
    for bits in itertools.product((False, True), repeat=len(LASER_INPUTS)):
        i = dict(zip(LASER_INPUTS, bits))
        o = laser_chain(i)
        for name, prop in LASER_PROPERTIES.items():
            if not prop(i, o):
                bad.append(f"{name}: {i}")
    return bad


# ------------------------------------------------------------------------------------------- 2. simulated spectrometer
C2 = 1.4388e7          # second radiation constant, nm K
LASER_NM = 532.0


def nm_of(shift_cm1: float) -> float:
    return 1e7 / (1e7 / LASER_NM - shift_cm1)


def lorentz(x: float, pos: float, fwhm: float) -> float:
    g = fwhm / 2.0
    return (g / math.pi) / ((x - pos) ** 2 + g * g)


def planck_shape(x_cm1: float, T_K: float) -> float:
    """Planck photon radiance against wavelength, per cm-1 of Raman shift, up to a constant (glow under the bands)."""
    lam = nm_of(x_cm1)
    per_nm = lam ** -4 / math.expm1(C2 / (lam * T_K))
    return per_nm * lam * lam / 1e7


@dataclass
class Bands:
    """Band positions and widths against forest temperature (design/in-situ/raman-c/params.yaml, literature check)."""
    T_C: float
    pos_rt: dict = field(default_factory=lambda: {"D": 1345.0, "G": 1582.0, "2D": 2690.0})
    dpos: dict = field(default_factory=lambda: {"D": -0.018, "G": -0.025, "2D": -0.040})
    fwhm_rt: dict = field(default_factory=lambda: {"D": 45.0, "G": 30.0, "2D": 70.0})
    dfwhm: dict = field(default_factory=lambda: {"D": 0.020, "G": 0.005, "2D": 0.030})

    def pos(self, b: str) -> float:
        return self.pos_rt[b] + self.dpos[b] * (self.T_C - 22.0)

    def fwhm(self, b: str, res_cm1: float = 11.0) -> float:
        w = self.fwhm_rt[b] + self.dfwhm[b] * (self.T_C - 22.0)
        return math.hypot(w, res_cm1)


@dataclass
class SimRaman:
    """In-situ spectra at the forest's base: rates from snr.py's middle case at 750 C (out/snr.json)."""
    seed: int = 0
    G_e_s: float = 782.0              # G-band electrons per second, integrated over the band
    glow_to_G: float = 44.3           # forest glow inside the G band's window over the G signal
    dark_e_s_px: float = 0.05         # dark electrons per second per pixel (summed over the binned rows)
    read_e: float = 15.0
    frame_s: float = 2.0              # frame limit from the full well under the glow
    x0: float = 1100.0
    x1: float = 2900.0
    dx: float = 3.89                  # cm-1 per pixel (1024 pixels over 270 to 4250 cm-1)

    def __post_init__(self):
        self.rng = random.Random(self.seed)
        n = int((self.x1 - self.x0) / self.dx) + 1
        self.axis = [self.x0 + k * self.dx for k in range(n)]

    def mean_rates(self, T_C: float, id_ig: float, i2d_ig: float = 0.6) -> list[float]:
        b = Bands(T_C)
        T_K = T_C + 273.15
        # glow scaled so that glow inside 1.505 FWHM around G equals glow_to_G times the G band
        wG = 1.505 * b.fwhm("G")
        ref = sum(planck_shape(x, T_K) for x in self.axis if abs(x - b.pos("G")) <= wG / 2) * self.dx
        k_glow = self.glow_to_G * self.G_e_s / ref
        amp = {"D": id_ig * self.G_e_s, "G": self.G_e_s, "2D": i2d_ig * self.G_e_s}
        out = []
        for x in self.axis:
            s = sum(amp[k] * lorentz(x, b.pos(k), b.fwhm(k)) for k in amp) * self.dx
            out.append(s + k_glow * planck_shape(x, T_K) * self.dx + self.dark_e_s_px)
        return out

    def acquire(self, exposure_s: float, T_C: float, id_ig: float) -> dict:
        frames = max(1, math.ceil(exposure_s / self.frame_s))
        rates = self.mean_rates(T_C, id_ig)
        counts = [r * exposure_s + self.rng.gauss(0.0, math.sqrt(r * exposure_s + frames * self.read_e ** 2))
                  for r in rates]
        return dict(axis_cm1=list(self.axis), counts_e=counts, exposure_s=exposure_s, frames=frames,
                    read_var_e2=frames * self.read_e ** 2)


# ------------------------------------------------------------------------------------------- 3. band fit
def _solve(A: list[list[float]], b: list[float]) -> tuple[list[float], list[list[float]]]:
    """Gauss-Jordan with partial pivoting; returns the solution and the inverse (the covariance for normal equations)."""
    n = len(A)
    M = [row[:] + [b[r]] + [1.0 if c == r else 0.0 for c in range(n)] for r, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        piv = M[c][c]
        if abs(piv) < 1e-300:
            raise ValueError("singular normal matrix")
        M[c] = [v / piv for v in M[c]]
        for r in range(n):
            if r != c and M[r][c] != 0.0:
                f = M[r][c]
                M[r] = [vr - f * vc for vr, vc in zip(M[r], M[c])]
    return [M[r][n] for r in range(n)], [M[r][n + 1:] for r in range(n)]


def fit_bands(spec: dict, T_C: float) -> dict:
    """Weighted linear fit: amplitudes of D, G and 2D (shapes fixed at the forest temperature) and a glow background
    (Planck shape times 1, u, u^2 with u = (x - 2000)/1000). Returns I(D)/I(G) with its 1-sigma error from the
    covariance, and the band areas in electrons."""
    b = Bands(T_C)
    T_K = T_C + 273.15
    x, y = spec["axis_cm1"], spec["counts_e"]
    dx = x[1] - x[0]
    cols = []
    for xi in x:
        u = (xi - 2000.0) / 1000.0
        p = planck_shape(xi, T_K) * 1e12
        cols.append([lorentz(xi, b.pos("D"), b.fwhm("D")) * dx, lorentz(xi, b.pos("G"), b.fwhm("G")) * dx,
                     lorentz(xi, b.pos("2D"), b.fwhm("2D")) * dx, p, p * u, p * u * u])
    n = len(cols[0])
    w = [1.0 / max(1.0, yi + spec.get("read_var_e2", 0.0)) for yi in y]
    A = [[sum(w[k] * cols[k][r] * cols[k][c] for k in range(len(y))) for c in range(n)] for r in range(n)]
    rhs = [sum(w[k] * cols[k][r] * y[k] for k in range(len(y))) for r in range(n)]
    sol, cov = _solve(A, rhs)
    aD, aG = sol[0], sol[1]
    vD, vG, cDG = cov[0][0], cov[1][1], cov[0][1]
    ratio = aD / aG
    var = ratio ** 2 * (vD / aD ** 2 + vG / aG ** 2 - 2 * cDG / (aD * aG))
    return dict(ID_IG=ratio, ID_IG_sigma=math.sqrt(max(var, 0.0)), area_D_e=aD, area_G_e=aG, area_2D_e=sol[2],
                G_pos_cm1=b.pos("G"), T_forest_C=T_C)


# the raman stream's event fields (control/data-format.md, "Raman stream")
STREAM = "raman"
FIELDS = ("t_s", "head", "exposure_s", "frames", "laser_mW_set", "laser_mW_monitor", "stage_x_mm", "stage_z_mm",
          "T_set_C", "T_coupon_C", "spectrum_ref", "ID_IG", "ID_IG_sigma", "G_pos_cm1", "G_pos_sigma_cm1", "G_fwhm_cm1",
          "T_forest_C", "glow_e_per_px", "saturated", "gas_c2h4_area", "gas_h2_q_area", "calib_id")
