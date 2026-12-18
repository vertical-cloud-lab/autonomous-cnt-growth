"""A twelfth question card for the v5 cut, for Rob, in v4's card style (issue 84, child 1).

    python design/growth/options/card_q12.py

Uses v4's own Card class and rules (media/narrated/2026-12-13-v4/cards.py: 1920 x 1080, a title of at most 19 words
on at most two lines, every other text at least 48 px, nothing within 40 px of the edge; `check()` refuses a card
that breaks one), unchanged, so the card matches q1 to q11. The questions are the five in
outreach/rob-cold-wall-reply.md, from the cold- versus hot-wall study's questions for Rob. Output: img/q12_cold_wall.png.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
V4 = HERE.parents[2] / "media" / "narrated" / "2026-12-13-v4"
sys.path.insert(0, str(V4))
import cards as K  # noqa: E402

N = 12
QUESTION = "In your group's cold-wall reactors, what heated the sample, and what went wrong?"
WHO = "For Rob"
LINES = ["From below only, or from both sides? Was the gas preheated?",
         "How was the sample's temperature measured, and how far off was it?"]


def main() -> int:
    c = K.Card(f"{N}. {QUESTION}", "OPEN QUESTION: answer with a comment at this time")
    c.text((K.M, c.top + 10), WHO, K.TEXT_PX, K.EMPH, bold=True)
    y = c.top + 120
    for line in LINES:
        c.text((K.M, y), line, K.TEXT_PX, K.DARK)
        y += 72
    c.text((K.W - K.M, c.bottom - 10), f"{N}", 200, K.LIGHT, bold=True, anchor="rd")
    out = HERE / "img" / "q12_cold_wall.png"
    c.save(out)
    print(out.relative_to(HERE))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
