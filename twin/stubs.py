"""Stand-ins so the engine runs end to end before twin children 2 (truth) and 4 (policies) land.

``StubTruth`` wraps the campaign run's virtual lab (simulation/campaign/virtual_lab.py: growth curve, density,
modulus, recovery and their heteroscedastic noise) behind the INTERFACES.md section 2 call. Two changes from
``virtual_lab.Lab``: the facility has already drawn the deposited film (Fe, Al2O3) and the faults, so the stub turns
off the lab's own film scatter and fault draw; and the cyclic retention is a PLACEHOLDER (a function of the recovery)
until child 2's forest-mechanics truth lands.

``RandomPolicy``, ``FixedPolicy`` and ``CyclePolicy`` are placeholders for child 4's policies.
"""
from __future__ import annotations

import math

import numpy as np

from twin import INTERFACES_VERSION
from twin import recipe as RC

V = RC.V
INTERFACES = "0.2"
assert INTERFACES == INTERFACES_VERSION, (INTERFACES, INTERFACES_VERSION)

MEASURED = {
    "insitu": {"H_um", "terminated", "t_term_min"},
    "final": {"H_um"},
    "indent": {"H_um", "terminated", "t_term_min", "rho_g_cm3", "E_MPa", "R_recovery"},
    "indent_cyclic": {"H_um", "terminated", "t_term_min", "rho_g_cm3", "E_MPa", "R_recovery", "cyc_retention"},
    "sem": {"H_um", "terminated", "t_term_min", "rho_g_cm3", "E_MPa", "R_recovery", "cyc_retention", "S_align",
            "d_o_nm"},
}


class StubTruth:
    """INTERFACES.md section 2 on top of virtual_lab.Lab (placeholder for child 2)."""

    def __init__(self, noise: dict | None = None):
        n = dict(dFe=0.0, dAl=0.0, p_fault=0.0)
        n.update(noise or {})
        self.lab = V.Lab(seed=0, noise=n)
        self.truth = self.lab.truth

    def sample(self, recipe, rng, fidelity="indent", stripes=None):
        x = RC.as_array(recipe)[None, :]
        self.lab.rng = rng
        f = fidelity if fidelity in MEASURED else "indent"
        ind = np.ones((1, V.N_STRIPES), bool) if f in ("indent", "indent_cyclic", "sem") else np.zeros((1, 3), bool)
        sem = np.array([f == "sem"])
        rec = self.lab.run(x, indent=ind, sem=sem)[0]
        nan3 = np.full(3, np.nan)
        H = rec["H_obs"]
        cam = self.lab.n["cam_um"]
        grow_last = H[:, 3] - H[:, 2]
        term = (grow_last < 2.5 * cam * math.sqrt(2)) & (H[:, 3] > 5.0)
        t_read = rec["t_read"]
        t_term = np.where(term, t_read[2], np.nan)
        rho = rec["rho_obs"]
        E, R = rec["E_obs"], rec["R_obs"]
        cyc = np.clip(0.5 + 0.45 * R + rng.normal(0, 0.03, 3), 0.0, 1.0)      # PLACEHOLDER
        S = nan3.copy()
        d = nan3.copy()
        if "sem_S" in rec:
            S[1], d[1] = rec["sem_S"], rec["sem_d"]
        obs = dict(ok=True, t_read_min=t_read, H_um=H, terminated=term, t_term_min=t_term, rho_g_cm3=rho,
                   S_align=S, d_o_nm=d, E_MPa=E, R_recovery=R, cyc_retention=cyc)
        sig = dict(H_um=np.sqrt(cam ** 2 + (self.lab.n["cam_scale"] * H) ** 2),
                   rho_g_cm3=self.lab.n["rho_meas"] * rho,
                   E_MPa=math.hypot(self.lab.n["E_meas"], self.lab.n["E_forest"]) * E,
                   R_recovery=np.full(3, self.lab.n["R_meas"]), cyc_retention=np.full(3, 0.03),
                   S_align=np.full(3, self.lab.n["sem_S"]), d_o_nm=self.lab.n["sem_d"] * d)
        keep = MEASURED[f]
        for k in list(obs):
            if k in ("ok", "t_read_min"):
                continue
            if k not in keep:
                obs[k] = np.full(np.shape(obs[k]), np.nan) if np.ndim(obs[k]) else float("nan")
        obs["sigma"] = {k: v for k, v in sig.items() if k in keep}
        return obs

    def expected(self, recipe):
        return {k: np.asarray(v)[0] for k, v in self.truth.targets(RC.as_array(recipe)[None, :]).items()}

    def fault_prob(self, recipe):
        return 0.0


class RandomPolicy:
    """Uniform random recipes in the unit cube (placeholder for child 4)."""
    INTERFACES = "0.2"

    def __init__(self, fidelity="indent", p_insitu=0.0):
        self.fidelity, self.p_insitu = fidelity, p_insitu

    def propose(self, history, budget, rng):
        n = budget["n"]
        U = rng.random((n, RC.D))
        X = RC.from_unit(U)
        out = []
        alt = "insitu" if "insitu" in budget.get("fidelities", ["insitu"]) else "final"   # conventional: final
        for x in X:
            f = alt if rng.random() < self.p_insitu else self.fidelity
            out.append(dict(recipe=x, fidelity=f, tag="random"))
        return out


class FixedPolicy:
    """One recipe over and over (the operations model's case: BYU's baseline at 10 min growth)."""
    INTERFACES = "0.2"

    def __init__(self, recipe=None, fidelity="indent"):
        x = V.byu_baseline()[0].copy() if recipe is None else RC.as_array(recipe)
        if recipe is None:
            x[RC.I_TG] = 10.0
        self.x, self.fidelity = x, fidelity

    def propose(self, history, budget, rng):
        return [dict(recipe=self.x.copy(), fidelity=self.fidelity, tag="fixed") for _ in range(budget["n"])]
