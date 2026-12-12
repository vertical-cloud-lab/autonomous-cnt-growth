"""Re-film chosen steps of the integrated assembly at 1920 x 1080 for the narrated video.

Uses issue 41's visibility-planned cameras, see-through parts and section cuts unchanged
(`design/integrated/animate_assembly.py` and `visibility.py` on PR 46's branch). Two changes,
made on a copy at run time so PR 46's script is untouched:

1. frames are 1920 x 1080 instead of 1280 x 720;
2. no text is drawn on the frame (step titles, BOM callouts, cost boxes, the transparency key):
   the narrated video puts its own title and tag around the frame, and the voice explains the
   see-through parts and the cuts. Title cards come out blank and are cut in the edit.

Run from a checkout of PR 46's branch (a worktree), with the CadQuery venv of the
cad-and-visualization skill, under xvfb, renders only from reconstructions (CNT_VENDOR_CAD=off):

    CNT_VENDOR_CAD=off xvfb-run -a -s "-screen 0 1920x1080x24" python assembly_1080.py \
        --tree /path/to/pr46-worktree --out work/asm1080 -- --steps 8,15 --parts ABC
"""
import argparse
import os
import runpy
import sys
from pathlib import Path

PATCHES = [
    ("size = (640, 360) if preview else (1280, 720)",
     "size = (640, 360) if preview else (1920, 1080)"),
    ("img, rects = self.overlay(img, title, section, panel, total, tags, labels, caption, card, show_legend)",
     "rects = []  # narrated cut: no text on the frame"),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", required=True, help="checkout of PR 46's branch")
    ap.add_argument("--out", required=True)
    ap.add_argument("rest", nargs=argparse.REMAINDER, help="arguments for animate_assembly.py after --")
    a = ap.parse_args()
    src = Path(a.tree) / "design/integrated/animate_assembly.py"
    text = src.read_text()
    for old, new in PATCHES:
        if text.count(old) != 1:
            raise SystemExit(f"patch target not found exactly once: {old!r}")
        text = text.replace(old, new)
    dst = src.with_name("animate_assembly_narrated.py")
    dst.write_text(text)
    os.environ.setdefault("CNT_VENDOR_CAD", "off")
    rest = [x for x in a.rest if x != "--"]
    sys.argv = [str(dst), "--out", a.out, *rest]
    sys.path.insert(0, str(dst.parent))
    try:
        runpy.run_path(str(dst), run_name="__main__")
    finally:
        dst.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
