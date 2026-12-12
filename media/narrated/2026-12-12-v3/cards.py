"""Text cards for the v3 video, in the house style of media/figures-v3/style.py.

    python cards.py --out work/cards

Cards: the forests-per-year arithmetic (the one place it is shown on screen), one card per open question
for Rob and Brian (no dates or deadlines, per Sterling), and the closing card on commenting with a
timestamp. Same rules as the figures: 1920 x 1080, a one-message title of at most 19 words at 64 px, every
other text at least 48 px, gray plus one blue, nothing within 40 px of the edge, and a tag at the bottom
left. `check()` measures every text box and refuses a card that breaks a rule.

The forests-per-year numbers are computed here from the cross-checked cycle times (PR 42's T1, as
media/figures-v3/out/runs_per_day.json records them) and the stated schedule, and written to
work/cards/forests_per_year.json so the README and the report quote the same numbers.
"""
import argparse
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
W, H = 1920, 1080
M = 40  # margin every text keeps from the edge
TITLE_PX, TEXT_PX, TAG_PX = 64, 48, 48
INK, DARK, GRAY, LIGHT, EMPH = "#1A1A1A", "#4D4D4D", "#8C8C8C", "#C8C8C8", "#0072B2"
FONT_R = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
FONT_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def font(px, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT_R, px)


class Card:
    def __init__(self, title, tag):
        self.im = Image.new("RGB", (W, H), "white")
        self.d = ImageDraw.Draw(self.im)
        self.boxes = []  # (box, px, what)
        words = title.split()
        if len(words) > 19:
            raise ValueError(f"title over 19 words: {title}")
        self.title_lines = self.wrap(title, font(TITLE_PX), W - 2 * M)
        if len(self.title_lines) > 2:
            raise ValueError(f"title over two lines: {title}")
        y = 30
        for line in self.title_lines:
            self.text((M, y), line, TITLE_PX, INK)
            y += int(TITLE_PX * 1.2)
        self.top = y + 30
        self.text((M, H - M - TAG_PX - 4), tag, TAG_PX, GRAY)
        self.bottom = H - M - TAG_PX - 30
        self.pics = []  # boxes of pasted frames and drawings

    def pic(self, box):
        self.pics.append(tuple(int(v) for v in box))

    @staticmethod
    def wrap(text, f, width):
        lines, cur = [], ""
        for w in text.split():
            t = (cur + " " + w).strip()
            if f.getlength(t) <= width:
                cur = t
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
        return lines

    def text(self, xy, s, px, fill, bold=False, anchor="la"):
        f = font(px, bold)
        self.d.text(xy, s, font=f, fill=fill, anchor=anchor)
        box = self.d.textbbox(xy, s, font=f, anchor=anchor)
        self.boxes.append((box, px, s))
        return box

    def check(self):
        for (x0, y0, x1, y1), px, s in self.boxes:
            if px < TEXT_PX and px != TITLE_PX:
                raise ValueError(f"text under 48 px: {s}")
            if x0 < M - 3 or y0 < M - 15 or x1 > W - M + 3 or y1 > H - M + 5:
                raise ValueError(f"text within {M} px of the edge: {s} {(x0, y0, x1, y1)}")
        for i, (a, _, sa) in enumerate(self.boxes):
            for b, _, sb in self.boxes[i + 1:]:
                if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                    raise ValueError(f"texts overlap: {sa!r} and {sb!r}")
        for p in self.pics:
            if p[0] < M or p[1] < M or p[2] > W - M or p[3] > H - M:
                raise ValueError(f"picture within {M} px of the edge: {p}")
            for a, _, sa in self.boxes:
                if a[0] < p[2] and p[0] < a[2] and a[1] < p[3] and p[1] < a[3]:
                    raise ValueError(f"text {sa!r} overlaps a picture {p}")

    def save(self, path):
        self.check()
        self.im.save(path)


# rows on the card at each beat of scene 19: runs a day; weekdays; maintenance; faults and running days;
# forests a year; one shift
FPY_ROWS_SHOWN = [1, 2, 3, 5, 6, 7]


def forests_per_year(out):
    rpd = json.loads((REPO / "media/figures-v3/out/runs_per_day.json").read_text())
    mins = rpd["numbers"]["minutes_per_run"]
    slow, fast = mins["thermal model, pick at 50 °C"], mins["thermal model, pick at 100 °C"]
    weekdays = 5 * 50
    maint = round(weekdays / 10)
    faults = round(weekdays / 10)
    days = weekdays - maint - faults
    runs_lo, runs_hi = 1440 / slow, 1440 / fast  # 24 h a day
    r_lo, r_hi = round(runs_lo), round(runs_hi)
    f_lo, f_hi = days * r_lo, days * r_hi
    # one attended 8 h shift: only whole runs fit, and the last must finish before the person leaves
    n_lo, n_hi = math.floor(480 / slow), math.floor(480 / fast)
    s_lo, s_hi = days * n_lo, days * n_hi
    nums = dict(minutes_per_run=[round(fast, 2), round(slow, 2)], runs_per_day_24h=[r_lo, r_hi],
                runs_per_day_exact=[round(runs_lo, 2), round(runs_hi, 2)], weekdays=weekdays,
                maintenance_days=maint, fault_days=faults, running_days=days,
                forests_per_year=[f_lo, f_hi], one_8h_shift_runs_per_day=[n_lo, n_hi], one_8h_shift=[s_lo, s_hi],
                source="media/figures-v3/out/runs_per_day.json (PR 42 cross-check T1)",
                schedule="agent-proposed: 24 h on weekdays, 50 weeks; 1 day in 10 maintenance, 1 in 10 faults")

    rows = [
        (f"Runs a day: 24 h at {fast:.0f} to {slow:.0f} min a run", f"{r_lo} to {r_hi}", DARK),
        ("Weekdays: 5 a week for 50 weeks", f"{weekdays} days", DARK),
        ("Planned maintenance: 1 day in 10", f"− {maint} days", DARK),
        ("Faults and repairs: 1 day in 10", f"− {faults} days", DARK),
        ("Running days", f"{days} days", INK),
        (f"Forests a year, one per run: {days} × {r_lo} to {r_hi}", f"{f_lo:,} to {f_hi:,}", EMPH),
        (f"One attended 8 h shift instead: {days} × {n_lo} to {n_hi}", f"{s_lo:,} to {s_hi:,}", GRAY),
    ]
    # one card per beat of the narration, each with one more row (the last one has them all)
    for stage, n in enumerate(FPY_ROWS_SHOWN, 1):
        c = Card(f"Around the clock on weekdays, the cell grows {f_lo:,} to {f_hi:,} forests a year",
                 "SIMULATED run time (thermal model, cross-check T1); schedule assumed")
        y = c.top + 10
        step = 92
        for i, (label, val, col) in enumerate(rows[:n]):
            if i in (4, 6):
                c.d.line((M, y - 14, W - M, y - 14), fill=LIGHT, width=3)
            c.text((M, y), label, TEXT_PX, col, bold=(col == EMPH))
            c.text((W - M, y), val, TEXT_PX, col, bold=(col == EMPH), anchor="ra")
            y += step
        c.save(out / f"forests_per_year_{stage}.png")
    c.save(out / "forests_per_year.png")
    (out / "forests_per_year.json").write_text(json.dumps(nums, indent=1))
    return nums


QUESTIONS = [
    ("q1", "Which of the 21 proposed science questions can only this instrument answer?", "Rob", "1"),
    ("q2", "How many tested forests does the science need, and over what time?", "Rob", "12"),
    ("q3", "Which mechanical test comes first: flat punch, cyclic loading or bending on foil?", "Rob and Brian",
     "7, 56"),
    ("q4", "What coupon size, and how many coupons per run?", "Rob", "20"),
    ("q5", "Who joins as co-PIs and senior personnel, and who manages the instrument?", "Rob", "48, 49"),
    ("q6", "Go or no-go for this round, which NSF division, and which room?", "Rob, with BYU", "33 to 35, 44"),
]


def arrow(c, x0, x1, y, col=GRAY):
    c.d.line((x0, y, x1 - 4, y), fill=col, width=5)
    c.d.polygon([(x1, y), (x1 - 22, y - 13), (x1 - 22, y + 13)], fill=col)


def q1_trace(c, y):
    """How the design traces back to the science questions: counted in the records."""
    import csv
    import re
    sq = len(set(re.findall(r"^\s*-?\s*id:\s*(SQ-\d+)", (REPO / "requirements/questions.yaml").read_text(), re.M)))
    req = len(set(re.findall(r"^\s*-?\s*id:\s*(REQ-\d+)", (REPO / "requirements/requirements.yaml").read_text(), re.M)))
    bom = sum(1 for r in csv.DictReader(open(REPO / "bom/bom.csv")) if r["status"] != "dropped")
    blocks = re.split(r"\n(?=\s*- id:)", (REPO / "requirements/requirements.yaml").read_text())
    from_sq = sum(1 for blk in blocks if re.search(r"id:\s*REQ-\d+", blk) and re.search(r"SQ-\d+", blk))
    cols = [(f"{sq}", "science questions", "all proposed"), (f"{req}", "requirements", f"{from_sq} from the questions"),
            (f"{bom}", "parts in the BOM", "cite requirements")]
    w = (W - 2 * M - 2 * 140) // 3
    for k, (n, what, note) in enumerate(cols):
        x = M + k * (w + 140)
        c.text((x + w // 2, y + 40), n, 120, EMPH if k == 0 else INK, bold=True, anchor="ma")
        c.text((x + w // 2, y + 200), what, TEXT_PX, DARK, anchor="ma")
        c.text((x + w // 2, y + 270), note, TEXT_PX, GRAY, anchor="ma")
        if k < 2:
            arrow(c, x + w + 20, x + w + 120, y + 100)
    c.text((M, y + 400), "REAL: counted in requirements/ and bom/bom.csv", TEXT_PX, GRAY)
    return {"science_questions": sq, "requirements": req, "requirements_citing_a_question": from_sq, "bom_lines": bom}


def q2_range(c, y, nums):
    """The two schedules' forests a year, as ranges on one axis."""
    x0, x1, top = M + 640, W - M - 80, y + 40
    scale = (x1 - x0) / 6000
    rows = [("Around the clock, weekdays", nums["forests_per_year"], EMPH),
            ("One 8 h shift a day", nums["one_8h_shift"], GRAY)]
    for k, (label, (lo, hi), col) in enumerate(rows):
        yy = top + k * 150
        c.text((M, yy + 8), label, TEXT_PX, DARK)
        c.d.rectangle((x0 + lo * scale, yy, x0 + hi * scale, yy + 70), fill=col)
        c.pic((x0 + lo * scale, yy, x0 + hi * scale, yy + 70))
        c.text((x0 + lo * scale - 16, yy + 84), f"{lo:,} to {hi:,}", TEXT_PX, col, anchor="la")
    ya = top + 300
    c.d.line((x0, ya, x1, ya), fill=LIGHT, width=3)
    for v in (0, 2000, 4000, 6000):
        c.d.line((x0 + v * scale, ya, x0 + v * scale, ya + 14), fill=LIGHT, width=3)
        c.text((x0 + v * scale, ya + 24), f"{v:,}", TEXT_PX, GRAY, anchor="ma")
    c.text((M, ya + 24), "forests a year", TEXT_PX, GRAY)
    c.text((M, ya + 130), "SIMULATED run time; schedule assumed (see the forests-a-year card)", TEXT_PX, GRAY)


def q3_tests(c, y, clips):
    """The three tests the indenter can run, as whole frames from ping B's build clip."""
    import subprocess
    shots = [(51.0, "Flat punch"), (31.0, "Cyclic loading"), (126.8, "Bending on foil")]
    tw, th, gap = 600, 338, (W - 2 * M - 3 * 600) // 2
    for k, (t, label) in enumerate(shots):
        png = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t}", "-i", str(Path(clips) / "atline-indenter.mp4"),
                              "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"],
                             capture_output=True, check=True).stdout
        import io
        im = Image.open(io.BytesIO(png)).convert("RGB").resize((tw, th), Image.LANCZOS)
        x = M + k * (tw + gap)
        c.im.paste(im, (x, y))
        c.d.rectangle((x, y, x + tw - 1, y + th - 1), outline=LIGHT, width=2)
        c.pic((x, y, x + tw, y + th))
        c.text((x, y + th + 20), label, TEXT_PX, INK, bold=True)
    c.text((M, y + th + 110), "RENDER: whole frames from the at-line indenter's build clip", TEXT_PX, GRAY)


def q4_carriers(c, y):
    """The carrier each model assumes today (IF-01), drawn to one scale."""
    s = 7.0  # px per mm
    colw = (W - 2 * M) // 3
    cy = y + 150
    quartz, edge = "#E9E9E9", DARK
    # growth cell: fused quartz 44 x 32 mm, one 20 x 20 mm Si coupon
    cx = M + colw // 2
    gw, gh = 44 * s, 32 * s
    c.d.rectangle((cx - gw / 2, cy - gh / 2, cx + gw / 2, cy + gh / 2), fill=quartz, outline=edge, width=3)
    c.d.rectangle((cx - 10 * s, cy - 10 * s, cx + 10 * s, cy + 10 * s), fill=EMPH)
    c.pic((cx - gw / 2, cy - gh / 2, cx + gw / 2, cy + gh / 2))
    # robot cell: fused quartz 60 x 30 mm, 90 deg notches 2.7 mm deep in the long sides, 25.6 mm square pocket
    cx = M + colw + colw // 2
    rw, rh, nd = 60 * s, 30 * s, 2.71 * s
    pts = [(cx - rw / 2, cy - rh / 2), (cx - nd, cy - rh / 2), (cx, cy - rh / 2 + nd), (cx + nd, cy - rh / 2),
           (cx + rw / 2, cy - rh / 2), (cx + rw / 2, cy + rh / 2), (cx + nd, cy + rh / 2), (cx, cy + rh / 2 - nd),
           (cx - nd, cy + rh / 2), (cx - rw / 2, cy + rh / 2)]
    c.d.polygon(pts, fill=quartz, outline=edge, width=3)
    c.d.rectangle((cx - 12.8 * s, cy - 12.8 * s + nd / 2, cx + 12.8 * s, cy + 12.8 * s - nd / 2), outline=EMPH,
                  width=4)
    c.pic((cx - rw / 2, cy - rh / 2, cx + rw / 2, cy + rh / 2))
    # indenter: 25.4 mm disc on a 1 in. kinematic base, an 8 mm chip
    cx = M + 2 * colw + colw // 2
    r = 12.7 * s
    c.d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=quartz, outline=edge, width=3)
    c.d.rectangle((cx - 4 * s, cy - 4 * s, cx + 4 * s, cy + 4 * s), fill=EMPH)
    c.pic((cx - r, cy - r, cx + r, cy + r))
    labels = [("Growth cell", "44 × 32 mm quartz", "20 mm coupon"),
              ("Robot cell", "60 × 30 mm quartz", "25 mm pocket"),
              ("Indenter", "25.4 mm disc", "8 mm chip")]
    for k, (a, b2, c2) in enumerate(labels):
        x = M + k * colw + colw // 2
        c.text((x, cy + 140), a, TEXT_PX, INK, bold=True, anchor="ma")
        c.text((x, cy + 200), b2, TEXT_PX, DARK, anchor="ma")
        c.text((x, cy + 260), c2, TEXT_PX, EMPH, anchor="ma")
    c.text((M, cy + 350), "RENDER: drawn to one scale from each model's carrier (IF-01)", TEXT_PX, GRAY)


def q6_room(c, y):
    """What the room has to provide, from facility/requirements.md."""
    rows = [("Floor area", "40 m² or more (REQ-930)"),
            ("Lab exhaust, not recirculated", "750 cfm or more (REQ-931)"),
            ("Power", "six 120 V, 20 A circuits")]
    for k, (a, b2) in enumerate(rows):
        yy = y + 30 + k * 92
        c.text((M, yy), a, TEXT_PX, DARK)
        c.text((W - M, yy), b2, TEXT_PX, INK, anchor="ra")
    c.text((M, y + 330), "From facility/requirements.md (agent-proposed)", TEXT_PX, GRAY)


def question_cards(out, nums, clips):
    counts = {}
    for i, (key, q, who, ref) in enumerate(QUESTIONS, 1):
        c = Card(f"{i}. {q}", f"OPEN QUESTION, docs/overview.md section 8, no. {ref}")
        c.text((M, c.top), who, TEXT_PX, EMPH, bold=True)
        y = c.top + 100
        if key == "q1":
            counts = q1_trace(c, y)
        elif key == "q2":
            q2_range(c, y, nums)
        elif key == "q3" and clips:
            q3_tests(c, y, clips)
        elif key == "q4":
            q4_carriers(c, y)
        elif key == "q6":
            q6_room(c, y)
        c.save(out / f"{key}.png")
    return counts


def example_time(timeline, key="thermal_cut_950", into=2.0):
    """m:ss a moment into the beat the example comment asks about, so the example link lands on it."""
    if not timeline:
        return "2:35"
    rows = json.loads(Path(timeline).read_text())
    t = int(next(r["start"] for r in rows if r["key"] == key) + into)
    return f"{t // 60}:{t % 60:02d}"


def feedback_card(out, ts):
    c = Card(f"Type a time like {ts} in a comment, and YouTube links it to that moment",
             "EXAMPLE of a comment, not a real one")
    x0, y0, x1, y1 = M, c.top + 40, W - M, c.top + 330
    c.d.rounded_rectangle((x0, y0, x1, y1), radius=24, outline=LIGHT, width=4)
    c.text((x0 + 40, y0 + 40), "Viewer", TEXT_PX, GRAY, bold=True)
    bx = c.text((x0 + 40, y0 + 140), ts, TEXT_PX, EMPH)
    c.d.line((bx[0], bx[3] + 6, bx[2], bx[3] + 6), fill=EMPH, width=3)
    c.text((bx[2] + 24, y0 + 140), "Why is the coupon so much cooler than the heater?", TEXT_PX, INK)
    c.text((M, y1 + 60), "Records: github.com/vertical-cloud-lab/autonomous-cnt-growth", TEXT_PX, DARK)
    c.save(out / "feedback.png")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="work/cards")
    ap.add_argument("--timeline", help="build_video.py --plan-only's timeline.json: the example comment's time")
    ap.add_argument("--clips", help="fetch_clips.py's folder: question 3 shows frames of the indenter's build clip")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    nums = forests_per_year(out)
    nums["trace_counts"] = question_cards(out, nums, a.clips)
    ts = example_time(a.timeline)
    feedback_card(out, ts)
    print("example comment time", ts)
    print(json.dumps(nums, indent=1))


if __name__ == "__main__":
    main()
