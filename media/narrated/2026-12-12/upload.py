"""Upload the narrated status video to the lab's YouTube channel, unlisted, with chapters.

    YOUTUBE_UPLOAD_TOKEN_PICKLE_B64=... python upload.py work/video.mp4 \
        --chapters work/chapters.txt [--title-suffix " (first cut)"] [--note "..."]

The upload token can't edit, unlist or delete, so the title, description and privacy set here
stick. Unlisted, per issue 63; subscribers are not notified. Prints the video id.
"""
import argparse
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "youtube"))

TITLE = "Autonomous CNT growth instrument: narrated status, 2026-12-12"
INTRO = (
    "Where the autonomous carbon nanotube (CNT) forest growth instrument stands on December 12, "
    "2026, narrated for Rob Davis and Brian Jensen (BYU). Every image is a render, a simulation "
    "or published data: nothing is built, ordered or approved, and most numbers are "
    "agent-proposed. Prices are rounded."
)
OUTRO = (
    "Records: https://github.com/vertical-cloud-lab/autonomous-cnt-growth (start with "
    "docs/overview.md; the open questions are in its section 8). The script, the charts and the "
    "build scripts are in media/narrated/2026-12-12/. Narration: Kokoro TTS, voice af_heart."
)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--chapters", required=True)
    ap.add_argument("--title-suffix", default="")
    ap.add_argument("--note", default="")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    chapters = Path(a.chapters).read_text().strip()
    parts = [INTRO] + ([a.note] if a.note else []) + ["Chapters\n" + chapters, OUTRO]
    description = "\n\n".join(parts)
    title = TITLE + a.title_suffix
    print(title)
    print(description)
    if a.dry_run:
        return
    from yt_service import upload_video

    vid = upload_video(a.video, title, description=description, privacy="unlisted",
                       tags=["carbon nanotubes", "CVD", "autonomous lab", "BYU", "NSF MRI"])
    print(f"VIDEO_ID {vid}")


if __name__ == "__main__":
    main()
