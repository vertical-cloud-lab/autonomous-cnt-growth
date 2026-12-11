"""A small 3-D finite-element code for frames with plates, written for Run 4 (structural FEA of the growth bench).

Elements (SI units throughout: m, N, kg, Pa, s):
  - beam:   3-D Timoshenko beam, 2 nodes x 6 DOF, exact shear correction (Przemieniecki), consistent mass
            with rotary inertia of torsion;
  - shell:  flat 4-node shell = bilinear plane-stress membrane (2 x 2 Gauss) + MITC4 Reissner-Mindlin plate
            (Bathe and Dvorkin 1986; assumed covariant transverse shear tied at the edge midpoints) + a small
            drilling stiffness; lumped mass with rotary inertia;
  - spring: zero-length 6-DOF spring between two nodes, stiffnesses given in a local or the global frame;
  - mass:   point mass with a full 3 x 3 inertia tensor at a node;
  - rigid links: slave node follows a master node (u_s = u_m + theta_m x r, theta_s = theta_m), all six or
            only the translational DOFs, imposed by a transformation u = T q (no penalty numbers).
DOF order per node: ux, uy, uz, rx, ry, rz.

Every element is checked against a closed-form answer in validate.py (cantilever, simply supported beam
modes, Timoshenko-Woinowsky-Krieger plates, a semi-rigid portal) before the bench model uses it.
"""
from __future__ import annotations

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from scipy.linalg import eigh


# --------------------------------------------------------------------------------------- materials, sections
class Material:
    def __init__(self, E, nu, rho, name=""):
        self.E, self.nu, self.rho, self.name = E, nu, rho, name
        self.G = E / (2 * (1 + nu))


class BeamSection:
    """A, Iy, Iz (about the local y and z axes), J (St. Venant), shear areas Asy, Asz (None: no shear
    deformation), c_y, c_z: distance to the extreme fiber for the bending stress."""
    def __init__(self, A, Iy, Iz, J, Asy=None, Asz=None, c_y=None, c_z=None, name=""):
        self.A, self.Iy, self.Iz, self.J = A, Iy, Iz, J
        self.Asy, self.Asz = Asy, Asz
        self.c_y, self.c_z, self.name = c_y, c_z, name


def rect_section(b, h, name=""):
    """Solid rectangle b (local y) x h (local z)."""
    A = b * h
    a, c = max(b, h) / 2, min(b, h) / 2
    J = a * c ** 3 * (16 / 3 - 3.36 * c / a * (1 - c ** 4 / (12 * a ** 4)))   # Roark, Table 10.7 case 4
    return BeamSection(A, b * h ** 3 / 12, h * b ** 3 / 12, J, 5 / 6 * A, 5 / 6 * A, c_y=b / 2, c_z=h / 2, name=name)


def circ_section(d, name=""):
    A = np.pi * d ** 2 / 4
    I = np.pi * d ** 4 / 64
    return BeamSection(A, I, I, 2 * I, 0.9 * A, 0.9 * A, c_y=d / 2, c_z=d / 2, name=name)


def tube_section(do, di, name=""):
    A = np.pi * (do ** 2 - di ** 2) / 4
    I = np.pi * (do ** 4 - di ** 4) / 64
    return BeamSection(A, I, I, 2 * I, 0.5 * A, 0.5 * A, c_y=do / 2, c_z=do / 2, name=name)


# --------------------------------------------------------------------------------------- the model
class Model:
    def __init__(self):
        self.X = []                 # node coordinates
        self.beams = []             # (n1, n2, mat, sec, vref, tag)
        self.shells = []            # (n1..n4, mat, t, tag)
        self.springs = []           # (n1, n2 or None (ground), k6 (6,), R (3x3) or None, tag)
        self.masses = []            # (n, m, Icom (3x3), tag)
        self.links = []             # (slave, master, dofs ('all' or 'trans'))
        self.fixed = {}             # node -> list of fixed DOF indices (0..5)
        self.node_tags = {}

    # ---- nodes
    def node(self, x, y, z, tag=None):
        self.X.append((float(x), float(y), float(z)))
        i = len(self.X) - 1
        if tag:
            self.node_tags[tag] = i
        return i

    @property
    def nn(self):
        return len(self.X)

    # ---- elements
    def beam(self, n1, n2, mat, sec, vref=(0, 0, 1), tag=""):
        self.beams.append((n1, n2, mat, sec, np.asarray(vref, float), tag))

    def shell(self, n1, n2, n3, n4, mat, t, tag=""):
        self.shells.append((n1, n2, n3, n4, mat, t, tag))

    def spring(self, n1, n2, k6, R=None, tag=""):
        self.springs.append((n1, n2, np.asarray(k6, float), None if R is None else np.asarray(R, float), tag))

    def mass(self, n, m, I=None, tag=""):
        self.masses.append((n, float(m), np.zeros((3, 3)) if I is None else np.asarray(I, float), tag))

    def link(self, slave, master, dofs="all"):
        self.links.append((slave, master, dofs))

    def fix(self, n, dofs=(0, 1, 2, 3, 4, 5)):
        self.fixed.setdefault(n, [])
        self.fixed[n] = sorted(set(self.fixed[n]) | set(dofs))

    # ---- assembly
    def assemble(self, with_mass=True):
        X = np.asarray(self.X)
        nd = 6 * self.nn
        rows, cols, kv, mv = [], [], [], []

        def add(dofs, ke, me=None):
            dofs = np.asarray(dofs)
            r = np.repeat(dofs, len(dofs))
            c = np.tile(dofs, len(dofs))
            rows.append(r)
            cols.append(c)
            kv.append(ke.ravel())
            mv.append((np.zeros_like(ke) if me is None else me).ravel())

        for (n1, n2, mat, sec, vref, _) in self.beams:
            ke, me, _T = beam_matrices(X[n1], X[n2], mat, sec, vref)
            add(np.r_[6 * n1:6 * n1 + 6, 6 * n2:6 * n2 + 6], ke, me if with_mass else None)
        for (a, b, c, d, mat, t, _) in self.shells:
            ke, me = shell_matrices(X[[a, b, c, d]], mat, t)
            dofs = np.concatenate([np.arange(6 * n, 6 * n + 6) for n in (a, b, c, d)])
            add(dofs, ke, me if with_mass else None)
        for (n1, n2, k6, R, _) in self.springs:
            Kl = np.diag(k6)
            if R is not None:                      # local spring axes: rows of R are the local axes
                T6 = np.zeros((6, 6))
                T6[:3, :3] = R
                T6[3:, 3:] = R
                Kl = T6.T @ Kl @ T6
            if n2 is None:
                add(np.arange(6 * n1, 6 * n1 + 6), Kl)
            else:
                ke = np.block([[Kl, -Kl], [-Kl, Kl]])
                add(np.r_[6 * n1:6 * n1 + 6, 6 * n2:6 * n2 + 6], ke)
        for (n, m, I, _) in self.masses:
            me = np.zeros((6, 6))
            me[:3, :3] = m * np.eye(3)
            me[3:, 3:] = I
            add(np.arange(6 * n, 6 * n + 6), np.zeros((6, 6)), me if with_mass else None)
        r = np.concatenate(rows)
        c = np.concatenate(cols)
        K = sp.coo_matrix((np.concatenate(kv), (r, c)), shape=(nd, nd)).tocsr()
        M = sp.coo_matrix((np.concatenate(mv), (r, c)), shape=(nd, nd)).tocsr()
        return K, M

    def transformation(self):
        """u = T q: rigid links (slave DOFs from master DOFs) and fixed DOFs removed. Returns T (sparse) and
        the map from full DOFs to free columns."""
        X = np.asarray(self.X)
        nd = 6 * self.nn
        slave_of = {}
        for s, m, dofs in self.links:
            if s in slave_of:
                raise ValueError(f"node {s} is a slave twice")
            slave_of[s] = (m, dofs)
        for s, (m, _) in slave_of.items():
            if m in slave_of:
                raise ValueError(f"master {m} of {s} is itself a slave (chain links through one master)")
        fixed = set()
        for n, dl in self.fixed.items():
            for d in dl:
                fixed.add(6 * n + d)
        indep = []
        for n in range(self.nn):
            sd = slave_of.get(n)
            for d in range(6):
                g = 6 * n + d
                if sd is not None and (sd[1] == "all" or d < 3):
                    continue
                if g in fixed:
                    continue
                indep.append(g)
        col = {g: i for i, g in enumerate(indep)}
        rows, cols, vals = [], [], []
        for g in indep:
            rows.append(g); cols.append(col[g]); vals.append(1.0)
        for s, (m, dofs) in slave_of.items():
            r = X[s] - X[m]
            # u_s = u_m + theta_m x r  ->  [u_s] = [I, -skew(r)] [u_m; theta_m]
            S = np.array([[0, -r[2], r[1]], [r[2], 0, -r[0]], [-r[1], r[0], 0]])
            A = np.hstack([np.eye(3), -S])
            nd_s = 6 if dofs == "all" else 3
            for i in range(nd_s):
                row = 6 * s + i
                coef = A[i] if i < 3 else np.r_[np.zeros(3), np.eye(3)[i - 3]]
                for j in range(6):
                    if abs(coef[j]) < 1e-15:
                        continue
                    gm = 6 * m + j
                    if gm in col:
                        rows.append(row); cols.append(col[gm]); vals.append(coef[j])
        T = sp.coo_matrix((vals, (rows, cols)), shape=(nd, len(indep))).tocsr()
        return T, indep

    def _signature(self):
        return (self.nn, len(self.beams), len(self.shells), len(self.springs), len(self.masses), len(self.links),
                sum(len(v) for v in self.fixed.values()))

    def system(self):
        """K, M, T and the reduced stiffness, assembled once per model state (cached until an item is added)."""
        sig = self._signature()
        c = getattr(self, "_cache", None)
        if c is None or c["sig"] != sig:
            K, M = self.assemble()
            T, _ = self.transformation()
            Kr = (T.T @ K @ T).tocsc()
            c = self._cache = dict(sig=sig, K=K, M=M, T=T, Kr=Kr, lu=None)
        return c

    def solve_static(self, F):
        c = self.system()
        if c["lu"] is None:
            c["lu"] = spla.splu(c["Kr"])
        q = c["lu"].solve(c["T"].T @ F)
        return c["T"] @ q

    def modes(self, n=20, sigma=-1.0):
        c = self.system()
        K, M, T, Kr = c["K"], c["M"], c["T"], c["Kr"]
        Mr = (T.T @ M @ T).tocsc()
        nfree = Kr.shape[0]
        if nfree <= 1500:
            w2, V = eigh(Kr.toarray(), Mr.toarray())
            w2, V = w2[:n], V[:, :n]
        else:
            w2, V = spla.eigsh(Kr, k=n, M=Mr, sigma=sigma, which="LM")
            o = np.argsort(w2)
            w2, V = w2[o], V[:, o]
        f = np.sqrt(np.maximum(w2, 0)) / (2 * np.pi)
        Phi = T @ V
        # mass-normalize (eigsh already gives V^T Mr V = I)
        return f, Phi, (K, M, T, Kr, Mr, V)

    def gravity(self, g=(0, 0, -9.81)):
        """Load vector of self weight (beams and shells through their mass matrices) plus point masses."""
        M = self.system()["M"]
        nd = 6 * self.nn
        a = np.zeros(nd)
        for n in range(self.nn):
            a[6 * n:6 * n + 3] = g
        return M @ a

    def beam_forces(self, U):
        """End forces of every beam in its local axes: (tag, n1, n2, f (12,)): N, Vy, Vz, T, My, Mz at each end."""
        X = np.asarray(self.X)
        out = []
        for (n1, n2, mat, sec, vref, tag) in self.beams:
            ke, _, T = beam_matrices(X[n1], X[n2], mat, sec, vref, local=True)
            ue = np.r_[U[6 * n1:6 * n1 + 6], U[6 * n2:6 * n2 + 6]]
            out.append((tag, n1, n2, ke @ (T @ ue), sec))
        return out


# --------------------------------------------------------------------------------------- beam element
def beam_axes(x1, x2, vref):
    ex = x2 - x1
    L = np.linalg.norm(ex)
    ex = ex / L
    v = np.asarray(vref, float)
    if abs(np.dot(v / np.linalg.norm(v), ex)) > 0.99:
        v = np.array([1.0, 0, 0]) if abs(ex[0]) < 0.9 else np.array([0, 1.0, 0])
    ez = np.cross(ex, v)
    ez /= np.linalg.norm(ez)
    ey = np.cross(ez, ex)
    # local y lies in the plane of ex and vref; local z = ex x vref
    return L, np.vstack([ex, ey, ez])


def beam_matrices(x1, x2, mat, sec, vref, local=False):
    L, R = beam_axes(np.asarray(x1, float), np.asarray(x2, float), vref)
    E, G, rho = mat.E, mat.G, mat.rho
    A, Iy, Iz, J = sec.A, sec.Iy, sec.Iz, sec.J
    phy = 12 * E * Iz / (G * sec.Asy * L ** 2) if sec.Asy else 0.0     # bending in x-y (about z), shear along y
    phz = 12 * E * Iy / (G * sec.Asz * L ** 2) if sec.Asz else 0.0     # bending in x-z (about y), shear along z
    k = np.zeros((12, 12))
    k[0, 0] = k[6, 6] = E * A / L
    k[0, 6] = k[6, 0] = -E * A / L
    k[3, 3] = k[9, 9] = G * J / L
    k[3, 9] = k[9, 3] = -G * J / L
    # x-y plane: v (1, 7), rz (5, 11)
    c = E * Iz / (L ** 3 * (1 + phy))
    idx = [1, 5, 7, 11]
    kb = c * np.array([[12, 6 * L, -12, 6 * L],
                       [6 * L, (4 + phy) * L ** 2, -6 * L, (2 - phy) * L ** 2],
                       [-12, -6 * L, 12, -6 * L],
                       [6 * L, (2 - phy) * L ** 2, -6 * L, (4 + phy) * L ** 2]])
    for a in range(4):
        for b in range(4):
            k[idx[a], idx[b]] += kb[a, b]
    # x-z plane: w (2, 8), ry (4, 10): signs flip on the coupling terms
    c = E * Iy / (L ** 3 * (1 + phz))
    idx = [2, 4, 8, 10]
    kb = c * np.array([[12, -6 * L, -12, -6 * L],
                       [-6 * L, (4 + phz) * L ** 2, 6 * L, (2 - phz) * L ** 2],
                       [-12, 6 * L, 12, 6 * L],
                       [-6 * L, (2 - phz) * L ** 2, 6 * L, (4 + phz) * L ** 2]])
    for a in range(4):
        for b in range(4):
            k[idx[a], idx[b]] += kb[a, b]
    # consistent mass (Euler-Bernoulli shape functions) with torsional rotary inertia
    m = np.zeros((12, 12))
    mL = rho * A * L
    m[0, 0] = m[6, 6] = mL / 3
    m[0, 6] = m[6, 0] = mL / 6
    Ip = Iy + Iz
    m[3, 3] = m[9, 9] = rho * Ip * L / 3
    m[3, 9] = m[9, 3] = rho * Ip * L / 6
    mb = mL / 420 * np.array([[156, 22 * L, 54, -13 * L],
                              [22 * L, 4 * L ** 2, 13 * L, -3 * L ** 2],
                              [54, 13 * L, 156, -22 * L],
                              [-13 * L, -3 * L ** 2, -22 * L, 4 * L ** 2]])
    idx = [1, 5, 7, 11]
    for a in range(4):
        for b in range(4):
            m[idx[a], idx[b]] += mb[a, b]
    mbz = mb.copy()
    mbz[0, 1] = mbz[1, 0] = -22 * L * mL / 420
    mbz[0, 3] = mbz[3, 0] = 13 * L * mL / 420
    mbz[1, 2] = mbz[2, 1] = -13 * L * mL / 420
    mbz[2, 3] = mbz[3, 2] = 22 * L * mL / 420
    idx = [2, 4, 8, 10]
    for a in range(4):
        for b in range(4):
            m[idx[a], idx[b]] += mbz[a, b]
    T = np.zeros((12, 12))
    for i in range(4):
        T[3 * i:3 * i + 3, 3 * i:3 * i + 3] = R
    if local:
        return k, m, T
    return T.T @ k @ T, T.T @ m @ T, T


# --------------------------------------------------------------------------------------- shell element
_G2 = np.array([-1, 1]) / np.sqrt(3)


def _shape(r, s):
    N = 0.25 * np.array([(1 - r) * (1 - s), (1 + r) * (1 - s), (1 + r) * (1 + s), (1 - r) * (1 + s)])
    dNr = 0.25 * np.array([-(1 - s), (1 - s), (1 + s), -(1 + s)])
    dNs = 0.25 * np.array([-(1 - r), -(1 + r), (1 + r), (1 - r)])
    return N, dNr, dNs


def shell_axes(P):
    """Local frame of a flat quad: e1 along the mean of the 1-2 and 4-3 edges, e3 the normal."""
    d13 = P[2] - P[0]
    d24 = P[3] - P[1]
    e3 = np.cross(d13, d24)
    e3 /= np.linalg.norm(e3)
    a = (P[1] - P[0]) + (P[2] - P[3])
    e1 = a - np.dot(a, e3) * e3
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(e3, e1)
    return np.vstack([e1, e2, e3])


def shell_matrices(P, mat, t, drill=1e-4):
    P = np.asarray(P, float)
    R = shell_axes(P)
    c0 = P.mean(axis=0)
    xy = (P - c0) @ R[:2].T            # local in-plane coordinates of the 4 nodes
    E, nu, G, rho = mat.E, mat.nu, mat.G, mat.rho
    Dm = E * t / (1 - nu ** 2) * np.array([[1, nu, 0], [nu, 1, 0], [0, 0, (1 - nu) / 2]])
    Db = E * t ** 3 / (12 * (1 - nu ** 2)) * np.array([[1, nu, 0], [nu, 1, 0], [0, 0, (1 - nu) / 2]])
    Ds = 5 / 6 * G * t * np.eye(2)
    # local DOF order per node: u v w tx ty tz (24)
    K = np.zeros((24, 24))
    area = 0.0

    def jac(r, s):
        N, dNr, dNs = _shape(r, s)
        J = np.array([[dNr @ xy[:, 0], dNr @ xy[:, 1]], [dNs @ xy[:, 0], dNs @ xy[:, 1]]])
        return N, dNr, dNs, J

    # tying points for MITC4: A (0, 1), B (-1, 0), C (0, -1), D (1, 0)
    def cov_shear_row(r, s, which):
        """Row (24,) giving the covariant shear strain gamma_r (which=0) or gamma_s (which=1) at (r, s):
        gamma_r = w_r + ty * x_r - tx * y_r  (gamma_xz = w_x + ty, gamma_yz = w_y - tx)."""
        N, dNr, dNs, J = jac(r, s)
        d = dNr if which == 0 else dNs
        xr, yr = J[which]
        row = np.zeros(24)
        for i in range(4):
            row[6 * i + 2] = d[i]
            row[6 * i + 4] = N[i] * xr
            row[6 * i + 3] = -N[i] * yr
        return row

    gA, gC = cov_shear_row(0, 1, 0), cov_shear_row(0, -1, 0)
    gB, gD = cov_shear_row(-1, 0, 1), cov_shear_row(1, 0, 1)
    for r in _G2:
        for s in _G2:
            N, dNr, dNs, J = jac(r, s)
            dJ = np.linalg.det(J)
            area += dJ
            Ji = np.linalg.inv(J)
            dN = Ji @ np.vstack([dNr, dNs])          # rows: d/dx, d/dy
            Bm = np.zeros((3, 24))
            Bb = np.zeros((3, 24))
            for i in range(4):
                Bm[0, 6 * i] = dN[0, i]
                Bm[1, 6 * i + 1] = dN[1, i]
                Bm[2, 6 * i] = dN[1, i]
                Bm[2, 6 * i + 1] = dN[0, i]
                # curvatures: kxx = d(ty)/dx, kyy = -d(tx)/dy, 2kxy = d(ty)/dy - d(tx)/dx
                Bb[0, 6 * i + 4] = dN[0, i]
                Bb[1, 6 * i + 3] = -dN[1, i]
                Bb[2, 6 * i + 4] = dN[1, i]
                Bb[2, 6 * i + 3] = -dN[0, i]
            # MITC4 assumed covariant shear, then Cartesian: [gr; gs] = J [gxz; gyz]
            gr = 0.5 * (1 + s) * gA + 0.5 * (1 - s) * gC
            gs = 0.5 * (1 + r) * gD + 0.5 * (1 - r) * gB
            Bs = Ji @ np.vstack([gr, gs])
            K += (Bm.T @ Dm @ Bm + Bb.T @ Db @ Bb + Bs.T @ Ds @ Bs) * dJ
    # drilling: a small stiffness on tz so the rotation about the normal is not singular
    kd = drill * E * t * area
    for i in range(4):
        # the relative part resists in-plane twisting between nodes; the 1e-3 grounded part only removes the
        # zero-energy mode of a uniform drilling rotation of a plate held by translations alone
        K[6 * i + 5, 6 * i + 5] += kd * (1 + 1e-3)
        for j in range(4):
            if i != j:
                K[6 * i + 5, 6 * j + 5] -= kd / 3
    # lumped mass
    M = np.zeros((24, 24))
    mn = rho * t * area / 4
    for i in range(4):
        M[6 * i, 6 * i] = M[6 * i + 1, 6 * i + 1] = M[6 * i + 2, 6 * i + 2] = mn
        M[6 * i + 3, 6 * i + 3] = M[6 * i + 4, 6 * i + 4] = mn * t ** 2 / 12
        M[6 * i + 5, 6 * i + 5] = mn * t ** 2 / 12
    T = np.zeros((24, 24))
    for i in range(8):
        T[3 * i:3 * i + 3, 3 * i:3 * i + 3] = R
    return T.T @ K @ T, T.T @ M @ T


# --------------------------------------------------------------------------------------- helpers
def mesh_rect(model, x0, x1, y0, y1, z, nx, ny, mat, t, tag="", xs=None, ys=None):
    """Structured quad mesh of a horizontal plate; optional explicit grid lines xs, ys (sorted, including the
    ends) so that nodes fall on rails and screw points. Returns the node index grid [i][j] and the grid."""
    xs = np.linspace(x0, x1, nx + 1) if xs is None else np.asarray(xs)
    ys = np.linspace(y0, y1, ny + 1) if ys is None else np.asarray(ys)
    grid = [[model.node(x, y, z) for y in ys] for x in xs]
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            model.shell(grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1], mat, t, tag)
    return grid, xs, ys


def refine_lines(points, h):
    """Sorted grid lines through every given coordinate, subdivided so no gap exceeds h."""
    pts = sorted(set(round(float(p), 9) for p in points))
    out = [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        n = max(1, int(np.ceil((b - a) / h - 1e-9)))
        out += list(np.linspace(a, b, n + 1)[1:])
    return np.array(out)


def modal_participation(Phi, M, T=None, directions=((1, 0, 0), (0, 1, 0), (0, 0, 1)), nn=None):
    """Effective modal mass fractions in the global X, Y, Z translations (rigid-body influence vectors)."""
    nd = M.shape[0]
    nn = nd // 6
    out = []
    mtot = None
    for d in directions:
        r = np.zeros(nd)
        for n in range(nn):
            r[6 * n:6 * n + 3] = d
        Mr = M @ r
        if mtot is None:
            mtot = r @ Mr
        gam = Phi.T @ Mr                      # Phi mass-normalized in the full space
        mm = np.einsum("ij,ij->j", Phi, M @ Phi)
        out.append(gam ** 2 / mm / mtot)
    return np.array(out).T, mtot


# --------------------------------------------------------------------------------------- shell stress recovery
def shell_stresses(model, U, tags=None):
    """Von Mises stress (Pa) at the element center, top and bottom surfaces, for every shell (or those with a
    tag in `tags`). Membrane from Dm Bm u / t, bending from 6 Db Bb u / t^2. Returns list of (tag, element
    index, center xyz, sigma_vm_max)."""
    X = np.asarray(model.X)
    out = []
    for k, (a, b, c, d, mat, t, tag) in enumerate(model.shells):
        if tags and tag not in tags:
            continue
        Pn = X[[a, b, c, d]]
        R = shell_axes(Pn)
        c0 = Pn.mean(axis=0)
        xy = (Pn - c0) @ R[:2].T
        ue = np.concatenate([U[6 * n:6 * n + 6] for n in (a, b, c, d)])
        T = np.zeros((24, 24))
        for i in range(8):
            T[3 * i:3 * i + 3, 3 * i:3 * i + 3] = R
        ul = T @ ue
        E, nu = mat.E, mat.nu
        Dm = E / (1 - nu ** 2) * np.array([[1, nu, 0], [nu, 1, 0], [0, 0, (1 - nu) / 2]])
        N, dNr, dNs = _shape(0.0, 0.0)
        J = np.array([[dNr @ xy[:, 0], dNr @ xy[:, 1]], [dNs @ xy[:, 0], dNs @ xy[:, 1]]])
        dN = np.linalg.inv(J) @ np.vstack([dNr, dNs])
        eps = np.zeros(3)
        kap = np.zeros(3)
        for i in range(4):
            u, v, w, tx, ty = ul[6 * i:6 * i + 5]
            eps += np.array([dN[0, i] * u, dN[1, i] * v, dN[1, i] * u + dN[0, i] * v])
            kap += np.array([dN[0, i] * ty, -dN[1, i] * tx, dN[1, i] * ty - dN[0, i] * tx])
        sm = Dm @ eps
        sb = Dm @ kap * t / 2
        vm = 0.0
        for sg in (1, -1):
            sx, sy, txy = sm + sg * sb
            vm = max(vm, float(np.sqrt(sx ** 2 - sx * sy + sy ** 2 + 3 * txy ** 2)))
        out.append((tag, k, c0, vm))
    return out


def beam_stress(fe_list):
    """Extreme-fiber normal stress (Pa) of each beam from its end forces, |N|/A + |My| c_z/Iy + |Mz| c_y/Iz at
    the worse end (conservative corner sum), with the section's c values (defaults: sqrt(I/A) * 2)."""
    out = []
    for (tag, n1, n2, f, sec) in fe_list:
        cz = sec.c_z if sec.c_z else 2 * np.sqrt(sec.Iy / sec.A)
        cy = sec.c_y if sec.c_y else 2 * np.sqrt(sec.Iz / sec.A)
        s = 0.0
        for e in (0, 6):
            Nn, My, Mz = f[e], f[e + 4], f[e + 5]
            s = max(s, abs(Nn) / sec.A + abs(My) * cz / sec.Iy + abs(Mz) * cy / sec.Iz)
        out.append((tag, n1, n2, s, f))
    return out
