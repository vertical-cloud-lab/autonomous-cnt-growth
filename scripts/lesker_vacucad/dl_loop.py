#!/usr/bin/env python3
"""Download each Lesker part's VacuCAD files one at a time, at a person's pace.
Drives the plain headed Chrome on :99 with xdotool only; reads the page by OCR of screenshots.
usage: dl_loop.py PARTS.tsv [--only=STP|DXF] PART [PART ...]   (PARTS.tsv: part<TAB>product page URL)"""
import hashlib, json, os, random, re, shutil, subprocess, sys, time
os.environ["DISPLAY"] = ":99"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from xshot import grab
from PIL import Image
import pytesseract

INC = "/tmp/lesker/_incoming"; ROOT = "/tmp/lesker"; SHOTS = "/tmp/lesker-shots"
URLS = {}
LOG = "/tmp/lesker/downloads.jsonl"

def screen():
    w, h, rows = grab(); stride = 3*w + 1
    return Image.frombytes("RGB", (w, h), b"".join(rows[r*stride+1:(r+1)*stride] for r in range(h)))

def ocr_words(img, box):
    crop = img.crop(box); big = crop.resize((crop.width*2, crop.height*2), Image.LANCZOS)
    d = pytesseract.image_to_data(big, output_type=pytesseract.Output.DICT)
    out = []
    for i, t in enumerate(d["text"]):
        t = t.strip()
        if t:
            out.append((t, int(box[0] + (d["left"][i] + d["width"][i]/2)/2), int(box[1] + (d["top"][i] + d["height"][i]/2)/2),
                        (d["block_num"][i], d["par_num"][i], d["line_num"][i])))
    return out

def xdo(*a): subprocess.run(["xdotool", *map(str, a)], check=True)
def nav(url): subprocess.run([os.path.join(HERE, "nav.sh"), url], check=True)

def files_now(): return {f for f in os.listdir(INC) if not f.endswith(".crdownload")}

def wait_new(before, timeout=45):
    t0 = time.time()
    while time.time() - t0 < timeout:
        time.sleep(1)
        partial = [f for f in os.listdir(INC) if f.endswith(".crdownload")]
        new = files_now() - before
        if new and not partial:
            time.sleep(1); return sorted(new)
    return sorted(files_now() - before)

def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()

def find(words, pat):
    for t, x, y, key in words:
        if re.fullmatch(pat, t.strip(".,:;()[]"), re.I): return (x, y, key)
    return None

def do_part(part):
    url = URLS[part]; rec = {"part": part, "url": url, "time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "files": [], "notes": []}
    nav(url); time.sleep(9)
    img = screen()
    words = ocr_words(img, (1120, 150, 1520, 520))
    text = " ".join(w[0] for w in words)
    img.crop((1120, 150, 1520, 520)).save(f"{SHOTS}/{part}_panel.png")
    img.resize((800, 500), Image.LANCZOS).save(f"{SHOTS}/{part}_page.png")
    if re.search(r"log\s*in\s*to\s*download", text, re.I):
        rec["notes"].append("signed out: page says 'Log in to download files'"); return rec, True
    if not re.search(r"VacuCAD", text, re.I):
        rec["notes"].append("no 'VacuCAD' panel found by OCR in the right column")
    stp = find(words, r"STP|STEP"); dxf = find(words, r"DXF")
    rec["ocr_panel"] = text[:200]
    for label, pos in (("STP", stp), ("DXF", dxf)):
        if not pos:
            rec["notes"].append(f"no {label} button found"); continue
        if ONLY and label != ONLY: continue
        before = files_now()
        xdo("key", "Escape"); time.sleep(1.5)   # close Chrome's download bubble, which eats the next click
        xdo("mousemove", pos[0] + 40, pos[1]); time.sleep(0.6 + random.random()*0.5); xdo("click", 1)
        new = wait_new(before, timeout=15)
        if not new:   # one more click, once (the bubble may still have been open)
            xdo("key", "Escape"); time.sleep(2)
            xdo("mousemove", pos[0] + 40, pos[1]); time.sleep(0.8); xdo("click", 1)
            new = wait_new(before, timeout=40)
            if new: rec["notes"].append(f"{label}: second click")
        if not new:
            screen().crop((1120, 0, 1600, 520)).save(f"{SHOTS}/{part}_{label}_fail.png")
            rec["notes"].append(f"{label}: clicked twice, no file arrived"); continue
        os.makedirs(f"{ROOT}/{part}", exist_ok=True)
        for f in new:
            dst = f"{ROOT}/{part}/{f}"; shutil.move(f"{INC}/{f}", dst)
            rec["files"].append({"label": label, "name": f, "bytes": os.path.getsize(dst), "sha256": sha(dst)})
        time.sleep(2 + random.random()*2)
    return rec, False

ONLY = None
if __name__ == "__main__":
    args = sys.argv[1:]
    URLS.update(dict(l.rstrip("\n").split("\t") for l in open(args.pop(0)) if "\t" in l))
    if args and args[0].startswith("--only="): ONLY = args.pop(0).split("=",1)[1]
    for part in args:
        rec, stop = do_part(part)
        with open(LOG, "a") as fh: fh.write(json.dumps(rec) + "\n")
        print(part, "|", ", ".join(f"{f['name']} ({f['bytes']} B)" for f in rec["files"]) or "-", "|", "; ".join(rec["notes"]), flush=True)
        if stop: print("STOP: signed out"); break
        time.sleep(4 + random.random()*3)
