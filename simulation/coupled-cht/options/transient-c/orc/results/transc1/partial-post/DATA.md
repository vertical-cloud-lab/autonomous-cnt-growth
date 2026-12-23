# Data kept: campaign partial-post

Written by `pack.py`; one line per bundle. ORC paths are under the work directory (`~/cnt_hpc/mlip` by default). Every file with its own sha256 is in `MANIFEST.csv`. Actions artifact copies are encrypted with age; the Box and OneDrive copies are plain, except where the cell names an `.age` file (OneDrive copies made before 2026-12-12).

| bundle | what | files | size | sha256 | where |
|---|---|---|---|---|---|
| `transc1partial_campaign_01.tar.zst` | campaign | 756 | 54.3 MB (236.8 MB unpacked) | `3c09f76f24af6a86841d30d494821033f405a00d5049d0b4db5a802be8fb2501` | ORC `fetch/transc1partial/transc1partial_campaign_01.tar.zst`; Actions artifact (run 51214969545, orc-data-03; `transc1partial_campaign_01.tar.zst.age` to the ORC-data key and transcript key, age sha256 `9d813cbe644db78d...`); Box, VCL ORC data (uploaded 2026-12-23T04:26:14Z, plain); OneDrive (uploaded 2026-12-23T04:26:40Z, plain); repo (1 small files) |
| `transc1partial_transc-postpartial_01.tar.zst` | transc-postpartial | 84 | 484.5 kB (1.5 MB unpacked) | `0be1804807516a8e3258e2c8bda51b8564b000ece6bd6ecbfe0c5fc4666da9fd` | ORC `fetch/transc1partial/transc1partial_transc-postpartial_01.tar.zst`; Actions artifact (run 51214969545, orc-data-03; `transc1partial_transc-postpartial_01.tar.zst.age` to the ORC-data key and transcript key, age sha256 `9f7a15993afc5344...`); Box, VCL ORC data (uploaded 2026-12-23T04:26:47Z, plain); OneDrive (uploaded 2026-12-23T04:27:07Z, plain); repo (33 small files) |
| `transc1partial_transc-postoneway_01.tar.zst` | transc-postoneway | 72 | 132.2 kB (441.7 kB unpacked) | `d3c32b0cc4ab3e33076c676e85e826af33a262e0eaa4ddb3bbcffaf00e72c533` | ORC `fetch/transc1partial/transc1partial_transc-postoneway_01.tar.zst`; Actions artifact (run 51214969545, orc-data-03; `transc1partial_transc-postoneway_01.tar.zst.age` to the ORC-data key and transcript key, age sha256 `695f500f8d9afe4a...`); Box, VCL ORC data (uploaded 2026-12-23T04:27:13Z, plain); OneDrive (uploaded 2026-12-23T04:27:33Z, plain); repo (33 small files) |
| total | | 912 | 54.9 MB | | |

Repo copies: 64 files, 181.5 kB, under `simulation/mlip/orc/results/partial-post/files/`.

`MANIFEST.csv` sha256: `9c2fc33bc462d79879bb12be5f94e270c2ae4a7493a8289fde030543b63005db`.

Actions artifacts (kept 90 days) with this campaign's bundles and `MANIFEST.csv.age`, a copy of `MANIFEST.csv` as the run's last fetch left it: the archive workflow (`orc-data.yml`) decrypts them and checks every bundle against its row, and REVIEW.json's `manifest_sha256` is the sha256 below.

| run | artifact | bundles | size | encrypted to | MANIFEST.csv inside, sha256 |
|---|---|---|---|---|---|
| 51214969545 | `orc-data-03` | 3 | 55.3 MB | ORC-data key and transcript key | `9c2fc33bc462d79879bb12be5f94e270c2ae4a7493a8289fde030543b63005db` |
