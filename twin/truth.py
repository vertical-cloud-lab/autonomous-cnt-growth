"""The truth call of the CNT twin (twin/INTERFACES.md v0.2, section 2): what a grown run shows the lab.

    truth = Truth(seed=0)
    obs = truth.sample(recipe_actual, rng, fidelity="indent")   # dict of measured fields plus their sigma
    truth.expected(recipe)                                      # noise-free targets, for scoring only
    truth.fault_prob(recipe)                                    # chance the recipe itself spoils the run (tar)

``Truth`` holds the hidden truths (``GrowthTruth``, ``MechTruth``: closed forms plus the random fields fixed by the
seed, the coupon's temperature map and the reactor's seasoning) privately, and returns only what the instruments
measure, with their heteroscedastic noise (``twin/noise.py``). A policy gets the observations through the
facility's history, never this object (the hidden-truth check is ``twin/tests/test_truth.py``).

The facility has already drawn the deposited film into ``recipe_actual`` and owns the hardware faults, so this
module adds no film scatter and drops no runs (INTERFACES v0.2). All noise comes from the ``rng`` passed in (the
facility's ``truth`` stream); the truth's own seed only fixes the hidden landscape.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from twin import noise as NZ
from twin import physics as ph
from twin import truth_growth as G
from twin import truth_mech as M

INTERFACES = "0.2"
try:                                                    # the package version, once child 1's twin/__init__.py is in
    from twin import INTERFACES_VERSION as _IV
    assert INTERFACES == _IV, (INTERFACES, _IV)
except ImportError:
    pass

NOISE_FILE = Path(__file__).resolve().parent / "data" / "truth_noise_params.json"
WEDGE = 1.5                 # Fe ratio between neighboring stripes (DEC-201; virtual_lab.WEDGE)
INSITU_FRAC = np.array([0.25, 0.5, 0.75, 1.0])
MIN_INDENT_UM = 20.0        # the punch needs a forest (INTERFACES: NaN on stripes under 20 um)


def calibrated_noise() -> dict:
    """The run-to-run scatter sized by calibrate_truth.calibrate_noise (Oliver 2013's CVs), if it has run."""
    if NOISE_FILE.exists():
        return {k: float(v) for k, v in json.loads(NOISE_FILE.read_text()).get("noise", {}).items()}
    return {}


def stripes(x):
    """(10,) recipe -> (3, 10): the stripes at Fe / 1.5, Fe and Fe x 1.5, clipped to the Fe range."""
    lo, hi = G.lows_highs()
    xs = np.repeat(np.asarray(x, float)[None, :], 3, 0)
    xs[:, G.I_FE] = np.clip(xs[:, G.I_FE] * WEDGE ** np.array([-1.0, 0.0, 1.0]), lo[G.I_FE], hi[G.I_FE])
    return xs


def as_array(recipe):
    if isinstance(recipe, dict):
        return np.array([float(recipe[k]) for k in G.NAMES])
    return np.asarray(recipe, float).reshape(-1)[:G.D]


def perf_score(e: dict) -> np.ndarray:
    """The stated performance target until Rob picks one: a tall forest that is stiff and springs back, the geometric
    mean of three desirabilities, height from 20 um (the shortest forest the punch tests) to 1000 um (log), axial
    modulus from 1 to 100 MPa (log) and recovery after the recovery test's strain from 0.3 to 0.9; 0 = useless (or
    no forest), 1 = all three at goal."""
    dH = np.clip(np.log(np.maximum(e["H"], 1e-9) / MIN_INDENT_UM) / np.log(1000.0 / MIN_INDENT_UM), 0.0, 1.0)
    dE = np.clip(np.log(np.maximum(e["E"], 1e-9) / 1.0) / np.log(100.0), 0.0, 1.0)
    dR = np.clip((e["R"] - 0.3) / 0.6, 0.0, 1.0)
    return np.where(np.asarray(e["forest"], bool), (dH * dE * dR) ** (1.0 / 3.0), 0.0)


class Truth:
    """INTERFACES v0.2 truth: the hidden growth and property truths of one campaign behind a measurement layer.

    seed: fixes the hidden landscape (random fields); campaigns with the same seed share it.
    noise: overrides of twin.noise.NOISE. a_mm: punch radius (0.25 mm = the 0.5 mm punch of REQ-504).
    strain: strain the recovery test imposes. n_cycles: the cyclic block (POC-501: 100 cycles).
    """
    INTERFACES = INTERFACES

    def __init__(self, seed: int = 0, noise: dict | None = None, a_mm: float = 0.25, strain: float = 0.3,
                 n_cycles: int = 100, coupon_map="auto", params_growth=None, params_mech=None):
        self.__growth = G.GrowthTruth(seed, params=params_growth, coupon_map=coupon_map)
        self.__mech = M.MechTruth(seed, params=params_mech)
        self.seed = int(seed)
        self.n = dict(NZ.NOISE, **calibrated_noise())
        self.n.update(noise or {})
        self.a_mm, self.strain, self.n_cycles = a_mm, strain, n_cycles
        self.runs_since_clean = None          # optional hook for the facility (None = seasoned reactor)

    # ------------------------------------------------------------------ the hidden part (not for policies)
    def _forest(self, xs, extra=None, stripe=None, season=None):
        gt = self.__growth
        st = gt.state(xs, extra=extra, stripe=stripe, season_runs=season)
        return gt, st

    def _props(self, st, xs, H, t):
        gt = self.__growth
        te = np.minimum(t, st["t_c"])
        forest = dict(H_um=H, rho=G.mean_density(st, t), rho_base=st["rho0"] * ph.live_fraction(te, st["tau"], st["k"]),
                      S=G.mean_hermans(gt.p, st, t), d_o=st["d_o"])
        pr = self.__mech.properties(forest, a_mm=self.a_mm, strain=self.strain, conversion=st["a"], t_g=t)
        cyc = self.__mech.cyclic(pr, self.n_cycles)
        pr["cyc_retention"] = cyc["peak_stress_MPa"][:, -1] / cyc["peak_stress_MPa"][:, 0]
        return forest, pr

    # ------------------------------------------------------------------ INTERFACES v0.2
    def sample(self, recipe_actual, rng, fidelity="indent", stripes_mask=None, **_):
        """One grown coupon as the instruments see it."""
        n = self.n
        f = fidelity if fidelity in NZ.MEASURED else "indent"
        x = as_array(recipe_actual)
        xs = stripes(NZ.perturb_inputs(x, rng, n))
        xs[:, G.I_FE] = stripes(x)[:, G.I_FE]                     # the film is the facility's draw, as given
        tg = float(x[G.I_TG])
        # intrinsic scatter: run-level plus stripe-level, more lifetime scatter at the cliffs
        gt, st0 = self._forest(xs, stripe=np.arange(3), season=self.runs_since_clean)
        cliff = 1.0 - st0["L_sup"] * st0["L_w_kill"] * st0["L_pah"]
        extra = dict(lv=rng.normal(0, n["run_lv"]) + rng.normal(0, n["str_lv"], 3),
                     lt=(rng.normal(0, n["run_lt"]) + rng.normal(0, n["str_lt"], 3)
                         + rng.normal(0, 1.0) * n["lt_cliff"] * cliff),
                     ln=rng.normal(0, n["run_ln"]) + rng.normal(0, n["str_ln"], 3))
        gt, st = self._forest(xs, extra=extra, stripe=np.arange(3), season=self.runs_since_clean)
        t_read = INSITU_FRAC * tg
        H_true = np.stack([G.height(st, t) for t in t_read], axis=1)             # (3, 4)
        # in-situ camera: per-reading noise, a scale error per run, the edge effect per stripe
        edge = np.exp(rng.normal(0.0, n["cam_edge"], 3))[:, None]
        scale = 1.0 + rng.normal(0.0, n["cam_scale"])
        H_cam = H_true * edge * scale
        H_obs = np.clip(H_cam + rng.normal(0.0, 1.0, H_cam.shape) * NZ.camera_sigma(H_cam, n), 0.0, None)
        sig_H = NZ.camera_sigma(H_cam, n) + n["cam_edge"] * H_true
        if f == "final":
            H_fin = H_true[:, -1]
            s = np.sqrt(n["opt_um"] ** 2 + (n["opt_rel"] * H_fin) ** 2)
            H_obs = np.full((3, 4), np.nan)
            H_obs[:, -1] = np.clip(H_fin + rng.normal(0.0, 1.0, 3) * s, 0.0, None)
            sig_H = np.full((3, 4), np.nan)
            sig_H[:, -1] = s
        # termination seen in situ
        term = st["t_c"] < tg
        rate_end = st["v0"] * st["g_crowd"] * ph.live_fraction(np.minimum(st["t_c"], tg), st["tau_v"], st["k"])
        s_t = np.sqrt(n["t_term_min"] ** 2 + (n["cam_um"] / np.maximum(rate_end, 1e-6) * 4.0) ** 2)
        t_term = np.where(term, np.clip(st["t_c"] + rng.normal(0.0, 1.0, 3) * s_t, 0.0, tg), np.nan)
        obs = dict(ok=True, t_read_min=t_read, H_um=H_obs, terminated=term.astype(bool), t_term_min=t_term)
        sig = dict(H_um=sig_H, t_term_min=np.where(term, s_t, np.nan))
        nan3 = np.full(3, np.nan)
        obs.update(rho_g_cm3=float("nan"), E_MPa=nan3.copy(), R_recovery=nan3.copy(), cyc_retention=nan3.copy(),
                   S_align=nan3.copy(), d_o_nm=nan3.copy())
        if f in ("indent", "indent_cyclic", "sem"):
            forest, pr = self._props(st, xs, H_true[:, -1], np.full(3, tg))
            ok = H_true[:, -1] >= MIN_INDENT_UM
            if stripes_mask is not None:
                ok &= np.asarray(stripes_mask, bool)
            # density: weigh the coupon (mass over the 13 x 13 mm square), volume from the measured heights
            Hm = np.maximum(H_true[:, -1], 1e-6)
            mass_mg = float(np.sum(forest["rho"] * Hm) / 3.0 * 1e-4 * n["area_cm2"] * 1e3)
            m_obs = mass_mg + rng.normal(0.0, n["bal_mg"])
            H_vol = max(float(np.nanmean(H_obs[:, -1])), 1e-3)
            rho_obs = max(m_obs, 0.0) / 1e3 / (H_vol * 1e-4 * n["area_cm2"])
            rho_true = mass_mg / 1e3 / (float(Hm.mean()) * 1e-4 * n["area_cm2"])
            obs["rho_g_cm3"] = float(rho_obs)
            sig["rho_g_cm3"] = float(NZ.density_sigma(rho_true, float(Hm.mean()), n))
            # modulus: the punch's stiffness inverted for the axial modulus with the measured height (run 6's layer)
            sE = np.minimum(NZ.modulus_rel_sigma(pr["E_col_MPa"], H_true[:, -1], self.a_mm, pr["shear_frac"], n), 2.0)
            E_obs = pr["E_z_MPa"] * np.exp(rng.normal(0.0, 1.0, 3) * sE)
            sR = NZ.recovery_sigma(H_true[:, -1], self.strain, n)
            R_obs = np.clip(pr["recovery"] + rng.normal(0.0, 1.0, 3) * sR, 0.0, 1.0)
            obs["E_MPa"] = np.where(ok, E_obs, np.nan)
            obs["R_recovery"] = np.where(ok, R_obs, np.nan)
            sig["E_MPa"] = np.where(ok, sE * pr["E_z_MPa"], np.nan)
            sig["R_recovery"] = np.where(ok, sR, np.nan)
            if f in ("indent_cyclic", "sem"):
                c = np.clip(pr["cyc_retention"] + rng.normal(0.0, n["cyc_meas"], 3), 0.0, 1.0)
                obs["cyc_retention"] = np.where(ok, c, np.nan)
                sig["cyc_retention"] = np.where(ok, n["cyc_meas"], np.nan)
            if f == "sem":
                obs["S_align"] = np.clip(forest["S"] + rng.normal(0.0, n["sem_S"], 3), 0.0, 1.0)
                obs["d_o_nm"] = forest["d_o"] * np.exp(rng.normal(0.0, n["sem_d"], 3))
                sig["S_align"] = np.full(3, n["sem_S"])
                sig["d_o_nm"] = n["sem_d"] * forest["d_o"]
        keep = NZ.MEASURED[f]
        obs["sigma"] = {k: v for k, v in sig.items() if k in keep}
        return obs

    def expected(self, recipe) -> dict:
        """Noise-free targets of the middle stripe at its growth time (scoring only; never shown to a policy)."""
        out = self.expected_batch(np.atleast_2d(as_array(recipe)))
        return {k: (v[0] if np.ndim(v) else v) for k, v in out.items()}

    def expected_batch(self, X) -> dict:
        """Noise-free targets for many recipes (n, 10) (the oracle and the scoring of models use this)."""
        X = np.atleast_2d(np.asarray(X, float))
        gt = self.__growth
        st = gt.state(X, stripe=np.ones(len(X), int), season_runs=None)
        tg = X[:, G.I_TG]
        H = G.height(st, tg)
        forest, pr = self._props(st, X, H, tg)
        E = pr["E_z_MPa"]
        R = np.clip(pr["recovery"], 1e-6, 1 - 1e-6)
        out = dict(H=H, logH=np.log(H + 1.0), H_term=G.height(st, st["t_c"]), t_c=st["t_c"], v0=st["v0"] * st["g_crowd"],
                    rho=forest["rho"], logrho=np.log(forest["rho"]), E=E, logE=np.log(E), E_z=pr["E_z_MPa"],
                    R=R, logitR=np.log(R / (1 - R)), S=forest["S"], d_o=forest["d_o"], sigma_b=pr["sigma_b_MPa"],
                    E_col=pr["E_col_MPa"],
                    cyc_retention=pr["cyc_retention"], loss_coeff=pr["loss_coeff"], forest=H >= MIN_INDENT_UM)
        out["perf"] = perf_score(out)
        return out

    def fault_prob(self, recipe) -> float:
        """A recipe that turns most of the C2H4 into tar in the preheater soots the coupon and the viewport and spoils
        the run (Plata 2009 and Meshot 2009 grew almost nothing past their tar onset): up to 25 % at full conversion
        (assumed size)."""
        x = np.atleast_2d(as_array(recipe))
        st = self.__growth.state(x, stripe=np.ones(1, int))
        return float(0.25 * ph.sig((st["a"][0] - 0.7) / 0.07))
