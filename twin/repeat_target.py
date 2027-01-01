"""Score a recipe on run-to-run repeatability and closeness to a target density or pore size (issue 122, item 6).

An option for the twin's optimizers, **off by default**. Published optimization studies on CNT forests score forest
height, and so do the twin's own arms (``twin/POLICIES.md``). Rob's patterned, partly infiltrated forests for optics
and chromatography need "reproducible geometry and pore structure" instead (``metrology/pore-structure/README.md``).
This module scores one recipe from its replicate runs:

    score = Hs - w_repeat * R - w_target * T

    Hs  the plain height score: the mean over runs and stripes of ln(H_final + 1 um), the quantity the twin's GPs
        model (``Truth.expected``'s ``logH``)
    R   repeatability: for each output in ``repeat_on`` (height, density and, once measured, the droplet's flow
        spacing), the between-run coefficient of variation net of the known measurement noise, over ``cv_ref``
    T   closeness: |ln(mean density / target)| / rho_log_tol, plus |ln(mean flow spacing / target)| / pore_log_tol

Each term is capped at ``cap`` (3: a CV of 45 % or a density miss of a factor 2 costs the most), so a recipe that
grows no forest scores about -9, not -30, and cannot dominate a model fit (a cap of 10 put half of random recipes
at -28 to -30; with 3, the comparison's GP picked a little taller forests on 8 seeds, within the spread between
seeds). With ``enabled=False`` the score is exactly ``Hs``. Use::

    from twin.repeat_target import RepeatTarget, score, details
    off = RepeatTarget()                                            # score(recs, off) == height_score(recs)
    on = RepeatTarget(enabled=True, target_rho_g_cm3=0.022)         # repeatability and a density target
    score(records, on)      # records: Truth.sample()-style dicts, two or more replicate runs of ONE recipe
    details(records, on)    # every term, the estimated CVs and the measurement noise that was removed

**Measurement noise.** The CVs are net of the noise the lab knows its instruments have: the in-situ camera's height
reading (``twin/noise.py``: the 5 % edge effect and 1.6 % reading per stripe, 0.9 um, the 1 % scale per run) and the
density source. ``density_source="weighing"`` is the balance (``bal_mg``, 0.02 mg as in the twin, or 0.003 mg)
over the twin's 6 x 13 mm window (``window_cm2`` = 0.78 cm2) plus the height in the volume.
``density_source="droplet"`` is the solid fraction from the drop's wetted area (``DROPLET_AREA``, which reproduces the
"phi by drop area, random" column of ``metrology/pore-structure/droplet/out/error_budget.md``: about 0.034 in solid
fraction at 500 um and 0.052 at 50 um, so 400 to 900 % on an as-grown forest). ``"record"`` takes each record's own
``sigma["rho_g_cm3"]``. The flow spacing's random noise is 8.5 % per run (3 % instrument and an 8 % per-run model
error; the same error budget). The target term uses the readings as they are: its own noise is reported
(``rho_log_se``), not removed.

**Pore size.** The twin's truth has no pore size, so a pore target needs real droplet readings: each record must
carry ``s_flow_nm``, the droplet test's flow spacing in nm. On truth-style records (no such field) a pore target
raises ``NotImplementedError``; on records that carry it, it is scored like density.

No arm in ``twin/policies.py`` calls this module, so no published result changes. Wiring it into the arms behind an
``objective=`` keyword is the follow-up once Rob sets the targets and weights. The weights here are agent-proposed
placeholders: with the defaults, a run-to-run CV of 15 % (Oliver et al. 2013's automated furnace) costs as much as a
factor of e (2.7x) in height, and missing the density target by 25 % costs the same.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from twin import noise as NZ

DENSITY_SOURCES = ("weighing", "droplet", "record")
OUTPUTS = ("H", "rho", "s_flow")

# The drop's wetted area as a solid-fraction gauge (metrology/pore-structure/droplet/model.py NOISE): drop volume
# (dispensed 2 % and imaged 1.5 %, combined), the wetted radius's scale error (1 % per run, so 2 % in area, plus about
# a pixel), and the height at the drop (2 um and 2 % local). The forest's porosity eps = V / (pi R^2 h) carries their
# relative error, which is an absolute error on the solid fraction phi = 1 - eps.
DROPLET_AREA = dict(V=1.0 / math.sqrt(1 / 0.02 ** 2 + 1 / 0.015 ** 2), R_area=2 * math.hypot(0.01, 8.0 / 2000.0),
                    h_um=2.0, h_rel=0.02,
                    rho_env_g_cm3=2.10 * (1 - 0.5 ** 2))   # walls 2.10 g/cm3, inner/outer diameter 0.5 (as grown)

PORE_MESSAGE = ("a pore-size term needs a measured pore size on every run: the record field 's_flow_nm' (the droplet "
                "test's flow spacing, nm; metrology/pore-structure/droplet). The twin's truth has no pore size (it "
                "holds density, tube diameter and alignment, not the spacing liquid flows through, and no bundling or "
                "densification), so a pore target cannot be scored on simulated runs yet")


@dataclass(frozen=True)
class RepeatTarget:
    """What to score besides height. Defaults: off; when on, height and density repeatability, no target.

    enabled: False (default) returns the plain height score, whatever else is set.
    w_repeat, cv_ref: each output's net run-to-run CV costs w_repeat * CV / cv_ref (0.15: Oliver 2013's height CV).
    repeat_on: outputs whose repeatability counts: "H" (stripe-mean final height), "rho" (density), "s_flow"
        (the droplet's flow spacing; needs records with s_flow_nm).
    target_rho_g_cm3, rho_log_tol, w_target: density target; a miss of rho_log_tol in ln costs w_target.
    target_pore_nm, pore_log_tol: flow-spacing target (needs records with s_flow_nm), same weight w_target.
    density_source: "weighing" (bal_mg over window_cm2), "droplet" (wetted area) or "record" (each record's sigma).
    h_meas_cv: relative 1 sigma of a run's height reading; None = the twin's in-situ camera model (twin/noise.py).
    s_flow_meas_cv: relative 1 sigma of a run's flow-spacing reading (random part of the droplet error budget).
    h_min_um: a run whose stripe-mean height is below this is no forest: its density reading is not used.
    stripes: which catalyst stripes count (None = all three; (1,) = the middle stripe, the recipe's own Fe).
    cap: largest value of each penalty term (in units of w_repeat or w_target).
    """
    enabled: bool = False
    w_repeat: float = 1.0
    cv_ref: float = 0.15
    repeat_on: tuple = ("H", "rho")
    target_rho_g_cm3: float | None = None
    rho_log_tol: float = math.log(1.25)
    w_target: float = 1.0
    target_pore_nm: float | None = None
    pore_log_tol: float = math.log(1.10)
    density_source: str = "weighing"
    window_cm2: float = 0.6 * 1.3
    bal_mg: float = 0.02
    h_meas_cv: float | None = None
    s_flow_meas_cv: float = 0.085
    h_min_um: float = 20.0
    stripes: tuple | None = None
    cap: float = 3.0

    def __post_init__(self):
        if self.density_source not in DENSITY_SOURCES:
            raise ValueError(f"density_source must be one of {DENSITY_SOURCES}, not {self.density_source!r}")
        bad = [q for q in self.repeat_on if q not in OUTPUTS]
        if bad:
            raise ValueError(f"repeat_on takes {OUTPUTS}; got {bad}")
        for k in ("w_repeat", "w_target"):
            if getattr(self, k) < 0:
                raise ValueError(f"{k} must be >= 0")
        for k in ("cv_ref", "rho_log_tol", "pore_log_tol", "window_cm2", "cap"):
            if not getattr(self, k) > 0:
                raise ValueError(f"{k} must be > 0")
        for k in ("target_rho_g_cm3", "target_pore_nm"):
            v = getattr(self, k)
            if v is not None and not v > 0:
                raise ValueError(f"{k} must be > 0 or None")

    @property
    def wants_pore(self) -> bool:
        return self.enabled and (self.target_pore_nm is not None or (self.w_repeat > 0 and "s_flow" in self.repeat_on))

    @property
    def wants_rho(self) -> bool:
        return self.enabled and (self.target_rho_g_cm3 is not None or (self.w_repeat > 0 and "rho" in self.repeat_on))


# ------------------------------------------------------------------ per-run readings
def final_heights(rec, stripes=None) -> np.ndarray:
    """Final height reading of each counted stripe (um): the last column of ``H_um``."""
    H = np.atleast_2d(np.asarray(rec["H_um"], float))[:, -1]
    return H if stripes is None else H[list(stripes)]


def height_score(records, stripes=None) -> float:
    """The plain score: the mean over runs and stripes of ln(final height + 1 um)."""
    if not len(records):
        raise ValueError("no records")
    return float(np.nanmean([np.log(np.clip(final_heights(r, stripes), 0.0, None) + 1.0) for r in records]))


def height_meas_var(H_stripes, opt: RepeatTarget) -> float:
    """Variance (um^2) of a run's stripe-mean height reading from measurement alone."""
    H = np.asarray(H_stripes, float)
    H = H[np.isfinite(H)]
    if not H.size:
        return float("nan")
    Hm = float(H.mean())
    if opt.h_meas_cv is not None:
        return (opt.h_meas_cv * Hm) ** 2
    n = NZ.NOISE
    per_stripe = (n["cam_edge"] ** 2 + n["cam_rel"] ** 2) * H ** 2 + n["cam_um"] ** 2
    return float(per_stripe.sum() / H.size ** 2 + (n["cam_scale"] * Hm) ** 2)


def droplet_phi_sd(H_um) -> np.ndarray:
    """Absolute 1 sigma of the solid fraction read from the drop's wetted area, at forest height H (um)."""
    d = DROPLET_AREA
    H = np.maximum(np.asarray(H_um, float), 1e-6)
    return np.sqrt(d["V"] ** 2 + d["R_area"] ** 2 + (d["h_um"] / H) ** 2 + d["h_rel"] ** 2)


def density_meas_sd(rho, H_um, opt: RepeatTarget, rec=None) -> float:
    """Absolute 1 sigma (g/cm3) of one run's density reading from the chosen source."""
    if opt.density_source == "record":
        s = (rec or {}).get("sigma", {}).get("rho_g_cm3", float("nan"))
        return float(s)
    H = max(float(H_um), 1e-6)
    if opt.density_source == "droplet":
        return float(droplet_phi_sd(H) * DROPLET_AREA["rho_env_g_cm3"])
    rho_c = max(float(rho), 1e-9)
    m_mg = rho_c * H * 1e-4 * opt.window_cm2 * 1e3
    h_cv = opt.h_meas_cv if opt.h_meas_cv is not None else math.hypot(NZ.NOISE["cam_edge"] / math.sqrt(3),
                                                                      NZ.NOISE["cam_scale"])
    return float(rho_c * math.sqrt((opt.bal_mg / m_mg) ** 2 + h_cv ** 2))


def c4(n: int) -> float:
    """E[s] / sigma for n normal samples (the small-sample bias of a standard deviation)."""
    return math.sqrt(2.0 / (n - 1)) * math.exp(math.lgamma(n / 2.0) - math.lgamma((n - 1) / 2.0))


def net_cv(values, meas_var, floor_mean=0.0):
    """Between-run CV net of measurement noise: sqrt(max(s^2 - mean measurement variance, 0)) / (c4 mean).

    Returns (cv, raw_cv, mean); cv is NaN when fewer than two finite values or the mean is not above floor_mean."""
    v = np.asarray(values, float)
    mv = np.asarray(meas_var, float)
    ok = np.isfinite(v)
    v, mv = v[ok], mv[ok]
    if v.size < 2:
        return float("nan"), float("nan"), (float(v.mean()) if v.size else float("nan"))
    m = float(v.mean())
    if not m > floor_mean:
        return float("nan"), float("nan"), m
    s2 = float(v.var(ddof=1))
    net = max(s2 - float(np.nanmean(mv)), 0.0)
    return math.sqrt(net) / (c4(v.size) * m), math.sqrt(s2) / m, m


# ------------------------------------------------------------------ the score
def details(records, opt: RepeatTarget | None = None) -> dict:
    """Every term of the score of one recipe from its replicate records (see the module docstring)."""
    opt = opt or RepeatTarget()
    records = [r for r in records if r.get("ok", True)]
    if not records:
        raise ValueError("no usable records")
    plain = height_score(records, opt.stripes)
    out = dict(n=len(records), plain=plain, score=plain, enabled=opt.enabled)
    if not opt.enabled:
        return out
    n = len(records)
    if opt.w_repeat > 0 and opt.repeat_on and n < 2:
        raise ValueError("repeatability needs two or more replicate runs of the recipe (or w_repeat=0)")
    Hs = [final_heights(r, opt.stripes) for r in records]
    H_run = np.array([float(np.nanmean(h)) if np.isfinite(h).any() else np.nan for h in Hs])
    H_mv = np.array([height_meas_var(h, opt) for h in Hs])
    out["H_mean_um"] = float(np.nanmean(H_run))
    pen_rep, pen_tgt = 0.0, 0.0
    cvs = {}
    # height
    if opt.w_repeat > 0 and "H" in opt.repeat_on:
        cv, raw, _ = net_cv(H_run, H_mv, floor_mean=opt.h_min_um)
        cvs["H"] = (cv, raw)
    # density
    if opt.wants_rho:
        raw_rho = np.array([float(r.get("rho_g_cm3", np.nan)) for r in records])
        if not np.isfinite(raw_rho).any():
            raise ValueError("a density term needs density readings (rho_g_cm3): weigh the twin (fidelity 'indent' "
                             "or above)")
        forest = np.isfinite(H_run) & (H_run >= opt.h_min_um) & np.isfinite(raw_rho)
        rho = np.where(forest, raw_rho, np.nan)
        rho_sd = np.array([density_meas_sd(rho[i], H_run[i], opt, records[i]) if forest[i] else np.nan
                           for i in range(n)])
        out["n_rho"] = int(forest.sum())
        rho_bar = float(np.nanmean(rho)) if forest.any() else float("nan")
        out["rho_mean_g_cm3"] = rho_bar
        out["rho_log_se"] = (float(np.sqrt(np.nanmean(rho_sd ** 2) / forest.sum()) / max(rho_bar, 1e-9))
                             if forest.any() else float("nan"))
        if opt.w_repeat > 0 and "rho" in opt.repeat_on:
            cv, raw, _ = net_cv(rho, rho_sd ** 2, floor_mean=0.0)
            cvs["rho"] = (cv, raw)
        if opt.target_rho_g_cm3 is not None:
            if forest.any():
                miss = abs(math.log(max(rho_bar, 1e-4) / opt.target_rho_g_cm3))
                t = min(miss / opt.rho_log_tol, opt.cap)
            else:
                miss, t = float("nan"), opt.cap
            out["rho_log_miss"] = miss
            pen_tgt += t
    # flow spacing (pore size): real droplet readings only
    if opt.wants_pore:
        has = [("s_flow_nm" in r) for r in records]
        if not any(has):
            raise NotImplementedError(PORE_MESSAGE)
        if not all(has):
            raise ValueError("some records carry s_flow_nm and some do not; score one kind")
        s = np.array([float(r["s_flow_nm"]) for r in records])
        s_sd = np.array([float(r.get("sigma", {}).get("s_flow_nm", np.nan)) for r in records])
        s_sd = np.where(np.isfinite(s_sd), s_sd, opt.s_flow_meas_cv * s)
        s_bar = float(np.nanmean(s)) if np.isfinite(s).any() else float("nan")
        out["s_flow_mean_nm"] = s_bar
        if opt.w_repeat > 0 and "s_flow" in opt.repeat_on:
            cv, raw, _ = net_cv(s, s_sd ** 2, floor_mean=0.0)
            cvs["s_flow"] = (cv, raw)
        if opt.target_pore_nm is not None:
            if np.isfinite(s_bar) and s_bar > 0:
                miss = abs(math.log(s_bar / opt.target_pore_nm))
                t = min(miss / opt.pore_log_tol, opt.cap)
            else:
                miss, t = float("nan"), opt.cap
            out["pore_log_miss"] = miss
            pen_tgt += t
    for q, (cv, raw) in cvs.items():
        out[f"cv_{q}"] = cv
        out[f"cv_{q}_raw"] = raw
        pen_rep += opt.cap if not np.isfinite(cv) else min(cv / opt.cv_ref, opt.cap)
    out["pen_repeat"] = opt.w_repeat * pen_rep
    out["pen_target"] = opt.w_target * pen_tgt
    out["score"] = plain - out["pen_repeat"] - out["pen_target"]
    return out


def score(records, opt: RepeatTarget | None = None) -> float:
    """The scalar score of one recipe from its replicate records (higher is better)."""
    return float(details(records, opt)["score"])
