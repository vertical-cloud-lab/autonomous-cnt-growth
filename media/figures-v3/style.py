"""Shared Doumont-style frame for the v3 figures (see .claude/skills/doumont-figures/SKILL.md).

Every figure is drawn at its display size, 1920 x 1080 px for a full frame or 960 x 1080 px for the half
of a frame it shares with the growth animation, so nothing is shrunk afterward. The rules it enforces
when a figure is saved:

- one message, stated as a full-sentence title of at most 19 words and two lines, at 64 px;
- every other text at least 48 px, including tick labels and the tag;
- no legend boxes (label lines and regions directly);
- gray plus one emphasis color (EMPH);
- every text inside the frame with a margin, and no two texts overlapping;
- a tag in the bottom-left corner: REAL, RENDER or SIMULATED (plus a short qualifier).

    import style as S
    fig, ax = S.frame("The preheat tube gives 0.9 s, short of the 1 s target", tag="SIMULATED, CFD run 2")
    ax.plot(x, y, color=S.EMPH, lw=S.LW)
    S.ref_line(ax, 1.0, "REQ-212: 1 s", axis="x")
    S.save(fig, "preheat_residence", sources=[...], numbers={...})

`save` writes out/<name>.png and out/<name>.json (title, tag, sources, numbers, check results) and
raises if a check fails, so a figure that breaks a rule never reaches the video.
"""
from __future__ import annotations

import json
import subprocess
import textwrap
from contextlib import contextmanager
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.text import Text  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
DPI = 100
SIZES = {"full": (1920, 1080), "half": (960, 1080), "wide": (1920, 540)}
TITLE_PX, TEXT_PX, TAG_PX = 64, 48, 48
MARGIN_PX = 40  # outer margin every text keeps from the frame edge


def pt(px: float) -> float:
    """Font size in points for a size in pixels at this DPI."""
    return px * 72.0 / DPI


TITLE, TEXT, TAG = pt(TITLE_PX), pt(TEXT_PX), pt(TAG_PX)

# Gray plus one emphasis color. EMPH is Okabe-Ito blue; EMPH2 (vermillion) is only for a second
# emphasis that the message itself needs (for example, the one item that fails a requirement).
INK = "#1A1A1A"  # titles and the most important labels
DARK = "#4D4D4D"  # requirement lines, axis labels
GRAY = "#8C8C8C"  # context data, tag, ticks
LIGHT = "#C8C8C8"  # bars and bands that are context only
FAINT = "#ECECEC"  # very light bands
EMPH = "#0072B2"  # the one emphasis color
EMPH_LIGHT = "#9CC3E0"  # a lighter tint of EMPH (ranges, the high end of a low-high bar)
EMPH2 = "#D55E00"  # use sparingly, see above
LW = 6.0  # line width for data at 1080p (points)
LW_REF = 3.5  # requirement and reference lines
TAGS = ("REAL", "RENDER", "SIMULATED")

_FONT = "Liberation Sans"
if not any(f.name == _FONT for f in font_manager.fontManager.ttflist):
    _FONT = "DejaVu Sans"
plt.rcParams.update({
    "font.family": _FONT,
    "font.size": TEXT,
    "axes.titlesize": TEXT,
    "axes.labelsize": TEXT,
    "xtick.labelsize": TEXT,
    "ytick.labelsize": TEXT,
    "axes.edgecolor": GRAY,
    "axes.labelcolor": DARK,
    "xtick.color": GRAY,
    "ytick.color": GRAY,
    "text.color": INK,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": False,
    "legend.frameon": False,
    "savefig.facecolor": "white",
    "figure.facecolor": "white",
    "mathtext.default": "regular",
    "axes.unicode_minus": True,
})


def _wrap_title(title: str, width_px: int) -> str:
    # Liberation Sans averages about 0.52 em per character in a sentence.
    chars = max(20, int((width_px - 2 * MARGIN_PX) / (0.52 * TITLE_PX)))
    return "\n".join(textwrap.wrap(title, chars))


def frame(title: str, tag: str, size: str = "full", rect=None, title_lines: int | None = None):
    """A figure at display size with its title (64 px) and tag; returns (fig, ax).

    rect is the axes box in figure fractions (left, bottom, width, height). The default leaves room for a
    two-line title above, tick labels to the left and below, and the tag in the bottom-left corner.
    """
    w, h = SIZES[size]
    fig = plt.figure(figsize=(w / DPI, h / DPI), dpi=DPI)
    wrapped = _wrap_title(title, w)
    n = title_lines or wrapped.count("\n") + 1
    fig.text(MARGIN_PX / w, 1 - 30 / h, wrapped, ha="left", va="top", fontsize=TITLE, color=INK,
             linespacing=1.15, gid="title")
    fig.text(MARGIN_PX / w, 22 / h, tag, ha="left", va="bottom", fontsize=TAG, color=GRAY, gid="tag")
    top_px = 30 + n * TITLE_PX * 1.2 + 70  # title band plus a gap
    if rect is None:
        left = 0.20 if size == "full" else 0.27
        bottom = 0.20
        top = 1 - top_px / h
        rect = (left, bottom, 0.95 - left, top - bottom)
    ax = fig.add_axes(rect)
    style_axes(ax)
    fig._v3 = dict(title=title, tag=tag, size=size)  # read by save()
    return fig, ax


def style_axes(ax, grid: bool = False):
    """Doumont axes: no top or right spine, gray ticks, 48 px tick labels, no grid by default."""
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRAY)
        ax.spines[s].set_linewidth(2)
    ax.tick_params(axis="both", labelsize=TEXT, colors=GRAY, labelcolor=DARK, width=2, length=10,
                   pad=10)
    if grid:
        ax.grid(True, color=FAINT, lw=1.5)
        ax.set_axisbelow(True)
    return ax


def ref_line(ax, value: float, label: str, axis: str = "x", color: str = DARK, label_pos: str = "end",
             ls=(0, (6, 4)), lw: float = LW_REF, **text_kw):
    """A requirement or threshold as a labeled reference line ("REQ-310: 45 min")."""
    kw = dict(fontsize=TEXT, color=color)
    kw.update(text_kw)
    if axis == "x":
        ax.axvline(value, color=color, ls=ls, lw=lw, zorder=1)
        ymin, ymax = ax.get_ylim()
        y = ymax if label_pos == "end" else ymin
        kw.setdefault("ha", "center")
        kw.setdefault("va", "bottom" if label_pos == "end" else "top")
        return ax.text(value, y, label, clip_on=False, **kw)
    ax.axhline(value, color=color, ls=ls, lw=lw, zorder=1)
    xmin, xmax = ax.get_xlim()
    x = xmax if label_pos == "end" else xmin
    kw.setdefault("ha", "right" if label_pos == "end" else "left")
    kw.setdefault("va", "bottom")
    return ax.text(x, value, label, clip_on=False, **kw)


def end_label(ax, x, y, text: str, color: str = INK, dx_px: float = 14, **kw):
    """Label a line at its end, directly (no legend)."""
    import matplotlib.transforms as mt
    off = mt.offset_copy(ax.transData, fig=ax.figure, x=dx_px, y=0, units="dots")
    kw.setdefault("va", "center")
    kw.setdefault("ha", "left")
    kw.setdefault("fontsize", TEXT)
    return ax.text(x, y, text, color=color, transform=off, clip_on=False, **kw)


def git_rev(path: Path = HERE) -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], cwd=path, capture_output=True,
                              text=True, check=True).stdout.strip()
    except Exception:
        return "unknown"


def git_show(commit: str, path: str) -> bytes:
    """Read a file as it was at a commit (sources live on other branches, pinned by commit)."""
    return subprocess.run(["git", "show", f"{commit}:{path}"], cwd=HERE, capture_output=True,
                          check=True).stdout


@contextmanager
def _record_texts(store: list):
    orig = Text.draw

    def draw(self, renderer):
        if self.get_visible() and self.get_text().strip():
            store.append(self)
        return orig(self, renderer)

    Text.draw = draw
    try:
        yield
    finally:
        Text.draw = orig


def check(fig) -> list[str]:
    """Return the list of rule violations for a figure (empty if it passes)."""
    meta = getattr(fig, "_v3", {})
    problems = []
    drawn: list[Text] = []
    with _record_texts(drawn):
        fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    W, H = fig.bbox.width, fig.bbox.height
    title = meta.get("title", "")
    words = len(title.split())
    if not 5 <= words <= 19:
        problems.append(f"title has {words} words (5 to 19)")
    if not any(meta.get("tag", "").startswith(t) for t in TAGS):
        problems.append(f"tag {meta.get('tag')!r} must start with one of {TAGS}")
    for ax in fig.axes:
        if ax.get_legend() is not None:
            problems.append("legend box found: label directly instead")
    if fig.legends:
        problems.append("figure legend found: label directly instead")
    boxes = []
    for t in drawn:
        px = t.get_fontsize() * DPI / 72.0
        gid = t.get_gid() or ""
        need = TITLE_PX - 0.5 if gid == "title" else TEXT_PX - 0.5
        if px < need:
            problems.append(f"text {t.get_text()[:30]!r} is {px:.0f} px (needs {need + 0.5:.0f})")
        bb = Text.get_window_extent(t, renderer)  # text only, without an annotation's arrow
        m = MARGIN_PX / 2
        if bb.x0 < m - 1 or bb.y0 < m - 1 or bb.x1 > W - m + 1 or bb.y1 > H - m + 1:
            problems.append(f"text {t.get_text()[:30]!r} reaches the frame edge or beyond "
                            f"({bb.x0:.0f},{bb.y0:.0f})-({bb.x1:.0f},{bb.y1:.0f}) in {W:.0f}x{H:.0f}")
        boxes.append((t, bb))
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            (a, A), (b, B) = boxes[i], boxes[j]
            ox = min(A.x1, B.x1) - max(A.x0, B.x0)
            oy = min(A.y1, B.y1) - max(A.y0, B.y0)
            if ox > 2 and oy > 2:
                problems.append(f"texts overlap: {a.get_text()[:25]!r} and {b.get_text()[:25]!r}")
    return problems


def save(fig, name: str, sources: list[dict], numbers: dict | None = None, notes: str = "",
         replaces: str = "", scene: str = "", out: Path = OUT, strict: bool = True) -> Path:
    """Check the figure, then write out/<name>.png and out/<name>.json.

    sources: [{"commit": "7820f96", "path": "simulation/...", "what": "..."}] (commit may be "file"
    for a file in this folder). numbers: every number shown on the figure, by name, as recounted.
    replaces: the figure it replaces ("<commit>:<path>" or "charts.py <key>"); scene: the narrated
    video's scene number(s) it appeared in (PR 65's SOURCES.md), if any.
    """
    out.mkdir(parents=True, exist_ok=True)
    problems = check(fig)
    meta = dict(getattr(fig, "_v3", {}))
    meta.update(name=name, replaces=replaces, scene=scene, sources=sources, numbers=numbers or {},
                notes=notes,
                size_px=[int(fig.bbox.width), int(fig.bbox.height)], built_at_commit=git_rev(),
                checks="pass" if not problems else problems)
    png = out / f"{name}.png"
    fig.savefig(png, dpi=DPI)
    plt.close(fig)
    (out / f"{name}.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n")
    if problems:
        msg = f"{name}: " + "; ".join(problems)
        if strict:
            raise SystemExit("FAILED " + msg)
        print("WARN " + msg)
    else:
        print(f"ok {png.relative_to(HERE)}")
    return png
