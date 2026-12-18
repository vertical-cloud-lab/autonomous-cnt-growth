"""Closed-form solutions used as known answers (simulation skill, rule 5).

Units are SI throughout (Pa, m, N) unless a name says otherwise.

Sources
- Sneddon, I. N. (1965) Int. J. Eng. Sci. 3, 47, doi:10.1016/0020-7225(65)90019-4: rigid flat punch
  and sphere on an isotropic elastic half-space, P = 2 a E* delta (punch).
- Johnson, K. L. (1985) Contact Mechanics, Cambridge University Press, sections 3.8 (punch)
  and 4.2 (Hertz sphere): P = (4/3) E* R^1/2 delta^3/2, a = (R delta)^1/2.
- Delafargue, A. and Ulm, F.-J. (2004) Int. J. Solids Struct. 41, 7351,
  doi:10.1016/j.ijsolstr.2004.06.019: indentation modulus M3 of a transversely isotropic solid
  indented along its axis of symmetry (exact for that direction; reduces to E/(1-nu^2) when
  isotropic, checked in test_analytic below).
- Pasternak (two-parameter) foundation: a layer of height H on a rigid base with axial stiffness
  E_z/H per unit area and shear transfer G H (Kerr, A. D. (1964) J. Appl. Mech. 31, 491,
  doi:10.1115/1.3629667). Outside a rigid circular punch the deflection decays as K0(r/l),
  l = H sqrt(G/E_z), which gives the punch stiffness in punch_stiffness_pasternak.
- Timoshenko, S. (1925) J. Opt. Soc. Am. 11, 233, doi:10.1364/JOSA.11.000233: curvature of a
  bimetal strip from a mismatch strain.
- Composite (transformed-section) beam bending stiffness: any mechanics-of-materials text.
"""
from __future__ import annotations

import numpy as np
from scipy.special import k0, k1


def e_star(E: float, nu: float) -> float:
    """Plane-strain modulus E/(1-nu^2) of an isotropic solid."""
    return E / (1.0 - nu ** 2)


def sneddon_flat_punch_force(a: float, delta: float, E: float, nu: float) -> float:
    """Force on a rigid frictionless flat punch of radius a pressed delta into an isotropic half-space."""
    return 2.0 * a * e_star(E, nu) * delta


def hertz_sphere_force(R: float, delta: float, E: float, nu: float) -> float:
    """Force on a rigid frictionless sphere of radius R pressed delta into an isotropic half-space."""
    return 4.0 / 3.0 * e_star(E, nu) * np.sqrt(R) * delta ** 1.5


def transverse_iso_C(E_t: float, E_z: float, G_zt: float, nu_tt: float = 0.0, nu_zt: float = 0.0):
    """Stiffness constants (C11, C12, C13, C33, C44) of a transversely isotropic solid, axis 3 = z.

    E_t: modulus in the plane of isotropy (r, theta); E_z: along the axis (the nanotubes);
    G_zt: shear modulus between the axis and the plane; nu_tt: in-plane Poisson ratio;
    nu_zt: contraction in the plane under axial stress (nu_tz = nu_zt E_t / E_z).
    """
    nu_tz = nu_zt * E_t / E_z
    S = np.zeros((3, 3))
    S[0, 0] = S[1, 1] = 1.0 / E_t
    S[2, 2] = 1.0 / E_z
    S[0, 1] = S[1, 0] = -nu_tt / E_t
    S[0, 2] = S[2, 0] = -nu_tz / E_t  # = -nu_zt / E_z
    S[1, 2] = S[2, 1] = -nu_tz / E_t
    C = np.linalg.inv(S)
    return C[0, 0], C[0, 1], C[0, 2], C[2, 2], G_zt


def indentation_modulus_M3(E_t: float, E_z: float, G_zt: float, nu_tt: float = 0.0, nu_zt: float = 0.0) -> float:
    """Delafargue and Ulm (2004) indentation modulus for indentation along the symmetry axis."""
    C11, _C12, C13, C33, C44 = transverse_iso_C(E_t, E_z, G_zt, nu_tt, nu_zt)
    return 2.0 * np.sqrt((C11 * C33 - C13 ** 2) / C11 / (1.0 / C44 + 2.0 / (np.sqrt(C11 * C33) + C13)))


def flat_punch_force_aniso(a: float, delta: float, E_t: float, E_z: float, G_zt: float,
                           nu_tt: float = 0.0, nu_zt: float = 0.0) -> float:
    """Flat punch on a transversely isotropic half-space, punch along the axis: P = 2 a M3 delta."""
    return 2.0 * a * indentation_modulus_M3(E_t, E_z, G_zt, nu_tt, nu_zt) * delta


def shear_lag_length(H: float, E_z: float, G_zt: float) -> float:
    """Decay length l = H sqrt(G/E_z) of the Pasternak layer (H = layer height)."""
    return H * np.sqrt(G_zt / E_z)


def punch_stiffness_pasternak(a: float, H: float, E_z: float, G_zt: float) -> float:
    """Stiffness of a rigid circular punch (radius a) on a Pasternak layer of height H on a rigid base.

    k = pi a^2 E_z / H  +  2 pi a sqrt(G E_z) K1(a/l) / K0(a/l): the column under the punch plus the
    shear drag of the surrounding forest. Valid when the layer is thin compared with the punch's
    stress field in the axial direction (a or l comparable to H or larger); the finite-element runs
    measure where it holds.
    """
    ell = shear_lag_length(H, E_z, G_zt)
    x = a / ell
    return np.pi * a ** 2 * E_z / H + 2.0 * np.pi * a * np.sqrt(G_zt * E_z) * k1(x) / k0(x)


def column_stiffness(a: float, H: float, E_z: float) -> float:
    """Stiffness of a cylinder of radius a and height H in uniaxial stress with no lateral coupling."""
    return np.pi * a ** 2 * E_z / H


def composite_EI(layers) -> float:
    """Bending stiffness per unit width of perfectly bonded layers [(E, t), ...], bottom to top."""
    z0, EA, EAz = 0.0, 0.0, 0.0
    spans = []
    for E, t in layers:
        spans.append((E, t, z0 + t / 2))
        EA += E * t
        EAz += E * t * (z0 + t / 2)
        z0 += t
    zn = EAz / EA
    return sum(E * (t ** 3 / 12 + t * (zc - zn) ** 2) for E, t, zc in spans)


def timoshenko_bimetal_curvature(E1: float, t1: float, E2: float, t2: float, mismatch: float) -> float:
    """Curvature (1/m) of a free two-layer strip with a mismatch strain (layer 2 minus layer 1).

    Timoshenko (1925), for layers of equal width; plane stress (use E/(1-nu) for a wide plate).
    """
    m = t1 / t2
    n = E1 / E2
    h = t1 + t2
    return 6.0 * mismatch * (1 + m) ** 2 / (h * (3 * (1 + m) ** 2 + (1 + m * n) * (m ** 2 + 1.0 / (m * n))))


def four_point_bend_midspan_stiffness(EI_total: float, L: float, L_inner: float) -> float:
    """Load-point force (total of both noses) per midspan deflection, symmetric four-point bending.

    Support span L, loading-nose span L_inner, so each nose sits a = (L - L_inner)/2 from its support.
    Midspan deflection d = F a (3 L^2 - 4 a^2) / (48 EI) with F the total force (two noses of F/2).
    """
    a = (L - L_inner) / 2.0
    return 48.0 * EI_total / (a * (3 * L ** 2 - 4 * a ** 2))


def three_point_bend_stiffness(EI_total: float, L: float) -> float:
    """Midspan force per midspan deflection of a simply supported beam (span L)."""
    return 48.0 * EI_total / L ** 3


def test_analytic() -> dict:
    """Self-checks: the anisotropic formulas reduce to the isotropic ones."""
    E, nu = 10e6, 0.3
    G = E / (2 * (1 + nu))
    M = indentation_modulus_M3(E, E, G, nu, nu)
    out = {"M3_isotropic_over_Estar": M / e_star(E, nu)}
    assert abs(out["M3_isotropic_over_Estar"] - 1) < 1e-12
    # Timoshenko with identical layers and no mismatch gives zero; with equal E and t: 3*eps/(2h)
    k = timoshenko_bimetal_curvature(1.0, 1.0, 1.0, 1.0, 1e-3)
    out["bimetal_equal_layers_k_times_h_over_eps"] = k * 2.0 / 1e-3
    assert abs(out["bimetal_equal_layers_k_times_h_over_eps"] - 1.5) < 1e-12
    # Pasternak punch: large a/l approaches the column plus the perimeter term
    a, H, Ez, Gz = 1e-3, 1e-3, 1e7, 1e5
    ratio = punch_stiffness_pasternak(a, H, Ez, Gz) / column_stiffness(a, H, Ez)
    ell = shear_lag_length(H, Ez, Gz)
    out["pasternak_ratio_a_over_l_10"] = ratio
    assert abs(ratio - (1 + 2 * ell / a * k1(a / ell) / k0(a / ell))) < 1e-12
    return out


if __name__ == "__main__":
    print(test_analytic())
