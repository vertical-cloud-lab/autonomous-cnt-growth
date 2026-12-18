#!/usr/bin/env python3
"""Timed motion plans for the robot cell's key sequences (S1 to S4), on design/robotics/cad/model.py's arm, IK and
stations, sampled every C["dt"] seconds. Each sample holds the base pose, the six joint angles, the finger opening,
where the carrier is, the stations' moving parts (growth tray, at-line shuttle, lids) and a caption. The same samples
drive the MuJoCo run (mujoco_sim.py), the exact collision check (check.py) and the CAD renders (render.py).

S1 rack to growth: charger -> hotel (pick a fresh coupon's carrier) -> growth load-lock tray (place); tray in.
S2 growth to the custom indenter: tray out -> pick the grown forest -> tray in -> pod on the robot's deck (lid closed)
   -> drive -> at-line indenter: pick from the pod, place on the shuttle's seat at the load position; shuttle under
   the punch.
S3 unloading: shuttle back -> pick the tested forest -> pod -> drive -> hotel: pick from the pod, place in an archive
   pocket.
S4 docking to charge: hotel -> charger lane -> onto the MiR Charge 48V's contacts, arm stowed.

Every arm transfer goes through hubs (DEC-712): the hand rises and pulls in toward the arm's base axis over the
station it leaves (C["z_hub"], at most C["r_hub"] out), turns in joint space only up there, and comes down over the
pocket it goes to; each joint takes its shortest equivalent angle (UR joints turn +/-360 deg). The first full check
(2026-12-12) found joint moves straight from a station to the pod sweeping the hand through the growth enclosure,
the load-lock tray, the at-line enclosure's front and the hotel bench.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace

import numpy as np

from cell import C, P, rob
import dock as DK  # noqa: E402

LIM = {"v": np.radians([120, 120, 180, 180, 180, 180]), "q_lo": np.radians([-360, -360, -180, -360, -360, -360]),
       "q_hi": np.radians([360, 360, 180, 360, 360, 360])}


@dataclass
class S:
    """One plan sample."""
    t: float
    base: tuple                  # (x, y, heading deg)
    q: np.ndarray
    opening: float               # V-apex gap, mm
    carrier: str                 # "hand", or a place name: "hotel", "tray", "pod", "seat"
    carrier_tf: np.ndarray | None  # world pose when not in hand (pod: robot-frame pose)
    tray: float = 1.0            # growth tray: 1 out, 0 in
    shuttle: float = 1.0         # at-line seat: 1 at the load position, 0 under the punch
    pod_lid: float = 0.0         # 0 closed, 1 open
    hotel_lid: float = 0.0
    caption: str = ""
    seq: str = ""
    phase: str = ""              # drive, arm, grip, wait, station
    station: str = ""


def trap(dist: float, v: float, a: float) -> float:
    """Duration of a rest-to-rest trapezoidal (or triangular) profile."""
    dist = abs(dist)
    if dist < 1e-12:
        return 0.0
    if dist <= v * v / a:
        return 2 * math.sqrt(dist / a)
    return dist / v + v / a


def v_for(T: float, dist: float, a: float) -> float:
    """The cruise speed that makes a rest-to-rest trapezoid over dist last T (inverse of trap; T >= 2 sqrt(dist/a))."""
    disc = a * a * T * T - 4.0 * a * dist
    return dist / T if disc < 0 else (a * T - math.sqrt(disc)) / 2.0


def trap_u(t: float, T: float, dist: float, v: float, a: float) -> float:
    """Fraction of the distance covered at time t of a rest-to-rest profile lasting T."""
    if T <= 0 or dist <= 0:
        return 1.0
    t = min(max(t, 0.0), T)
    if dist <= v * v / a:            # triangular
        th = T / 2
        s = 0.5 * a * t * t if t <= th else dist - 0.5 * a * (T - t) ** 2
    else:
        ta = v / a
        if t <= ta:
            s = 0.5 * a * t * t
        elif t <= T - ta:
            s = 0.5 * a * ta * ta + v * (t - ta)
        else:
            s = dist - 0.5 * a * (T - t) ** 2
    return min(1.0, max(0.0, s / dist))


HUBS = True     # False only as a planted fault (run.py --plant-fault hub)


class Planner:
    def __init__(self, cell, arm=None):
        self.cell = cell
        self.arm = arm or rob.Arm("ur12e")
        self.dt = C["dt"]
        self.samples: list[S] = []
        sts = cell.sts
        self.docks = {k: s.dock for k, s in sts.items()}
        self.entries = {k: s.entry for k, s in sts.items()}
        self.docks["charger"] = rob.CHARGER_DOCK
        self.entries["charger"] = rob.CHARGER_ENTRY
        self.state = S(0.0, rob.CHARGER_DOCK, np.array(rob.STOW_Q), P["open_gap"], "hotel",
                       rob.carrier_tf(self.hotel_pos(cell.hotel_fresh), 0.0))
        self.at = "charger"
        self.seq = ""
        self.ik_log = []
        self.events = []         # (seq, t0, t1, kind, caption)

    # --- helpers -------------------------------------------------------------------------------------------------
    def hotel_pos(self, ij):
        x, y = rob.hotel_pocket(ij)
        return (x, y, P["bench_h"] + rob.HOTEL.carrier_floor_z())

    def pod_pos(self, k: int) -> tuple:
        """Pod pocket k in the robot frame (carrier bottom-face center)."""
        px, py = rob.POD.pockets()[k]
        return (rob.POD.POD_XY[0] + px, rob.POD.POD_XY[1] + py, P["deck_top_z"] + rob.HOTEL.carrier_floor_z())

    def t_robot(self, base=None):
        return rob.robot_base_tf(base or self.state.base)

    def t_arm(self, base=None):
        return rob.arm_base_tf(self.t_robot(base))

    def push(self, **kw):
        st = replace(self.state, **kw)
        st.seq = self.seq
        self.samples.append(st)
        self.state = st

    def advance(self, T: float, fn, phase: str, caption: str, station: str = ""):
        """Append samples over T seconds; fn(u in [0, 1], tau) returns the fields that change."""
        t0 = self.state.t
        n = max(1, int(math.ceil(T / self.dt - 1e-9)))
        for k in range(1, n + 1):
            tau = min(T, k * self.dt)
            kw = fn(tau / T if T > 0 else 1.0, tau)
            self.push(t=t0 + tau, phase=phase, caption=caption, station=station, **kw)
        self.events.append((self.seq, t0, self.state.t, phase, caption))

    def wait(self, T, caption, phase="wait", station="", **fixed):
        self.advance(T, lambda u, tau: dict(fixed), phase, caption, station)

    # --- the base -----------------------------------------------------------------------------------------------
    def drive_to(self, name: str, caption: str):
        """Reverse out of the current lane, cross the open floor, drive into the target lane and dock."""
        poses = [self.docks[self.at]] + rob.drive_poses(self.docks[self.at], self.entries[self.at], self.docks[name],
                                                        self.entries[name])
        # group consecutive poses into pieces: turn in place, lane (beside benches), open floor
        pieces, cur = [], None
        lane_pts = set()
        for nm in (self.at, name):
            for p in rob.lane(self.entries[nm], self.docks[nm]):
                lane_pts.add((round(p[0], 1), round(p[1], 1)))
        for a, b in zip(poses[:-1], poses[1:]):
            dxy = math.dist(a[:2], b[:2])
            kind = "turn" if dxy < 0.5 else ("lane" if (round(b[0], 1), round(b[1], 1)) in lane_pts and
                                               (round(a[0], 1), round(a[1], 1)) in lane_pts else "open")
            if cur is None or cur[0] != kind:
                cur = [kind, [a]]
                pieces.append(cur)
            cur[1].append(b)
        for kind, pts in pieces:
            if kind == "turn":
                h0, h1 = pts[0][2], pts[-1][2]
                dh = (h1 - h0 + 180.0) % 360.0 - 180.0
                T = trap(abs(dh), C["mir_w"], C["mir_alpha"])
                x, y = pts[0][:2]
                self.advance(T, lambda u, tau, h0=h0, dh=dh, T=T, x=x, y=y: dict(
                    base=(x, y, h0 + dh * trap_u(tau, T, abs(dh), C["mir_w"], C["mir_alpha"]))),
                    "drive", caption)
                continue
            seg = np.array([math.dist(p[:2], q[:2]) for p, q in zip(pts[:-1], pts[1:])])
            cum = np.concatenate([[0.0], np.cumsum(seg)])
            L = float(cum[-1])
            v = C["mir_v_lane"] if kind == "lane" else C["mir_v_open"]
            T = trap(L, v, C["mir_a"])
            # the last 300 mm onto a dock at docking speed
            docking = kind == "lane" and math.dist(pts[-1][:2], self.docks[name][:2]) < 1.0
            Td = 0.0
            if docking and L > 300:
                T = trap(L - 300, v, C["mir_a"])
                Td = 300.0 / C["mir_v_dock"]
            # MiR's own times for the charging station (dock.py): docking up to 44 s from the entry position, undocking
            # up to 8 s; the lane is stretched to take them (PR 70, ping G)
            if docking and name == "charger" and T + Td < DK.V["dock_time"]:
                k = DK.V["dock_time"] / (T + Td)
                T, Td = T * k, Td * k
                v = v_for(T, L - 300 if L > 300 else L, C["mir_a"])
            if (kind == "lane" and self.at == "charger" and not docking
                    and math.dist(pts[0][:2], self.docks["charger"][:2]) < 1.0 and T < DK.V["undock_time"]):
                T = DK.V["undock_time"]
                v = v_for(T, L, C["mir_a"])

            def at_s(s, pts=pts, cum=cum):
                i = int(np.clip(np.searchsorted(cum, s) - 1, 0, len(pts) - 2))
                f = 0.0 if seg[i] < 1e-9 else (s - cum[i]) / seg[i]
                a, b = pts[i], pts[i + 1]
                dh = (b[2] - a[2] + 180.0) % 360.0 - 180.0
                return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + dh * f)

            Lm = L - 300 if (docking and L > 300) else L
            self.advance(T, lambda u, tau, Lm=Lm, T=T, v=v: dict(base=at_s(Lm * trap_u(tau, T, Lm, v, C["mir_a"]))),
                         "drive", caption)
            if Td:
                self.advance(Td, lambda u, tau, Lm=Lm, L=L: dict(base=at_s(Lm + (L - Lm) * u)), "drive",
                             caption + (" (docking onto the contacts; MiR: up to 44 s)" if name == "charger"
                                        else " (docking at 0.1 m/s)"))
        self.state = replace(self.state, base=self.docks[name])
        self.at = name
        if name != "charger":     # MiR's 44 s to dock at the charger includes its settling
            self.wait(C["dock_settle"], f"Docked to the VL-marker: {caption.split(':')[0]}", "wait", name)

    # --- the arm ------------------------------------------------------------------------------------------------
    @staticmethod
    def unwrap(q, ref):
        """Shift each +/-360 deg joint by a full turn toward ref (the elbow's range is +/-180 deg)."""
        q = np.array(q, float)
        for j in (0, 3, 4, 5):
            while q[j] - ref[j] > math.pi and q[j] - 2 * math.pi >= LIM["q_lo"][j]:
                q[j] -= 2 * math.pi
            while ref[j] - q[j] > math.pi and q[j] + 2 * math.pi <= LIM["q_hi"][j]:
                q[j] += 2 * math.pi
        return q

    def ik(self, target, seed, base=None, tag=""):
        t_arm = self.t_arm(base)
        q, perr, rerr = self.arm.ik(target, t_arm, rob.seeds_for(self.arm, seed))
        q = self.unwrap(q, np.asarray(seed, float))
        fr = self.arm.frames(q, t_arm)
        self.ik_log.append(dict(seq=self.seq, tag=tag, pos_err_mm=perr, rot_err_deg=rerr,
                                q_deg=[round(math.degrees(a), 2) for a in q],
                                wrist_dist_mm=float(np.linalg.norm(fr[4][:3, 3] - fr[2][:3, 3]))))
        return q

    def ik_chain(self, targets, tags):
        """IK for a station's hub and vias in one branch: the deepest target first, from many seeds, keeping the
        solution farthest from the shoulder's and elbow's bounds (the elbow-up branch's edges, where a straight line
        stalls); then each shallower target seeded from the one below it, so the straight lines between them stay in
        that branch. Returns the joint vectors in the order given."""
        t_arm = self.t_arm()
        lo, hi = self.arm.limits
        best = None
        for sd in rob.seeds_for(self.arm, self.state.q):
            q, perr, rerr = self.arm.ik(targets[-1], t_arm, [sd])
            if perr > 0.05 or rerr > 0.05:
                continue
            margin = min(q[1] - lo[1], hi[1] - q[1], q[2] - lo[2], hi[2] - q[2])
            if best is None or margin > best[0] + 1e-3:
                best = (margin, q)
        out = [None] * len(targets)
        q_next = best[1] if best is not None else self.state.q
        for k in range(len(targets) - 1, -1, -1):
            q, perr, rerr = self.arm.ik(targets[k], t_arm, [q_next])
            if k == len(targets) - 1 and best is not None:
                q = best[1]
                perr, rerr = self.arm.ik(targets[k], t_arm, [q])[1:]
            fr = self.arm.frames(q, t_arm)
            self.ik_log.append(dict(seq=self.seq, tag=tags[k], pos_err_mm=perr, rot_err_deg=rerr,
                                    q_deg=[round(math.degrees(a), 2) for a in q],
                                    wrist_dist_mm=float(np.linalg.norm(fr[4][:3, 3] - fr[2][:3, 3]))))
            out[k] = q
            q_next = q
        return out

    def movej(self, q1, caption, station=""):
        q0 = self.state.q.copy()
        dq = np.asarray(q1) - q0
        vmax = LIM["v"] * C["movej_frac"]
        a = math.radians(C["movej_acc"])
        T = max(trap(abs(d), v, a) for d, v in zip(dq, vmax))
        if T <= 0:
            return
        # synchronized: every joint follows the slowest joint's normalized profile
        j = int(np.argmax([trap(abs(d), v, a) for d, v in zip(dq, vmax)]))
        dj, vj = abs(dq[j]), vmax[j]
        self.advance(T, lambda u, tau: dict(q=q0 + dq * trap_u(tau, T, dj, vj, a)), "arm", caption, station)

    def movel(self, p0, p1, yaw_w, caption, station="", v=None):
        """Straight-line tool move between carrier positions p0 -> p1 (world), carrier yaw yaw_w (world, deg)."""
        v = v or C["movel_v"]
        L = math.dist(p0, p1)
        T = trap(L, v, C["movel_a"])
        if T <= 0:
            return
        qprev = [self.state.q.copy()]
        worst = [0.0, 0.0, 0.0]       # position error (mm), rotation error (deg), wrist distance (mm) along the line
        t_arm = self.t_arm()

        def fn(u, tau):
            s = trap_u(tau, T, L, v, C["movel_a"])
            p = tuple(a + (b - a) * s for a, b in zip(p0, p1))
            q, perr, rerr = self.arm.ik(rob.grip_target(p, yaw_w), t_arm, [qprev[0]])
            q = self.unwrap(q, qprev[0])
            qprev[0] = q
            fr = self.arm.frames(q, t_arm)
            worst[0] = max(worst[0], perr)
            worst[1] = max(worst[1], rerr)
            worst[2] = max(worst[2], float(np.linalg.norm(fr[4][:3, 3] - fr[2][:3, 3])))
            return dict(q=q.copy())

        self.advance(T, fn, "arm", caption, station)
        # every sample of the line is an IK solve: the reach check sees the worst one (a line that leaves the arm's
        # branch or hits a joint bound stops short of its target and shows here)
        self.ik_log.append(dict(seq=self.seq, tag=f"{station} line {tuple(round(x) for x in p1)}",
                                pos_err_mm=worst[0], rot_err_deg=worst[1],
                                q_deg=[round(math.degrees(a), 2) for a in qprev[0]], wrist_dist_mm=worst[2]))

    def grip(self, close: bool, caption, station="", carrier=None, carrier_tf=None):
        o0 = self.state.opening
        o1 = P["grip_gap"] if close else P["open_gap"]
        kw = {}
        if close:
            self.advance(C["grip_time"], lambda u, tau: dict(opening=o0 + (o1 - o0) * min(1, 2 * u)), "grip", caption,
                         station)
            self.state = replace(self.state, carrier="hand", carrier_tf=None)
        else:
            self.state = replace(self.state, carrier=carrier, carrier_tf=carrier_tf)
            self.advance(C["grip_time"], lambda u, tau: dict(opening=o0 + (o1 - o0) * min(1, 2 * u)), "grip", caption,
                         station)

    # --- hubs: where the hand turns between a station and the pod ---------------------------------------------------
    def hub_point(self, p_world, over=False):
        """Above p (over=True: straight above it; else pulled in toward the arm's base axis to at most r_hub),
        at z_hub or the point's own height if that is higher. With HUBS off (a planted fault) the hub is the
        approach point itself: one joint move from a station's approach to the pod's, as before DEC-712."""
        if not HUBS:
            return tuple(float(v) for v in p_world)
        ab = self.t_arm()[:3, 3]
        d = np.array(p_world[:2], float) - ab[:2]
        r = float(np.linalg.norm(d))
        rr = r if over else min(r, C["r_hub"])
        xy = ab[:2] + (d / r * rr if r > 1e-6 else 0.0)
        return (float(xy[0]), float(xy[1]), max(C["z_hub"], float(p_world[2])))

    def to_world(self, p, frame):
        return tuple((self.t_robot() @ np.array([*p, 1.0]))[:3]) if frame == "robot" else tuple(p)

    def pick_place(self, kind: str, vias: list, yaw: float, label: str, station: str, frame=None, place_at=None,
                   fid=True):
        """Joint move to the hub over the station (or the pod), straight down the vias, pick or place, straight back
        up to the hub."""
        caption = f"{label}: {kind}"
        wv = [self.to_world(v, frame) for v in vias]
        yaw_w = yaw + (self.state.base[2] if frame == "robot" else 0.0)
        hub = self.hub_point(wv[0], over=(frame == "robot"))
        chain = self.ik_chain([rob.grip_target(p, yaw_w) for p in [hub] + wv],
                              [f"{station} {kind} hub"] + [f"{station} {kind} via {k}" for k in range(len(wv))])
        q_hub = self.unwrap(chain[0], self.state.q)
        self.movej(q_hub, caption, station)
        if math.dist(hub, wv[0]) > 0.5:
            self.movel(hub, wv[0], yaw_w, caption, station)
        if fid:
            self.wait(C["fiducial_time"], f"{label}: wrist D405 reads the station's AprilTag", "wait", station)
        for a, b in zip(wv[:-1], wv[1:]):
            last = b == wv[-1]
            if last and math.dist(a, b) > 20.0:   # the last 20 mm at seat speed
                mid = tuple(bb + (aa_ - bb) * 20.0 / math.dist(a, b) for aa_, bb in zip(a, b))
                self.movel(a, mid, yaw_w, caption, station)
                self.movel(mid, b, yaw_w, caption, station, v=C["movel_v_seat"])
            else:
                self.movel(a, b, yaw_w, caption, station, v=C["movel_v_seat"] if last else None)
        if kind == "pick":
            self.grip(True, caption, station)
        else:
            self.grip(False, caption, station, carrier=place_at[0], carrier_tf=place_at[1])
        rev = wv[::-1]
        for a, b in zip(rev[:-1], rev[1:]):
            first = a == wv[-1]
            if first and math.dist(a, b) > 20.0:
                mid = tuple(aa_ + (bb - aa_) * 20.0 / math.dist(a, b) for aa_, bb in zip(a, b))
                self.movel(a, mid, yaw_w, caption, station, v=C["movel_v_seat"])
                self.movel(mid, b, yaw_w, caption, station)
            else:
                self.movel(a, b, yaw_w, caption, station)
        if math.dist(hub, wv[0]) > 0.5:
            self.movel(wv[0], hub, yaw_w, caption, station)

    def stow(self, caption, station=""):
        self.movej(self.unwrap(np.array(rob.STOW_Q), self.state.q), caption, station)


def station_vias(st):
    return [tuple(v) for v in st.vias]


def plan_all(cell, arm=None) -> Planner:
    pl = Planner(cell, arm)
    sts = cell.sts
    hot, gro, mec = sts["hotel"], sts["growth"], sts["mechanical"]
    pod_k = 1
    pod_p = pl.pod_pos(pod_k)
    pod_vias = [(pod_p[0], pod_p[1], pod_p[2] + 160.0), pod_p]
    # ---------------- S1: fresh coupon from the sample hotel to the growth cell ----------------
    pl.seq = "S1"
    pl.wait(1.0, "S1: charging stops; undock from the MiR Charge 48V", "wait", "charger")
    pl.drive_to("hotel", "S1: drive to the sample hotel")
    pl.wait(C["lid_time"], "Sample hotel: lid opens", "station", "hotel", hotel_lid=1.0)
    fx, fy, fz = pl.hotel_pos(cell.hotel_fresh)
    pl.pick_place("pick", [(fx, fy, fz + 160.0), (fx, fy, fz)], 0.0, "Sample hotel (fresh coupon on its carrier)",
                  "hotel")
    pl.stow("Arm folded over the deck, carrier in the fingers", "hotel")
    pl.wait(C["lid_time"], "Sample hotel: lid closes", "station", "hotel", hotel_lid=0.0)
    pl.drive_to("growth", "S1: drive to the growth module")
    v = station_vias(gro)
    pl.pick_place("place", v, gro.carrier_yaw, "Growth load-lock tray", "growth",
                  place_at=("tray", rob.carrier_tf(gro.handoff, gro.carrier_yaw)))
    pl.stow("Arm stowed; growth system pulls the tray in", "growth")
    pl.advance(C["tray_time"], lambda u, tau: dict(tray=1.0 - u), "station", "Load-lock tray in: the growth run starts",
               "growth")
    s1_end = pl.state.t
    # ---------------- S2: grown forest to the custom indenter ----------------
    pl.seq = "S2"
    pl.wait(2.0, "S2: growth done, carrier cooled to 60 C or less (time not to scale)", "wait", "growth")
    pl.advance(C["tray_time"], lambda u, tau: dict(tray=u), "station", "Load-lock tray out", "growth")
    pl.pick_place("pick", v, gro.carrier_yaw, "Growth load-lock tray (grown forest)", "growth")
    pl.advance(C["tray_time"], lambda u, tau: dict(tray=1.0 - u, pod_lid=1.0 if u > 0.75 else 0.0), "station",
               "Load-lock tray back in, empty; transport pod lid opens", "growth")
    pl.pick_place("place", pod_vias, 0.0, "Transport pod on the deck", "pod", frame="robot",
                  place_at=("pod", rob.tf(pod_p)), fid=False)
    pl.stow("Arm stowed", "growth")
    pl.wait(C["lid_time"], "Transport pod: lid closes (forests travel covered, REQ-706)", "station", "growth",
            pod_lid=0.0)
    pl.drive_to("mechanical", "S2: drive to the custom at-line indenter")
    pl.wait(C["lid_time"], "Transport pod: lid opens", "station", "mechanical", pod_lid=1.0)
    pl.pick_place("pick", pod_vias, 0.0, "Transport pod on the deck", "pod", frame="robot", fid=False)
    vm = station_vias(mec)
    pl.pick_place("place", vm, mec.carrier_yaw, "Custom at-line indenter, shuttle at the load position", "mechanical",
                  place_at=("seat", rob.carrier_tf(mec.handoff, mec.carrier_yaw)))
    pl.stow("Arm stowed; shuttle carries the forest under the punch", "mechanical")
    d_sh, v_sh, a_sh = C["shuttle_offset"], C["shuttle_speed"], C["shuttle_accel"]
    T_sh = trap(d_sh, v_sh, a_sh)
    pl.advance(T_sh, lambda u, tau: dict(shuttle=1.0 - trap_u(tau, T_sh, d_sh, v_sh, a_sh)), "station",
               f"Shuttle to the test position (Zaber X-LSM150A, {v_sh:.0f} mm/s)", "mechanical")
    # ---------------- S3: unloading the tested forest to the archive ----------------
    pl.seq = "S3"
    pl.wait(2.0, "S3: indentation done (time not to scale)", "wait", "mechanical")
    pl.advance(T_sh, lambda u, tau: dict(shuttle=trap_u(tau, T_sh, d_sh, v_sh, a_sh)), "station",
               "Shuttle back to the load position", "mechanical")
    pl.pick_place("pick", vm, mec.carrier_yaw, "Custom at-line indenter (tested forest)", "mechanical")
    pl.pick_place("place", pod_vias, 0.0, "Transport pod on the deck", "pod", frame="robot",
                  place_at=("pod", rob.tf(pod_p)), fid=False)
    pl.stow("Arm stowed", "mechanical")
    pl.wait(C["lid_time"], "Transport pod: lid closes", "station", "mechanical", pod_lid=0.0)
    pl.drive_to("hotel", "S3: drive to the sample hotel (archive)")
    pl.wait(C["lid_time"], "Pod and hotel lids open", "station", "hotel", pod_lid=1.0, hotel_lid=1.0)
    pl.pick_place("pick", pod_vias, 0.0, "Transport pod on the deck", "pod", frame="robot", fid=False)
    ax_, ay_, az_ = pl.hotel_pos(cell.hotel_archive)
    pl.pick_place("place", [(ax_, ay_, az_ + 160.0), (ax_, ay_, az_)], 0.0, "Sample hotel, archive pocket", "hotel",
                  place_at=("hotel", rob.carrier_tf((ax_, ay_, az_), 0.0)))
    pl.stow("Arm stowed", "hotel")
    pl.wait(C["lid_time"], "Lids close", "station", "hotel", pod_lid=0.0, hotel_lid=0.0)
    # ---------------- S4: docking to charge ----------------
    pl.seq = "S4"
    pl.drive_to("charger", "S4: drive to the MiR Charge 48V")
    pl.wait(3.0, "Pads on the contacts; CAN handshake, then charging starts", "wait", "charger")
    return pl


def carrier_world(s, cell, robot=None, arm=None) -> np.ndarray:
    """The carrier's planned world pose (bottom-face center frame) at a sample: in the hand, in the robot's pod, on
    the growth tray (which slides in), on the at-line shuttle's seat (which slides under the punch) or in the hotel."""
    if s.carrier == "hand":
        arm = arm or rob.Arm("ur12e")
        t0 = arm.frames(s.q, rob.arm_base_tf(rob.robot_base_tf(s.base)))[-1] @ arm.t_tool0
        return t0 @ arm.t_tcp @ rob.tf((0, 0, P["carrier_t"] / 2), rob.rpy(math.pi, 0, 0))
    M = np.asarray(s.carrier_tf, float)
    if s.carrier == "pod":
        return rob.robot_base_tf(s.base) @ M
    if s.carrier == "tray":
        return rob.tf((0.0, (1.0 - s.tray) * P["tray_protrusion"], 0.0)) @ M
    if s.carrier == "seat":
        return rob.tf((0.0, -(1.0 - s.shuttle) * cell.shuttle["travel"], 0.0)) @ M
    return M
