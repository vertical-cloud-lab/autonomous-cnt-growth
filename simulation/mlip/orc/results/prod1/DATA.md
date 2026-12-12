# Data kept: campaign prod1

Written by `pack.py`; one line per bundle. ORC paths are under the work directory (`~/cnt_hpc/mlip` by default). Every file with its own sha256 is in `MANIFEST.csv`. Actions artifact copies are encrypted with age; the Box and OneDrive copies are plain, except where the cell names an `.age` file (OneDrive copies made before 2026-12-12).

| bundle | what | files | size | sha256 | where |
|---|---|---|---|---|---|
| `prod1_campaign_01.tar.zst` | campaign | 29 | 14.6 kB (224.2 kB unpacked) | `719328944fae29de97c8fe5fac9070d8018cdcf0c99dad4c8e155b18ec734dfb` | ORC `fetch/prod1/prod1_campaign_01.tar.zst`; Actions artifact (run 48873495249, orc-data-01; `prod1_campaign_01.tar.zst.age` to the transcript key, age sha256 `bb8031a078b8f25b...`); OneDrive (uploaded 2026-12-12T05:54:29Z, prod1_campaign_01.tar.zst.age sha256 bb8031a078b8f25b...); repo (30 small files) |
| `prod1_check-j1a_01.tar.zst` | check-j1a | 6 | 6.1 kB (22.0 kB unpacked) | `c136923e6e0904d290e548c64202ca5929d1f26f81a0212167132a6337260ee5` | ORC `fetch/prod1/prod1_check-j1a_01.tar.zst`; Actions artifact (run 48873495249, orc-data-01; `prod1_check-j1a_01.tar.zst.age` to the transcript key, age sha256 `6a19e18880735016...`); OneDrive (uploaded 2026-12-12T05:54:35Z, prod1_check-j1a_01.tar.zst.age sha256 6a19e18880735016...); repo (7 small files) |
| `prod1_j1a_01.tar.zst` | j1a | 272 | 68.9 MB (199.9 MB unpacked) | `9430d8446de55f5eb9c6784a2d29c5fd63081914b31c1edd15ede23d3ac15a10` | ORC `fetch/prod1/prod1_j1a_01.tar.zst`; Actions artifact (run 48873495249, orc-data-01; `prod1_j1a_01.tar.zst.age` to the transcript key, age sha256 `3c15be43c7436d89...`); OneDrive (uploaded 2026-12-12T05:54:55Z, prod1_j1a_01.tar.zst.age sha256 3c15be43c7436d89...); repo (81 small files) |
| `prod1_j1x_01.tar.zst` | j1x | 152 | 12.6 MB (37.8 MB unpacked) | `4825bfd74f6ad2cec76d8929ba7744accd95cb5e536d5e675541afeca9f83047` | ORC `fetch/prod1/prod1_j1x_01.tar.zst`; Actions artifact (run 48873495249, orc-data-01; `prod1_j1x_01.tar.zst.age` to the transcript key, age sha256 `5ae750824cec2401...`); OneDrive (uploaded 2026-12-12T05:55:03Z, prod1_j1x_01.tar.zst.age sha256 5ae750824cec2401...); repo (41 small files) |
| `prod1_j3_01.tar.zst` | j3 | 114 | 43.3 MB (127.8 MB unpacked) | `c4dce03f92e1d41534015b76cc26117c62253b273faeef75d31ef0c8b0132b21` | ORC `fetch/prod1/prod1_j3_01.tar.zst`; Actions artifact (run 48873495249, orc-data-01; `prod1_j3_01.tar.zst.age` to the transcript key, age sha256 `32e6f3bd52ead6d2...`); OneDrive (uploaded 2026-12-12T05:55:16Z, prod1_j3_01.tar.zst.age sha256 32e6f3bd52ead6d2...); repo (31 small files) |
| total | | 573 | 124.8 MB | | |

Repo copies: 185 files, 3.1 MB, under `simulation/mlip/orc/results/prod1/files/`.

`MANIFEST.csv` sha256: `f6a08740a3eb429127e4943457c117cda38ed89efd801e6e5da017cd055fe7bc`.
