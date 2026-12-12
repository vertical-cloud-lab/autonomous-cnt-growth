"""A short clip of the wiring harnesses laid out with their labels (PR 70, ping E).

Each harness's WireViz drawing (electronics/out/H*.png, made by build_harnesses.py from connections.csv) is shown
whole, then one of its cables close up, drawn from connections.csv with every wire's id, gauge, color, length, pins
and terminations in text of 44 px or more (a pan across the WireViz drawing cut labels at the frame's edges). Titles and labels follow
.claude/skills/doumont-figures: one message per harness with its counts recounted from connections.csv, 1920 x 1080,
a tag in the bottom-left corner, every frame whole.

    /tmp/cadvenv/bin/python electronics/harness_clip.py   -> /tmp/cnt-fab/clips/harnesses.mp4,
                                                             electronics/out/harness-clip-frame.png
"""
from __future__ import annotations

import csv
import pathlib
import re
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
    "H2": ("H2_safety_chain", "runs the E-stops, gas detectors and door switches into the safety controller"),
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
    lines = wrap(d, title, ft, W - 120)
    assert len(lines) <= 2, "title needs %d lines: %s" % (len(lines), title)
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
    total = Counter()
    for r in csv.DictReader(open(HERE / "connections.csv")):
        total[(r.get("harness") or "").strip()] += 1
    return total


# one cable per harness, drawn close up from connections.csv; each title was checked against the rows (check_card)
CLOSE = {
    "H1": ("H1-CORD-A", "Cord A brings circuit A to breaker QF0 and ground bar PE on three 12 AWG wires; only the "
                        "ground gets a ferrule"),
    "H2": ("H2-ESTOP1", "E-stop 1 has two channels, each a pulse out and a return: four 18 AWG cores, ferrules at "
                        "both ends"),
    "H3": ("H3-TCX1", "Heater thermocouple: type K alloy wire from jack TJ1 to the LabJack, screw terminals at "
                      "both ends"),
    "H4": ("H4-G24", "An MFC's DB9: RS-485 pair, drain and two power wires, ferruled at strip X3 and soldered at "
                     "the plug"),
    "H5": ("H5-AIRUN", "The dew-point transmitter's 4-20 mA signal crosses from strip X2 to X1 for PLC analog "
                       "input 6: two 18 AWG cores"),
    "H6": ("H6-LC-ATL", "The at-line load cell's own leads go straight into the screw terminals of the LabJack's "
                        "CB37"),
}
COL = {"BK": (30, 30, 30), "WH": (250, 250, 250), "RD": (200, 35, 35), "GN": (35, 140, 65), "YE": (235, 200, 0),
       "BU": (35, 85, 200), "BN": (125, 75, 35), "OG": (235, 125, 0), "VT": (130, 60, 170), "GY": (140, 140, 140),
       "PK": (240, 140, 170)}
WORDS = (("yellow", "YE"), ("red", "RD"), ("black", "BK"), ("white", "WH"), ("blue", "BU"), ("green", "GN"),
         ("orange", "OG"), ("brown", "BN"))


def wire_look(c):
    """(fill colors, short name): a color code (WireViz style, two codes for a stripe) or a color word; cores
    whose colors are not verified, shields and the rest are drawn gray and named as written"""
    s = (c or "").strip()
    m = re.match(r"([A-Z]{2})([A-Z]{2})?(\b|$)", s)
    if m and m.group(1) in COL:
        cols = [COL[m.group(1)]] + ([COL[m.group(2)]] if m.group(2) in COL else [])
        return cols, m.group(0)
    low = s.lower()
    for w_, code in WORDS:
        if low.startswith(w_):
            return [COL[code]], w_
    m = re.search(r"core (\d+)", s)
    if m:
        return [(165, 165, 165)], "core " + m.group(1)
    return [(165, 165, 165)], s.split(" (")[0][:12]


def short(t, n=26):
    t = (t or "").split(" (")[0].replace("mm2", "mm²").replace("stripped solid type K", "stripped type K").strip()
    return t if len(t) <= n else t[:n - 1].rstrip() + "…"


def fit_text(d, text, f, width):
    if d.textlength(text, font=f) <= width:
        return text
    while text and d.textlength(text + "…", font=f) > width:
        text = text[:-1]
    return text.rstrip() + "…"


def card(rows):
    """a close-up of one cable: both ends' devices, each wire in its color with its id, gauge, color and length,
    and each end's pin and termination; every text 44 px or more"""
    vw, vh = W, H - TOP - BOT
    im = Image.new("RGB", (vw, vh), "white")
    d = ImageDraw.Draw(im)
    fb, fn, fs = font(48, True), font(44), font(42)
    bx = [(40, 600), (1320, 1880)]
    r0 = rows[0]
    to_tags = list(dict.fromkeys(r["to_tag"] for r in rows))
    to_parts = list(dict.fromkeys(short(r["to_part"], 40) for r in rows))
    for (x0, x1), tag, part in ((bx[0], r0["from_tag"], r0["from_part"]),
                                (bx[1], " and ".join(to_tags), "; ".join(to_parts))):
        d.text((x0 + 20, 8), tag, font=fb, fill=(20, 20, 20))
        assert d.textlength(short(part, 40), font=fn) <= x1 - x0 - 40, part
        d.text((x0 + 20, 64), short(part, 40), font=fn, fill=(110, 110, 110))
    n = len(rows)
    top, bot = 150, vh - 20
    pitch = min(150, (bot - top) / n)
    y_first = top + pitch / 2 + max(0, (bot - top - pitch * n) / 2)
    for (x0, x1) in bx:
        d.rectangle((x0, top - 10, x1, top + pitch * n + 10 + max(0, (bot - top - pitch * n) / 2) * 2),
                    outline=(120, 120, 120), width=3)
    for i, r in enumerate(rows):
        y = y_first + i * pitch
        cols, cname = wire_look(r["color"])
        xa, xb = bx[0][1], bx[1][0]
        d.rectangle((xa, y - 7, xb, y + 7), fill=cols[0], outline=(90, 90, 90), width=2)
        if len(cols) > 1:
            for xs in range(int(xa) + 10, int(xb) - 20, 44):
                d.rectangle((xs, y - 5, xs + 20, y + 5), fill=cols[1])
        awg = r["awg"] if r["awg"] not in ("", "n/a") else "?"
        lab = "%s  %s AWG %s  %s m" % (r["wire_id"], awg, cname, r["length_m"])
        assert d.textlength(lab, font=fs) <= xb - xa - 20, lab
        d.text(((xa + xb) / 2, y - 12), lab, font=fs, fill=(30, 30, 30), anchor="md")
        for side, ((x0, x1), pin, term) in enumerate(((bx[0], r["from_terminal"], r["term_from"]),
                                                      (bx[1], r["to_terminal"], r["term_to"]))):
            pw = max(d.textlength(str(q["to_terminal" if side else "from_terminal"]), font=font(44, True))
                     for q in rows)
            d.text((x0 + 20, y), str(pin), font=font(44, True), fill=(20, 20, 20), anchor="lm")
            tt = short(term, 40)
            assert d.textlength(tt, font=fn) <= x1 - x0 - pw - 70, tt
            d.text((x0 + 50 + pw, y), tt, font=fn, fill=(70, 70, 70), anchor="lm")
    return im


def check_card(hid, cable, rows):
    """the hand-written title must match the rows it describes"""
    import re as _re
    title = CLOSE[hid][1]
    n_words = {"two": 2, "three": 3, "four": 4, "five": 5}
    m = _re.search(r"\b(two|three|four|five) \d+ AWG", title)
    if m:
        assert len(rows) == n_words[m.group(1)], (cable, len(rows), m.group(1))
    m = _re.search(r"(\d+) AWG", title)
    if m:
        assert all(r["awg"] == m.group(1) for r in rows), (cable, m.group(1))
    assert len({r["from_tag"] for r in rows}) == 1 and len({r["to_tag"] for r in rows}) <= 2, cable


def main():
    out = pathlib.Path("/tmp/cnt-fab/clips")
    out.mkdir(parents=True, exist_ok=True)
    tot = counts()
    allrows = list(csv.DictReader(open(HERE / "connections.csv")))
    path = out / "harnesses.mp4"
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                             "%dx%d" % (W, H), "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                             "-crf", "20", str(path)], stdin=subprocess.PIPE)
    n = 0
    tag_w = "RENDER: WireViz 0.4.1 drawing of the agent-proposed netlist; nothing is built yet"
    tag_c = "RENDER: drawn from electronics/connections.csv (agent-proposed); nothing is built yet"
    vw, vh = W, H - TOP - BOT
    for hid, (stem, what) in NAMES.items():
        img = Image.open(HERE / "out" / (stem + ".png")).convert("RGB")
        k = tot.get(hid, 0)
        title = "%s %s: %d connections" % (hid, what, k)
        fit = max(img.width / vw, img.height / vh) * 1.03
        whole = view_of(img, img.width / 2, img.height / 2, fit)
        f_whole = compose(whole, title, "%s: the whole harness, as WireViz draws it" % hid, tag_w)
        cable, ctitle = CLOSE[hid]
        rows = [r for r in allrows if r["cable"] == cable]
        check_card(hid, cable, rows)
        f_card = compose(card(rows), ctitle, "%s close-up: cable %s, every wire labeled" % (hid, cable), tag_c)
        for _ in range(60):
            proc.stdin.write(f_whole.tobytes())
            n += 1
        for j in range(12):
            proc.stdin.write(Image.blend(f_whole, f_card, (j + 1) / 13).tobytes())
            n += 1
        for _ in range(96):
            proc.stdin.write(f_card.tobytes())
            n += 1
        if hid == "H4":
            f_card.save(HERE / "out" / "harness-clip-frame.png")
        f_card.save("/tmp/cnt-fab/frames/card_%s.png" % hid)
        f_whole.save("/tmp/cnt-fab/frames/whole_%s.png" % hid)
    proc.stdin.close()
    proc.wait()
    print("%d frames (%.1f s) -> %s" % (n, n / FPS, path))


if __name__ == "__main__":
    main()
