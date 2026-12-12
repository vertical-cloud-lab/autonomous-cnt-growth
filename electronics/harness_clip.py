"""A short clip of the wiring harnesses laid out with their labels (PR 70, ping E).

Each harness's WireViz drawing (electronics/out/H*.png, made by build_harnesses.py from connections.csv) is shown
whole, then the view moves in to where the labels can be read and pans across the drawing. Titles and labels follow
.claude/skills/doumont-figures: one message per harness with its counts recounted from connections.csv, 1920 x 1080,
a tag in the bottom-left corner, every frame whole.

    /tmp/cadvenv/bin/python electronics/harness_clip.py   -> /tmp/cnt-fab/clips/harnesses.mp4,
                                                             electronics/out/harness-clip-frame.png
"""
from __future__ import annotations

import csv
import pathlib
import subprocess
from collections import Counter

from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
W, H = 1920, 1080
TOP, BOT = 170, 150
FPS = 24
EMPH = (214, 96, 26)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
NAMES = {
    "H1": ("H1_ac_mains", "carries the 120 V mains from the wall disconnect to every supply and the UPS battery"),
    "H2": ("H2_safety_chain", "runs the E-stops, gas detectors and door switches through the safety controller to the "
                              "heater contactors"),
    "H3": ("H3_heater_thermocouples", "feeds the heater and keeps every thermocouple in alloy wire to its "
                                      "instrument"),
    "H4": ("H4_mfc_bus", "puts the mass flow controllers on one RS-485 bus and the furnace on serial"),
    "H5": ("H5_valves_vacuum", "wires the gas valves, vacuum gauges and pump to the PLC inputs and outputs"),
    "H6": ("H6_instruments_cameras", "connects the instruments, cameras and network by USB and Ethernet"),
}


def font(px, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, px)


def wrap(d, text, f, width):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=f) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    lines.append(cur)
    return lines


def compose(view, title, label, tag):
    im = Image.new("RGB", (W, H), "white")
    im.paste(view, (0, TOP))
    d = ImageDraw.Draw(im)
    ft = font(54, True)
    lines = wrap(d, title, ft, W - 120)[:2]
    y = 20 if len(lines) == 2 else 52
    for ln in lines:
        d.text((60, y), ln, font=ft, fill=(20, 20, 20))
        y += 68
    d.text((60, H - BOT + 14), label, font=font(48), fill=EMPH)
    d.text((60, H - 52), tag, font=font(30), fill=(120, 120, 120))
    return im


def view_of(img, cx, cy, scale):
    """the region of img around (cx, cy) shown at `scale` source px per screen px, letterboxed on white"""
    vw, vh = W, H - TOP - BOT
    sw, sh = vw * scale, vh * scale
    box = (cx - sw / 2, cy - sh / 2, cx + sw / 2, cy + sh / 2)
    canvas = Image.new("RGB", (int(round(sw)), int(round(sh))), "white")
    x0, y0 = int(round(box[0])), int(round(box[1]))
    crop = img.crop((max(0, x0), max(0, y0), min(img.width, x0 + canvas.width), min(img.height, y0 + canvas.height)))
    canvas.paste(crop, (max(0, -x0), max(0, -y0)))
    return canvas.resize((vw, vh), Image.LANCZOS)


def counts():
    made, total = Counter(), Counter()
    for r in csv.DictReader(open(HERE / "connections.csv")):
        h = (r.get("harness") or "").strip()
        total[h] += 1
        if (r.get("kind") or r.get("type") or "").strip().lower() not in ("factory", "factory cable", "jumper",
                                                                           "comb jumper", "reason"):
            made[h] += 1
    return total


def main():
    out = pathlib.Path("/tmp/cnt-fab/clips")
    out.mkdir(parents=True, exist_ok=True)
    tot = counts()
    path = out / "harnesses.mp4"
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                             "%dx%d" % (W, H), "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                             "-crf", "20", str(path)], stdin=subprocess.PIPE)
    n = 0
    tag = "RENDER: WireViz 0.4.1 drawing of the agent-proposed netlist; nothing is built yet"
    for hid, (stem, what) in NAMES.items():
        img = Image.open(HERE / "out" / (stem + ".png")).convert("RGB")
        k = sum(v for h, v in tot.items() if h.upper().startswith(hid))
        title = "%s %s: %d connections" % (hid, what, k)
        vw, vh = W, H - TOP - BOT
        fit = max(img.width / vw, img.height / vh) * 1.02
        near = 1.25                      # source px per screen px when panning: labels readable
        # a path: whole drawing (1.5 s), move in to the left end, pan to the right end along the middle band(s)
        bands = [img.height / 2] if img.height / near < vh * 2.2 else [img.height * 0.3, img.height * 0.7]
        keys = [(img.width / 2, img.height / 2, fit, 36)]
        for i, by in enumerate(bands):
            xs = [vw * near / 2, img.width - vw * near / 2] if i % 2 == 0 else [img.width - vw * near / 2,
                                                                                 vw * near / 2]
            keys.append((xs[0], by, near, 30))
            keys.append((xs[1], by, near, int(110 / len(bands))))
        keys.append((img.width / 2, img.height / 2, fit, 30))
        cur = keys[0]
        for j in range(keys[0][3]):
            v = view_of(img, cur[0], cur[1], cur[2])
            proc.stdin.write(compose(v, title, "%s: the whole harness" % hid, tag).tobytes())
            n += 1
        for a, b in zip(keys[:-1], keys[1:]):
            for j in range(b[3]):
                t = (j + 1) / b[3]
                t = t * t * (3 - 2 * t)
                cx, cy = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                # zoom in log space
                sc = a[2] * (b[2] / a[2]) ** t
                v = view_of(img, cx, cy, sc)
                lab = ("%s: wire id, gauge, color and both ends on every label" % hid if sc < fit * 0.8
                       else "%s: the whole harness" % hid)
                fr = compose(v, title, lab, tag)
                proc.stdin.write(fr.tobytes())
                n += 1
                if hid == "H2" and j == b[3] // 2 and b[2] == near:
                    fr.save(HERE / "out" / "harness-clip-frame.png")
    proc.stdin.close()
    proc.wait()
    print("%d frames (%.1f s) -> %s" % (n, n / FPS, path))


if __name__ == "__main__":
    main()
