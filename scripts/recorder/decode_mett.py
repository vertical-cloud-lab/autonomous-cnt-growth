"""Decode Pixel Recorder's word-level transcript from a timed-metadata (`mett`) track.

    ffmpeg -nostdin -i in.m4a -map 0:1 -c copy -f data /tmp/work/mett1.bin
    python -I scripts/recorder/decode_mett.py /tmp/work/mett1.bin out/recorder-words.json

Layout, worked out from the 2026-12-08 recording (track 1 of 3): a run of samples, each a 4-byte
big-endian length and then a protobuf message. In the message, field 1 (repeated) is one word with
1 = word as recognized, 2 = display form with punctuation and capitals (only when it differs),
3 = start in ms, 4 = end in ms; field 3 is the locale ("en-US"). One sample is one line of
Recorder's transcript.
"""

import json
import sys


def varint(b: bytes, i: int) -> tuple[int, int]:
    shift = val = 0
    while True:
        c = b[i]
        i += 1
        val |= (c & 0x7F) << shift
        if c < 0x80:
            return val, i
        shift += 7


def fields(b: bytes):
    """Yield (field number, wire type, value) for one protobuf message."""
    i = 0
    while i < len(b):
        key, i = varint(b, i)
        num, wt = key >> 3, key & 7
        if wt == 0:
            v, i = varint(b, i)
        elif wt == 1:
            v, i = b[i : i + 8], i + 8
        elif wt == 2:
            n, i = varint(b, i)
            v, i = b[i : i + n], i + n
        elif wt == 5:
            v, i = b[i : i + 4], i + 4
        else:
            raise ValueError(f"unsupported wire type {wt} at byte {i}")
        yield num, wt, v


def decode(data: bytes) -> list[dict]:
    words, i, line = [], 0, 0
    while i + 4 <= len(data):
        n = int.from_bytes(data[i : i + 4], "big")
        sample = data[i + 4 : i + 4 + n]
        i += 4 + n
        for num, wt, v in fields(sample):
            if num != 1 or wt != 2:
                continue
            w = {"start": 0, "end": 0}
            for fn, fwt, fv in fields(v):
                if fn == 1:
                    w["raw"] = fv.decode()
                elif fn == 2:
                    w["display"] = fv.decode()
                elif fn == 3:
                    w["start"] = fv
                elif fn == 4:
                    w["end"] = fv
            words.append(
                dict(start=w["start"] / 1000, end=w["end"] / 1000, word=w.get("display", w.get("raw", "")).strip(), line=line)
            )
        line += 1
    return words


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    words = decode(open(src, "rb").read())
    with open(dst, "w") as f:
        json.dump(words, f, indent=0)
        f.write("\n")
    print(f"{len(words)} words, {words[-1]['line'] + 1} lines, last word ends {words[-1]['end']:.2f} s")
