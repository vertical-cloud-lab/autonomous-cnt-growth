"""Text cards for the v4 video, in the house style of media/figures-v3/style.py and the doumont-figures skill.

    python cards.py --out work/cards [--timeline work/timeline.json]

Cards: why the project simulates atoms (the MLIP context Sterling asked for at 9:11 of v3), the parts list
by module and the request against NSF's $1.4M line (from bom/cost.md, read when the card is made), the
evaporator's throughput, one card per open question for Rob and Brian (numbered, no dates or deadlines), and
the closing card on commenting with a timestamp. Same rules as the figures: 1920 x 1080, a one-message title
of at most 19 words at 64 px, every other text at least 48 px, gray plus one blue, nothing within 40 px of
the edge, and a tag at the bottom left. `check()` measures every text box and refuses a card that breaks a
rule. Numbers that come from a record are read from it here, so a changed record changes the card.
"""
import argparse
import json
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
W, H = 1920, 1080
M = 40  # margin every text keeps from the edge
TITLE_PX, TEXT_PX, TAG_PX = 64, 48, 48
INK, DARK, GRAY, LIGHT, EMPH = "#1A1A1A", "#4D4D4D", "#8C8C8C", "#C8C8C8", "#0072B2"
PALE = "#9CC3E0"  # the emphasis blue, lighter, for the high end of a range
FONT_R = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
FONT_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def font(px, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT_R, px)


class Card:
    def __init__(self, title, tag):
        self.im = Image.new("RGB", (W, H), "white")
        self.d = ImageDraw.Draw(self.im)
        self.boxes = []  # (box, px, what)
        if len(title.split()) > 19:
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
        self.pics = []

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

    def para(self, xy, s, px, fill, width, step=None, bold=False):
        """Wrapped text; returns the y below it."""
        x, y = xy
        for line in self.wrap(s, font(px, bold), width):
            self.text((x, y), line, px, fill, bold=bold)
            y += step or int(px * 1.3)
        return y

    def check(self):
        for (x0, y0, x1, y1), px, s in self.boxes:
            if px < TEXT_PX:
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


def money(s):
    return int(s.replace("$", "").replace(",", ""))


def cost_md():
    """Module rows and scenario rows of bom/cost.md, as numbers."""
    text = (REPO / "bom/cost.md").read_text()
    mods = {}
    for m in re.finditer(r"^\| (\S+) \| \[`[^`]+`\]\([^)]+\) \| (\d+) \| \$([\d,]+)(?: to \$([\d,]+))? \|", text, re.M):
        lo = money(m.group(3))
        mods[m.group(1)] = (int(m.group(2)), lo, money(m.group(4)) if m.group(4) else lo)
    tot = re.search(r"\*\*Baseline parts total: \$([\d,]+) to \$([\d,]+)\*\* \((\d+) lines with qty > 0, (\d+) vendors\)",
                    text)
    scen = {}
    for m in re.finditer(r"^\| \*\*([^*]+)\*\* \([^|]*\) \| \$([\d,]+) to \$([\d,]+) \| \$([\d,]+) to \$([\d,]+) \| "
                         r"up to \$([\d,]+) \|", text, re.M):
        scen[m.group(1)] = dict(parts=(money(m.group(2)), money(m.group(3))),
                                request=(money(m.group(4)), money(m.group(5))), with_indirect=money(m.group(6)))
    ph = re.search(r"quote-placeholder (\d+) \((\d+) %\)", text)
    return dict(modules=mods, total=(money(tot.group(1)), money(tot.group(2))), lines=int(tot.group(3)),
                vendors=int(tot.group(4)), scenarios=scen, placeholders=(int(ph.group(1)), int(ph.group(2))))


def k(v):
    return f"${v / 1000:,.0f}k"


def range_bars(c, rows, x0, x1, y, vmax, step, ticks, unit_fmt, label_w=None):
    """Horizontal range bars: solid to the low end, lighter to the high end, the value printed after."""
    scale = (x1 - x0) / vmax
    for i, (label, lo, hi, emph) in enumerate(rows):
        yy = y + i * step
        col, pale = (EMPH, PALE) if emph else (GRAY, LIGHT)
        c.text((x0 - 24, yy + 2), label, TEXT_PX, INK if emph else DARK, bold=emph, anchor="ra")
        c.d.rectangle((x0, yy + 6, x0 + max(lo * scale, 3), yy + step - 26), fill=col)
        c.d.rectangle((x0 + lo * scale, yy + 6, x0 + max(hi * scale, lo * scale + 3), yy + step - 26), fill=pale)
        c.pic((x0, yy + 6, x0 + hi * scale, yy + step - 26))
        c.text((x0 + hi * scale + 18, yy + 2), unit_fmt(lo, hi), TEXT_PX, EMPH if emph else DARK, bold=emph)
    ya = y + len(rows) * step
    c.d.line((x0, y - 6, x0, ya - 16), fill=LIGHT, width=3)
    return ya


def cost_parts(out, cm):
    mods = cm["modules"]
    lo, hi = cm["total"]
    rob = mods["robotics"]
    share = round(100 * rob[2] / hi)
    c = Card(f"The parts list comes to {k(lo)} to {k(hi)}; the robot cell is {share} % of the high end",
             f"REAL list prices and estimates: bom/cost.md, {cm['lines']} lines from {cm['vendors']} vendors")
    names = {"robotics": "robot cell", "metrology": "catalyst thickness", "growth": "growth module",
             "safety": "gas and safety", "mechanical": "custom indenter", "fab": "shop time"}
    rows = sorted(((names[n], v[1], v[2], n == "robotics") for n, v in mods.items() if n in names),
                  key=lambda r: -r[2])
    others = [(n, v) for n, v in mods.items() if n not in names and n != "total"]
    olo, ohi = sum(v[1] for _, v in others), sum(v[2] for _, v in others)
    rows.append(("all the rest", olo, ohi, False))
    y = range_bars(c, rows, 560, 1500, c.top + 10, 230000, 92, None, lambda a, b: f"{k(a)} to {k(b)}")
    n, pct = cm["placeholders"]
    c.text((M, y + 10), f"{n} prices still wait on quotes; they are {pct} % of the high end.", TEXT_PX, GRAY)
    c.save(out / "cost_parts.png")
    return dict(total=(lo, hi), robot=rob, robot_share_high=share, rows=rows)


def cost_request(out, cm):
    sc = cm["scenarios"]
    order = [("Baseline", "Baseline", False), ("Science case", "Science case (recommended)", True),
             ("Science case + in-situ Raman", "+ in-situ Raman", False),
             ("Science case + catalyst evaporator", "+ catalyst evaporator", False),
             ("Commercial indenter route", "Buy a nanoindenter instead", False)]
    c = Card("Every scenario but buying a commercial nanoindenter stays under NSF's $1.4 million line",
             "From bom/cost.md and bom/budget.yaml; personnel at placeholder rates")
    x0, x1 = 860, 1700
    vmax = 1800000
    scale = (x1 - x0) / vmax
    y = c.top + 20
    step = 96
    for i, (key, label, emph) in enumerate(order):
        lo, hi = sc[key]["request"]
        yy = y + i * step
        col = EMPH if emph else GRAY
        c.text((x0 - 24, yy + 2), label, TEXT_PX, INK if emph else DARK, bold=emph, anchor="ra")
        c.d.rectangle((x0 + lo * scale, yy + 8, x0 + hi * scale, yy + step - 28), fill=col)
        c.pic((x0 + lo * scale, yy + 8, x0 + hi * scale, yy + step - 28))
    line_x = x0 + 1400000 * scale
    ya = y + len(order) * step
    c.d.line((line_x, y - 10, line_x, ya), fill=INK, width=4)
    c.d.line((x0, ya, x1, ya), fill=LIGHT, width=3)
    for v in (0.5e6, 1.0e6, 1.5e6):
        c.d.line((x0 + v * scale, ya, x0 + v * scale, ya + 14), fill=LIGHT, width=3)
        c.text((x0 + v * scale, ya + 22), f"${v / 1e6:.1f}M", TEXT_PX, GRAY, anchor="ma")
    c.text((x0 - 24, ya + 22), "request, low to high", TEXT_PX, GRAY, anchor="ra")
    c.text((M, ya + 110), "Above $1.4M, NSF also asks for regional or national impact (NSF 27-500).", TEXT_PX, DARK)
    s = sc["Science case"]
    c.text((M, ya + 180), f"If the parts also carry indirect costs, the science case reaches ${s['with_indirect'] / 1e6:.2f}M.",
           TEXT_PX, GRAY)
    c.save(out / "cost_request.png")
    return {key: sc[key] for key, _, _ in order}


def evap_cost(out):
    t = (REPO / "design/substrate/out/throughput.md").read_text()
    supply = int(re.search(r"\*\*Supply:\*\* ([\d,]+) coupons a week", t).group(1).replace(",", ""))
    demand = int(re.search(r"so (\d+) coupons a week at most", t).group(1))
    r = (REPO / "design/substrate/README.md").read_text()
    plo, phi = re.search(r"Its parts cost \*\*\$([\d,]+) to \$([\d,]+)\*\*", r).groups()
    c = Card(f"One evaporator could coat {supply:,} coupons a week; the growth cell uses at most {demand}",
             "SIMULATED batch times: design/substrate/out/throughput.md")
    x0, x1 = 700, 1700
    scale = (x1 - x0) / 1100
    y = c.top + 40
    rows = [("evaporator, around the clock", supply, GRAY), ("growth cell, at most", demand, EMPH)]
    for i, (label, v, col) in enumerate(rows):
        yy = y + i * 130
        c.text((x0 - 24, yy + 10), label, TEXT_PX, INK if col == EMPH else DARK, bold=col == EMPH, anchor="ra")
        c.d.rectangle((x0, yy, x0 + v * scale, yy + 80), fill=col)
        c.pic((x0, yy, x0 + v * scale, yy + 80))
        c.text((x0 + v * scale + 18, yy + 10), f"{v:,} a week", TEXT_PX, col, bold=col == EMPH)
    yy = y + 2 * 130 + 40
    c.text((M, yy), "A batch: 8 carriers (7 coupons and a witness) in about 71 min.", TEXT_PX, DARK)
    c.text((M, yy + 80), f"Its parts: ${money(plo) / 1000:,.0f}k to ${money(phi) / 1000:,.0f}k, an option, "
           "not in the baseline.", TEXT_PX, DARK)
    c.save(out / "evap_cost.png")
    return dict(supply=supply, demand=demand, parts=(money(plo), money(phi)))


def mlip_why(out):
    """Why the project simulates atoms: the four ways one particle can stop and the mark each leaves."""
    c = Card("Each way growth can stop leaves its own mark in what this instrument records",
             "SIMULATED and published predictions: simulation/mlip/science_case.md (run 11)")
    rows = [("Carbon covers the particle", "growth stops sooner when it starts faster"),
            ("Iron is lost into the alumina", "its lifetime doesn't change with the carbon feed"),
            ("The particle changes phase", "a break in the trend with temperature"),
            ("Too few tubes left growing", "an abrupt stop, after the density drops")]
    xa, xb = M, 800
    y = c.top + 10
    c.text((xa, y), "How growth stops", TEXT_PX, GRAY)
    c.text((xb, y), "What the height and mass show", TEXT_PX, GRAY)
    y += 80
    c.d.line((M, y - 12, W - M, y - 12), fill=LIGHT, width=3)
    for i, (a, b) in enumerate(rows):
        emph = i == 0
        c.text((xa, y), a, TEXT_PX, EMPH if emph else INK, bold=emph)
        c.text((xb, y), b, TEXT_PX, EMPH if emph else DARK)
        y += 84
    y += 30
    c.text((M, y), "Atom-scale runs follow one particle for 10 to 160 ns; quantum", TEXT_PX, DARK)
    c.text((M, y + 66), "calculations alone are too slow to see it die.", TEXT_PX, DARK)
    c.save(out / "mlip_why.png")


def twin_cards(out):
    """The digital twin's year: the cell against a hand-run tube furnace (issue 72, preliminary)."""
    t = json.loads((HERE / "twin_numbers.json").read_text())
    tag = f"SIMULATED, PRELIMINARY: digital twin, issue 72 at {t['commit']}"
    y1, g, c, cy = t["year1_tested"], t["growing_share"], t["cost_per_tested_with_capital"], t["cost_per_year_with_capital_k"]
    ratio = round(y1["cell"] / y1["furnace"])
    c1 = Card(f"Simulated for a year, the cell tests {ratio} times as many forests as a hand-run furnace", tag)
    xa, xb, xc = M, 1180, 1560
    y = c1.top + 10
    c1.text((xb, y), "the cell", TEXT_PX, EMPH, bold=True, anchor="ra")
    c1.text((xc + 300, y), "furnace", TEXT_PX, GRAY, bold=True, anchor="ra")
    y += 80
    c1.d.line((M, y - 12, W - M, y - 12), fill=LIGHT, width=3)
    rows = [("Tested forests, year one", f"{y1['cell']:,}", f"{y1['furnace']:,}"),
            ("Share of the year growing forests", f"{g['cell']} %", f"{g['furnace']} %"),
            ("Cost per tested forest, capital included", f"${c['cell']}", f"${c['furnace']}"),
            ("Cost a year, capital included", f"${cy['cell']}k", f"${cy['furnace']}k")]
    for a, b, d in rows:
        c1.text((xa, y), a, TEXT_PX, DARK)
        c1.text((xb, y), b, TEXT_PX, EMPH, bold=True, anchor="ra")
        c1.text((xc + 300, y), d, TEXT_PX, GRAY, anchor="ra")
        y += 84
    c1.text((M, y + 20), "Furnace: a tube furnace run by hand in staffed hours; medians of 12 runs.",
            TEXT_PX, GRAY)
    c1.save(out / "twin_1.png")

    b, w = t["best_recipe_year5_pct"], t["within_5pct_seeds"]
    c2 = Card(f"A furnace that sets the water finds the tallest forest more often: {w['furnace_water_set']} "
              f"of {w['of']} tries, the cell {w['cell']}",
              f"SIMULATED, PRELIMINARY: stand-in labs, 16 tries each; issue 72 at {t['commit']}")
    x0, x1 = 900, 1700
    scale = (x1 - x0) / 100
    y = c2.top + 20
    c2.text((M, y), "Best recipe after 5 years, share of the tallest forest possible:", TEXT_PX, DARK)
    y += 90
    for label, v, col in [("the cell", b["cell"], EMPH), ("furnace, water set", b["furnace_water_set"], GRAY),
                          ("furnace, no water control", b["furnace_no_water"], GRAY)]:
        c2.text((x0 - 24, y + 4), label, TEXT_PX, INK if col == EMPH else DARK, bold=col == EMPH, anchor="ra")
        c2.d.rectangle((x0, y + 8, x0 + v * scale, y + 62), fill=col)
        c2.pic((x0, y + 8, x0 + v * scale, y + 62))
        c2.text((x0 + v * scale + 18, y + 4), f"{v} %", TEXT_PX, col, bold=col == EMPH)
        y += 90
    y += 20
    le, tt = t["log_ei_year1_pct"], t["twin_truth_furnace_within_5pct"]
    c2.text((M, y), f"The gap is how the cell picks recipes: another rule reaches {le['value']} % in a year,",
            TEXT_PX, DARK)
    c2.text((M, y + 70), f"but its predictions for untried recipes are then off by {le['model_miss_pct']} %.",
            TEXT_PX, DARK)
    # child 2's growth model (fitted to published data): its best recipe heats the gas apart from the coupon,
    # which a single-zone furnace can't do (issue 72's README, "Where the autonomous lab doesn't win")
    c2.para((M, y + 150), f"Where the best recipe also needs the gas preheated on its own, the furnace gets within "
            f"5 % in {'none' if tt['value'] == 0 else tt['value']} of {tt['of']}.", TEXT_PX, GRAY, W - 2 * M)
    c2.save(out / "twin_2.png")

    # the second model: child 3's costs by category over ten years (issue 72 at bb1cd83)
    ty = t["ten_year"]
    cell, furn = ty["cell"], ty["furnace"]
    n_ratio = cell["tested"] / furn["tested"]
    c_ratio = cell["total"] / furn["total"]
    c3 = Card(f"Over ten simulated years, the cell tests {n_ratio:.0f} times as many forests for "
              f"{c_ratio:.1f} times the cost",
              f"SIMULATED, PRELIMINARY: second model, 16 runs of 10 years; issue 72 at {ty['commit']}")
    y = c3.top + 10
    c3.text((M, y), "A steady year (year 10)", TEXT_PX, GRAY)
    c3.text((xb, y), "the cell", TEXT_PX, EMPH, bold=True, anchor="ra")
    c3.text((xc + 300, y), "by hand", TEXT_PX, GRAY, bold=True, anchor="ra")
    y += 80
    c3.d.line((M, y - 12, W - M, y - 12), fill=LIGHT, width=3)
    a10, b10 = cell["year10"], furn["year10"]
    rows = [("Tested forests a year", f"{a10['tested']:,}", f"{b10['tested']:,}"),
            ("Consumables", k(a10["consumables"]), k(b10["consumables"])),
            ("Capital, amortized", k(a10["capital"]), k(b10["capital"])),
            ("Labor", k(a10["labor"]), k(b10["labor"])),
            ("Running costs: power, service, spares", k(a10["running"]), k(b10["running"])),
            ("A year in all", k(a10["total"]), k(b10["total"])),
            ("Per tested forest, over ten years", f"${cell['per_tested']:.0f}", f"${furn['per_tested']:.0f}")]
    for i, (a_, b_, d_) in enumerate(rows):
        last = i >= len(rows) - 2
        c3.text((xa, y), a_, TEXT_PX, INK if last else DARK, bold=last and i == len(rows) - 1)
        c3.text((xb, y), b_, TEXT_PX, EMPH, bold=True, anchor="ra")
        c3.text((xc + 300, y), d_, TEXT_PX, GRAY, anchor="ra")
        y += 80
    c3.save(out / "twin_3.png")


QUESTIONS = [
    # key, question (the card's title, after its number), for whom, the numbers behind it
    ("q1", "Which of the 21 science questions should the instrument be built around?", "For Rob",
     ["Every requirement, part and test traces back to them.",
      "9 ask how growth sets a forest's structure; 10, its mechanics."]),
    ("q2", "Which forests should the first recipes grow, to match what your group grows now?", "For Rob",
     ["Catalyst, gases, temperature and height of today's forests:",
      "the loop would start there, then explore."]),
    ("q3", "Is one 15 mm coupon per carrier right, with a 10 to 12 mm catalyst square?", "For Rob and Brian",
     ["21 coupons per 100 mm wafer; room for 9 indents, where the tests need 4.",
      "The catalyst stays within 10 °C on this heater (REQ-301)."]),
    ("q4", "Can the catalyst be flat films, graded by a wedge or stripes, with no lithography?", "For Rob",
     ["A wedge grades the iron from 0.5 to 2 nm across one coupon.",
      "Three 4 mm stripes give three fixed thicknesses."]),
    ("q5", "Should the request include the autonomous evaporator, or should people make coupons by hand?",
     "For Rob",
     ["Evaporator parts: $137k to $181k.",
      "Without it: about 190 more hours of hand work a year."]),
    ("q6", "Would BYU allow unattended growth runs on nights and weekends?", "For Rob, with BYU safety",
     ["With them: about 5,700 tested forests a year.",
      "With a person present for every run: about 1,400."]),
    ("q7", "Does the 15-week setup plan fit your students, and who owns each test?", "For Rob and Brian",
     ["Flat punch, cyclic loading and bending on foil, set up in parallel:",
      "22.9 person-weeks, 18.5 of them students'."]),
    ("q8", "Is 0.05 nm the right iron-thickness target for your forests?", "For Rob",
     ["Noda's group (2007): forests grew 0.1 to 1 mm tall between",
      "0.36 and 0.43 nm of iron. The stations are sized to 0.05 nm."]),
    ("q9", "Who joins as co-PIs and senior personnel, and who manages the instrument?", "For Rob",
     ["The proposal has to name them; the manager keeps",
      "the checks and the training current."]),
    ("q10", "Materials Research first and CMMI second: who talks with the program officers?", "For Rob",
     ["The managing unit sets who reviews the proposal.",
      "The strategy note lists the program officers by name."]),
    ("q11", "Can we have your lab's floor plan, with its exhaust, power and doors?", "For Rob",
     ["The cell fits in 27.9 m² with two benches and the fume hood.",
      "Next come the exhaust, the power circuits and the door widths."]),
]


def question_cards(out):
    for i, (key, q, who, lines) in enumerate(QUESTIONS, 1):
        c = Card(f"{i}. {q}", "OPEN QUESTION: answer with a comment at this time")
        c.text((M, c.top + 10), who, TEXT_PX, EMPH, bold=True)
        y = c.top + 120
        for line in lines:
            c.text((M, y), line, TEXT_PX, DARK)
            y += 72
        # the number, large, so a viewer can name it in a comment
        c.text((W - M, c.bottom - 10), f"{i}", 200, LIGHT, bold=True, anchor="rd")
        c.save(out / f"{key}.png")


def example_time(timeline, key="q3", into=2.0):
    """m:ss a moment into the beat the example comment answers, so the example link lands on it."""
    if not timeline or not Path(timeline).exists():
        return "9:05"
    rows = json.loads(Path(timeline).read_text())
    t = int(next(r["start"] for r in rows if r["key"] == key) + into)
    return f"{t // 60}:{t % 60:02d}"


def feedback_card(out, ts):
    c = Card(f"Start a comment with a time like {ts}, and YouTube links it to that moment",
             "EXAMPLE of a comment, not a real one")
    x0, y0, x1, y1 = M, c.top + 40, W - M, c.top + 330
    c.d.rounded_rectangle((x0, y0, x1, y1), radius=24, outline=LIGHT, width=4)
    c.text((x0 + 40, y0 + 40), "Viewer", TEXT_PX, GRAY, bold=True)
    bx = c.text((x0 + 40, y0 + 140), ts, TEXT_PX, EMPH)
    c.d.line((bx[0], bx[3] + 6, bx[2], bx[3] + 6), fill=EMPH, width=3)
    c.text((bx[2] + 24, y0 + 140), "On question 3: why not a 20 mm coupon?", TEXT_PX, INK)
    c.text((M, y1 + 60), "Records: github.com/vertical-cloud-lab/autonomous-cnt-growth", TEXT_PX, DARK)
    c.save(out / "feedback.png")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="work/cards")
    ap.add_argument("--timeline", help="build_video.py --plan-only's timeline.json: the example comment's time")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    cm = cost_md()
    nums = dict(cost_parts=cost_parts(out, cm), cost_request=cost_request(out, cm), evaporator=evap_cost(out))
    mlip_why(out)
    twin_cards(out)
    question_cards(out)
    ts = example_time(a.timeline)
    feedback_card(out, ts)
    nums["example_comment_time"] = ts
    (out / "cards.json").write_text(json.dumps(nums, indent=1, default=str))
    print(json.dumps(nums, indent=1, default=str))


if __name__ == "__main__":
    main()
