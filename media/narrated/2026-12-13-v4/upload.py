"""Upload narrated status v4 to the lab's YouTube channel, unlisted, with chapters and the numbered questions.

    YOUTUBE_UPLOAD_TOKEN_PICKLE_B64=... python upload.py work/video.mp4 --chapters work/chapters.txt \
        --timeline work/timeline.json [--title-suffix " (final)"] [--note "..."] [--dry-run]

The upload token can't edit, unlist or delete, so the title, description and privacy set here stick.
Unlisted, as the request asks; subscribers are not notified. Prints the video id. YouTube refuses a
description over 5,000 characters or with angle brackets, so both are checked before uploading.
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "youtube"))

from cards import QUESTIONS, example_time  # noqa: E402

TITLE = "Autonomous CNT growth instrument: narrated status v4, 2026-12-13"
INTRO = (
    "Where the autonomous carbon nanotube (CNT) forest instrument stands on December 13, 2026, narrated for "
    "Rob Davis and Brian Jensen (BYU). Version 4 replaces v3 (https://www.youtube.com/watch?v=9ttOTTqbNMw) and "
    "answers its timestamped comments: it opens with the parts kit and the chamber build, puts the robot in a "
    "realistic lab with two benches and a fume hood, fixes the charger docking, adds close-ups, the coupons and "
    "their catalyst, forests a year with what limits them, costs by category, the NSF units, and a simulated comparison with a hand-run tube furnace. Every image is "
    "a render, a simulation or published data, tagged as such: nothing is built, ordered or approved, and many "
    "numbers are agent-proposed until Rob and Brian review them."
)
FEEDBACK = ("To answer a question or comment on one moment, start your comment with its time, for example "
            "{ts}; YouTube turns it into a link to that moment.")
OUTRO = ("Records: https://github.com/vertical-cloud-lab/autonomous-cnt-growth (start with docs/overview.md). "
         "Script, cards and build scripts: media/narrated/2026-12-13-v4/. Narration: Kokoro TTS, voice af_heart.")
SOURCES = [  # (label, clips.json keys)
    ("Parts kit, unboxed", ["kit_full"]), ("Threads and markings", ["kit_marks"]),
    ("Reaction chamber build", ["reaction-chamber"]),
    ("Other builds", ["heater-stage", "gas-panel", "imaging-mounts", "atline-indenter", "insitu-probe",
                      "robot-fixtures", "enclosures"]),
    ("Shop programs and harness", ["cam_FP-01", "cam_FP-26", "harness"]),
    ("Lab and robot trips", ["lab_overview", "lab_S1_cad", "lab_S2_cad", "lab_S3_cad", "lab_S4_cad"]),
    ("Charging spot", ["dock_cad", "dock_mujoco"]), ("Coupled heat-up", ["cht_heatup"]),
]


def mmss(t):
    t = int(t)
    return f"{t // 60}:{t % 60:02d}"


def questions(timeline):
    rows = json.loads(Path(timeline).read_text())
    start = {r["key"]: r["start"] for r in rows}
    lines = ["Open questions (answer with the time of the question):"]
    for i, (key, q, who, _) in enumerate(QUESTIONS, 1):
        lines.append(f"{mmss(start[key] + 0.5)} {i}. {q} ({who.replace('For ', 'for ')})")
    return "\n".join(lines)


def sources():
    clips = json.loads((HERE / "clips.json").read_text())
    lines = ["Full clips this video cuts from (every step):"]
    for label, keys in SOURCES:
        ids = " ".join(f"https://youtu.be/{clips[k]['id']}" for k in keys if k in clips)
        lines.append(f"{label}: {ids}")
    lines.append("Close-up of one growth run: https://youtu.be/Tlc5su6YeC0")
    lines.append("Evaporator concept: https://youtu.be/W8GmTF9kDoo")
    lines.append("Digital twin, autonomous against hand-run (issue 72, preliminary): https://youtu.be/GZnuMW4sE18")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--chapters", required=True)
    ap.add_argument("--timeline", required=True)
    ap.add_argument("--title-suffix", default="")
    ap.add_argument("--note", default="")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    chapters = Path(a.chapters).read_text().strip()
    parts = [INTRO] + ([a.note] if a.note else []) + [
        "Chapters\n" + chapters, questions(a.timeline), FEEDBACK.format(ts=example_time(a.timeline)), sources(),
        OUTRO]
    description = "\n\n".join(parts)
    if len(description) > 4800 or "<" in description or ">" in description:
        raise SystemExit(f"description refused by YouTube's rules: {len(description)} characters")
    title = TITLE + a.title_suffix
    print(title)
    print(description)
    print(f"[{len(description)} characters]")
    if a.dry_run:
        return
    from yt_service import upload_video

    vid = upload_video(a.video, title, description=description, privacy="unlisted",
                       tags=["carbon nanotubes", "CVD", "autonomous lab", "BYU", "NSF MRI", "UR12e", "MiR250",
                             "MuJoCo"])
    print(f"VIDEO_ID {vid}")


if __name__ == "__main__":
    main()
