"""Lathe programs for the turned pieces, with a 2-D cut check (PR 70, ping E).

FreeCAD 1.0's CAM workbench has no lathe operations, so this script writes the lathe programs itself from the turned
profile cam.py measured on each piece (/tmp/cnt-fab/pieces/<pid>_profile.json: the outer and inner radius every 0.25 mm
along the axis). Op A1 holds the bar in the chuck and makes everything reachable from the first end; op A2 holds the
piece by its finished diameter in soft jaws, faces it to length and makes what only the second end can reach. The mill
setups cam.py posted (B, C, ...) follow.

Per op: face; center drill, drill and bore the axial holes (tap drill and a tap for small threads, a single-point
thread for large ones); rough the outside in passes of the material's depth of cut and finish it with a 0.4 mm nose;
groove what neither end reaches; part off (or saw, for stock over 65 mm or a bought rod that needs no turning).
Paths are the insert's nose center (LinuxCNC tool orientation 9), in diameter mode (G7), constant surface speed (G96)
with a 3000 rpm cap, feed per revolution (G95). Threads are explicit G33 passes; small threads are tapped by hand with
a tailstock tap holder at a program stop (M0).

The check sweeps every feed move of both ops over the piece's (z, r) half-section: outside tools cut everything outside
the lowest point the nose reaches at each z, inside tools everything inside the highest, drills to their cone. Reported
per piece: gouges (piece material removed, mm), material left (mm), and rapid moves that pass through material.

    /tmp/cadvenv/bin/python fab/lathe.py [pid ...]  -> fab/gcode/<pid>_A1.ngc, _A2.ngc, fab/out/lathe/<pid>.json,
                                                       fab/img/lathe-check.png
"""
from __future__ import annotations

import json
import math
import os
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pieces as P  # noqa: E402
import tools as T  # noqa: E402

SCR = pathlib.Path(os.environ.get("CNT_FAB_SCRATCH", "/tmp/cnt-fab"))
OUT = HERE / "out" / "lathe"
GDIR = HERE / "gcode"
RPM_MAX = 3000
RAPID = 6000.0          # mm/min
TOOL_CHANGE_S = 6.0
FACE_ALLOW = 1.0        # mm faced off the bar end in A1
LEN_ALLOW = 0.5         # mm left on length for A2 to face off
SAW_ALLOW = 1.5         # mm per end when the blank is sawn
BLADE = 3.0             # grooving and parting blade width
PART_MAX_D = 65.0       # largest stock the blade parts off; larger stock is sawn
LT = {
    1: dict(name="CNMG 432 80 deg carbide insert, 0.8 mm nose, MCLNR right-hand holder (rough and face)", kind="od",
            rn=0.8),
    2: dict(name="VNMG 331 35 deg carbide insert, 0.4 mm nose, MVJNR holder (finish profile)", kind="od", rn=0.4),
    3: dict(name="3 mm grooving and parting blade, carbide insert", kind="blade", rn=0.2, w=BLADE),
    4: dict(name="16 mm carbide-shank boring bar, CCMT 0.4 mm nose (bores from 20 mm, 64 mm deep)", kind="id", rn=0.4,
            min_d=20.0, reach=64.0),
    5: dict(name="small carbide boring bar, 0.2 mm nose (bores from 5 mm, 24 mm deep)", kind="id", rn=0.2,
            min_d=5.0, reach=24.0),
    6: dict(name="#3 center drill, 60 deg (6.35 mm body)", kind="drill", d=3.175, angle=60.0),
    7: dict(name="internal threading bar, 60 deg partial-profile insert (bores from 16 mm)", kind="thread", rn=0.05,
            min_d=16.0),
}
# cutting data per material: rough and finish feed (mm/rev), boring rough/finish, parting, drill surface speed (m/min)
# and drill feed per mm of diameter; surface speed and depth of cut come from tools.MAT (DAL's lathe columns)
CUT = {"6061": dict(f_r=0.25, f_f=0.10, b_r=0.15, b_f=0.08, f_p=0.06, vc_dr=60.0, f_dr=0.02),
       "304": dict(f_r=0.20, f_f=0.08, b_r=0.12, b_f=0.06, f_p=0.04, vc_dr=15.0, f_dr=0.012),
       "ceramic": dict(f_r=0.08, f_f=0.05, b_r=0.05, b_f=0.04, f_p=0.02, vc_dr=20.0, f_dr=0.005)}
# internal threads that are too big to tap: major diameter (mm), pitch (mm)
BIG_THREADS = {"SM2 (2.035-40)": (51.689, 25.4 / 40)}


# ---------------------------------------------------------------------------------------------------------------- geometry
def load_profile(pid):
    pr = json.loads((SCR / "pieces" / (pid + "_profile.json")).read_text())
    z = np.array(pr["z"], float)
    return z, np.array(pr["r_out"], float), np.array(pr["r_in"], float), float(pr["zmin"]), float(pr["zmax"])


def runs(z, r, tol=0.02):
    """constant-radius runs [z0, z1, r] along z (ascending)"""
    out = []
    for i in range(len(z)):
        if out and abs(out[-1][2] - r[i]) < tol:
            out[-1][1] = z[i]
        else:
            out.append([z[i], z[i], r[i]])
    # extend each run to the next run's start (slices sit at the middle of 0.25 mm bands)
    for a, b in zip(out[:-1], out[1:]):
        m = 0.5 * (a[1] + b[0])
        a[1], b[0] = m, m
    return out


def orient(z, ro, ri, zmin, zmax, face_at_max):
    """(depth from the A1 face, r_out, r_in) with depth ascending into the piece"""
    d = (zmax - z) if face_at_max else (z - zmin)
    k = np.argsort(d)
    return d[k], ro[k], ri[k]


def envelopes(d, ro, ri):
    """outside a right-hand tool reaches from this end: radius never smaller than anything nearer the face;
    inside a boring bar reaches: radius never larger than anything nearer the face (and nothing past a solid slice)"""
    env_o = np.maximum.accumulate(ro)
    env_i = np.minimum.accumulate(np.where(ri > 0, ri, 0.0))
    return env_o, env_i


def score(d, ro, ri):
    eo, ei = envelopes(d, ro, ri)
    return float(np.sum(eo - ro) + np.sum(ri - ei))


# ------------------------------------------------------------------------------------------------------------- G-code
class Prog:
    def __init__(self, title, mat):
        self.lines = ["%", "(%s)" % title, "(posted by fab/lathe.py: nose-center paths, LinuxCNC tool orientation 9)",
                      "G18 G7 G21 G90 G40 G80 G95", "G54"]
        self.mat = mat
        self.pos = [None, None]          # x (diameter), z
        self.tool = None
        self.moves = []                  # dict(tool, rapid, p0=(x, z), p1, f mm/rev, css vc or None, rpm)
        self.ops = []
        self.op = None
        self.vc = None
        self.rpm = None

    def begin(self, label, tool, vc=None, rpm=None):
        self.ops.append(dict(label=label, tool=tool, tool_name=LT[tool]["name"] if tool in LT else TD[tool]["name"],
                             vc=vc, rpm=rpm, cut_min=0.0, rapid_min=0.0))
        self.op = self.ops[-1]
        self.lines.append("(begin operation: %s)" % label)
        if tool != self.tool:
            self.lines += ["M5", "M9", "G0 X%.3f Z%.3f" % (self.safe_x, self.safe_z), "T%d M6" % tool, "G43"]
            self.tool = tool
            self.pos = [self.safe_x, self.safe_z]
            self.op["tool_change"] = True
        if vc:
            self.lines += ["G96 D%d S%d M3" % (RPM_MAX, vc), "M8"]
            self.vc, self.rpm = vc, None
        else:
            self.lines += ["G97 S%d M3" % rpm, "M8"]
            self.vc, self.rpm = None, rpm

    def _mv(self, rapid, x, z, f=None):
        x = self.pos[0] if x is None else x
        z = self.pos[1] if z is None else z
        p0 = tuple(self.pos)
        if rapid:
            self.lines.append("G0 X%.3f Z%.3f" % (x, z))
        else:
            self.lines.append("G1 X%.3f Z%.3f F%.3f" % (x, z, f))
        if p0[0] is not None:
            self.moves.append(dict(tool=self.tool, rapid=rapid, p0=p0, p1=(x, z), f=f, vc=self.vc, rpm=self.rpm,
                                   op=self.op["label"]))
            self._time(self.moves[-1])
        self.pos = [x, z]

    def g0(self, x=None, z=None):
        self._mv(True, x, z)

    def g1(self, x=None, z=None, f=0.1):
        self._mv(False, x, z, f)

    def thread_pass(self, x, z_end, pitch):
        """one G33 pass at diameter x from the current z to z_end"""
        p0 = tuple(self.pos)
        self.lines.append("G33 Z%.3f K%.4f" % (z_end, pitch))
        self.moves.append(dict(tool=self.tool, rapid=False, p0=p0, p1=(x, z_end), f=pitch, vc=None, rpm=self.rpm,
                               op=self.op["label"]))
        self._time(self.moves[-1])
        self.pos = [x, z_end]

    def comment(self, s):
        self.lines.append("(%s)" % s)

    def stop(self, s):
        self.lines += ["M5", "M9", "(%s)" % s, "M0"]
        self.op["manual_min"] = self.op.get("manual_min", 0.0) + 2.0

    def _time(self, mv):
        (x0, z0), (x1, z1) = mv["p0"], mv["p1"]
        L = math.hypot((x1 - x0) / 2.0, z1 - z0)
        if mv["rapid"]:
            self.op["rapid_min"] += L / RAPID
            return
        # time per mm at the feed per rev and the spindle speed at each point (constant surface speed, capped)
        n = 12
        t = 0.0
        for s in (np.arange(n) + 0.5) / n:
            dx = abs(x0 + s * (x1 - x0))
            if mv["vc"]:
                rpm = min(RPM_MAX, 1000.0 * mv["vc"] / (math.pi * max(dx, 1e-3)))
            else:
                rpm = mv["rpm"]
            t += (L / n) / (mv["f"] * rpm)
        self.op["cut_min"] += t

    def end(self):
        self.lines += ["M5", "M9", "G0 X%.3f Z%.3f" % (self.safe_x, self.safe_z), "M2", "%"]
        return "\n".join(self.lines) + "\n"


TD = {}  # drill T numbers 20 and up for this piece


def drill_t(d):
    for t, v in TD.items():
        if abs(v["d"] - d) < 1e-6:
            return t
    t = 20 + len(TD)
    TD[t] = dict(name="%.2f mm drill (%s), HSS-Co, 118 deg" % (d, "stub" if d < 3 else "jobber"), kind="drill", d=d,
                 angle=118.0)
    return t


def drill_rpm(d, mat):
    return int(min(RPM_MAX, 1000.0 * CUT[mat]["vc_dr"] / (math.pi * d)) // 10 * 10)


def drill_feed(d, mat):
    return round(min(0.2, max(0.02, CUT[mat]["f_dr"] * d)), 3)


# ---------------------------------------------------------------------------------------------------------- one end
def bore_features(depth, env_i, z_done=0.0):
    """inside work from this end: [(d0, d1, r)] runs of the reachable bore, from the face inward, beyond z_done"""
    rr = runs(depth, env_i)
    return [r for r in rr if r[2] > 0.05 and r[1] > z_done + 0.05]


def thread_match(runs_i):
    """modeled threads in a bore: a run at a thread's major diameter followed by one at its tap drill, or a lone run at a
    major diameter (the major-diameter convention). Returns (name, major, tap drill, depth, drill depth) or None"""
    if not runs_i:
        return None
    first = runs_i[0]
    dia = 2 * first[2]
    for name, (maj, pitch) in BIG_THREADS.items():
        if abs(dia - maj) < 0.15:
            return dict(name=name, major=maj, pitch=pitch, depth=first[1], kind="single-point")
    for name, maj in T.MAJOR.items():
        if abs(dia - maj) < 0.03:
            tap = T.TAP_DRILL[name]
            if len(runs_i) > 1 and abs(2 * runs_i[1][2] - tap) < 0.08:
                return dict(name=name, major=maj, tap=tap, depth=first[1], drill_depth=runs_i[1][1], kind="tap")
            return dict(name=name, major=maj, tap=tap, depth=first[1], drill_depth=first[1], kind="tap",
                        lone=True)
    return None


def program_end(prog, mat, depth, ro, ri, L, stock_r, od_from, have_i_prev, notes, first, grip=0.0, face_stock=None):
    """one op: face, inside work, outside work. depth/ro/ri are seen from this end (depth 0 = the finished face).
    od_from: radius to turn the outside down from (stock or what the other op left), per slice.
    Returns the outer and inner radii this op leaves, per slice."""
    c = CUT[mat]
    vc, doc = T.MAT[mat][2], T.MAT[mat][3]
    eo, ei = envelopes(depth, ro, ri)
    out_o = od_from.copy()
    out_i = np.zeros_like(ri) if first else None
    r_bar = float(od_from.max())
    xs = 2 * r_bar + 4.0
    prog.safe_x, prog.safe_z = xs + 20.0, 50.0
    # 1. face
    if face_stock is None:
        face_stock = FACE_ALLOW if first else LEN_ALLOW
    inner_face = 0.0
    prog.begin("Face to Z0 (%.1f mm off)" % face_stock, 1, vc=vc)
    rn = LT[1]["rn"]
    zz = face_stock
    while True:
        zz = max(0.0, zz - min(doc, 2 * rn - 0.1))
        prog.g0(xs, zz + rn + 1.0)
        prog.g0(xs, zz + rn)
        prog.g1(2 * (inner_face - rn) if inner_face else -2 * rn, zz + rn, f=c["f_r"] if zz > 0 else c["f_f"])
        prog.g0(None, zz + rn + 1.0)
        if zz <= 0.0:
            break
    # 2. inside: center drill, drill, bore, thread
    bores = bore_features(depth, ei)
    if have_i_prev is not None:
        # what the first op already made (a through bore) is not made again
        bores = [b for b in bores if not (have_i_prev[(depth >= b[0]) & (depth <= b[1])] >= b[2] - 0.03).all()]
    th = thread_match(bores)
    if bores:
        deepest = max(b[1] for b in bores)
        rmin = min(b[2] for b in bores)
        bore_through = deepest >= L - 0.3
        dmin = 2 * rmin
        if th and th["kind"] == "tap":
            drill_d = T.std_drill(th["tap"], tap=True)
            ddepth = th["drill_depth"]
            if th.get("lone") and ddepth < L - 0.3:
                # a blind hole drawn at the major diameter: full thread stops 3 pitches short of the drilled bottom
                pitch = T.PITCH_MM.get(th["name"], 0.7)
                th["depth"] = round(max(1.0, ddepth - 3 * pitch), 2)
        else:
            # drill to size if the bore is one standard drill size, else a pilot for the boring bar
            single = len(bores) == 1
            sd = T.std_drill(dmin)
            if single and abs(sd - dmin) < 0.03 and dmin <= 13.0:
                drill_d = sd
            else:
                drill_d = T.std_drill(min(25.0, max(3.0, 0.75 * dmin)))
                if drill_d >= dmin - 0.3:
                    drill_d = T.std_drill(dmin - 1.0)
            ddepth = deepest
        if bore_through:
            ddepth = L + (LEN_ALLOW + 1.5 if first else 1.0)
        # center drill and drill, unless the first op's through hole already serves as the pilot
        prev_ok = have_i_prev is not None and (have_i_prev[depth <= min(ddepth, L)] >= drill_d / 2 - 0.01).all()
        if out_i is None:
            out_i = np.zeros_like(ri) if have_i_prev is None else have_i_prev.copy()
        if not prev_ok:
            prog.begin("Center drill", 6, rpm=min(RPM_MAX, drill_rpm(6.0, mat) * 2))
            prog.g0(0.0, 3.0)
            prog.g1(0.0, -2.5, f=0.05)
            prog.g0(0.0, 3.0)
            t = drill_t(drill_d)
            k = 0.5 * drill_d / math.tan(math.radians(59.0))
            prog.begin("Drill %.2f mm, %.1f mm deep%s" % (drill_d, ddepth, " (through)" if bore_through else ""), t,
                       rpm=drill_rpm(drill_d, mat))
            peck = max(1.0, drill_d)
            zz = 0.0
            prog.g0(0.0, 2.0)
            while zz < ddepth + k - 1e-6:
                zz = min(ddepth + k, zz + peck)
                prog.g1(0.0, -zz, f=drill_feed(drill_d, mat))
                prog.g0(0.0, 2.0)
                if zz < ddepth + k - 1e-6:
                    prog.g0(0.0, -(zz - 0.5))
            out_i = np.maximum(out_i, np.where(depth <= ddepth, drill_d / 2, 0.0))
        else:
            t = None
        # bore what the drill did not make: each run with the bar that fits it, as deep as the bar reaches
        if not (th and th["kind"] == "tap"):
            target_i = np.where(depth <= deepest, ei, 0.0)
            if th and th["kind"] == "single-point":
                minor = th["major"] - 1.0825 * th["pitch"]
                target_i = np.where(depth <= th["depth"], minor / 2, target_i)
            rr = [b for b in runs(depth, target_i) if b[2] > 0.05]
            todo = [b for b in rr if (out_i[(depth >= b[0]) & (depth <= b[1])] < b[2] - 0.03).any()]
            groups = []
            for b in todo:
                bt = 4 if 2 * b[2] >= LT[4]["min_d"] else 5
                if groups and groups[-1][0] == bt and abs(groups[-1][1][-1][1] - b[0]) < 1e-6:
                    groups[-1][1].append(b)
                else:
                    groups.append((bt, [b]))
            for bt, grp in groups:
                reach, rnb = LT[bt]["reach"], LT[bt]["rn"]
                if grp[0][0] >= reach - 0.5:
                    notes.append("the %.2f mm bore %.1f mm in is past the %s's %.0f mm reach from this end" % (
                        2 * grp[0][2], grp[0][0], "boring bar" if bt == 4 else "small boring bar", reach))
                    continue
                if grp[-1][1] > reach:
                    notes.append("the %.2f mm bore runs %.1f mm in, past the %s's %.0f mm reach: bored to %.0f mm" % (
                        2 * grp[-1][2], grp[-1][1], "boring bar" if bt == 4 else "small boring bar", reach, reach))
                s0 = grp[0][0]
                seg = (depth >= s0) & (depth <= min(grp[-1][1], reach))
                r_app = float(out_i[depth <= max(s0, 0.3)].min()) if (depth <= max(s0, 0.3)).any() else drill_d / 2
                r_app = max(0.0, r_app - rnb - 0.3)
                prog.begin("Bore %s" % ", ".join("%.2f x %.1f" % (2 * b[2], b[1] - b[0]) for b in grp), bt,
                           vc=int(vc * 0.8))
                r_now = float(out_i[seg].min())
                r_top = max(b[2] for b in grp)
                while r_now < r_top - 0.2 - 1e-6:
                    r_now = min(r_top - 0.2, r_now + doc)
                    deep = [b for b in grp if b[2] >= r_now + 0.2 - 1e-6]
                    if not deep:
                        continue
                    zend = min(deep[-1][1], reach)
                    zst = -s0 + (rnb if s0 > 0 else 2.0)
                    prog.g0(2 * r_app, 2.0)
                    prog.g0(2 * r_app, zst)
                    prog.g1(2 * (r_now - rnb), zst, f=c["b_r"])
                    prog.g1(2 * (r_now - rnb), -zend + rnb, f=c["b_r"])
                    prog.g1(2 * max(r_app, r_now - rnb - 0.5), -zend + rnb + 0.5, f=c["b_r"])
                    prog.g0(2 * r_app, None)
                    prog.g0(None, 2.0)
                # finish along the runs, stepping in at each shoulder
                zst = -s0 + (rnb if s0 > 0 else 1.0)
                prog.g0(2 * r_app, 2.0)
                prog.g0(2 * r_app, zst)
                prog.g1(2 * (grp[0][2] - rnb), zst, f=c["b_f"])
                for j, b in enumerate(grp):
                    zend = min(b[1], reach)
                    last = j + 1 == len(grp) or zend >= reach
                    through_end = last and b[1] >= L - 0.3 and zend >= b[1]
                    prog.g1(2 * (b[2] - rnb), -zend + (-0.5 if through_end else rnb), f=c["b_f"])
                    if last:
                        break
                    prog.g1(2 * (grp[j + 1][2] - rnb), None, f=c["b_f"])
                prog.g1(2 * r_app, None, f=c["b_f"])
                prog.g0(None, 2.0)
                out_i = np.where(seg, np.maximum(out_i, target_i), out_i)

        # threads
        if th and th["kind"] == "tap":
            prog.begin("Tap %s, %.1f mm deep, by hand with the tailstock tap holder" % (th["name"], th["depth"]),
                       t if t is not None else drill_t(drill_d),
                       rpm=50)
            prog.stop("tap %s to %.1f mm full thread with the tailstock tap holder, spindle off" %
                      (th["name"], th["depth"]))
            out_i = np.maximum(out_i, np.where(depth <= th["depth"], th["major"] / 2, out_i))
            if th.get("lone"):
                notes.append("the %.2f mm hole is read as %s (the model draws threads at their major diameter); if it "
                             "is a plain hole, drill %.2f and skip the tap" % (th["major"], th["name"], th["major"]))
        elif th and th["kind"] == "single-point":
            p = th["pitch"]
            h = 0.5413 * p
            minor = th["major"] - 1.0825 * p
            prog.begin("Thread %s internal, %.2f mm deep (G33 passes)" % (th["name"], th["depth"]), 7,
                       rpm=int(min(400, 1000.0 * 60 / (math.pi * th["major"]))))
            zend = -(th["depth"] - 1.0)
            npass = 6
            prog.g0(minor - 1.0, 4.0)
            for k in range(1, npass + 3):
                dep = h * math.sqrt(min(k, npass) / npass)
                x = minor + 2 * dep
                prog.g0(x, 4.0)
                prog.thread_pass(x, zend, p)
                prog.g0(minor - 1.0, zend)
                prog.g0(None, 4.0)
            notes.append("the %s thread runs to %.1f mm full depth; its last 1 mm is runout against the next shoulder "
                         "(a 1 mm relief groove over the major diameter would carry it to %.2f mm)" %
                         (th["name"], th["depth"] - 1.0, th["depth"]))
            out_i = np.maximum(out_i, np.where(depth <= th["depth"] - 1.0, th["major"] / 2, out_i))
    # 3. outside: rough and finish the envelope from this end, beyond the grip
    zlim = L - grip if grip else L + (LEN_ALLOW if first else 0.0)
    tgt = eo.copy()
    turn = (od_from - tgt) > 0.05
    turn &= depth <= zlim
    if turn.any():
        rn1 = LT[1]["rn"]
        prog.begin("Rough outside to %.1f mm over size" % 0.4, 1, vc=vc)
        r_now = float(od_from[turn].max())
        r_floor = float(tgt[turn].min()) + 0.2
        step = min(doc, 2 * rn1 - 0.1)
        while r_now > r_floor + 1e-6:
            r_now = max(r_floor, r_now - step)
            ok = (tgt + 0.2 <= r_now + 1e-6) & (depth <= zlim)
            last = int(np.argmin(ok)) if not ok.all() else len(ok)
            if last == 0:
                continue
            zend = float(depth[last - 1]) + (0.12 - 0.2 if last < len(ok) else 0.0)
            if last == len(ok):
                zend = zlim
            prog.g0(2 * (r_now + rn1) + 1.0, rn1 + 1.0)
            prog.g0(2 * (r_now + rn1), rn1 + 1.0)
            prog.g1(2 * (r_now + rn1), -zend + rn1, f=c["f_r"])
            prog.g1(2 * (r_now + rn1) + 1.0, -zend + rn1 + 0.5, f=c["f_r"])
            prog.g0(None, rn1 + 1.0)
        # finish with the 0.4 mm nose along the envelope, stepping out at each shoulder
        rn2 = LT[2]["rn"]
        prog.begin("Finish outside", 2, vc=int(vc * 1.15))
        rr = runs(depth, np.where(depth <= zlim, tgt, tgt))
        rr = [b for b in rr if b[0] <= zlim]
        prog.g0(2 * (rr[0][2] + rn2) - 1.0, rn2 + 1.0)
        prog.g1(2 * (rr[0][2] + rn2), rn2 - 0.2, f=c["f_f"])
        for j, b in enumerate(rr):
            zend = min(b[1], zlim)
            prog.g1(2 * (b[2] + rn2), -zend + (rn2 if j + 1 < len(rr) and zend < zlim else 0.0), f=c["f_f"])
            if j + 1 < len(rr) and zend < zlim:
                prog.g1(2 * (rr[j + 1][2] + rn2), None, f=c["f_f"])
        prog.g1(2 * (rr[-1][2] + rn2) + 1.0, None, f=c["f_f"])
        prog.g0(None, rn2 + 1.0)
        out_o = np.where(turn | ((depth <= zlim) & (od_from > tgt)), np.minimum(od_from, tgt), od_from)
    return out_o, (out_i if out_i is not None else np.zeros_like(ri)), th


def groove(prog, mat, depth, ro, have_o, notes):
    """plunge grooves where the outside is still over size after both ends (3 mm blade, controlled point at the blade's
    + side corner)"""
    c = CUT[mat]
    over = (have_o - ro) > 0.1
    if not over.any():
        return have_o
    rr = runs(depth, np.where(over, ro, -1.0))
    vc = int(T.MAT[mat][2] * 0.6)
    prog.begin("Groove what neither end reaches", 3, vc=vc)
    for z0, z1, r in rr:
        if r < 0:
            continue
        width = z1 - z0
        if width < BLADE - 0.05:
            notes.append("a %.2f mm wide groove at %.1f mm is narrower than the 3 mm blade: not programmed" %
                         (width, z0))
            continue
        top = float(have_o[(depth >= z0) & (depth <= z1)].max())
        zs = list(np.arange(-z0, -(z1 - BLADE) - 1e-6, -(BLADE - 0.5))) + [-(z1 - BLADE)]
        for zc in zs:
            prog.g0(2 * top + 2.0, zc)
            prog.g1(2 * r, zc, f=c["f_p"])
            prog.g0(2 * top + 2.0, zc)
        have_o = np.where((depth >= z0) & (depth <= z1), r, have_o)
    return have_o


def part_off(prog, mat, L, r_bar, bore_r):
    c = CUT[mat]
    prog.begin("Part off at %.1f mm (%.1f mm left for A2 to face)" % (L + LEN_ALLOW, LEN_ALLOW), 3,
               vc=int(T.MAT[mat][2] * 0.6))
    zc = -(L + LEN_ALLOW)
    x_end = max(-0.4, 2 * bore_r - 1.0) if bore_r > 0 else -0.4
    prog.g0(2 * r_bar + 2.0, zc)
    x = 2 * r_bar
    while x > x_end + 1e-6:
        x = max(x_end, x - 6.0)
        prog.g1(x, zc, f=c["f_p"])
        if x > x_end + 1e-6:
            prog.g0(x + 0.5, zc)
            prog.g0(x + 0.1, zc)
    prog.g0(2 * r_bar + 2.0, zc)


# ------------------------------------------------------------------------------------------------------------ check
def check(pid, z, ro, ri, zmin, zmax, face_at_max, progs, ext, res=0.02):
    """sweep both ops' feed moves over the (z, r) half-section in the piece's own z"""
    zg = np.arange(zmin - 8.0, zmax + 8.0, res)
    # what each op's tools reach, per z: lowest outside point and highest inside point
    H_od = np.full(len(zg), np.inf)
    H_id = np.full(len(zg), -np.inf)
    rapid_hits = []
    # the stock's axial extent: the A1 end's facing allowance to the far end's (sawn) or the bar running on (parted)
    a1, far, far2 = ext
    if face_at_max:
        exist_ops = [(zg <= zmax + a1) & (zg >= zmin - far), (zg <= zmax + 0.01) & (zg >= zmin - far2)]
    else:
        exist_ops = [(zg >= zmin - a1) & (zg <= zmax + far), (zg >= zmin - 0.01) & (zg <= zmax + far2)]
    for op, (prog, a_end) in enumerate(progs):
        exist = exist_ops[op]
        def to_z(zl):
            # lathe z (0 at this op's face, piece toward -z) -> piece z
            if (face_at_max and a_end) or (not face_at_max and not a_end):
                return zmax + zl
            return zmin - zl
        tools = {**LT, **TD}
        for mv in prog.moves:
            tl = tools[mv["tool"]]
            (x0, z0), (x1, z1) = mv["p0"], mv["p1"]
            n = max(2, int(math.hypot((x1 - x0) / 2, z1 - z0) / res) + 1)
            s = np.linspace(0, 1, n)
            rc = np.abs(x0 + s * (x1 - x0)) / 2.0 * np.sign(x0 + s * (x1 - x0) + 1e-12)
            zc = to_z(z0 + s * (z1 - z0))
            if mv["rapid"]:
                # rapid through material: outside tools hit what is outside their nose, inside tools what is inside
                hit = 0
                for r_, z_ in zip(rc, zc):
                    i = int(round((z_ - zg[0]) / res))
                    if i < 0 or i >= len(zg):
                        continue
                    z_here = zg[i]
                    if not exist[i]:
                        continue
                    o = min(H_od[i], progs_stock[pid])
                    inner = max(H_id[i], 0.0)
                    if o <= inner:
                        continue
                    if tl["kind"] in ("od", "blade") and o > r_ + tl.get("rn", 0) + 0.05 and r_ > inner:
                        hit += 1
                    if tl["kind"] in ("id", "drill", "thread") and r_ - 0.05 > inner and r_ < o:
                        hit += 1
                if hit:
                    rapid_hits.append(dict(op="A%d" % (op + 1), label=mv["op"], points=hit))
                continue
            if tl["kind"] in ("od",):
                rn = tl["rn"]
                for r_, z_ in zip(rc, zc):
                    i0, i1 = int((z_ - rn - zg[0]) / res), int((z_ + rn - zg[0]) / res) + 1
                    dz = zg[i0:i1] - z_
                    lo = r_ - np.sqrt(np.maximum(rn * rn - dz * dz, 0.0))
                    np.minimum(H_od[i0:i1], np.where(np.abs(dz) <= rn, lo, np.inf), out=H_od[i0:i1])
            elif tl["kind"] == "blade":
                w = tl["w"]
                for r_, z_ in zip(rc, zc):
                    # controlled point at the blade's + side corner: the blade spans w toward -z in lathe coordinates
                    za, zb = sorted((z_, z_ + (-w if to_z(-1.0) < to_z(0.0) else w)))
                    i0, i1 = int((za - zg[0]) / res), int((zb - zg[0]) / res) + 1
                    np.minimum(H_od[i0:i1], r_, out=H_od[i0:i1])
            elif tl["kind"] in ("id", "thread"):
                rn = tl["rn"]
                for r_, z_ in zip(rc, zc):
                    i0, i1 = int((z_ - rn - zg[0]) / res), int((z_ + rn - zg[0]) / res) + 1
                    dz = zg[i0:i1] - z_
                    hi = r_ + np.sqrt(np.maximum(rn * rn - dz * dz, 0.0))
                    np.maximum(H_id[i0:i1], np.where(np.abs(dz) <= rn, hi, -np.inf), out=H_id[i0:i1])
            elif tl["kind"] == "drill":
                rd = tl["d"] / 2
                kk = 1.0 / math.tan(math.radians(tl["angle"] / 2))
                # the drill occupies r <= rd behind its deepest tip (toward this op's face), with its point cone
                face_dir = 1.0 if to_z(1.0) > to_z(0.0) else -1.0
                z_tip = zc[0] if (zc[0] - zc[-1]) * face_dir < 0 else zc[-1]
                behind = (zg - z_tip) * face_dir
                # only the full-diameter body: the point's cone past a flat-bottomed modeled hole is expected
                np.maximum(H_id, np.where(behind >= rd * kk, rd, -np.inf), out=H_id)
    # compare with the piece
    zz = np.clip(zg, zmin, zmax)
    idx = np.clip(np.round(np.interp(zz, z, np.arange(len(z)))).astype(int), 0, len(z) - 1)
    r_o, r_i = ro[idx], ri[idx]
    # slices are 0.25 mm apart: skip 0.2 mm either side of each step in the profile
    near = np.zeros(len(zg), bool)
    for i in np.nonzero((np.abs(np.diff(ro)) > 0.02) | (np.abs(np.diff(ri)) > 0.02))[0]:
        near |= np.abs(zg - 0.5 * (z[i] + z[i + 1])) < 0.2
    inside_piece = (zg >= zmin + 0.13) & (zg <= zmax - 0.13) & ~near
    gouge_o = np.where(inside_piece, r_o - np.minimum(H_od, 1e9), -1)
    gouge_i = np.where(inside_piece & (r_o > 0), np.maximum(H_id, 0) - r_i, -1)
    left_o = np.where(inside_piece, np.minimum(H_od, progs_stock[pid]) - r_o, -1)
    left_i = np.where(inside_piece & (r_i > 0), r_i - np.maximum(H_id, 0), -1)
    # material past the piece's ends (faced off, parted) must be gone
    ends = ((zg < zmin - 0.05) | (zg > zmax + 0.05)) & exist_ops[1]
    end_left = np.where(ends, np.minimum(H_od, progs_stock[pid]) - np.maximum(H_id, 0), -1)
    tol = 1.5 * res + 0.02
    return dict(gouge_outside_mm=round(float(max(0, gouge_o.max())), 3) if gouge_o.max() > tol else 0.0,
                gouge_inside_mm=round(float(max(0, gouge_i.max())), 3) if gouge_i.max() > tol else 0.0,
                left_outside_mm=round(float(max(0, left_o.max())), 3) if left_o.max() > tol else 0.0,
                left_inside_mm=round(float(max(0, left_i.max())), 3) if left_i.max() > tol else 0.0,
                left_on_ends_mm=round(float(max(0, end_left.max())), 3) if end_left.max() > tol else 0.0,
                rapid_hits=rapid_hits,
                _arrays=(zg, H_od, H_id, r_o, r_i))


progs_stock = {}


# ------------------------------------------------------------------------------------------------------------ driver
def run(pc):
    TD.clear()
    pid = pc["pid"]
    z, ro, ri, zmin, zmax = load_profile(pid)
    mat = pc["mat"] if pc["mat"] in CUT else "304"
    L = zmax - zmin
    kind, D = pc["stock"][0], float(pc["stock"][1])
    r_stock = D / 2
    progs_stock[pid] = r_stock
    notes = []
    if ro.max() > r_stock + 0.01:
        notes.append("the turned envelope (%.2f mm diameter) is larger than the %.2f mm stock" % (2 * ro.max(), D))
    # pick the end to start from: the one that leaves less for the second op
    dA, oA, iA = orient(z, ro, ri, zmin, zmax, True)
    dB, oB, iB = orient(z, ro, ri, zmin, zmax, False)
    face_at_max = score(dA, oA, iA) <= score(dB, oB, iB)
    d1, o1, i1 = (dA, oA, iA) if face_at_max else (dB, oB, iB)
    no_turn = abs(r_stock - ro.max()) < 0.06 and (np.abs(ro - ro.max()) < 0.06).all()
    disc = "disc" in pc["stock"][2] or "lasered" in pc["stock"][2]
    sawn = no_turn or disc or D > PART_MAX_D
    # op A1
    p1 = Prog("%s %s, op A1: lathe, first end (%s %s)" % (pid, pc["name"], pc["mat"], pc["stock"][2]), mat)
    od_from = np.full_like(o1, r_stock)
    grip1 = 0.0
    if sawn:
        p1.comment("blank: %s; %s to %.1f mm long (%.1f mm per end to face)" % (
            pc["stock"][2], "saw" if not disc else "lasered disc, faced", L + 2 * SAW_ALLOW, SAW_ALLOW))
        grip1 = min(0.4 * L, 12.0) if not disc else 0.5 * L
    have_o1, have_i1, th1 = program_end(p1, mat, d1, o1, i1, L, r_stock, od_from, None, notes, True, grip=grip1,
                                        face_stock=SAW_ALLOW if sawn else FACE_ALLOW)
    if not sawn:
        part_off(p1, mat, L, r_stock, float(i1[-1]) if i1[-1] > 0 else 0.0)
    g1 = p1.end()
    # op A2: flip; everything seen from the other end
    d2, o2, i2 = d1[::-1].copy(), o1[::-1].copy(), i1[::-1].copy()
    d2 = L - d2
    p2 = Prog("%s %s, op A2: lathe, second end (soft jaws on the finished diameter)" % (pid, pc["name"]), mat)
    grip2 = min(max(6.0, 0.4 * L), 0.6 * L)
    od2 = have_o1[::-1].copy()
    have_o2, have_i2, th2 = program_end(p2, mat, d2, o2, i2, L, r_stock, od2, have_i1[::-1].copy(), notes, False,
                                        grip=grip2, face_stock=SAW_ALLOW if sawn else LEN_ALLOW)
    if ((have_o2 - o2) > 0.1).any():
        have_o2 = groove(p2, mat, d2, o2, have_o2, notes)
    g2 = p2.end()
    GDIR.mkdir(exist_ok=True)
    (GDIR / (pid + "_A1.ngc")).write_text(g1)
    (GDIR / (pid + "_A2.ngc")).write_text(g2)
    ext = (SAW_ALLOW if sawn else FACE_ALLOW, SAW_ALLOW if sawn else 60.0, SAW_ALLOW if sawn else LEN_ALLOW)
    chk = check(pid, z, ro, ri, zmin, zmax, face_at_max, [(p1, True), (p2, False)], ext)
    ops = []
    for tag, p in (("A1", p1), ("A2", p2)):
        for o in p.ops:
            ops.append(dict(setup=pid + "_" + tag, label=o["label"], tool=o["tool"], tool_name=o["tool_name"],
                            vc_m_min=o["vc"], rpm=o["rpm"], cut_min=round(o["cut_min"], 2),
                            rapid_min=round(o["rapid_min"], 2), manual_min=o.get("manual_min", 0.0)))
    tc = sum(1 for p in (p1, p2) for o in p.ops if o.get("tool_change"))
    tot = {tag: round(sum(o["cut_min"] + o["rapid_min"] + o.get("manual_min", 0.0) for o in p.ops) +
                      TOOL_CHANGE_S / 60 * sum(1 for o in p.ops if o.get("tool_change")), 2)
           for tag, p in (("A1", p1), ("A2", p2))}
    out = dict(pid=pid, name=pc["name"], mat=pc["mat"], qty=pc["qty"], stock=pc["stock"][2], stock_d_mm=D,
               length_mm=round(L, 2), max_d_mm=round(2 * float(ro.max()), 2),
               first_end="z max" if face_at_max else "z min", blank="sawn" if sawn else "parted from the bar",
               setups=[dict(setup=pid + "_A1", machine="lathe", gcode="gcode/%s_A1.ngc" % pid, total_min=tot["A1"],
                            holding="3-jaw chuck on the bar" if not sawn else "3-jaw chuck or collet on the blank, "
                            "%.0f mm out" % (L - grip1 + 3)),
                       dict(setup=pid + "_A2", machine="lathe", gcode="gcode/%s_A2.ngc" % pid, total_min=tot["A2"],
                            holding="soft jaws bored to the A1 diameter, %.0f mm of grip" % grip2)],
               ops=ops, tools={("T%d" % k): v["name"] for k, v in {**LT, **TD}.items()
                               if any(o["tool"] == k for o in ops)},
               threads=[t for t in (th1, th2) if t], check={k: v for k, v in chk.items() if k != "_arrays"},
               notes=notes, cut_data=dict(CUT[mat], vc=T.MAT[mat][2], doc=T.MAT[mat][3], rpm_max=RPM_MAX))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / (pid + ".json")).write_text(json.dumps(out, indent=1))
    out["_arrays"] = chk["_arrays"]
    return out


def render(results, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    n = len(results)
    cols = 5
    rows = int(math.ceil(n / cols))
    fig, axs = plt.subplots(rows, cols, figsize=(cols * 3.2, rows * 2.6))
    for ax in np.ravel(axs):
        ax.axis("off")
    for ax, r in zip(np.ravel(axs), results):
        zg, H_od, H_id, r_o, r_i = r["_arrays"]
        ax.axis("on")
        ax.fill_between(zg, r_i, r_o, where=r_o > 0, color=(0.78, 0.80, 0.83), lw=0)
        ho = np.minimum(H_od, r["stock_d_mm"] / 2)
        ax.plot(zg, ho, color=(0.85, 0.33, 0.10), lw=0.8)
        ax.plot(zg, np.maximum(H_id, 0), color=(0.13, 0.35, 0.80), lw=0.8)
        c = r["check"]
        ax.set_title("%s %s\ngouge %.2f / %.2f mm, left %.2f / %.2f mm" % (
            r["pid"], r["name"][:22], c["gouge_outside_mm"], c["gouge_inside_mm"], c["left_outside_mm"],
            c["left_inside_mm"]), fontsize=7)
        ax.set_ylim(0, r["stock_d_mm"] / 2 + 1)
        ax.tick_params(labelsize=6)
    fig.suptitle("Lathe programs cut on the half-section (z along the axis, r up). Gray: the piece. Orange: lowest point "
                 "the outside tools reach. Blue: highest point the drills and boring bars reach", fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def main():
    only = sys.argv[1:]
    res = []
    for pc in P.PIECES:
        if pc.get("route") != "BYU shop" or pc["process"] not in ("lathe", "lathe+mill"):
            continue
        if only and pc["pid"] not in only:
            continue
        if not (SCR / "pieces" / (pc["pid"] + "_profile.json")).exists():
            print(pc["pid"], "no profile (run cam.py first)")
            continue
        r = run(pc)
        c = r["check"]
        print("%-6s %-28s A1 %5.1f min  A2 %5.1f min  gouge %.2f/%.2f  left %.2f/%.2f ends %.2f  rapid hits %d  %s" % (
            r["pid"], r["name"][:28], r["setups"][0]["total_min"], r["setups"][1]["total_min"],
            c["gouge_outside_mm"], c["gouge_inside_mm"], c["left_outside_mm"], c["left_inside_mm"],
            c["left_on_ends_mm"], len(c["rapid_hits"]), "; ".join(r["notes"])[:200]), flush=True)
        res.append(r)
    if res and not only:
        (HERE / "img").mkdir(exist_ok=True)
        render(res, HERE / "img" / "lathe-check.png")


if __name__ == "__main__":
    main()
