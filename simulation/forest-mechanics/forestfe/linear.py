"""Small-strain linear elastic solver on Q4 meshes (axisymmetric r-z or plane strain x-z).

It shares the element formulation (shape functions, 2 x 2 Gauss points, hoop term u_r / r) with the
explicit solver in explicit.py, so agreement with the closed forms and with CalculiX's CAX8 elements
verifies that formulation before any nonlinear run. Strain vector (rr, zz, tt, gamma_rz), where tt
is the hoop strain (axisymmetric) or zero (plane strain).
"""
from __future__ import annotations

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

GP = np.array([-1.0, 1.0]) / np.sqrt(3.0)
GAUSS = np.array([(xi, eta) for eta in GP for xi in GP])  # 4 points, weight 1 each


def shape_q4(xi: float, eta: float):
    N = 0.25 * np.array([(1 - xi) * (1 - eta), (1 + xi) * (1 - eta), (1 + xi) * (1 + eta), (1 - xi) * (1 + eta)])
    dN = 0.25 * np.array([[-(1 - eta), -(1 - xi)], [(1 - eta), -(1 + xi)], [(1 + eta), (1 + xi)], [-(1 + eta), (1 - xi)]])
    return N, dN


def D_transverse_iso(E_t: float, E_z: float, G_zt: float, nu_tt: float = 0.0, nu_zt: float = 0.0,
                     axisym: bool = True) -> np.ndarray:
    """4 x 4 stiffness for (rr, zz, tt, gamma_rz). Plane of isotropy (r, theta); axis z.

    nu_zt: lateral contraction under axial stress (eps_rr = -nu_zt sigma_zz / E_z).
    Plane strain uses the same 3-D law with eps_tt = 0.
    """
    S = np.array([[1 / E_t, -nu_zt / E_z, -nu_tt / E_t],
                  [-nu_zt / E_z, 1 / E_z, -nu_zt / E_z],
                  [-nu_tt / E_t, -nu_zt / E_z, 1 / E_t]])
    C3 = np.linalg.inv(S)
    D = np.zeros((4, 4))
    D[:3, :3] = C3
    D[3, 3] = G_zt
    return D


def element_data(x: np.ndarray, conn: np.ndarray, axisym: bool):
    """Per element and Gauss point: B matrices (n_el, 4, 4, 8) and weights dV (n_el, 4)."""
    n_el = conn.shape[0]
    B = np.zeros((n_el, 4, 4, 8))
    dV = np.zeros((n_el, 4))
    xe = x[conn]  # (n_el, 4, 2)
    for g, (xi, eta) in enumerate(GAUSS):
        N, dN = shape_q4(xi, eta)
        J = np.einsum("ai,eaj->eij", dN, xe)  # (n_el, 2, 2): J[i, j] = d x_j / d xi_i
        detJ = J[:, 0, 0] * J[:, 1, 1] - J[:, 0, 1] * J[:, 1, 0]
        Jinv = np.empty_like(J)
        Jinv[:, 0, 0] = J[:, 1, 1] / detJ
        Jinv[:, 1, 1] = J[:, 0, 0] / detJ
        Jinv[:, 0, 1] = -J[:, 0, 1] / detJ
        Jinv[:, 1, 0] = -J[:, 1, 0] / detJ
        dNdx = np.einsum("eij,aj->eai", Jinv, dN)  # (n_el, 4 nodes, 2)
        r = xe[:, :, 0] @ N
        for a in range(4):
            B[:, g, 0, 2 * a] = dNdx[:, a, 0]
            B[:, g, 1, 2 * a + 1] = dNdx[:, a, 1]
            if axisym:
                B[:, g, 2, 2 * a] = N[a] / r
            B[:, g, 3, 2 * a] = dNdx[:, a, 1]
            B[:, g, 3, 2 * a + 1] = dNdx[:, a, 0]
        dV[:, g] = detJ * (2 * np.pi * r if axisym else 1.0)
    return B, dV


def assemble(x: np.ndarray, conn: np.ndarray, D, axisym: bool = True):
    """Global stiffness. D is a 4 x 4 array, or (n_el, 4, 4, 4) per element and Gauss point."""
    B, dV = element_data(x, conn, axisym)
    D = np.asarray(D)
    if D.ndim == 2:
        Ke = np.einsum("egik,ij,egjl,eg->ekl", B, D, B, dV)
    else:
        Ke = np.einsum("egik,egij,egjl,eg->ekl", B, D, B, dV)
    dofs = np.stack([2 * conn, 2 * conn + 1], axis=2).reshape(conn.shape[0], 8)
    rows = np.repeat(dofs, 8, axis=1).ravel()
    cols = np.tile(dofs, (1, 8)).ravel()
    n = 2 * x.shape[0]
    K = sp.coo_matrix((Ke.ravel(), (rows, cols)), shape=(n, n)).tocsr()
    return K, B, dV


def solve(K, n_dof: int, fixed: dict, f_ext: np.ndarray | None = None):
    """Solve K u = f with prescribed displacements {dof: value}. Returns (u, reactions)."""
    fixed_dofs = np.array(sorted(fixed))
    vals = np.array([fixed[d] for d in fixed_dofs])
    free = np.setdiff1d(np.arange(n_dof), fixed_dofs)
    u = np.zeros(n_dof)
    u[fixed_dofs] = vals
    f = np.zeros(n_dof) if f_ext is None else f_ext.copy()
    rhs = f[free] - K[free][:, fixed_dofs] @ vals
    Kff = K[free][:, free].tocsc()
    u[free] = spla.spsolve(Kff, rhs)
    reac = K @ u - f
    return u, reac


def punch_problem(mesh, D, delta: float, bonded: bool = False, sets=("punch",)):
    """Rigid flat punch: top nodes in the punch set move down by delta; the base is clamped.

    bonded=False: frictionless punch (u_r free under it); True: no slip (u_r = 0).
    Returns the punch force (N, positive in compression) and the displacement field.
    """
    x = mesh.x
    n_dof = 2 * x.shape[0]
    K, B, dV = assemble(x, mesh.conn, D, mesh.axisym)
    fixed = {}
    for n in mesh.sets["bottom"]:
        fixed[2 * n] = 0.0
        fixed[2 * n + 1] = 0.0
    if mesh.axisym:
        for n in mesh.sets["axis"]:
            fixed[2 * n] = 0.0
    punch = np.concatenate([mesh.sets[s] for s in sets])
    for n in punch:
        fixed[2 * n + 1] = -delta
        if bonded:
            fixed[2 * n] = 0.0
    u, reac = solve(K, n_dof, fixed)
    F = -reac[2 * punch + 1].sum()
    F_base = reac[2 * mesh.sets["bottom"] + 1].sum()
    return F, u, F_base


def rigid_indenter_problem(mesh, D, delta: float, surface, max_iter: int = 60):
    """Frictionless rigid indenter on the top surface by an active-set iteration (small strain).

    surface(r) is the indenter's lower surface height above its tip; the tip sits delta below the
    undeformed top. A top node is in contact when it would otherwise penetrate; it is released
    when its contact force turns tensile. Returns (force, contact radius, u).
    """
    x = mesh.x
    n_dof = 2 * x.shape[0]
    K, B, dV = assemble(x, mesh.conn, D, mesh.axisym)
    top = mesh.sets["top"]
    order = np.argsort(x[top, 0])
    top = top[order]
    gap0 = surface(x[top, 0]) - delta  # prescribed u_z if in contact (negative = down)
    active = np.zeros(len(top), bool)
    active[0] = True  # the node on the axis touches first
    base = {}
    for n in mesh.sets["bottom"]:
        base[2 * n] = 0.0
        base[2 * n + 1] = 0.0
    if mesh.axisym:
        for n in mesh.sets["axis"]:
            base[2 * n] = 0.0
    for _ in range(max_iter):
        fixed = dict(base)
        for k in np.where(active)[0]:
            fixed[2 * top[k] + 1] = gap0[k]
        u, reac = solve(K, n_dof, fixed)
        fc = reac[2 * top + 1]           # reaction on contact nodes (negative = pushes down)
        uz = u[2 * top + 1]
        new = active.copy()
        new[active & (fc > 0)] = False   # tensile contact force: release
        cand = np.isfinite(gap0)
        new[~active & cand & (uz > np.where(cand, gap0, 0.0) + 1e-12 * abs(delta))] = True  # penetration: add
        if (new == active).all():
            break
        active = new
    F = -fc[active].sum()
    a_c = x[top[active], 0].max() if active.any() else 0.0
    return F, a_c, u
