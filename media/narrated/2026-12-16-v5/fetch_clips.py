"""Fetch the clips v5 cuts from (the lab's own unlisted uploads, whose MP4s were never committed, and the
release assets of issue 84's child 3) and re-encode each once so build_video.py can cut it anywhere without
stale frames.

    gh release download v5-handoff-clips-2026-12-15 -R vertical-cloud-lab/autonomous-cnt-growth -D work/release
    python fetch_clips.py --raw work/raw --release work/release --out work/clips --proxy socks5://127.0.0.1:1080

A clips.json entry with `release` is read from --release (the asset's file name); the others come from YouTube.

YouTube asks GitHub runners to sign in, so on a runner pass the lab Pi's SOCKS tunnel (blocked-site-search
skill): one clip at a time, rate-capped, a pause between clips, no sign-in.

v3's flicker came partly from here: v3 resampled every clip to 25 fps with the `fps` filter, so a 15 fps robot
clip showed its frames 2, 2, 1, 2, 2, 1 ... times (uneven cadence), and a clip slowed or sped up in
build_video.py was resampled a second time. v4 keeps each clip at its own frame rate here and lets
build_video.py resample once, to 30 fps, which 15 and 30 fps sources divide evenly. The source rate of each
clip is written to work/clips/rates.json.
"""
import argparse
import json
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def probe_rate(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=r_frame_rate,avg_frame_rate,nb_frames,duration", "-of", "json", str(path)],
                         capture_output=True, text=True, check=True).stdout
    s = json.loads(out)["streams"][0]
    num, den = s["avg_frame_rate"].split("/")
    return round(float(num) / float(den), 3), float(s.get("duration", 0) or 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="work/raw")
    ap.add_argument("--out", default="work/clips")
    ap.add_argument("--release", default="work/release", help="the downloaded release assets")
    ap.add_argument("--proxy", default="", help="e.g. socks5://127.0.0.1:1080 (the lab Pi's tunnel)")
    ap.add_argument("--pause", type=float, default=6.0, help="seconds between downloads")
    ap.add_argument("--only", nargs="*", default=None)
    a = ap.parse_args()
    raw, out = Path(a.raw), Path(a.out)
    raw.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    clips = {k: v for k, v in json.loads((HERE / "clips.json").read_text()).items() if not k.startswith("_")}
    rates_path = out / "rates.json"
    rates = json.loads(rates_path.read_text()) if rates_path.exists() else {}
    for name, v in clips.items():
        if a.only and name not in a.only:
            continue
        src = raw / f"{name}.mp4"
        if "release" in v:
            src = Path(a.release) / v["release"].split("/", 1)[1]
            if not src.exists():
                print(f"{name:18s} {v['release']}  MISSING (download the release first)")
                continue
        if not src.exists():
            cmd = ["yt-dlp", "-q", "--no-warnings", "--limit-rate", "4M",
                   "-f", "137/270/bestvideo[height<=1080][vcodec^=avc1]/bestvideo[height<=1080]",
                   "-o", str(src), "--", v["id"]]
            if a.proxy:
                cmd[1:1] = ["--proxy", a.proxy]
            r = subprocess.run(cmd, timeout=900)
            if r.returncode != 0:
                print(f"{name:18s} {v['id']}  FAILED")
                continue
            time.sleep(a.pause)
        dst = out / f"{name}.mp4"
        fps, dur = probe_rate(src)
        if not dst.exists():
            # decode from the start, keep the source's own frame rate, a key frame every 0.5 s
            g = max(1, int(round(fps / 2)))
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-c:v", "libx264", "-preset", "veryfast",
                            "-crf", "16", "-g", str(g), "-pix_fmt", "yuv420p", "-an", "-fps_mode", "passthrough",
                            str(dst)], check=True)
        fps2, dur2 = probe_rate(dst)
        rates[name] = dict(id=v["id"], fps=fps2, dur=round(dur2, 3), src_fps=fps, src_dur=round(dur, 3))
        rates_path.write_text(json.dumps(rates, indent=1))
        print(f"{name:18s} {v['id']}  {fps2:g} fps  {dur2:.1f} s")


if __name__ == "__main__":
    main()
