#!/usr/bin/env python3
"""The hot-wall version of the preheater overlay (issue 84): option C, which DEC-340 proposes as the first build's
baseline (agent-proposed by child 1 on branch claude/hot-vs-cold-wall; DEC-301 stays open for Rob and Sterling).

Option C keeps today's MTI furnace as the preheater and adds a second one around the coupon, on one 2 in. quartz tube
(child 1's design/growth/options/cad/model_c.py). An animated schematic in the style of preheater_clip.py, drawn
with Pillow:

  1. a transfer arm slides the coupon on its quartz sled from the load lock into the growth furnace, which stays at
     the recipe's temperature all day; the arm lets go and backs out, and the inner gate closes;
  2. the preheater comes up to 750 °C and the gas leaving it is partly broken down (dots in the emphasis color);
  3. a bar chart: the time the gas spends in the preheater at 750 °C and 1,200 sccm, today's cell against option C,
     with REQ-302's 1 s;
  4. the preheater's role in numbers: acetylene at the catalyst with the preheater off and at 750 °C, today's cell
     against option C, then the limit child 1's model found (RISK-349: hotter than 750 °C, option C's longer time
     in the preheater over-cracks the feed into tar and soot, so its useful preheat is off to 750 °C);
  5. a cross-fade to child 1's still of the CadQuery model, cropped to its view (its own labels, 48 px).

Numbers and their sources (read 2026-12-15). Both designs' numbers come from ping J's coupled heat-flow and Cantera
(CRECK) model: today's cell from ping J's own runs, option C from child 1's runs of the same model.
  0.88 s        today's 1 in. tube: ping J's simulation/coupled-cht/out/chem/byua_950_pre_it2.json, tube_residence_s
  29, 576 ppm   today's cell, acetylene at the catalyst, preheater off and at 750 °C: ping J's byua_950_coarse_bare.json
                and byua_950_pre_it2.json, X_at_catalyst (read as the first overlay reads them)
  4.2 s         option C's 2 in. tube at 750 °C: child 1's simulation/coupled-cht/options/out/options_summary.csv,
                preheat_residence_s 4.167 (branch claude/hot-vs-cold-wall at 23e5afb; REQ-302's note there gives
                4.1 s from the heated volume, 304 cm3)
  456, 952 ppm  option C, acetylene at the catalyst, preheater off and at 750 °C: the same CSV, C2H2_ppm 455.56 and
                951.66 (3,276 and 4,066 ppm at 850 and 950 °C, where the feed over-cracks: RISK-349, same branch)
  750 °C        option C's growth furnace setpoint, BYU recipe A hot-wall: design/growth/options/params.yaml (same branch)
  1 s           REQ-302's minimum residence at 1,200 sccm (requirements/requirements.yaml)

    /tmp/cadvenv/bin/python media/narrated/v5-handoff/preheater_hotwall_clip.py     # -> out/preheater_hotwall.mp4

Each caption stays at least MIN_CAPTION_S on screen (checked; exit 1 otherwise); every text is 48 px or more.
"""
from __future__ import annotations

import io
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import preheater_clip as P  # noqa: E402  (the first overlay: fonts, colors, easing, drawing helpers)

HERE = P.HERE
ROOT = P.ROOT
OUT = P.OUT
W, H, SS, FPS = P.W, P.H, P.SS, P.FPS
BOT, MIN_CAPTION_S = P.BOT, P.MIN_CAPTION_S
EMPH, HOT_TINT, INK, GRAYT, LINE, GAS = P.EMPH, P.HOT_TINT, P.INK, P.GRAYT, P.LINE, P.GAS
STEEL, STEEL_DK, CERAMIC = P.STEEL, P.STEEL_DK, P.CERAMIC
font, smooth, mix, text, rect = P.font, P.smooth, P.mix, P.text, P.rect

STILL_COMMIT = "a1bfdd2"          # child 1's progress comment links the still at this commit
STILL_PATH = "design/growth/options/cad/img/c_overview.png"
STILL_CROP_Y = (245, 985)         # its view, without its title band and tag (740 px, shown at full size)

RES_TODAY_S = None                # read from ping J's JSON below
C2H2_TODAY = None                 # (off, 750 °C) ppm, read from ping J's JSONs below
OPTIONS_COMMIT = "23e5afb"        # child 1's branch head when its option C numbers were read
RES_C_S = 4.2                     # options_summary.csv, C (750): preheat_residence_s 4.167
C2H2_C = (456.0, 952.0)           # options_summary.csv, C (off) and C (750): C2H2_ppm 455.56 and 951.66
T_GROWTH_C = 750.0
T_PRE_C = 750.0
REQ302_S = 1.0

# timeline (s)
T_IN0, T_IN1 = 0.5, 3.5           # the arm slides the sled in
T_OUT0, T_OUT1 = 4.0, 5.5         # the arm backs out
T_GATE0, T_GATE1 = 5.5, 6.0       # the inner gate closes
T_ON, RAMP = 6.0, 0.8             # the preheater comes up (drawn quickly: the real furnace takes minutes)
T_BARS = 9.0                      # the residence chart grows
T_CHEM = 12.5                     # it gives way to the acetylene chart
T_LIMIT = 15.4                    # the caption turns to the limit (RISK-349)
T_STILL0, T_STILL1 = 18.0, 18.8   # cross-fade to the CadQuery still
T_END = 21.5
V_GAS = 5.0 * FPS                 # px/s: 5 px a frame, a third of a 16 px dot (no one-frame blinks)
DOT_R, SPACING = 8.0, 46.0

# schematic geometry (px)
Y_GAS = 400
MFC_X = (60, 210)
PRE = (270, 630)                  # preheat furnace body; hot zone inside it
PRE_HOT = (330, 570)
GRO = (700, 1060)                 # growth furnace body
GRO_HOT = (760, 1000)
X_COUPON = 880                    # the growth zone's center: the coupon during growth
TUBE = (240, 1250)
X_TEE = 1130                      # exhaust tee: gas goes up to the pump here
Y_TEE_TOP = 290
GATE = (1180, 1220)               # inner gate valve
LL = (1240, 1380)                 # load lock (6 in. CF cross)
X_PARK = (LL[0] + LL[1]) / 2      # the sled's center when parked in the load lock
ARM = (1390, 1880)                # the x arm's housing
ROD_L = 480.0                     # sled's end to the magnet handle
SLED_L, SLED_H = 90.0, 10.0

Y_FLOW = Y_GAS - 8                # the gas runs above the coupon (its top is at Y_GAS - 2)
PATH = np.array([(MFC_X[1], Y_FLOW), (X_TEE, Y_FLOW), (X_TEE, Y_TEE_TOP + 10)], float)
SEG = np.linalg.norm(np.diff(PATH, axis=0), axis=1)
CUM = np.concatenate([[0.0], np.cumsum(SEG)])
S_HOT0, S_HOT1 = PRE_HOT[0] - MFC_X[1], PRE_HOT[1] - MFC_X[1]


def at(s: float) -> tuple[float, float]:
    i = int(np.clip(np.searchsorted(CUM, s) - 1, 0, len(SEG) - 1))
    u = (s - CUM[i]) / SEG[i]
    p = PATH[i] + (PATH[i + 1] - PATH[i]) * u
    return float(p[0]), float(p[1])


def heat(t: float) -> float:
    return smooth((t - T_ON) / RAMP)


def broken(s: float, t: float) -> float:
    frac = min(1.0, max(0.0, (s - S_HOT0) / (S_HOT1 - S_HOT0)))
    t_left = t - max(0.0, s - S_HOT1) / V_GAS
    return frac * heat(t_left)


def sled_x(t: float) -> float:
    return X_PARK + (X_COUPON - X_PARK) * smooth((t - T_IN0) / (T_IN1 - T_IN0))


def rod_tip(t: float) -> float:
    """the arm's tip: on the sled's downstream end while it pushes, then backing out to the load lock"""
    push = sled_x(t) + SLED_L / 2
    back = X_PARK + SLED_L / 2
    return push + (back - push) * smooth((t - T_OUT0) / (T_OUT1 - T_OUT0))


def gate_closed(t: float) -> float:
    return smooth((t - T_GATE0) / (T_GATE1 - T_GATE0))


def captions(t: float) -> list[str]:
    """the caption at time t, with shorter wordings to fall back on (never a smaller font)"""
    if t < T_ON:
        return ["A transfer arm sets the coupon in the growth furnace, hot all day"]
    if t < T_BARS:
        return ["The first furnace preheats the gas, as today; the second heats the coupon"]
    if t < T_CHEM:
        return [f"The 2 in. tube keeps the gas in the preheater {RES_C_S:.1f} s, against {RES_TODAY_S:.2f} s today"]
    if t < T_LIMIT:
        # the growth furnace already heats the gas on its way to the coupon (1.35 s above 700 °C in child 1's model)
        return [f"The growth furnace alone gives {C2H2_C[0]:.0f} ppm; at {T_PRE_C:.0f} °C the preheater doubles it",
                f"The growth furnace alone gives {C2H2_C[0]:.0f} ppm; the preheater doubles it"]
    if t < T_STILL0:
        return ["At 850 °C and above, the 2 in. tube over-cracks the feed into tar and soot",
                "At 850 °C and up, the 2 in. tube over-cracks the feed into tar and soot",
                "At 850 °C and up, the 2 in. tube over-cracks the feed (RISK-349)"]
    return ["Option C as modeled in CadQuery: agent-proposed (DEC-340), not built"]


def tag(t: float) -> tuple[str, str]:
    if t < T_BARS:
        return "RENDER", "schematic of option C (DEC-340, agent-proposed)"
    if t < T_STILL0:
        return "SIMULATED", "heat and flow model with Cantera (CRECK); schematic"
    return "RENDER", "CadQuery 2.8 and PyVista render of option C, commit a928571"


TITLE = ["Hot-wall option C: the same preheater,", "then a second furnace around the coupon"]


def schematic(t: float) -> Image.Image:
    im = Image.new("RGB", (W * SS, H * SS), "white")
    d = ImageDraw.Draw(im)
    f48 = font(48)
    h = heat(t)

    # gas line, flow controllers
    d.line([(x * SS, y * SS) for x, y in PATH], fill=LINE, width=int(6 * SS), joint="curve")
    for yy in (Y_GAS - 110, Y_GAS - 25, Y_GAS + 60):
        rect(d, (MFC_X[0], yy, MFC_X[1] - 40, yy + 50), fill=STEEL, outline=STEEL_DK, width=2, r=6)
        d.line([((MFC_X[1] - 40) * SS, (yy + 25) * SS), ((MFC_X[1] - 10) * SS, (yy + 25) * SS),
                ((MFC_X[1] - 10) * SS, Y_FLOW * SS), (MFC_X[1] * SS, Y_FLOW * SS)], fill=LINE, width=int(6 * SS))
    text(d, (MFC_X[0], Y_GAS + 112), "Flow controllers", f48, INK)

    # the two furnaces: the preheater comes up at T_ON, the growth furnace is hot all day
    for (b0, b1), (z0, z1), u in ((PRE, PRE_HOT, h), (GRO, GRO_HOT, 1.0)):
        rect(d, (b0, Y_GAS - 95, b1, Y_GAS + 95), fill=CERAMIC, outline=STEEL_DK, width=3, r=10)
        rect(d, (z0, Y_GAS - 70, z1, Y_GAS + 70), fill=mix((246, 246, 246), HOT_TINT, u), r=8)
    text(d, (PRE[0], Y_GAS - 190), "Preheat furnace", f48, INK)
    text(d, (GRO[0], Y_GAS - 190), "Growth furnace", f48, INK)
    cx_pre = (PRE_HOT[0] + PRE_HOT[1]) / 2
    if h < 1.0:
        text(d, (cx_pre, Y_GAS + 30), "off", f48, mix(GRAYT, (255, 255, 255), h), "ma")
    if h > 0.0:
        text(d, (cx_pre, Y_GAS + 30), f"{T_PRE_C:.0f} °C", f48, mix((255, 255, 255), EMPH, h), "ma")
    text(d, ((GRO_HOT[0] + GRO_HOT[1]) / 2, Y_GAS + 30), f"{T_GROWTH_C:.0f} °C", f48, EMPH, "ma")

    # quartz tube through both, on to the load lock
    rect(d, (TUBE[0], Y_GAS - 22, TUBE[1], Y_GAS + 22), outline=(170, 178, 186), width=3, r=4)

    # exhaust tee and its pipe up to the pump
    d.line([(X_TEE * SS, (Y_GAS - 22) * SS), (X_TEE * SS, Y_TEE_TOP * SS)], fill=LINE, width=int(6 * SS))
    d.polygon([((X_TEE - 14) * SS, Y_TEE_TOP * SS), (X_TEE * SS, (Y_TEE_TOP - 26) * SS),
               ((X_TEE + 14) * SS, Y_TEE_TOP * SS)], fill=LINE)
    text(d, (X_TEE + 30, Y_GAS - 190), "to the pump", f48, GRAYT)

    # load lock, the arm's housing
    rect(d, (LL[0], Y_GAS - 70, LL[1], Y_GAS + 70), fill=STEEL, outline=STEEL_DK, width=3, r=12)
    rect(d, (ARM[0], Y_GAS - 12, ARM[1], Y_GAS + 12), fill=(232, 234, 237), outline=STEEL_DK, width=2, r=6)
    text(d, (LL[0], Y_GAS + 112), "Load lock", f48, INK)
    text(d, (ARM[0] + 130, Y_GAS + 112), "Transfer arm", f48, INK)

    # inner gate valve body (its plate is drawn after the rod)
    rect(d, (GATE[0], Y_GAS - 90, GATE[1], Y_GAS + 40), fill=(245, 246, 247), outline=STEEL_DK, width=3, r=4)

    # sled with the coupon, the rod and its magnet handle
    xs = sled_x(t)
    rect(d, (xs - SLED_L / 2, Y_GAS + 8, xs + SLED_L / 2, Y_GAS + 8 + SLED_H), fill=(222, 232, 240),
         outline=(150, 165, 180), width=2)
    rect(d, (xs - 18, Y_GAS - 2, xs + 18, Y_GAS + 8), fill=(88, 92, 98))
    tip = rod_tip(t)
    d.line([(tip * SS, (Y_GAS + 13) * SS), ((tip + ROD_L) * SS, (Y_GAS + 13) * SS)], fill=STEEL_DK,
           width=int(5 * SS))
    rect(d, (tip + ROD_L - 26, Y_GAS - 20, tip + ROD_L + 26, Y_GAS + 20), fill=(96, 104, 112), r=5)
    text(d, (X_COUPON, Y_GAS + 112), "coupon on a quartz sled", f48, INK, "ma")

    # the gate's plate drops across the tube once the arm is back
    g = gate_closed(t)
    y_top = Y_GAS - 86 + 56 * g
    rect(d, (GATE[0] + 6, y_top, GATE[1] - 6, y_top + 60), fill=(96, 104, 112))

    # gas parcels, steady flow, colored by how far the preheater has broken them down
    s = (t * V_GAS) % SPACING
    while s < CUM[-1] - 4:
        x, y = at(s)
        col = mix(GAS, EMPH, broken(s, t))
        d.ellipse([(x - DOT_R) * SS, (y - DOT_R) * SS, (x + DOT_R) * SS, (y + DOT_R) * SS], fill=col)
        s += SPACING

    white = (255, 255, 255)
    # bar chart: time the gas spends in the preheater; it fades out at T_CHEM
    g = smooth((t - T_BARS) / 1.0)
    a = smooth((t - (T_BARS - 0.5)) / 0.5) * (1.0 - smooth((t - T_CHEM) / 0.4))
    if a > 0:
        y0, x_bar, w_max = 630, 420, 1000.0
        sc = w_max / RES_C_S
        text(d, (60, y0), f"Time the gas spends in the preheater at {T_PRE_C:.0f} °C, 1,200 sccm", f48,
             mix(white, INK, a))
        rows = [("today's cell", RES_TODAY_S, (150, 150, 150), f"{RES_TODAY_S:.2f} s"),
                ("option C", RES_C_S, EMPH, f"{RES_C_S:.1f} s")]
        xr = x_bar + REQ302_S * sc                     # REQ-302's minimum
        for i, (lab, val, col, vt) in enumerate(rows):
            yy = y0 + 78 + 70 * i
            text(d, (60, yy), lab, f48, mix(white, INK, a))
            if g > 0:
                wb = max(4.0, val * sc * g)
                rect(d, (x_bar, yy + 8, x_bar + wb, yy + 52), fill=mix(white, col, a))
                xv = x_bar + wb + 16 if x_bar + wb > xr + 8 else max(x_bar + wb + 16, xr + 16)   # clear of the line
                text(d, (xv, yy), vt if g >= 1 else f"{val * g:.1f} s", f48,
                     mix(white, col if col == EMPH else INK, a))
        for yd in range(y0 + 74, y0 + 210, 16):
            d.line([(xr * SS, yd * SS), (xr * SS, (yd + 8) * SS)], fill=mix(white, INK, a), width=int(3 * SS))
        text(d, (xr - 10, y0 + 214), "REQ-302: at least 1 s", f48, mix(white, GRAYT, a), "ra")

    # the preheater's role: acetylene at the catalyst, preheater off (dot) to 750 °C (arrow head), 1 px per ppm
    b = smooth((t - T_CHEM - 0.4) / 0.4)
    if b > 0:
        g2 = smooth((t - T_CHEM - 0.8) / 1.0)
        y0, x0, sc = 630, 420, 1.0
        text(d, (60, y0), f"Acetylene at the catalyst, ppm: preheater off, then {T_PRE_C:.0f} °C", f48,
             mix(white, INK, b))
        for i, (lab, (v0, v1), col) in enumerate((("today's cell", C2H2_TODAY, (150, 150, 150)),
                                                  ("option C", C2H2_C, EMPH))):
            yy = y0 + 78 + 70 * i
            yc = yy + 30
            c = mix(white, col, b)
            text(d, (60, yy), lab, f48, mix(white, INK, b))
            xs = x0 + v0 * sc
            d.ellipse([(xs - 11) * SS, (yc - 11) * SS, (xs + 11) * SS, (yc + 11) * SS], fill=c)
            text(d, (xs - 20, yy), f"{v0:.0f}", f48, mix(white, col if col == EMPH else INK, b), "ra")
            if g2 > 0:
                v = v0 + (v1 - v0) * g2
                xe = x0 + v * sc
                if xe - xs > 24:
                    d.line([(xs * SS, yc * SS), ((xe - 20) * SS, yc * SS)], fill=c, width=int(8 * SS))
                    d.polygon([((xe - 26) * SS, (yc - 16) * SS), (xe * SS, yc * SS), ((xe - 26) * SS, (yc + 16) * SS)],
                              fill=c)
                text(d, (xe + 16, yy), f"{v:.0f}", f48, mix(white, col if col == EMPH else INK, b))
    return im


def still_layer() -> Image.Image:
    raw = subprocess.run(["git", "-C", str(ROOT), "show", f"{STILL_COMMIT}:{STILL_PATH}"], capture_output=True,
                         check=True).stdout
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    y0, y1 = STILL_CROP_Y
    view = im.crop((0, y0, W, y1))
    layer = Image.new("RGB", (W, H), "white")
    layer.paste(view, (0, 170))
    return layer.resize((W * SS, H * SS), Image.LANCZOS)


def frame(t: float, still: Image.Image) -> tuple[np.ndarray, str]:
    im = schematic(t)
    u = smooth((t - T_STILL0) / (T_STILL1 - T_STILL0))
    if u > 0:
        im = Image.blend(im, still, u)
    d = ImageDraw.Draw(im)
    for i, ln in enumerate(TITLE):
        text(d, (60, 16 + 76 * i), ln, font(64, True), INK)
    f48 = font(48)
    fits = [c for c in captions(t) if d.textlength(c, font=f48) <= (W - 120) * SS]
    if not fits:
        raise SystemExit(f"the caption does not fit at 48 px: {captions(t)[-1]}")
    cap = fits[0]
    text(d, (60, H - BOT + 18), cap, f48, INK)
    kind, tg = tag(t)
    if d.textlength(kind + "  " + tg, font=f48) > (W - 120) * SS:
        raise SystemExit(f"the tag does not fit at 48 px: {tg}")
    text(d, (60, H - 62), kind, f48, GRAYT)
    text(d, (60 + d.textlength(kind + "  ", font=f48) / SS, H - 62), tg, f48, (70, 70, 70))
    return np.asarray(im.resize((W, H), Image.LANCZOS)), cap


def main() -> int:
    global RES_TODAY_S, C2H2_TODAY
    n_ = P.numbers()                                  # ping J's JSONs, read as the first overlay reads them
    RES_TODAY_S = float(n_["tube_s"])
    C2H2_TODAY = (round(n_["c2h2_off"]), round(n_["c2h2_on"]))
    still = still_layer()
    OUT.mkdir(exist_ok=True)
    n = int(round(T_END * FPS))
    keys = {int(round(t * FPS)): k for k, t in (("insert", 2.5), ("hot", 8.0), ("bars", 11.5), ("chem", 15.0),
                                                ("limit", 17.0), ("still", 20.5))}
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                           f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf",
                           "18", "-movflags", "+faststart", str(OUT / "preheater_hotwall.mp4")], stdin=subprocess.PIPE)
    runs, last = [], None
    for f in range(n):
        t = f / FPS
        img, cap = frame(t, still)
        ff.stdin.write(img.tobytes())
        if f in keys:
            Image.fromarray(img).save(OUT / f"preheater_hotwall_{keys[f]}.png")
        if cap != last:
            runs.append(dict(text=cap, start_s=round(t, 2)))
            last = cap
    ff.stdin.close()
    ff.wait()
    for i, r in enumerate(runs):
        r["end_s"] = runs[i + 1]["start_s"] if i + 1 < len(runs) else round(n / FPS, 2)
    short = [r for r in runs if int(round((r["end_s"] - r["start_s"]) * FPS)) < int(round(MIN_CAPTION_S * FPS))]
    rep = dict(clip="out/preheater_hotwall.mp4", seconds=round(n / FPS, 2), fps=FPS,
               numbers=dict(residence_today_s=RES_TODAY_S, residence_option_c_s=RES_C_S, growth_furnace_C=T_GROWTH_C,
                            preheat_C=T_PRE_C, req302_min_s=REQ302_S, c2h2_today_ppm=list(C2H2_TODAY),
                            c2h2_option_c_ppm=list(C2H2_C)),
               sources={"residence_today_s": "simulation/coupled-cht/out/chem/byua_950_pre_it2.json tube_residence_s",
                        "c2h2_today_ppm": "simulation/coupled-cht/out/chem/byua_950_coarse_bare.json and "
                                          "byua_950_pre_it2.json X_at_catalyst C2H2 (preheater off, 750 °C)",
                        "residence_option_c_s": "simulation/coupled-cht/options/out/options_summary.csv, C (750) "
                                                f"preheat_residence_s 4.167, branch claude/hot-vs-cold-wall at "
                                                f"{OPTIONS_COMMIT}",
                        "c2h2_option_c_ppm": "the same CSV, C (off) and C (750) C2H2_ppm 455.56 and 951.66; RISK-349 "
                                             "(over-cracking at 850 and 950 °C) in requirements/risks.csv, same commit",
                        "growth_furnace_C": "design/growth/options/params.yaml option_c.growth_furnace.setpoint, "
                                            "branch claude/hot-vs-cold-wall",
                        "still": f"{STILL_PATH} at {STILL_COMMIT} (child 1)"},
               captions=runs, short_captions=short)
    (OUT / "preheater_hotwall.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps({k: rep[k] for k in ("seconds", "captions")}, indent=1, ensure_ascii=False))
    if short:
        print("captions shorter than", MIN_CAPTION_S, "s:", short)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
