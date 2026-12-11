#!/usr/bin/env python3
"""Subpixel edge reading for landmarks.yaml: intensity transitions along a scanline of an image.

    python fit/measure.py IMAGE v:X:Y0:Y1 h:Y:X0:X1 ...

v:X:Y0:Y1 reads down column X (3 px wide average) from row Y0 to Y1; h:Y:X0:X1 reads along row Y.
Prints each transition stronger than 25 gray levels as position(before->after), at the half pixel between
the two samples with the largest step. The images themselves are third-party and stay outside the repository
(landmarks.yaml cites each by URL and timestamp, or brochure page and image xref).
"""
import sys

import cv2
import numpy as np


def transitions(g, spec, thr=25):
    kind, pos, lo, hi = spec.split(":")
    pos, lo, hi = int(pos), int(lo), int(hi)
    prof = g[lo:hi, pos - 1:pos + 2].mean(1) if kind == "v" else g[pos - 1:pos + 2, lo:hi].mean(0)
    d = np.diff(prof)
    groups = []
    for i in np.where(np.abs(d) > thr)[0]:
        if groups and i - groups[-1][-1] <= 2:
            groups[-1].append(i)
        else:
            groups.append([i])
    out = []
    for gq in groups:
        k = gq[int(np.argmax(np.abs(d[gq])))]
        out.append((lo + k + 0.5, int(prof[max(k - 2, 0)]), int(prof[min(k + 3, len(prof) - 1)])))
    return out


def main(argv):
    im = cv2.imread(argv[0], cv2.IMREAD_UNCHANGED)
    g = cv2.cvtColor(im[:, :, :3], cv2.COLOR_BGR2GRAY).astype(int)
    for spec in argv[1:]:
        print(spec, " ".join(f"{p:.1f}({a}->{b})" for p, a, b in transitions(g, spec)))


if __name__ == "__main__":
    main(sys.argv[1:])
