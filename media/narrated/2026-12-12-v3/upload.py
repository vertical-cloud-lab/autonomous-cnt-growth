"""Upload narrated status v3 to the lab's YouTube channel, unlisted, with chapters in the description.

    YOUTUBE_UPLOAD_TOKEN_PICKLE_B64=... python upload.py work/video.mp4 --chapters work/chapters.txt \
        --timeline work/timeline.json [--title-suffix " (final)"] [--note "..."] [--dry-run]

The upload token can't edit, unlist or delete, so the title, description and privacy set here stick.
Unlisted, as ping D asks; subscribers are not notified. Prints the video id.
"""
import argparse
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "youtube"))

from cards import example_time  # noqa: E402

TITLE = "Autonomous CNT growth instrument: narrated status v3, 2026-12-12"
INTRO = (
    "Where the autonomous carbon nanotube (CNT) forest growth instrument stands on December 12, 2026, "
    "narrated for Rob Davis and Brian Jensen (BYU). Version 3 replaces the earlier status video "
    "(https://www.youtube.com/watch?v=kiKcnP2ZDz8): a close-up of one growth run beside each figure, the UR12e arm on its MiR250 base "
    "checked in CAD and in MuJoCo, how the reaction chamber and the other custom parts are built, and "
    "forests per year. Every image is a render, a simulation or published data, tagged as such: nothing "
    "is built, ordered or approved, and many numbers are agent-proposed until Rob and Brian review them."
)
FEEDBACK = (
    "To comment on one moment, start your comment with its time, for example {ts}; YouTube turns it "
    "into a link to that moment."
)
OUTRO = (
    "Records: https://github.com/vertical-cloud-lab/autonomous-cnt-growth (start with docs/overview.md; "
    "the open questions are in its section 8). Script, cards and build scripts: "
    "media/narrated/2026-12-12-v3/. Narration: Kokoro TTS, voice af_heart."
)


def full_clips():
    """Links to the whole clips this video cuts from, for anyone who wants every step."""
    import json
    robot = json.loads((REPO / "design/robotics/cell/out/videos.json").read_text())
    build = json.loads((REPO / "design/build-animations/videos.json").read_text())
    names = {"reaction-chamber": "Reaction chamber", "heater-stage": "Heater stage", "gas-panel": "Gas panel",
             "imaging-mounts": "Imaging mounts", "atline-indenter": "At-line indenter",
             "insitu-probe": "In-situ probe", "robot-fixtures": "Robot fixtures", "enclosures": "Enclosures",
             "bench-frame": "Bench frame"}
    lines = ["Full build animations (every step):"]
    lines += [f"{label}: https://youtu.be/{build[k]}" for k, label in names.items() if k in build]
    lines += ["", "Robot cell, as rendered from the CAD and as simulated in MuJoCo:",
              f"The cell: https://youtu.be/{robot['overview_cad']['id']}"]
    trips = [("S1", "fresh coupon to the growth tray"), ("S2", "grown forest to the indenter"),
             ("S3", "tested forest to the archive"), ("S4", "back to the charger"), ("dock", "the charging spot")]
    for k, what in trips:
        lines.append(f"{k if k != 'dock' else 'Dock'}, {what}: CAD https://youtu.be/{robot[k + '_cad']['id']} , "
                     f"MuJoCo https://youtu.be/{robot[k + '_mujoco']['id']}")
    lines += ["", "Close-up of one growth run: https://youtu.be/Tlc5su6YeC0"]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--chapters", required=True)
    ap.add_argument("--timeline", help="timeline.json, for the same example time as the closing card")
    ap.add_argument("--title-suffix", default="")
    ap.add_argument("--note", default="")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    chapters = Path(a.chapters).read_text().strip()
    parts = [INTRO] + ([a.note] if a.note else []) + ["Chapters\n" + chapters, FEEDBACK.format(ts=example_time(a.timeline)), full_clips(), OUTRO]
    description = "\n\n".join(parts)
    title = TITLE + a.title_suffix
    print(title)
    print(description)
    if a.dry_run:
        return
    from yt_service import upload_video

    vid = upload_video(a.video, title, description=description, privacy="unlisted",
                       tags=["carbon nanotubes", "CVD", "autonomous lab", "BYU", "NSF MRI", "UR12e", "MiR250",
                             "MuJoCo"])
    print(f"VIDEO_ID {vid}")


if __name__ == "__main__":
    main()
