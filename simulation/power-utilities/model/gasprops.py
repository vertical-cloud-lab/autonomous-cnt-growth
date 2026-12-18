"""Gas properties for the heat-transfer estimates: an ideal-gas mixture of Ar, He, H2, C2H4, CH4, N2
and O2 with Cantera's mixture-averaged transport (species thermo and Lennard-Jones data from Cantera's
bundled gri30.yaml, and He from h2o2.yaml). Valid at the cell's 300 to 1300 K, where a real-gas
equation of state is not needed at 1 atm.

    from gasprops import props
    p = props(1000.0, 101325.0, {"AR": 400, "H2": 200, "C2H4": 100})  # X may be flows in sccm
"""
from __future__ import annotations

from functools import lru_cache

import cantera as ct


HE_YAML = """
name: HE
composition: {He: 1}
thermo:
  model: NASA7
  temperature-ranges: [200.0, 1000.0, 6000.0]
  data:
  - [2.5, 0.0, 0.0, 0.0, 0.0, -745.375, 0.928723974]
  - [2.5, 0.0, 0.0, 0.0, 0.0, -745.375, 0.928723974]
transport:
  model: gas
  geometry: atom
  well-depth: 10.2
  diameter: 2.576
"""


@lru_cache(maxsize=1)
def _gas() -> ct.Solution:
    want = {"AR", "H2", "C2H4", "CH4", "N2", "O2"}
    sp = [s for s in ct.Species.list_from_file("gri30.yaml") if s.name in want]
    # helium: monatomic NASA-7 thermo (cp = 5/2 R) and the standard CHEMKIN transport entry
    # (well depth 10.2 K, diameter 2.576 Angstrom; e.g., Kee et al., Sandia SAND86-8246)
    sp.append(ct.Species.from_yaml(HE_YAML))
    return ct.Solution(thermo="ideal-gas", kinetics="none", transport_model="mixture-averaged", species=sp)


def props(T: float, P: float, X: dict[str, float]) -> dict[str, float]:
    """k (W/m/K), mu (Pa s), rho (kg/m3), cp (J/kg/K), nu, alpha (m2/s), Pr at T (K), P (Pa), mole fractions X."""
    g = _gas()
    tot = sum(X.values())
    g.TPX = T, P, {k: v / tot for k, v in X.items() if v > 0}
    k, mu, rho, cp = g.thermal_conductivity, g.viscosity, g.density, g.cp_mass
    return {"k": k, "mu": mu, "rho": rho, "cp": cp, "nu": mu / rho, "alpha": k / (rho * cp),
            "Pr": mu * cp / k, "cp_mole": g.cp_mole / 1000.0, "mw": g.mean_molecular_weight}


if __name__ == "__main__":
    # spot checks against handbook values (Incropera, Table A.4; NIST webbook) at 300 K, 1 atm
    ref = {"AR": 0.0177, "H2": 0.183, "HE": 0.152, "N2": 0.0259, "C2H4": 0.0205}
    for s, kref in ref.items():
        p = props(300.0, 101325.0, {s: 1.0})
        print(f"{s:5s} k(300 K) = {p['k']:.4f} W/m/K (handbook {kref}); dev {100*(p['k']/kref-1):+.1f} %")
