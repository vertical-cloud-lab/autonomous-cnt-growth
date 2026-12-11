"""Structured, graded quadrilateral meshes of a forest on a rigid base (axisymmetric r-z or plane x-z).

Coordinates: x[:, 0] = r (or x), x[:, 1] = z, with z = 0 at the substrate and z = H at the forest top.
Q4 corner connectivity is counterclockwise: (i, j), (i+1, j), (i+1, j+1), (i, j+1).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


def graded_coords(L: float, h_fine: float, x_fine_end: float, growth: float = 1.15,
                  x_fine_start: float = 0.0) -> np.ndarray:
    """1-D coordinates from 0 to L: uniform spacing h_fine on [x_fine_start, x_fine_end],
    geometric growth (ratio `growth`) outside it on both sides, ending exactly at 0 and L."""
    xs = [x_fine_start]
    # fine zone
    n_f = max(1, int(round((x_fine_end - x_fine_start) / h_fine)))
    xs = list(np.linspace(x_fine_start, x_fine_end, n_f + 1))
    # grow outward to L
    h = h_fine
    x = xs[-1]
    while x < L - 1e-12 * L:
        h *= growth
        if x + h >= L or (L - (x + h)) < 0.5 * h * growth:
            x = L
        else:
            x = x + h
        xs.append(x)
    # grow inward to 0
    h = h_fine
    x = xs[0]
    left = []
    while x > 1e-12 * L:
        h *= growth
        if x - h <= 0 or (x - h) < 0.5 * h * growth:
            x = 0.0
        else:
            x = x - h
        left.append(x)
    return np.array(sorted(set(np.round(left[::-1] + xs, 15))))


@dataclass
class Mesh:
    x: np.ndarray            # (n_nodes, 2) reference coordinates
    conn: np.ndarray         # (n_el, 4) Q4 connectivity
    r_lines: np.ndarray      # node coordinates along r (or x)
    z_lines: np.ndarray      # node coordinates along z
    axisym: bool = True
    sets: dict = field(default_factory=dict)

    @property
    def nr(self) -> int:
        return len(self.r_lines)

    @property
    def nz(self) -> int:
        return len(self.z_lines)

    def node(self, i: int, j: int) -> int:
        return j * self.nr + i


def structured(r_lines: np.ndarray, z_lines: np.ndarray, axisym: bool = True) -> Mesh:
    nr, nz = len(r_lines), len(z_lines)
    R, Z = np.meshgrid(r_lines, z_lines)  # (nz, nr)
    x = np.column_stack([R.ravel(), Z.ravel()])
    I, J = np.meshgrid(np.arange(nr - 1), np.arange(nz - 1))
    I, J = I.ravel(), J.ravel()
    n0 = J * nr + I
    conn = np.column_stack([n0, n0 + 1, n0 + 1 + nr, n0 + nr])
    m = Mesh(x=x, conn=conn, r_lines=np.asarray(r_lines), z_lines=np.asarray(z_lines), axisym=axisym)
    tol = 1e-12 * max(r_lines[-1], z_lines[-1])
    m.sets["bottom"] = np.where(np.abs(x[:, 1] - z_lines[0]) < tol)[0]
    m.sets["top"] = np.where(np.abs(x[:, 1] - z_lines[-1]) < tol)[0]
    m.sets["axis"] = np.where(np.abs(x[:, 0] - r_lines[0]) < tol)[0]
    m.sets["outer"] = np.where(np.abs(x[:, 0] - r_lines[-1]) < tol)[0]
    return m


def forest_mesh(R_out: float, H: float, a: float, h_fine: float, growth: float = 1.15,
                h_z: float | None = None, z_top_fine: float | None = None, axisym: bool = True,
                fine_r_end: float | None = None) -> Mesh:
    """Mesh for a punch of radius a on a forest of height H and lateral extent R_out.

    Radial spacing h_fine from 0 to fine_r_end (default 1.5 a), then growing to R_out. Axial spacing
    h_z (default h_fine) near the top over z_top_fine (default all of H), growing below it.
    The node line r = a is always present (the punch edge).
    """
    fine_r_end = 1.5 * a if fine_r_end is None else fine_r_end
    fine_r_end = min(fine_r_end, R_out)
    n_a = max(2, int(round(a / h_fine)))
    r_in = np.linspace(0.0, a, n_a + 1)
    h = a / n_a
    n_out = max(0, int(round((fine_r_end - a) / h)))
    r_mid = a + h * np.arange(1, n_out + 1)
    r = np.concatenate([r_in, r_mid])
    x = r[-1]
    hh = h
    rest = []
    while x < R_out * (1 - 1e-12):
        hh *= growth
        if x + hh >= R_out or (R_out - x - hh) < 0.5 * hh * growth:
            x = R_out
        else:
            x += hh
        rest.append(x)
    r_lines = np.concatenate([r, rest]) if rest else r
    h_z = h_fine if h_z is None else h_z
    if z_top_fine is None or z_top_fine >= H:
        nzz = max(2, int(round(H / h_z)))
        z_lines = np.linspace(0.0, H, nzz + 1)
    else:
        nzz = max(1, int(round(z_top_fine / h_z)))
        zt = np.linspace(H - z_top_fine, H, nzz + 1)
        zs = [zt[0]]
        hh = h_z
        x = zt[0]
        below = []
        while x > 1e-12 * H:
            hh *= growth
            if x - hh <= 0 or (x - hh) < 0.5 * hh * growth:
                x = 0.0
            else:
                x -= hh
            below.append(x)
        z_lines = np.concatenate([np.array(below[::-1]), zt])
    m = structured(r_lines, z_lines, axisym)
    tol = 1e-9 * a
    top = m.sets["top"]
    m.sets["punch"] = top[m.x[top, 0] <= a + tol]
    m.sets["free_top"] = top[m.x[top, 0] > a + tol]
    return m


def q8_from_lines(r_lines: np.ndarray, z_lines: np.ndarray):
    """8-node (serendipity) quads on the same structured grid, for CalculiX CAX8/CPE8/CPS8.

    Returns (x, conn8, idx) where idx[(2i, 2j)] maps doubled-grid indices to node numbers
    (corners at even, even; midsides at one odd index; element centers are not created).
    Connectivity order follows CalculiX: 4 corners counterclockwise, then midsides 1-2, 2-3, 3-4, 4-1.
    """
    rr = np.empty(2 * len(r_lines) - 1)
    rr[0::2] = r_lines
    rr[1::2] = 0.5 * (r_lines[:-1] + r_lines[1:])
    zz = np.empty(2 * len(z_lines) - 1)
    zz[0::2] = z_lines
    zz[1::2] = 0.5 * (z_lines[:-1] + z_lines[1:])
    idx = {}
    xs = []
    for j in range(len(zz)):
        for i in range(len(rr)):
            if i % 2 == 1 and j % 2 == 1:
                continue
            idx[(i, j)] = len(xs)
            xs.append((rr[i], zz[j]))
    conn = []
    for j in range(len(z_lines) - 1):
        for i in range(len(r_lines) - 1):
            I, J = 2 * i, 2 * j
            conn.append([idx[(I, J)], idx[(I + 2, J)], idx[(I + 2, J + 2)], idx[(I, J + 2)],
                         idx[(I + 1, J)], idx[(I + 2, J + 1)], idx[(I + 1, J + 2)], idx[(I, J + 1)]])
    return np.array(xs), np.array(conn), idx, rr, zz
