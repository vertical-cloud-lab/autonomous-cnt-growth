"""Pick the sharpest frame in each time window of a segment: python pick_frames.py video t0 t1 n_out outdir"""
import subprocess, sys, shutil
from pathlib import Path
import cv2, numpy as np
vid, t0, t1, n, outdir = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), Path(sys.argv[5])
tmp = outdir.parent / (outdir.name + "_all"); tmp.mkdir(parents=True, exist_ok=True); outdir.mkdir(parents=True, exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t0), "-to", str(t1), "-i", vid, "-q:v", "1", str(tmp / "f%05d.jpg")], check=True)
fs = sorted(tmp.glob("f*.jpg")); fps = len(fs) / (t1 - t0)
sc = []
for f in fs:
    g = cv2.imread(str(f), cv2.IMREAD_GRAYSCALE); sc.append(cv2.Laplacian(cv2.resize(g, None, fx=0.5, fy=0.5), cv2.CV_64F).var())
sc = np.array(sc); edges = np.linspace(0, len(fs), n + 1).astype(int); keep = []
for a, b in zip(edges[:-1], edges[1:]):
    if b <= a: continue
    i = a + int(np.argmax(sc[a:b])); keep.append(i)
    t = t0 + i / fps; shutil.copy(fs[i], outdir / f"t{t:07.3f}.jpg")
shutil.rmtree(tmp)
print(f"{len(keep)} frames kept from {len(fs)}; sharpness kept median {np.median(sc[keep]):.0f} (all {np.median(sc):.0f})")
