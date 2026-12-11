#!/usr/bin/env python3
"""Download one TraceParts part's STEP at a person's pace: plain headed Chrome on :99, xdotool only,
the page read from screenshots by OCR. Nothing attaches to the browser (no CDP, no Playwright).

    tp.py search PART [TERM]       search traceparts.com for TERM (default PART); print result titles
                                   that contain PART as a whole token, with screen coordinates
    tp.py open X Y PART            click a result, then check the page's "Manufacturer Part Number"
    tp.py step VENDOR PART [FMT]   choose FMT (default "STEP AP214") in the CAD models list, click
                                   download, wait for the zip, move it to /tmp/traceparts/VENDOR/PART/
    tp.py shot NAME                screenshot (scaled 0.6) to /tmp/tp-shots/NAME.png

Every step saves a screenshot in /tmp/tp-shots (never committed: they show a signed-in page).
Stop at an MTCaptcha or any "verify you are human" page and report it; never solve or retry it.
"""
import hashlib, json, os, re, shutil, subprocess, sys, time
os.environ["DISPLAY"] = ":99"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from xshot import grab  # noqa: E402
from PIL import Image  # noqa: E402
import pytesseract  # noqa: E402

INC = "/tmp/traceparts/_incoming"
ROOT = "/tmp/traceparts"
SHOTS = "/tmp/tp-shots"
LOG = "/tmp/traceparts/downloads.jsonl"
os.makedirs(SHOTS, exist_ok=True)
os.makedirs(INC, exist_ok=True)


def screen():
    w, h, rows = grab(); stride = 3 * w + 1
    return Image.frombytes("RGB", (w, h), b"".join(rows[r * stride + 1:(r + 1) * stride] for r in range(h)))


def save(img, name):
    name = name.replace("/", "_")
    img.resize((int(img.width * 0.6), int(img.height * 0.6)), Image.LANCZOS).save(f"{SHOTS}/{name}.png")


def ocr_lines(img, box=(0, 0, 1600, 1000)):
    crop = img.crop(box); big = crop.resize((crop.width * 2, crop.height * 2), Image.LANCZOS)
    d = pytesseract.image_to_data(big, output_type=pytesseract.Output.DICT)
    lines = {}
    for i, t in enumerate(d["text"]):
        t = t.strip()
        if not t:
            continue
        x = box[0] + (d["left"][i] + d["width"][i] / 2) / 2; y = box[1] + (d["top"][i] + d["height"][i] / 2) / 2
        lines.setdefault((d["block_num"][i], d["par_num"][i], d["line_num"][i]), []).append((t, int(x), int(y)))
    return [(" ".join(w[0] for w in ws), ws) for ws in lines.values()]


def xdo(*a):
    subprocess.run(["xdotool", *map(str, a)], check=True)


def nav(url):
    subprocess.run([os.path.join(HERE, "nav.sh"), url], check=True)


def norm(s):
    return re.sub(r"[^A-Z0-9]", "", s.upper().replace("O", "0"))


def captcha_check(img, tag):
    text = " ".join(t for t, _ in ocr_lines(img)).lower()
    if any(k in text for k in ("mtcaptcha", "captcha", "verify you are human", "not a robot", "are you a robot")):
        save(img, f"{tag}-CAPTCHA")
        print("STOP: a captcha or human check is on the page; not solving it")
        sys.exit(9)


def teal_x(img, y, x0, x1):
    """x of the first teal pixel run (the active download icon) on row y between x0 and x1."""
    px = img.load()
    for x in range(x0, x1):
        r, g, b = px[x, y]
        if r < 80 and g > 150 and b > 140 and g - r > 90:
            return x
    return None


def cmd_search(part, term=None):
    term = term or part
    nav(f"https://www.traceparts.com/en/search?Keywords={term}")
    time.sleep(12)
    img = screen(); save(img, f"{part}-1-results"); captcha_check(img, part)
    want = norm(part)
    hits = 0
    for text, ws in ocr_lines(img, (380, 380, 1270, 1000)):
        toks = [norm(w[0]) for w in ws]
        if want in toks or want in norm(text):
            hits += 1
            print(f"[{ws[0][1]},{ws[0][2]}] {text}")
    count = [t for t, _ in ocr_lines(img, (380, 380, 800, 420))]
    print("results line:", count[:2], "| exact-token lines:", hits)


def cmd_open(x, y, part):
    xdo("mousemove", x, y, "click", 1)
    time.sleep(12)
    img = screen(); save(img, f"{part}-2-page"); captcha_check(img, part)
    for text, ws in ocr_lines(img, (500, 260, 1170, 760)):
        print(f"[{ws[0][1]},{ws[0][2]}] {text}")


def find_select(img):
    for text, ws in ocr_lines(img, (500, 700, 1170, 1000)):
        for t, x, y in ws:
            if t.lower().startswith("please") or t.upper().startswith("STEP"):
                return x, y
    return None


def cmd_step(vendor, part, fmt="STEP AP214"):
    img = screen()
    loc = find_select(img)
    if not loc:
        xdo("mousemove", 800, 600); xdo("click", "--repeat", 3, "--delay", 200, 5); time.sleep(1.5)
        img = screen(); loc = find_select(img)
    if not loc:
        save(img, f"{part}-3-noselect"); print("no CAD models select found"); sys.exit(3)
    sx, sy = loc
    want = fmt.split()[-1]
    sel = " ".join(t for t, _ in ocr_lines(img, (sx - 120, sy - 25, sx + 140, sy + 25)))
    if want not in sel.replace(" ", ""):
        xdo("mousemove", sx, sy, "click", 1); time.sleep(1.2)
        xdo("type", "--delay", 60, "STEP"); time.sleep(0.6)
        n = {"AP203": 0, "AP214": 1, "AP242": 2}.get(want, 1)
        for _ in range(n):
            xdo("key", "Down"); time.sleep(0.3)
        xdo("key", "Return"); time.sleep(1.2)
    img = screen(); save(img, f"{part}-3-format")
    sel = " ".join(t for t, _ in ocr_lines(img, (sx - 120, sy - 25, sx + 140, sy + 25)))
    print("select reads:", sel)
    if want not in sel.replace(" ", ""):
        print("format not selected; stopping"); sys.exit(4)
    ix = teal_x(img, sy, sx + 60, sx + 330)
    if ix is None:
        print("download icon not found"); sys.exit(5)
    before = set(os.listdir(INC))
    xdo("mousemove", ix + 8, sy, "click", 1)
    got = wait_new(before, 20)
    if not got:
        img = screen(); save(img, f"{part}-4-panel"); captcha_check(img, part)
        py = None
        for text, ws in ocr_lines(img, (1235, 230, 1600, 360)):
            if norm(part) in norm(text):
                py = ws[0][2]; break
        y = (py or 266) + 27
        px_ = teal_x(img, y, 1520, 1590) or 1540
        xdo("mousemove", px_ + 8, y, "click", 1)
        got = wait_new(before, 60)
    if not got:
        img = screen(); save(img, f"{part}-5-nofile"); print("no file arrived"); sys.exit(6)
    dest = os.path.join(ROOT, vendor, part.replace("/", "_")); os.makedirs(dest, exist_ok=True)
    out = []
    for f in got:
        shutil.move(os.path.join(INC, f), os.path.join(dest, f))
        h = hashlib.sha256(open(os.path.join(dest, f), "rb").read()).hexdigest()
        out.append({"file": f, "sha256": h, "bytes": os.path.getsize(os.path.join(dest, f))})
    rec = {"t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "vendor": vendor, "part": part,
           "format": fmt, "files": out}
    with open(LOG, "a") as fh:
        fh.write(json.dumps(rec) + "\n")
    print(json.dumps(rec))
    xdo("key", "Escape")


def wait_new(before, timeout):
    t0 = time.time()
    while time.time() - t0 < timeout:
        time.sleep(1)
        names = os.listdir(INC)
        partial = [f for f in names if f.endswith(".crdownload")]
        new = set(n for n in names if not n.endswith(".crdownload")) - before
        if new and not partial:
            time.sleep(1); return sorted(new)
    return []


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        print(__doc__); sys.exit(2)
    if a[0] == "search":
        cmd_search(*a[1:3])
    elif a[0] == "open":
        cmd_open(int(a[1]), int(a[2]), a[3])
    elif a[0] == "step":
        cmd_step(*a[1:4])
    elif a[0] == "shot":
        save(screen(), a[1])
    else:
        print(__doc__); sys.exit(2)
