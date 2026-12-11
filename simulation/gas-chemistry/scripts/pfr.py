"""Plug flow along the preheater tube with wall heat exchange, then the substrate zone (Cantera).

The gas is followed as a Lagrangian parcel at constant pressure (1 atm). Its temperature is not imposed:
it exchanges heat with the tube wall at the local wall temperature T_w(s) through h = Nu k / D (laminar
tube flow; Nu = 3.66 for fully developed flow at constant wall temperature, higher with buoyancy-driven
secondary flow, so Nu is a bracketed input), and the endothermic pyrolysis cools it. Composition, mean
molar mass and so the velocity u(s) = mdot / (rho A) follow from the chemistry.

Numerics: the tube is cut into segments of length ds; in each, the wall temperature is held at its value at
the segment's middle, the heat-transfer coefficient and wall area are refreshed, and Cantera's CVODES
integrates the parcel over dt = ds / u. The convergence study (convergence.py) halves ds and the solver
tolerances until the outputs change by less than 1 %.

sccm here means cm3/min at 0 C and 1 atm, the convention of design/growth/analysis/sizing.py. Alicat's
default standard is 25 C, which would make the molar flow 8.4 % lower and every residence time 9 % longer;
this is carried as an uncertainty until the MFCs' setting is known.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field

import cantera as ct
import numpy as np

import geometry as G

P_ATM = ct.one_atm
T_STD = 273.15


def molar_flow_kmol_s(sccm: float, t_std: float = T_STD) -> float:
    return sccm * 1e-6 / 60.0 * P_ATM / (ct.gas_constant * t_std)


@dataclass
class Track:
    s_mm: list = field(default_factory=list)
    t_s: list = field(default_factory=list)
    T_K: list = field(default_factory=list)
    Tw_K: list = field(default_factory=list)
    u_m_s: list = field(default_factory=list)
    X: list = field(default_factory=list)

    def add(self, s, t, T, Tw, u, X):
        self.s_mm.append(s)
        self.t_s.append(t)
        self.T_K.append(T)
        self.Tw_K.append(Tw)
        self.u_m_s.append(u)
        self.X.append(np.array(X, copy=True))

    def arrays(self):
        return {k: np.array(v) for k, v in self.__dict__.items()}


class Model:
    """One mechanism, reused across cases (loading AramcoMech takes seconds)."""

    def __init__(self, mech_yaml: str, rtol: float = 1e-9, atol: float = 1e-20, precondition: bool = True):
        self.mech = mech_yaml
        self.gas = ct.Solution(mech_yaml)
        self.env_gas = ct.Solution(mech_yaml)
        self.rtol, self.atol = rtol, atol
        self.precondition = precondition
        self._kgas = None
        if self.gas.transport_model in ("none", None, ""):
            # A mechanism without transport data (the Norinaga 2005 DETCHEM file): the film conductivity
            # for the wall heat-transfer coefficient comes from CRECK's transport data for the species
            # the two mechanisms share (C1-C6 and H2, Ar, N2: more than 99 % of the gas by mole).
            import mechanisms as _M
            self._kgas = ct.Solution(str(_M.yaml_path("creck")))
            self._kmap = [(i, self._kgas.species_index(n)) for i, n in enumerate(self.gas.species_names)
                          if n in self._kgas.species_names]

    def surrogate_conductivity(self, T: float, P: float, X) -> float:
        """Mixture-averaged thermal conductivity, W/m/K, from CRECK's transport data (shared species)."""
        x = np.zeros(self._kgas.n_species)
        for i, j in self._kmap:
            x[j] += X[i]
        self._kgas.TPX = T, P, x / x.sum()
        return self._kgas.thermal_conductivity

    def _net(self, reactors):
        """ReactorNet with the sparse adaptive preconditioner (GMRES): 6x faster on AramcoMech 3.0 with
        the same answer to 5 significant figures (checked 2026-12-11)."""
        net = ct.ReactorNet(reactors)
        net.rtol, net.atol = self.rtol, self.atol
        if self.precondition:
            net.preconditioner = ct.AdaptivePreconditioner()
            net.derivative_settings = {"skip-third-bodies": True, "skip-falloff": True}
        return net

    def idx(self, name: str) -> int:
        return self.gas.species_index(name)

    # ------------------------------------------------------------------ preheater tube
    def tube(self, X0: dict | str, sccm: float, wall_c, nu: float = 3.66, ds_mm: float = 1.0,
             s0: float = 0.0, s1: float = G.S_OUT, T_in_K: float = 298.15, record_mm: float = 5.0,
             t_std: float = T_STD, area_m2: float = G.AREA_M2, d_m: float = G.TUBE_ID_MM * 1e-3,
             energy: bool = True, P: float = P_ATM):
        """March from s0 to s1 (mm). wall_c(s) gives the wall temperature in C. Returns (Track, final state).

        energy=False imposes the gas temperature equal to the wall temperature (an upper bound on heating).
        """
        gas, env = self.gas, self.env_gas
        gas.TPX = T_in_K, P, X0
        mdot = molar_flow_kmol_s(sccm, t_std) * gas.mean_molecular_weight      # kg/s (sccm at 1 atm)
        r = ct.IdealGasConstPressureMoleReactor(gas, energy="on" if energy else "off", clone=False)
        r.volume = 1e-6
        env.TP = T_in_K, P
        res = ct.Reservoir(env, clone=False)
        w = ct.Wall(r, res, A=r.volume * 4.0 / d_m, U=0.0)
        net = self._net([r])
        tr = Track()
        s, t = s0, 0.0
        nseg = int(np.ceil((s1 - s0) / ds_mm - 1e-9))
        rec_every = max(1, int(round(record_mm / ds_mm)))
        u = mdot / (gas.density * area_m2)
        tr.add(s, t, gas.T, wall_c(s) + 273.15, u, gas.X)
        for i in range(nseg):
            ds = min(ds_mm, s1 - s)
            sm = s + 0.5 * ds
            tw = wall_c(sm) + 273.15
            if not energy:
                gas.TPX = tw, P, gas.X
                r.syncState()
            # heat transfer coefficient at the film temperature (mixture-averaged conductivity);
            # not needed when the gas temperature is imposed
            if energy:
                Tg, Yg = gas.T, gas.Y
                if self._kgas is None:
                    gas.TP = 0.5 * (Tg + tw), P
                    k = gas.thermal_conductivity
                    gas.TPY = Tg, P, Yg
                else:
                    k = self.surrogate_conductivity(0.5 * (Tg + tw), P, gas.X)
            else:
                k = 0.0
            env.TP = tw, P
            res.syncState()
            w.area = r.volume * 4.0 / d_m
            w.heat_transfer_coeff = nu * k / d_m if energy else 0.0
            u = mdot / (gas.density * area_m2)
            dt = ds * 1e-3 / u
            net.reinitialize()
            net.advance(net.time + dt)
            s += ds
            t += dt
            if (i + 1) % rec_every == 0 or i == nseg - 1:
                tr.add(s, t, gas.T, tw, mdot / (gas.density * area_m2), gas.X)
        return tr, (gas.T, gas.X.copy())

    # ------------------------------------------------------------------ substrate zone
    def isothermal(self, T_K: float, X0, tau_s: float, n_out: int = 20, P: float = P_ATM):
        """Constant T and P batch (the gas held at the substrate temperature for tau_s)."""
        gas = self.gas
        gas.TPX = T_K, P, X0
        r = ct.IdealGasConstPressureMoleReactor(gas, energy="off", clone=False)
        net = self._net([r])
        ts = np.linspace(0, tau_s, n_out + 1)
        out = [gas.X.copy()]
        for tt in ts[1:]:
            net.advance(tt)
            out.append(gas.X.copy())
        return ts, np.array(out)


def run_case(model: Model, X0, sccm, t_pre_c, t_sub_c, bracket="nominal", nu=3.66, ds_mm=1.0,
             tau_sub_s=0.2, t_std=T_STD, wall_fn=None):
    """Preheater tube, then the substrate zone. Returns a dict with the tube track and the catalyst gas."""
    import profiles as P
    t0 = time.time()
    wf = wall_fn if wall_fn is not None else (lambda s: P.wall_c(s, t_pre_c, bracket))
    tr, (T_out, X_out) = model.tube(X0, sccm, wf, nu=nu, ds_mm=ds_mm, t_std=t_std)
    ts, Xs = model.isothermal(t_sub_c + 273.15, X_out, tau_sub_s)
    return {"track": tr.arrays(), "T_out_K": T_out, "X_out": X_out, "X_cat": Xs[-1],
            "t_sub": ts, "X_sub": Xs, "cpu_s": time.time() - t0}
