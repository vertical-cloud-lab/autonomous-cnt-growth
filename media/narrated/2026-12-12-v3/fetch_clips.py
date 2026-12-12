"""Fetch the robot-cell clips (ping A) and build animations (ping B) from the lab's YouTube channel, then
re-encode them so build_video.py can cut them anywhere.

    python fetch_clips.py --raw work/raw --out work/clips [--proxy socks5://127.0.0.1:1080]

Pings A and B uploaded their MP4s unlisted and did not commit them, so the video ids in
design/robotics/cell/out/videos.json and design/build-animations/videos.json are the sources. YouTube asks
GitHub runners to sign in ("not a bot"), so on a runner pass the lab Pi's SOCKS tunnel (blocked-site-search
skill): one clip at a time, rate-capped, a pause between clips, no sign-in.

The downloaded streams seek badly: a cut started with -ss lands on stale frames ("Missing reference
picture"), which is how v3's first test build showed the wrong assembly steps. So every clip is re-encoded
once, decoding from the start, at 25 fps with a key frame every second; the copies match the originals'
lengths within 0.02 s. ping C's close-up phases are committed (media/figures-v3/growth_closeup/out) and
need no fetch.
"""
import argparse
import json
import subprocess
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]


def clip_ids():
    ids = {}
    for name, v in json.loads((REPO / "design/robotics/cell/out/videos.json").read_text()).items():
        ids[name] = v["id"]
    ids.update(json.loads((REPO / "design/build-animations/videos.json").read_text()))
    return ids


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="work/raw")
    ap.add_argument("--out", default="work/clips")
    ap.add_argument("--proxy", default="", help="e.g. socks5://127.0.0.1:1080 (the lab Pi's tunnel)")
    ap.add_argument("--pause", type=float, default=8.0, help="seconds between downloads")
    a = ap.parse_args()
    raw, out = Path(a.raw), Path(a.out)
    raw.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    for name, vid in clip_ids().items():
        src = raw / f"{name}.mp4"
        if not src.exists():
            cmd = ["yt-dlp", "-q", "--no-warnings", "--limit-rate", "3M",
                   "-f", "270/137/bestvideo[height<=1080][vcodec^=avc1]", "-o", str(src),
                   f"https://youtu.be/{vid}"]
            if a.proxy:
                cmd[1:1] = ["--proxy", a.proxy]
            subprocess.run(cmd, check=True, timeout=600)
            time.sleep(a.pause)
        dst = out / f"{name}.mp4"
        if not dst.exists():
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", "fps=25", "-c:v", "libx264",
                            "-preset", "veryfast", "-crf", "16", "-g", "25", "-pix_fmt", "yuv420p", "-an",
                            str(dst)], check=True)
        print(f"{name:18s} {vid}  ok")


if __name__ == "__main__":
    main()
