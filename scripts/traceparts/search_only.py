#!/usr/bin/env python3
"""Search-only pass: does TraceParts carry each part, at its exact part number? No downloads, no part pages.

    search_only.py PARTS.tsv     (vendor<TAB>part<TAB>search term)

For each row: type the search URL into the address bar, wait for the results, OCR the result titles and
keep those that contain the part number as a whole token. 7 to 11 s between searches (a person's pace).
Writes /tmp/traceparts/search.jsonl and a screenshot per part in /tmp/tp-shots (never committed).
Stops at once if any page shows a captcha or human check.
"""
import json, os, random, sys, time, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tp  # noqa: E402

OUT = "/tmp/traceparts/search.jsonl"


def main(tsv):
    rows = [l.rstrip("\n").split("\t") for l in open(tsv) if l.strip() and not l.startswith("#")]
    for vendor, part, term in rows:
        tp.nav("https://www.traceparts.com/en/search?Keywords=" + urllib.parse.quote(term, safe=""))
        time.sleep(12)
        img = tp.screen(); tp.save(img, f"S-{part}"); tp.captcha_check(img, f"S-{part}")
        lines = tp.ocr_lines(img, (380, 230, 1270, 1000))
        text = [t for t, _ in lines]
        count = next((t for t in text if "result" in t.lower()), "")
        noresult = any("found no results" in t.lower() for t in tp.ocr_lines(img, (0, 240, 1270, 400)) for t in [t[0]])
        want = tp.norm(part)
        exact = [t for t, ws in lines if want in [tp.norm(w[0]) for w in ws] or t.strip().upper().endswith(part.upper())]
        near = [t for t, ws in lines if want[:6] in tp.norm(t) and t not in exact]
        rec = {"t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "vendor": vendor, "part": part, "term": term,
               "results": "none" if noresult else count, "exact_lines": exact[:4], "near_lines": near[:4]}
        with open(OUT, "a") as fh:
            fh.write(json.dumps(rec) + "\n")
        print(json.dumps(rec), flush=True)
        time.sleep(random.uniform(7, 11))


if __name__ == "__main__":
    main(sys.argv[1])
