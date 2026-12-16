#!/usr/bin/env python3
"""A short clip of option C's transients for the next video (issue 84), in the Doumont frame
(.claude/skills/doumont-figures/SKILL.md): first the cold carrier heating in the hot zone after loading, animated from
the two-way run (the tube, sled, carrier and coupon cut through the middle, gray by temperature, next to the coupon's
temperature drawn up to the moment shown), then the part's figures held HOLD seconds each with FADE-second fades.

    python options/transient-c/clip_tc.py      # out/clip/transient_c.mp4 (H.264, 24 frame/s) and a contact sheet

Checked with media/narrated/2026-12-13-v4/check_flicker.py and the frame checks below before upload (unlisted).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import figures_tc as FT  # noqa: E402

S, plt = FT.S, FT.plt
OUT = HERE / "out" / "clip"
FPS, ANIM_S, HOLD, FADE = 24, 10.0, 5.0, 0.5
RUN, REF = "tc_load_center", "tc_s_pre_center"
STILLS = []          # filled in main() from the figures that exist


def anim_frames(work: Path, title: str):
    from section_c import Section
    import ccx
    d = pd.read_csv(FT.CO / f"{RUN}.csv")
    js = json.loads((FT.CO / f"{RUN}.json").read_text())
    T_ref = js["ref"]["coupon_center_C"]
    res = ccx.read_frd(FT.RUNS / RUN / "solid" / "solid.frd", fields=("NDTEMP",))["NDTEMP"]
    tt = np.array([0.0] + [t for t, _ in res])
    init = {}
    for line in (FT.RUNS / RUN / "solid" / "init.inp").read_text().splitlines()[1:]:
        n, v = line.split(",")
        init[int(n)] = float(v)
    first = res[0][1]
    states = [{n: init.get(n, first[n][0]) for n in first}] + [{n: v[0] for n, v in r.items()} for _, r in res]
    sec = Section(axis=0, y0=0.3)
    cuts = [sec.cut(s)[1] for s in states]
    n = int(ANIM_S * FPS)
    t_show = np.linspace(0.0, tt[-1], n)
    t0 = np.concatenate([[0.0], d["t_s"].values])
    y0 = np.concatenate([[22.0], d["coupon_center_C"].values])  # the parts start at 22 C
    work.mkdir(parents=True, exist_ok=True)
    for k, t in enumerate(t_show):
        j = min(int(np.searchsorted(tt, t, side="right")) - 1, len(tt) - 2)
        w = (t - tt[j]) / (tt[j + 1] - tt[j])
        vals = (1 - w) * cuts[j] + w * cuts[j + 1] - 273.15
        fig, ax = S.frame(title, FT.TAG2, rect=(0.12, 0.20, 0.40, 0.52))
        ax.axhspan(T_ref - 2, T_ref + 2, color=S.FAINT, zorder=0)
        m = t0 <= t
        tc = np.interp(t, t0, y0)
        ax.plot(np.concatenate([t0[m], [t]]) / 60.0, np.concatenate([y0[m], [tc]]), color=S.EMPH, lw=S.LW, zorder=3)
        ax.plot([t / 60.0], [tc], "o", color=S.EMPH, ms=16, zorder=4)
        ax.set_xlim(0, tt[-1] / 60.0)
        ax.set_ylim(0, 800)
        ax.set_xticks([0, 2, 4, 6, 8])
        ax.set_yticks([0, 250, 500, 750])
        ax.set_xlabel("Minutes after arrival", fontsize=S.pt(48), color=S.DARK)
        ax.set_ylabel("Coupon center (°C)", fontsize=S.pt(48), color=S.DARK)
        ax.text(tt[-1] / 60.0, T_ref + 14, f"steady {T_ref:.0f} °C", ha="right", va="bottom", fontsize=S.pt(48),
                color=S.DARK)
        FT.xsection(fig, (0.55, 0.24, 0.24, 0.48), sec, None, when=f"{10 * round(t / 10):3.0f} s after arrival", values=vals)
        FT.scale_bar(fig, (0.57, 0.13, 0.20, 0.03))
        fig.savefig(work / f"f{k:04d}.png", dpi=S.DPI)
        if k in (0, n // 2, n - 1):
            probs = S.check(fig)
            if probs:
                print("frame", k, probs)
        plt.close(fig)
    return n


def build(stills: list[Path], title: str) -> Path:
    out = OUT / "transient_c.mp4"
    OUT.mkdir(parents=True, exist_ok=True)
    work = OUT / "_frames"
    if work.exists():
        for f in work.iterdir():
            f.unlink()
    n = anim_frames(work, title)
    anim = OUT / "_anim.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(work / "f%04d.png"),
                    "-vf", "format=yuv420p", "-c:v", "libx264", "-crf", "18", str(anim)], check=True)
    # the last animation frame held, then the stills with fades
    last = work / f"f{n - 1:04d}.png"
    seq = [last] + stills
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(anim)]
    for p in seq:
        cmd += ["-loop", "1", "-framerate", str(FPS), "-t", str(HOLD), "-i", str(p)]
    chain = [f"[0:v]fps={FPS},format=yuv420p,setsar=1[a0]"]
    for i in range(1, len(seq) + 1):
        chain.append(f"[{i}:v]scale=1920:1080,fps={FPS},format=yuv420p,setsar=1,settb=1/{FPS}[s{i}]")
    # animation, then a cut-free join into the held last frame (identical picture), then fades between stills
    chain.append("[a0][s1]concat=n=2:v=1:a=0,settb=1/{FPS}[c1]".replace("{FPS}", str(FPS)))
    last_tag, off = "[c1]", ANIM_S + HOLD
    for i in range(2, len(seq) + 1):
        tag = f"[x{i}]"
        chain.append(f"{last_tag}[s{i}]xfade=transition=fade:duration={FADE}:offset={off - FADE:.3f}{tag}")
        last_tag, off = tag, off + HOLD - FADE
    cmd += ["-filter_complex", ";".join(chain), "-map", last_tag, "-r", str(FPS), "-c:v", "libx264", "-crf", "18",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    anim.unlink()
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                "default=nw=1:nk=1", str(out)], capture_output=True, text=True).stdout)
    from PIL import Image
    pics = [work / f"f{0:04d}.png", work / f"f{n // 2:04d}.png", last] + stills
    rows = (len(pics) + 1) // 2
    sheet = Image.new("RGB", (2 * 960, rows * 540), "white")
    for i, p in enumerate(pics):
        sheet.paste(Image.open(p).convert("RGB").resize((960, 540)), ((i % 2) * 960, (i // 2) * 540))
    sheet.save(OUT / "transient_c_sheet.jpg", quality=85)
    (OUT / "transient_c.json").write_text(json.dumps(dict(
        animation=dict(run=RUN, seconds=ANIM_S, frames=n, simulated_s=480.0), stills=[str(p.name) for p in stills],
        hold_s=HOLD, fade_s=FADE, fps=FPS, duration_s=round(dur, 2), size=[1920, 1080]), indent=1) + "\n")
    for f in work.iterdir():
        f.unlink()
    work.rmdir()
    return out


def check(path: Path, n_stills: int) -> list[str]:
    """check_frames.py's tests that apply to a silent montage (that script also needs a narrated build's timeline
    and an audio track), as in PR 89's sweep-c/clip.py: 1920 x 1080, the planned frame count, no black or blank
    frame, and no picture held longer than one still's hold plus the animation's last frame (held: no pixel changes by
    more than 2 gray levels)."""
    W, H = 480, 270
    probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)],
                                      capture_output=True, text=True, check=True).stdout)["streams"][0]
    fails = []
    if (int(probe["width"]), int(probe["height"])) != (1920, 1080):
        fails.append(f"picture is {probe['width']} x {probe['height']}")
    want = round((ANIM_S + HOLD + n_stills * (HOLD - FADE)) * FPS)
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"scale={W}:{H}:flags=area,format=gray",
                             "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    n, prev, run, longest = 0, None, 0, 0
    while True:
        buf = proc.stdout.read(W * H)
        if len(buf) < W * H:
            break
        f = np.frombuffer(buf, np.uint8).reshape(H, W).astype(np.int16)
        if f.mean() < 8:
            fails.append(f"black frame {n}")
        elif f.std() < 2:
            fails.append(f"blank frame {n}")
        # held: no pixel changes by more than 2 gray levels (the whole-frame mean of PR 89's check counts the
        # animation's slow last minutes, where only the dot and the counter move, as held)
        run = run + 1 if prev is not None and np.abs(f - prev).max() <= 2 else 0
        longest = max(longest, run + 1)
        prev, n = f, n + 1
    proc.wait()
    if abs(n - want) > 1:
        fails.append(f"{n} frames decoded, {want} planned")
    if longest > HOLD * FPS + 3:
        fails.append(f"a picture held {longest} frames, longer than one hold ({HOLD * FPS:.0f})")
    return fails


def main():
    stills = [p for p in (HERE / "out" / "figures" / "tc_stress.png",
                          HERE / "out" / "figures" / "tc_switch.png",
                          HERE / "out" / "figures" / "tc_full_run_center_w0.png",
                          HERE / "out" / "figures" / "tc_cycle.png",
                          HERE / "kinetics" / "out" / "figures" / "kinetics_link_test.png",
                          HERE / "deposition" / "out" / "figures" / "flats_transmission.png",
                          HERE / "profile" / "out" / "figures" / "profile_spread.png") if p.exists()]
    js = json.loads((FT.CO / f"{RUN}.json").read_text())
    t2 = js.get("time_within_2K_of_ref_s")
    title = (f"A cold carrier comes within 2\u00a0K of the hot zone's steady temperature {t2 / 60:.0f} minutes "
             "after it arrives" if t2 else "A cold carrier heats up in the hot zone over several minutes after it arrives")
    for p in stills:
        meta = json.loads(p.with_suffix(".json").read_text())
        assert meta.get("checks") == "pass", f"{p.name} failed its style checks: {meta.get('checks')}"
    out = OUT / "transient_c.mp4" if "--check-only" in sys.argv else build(stills, title)
    fails = check(out, len(stills))
    info = json.loads((OUT / "transient_c.json").read_text())
    info["frame_checks"] = fails or "pass"
    (OUT / "transient_c.json").write_text(json.dumps(info, indent=1) + "\n")
    print(out, "frame checks:", fails or "pass")


if __name__ == "__main__":
    main()
