"""Short clips of reactor options B and C for the v5 re-cut (issue 84, child 1).

    xvfb-run -a -s "-screen 0 1920x1080x24" python design/growth/options/cad/anim_opts.py --what c_loading

Clips (MP4, 1920 x 1080, 24 frame/s, H.264), each with a one-sentence title per phase, direct labels and the gray
RENDER tag (Doumont rules, .claude/skills/doumont-figures/SKILL.md):

- c_loading: the robot's carrier lands on the sled at the hand-off shelf, the y arm draws the sled into the load lock,
  and the x arm pushes it through the inner gate valve into the growth furnace's hot zone. The sled's poses are
  model_c.sled_pose ('present', 'insert'), the poses model_c.check() sweeps for clearance; the carrier's last 60 mm
  down onto the sled is the gripper's place move that robot_check_c.py checks with ping A's planner. Before any frame
  is drawn, every frame's moving parts are replayed against the fixed parts (trimesh with python-fcl, then the exact
  OpenCascade overlap volume for any flagged pair); a pair outside model_c.TOUCH overlapping by more than 1 mm3 (the
  model's own interference tolerance) stops the render. The replay's table goes to out/anim_c_loading_check.md.
- c_imaging: the growth furnace is cut away down to the coupon's plane to show the camera's light path.
- b_reveal: option B's cross is cut away down to the coupon's plane to show the two heaters.
"""
from __future__ import annotations

import argparse
import dataclasses
import itertools
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pyvista as pv
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import render_opts as R  # noqa: E402

FPS = 24
MOV_C = ("x_arm_carriage", "x_arm_rod", "x_arm_key", "y_arm_carriage", "y_arm_rod", "y_arm_key", "sled", "sled_post",
         "carrier", "coupon")
X_PARTS = ("x_arm_carriage", "x_arm_rod", "x_arm_key")
Y_PARTS = ("y_arm_carriage", "y_arm_rod", "y_arm_key")


def ease(s: float) -> float:
    """Smooth start and stop (cubic)."""
    s = min(max(s, 0.0), 1.0)
    return s * s * (3 - 2 * s)


def encode(frames_dir: Path, out: Path):
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(frames_dir / "f%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart", str(out)],
                   check=True)


def plotter():
    pl = pv.Plotter(off_screen=True, window_size=(R.W, R.H), lighting="three lights")
    pl.set_background("white")
    pl.enable_anti_aliasing("ssaa")
    return pl


def add(pl, m, part, opacity=None):
    if m.n_points == 0:
        return None
    op = part.get("opacity", 1.0) if opacity is None else opacity
    return pl.add_mesh(m, color=part["color"], opacity=op, smooth_shading=False, specular=0.15)


# ------------------------------------------------------------------------------------------------------ c_loading
def c_loading_timeline(M, p):
    """(phase title, moving-part builder) per frame. Each builder returns {name: part dict} for MOV_C."""
    xs = M.x_positions(p)
    x_post_off = p.carrier_wx / 2 + p.seat_gap + p.post_l / 2
    x_wait = xs["x_ll"] + 40.0 + x_post_off                      # the x key waits here (build_moving)
    x_engaged = xs["x_ll"] + p.carrier_wx / 2 + p.seat_gap + p.post_l
    dx_engage = x_wait - x_engaged                                # 37 mm: the x key closes on the post at park
    lift = 60.0                                                   # the gripper's last 60 mm down to the sled

    def moving(cfg, t, dz_carrier=0.0, dx_x=0.0, dy_y=0.0):
        Pm = M.build_moving(p, cfg, t, False)
        out = {}
        for k in MOV_C:
            part = dict(Pm[k])
            sh = M.solid(Pm, k)
            if k in ("carrier", "coupon") and dz_carrier:
                sh = sh.translate(M.cq.Vector(0, 0, dz_carrier))
            if k in X_PARTS and dx_x:
                sh = sh.translate(M.cq.Vector(dx_x, 0, 0))
            if k in Y_PARTS and dy_y:
                sh = sh.translate(M.cq.Vector(0, dy_y, 0))
            part["shape"] = sh
            out[k] = part
        return out

    T1 = "The robot sets the carrier on the sled, on a shelf outside the load lock"
    T2 = "The y arm draws the sled into the load lock"
    T3 = "The x arm pushes the sled through the inner gate valve into the hot zone"
    T4 = "The coupon stops at the growth furnace's center, in the camera's view"
    seq = []
    def phase(title, seconds, fn):
        n = max(1, round(seconds * FPS))
        for i in range(n):
            s = i / (n - 1) if n > 1 else 1.0
            seq.append((title, (lambda s=s: fn(s))))
    phase(T1, 0.6, lambda s: moving("handoff", 1.0, dz_carrier=lift))
    phase(T1, 1.5, lambda s: moving("handoff", 1.0, dz_carrier=lift * (1 - ease(s))))
    phase(T1, 0.4, lambda s: moving("handoff", 1.0))
    phase(T2, 0.4, lambda s: moving("present", 1.0, dy_y=p.key_backoff * (1 - ease(s))))   # the y key locks on
    phase(T2, 3.0, lambda s: moving("present", 1.0 - ease(s)))
    phase(T3, 0.6, lambda s: moving("park", 1.0, dx_x=dx_engage * (1 - ease(s))))         # the x key closes in
    phase(T3, 0.3, lambda s: moving("insert", 0.0, dy_y=-5.0 * (1 - ease(s))))            # the y key backs off
    phase(T3, 4.0, lambda s: moving("insert", ease(s)))
    phase(T4, 1.6, lambda s: moving("run", 1.0))
    return seq


def c_loading_replay(M, p, static: dict, seq, tol=1.0, stride=1) -> tuple[bool, list[str]]:
    """Every frame's moving parts against the fixed parts and each other; exact overlap for flagged pairs."""
    import trimesh
    from trimesh.collision import CollisionManager

    def tm(sh):
        verts, tris = sh.tessellate(0.4, 0.3)
        return trimesh.Trimesh(np.array([[v.x, v.y, v.z] for v in verts]), np.array(tris), process=False)

    fixed = CollisionManager()
    fixed_sh = {}
    for k, part in static.items():
        if part.get("bom") is None:
            continue
        sh = part["shape"].val() if hasattr(part["shape"], "val") else part["shape"]
        fixed_sh[k] = sh
        fixed.add_object(k, tm(sh))
    worst = (0.0, "")
    flagged_total, checked = 0, 0
    rows, touch_seen = [], set()
    for i in range(0, len(seq), stride):
        title, fn = seq[i]
        Pm = fn()
        mov = CollisionManager()
        msh = {}
        for k, part in Pm.items():
            msh[k] = part["shape"]
            mov.add_object(k, tm(part["shape"]))
        _, pairs = fixed.in_collision_other(mov, return_names=True)
        _, pairs_int = mov.in_collision_internal(return_names=True)
        cand = [(a, b, fixed_sh[a], msh[b]) for a, b in pairs] + [(a, b, msh[a], msh[b]) for a, b in pairs_int]
        for a, b, sa, sb in cand:
            if M.touching(a, b):
                touch_seen.add(tuple(sorted((a, b))))
                continue
            flagged_total += 1
            v = sa.intersect(sb).Volume()
            if v > worst[0]:
                worst = (v, f"{a} / {b} at frame {i}")
            if v > tol:
                rows.append(f"| {i} | {title} | {a} / {b} | {v:.2f} mm3 |")
        checked += 1
    ok = not rows
    lines = [f"Frames replayed: {checked} of {len(seq)} (stride {stride}). Pairs flagged by the mesh test outside "
             f"model_c.TOUCH: {flagged_total}; largest exact overlap among them: {worst[0]:.3f} mm3"
             + (f" ({worst[1]})" if worst[1] else "") + f". Limit: {tol} mm3 (model_c.interference's tolerance).",
             "", "Control: the mesh test registered contact between parts that touch by design (model_c.TOUCH), "
             f"so it does see contact: {', '.join(' / '.join(t) for t in sorted(touch_seen)) or 'none (check the test)'}.",
             "", "Result: " + ("PASS, no overlap above the limit at any frame." if ok else "FAIL")]
    if rows:
        lines += ["", "| Frame | Phase | Pair | Overlap |", "|---|---|---|---|"] + rows
    return ok, lines


_f = np.array([430.0, -10.0, -40.0])
_d = np.array([-0.10, -0.80, 1.0])
C_LOADING_CAM = [tuple(_f + 1750.0 * _d / np.linalg.norm(_d)), tuple(_f), (0, 0, 1)]
C_LOADING_LABELS = [
    ("Growth furnace", (0, -150, -10), (250, 850)),
    ("Inner gate valve", (581, -100, -40), (700, 880)),
    ("Load lock", (856, -120, -60), (1560, 620)),
    ("Hand-off shelf", (856, -440, -30), (1150, 980)),
    ("Transfer arms", (1050, 0, 76), (1500, 262)),
]
C_LOADING_CUT = ("tube", "furnace_growth_chamber_body", "furnace_growth_lid", "coupling_out", "exhaust_tee", "reducer",
                 "gate_inner", "adapter_inner", "load_lock", "adapter_door", "gate_door")


def c_loading(out_dir: Path, replay_only: bool = False, frames_only: int = 0):
    import model_c as M
    p = M.P0
    P_run = M.build(p, "run")
    static = {k: v for k, v in P_run.items() if v.get("bom") is not None and k not in MOV_C}
    hide = {"ll_top_blank", "furnace_preheat_lid", "deck", "camera", "lens", "backlight"}
    seq = c_loading_timeline(M, p)
    if frames_only:
        ok, lines = True, ["(contact sheet: replay skipped; the MP4 render always runs it)"]
    else:
        ok, lines = c_loading_replay(M, p, dict(static), seq)
    rep = HERE / "out" / "anim_c_loading_check.md"
    if not frames_only:
        rep.write_text("# Motion replay for the option C loading clip\n\n"
                   f"Generated by `anim_opts.py --what c_loading` at commit {R.commit()}. The clip's frames are "
                   "checked before any is drawn.\n\n" + "\n".join(lines) + "\n")
    print("\n".join(lines))
    if not ok:
        raise SystemExit("motion replay failed; no frames drawn")
    if replay_only:
        return
    pl = plotter()
    zcut = 8.0                                     # above the sled's post (z = 4), below the rods' tops
    for k, part in static.items():
        if k in hide:
            continue
        m = R.mesh(k, part, "c_run")
        if k in C_LOADING_CUT:
            m = m.clip(normal=(0, 0, 1), origin=(0, 0, zcut), invert=True)
        add(pl, m, part, opacity=0.45 if k == "tube" else None)
    pl.camera_position = C_LOADING_CAM
    pl.camera.view_angle = 30.0
    pts = R.project(pl, [a for _, a, _ in C_LOADING_LABELS])
    print("label anchors (px):", [(t.split(chr(10))[0], round(x), round(y)) for (t, _, _), (x, y) in zip(C_LOADING_LABELS, pts)])
    tag = R.tag_text()
    sub = "Cut away above the sled's path; camera hidden; gate valves drawn open; not to time"
    tmp = Path(tempfile.mkdtemp(prefix="c_loading_"))
    actors = []
    n = len(seq) if not frames_only else min(frames_only, len(seq))
    idx = range(len(seq)) if not frames_only else np.linspace(0, len(seq) - 1, n).astype(int)
    for j, i in enumerate(idx):
        title, fn = seq[i]
        for a in actors:
            pl.remove_actor(a)
        actors = []
        for k, part in fn().items():
            a = add(pl, R.to_poly(part["shape"]), part)
            if a is not None:
                actors.append(a)
        img = pl.screenshot(return_img=True)
        im = R.overlay(Image.fromarray(img), pts, title, C_LOADING_LABELS, tag, sub, band=True)
        im.save(tmp / f"f{j:04d}.png")
    pl.close()
    if frames_only:
        sheet(tmp, out_dir / "c_loading_sheet.png")
    else:
        encode(tmp, out_dir / "c_loading.mp4")
        Image.open(tmp / f"f{len(seq) - 1:04d}.png").save(out_dir / "c_loading_last.png")
    shutil.rmtree(tmp)


def sheet(tmp: Path, out: Path, cols=3):
    fs = sorted(tmp.glob("f*.png"))
    ims = [Image.open(f).resize((640, 360)) for f in fs]
    rows = (len(ims) + cols - 1) // cols
    S = Image.new("RGB", (640 * cols, 360 * rows), "white")
    for i, im in enumerate(ims):
        S.paste(im, ((i % cols) * 640, (i // cols) * 360))
    out.parent.mkdir(parents=True, exist_ok=True)
    S.save(out)


# ------------------------------------------------------------------------------------------------------ cut reveals
def reveal(out_dir: Path, name: str, P: dict, hide, cut_names, normal, x0, x1, cam, title_a, title_b, labels, sub,
           sweep_s=3.0, hold_a=0.8, hold_b=2.4, opacity=None, frames_only=0):
    """The cut plane sweeps from x0 (nothing cut) to x1 (the section), then the labels appear."""
    pl = plotter()
    for k, part in P.items():
        if part.get("bom") is None or k in hide or k in cut_names:
            continue
        add(pl, R.mesh(k, part, name), part, opacity=(opacity or {}).get(k))
    pl.camera_position = cam
    pl.camera.view_angle = 30.0
    pts = R.project(pl, [a for _, a, _ in labels])
    tag = R.tag_text()
    plan = [(x0, title_a, False)] * round(hold_a * FPS)
    n = round(sweep_s * FPS)
    plan += [(x0 + (x1 - x0) * ease(i / (n - 1)), title_a, False) for i in range(n)]
    plan += [(x1, title_b, True)] * round(hold_b * FPS)
    if frames_only:
        plan = [plan[i] for i in np.linspace(0, len(plan) - 1, frames_only).astype(int)]
    tmp = Path(tempfile.mkdtemp(prefix=name + "_"))
    actors, last_c = [], None
    for j, (c, title, show) in enumerate(plan):
        if c != last_c:
            for a in actors:
                pl.remove_actor(a)
            actors = []
            for k in cut_names:
                if k not in P or k in hide or P[k].get("bom") is None:
                    continue
                origin = tuple(c * np.abs(np.array(normal, float)))     # the plane at c along the cut's axis
                m = R.mesh(k, P[k], name).clip(normal=normal, origin=origin, invert=True)
                a = add(pl, m, P[k], opacity=(opacity or {}).get(k))
                if a is not None:
                    actors.append(a)
            last_c = c
        img = pl.screenshot(return_img=True)
        im = R.overlay(Image.fromarray(img), pts if show else [], title, labels if show else [], tag, sub, band=True)
        im.save(tmp / f"f{j:04d}.png")
    pl.close()
    if frames_only:
        sheet(tmp, out_dir / f"{name}_sheet.png")
    else:
        encode(tmp, out_dir / f"{name}.mp4")
    shutil.rmtree(tmp)


def c_imaging(out_dir: Path, frames_only=0):
    P, hide, cut = R.c_imaging_parts(0.0)
    reveal(out_dir, "c_imaging", P, set(hide), cut[0], cut[1], -260.0, 0.0, R.C_IMAGING_CAM,
           "Option C's growth furnace has a slot on each side of the coupon",
           "Option C's camera looks across the growth zone through two slots in the furnace",
           R.C_IMAGING_LABELS, "Section at the coupon; slots 24 x 16 mm where the furnace halves meet",
           opacity={"tube": 0.45}, frames_only=frames_only)


def b_reveal(out_dir: Path, frames_only=0):
    import model_b as M
    P, info = M.build()
    near, cut, cam, labels = R.b_closeup_parts(M, P)
    reveal(out_dir, "b_reveal", near, set(), cut, (0, -1, 0), -200.0, 0.0, cam,
           "Option B keeps today's cell and its viewports",
           "Option B adds a second heater 8 mm above the coupon in today's cell",
           labels, "Cutaway: the near half of the cross and the robot-side gate valve are removed",
           frames_only=frames_only)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--what", default="c_loading")
    ap.add_argument("--out", type=Path, default=HERE / "clips")
    ap.add_argument("--sheet", type=int, default=0, help="draw only this many frames, as a contact sheet")
    ap.add_argument("--replay-only", action="store_true")
    a = ap.parse_args()
    if a.what == "c_loading":
        c_loading(a.out, replay_only=a.replay_only, frames_only=a.sheet)
    else:
        globals()[a.what](a.out, frames_only=a.sheet)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
