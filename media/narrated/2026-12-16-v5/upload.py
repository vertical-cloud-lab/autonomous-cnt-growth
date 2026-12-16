"""Upload narrated status v5 to the lab's YouTube channel, unlisted, with chapters and the numbered questions.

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

TITLE = "Autonomous CNT growth instrument: narrated status v5, 2026-12-16"
INTRO = (
    "Where the autonomous carbon nanotube (CNT) forest instrument stands on December 16, 2026, narrated for "
    "Rob Davis and Brian Jensen (BYU). Version 5 replaces v4 (https://youtu.be/Z0ajEvhfwhA) and "
    "answers its comments. Rob's concern about the cold-wall reactor (his comment at v4 2:14) is answered from "
    "{cw_evidence}: the closest published copy of our cell grew sparse forests when heated from below only, so we "
    "now propose a hot-wall tube furnace with camera slots and a robot-loaded load lock as the baseline, with the "
    "cold-wall cell, heated from both sides, as the challenger; two small tests would decide, and the decision "
    "(DEC-301) is Rob's and Sterling's. Sterling's notes on v4, and where v5 answers them: crates on pallets "
    "{kit_growth} and {kit_robot}, CAM toolpaths {rc_machine} and {cam_post}, V-groove supports {rc_stands}, the "
    "cooling circuit {rc_coil}, the gate-valve rest {rc_gate}, the preheater's role {preheater} (in option C, {c_gas}), the site "
    "checklist {site} and zooms at each robot grip and place {s1_cad}. Every image is a render, a simulation or "
    "published data, tagged as such: nothing is built, ordered or approved, and many numbers are agent-proposed "
    "until Rob and Brian review them."
)
FEEDBACK = ("To answer a question or comment on a moment, start your comment with its time, like {ts}; YouTube "
            "links it to that moment.")
OUTRO = ("Records: https://github.com/vertical-cloud-lab/autonomous-cnt-growth (start with docs/overview.md). "
         "Script, cards and build scripts: media/narrated/2026-12-16-v5/. Narration: Kokoro TTS, voice af_heart.")
SOURCES = [  # (label, clips.json keys)
    ("Parts kit", ["kit_full", "kit_inserts", "kit_robot_crate"]), ("Threads and markings", ["kit_marks"]),
    ("Chamber build with the new supports, cooling and gate-valve order", ["chamber_v5"]),
    ("Machining (FreeCAD CAM G-code on a stock model)", ["FP-07", "FP-01", "FP-26"]),
    ("Preheater", ["preheater", "preheater_hotwall"]),
    ("Robot trips with zooms", ["S1_cad_zoom", "S1_mujoco_zoom", "S2_cad_zoom", "S3_cad_zoom"]),
    ("Other builds and harness", ["heater-stage", "gas-panel", "imaging-mounts", "atline-indenter", "insitu-probe",
                                  "robot-fixtures", "enclosures", "harness"]),
]
EXTRA = [("Option C loading, option B's second heater, heat-flow results, option C imaging",
          ["DitwPIJWCU8", "8tLmiH2GeTw", "5A6dLe-ByV8", "QZWUZAPzYOc"])]


def mmss(t):
    t = int(t)
    return f"{t // 60}:{t % 60:02d}"


def intro(timeline):
    """INTRO with this cut's times: where each v4 note is answered."""
    rows = json.loads(Path(timeline).read_text())
    start = {r["key"]: r["start"] for r in rows}
    keys = ["cw_evidence", "kit_growth", "kit_robot", "rc_machine", "cam_post", "rc_stands", "rc_coil", "rc_gate",
            "preheater", "site", "s1_cad"] + [k for k in ("c_gas",) if k in start]
    return INTRO.format(**{k: mmss(start[k]) for k in keys})  # rounded down, as the chapter list and the cards


def questions(timeline):
    rows = json.loads(Path(timeline).read_text())
    start = {r["key"]: r["start"] for r in rows}
    lines = ["Open questions (answer with the time of the question):"]
    for i, (key, q, who, _) in enumerate(QUESTIONS, 1):
        lines.append(f"{mmss(start[key] + 0.5)} {i}. {q} ({who.replace('For ', 'for ')})")
    return "\n".join(lines)


def sources():
    clips = json.loads((HERE / "clips.json").read_text())
    lines = ["Full clips this video cuts from:"]
    for label, keys in SOURCES:
        ids = " ".join(f"https://youtu.be/{clips[k]['id']}" for k in keys if k in clips)
        lines.append(f"{label}: {ids}")
    for label, ids in EXTRA:
        lines.append(f"{label}: " + " ".join(f"https://youtu.be/{i}" for i in ids))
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
    parts = [intro(a.timeline)] + ([a.note] if a.note else []) + [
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
                       tags=["carbon nanotubes", "CVD", "autonomous lab", "BYU", "NSF MRI", "hot-wall furnace",
                             "UR12e", "MiR250", "MuJoCo"])
    print(f"VIDEO_ID {vid}")


if __name__ == "__main__":
    main()
