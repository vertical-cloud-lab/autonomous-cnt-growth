#!/usr/bin/env python3
"""Check every quote of the FY 2028 R&D priorities memo (M-26-16) against the memo's text, page by page,
and warn on wording that claims more than the project delivers.

A quote is checked when a page citation of the memo sits right next to it:

    "...closed-loop AI scientific workflows..." (M-26-16, p. 6)
    M-26-16, p. 6: "...closed-loop AI scientific workflows..."
    "...quoted text..." (M-26-16, pp. 6-7)

In a file that declares `<!-- memo-quotes: M-26-16 -->` (or `# memo-quotes: M-26-16` in YAML), a bare
`"..." (p. 6)` counts too. Ellipses (... or the single character) and [bracketed edits] split a quote into
fragments that must appear in order. Matching ignores case, curly versus straight quotes, line breaks and
hyphens broken across lines. Quotes shorter than three words are skipped.

Errors (exit 1): a quote that is not in the memo, or is on a different page than cited.
Warnings: a quote that runs onto the next page but cites one page; overreach phrases in proposal text
(see OVERREACH below and "What this project does not deliver" in proposal/national-priorities.md).

    python .claude/skills/proposal-consistency-check/scripts/check_memo_quotes.py [paths...] [--strict]

With no paths it scans proposal/, requirements/, design/, science/, outreach/ and reference/policy/README.md.
Standard library only; the memo text is reference/policy/2026-07-21-m-26-16-fy2028-rd-priorities.txt.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

MEMO_TXT = "reference/policy/2026-07-21-m-26-16-fy2028-rd-priorities.txt"
DEFAULT_GLOBS = ["proposal/**/*.md", "proposal/**/*.tex", "requirements/**/*.yaml", "requirements/**/*.md",
                 "requirements/**/*.csv", "design/**/*.md", "science/**/*.md", "outreach/**/*.md",
                 "reference/policy/README.md", "docs/**/*.md", "worklog.md"]
SKIP_PARTS = {"reviews"}  # proposal/reviews/ quotes old text on purpose

# Phrases that claim more than this project delivers. Each is a warning in proposal text (not in
# proposal/national-priorities.md, which discusses them). Numbers point to the list in that file.
OVERREACH = [
    (r"\bfoundation models?\b", "no. 1: the project does not build a scientific foundation model (memo p. 5)"),
    (r"\buser facilit(y|ies)\b", "no. 2: an MRI instrument is shared-use, not a Federal user facility; say how it serves users instead"),
    (r"\bindustrial[- ]scale\b", "no. 3: one instrument does not capture data 'at an industrial scale' (memo p. 6)"),
    (r"\bGenesis Mission (partner|platform|award|project)\b", "no. 4: no Genesis Mission role or award exists; say 'aligned with' at most"),
    (r"\b(domestic|American) supply chains?\b", "no. 5: a sourcing preference for U.S. vendors is not building a supply chain"),
    (r"\b(fully|completely) autonomous\b", "no. 6: people approve recipes, load gas and sign off safety; say which steps are autonomous"),
    (r"\bcommerciali[sz](e|ation) (path|plan|pathway)\b", "no. 8: NSF 27-500 says not to outline a path to commercialization"),
    (r"\bcost[- ]shar(e|ing)\b", "no. 9: NSF 27-500 prohibits voluntary committed cost sharing"),
    (r"\b(manufacturing innovation institute|pilot line)\b", "no. 7: the project is foundational research, not a translational manufacturing program"),
    (r"\blarge[- ]scale experiments?\b", "no. 10: the memo's 'large-scale experiments' (p. 6) are not a laboratory instrument"),
    (r"\bmid[- ]scale\b", "no. 11: NSF's Mid-scale RI-1 implementation projects start at $4 million, the MRI ceiling"),
]

QUOTE_CHARS = '"“”'
CITE = r"M-26-16,?\s+pp?\.\s*(\d+)(?:\s*[-–]\s*(\d+))?"
BARE = r"pp?\.\s*(\d+)(?:\s*[-–]\s*(\d+))?"
QUOTE = r"[\"“]([^\"“”]{8,}?)[\"”]"


def norm(s: str) -> str:
    s = s.replace("­", "-").replace("ﬁ", "fi").replace("ﬂ", "fl")
    s = s.translate(str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"'}))
    s = re.sub(r"-[ \t]*\n\s*", "-", s)          # hyphen broken across a line
    s = re.sub(r"(\w)- (\w)", r"\1-\2", s)       # "cutting- edge" left by the extractor
    return re.sub(r"\s+", " ", s).strip().lower()


def load_pages(path: Path) -> dict[int, str]:
    pages: dict[int, str] = {}
    cur = None
    buf: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.fullmatch(r"=== PAGE (\d+) ===", line.strip())
        if m:
            if cur is not None:
                pages[cur] = "\n".join(buf)
            cur, buf = int(m.group(1)), []
            continue
        if cur is not None:
            if not buf and line.strip() == str(cur):  # printed page number
                continue
            buf.append(line)
    if cur is not None:
        pages[cur] = "\n".join(buf)
    return {k: norm(v) for k, v in pages.items()}


def fragments(quote: str) -> list[str]:
    parts = re.split(r"\.\.\.|…|\[[^\]]*\]", quote)
    return [norm(p).strip(" ,;:") for p in parts if len(norm(p).strip(" ,;:.")) >= 3]


def find_span(text: str, frags: list[str]) -> tuple[int, int] | None:
    """Start and end of the first in-order match of all fragments, or None."""
    start = text.find(frags[0])
    while start >= 0:
        pos, ok = start + len(frags[0]), True
        for f in frags[1:]:
            i = text.find(f, pos)
            if i < 0:
                ok = False
                break
            pos = i + len(f)
        if ok:
            return start, pos
        start = text.find(frags[0], start + 1)
    return None


def find_in(text: str, frags: list[str]) -> bool:
    return find_span(text, frags) is not None


def locate(pages: dict[int, str], frags: list[str]) -> list[int]:
    return [p for p, t in pages.items() if find_in(t, frags)]


def check_file(path: Path, root: Path, pages: dict[int, str], rep: list, stats: dict) -> None:
    text = path.read_text(encoding="utf-8", errors="replace")
    # Markdown blockquote markers become spaces (same length, so line numbers and offsets hold).
    text = re.sub(r"(?m)^([ \t]*)>", lambda m: m.group(1) + " ", text)
    declared = "memo-quotes: M-26-16" in text
    rel = path.relative_to(root) if path.is_relative_to(root) else path
    pats = [re.compile(QUOTE + r"[\s,.;:)\]]{0,4}\(\s*" + CITE + r"\s*\)"),
            re.compile(CITE + r"\s*[:,]?\s*" + QUOTE)]
    if declared:
        pats.append(re.compile(QUOTE + r"[\s,.;:)\]]{0,4}\(\s*" + BARE + r"\s*\)"))
    seen = set()
    for pi, pat in enumerate(pats):
        for m in pat.finditer(text):
            if pi == 1:
                p1, p2, quote = m.group(1), m.group(2), m.group(3)
            else:
                quote, p1, p2 = m.group(1), m.group(2), m.group(3)
            key = (m.start(), quote)
            if key in seen or len(quote.split()) < 3:
                continue
            seen.add(key)
            line = text.count("\n", 0, m.start()) + 1
            lo, hi = int(p1), int(p2 or p1)
            frags = fragments(quote)
            if not frags:
                continue
            stats["quotes"] += 1
            span = "\n".join(pages.get(p, "") for p in range(lo, hi + 1))
            short = quote if len(quote) < 70 else quote[:67] + "..."
            if find_in(norm(span), frags):
                continue
            first = pages.get(hi, "")
            hit = find_span(norm(first + " " + pages.get(hi + 1, "")), frags)
            if hit and hit[0] < len(first) < hit[1]:  # starts on the cited page, ends on the next
                rep.append(("WARN", f"{rel}:{line}: runs onto p. {hi + 1}; cite pp. {lo}-{hi + 1}: \"{short}\""))
                continue
            where = locate(pages, frags)
            if where:
                rep.append(("ERROR", f"{rel}:{line}: cited p. {p1}{'-' + p2 if p2 else ''}, found on p. "
                                     f"{', '.join(map(str, where))}: \"{short}\""))
            else:
                rep.append(("ERROR", f"{rel}:{line}: not in the memo as quoted: \"{short}\""))


def check_overreach(path: Path, root: Path, rep: list) -> None:
    rel = path.relative_to(root) if path.is_relative_to(root) else path
    if rel.parts[:1] != ("proposal",) or path.name == "national-priorities.md":
        return
    for n, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        if "overreach: ok" in line:
            continue
        for pat, why in OVERREACH:
            m = re.search(pat, line, flags=re.I)
            if m:
                rep.append(("WARN", f"{rel}:{n}: \"{m.group(0)}\": {why}"))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*", type=Path)
    ap.add_argument("--root", type=Path, default=Path("."))
    ap.add_argument("--memo", type=Path, default=None, help=f"default: <root>/{MEMO_TXT}")
    ap.add_argument("--strict", action="store_true", help="warnings fail too")
    a = ap.parse_args()
    root = a.root.resolve()
    memo = a.memo or root / MEMO_TXT
    if not memo.exists():
        print(f"ERROR memo text not found: {memo}")
        return 2
    pages = load_pages(memo)
    if a.paths:
        files = []
        for p in a.paths:
            p = p if p.is_absolute() else (root / p)
            files += sorted(x for x in p.rglob("*") if x.is_file()) if p.is_dir() else [p]
    else:
        files = sorted({p for g in DEFAULT_GLOBS for p in root.glob(g) if p.is_file()})
    files = [f for f in files if not (SKIP_PARTS & set(f.parts)) and f.suffix in {".md", ".tex", ".yaml", ".yml", ".csv", ".txt"}]
    rep: list[tuple[str, str]] = []
    stats = {"quotes": 0}
    for f in files:
        check_file(f, root, pages, rep, stats)
        check_overreach(f, root, rep)
    for level, msg in rep:
        print(f"{level} {msg}")
    errors = sum(1 for lv, _ in rep if lv == "ERROR")
    warns = sum(1 for lv, _ in rep if lv == "WARN")
    print(f"memo quotes: {stats['quotes']} checked in {len(files)} files; {errors} errors, {warns} warnings")
    return 1 if errors or (a.strict and warns) else 0


if __name__ == "__main__":
    sys.exit(main())
