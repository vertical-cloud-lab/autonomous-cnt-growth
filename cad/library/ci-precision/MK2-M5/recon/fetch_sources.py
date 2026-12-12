"""Re-download the MK2-M5 reconstruction's third-party sources into /tmp/src (never into the repo).

Every file is checked against the first 16 hex digits of its sha256 recorded in sources.yaml. The
press-release photos are extracted from their PDFs with PyMuPDF. The video needs the lab Pi's SOCKS
tunnel (blocked-site-search skill): pass --video to fetch it with yt-dlp through 127.0.0.1:1080.

    python fetch_sources.py [--video]
"""
from __future__ import annotations

import hashlib
import subprocess
import sys
import time
from pathlib import Path

import requests

DEST = Path("/tmp/src")
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"
WP = "https://www.ciprecision.com/wp-content/uploads/"
FILES = [  # (id, url, local path, sha256 first 16)
    ("P1", WP + "2018/04/RM-kit-pic-1.jpg", "live/img/2018_04_RM-kit-pic-1.jpg", "a25ef72aaaf9b480"),
    ("P2", WP + "2018/04/standard_kit_1.jpg", "live/img/2018_04_standard_kit_1.jpg", "c7b63450ee8dbe0a"),
    ("P3", WP + "2018/04/RT.CI-6140.jpg", "live/img/2018_04_RT.CI-6140.jpg", "418d1c9c586b5a21"),
    ("P4", WP + "2018/04/RT.CI-6138-scaled.jpg", "live/img/2018_04_RT.CI-6138-scaled.jpg", "375beecb7efab3d9"),
    ("P5", WP + "2017/10/RT.CI-6073-1.jpg", "live/img/2017_10_RT.CI-6073-1.jpg", "09d4f1f9f0328aa5"),
    ("P6", WP + "2018/04/RT.CI-5894.jpg", "live/img/2018_04_RT.CI-5894.jpg", "bc535715a74bbf88"),
    ("P7", WP + "2018/05/MK2-M5-microbalance.jpg", "live/img/2018_05_MK2-M5-microbalance.jpg", "45a11702a2cd49a2"),
    ("P8", WP + "2023/05/products-microbalances-v2.png", "live/img/2023_05_products-microbalances-v2.png", "ddebe73d15effe4f"),
    ("P13", WP + "2018/05/NCSU2526.jpg", "media/2018_05_NCSU2526.jpg", "7e76ba643037e92b"),
    ("S11", WP + "2018/04/RM-Datasheet-final-version-5Sept12.pptx", "media/2018_04_RM-Datasheet-final-version-5Sept12.pptx",
     "ed56f51e2e90426f"),
    ("S12", WP + "2018/04/RM-Brochure-v1.3.pdf", "live/img/2018_04_RM-Brochure-v1.3.pdf", "47f4fba131fc21b6"),
    ("S14a", WP + "2018/05/Univ-of-Aberdeen-Press-Release-for-Website.pdf",
     "media2/2018_05_Univ-of-Aberdeen-Press-Release-for-Website.pdf", "216a8ce529700dd2"),
    ("S14b", WP + "2018/05/AGH-University-Krakow-Poland-Press-Release-for-Website.pdf",
     "media2/2018_05_AGH-University-Krakow-Poland-Press-Release-for-Website.pdf", "c6d85a59816860b3"),
    ("S14c", WP + "2018/05/Jagiellonian-Univ-Krakow-Press-Release-for-Website.pdf",
     "media2/2018_05_Jagiellonian-Univ-Krakow-Press-Release-for-Website.pdf", "1914b1b2f6c76dc9"),
    ("P10", "https://web.archive.org/web/20240526132256if_/https://www.ciprecision.com/wp-content/uploads/2018/05/"
     "Stellenbosch-Univ-S-Africa-Case-Study.pdf", "pdf/S4_stellenbosch.pdf", "6ee4783bc5a82d82"),
    ("P8b", "https://web.archive.org/web/20070320031228im_/http://www.cielec.com:80/images/microbalance_closup.jpg",
     "wb/cielec_2007_microbalance_closup.jpg", "8a86d0046200bcfe"),
    ("S15", "https://zaguan.unizar.es/record/106238/files/TESIS-2021-177.pdf", "thesis/TESIS-2021-177.pdf", "c95d2b0b92d81b7b"),
    ("S16", "https://www.mks.com/mam/celum/celum_assets/resources/isokf.pdf", "kf/mks_isokf.pdf", "8cf8203081a7e159"),
    ("S17", "https://www.n-c.com/documents/categories/Flanges%20Fittings/NW-10FL.pdf", "kf/norcal_NW-10FL.pdf", "2e3a18bdc6b07339"),
]
PDF_IMAGES = [  # (id, pdf path, page index, image xref, output path)
    ("P9", "media2/2018_05_Univ-of-Aberdeen-Press-Release-for-Website.pdf", 2, 7,
     "media2/pdfimg/2018_05_Univ-of-Aber_p3_x7_1378x1034.png"),
    ("P11", "media2/2018_05_AGH-University-Krakow-Poland-Press-Release-for-Website.pdf", 1, 5,
     "media2/pdfimg/2018_05_AGH-Universi_p2_x5_500x375.png"),
    ("P12", "media2/2018_05_Jagiellonian-Univ-Krakow-Press-Release-for-Website.pdf", 1, 5,
     "media2/pdfimg/2018_05_Jagiellonian_p2_x5_450x600.png"),
    ("P7t", "thesis/TESIS-2021-177.pdf", 71, 1775, "thesis/TESIS-2021-177_p72_x1775_600x477.png"),   # Fig. II-4 = P7
]
VIDEO = ("V1", "https://www.youtube.com/watch?v=-bojdB_QKbo", "vid/V1_-bojdB_QKbo.mp4", "80f7707d814cb07a")


def sha16(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:16]


def main() -> int:
    bad = 0
    for sid, url, rel, want in FILES:
        p = DEST / rel
        if not p.exists():
            p.parent.mkdir(parents=True, exist_ok=True)
            r = requests.get(url, headers={"User-Agent": UA}, timeout=180)
            r.raise_for_status()
            p.write_bytes(r.content)
            time.sleep(0.7)
        got = sha16(p)
        bad += got != want
        print(f"{sid:5s} {'ok ' if got == want else 'DIFFERENT'} {rel}")
    import pymupdf  # noqa: PLC0415
    for sid, pdf, page, xref, out in PDF_IMAGES:
        o = DEST / out
        o.parent.mkdir(parents=True, exist_ok=True)
        d = pymupdf.open(DEST / pdf)
        pix = pymupdf.Pixmap(d, xref)
        if pix.n - pix.alpha >= 4:
            pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
        pix.save(o)
        print(f"{sid:5s} extracted {out} ({pix.width} x {pix.height}, page {page + 1})")
    if "--video" in sys.argv:
        sid, url, rel, want = VIDEO
        p = DEST / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        if not p.exists():
            subprocess.run(["yt-dlp", "--proxy", "socks5h://127.0.0.1:1080", "--limit-rate", "3M", "-f", "270",
                            "-o", str(p), url], check=True)
        got = sha16(p)
        bad += got != want
        print(f"{sid:5s} {'ok ' if got == want else 'DIFFERENT (YouTube may re-mux)'} {rel}")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
