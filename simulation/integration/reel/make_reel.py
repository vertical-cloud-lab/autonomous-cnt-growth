"""Results reel of the simulation wave (PR 42): committed figures with title cards, rendered to MP4.

Every slide is a figure the runs committed; nothing is re-simulated here. Each frame carries a tag
saying what it is (simulation or published data). The figure grows slowly (97 to 100 % of its box) so the
reel is not a slideshow of frozen frames; slides cross-fade over half a second.

    python simulation/integration/reel/make_reel.py            # writes out/reel.mp4 and out/poster.png
    python simulation/integration/reel/make_reel.py --sheet    # also a contact sheet of the slides

Needs Pillow and imageio-ffmpeg (for the ffmpeg binary). Run from the repository root.
"""
import argparse
import subprocess
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / "out"
W, H, FPS, FADE = 1920, 1080, 24, 12
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SIM = "SIMULATION"
DATA = "PUBLISHED DATA"

# (seconds, title, figure path or None for a card, tag, caption)
SLIDES = [
    (5, "Simulation wave: what the analyses found", None, None,
     "Autonomous CNT growth instrument, design progression. PR 42, 2026-12-11.\n"
     "Ten analyses of the concept. Every number is from a simulation or from published data:\n"
     "the instrument is not built, and nothing here was measured on it."),
    (6, "Run 1, thermal FEA (CalculiX): the cell at a 950 C set point",
     "simulation/thermal-fea/out/figures/cut_h2ar60_950_bare.png", SIM,
     "In 60/40 H2/Ar the substrate runs 171 K below the heater's thermocouple, mostly across the gas gap "
     "in the button's recess. Every seal stays inside its rating; the PEEK connector reaches 110 C."),
    (6, "Run 1, thermal FEA: the side viewport's glass",
     "simulation/thermal-fea/out/figures/window_kodial_sapphire.png", SIM,
     "The Kodial glass carries 8.3 to 13.3 MPa of rim tension against a 4 to 6 MPa allowable. "
     "Sapphire in the same mount stays under 3 % of its strength."),
    (6, "Run 2, CFD (OpenFOAM): the preheat tube at 1200 sccm and 750 C",
     "simulation/cfd/figures/tube_field.png", SIM,
     "Gas and quartz temperature from the inlet through the 200 mm heated zone to the cell. "
     "The gas cools to 38 to 43 C before it reaches the cell."),
    (8, "Run 2, CFD: how long the gas is actually hot",
     "simulation/cfd/figures/tube_exposure.png", SIM,
     "0.90 s on average in the heated zone, but 0.66 s within 25 K of the set point (0.49 to 0.69 s over "
     "the furnace-profile brackets), against REQ-302's 1 s. Proposed: a measured gas-treatment target instead (DEC-330)."),
    (6, "Run 2, CFD with conduction: temperature across the coupon",
     "simulation/cfd/figures/coupon_temperature_base-m4.png", SIM,
     "As drawn, the coupon spans 172 K at a 750 C mean against REQ-301's 5 C. "
     "A 2 in. button with a SiC carrier and the coupon centered gives 11 K."),
    (6, "Run 2, CFD: a gas switch at the coupon",
     "simulation/cfd/figures/cell_step_response_base-m4.png", SIM,
     "50 % of the new feed at 27 s and 90 % at 134 s, against REQ-304's 5 s: "
     "the heater's plume stirs the 1.9 L cell like a tank."),
    (6, "Run 3, gas chemistry (Cantera): the preheater's setting",
     "simulation/gas-chemistry/out/figures/dose_vs_preheat.png", SIM,
     "BYU's 750 C hot-wall treatment at a 768 to 809 C setting; Plata's published range at 744 to 870 C. "
     "Three mechanisms agree within about 10 C."),
    (6, "Run 4, structural: floor vibration and the height camera",
     "simulation/structural/out/fig_image_motion.png", SIM,
     "As designed, the camera's view moves 9.6 um RMS on an upper floor. "
     "Carried by the cell stands on a stiff bracket: 0.27 um (REQ-401 asks 2 um)."),
    (5, "Run 5, power and utilities: Monte Carlo of a run and a day",
     "simulation/power-utilities/figures/fig_monte_carlo.png", SIM,
     "REQ-310 cycle 41.9 min in run 5's stage model (P95 45.9); 105 W peak into the cooling water. "
     "The 10 A stage supply stalls at 480 C, so a 20 A unit is proposed."),
    (8, "Run 6, forest mechanics: a blind indentation check",
     "simulation/forest-mechanics/figures/indent_lu2012.png", SIM,
     "A forest model fitted to compression only, indented with Lu's 100 um flat punch: "
     "0.50 to 0.62 MPa against the published 0.50 to 0.60 MPa plateau."),
    (6, "Run 6, forest mechanics: where the forest gives way",
     "simulation/forest-mechanics/figures/indent_fields.png", SIM,
     "Collapse starts under the punch face and spreads down. Dense forests need 37 to 70 N "
     "for 80 % strain on a 1.5 mm pillar, beyond the 10 N cell."),
    (6, "Run 7, infiltration: how full the forest is when its top seals",
     "simulation/infiltration/out/fig_fill_map.png", SIM,
     "With the preheater off, forests up to 2 mm fill uniformly to about 880 C; with it on, the fill "
     "drops above about 850 C. A hot-wall furnace stays uniform only below about 760 to 830 C."),
    (5, "Run 8, reactive MD (ReaxFF, trends only)",
     "simulation/md/runner/out/fig_arrhenius.png", SIM,
     "On an Fe65 particle: C-H scission 0.13 eV, full dehydrogenation 0.32 eV, far below the "
     "1.0 to 2.8 eV of forest growth. Why a particle dies is out of its reach."),
    (6, "Run 9, mesoscale: telling termination hypotheses apart",
     "simulation/mesoscale/out/termination/discrimination.png", SIM,
     "Height alone cannot separate a collective stop from a synchronous one. "
     "Height plus mass at 10 ug separates all six hypotheses (48 of 48 Monte Carlo runs)."),
    (5, "Run 10, validation data: Hart's in-situ growth curves",
     "simulation/validation-data/growth/out/hart2006_insitu_kinetics.png", DATA,
     "One of 92 published datasets the analyses are checked against, each with its source, page "
     "and reading uncertainty."),
    (6, "What is open", None, None,
     "Decisions for Rob and Sterling: docs/overview.md, section 7a, items 1 and 8 to 17.\n"
     "Requirements, risks, decisions and interfaces updated in PR 42, all proposed, none accepted.\n"
     "Next: POC-301 (gas and preheat) and POC-302 (stage temperature) test these numbers."),
]


def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else FONT, size)


def wrap(draw, text, fnt, width):
    lines = []
    for para in text.split("\n"):
        words, line = para.split(), ""
        for w in words:
            trial = (line + " " + w).strip()
            if draw.textlength(trial, font=fnt) <= width:
                line = trial
            else:
                lines.append(line)
                line = w
        lines.append(line)
    return lines


def layout(title, tag, caption, card):
    """The static parts of a slide: header, tag, caption, footer."""
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    if card:
        d.rectangle([0, 0, W, H], fill=(24, 32, 44))
        d.text((120, 330), title, font=font(64, True), fill="white")
        y = 470
        for line in wrap(d, caption, font(36), W - 240):
            d.text((120, y), line, font=font(36), fill=(210, 220, 232))
            y += 54
        d.text((120, H - 80), "BYU Vertical Cloud Lab · autonomous-cnt-growth · PR 42", font=font(24), fill=(150, 160, 175))
        return im, None
    d.rectangle([0, 0, W, 104], fill=(240, 242, 245))
    tw = d.textlength(tag, font=font(26, True))
    size = 42
    while size > 30 and d.textlength(title, font=font(size, True)) > W - 48 - (48 + tw + 36) - 60:
        size -= 1
    d.text((48, 28 + (42 - size) // 2), title, font=font(size, True), fill=(20, 24, 30))
    d.rounded_rectangle([W - 48 - tw - 36, 28, W - 48, 76], radius=10,
                        fill=(255, 236, 214) if tag == SIM else (220, 236, 255))
    d.text((W - 48 - tw - 18, 38), tag, font=font(26, True), fill=(140, 70, 0) if tag == SIM else (20, 70, 140))
    y = 905
    for line in wrap(d, caption, font(32), W - 120)[:3]:
        d.text((60, y), line, font=font(32), fill=(25, 30, 38))
        y += 44
    d.text((60, H - 36), "Simulation wave, PR 42, 2026-12-11 · figures from each run's folder under simulation/",
           font=font(20), fill=(120, 126, 135))
    return im, (40, 118, W - 40, 890)


def frames_for(slide):
    secs, title, fig, tag, caption = slide
    base, box = layout(title, tag, caption, fig is None)
    n = int(secs * FPS)
    if fig is None:
        for _ in range(n):
            yield base
        return
    src = Image.open(ROOT / fig).convert("RGB")
    bw, bh = box[2] - box[0], box[3] - box[1]
    s = min(bw / src.width, bh / src.height)
    for i in range(n):
        # grow from 97 % to 100 % of the box: a slow zoom that never crops the figure's labels
        z = s * (0.97 + 0.03 * i / max(n - 1, 1))
        im = src.resize((int(src.width * z), int(src.height * z)), Image.BILINEAR)
        f = base.copy()
        f.paste(im, (box[0] + (bw - im.width) // 2, box[1] + (bh - im.height) // 2))
        yield f


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet", action="store_true", help="also write a contact sheet of the slides")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "22",
           "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(OUT / "reel.mp4")]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    prev_tail, thumbs, count = None, [], 0
    for k, slide in enumerate(SLIDES):
        frames = list(frames_for(slide))
        if prev_tail is not None:
            for j in range(FADE):
                a = (j + 1) / (FADE + 1)
                proc.stdin.write(Image.blend(prev_tail, frames[j], a).tobytes())
                count += 1
            frames = frames[FADE:]
        for f in frames[:-1]:
            proc.stdin.write(f.tobytes())
            count += 1
        prev_tail = frames[-1]
        mid = frames[len(frames) // 2]
        thumbs.append(mid.resize((W // 4, H // 4)))
        if k == 4:
            mid.save(OUT / "poster.png")
    proc.stdin.write(prev_tail.tobytes())
    count += 1
    proc.stdin.close()
    proc.wait()
    print(f"wrote {OUT / 'reel.mp4'}: {count} frames, {count / FPS:.1f} s")
    if args.sheet:
        cols = 4
        rows = (len(thumbs) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * W // 4, rows * H // 4), "white")
        for i, t in enumerate(thumbs):
            sheet.paste(t, ((i % cols) * W // 4, (i // cols) * H // 4))
        sheet.save(OUT / "sheet.png")


if __name__ == "__main__":
    main()
