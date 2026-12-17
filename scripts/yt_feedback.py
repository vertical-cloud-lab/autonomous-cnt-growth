#!/usr/bin/env python3
"""Keep YouTube comments on the CNT growth instrument videos from getting lost between versions.

Ported from vertical-cloud-lab/digital-alloy-lab scripts/yt_feedback.py (PR 542, 51866e5).

The log is one GitHub issue (LOG_ISSUE): a YAML block in its body with one entry per
comment, keyed by YouTube comment ID, across every version of every video in the CNT
playlist. YouTube keeps the text; the log keeps the summary and the decision.
An issue rather than a file, so runs on any branch and the scheduled job share it.

    python scripts/yt_feedback.py sync                      # print comments not in the log yet
    python scripts/yt_feedback.py sync --write [--notify]   # add them as open (+ list them on the issue)
    python scripts/yt_feedback.py list [--status open,needs-sterling] [--topic door]
    python scripts/yt_feedback.py set <id> [<id> ...] status=addressed note="v4 (abc123): rails cut"

Reads YouTube with YOUTUBE_API_KEY, a read-only Data API key: listing comments with
OAuth needs the youtube.force-ssl scope, which the upload token doesn't have (and which
could also delete comments). GitHub through gh. Needs PyYAML and youtube/requirements.txt.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys

import yaml


REPO = "vertical-cloud-lab/autonomous-cnt-growth"
LOG_ISSUE = int(os.environ.get("YT_FEEDBACK_ISSUE", "95"))  # "CNT instrument: YouTube feedback log"
PLAYLISTS = ["PLOVJIghuaXyY"]  # "Autonomous CNT growth instrument: design progression"
# Comments from these channels are Sterling's (the lab channel and his own).
STERLING = {"UCKC7WzMu6QEh7O55zZlT2lw", "UCWC5cjB1gFAGNehvx0Tvigw"}
# Other named reviewers, labeled by name in the log.
WHO = {"UCHARnx0eevlajGkNlQZmQjA": "Rob"}  # Rob Davis (@byudavis)
STATUSES = ["open", "addressed", "declined", "deferred", "needs-sterling"]
FIELDS = ["id", "link", "video", "at", "who", "reply_to", "posted",
          "topic", "kind", "summary", "status", "note", "sterling"]
BLOCK = re.compile(r"```yaml\n(.*?)```", re.S)
STAMP = re.compile(r"\b\d{1,2}:\d{2}(?::\d{2})?\b")


def gh(*args: str, input: str | None = None) -> str:
    return subprocess.run(["gh", *args], input=input, check=True, text=True, stdout=subprocess.PIPE).stdout


def read_log() -> tuple[str, list[dict]]:
    body = json.loads(gh("api", f"repos/{REPO}/issues/{LOG_ISSUE}"))["body"] or ""
    m = BLOCK.search(body.replace("\r\n", "\n"))
    return body, (yaml.safe_load(m.group(1)) or []) if m else []


def write_log(entries: list[dict]) -> None:
    body, _ = read_log()  # re-read just before writing, so the header text is kept
    dumped = yaml.safe_dump(entries, sort_keys=False, allow_unicode=True, width=100)
    body = body.replace("\r\n", "\n")
    new = BLOCK.sub(lambda _: "```yaml\n" + dumped + "```", body, count=1) if BLOCK.search(body) \
        else body.rstrip() + "\n\n```yaml\n" + dumped + "```\n"
    gh("api", "-X", "PATCH", f"repos/{REPO}/issues/{LOG_ISSUE}", "-F", "body=@-", input=new)


def fetch() -> list[dict]:
    """Every comment and reply on every video in the playlists, oldest first."""
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    key = os.environ.get("YOUTUBE_API_KEY", "").strip()
    if not key:
        sys.exit("YOUTUBE_API_KEY is not set (a read-only YouTube Data API key; see the docstring).")
    yt = build("youtube", "v3", developerKey=key, cache_discovery=False)
    vids = []
    for pl in PLAYLISTS:
        req = yt.playlistItems().list(part="contentDetails", playlistId=pl, maxResults=50)
        while req:
            r = req.execute()
            vids += [i["contentDetails"]["videoId"] for i in r["items"]]
            req = yt.playlistItems().list_next(req, r)
    out = []
    for vid in dict.fromkeys(vids):
        try:
            req = yt.commentThreads().list(part="snippet,replies", videoId=vid, maxResults=100,
                                           textFormat="plainText")
            while req:
                r = req.execute()
                for th in r["items"]:
                    top = th["snippet"]["topLevelComment"]
                    out.append(_row(vid, top))
                    replies = th.get("replies", {}).get("comments", [])
                    if th["snippet"]["totalReplyCount"] > len(replies):
                        replies = yt.comments().list(part="snippet", parentId=top["id"], maxResults=100,
                                                     textFormat="plainText").execute()["items"]
                    out += [_row(vid, c, top["id"]) for c in replies]
                req = yt.commentThreads().list_next(req, r)
        except HttpError as e:
            # Comments turned off, or a video that is gone or private: skip it.
            # Anything else (bad key, quota, scopes) must fail the job, not look like "no new comments".
            if not any(r in str(e.content) for r in ("commentsDisabled", "videoNotFound", "forbidden")):
                sys.exit(f"YouTube refused the request for {vid}: {e.reason}")
            print(f"skipped {vid}: {e.reason}", file=sys.stderr)
    return sorted(out, key=lambda c: c["posted"])


def _row(vid: str, c: dict, parent: str = "") -> dict:
    s = c["snippet"]
    text = s.get("textDisplay") or ""
    stamp = STAMP.search(text)
    ch = (s.get("authorChannelId") or {}).get("value", "")
    return {"id": c["id"], "link": f"https://www.youtube.com/watch?v={vid}&lc={c['id']}", "video": vid,
            "at": stamp.group(0) if stamp else "", "who": "Sterling" if ch in STERLING else WHO.get(ch, s["authorDisplayName"]),
            "reply_to": parent, "posted": s["publishedAt"][:10], "text": text}


def cmd_sync(a: argparse.Namespace) -> None:
    _, log = read_log()
    known = {e["id"] for e in log}
    new = [c for c in fetch() if c["id"] not in known]
    if not new:
        print("no new comments")
        return
    for c in new:
        print(f"{c['id']}  {c['who']} on {c['video']} {c['at']} ({c['posted']})\n    {c['text'][:500]}")
    if not a.write:
        return
    log += [{k: c.get(k, "") for k in FIELDS} | {"status": "open"} for c in new]
    write_log(log)
    print(f"added {len(new)} as open to issue {LOG_ISSUE}")
    if a.notify:
        lines = [f"- `{c['who']}` on {c['link']}" + (f" at {c['at']}" if c["at"] else "")
                 + (" (reply)" if c["reply_to"] else "") for c in new]
        msg = (f"{len(new)} new YouTube comment(s) on the desktop LPBF videos, added to the log above "
               "as `open`:\n\n" + "\n".join(lines))
        gh("api", f"repos/{REPO}/issues/{LOG_ISSUE}/comments", "-F", "body=@-", input=msg)


def cmd_list(a: argparse.Namespace) -> None:
    _, log = read_log()
    want = set(a.status.split(",")) if a.status else None
    for e in log:
        if want and e.get("status") not in want:
            continue
        if a.topic and a.topic.lower() not in (e.get("topic") or "").lower():
            continue
        print(f"{e['id']}  [{e.get('status')}] {e.get('who')} {e.get('video')} {e.get('at') or ''}"
              f"  {e.get('topic') or '-'}: {e.get('summary') or '(no summary yet)'}"
              + (f"\n    note: {e['note']}" if e.get("note") else "")
              + (f"\n    Sterling: {e['sterling']}" if e.get("sterling") else ""))
    n = sum(e.get("status") == "open" for e in log)
    print(f"{len(log)} entries, {n} open")


def cmd_set(a: argparse.Namespace) -> None:
    ids = [x for x in a.args if "=" not in x]
    kv = dict(x.split("=", 1) for x in a.args if "=" in x)
    bad = set(kv) - set(FIELDS[7:])
    if bad or not ids or not kv:
        sys.exit(f"usage: set <id> ... field=value ... (fields: {', '.join(FIELDS[7:])})")
    if "status" in kv and kv["status"] not in STATUSES:
        sys.exit(f"status must be one of {', '.join(STATUSES)}")
    _, log = read_log()
    hit = [e for e in log if e["id"] in ids]
    if len(hit) != len(ids):
        sys.exit(f"not in the log: {', '.join(set(ids) - {e['id'] for e in hit})}")
    for e in hit:
        e.update(kv)
    write_log(log)
    print(f"updated {len(hit)}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sync", help="find comments not in the log yet")
    s.add_argument("--write", action="store_true", help="add them to the log as open")
    s.add_argument("--notify", action="store_true", help="with --write: list them in a comment on the log issue")
    s.set_defaults(fn=cmd_sync)
    ls = sub.add_parser("list", help="show log entries")
    ls.add_argument("--status", help="comma-separated, e.g. open,needs-sterling")
    ls.add_argument("--topic")
    ls.set_defaults(fn=cmd_list)
    st = sub.add_parser("set", help="update entries: set <id> ... field=value ...")
    st.add_argument("args", nargs="+")
    st.set_defaults(fn=cmd_set)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
