"""G-code helpers shared by cam.py, lathe.py and sim.py (PR 70, ping E).

gcode_times() and expand() are adapted from digital-alloy-lab's desktop-lpbf/analysis/machining/freecad_cam.py and
camotics_sim.py (MIT, Vertical Cloud Lab): the recount of a posted program per operation (feeds as programmed, rapids
at the mill's rapid rate, G81/G83 expanded the way LinuxCNC runs them) and the move list the voxel check cuts.
"""
from __future__ import annotations

import math
import re

WORD = re.compile(r"([A-Z])\s*([-+]?\d*\.?\d+)")
RAPID_MM_MIN = 25400.0
PECK_BACKOFF = 0.254


def clean_label(s):
    """op label without parentheses (a nested '(' or ')' ends a G-code comment early)"""
    return re.sub(r"\s*\(([^()]*)\)", r", \1", s).replace("(", "").replace(")", "")


def gcode_times(text, rapid=RAPID_MM_MIN):
    """Per operation: feed/rapid length (mm) and time (s) from posted G-code in mm/min."""
    pos = {"X": 0.0, "Y": 0.0, "Z": 0.0}
    feed = motion = cycle = None
    retract_mode = "G98"
    ops, cur, tool_changes = {}, None, 0
    for raw in text.splitlines():
        m = re.search(r"\(begin operation: (.*)\)", raw)
        if m:
            cur = ops.setdefault(m.group(1), dict(feed_mm=0.0, rapid_mm=0.0, feed_s=0.0, rapid_s=0.0))
            continue
        line = re.sub(r"\(.*?\)", "", raw).strip().upper()
        if not line or cur is None:
            continue
        words = WORD.findall(line)
        g = [float(v) for k, v in words if k == "G"]
        p = {k: float(v) for k, v in words if k != "G"}
        if "M" in p and int(p["M"]) == 6:
            tool_changes += 1
        if "F" in p:
            feed = p["F"]
        for code in g:
            if code in (0, 1, 2, 3):
                motion, cycle = int(code), None
            elif code in (81, 82, 83, 73):
                motion, cycle = None, int(code)
            elif code == 80:
                motion = cycle = None
            elif code in (98, 99):
                retract_mode = "G98" if code == 98 else "G99"

        def move(dist, is_rapid):
            if is_rapid:
                cur["rapid_mm"] += dist
                cur["rapid_s"] += dist / rapid * 60
            else:
                cur["feed_mm"] += dist
                cur["feed_s"] += dist / feed * 60 if feed else 0.0

        if cycle is not None and ("X" in p or "Y" in p or "Z" in p or "R" in p):
            init_z = pos["Z"]
            x, y = p.get("X", pos["X"]), p.get("Y", pos["Y"])
            r = p.get("R", cur.get("_r", init_z))
            cur["_r"] = r
            z = p.get("Z", cur.get("_z", init_z))
            cur["_z"] = z
            move(math.hypot(x - pos["X"], y - pos["Y"]), True)
            move(abs(init_z - r), True)
            if cycle in (83, 73) and p.get("Q", cur.get("_q")):
                q = p.get("Q", cur.get("_q"))
                cur["_q"] = q
                depth = r
                while depth > z + 1e-9:
                    nxt = max(depth - q, z)
                    move(depth - nxt + (PECK_BACKOFF if depth < r else 0.0), False)
                    depth = nxt
                    if depth > z + 1e-9:
                        move(r - depth, True)
                        move(r - depth - PECK_BACKOFF, True)
            else:
                move(r - z, False)
            back = init_z if retract_mode == "G98" else r
            move(abs(back - z), True)
            pos.update(X=x, Y=y, Z=back)
            continue
        if motion is None or not any(k in p for k in "XYZ"):
            continue
        new = {k: p.get(k, pos[k]) for k in "XYZ"}
        if motion in (0, 1):
            d = math.dist((pos["X"], pos["Y"], pos["Z"]), (new["X"], new["Y"], new["Z"]))
        else:
            cx, cy = pos["X"] + p.get("I", 0.0), pos["Y"] + p.get("J", 0.0)
            rad = math.hypot(pos["X"] - cx, pos["Y"] - cy)
            a0 = math.atan2(pos["Y"] - cy, pos["X"] - cx)
            a1 = math.atan2(new["Y"] - cy, new["X"] - cx)
            sweep = ((a0 - a1) if motion == 2 else (a1 - a0)) % (2 * math.pi)
            if sweep < 1e-9:
                sweep = 2 * math.pi
            d = math.hypot(rad * sweep, new["Z"] - pos["Z"])
        move(d, motion == 0)
        pos.update(new)
    for v in ops.values():
        for k in [k for k in v if k.startswith("_")]:
            del v[k]
    return ops, tool_changes


def expand(text):
    """Moves of a posted mill program: dicts with op, tool, rapid, p0, p1, feed, arc=(cx, cy, cw) or None.
    Canned cycles (G81/G83) are expanded as LinuxCNC runs them."""
    moves = []
    pos = [0.0, 0.0, None]
    feed = tool = op = motion = cycle = None
    rmode = 98
    cyc = {}

    def emit(rapid, tgt, arc=None):
        nonlocal pos
        p0 = list(pos)
        if p0[2] is None:
            p0[2] = max(tgt[2], 300.0)
        if tgt != p0:
            moves.append(dict(op=op, tool=tool, rapid=rapid, p0=tuple(p0), p1=tuple(tgt), feed=feed, arc=arc))
        pos = list(tgt)

    for raw in text.splitlines():
        m = re.search(r"\(begin operation: (.*)\)", raw)
        if m:
            op = m.group(1)
        line = re.sub(r"\(.*?\)", "", raw).strip().upper()
        words = WORD.findall(line)
        g = [float(v) for k, v in words if k == "G"]
        p = {k: float(v) for k, v in words if k not in "GM"}
        mcodes = [int(float(v)) for k, v in words if k == "M"]
        if 6 in mcodes and "T" in p:
            tool = int(p["T"])
        if "F" in p:
            feed = p["F"]
        new_cycle = None
        for c in g:
            if c in (0, 1, 2, 3):
                motion, cycle = int(c), None
            elif c in (81, 83):
                new_cycle = int(c)
            elif c == 80:
                cycle = None
            elif c in (98, 99):
                rmode = int(c)
        if new_cycle is not None:
            cycle = new_cycle
            cyc = dict(init_z=pos[2])
        has_xyz = any(k in p for k in "XYZ")
        if cycle is not None and (has_xyz or "R" in p):
            for k in ("R", "Q", "Z"):
                if k in p:
                    cyc[k] = p[k]
            x, y = p.get("X", pos[0]), p.get("Y", pos[1])
            r, zb, q = cyc["R"], cyc["Z"], cyc.get("Q") if cycle == 83 else None
            init_z = cyc["init_z"] if cyc.get("init_z") is not None else r
            zclear = max(init_z, r) if rmode == 98 else r
            seq = []
            if pos[2] is not None and pos[2] < r:
                seq.append((True, [pos[0], pos[1], r]))
            seq.append((True, [x, y, pos[2] if (pos[2] is not None and pos[2] >= r) else r]))
            seq.append((True, [x, y, r]))
            if q:
                depth = r
                while depth > zb + 1e-9:
                    nxt = max(depth - q, zb)
                    seq.append((False, [x, y, nxt]))
                    depth = nxt
                    if depth > zb + 1e-9:
                        seq.append((True, [x, y, r]))
                        seq.append((True, [x, y, depth + PECK_BACKOFF]))
            else:
                seq.append((False, [x, y, zb]))
            seq.append((True, [x, y, zclear]))
            for rapid, tgt in seq:
                emit(rapid, tgt)
            continue
        if motion is None or not has_xyz:
            continue
        tgt = [p.get("X", pos[0]), p.get("Y", pos[1]), p.get("Z", pos[2] if pos[2] is not None else 300.0)]
        arc = None
        if motion in (2, 3):
            arc = (pos[0] + p.get("I", 0.0), pos[1] + p.get("J", 0.0), motion == 2)
        emit(motion == 0, tgt, arc)
    return moves
