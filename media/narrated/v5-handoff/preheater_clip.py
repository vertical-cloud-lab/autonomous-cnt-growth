#!/usr/bin/env python3
"""The preheater's role, for the moment the v4 video first shows the tube furnace (2:22, beat rc_furnace: "The tube
furnace that preheats the gas sits on shims ..."). Sterling's note on issue 84: make it explicit that the MTI tube
furnace preheats the gas, so the gas reaches the catalyst partly broken down as in a hot-wall furnace, while the
coupon is heated separately.

An animated schematic, drawn with Pillow (no CAD): the gas runs from the Alicat flow controllers through the tube
furnace into the growth cell, over the coupon on its HeatWave heater, and out to the pump. First the furnace is off
and the gas reaches the coupon as fed; then the furnace comes up to 750 °C and the gas leaving its hot zone is partly
broken down (dots in the emphasis color), a front that travels with the gas to the coupon. A bar chart gives ping
J's numbers for acetylene at the catalyst, read here from the committed results:

    simulation/coupled-cht/out/chem/byua_950_coarse_bare.json   preheater off (gas enters the cell at 42 °C)
    simulation/coupled-cht/out/chem/byua_950_pre_it2.json       preheater on (gas leaves the tube at 750 °C)
    simulation/coupled-cht/out/chem/byua_950_pre_loop.json      coupon center with the preheater on

    /tmp/cadvenv/bin/python media/narrated/v5-handoff/preheater_clip.py            # -> out/preheater.mp4
    /tmp/cadvenv/bin/python media/narrated/v5-handoff/preheater_clip.py --stills   # key frames only

Each caption stays at least MIN_CAPTION_S on screen (checked; exit 1 otherwise). Dots move at most a third of their
size per frame, so v4's check_flicker.py sees no one-frame blinks.
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CHEM = ROOT / "simulation" / "coupled-cht" / "out" / "chem"
OUT = HERE / "out"

W, H, SS = 1920, 1080, 2                  # frame size; drawn at SS x and scaled down (smooth edges)
FPS = 25
TOP, BOT = 170, 170
MIN_CAPTION_S = 2.5
EMPH = (214, 96, 26)                      # the one emphasis color: gas the furnace has partly broken down
HOT_TINT = (251, 228, 210)                # the furnace's hot zone (a tint of the emphasis color)
INK, GRAYT, LINE = (20, 20, 20), (110, 110, 110), (150, 150, 150)
GAS = (150, 156, 163)                     # gas as fed (ethylene and hydrogen)
STEEL, STEEL_DK, CERAMIC = (214, 218, 223), (120, 126, 133), (236, 236, 236)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# timeline (s)
T_ON = 3.2                                # the furnace is switched on
RAMP = 0.8                                # the hot zone comes up (drawn quickly: the real furnace takes minutes)
T_END = 10.4
V_GAS = 5.0 * FPS                         # dot speed, px/s at 1920 wide (5 px a frame; dots are 16 px across)
DOT_R = 8.0
SPACING = 46.0

# schematic geometry (px, 1920 x 1080 frame)
Y_GAS = 420
MFC_X = (60, 210)
FURN = (330, 900)                         # furnace body, x
HOT = (420, 810)                          # hot zone inside it
TUBE = (300, 930)                         # quartz tube, sticks out of both ends
CELL = (1040, 1420)
COUPON_X = 1230
EXH_X = 1560


TAG = "Cantera (CRECK) on ping J's coupled heat and flow model, BYU recipe A, 1,200 sccm; schematic"


def half_up(x: float) -> int:
    return int(math.floor(x + 0.5))


def font(px: float, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONTB if bold else FONT, int(round(px * SS)))


def numbers() -> dict:
    off = json.loads((CHEM / "byua_950_coarse_bare.json").read_text())
    on = json.loads((CHEM / "byua_950_pre_it2.json").read_text())
    loop = json.loads((CHEM / "byua_950_pre_loop.json").read_text())
    return dict(c2h2_off=off["X_at_catalyst"]["C2H2"] * 1e6, c2h2_on=on["X_at_catalyst"]["C2H2"] * 1e6,
                t_tube_C=on["T_inlet"] - 273.15, t_in_off_C=off["T_inlet"] - 273.15,
                coupon_C=loop["iterations"][-1]["coupon_center_C"], tube_s=on["tube_residence_s"],
                feed={k: v for k, v in off["X_after_tube"].items() if v > 0.01}, mechanism=on["mechanism"])


def smooth(x: float) -> float:
    x = min(1.0, max(0.0, x))
    return x * x * x * (x * (6 * x - 15) + 10)


def mix(a, b, u):
    return tuple(int(round(a[i] + (b[i] - a[i]) * u)) for i in range(3))


# the gas path: a polyline from the flow controllers to the exhaust, dipping over the coupon
PATH = np.array([(MFC_X[1], Y_GAS), (CELL[0] + 60, Y_GAS), (COUPON_X - 70, Y_GAS + 46), (COUPON_X + 70, Y_GAS + 46),
                 (CELL[1] - 60, Y_GAS), (EXH_X + 120, Y_GAS)], float)
SEG = np.linalg.norm(np.diff(PATH, axis=0), axis=1)
CUM = np.concatenate([[0.0], np.cumsum(SEG)])
S_HOT0, S_HOT1 = HOT[0] - MFC_X[1], HOT[1] - MFC_X[1]           # arc length where the hot zone starts and ends
S_COUPON = CUM[2] + (COUPON_X - (COUPON_X - 70))                 # over the coupon's center


def at(s: float) -> tuple[float, float]:
    i = int(np.clip(np.searchsorted(CUM, s) - 1, 0, len(SEG) - 1))
    u = (s - CUM[i]) / SEG[i]
    p = PATH[i] + (PATH[i + 1] - PATH[i]) * u
    return float(p[0]), float(p[1])


def heat(t: float) -> float:
    return smooth((t - T_ON) / RAMP)


def broken(s: float, t: float) -> float:
    """How far the dot at arc length s has been broken down (0 as fed, 1 as it leaves the hot zone with the furnace
    at temperature): it grows through the hot zone and keeps the value it left with."""
    frac = min(1.0, max(0.0, (s - S_HOT0) / (S_HOT1 - S_HOT0)))
    t_left = t - max(0.0, s - S_HOT1) / V_GAS                    # when this gas left the hot zone
    return frac * heat(t_left)


T_FRONT = T_ON + RAMP * 0.5 + (S_COUPON - S_HOT1) / V_GAS        # the broken-down gas reaches the coupon


def captions(t: float, n: dict) -> str:
    if t < T_ON:
        return "Furnace off: the gas reaches the catalyst almost as it was fed"
    if t < T_FRONT + 0.6:
        return f"Furnace at {n['t_tube_C']:.0f} °C: the gas reaches the catalyst partly broken down"
    return "As in a hot-wall furnace, but the coupon keeps its own heater"


def text(d, xy, s, f, fill, anchor="la"):
    d.text((xy[0] * SS, xy[1] * SS), s, font=f, fill=fill, anchor=anchor)


def rect(d, box, fill=None, outline=None, width=2, r=0):
    b = [v * SS for v in box]
    if r:
        d.rounded_rectangle(b, radius=r * SS, fill=fill, outline=outline, width=int(width * SS))
    else:
        d.rectangle(b, fill=fill, outline=outline, width=int(width * SS))


def frame(t: float, n: dict) -> tuple[np.ndarray, str]:
    im = Image.new("RGB", (W * SS, H * SS), "white")
    d = ImageDraw.Draw(im)
    f48, f44 = font(48), font(44)
    h = heat(t)

    # title (one message, about 12 words)
    title = ["The tube furnace preheats the gas;", "the coupon has its own heater"]
    for i, ln in enumerate(title):
        text(d, (60, 16 + 76 * i), ln, font(64, True), INK)

    # gas line (behind everything)
    d.line([(x * SS, y * SS) for x, y in PATH], fill=LINE, width=int(6 * SS), joint="curve")

    # flow controllers: three boxes feeding the line
    for k, yy in enumerate((Y_GAS - 110, Y_GAS - 25, Y_GAS + 60)):
        rect(d, (MFC_X[0], yy, MFC_X[1] - 40, yy + 50), fill=STEEL, outline=STEEL_DK, width=2, r=6)
        d.line([((MFC_X[1] - 40) * SS, (yy + 25) * SS), ((MFC_X[1] - 10) * SS, (yy + 25) * SS),
                ((MFC_X[1] - 10) * SS, Y_GAS * SS), (MFC_X[1] * SS, Y_GAS * SS)], fill=LINE, width=int(6 * SS))
    text(d, (MFC_X[0], Y_GAS + 112), "Flow controllers", f48, INK)

    # tube furnace: body, hot zone, quartz tube through it
    rect(d, (FURN[0], Y_GAS - 95, FURN[1], Y_GAS + 95), fill=CERAMIC, outline=STEEL_DK, width=3, r=10)
    hz = mix((246, 246, 246), HOT_TINT, h)
    rect(d, (HOT[0], Y_GAS - 70, HOT[1], Y_GAS + 70), fill=hz, outline=None, r=8)
    rect(d, (TUBE[0], Y_GAS - 22, TUBE[1], Y_GAS + 22), fill=None, outline=(170, 178, 186), width=3, r=4)
    text(d, (FURN[0], Y_GAS - 190), "MTI tube furnace", f48, INK)
    lab_off, lab_on = "off", f"{n['t_tube_C']:.0f} °C"
    if h < 1.0:
        text(d, ((HOT[0] + HOT[1]) / 2, Y_GAS + 112), lab_off, f48, mix(GRAYT, (255, 255, 255), h), "ma")
    if h > 0.0:
        text(d, ((HOT[0] + HOT[1]) / 2, Y_GAS + 112), lab_on, f48, mix((255, 255, 255), EMPH, h), "ma")

    # growth cell, the coupon on its heater
    rect(d, (CELL[0], Y_GAS - 130, CELL[1], Y_GAS + 150), fill=(250, 250, 250), outline=STEEL_DK, width=4, r=18)
    rect(d, (COUPON_X - 60, Y_GAS + 78, COUPON_X + 60, Y_GAS + 130), fill=(88, 92, 98), outline=None, r=4)
    rect(d, (COUPON_X - 40, Y_GAS + 66, COUPON_X + 40, Y_GAS + 78), fill=(176, 182, 196), outline=(60, 64, 70),
         width=2)
    text(d, (CELL[0], Y_GAS - 190), "Growth cell", f48, INK)
    text(d, (CELL[0] + 8, Y_GAS + 170), f"coupon on its own heater: {half_up(n['coupon_C'])} °C", f48, INK)

    # exhaust
    text(d, (EXH_X + 20, Y_GAS - 124), "to the", f44, GRAYT)
    text(d, (EXH_X + 20, Y_GAS - 74), "pump", f44, GRAYT)
    d.polygon([((EXH_X + 120) * SS, (Y_GAS - 14) * SS), ((EXH_X + 146) * SS, Y_GAS * SS),
               ((EXH_X + 120) * SS, (Y_GAS + 14) * SS)], fill=LINE)

    # gas parcels: steady flow, colored by how far each has been broken down
    s0 = (t * V_GAS) % SPACING
    s = s0
    while s < CUM[-1] - 6:
        x, y = at(s)
        col = mix(GAS, EMPH, broken(s, t))
        d.ellipse([(x - DOT_R) * SS, (y - DOT_R) * SS, (x + DOT_R) * SS, (y + DOT_R) * SS], fill=col)
        s += SPACING

    # bar chart: acetylene at the catalyst
    y0 = 676
    text(d, (60, y0), "Acetylene at the catalyst, in the model", f48, INK)
    x_bar, w_max = 600, 1000
    scale = w_max / n["c2h2_on"]
    rows = [("furnace off", n["c2h2_off"], smooth((t - 0.5) / 1.0), (150, 150, 150)),
            (f"furnace at {n['t_tube_C']:.0f} °C", n["c2h2_on"], smooth((t - T_FRONT) / 1.0), EMPH)]
    for i, (lab, val, g, col) in enumerate(rows):
        yy = y0 + 80 + 72 * i
        text(d, (60, yy), lab, f48, INK if g > 0 else (200, 200, 200))
        if g > 0:
            rect(d, (x_bar, yy + 8, x_bar + max(4.0, val * scale * g), yy + 52), fill=col)
            text(d, (x_bar + max(4.0, val * scale * g) + 16, yy), f"{val * g:.0f} ppm", f48,
                 col if col == EMPH else INK)

    # caption and tag
    cap = captions(t, n)
    fc = font(48)
    while d.textlength(cap, font=fc) > (W - 120) * SS and fc.size > 40 * SS:
        fc = ImageFont.truetype(FONT, fc.size - 2 * SS)
    text(d, (60, H - BOT + 18), cap, fc, INK)
    tag_kind, tag = "SIMULATED", TAG
    for px in (40, 36, 32):
        ft = font(px)
        if d.textlength(tag_kind + "  " + tag, font=ft) <= (W - 120) * SS:
            break
    else:
        raise SystemExit(f"the tag does not fit: {tag}")
    text(d, (60, H - 62), tag_kind, ft, GRAYT)
    text(d, (60 + d.textlength(tag_kind + "  ", font=ft) / SS, H - 62), tag, ft, (70, 70, 70))
    return np.asarray(im.resize((W, H), Image.LANCZOS)), cap


def main() -> int:
    n = numbers()
    OUT.mkdir(parents=True, exist_ok=True)
    stills = "--stills" in sys.argv
    nf = int(round(T_END * FPS))
    runs, last = [], None
    keys = {int(1.8 * FPS): "off", int((T_ON + 1.6) * FPS): "on", nf - 5: "end"}
    proc = None
    if not stills:
        proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                                 f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                                 "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                                 str(OUT / "preheater.mp4")], stdin=subprocess.PIPE)
    for f in range(nf):
        if stills and f not in keys:
            continue
        img, cap = frame(f / FPS, n)
        if proc:
            proc.stdin.write(img.tobytes())
        if f in keys:
            Image.fromarray(img).save(OUT / f"preheater_{keys[f]}.png")
        if cap != last:
            runs.append([cap, f, f])
            last = cap
        runs[-1][2] = f
    if proc:
        proc.stdin.close()
        proc.wait()
    short = [r for r in runs if (r[2] - r[1] + 1) / FPS < MIN_CAPTION_S]
    rep = dict(seconds=nf / FPS, fps=FPS, frames=nf, numbers=n, front_reaches_coupon_s=round(T_FRONT, 2),
               dot_px_per_frame=V_GAS / FPS, dot_diameter_px=2 * DOT_R,
               captions=[dict(text=c, start_s=round(a / FPS, 2), end_s=round((b + 1) / FPS, 2)) for c, a, b in runs],
               short_captions=[r[0] for r in short] if not stills else [])
    (OUT / "preheater.json").write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps({k: rep[k] for k in ("seconds", "front_reaches_coupon_s", "captions")}, indent=1))
    if short and not stills:
        print(f"captions shorter than {MIN_CAPTION_S} s: {short}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
