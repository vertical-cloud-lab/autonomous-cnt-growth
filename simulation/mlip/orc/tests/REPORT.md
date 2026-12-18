# Runner test of the ORC production round (fake Slurm, tiny CPU jobs)

Run 2026-12-11, 20:24 to 20:32 UTC, on the GitHub runner, with the scripts as committed alongside this
report (the test ran on the working tree just before the commit). Command:
`bash simulation/mlip/orc/tests/run_fake_campaign.sh` (README, "Tests on the runner"). Slurm, `module`,
`conda`, `ssh` and `scp` are stand-ins; LAMMPS with DeepCNT-22 and ORB-v3-c-inf-MPA ran for real on the
CPU, at tiny sizes, and the job ids are the fake Slurm's. **63 checks, 0 failed.** The separate uploader
test (`tests/test_request_upload.py`) passed 15 of 15. The Actions artifact, Box and OneDrive entries in
section 4's tables are the test's outbox folder and a local mock of the two request pages: nothing left
the runner.

**Re-run, 20:38 UTC,** after fetch gained its check for `age` (and a clearer note when the workflow has no
artifact step): section 4 alone (`ONLY_FETCH=1`), 20 of 20. Five direct runs of fetch against the fake
ORC then tested the check itself: with an artifact step or an upload link and no `age` on PATH, fetch
stops with exit 2 before copying anything; with neither, it goes on; the note names Box when only that
link is set.

## 2026-12-12: the upload rules (two keys, plain Box and OneDrive copies, Box's terms box)

Run 2026-12-12, 08:14 to 08:45 UTC, on the GitHub runner, with the scripts as committed alongside this
note. `run_fake_campaign.sh` was **not** run again: it needs run 11's ML environments, which this runner
doesn't have. Its section 4 was updated for the new rules (two test keys, plain copies, `MANIFEST.csv.age`)
and two tests that need no ML environments were run instead:

- `tests/test_request_upload.py` (the uploader against stand-in pages): **25 of 25.** Box's terms box is
  drawn over a hidden input, as component libraries do, and Submit stays disabled until it is ticked. The
  uploader ticks it, says so, and the stand-in server receives `terms=on`. An unrelated checkbox, a hidden
  terms box and a terms box on OneDrive's page stay unticked. A file's "Uploaded" status with the button
  still there is not taken as a confirmation (exit 1, with the form's controls listed). Encrypted bundles
  and other files are refused. The 403, captcha and Pi-route checks pass as before. Neither link is
  printed.
- `tests/test_fetch_copies.sh` (a synthetic campaign, a fake `ssh` and `scp`, two test keys, the stand-in
  pages): **52 of 52.**
  - `orc_mlip.sh upload-test` sends the test file to both pages, installing Playwright 1.66.0 and age
    1.3.2 (checksum-verified) itself.
  - A first fetch encrypts every bundle to both keys, and each key alone decrypts every copy to ORC's
    sha256. Each slot's `MANIFEST.csv.age` is a byte copy of the results' `MANIFEST.csv`, and a slot
    decrypted with the ORC-data key alone passes the lab's own `zenodo_dataset.py` manifest check.
  - prod1's state after its first fetch (artifact to the transcript key alone, encrypted OneDrive copies,
    no Box) is then fetched again in a new run. Each earlier bundle is copied again. Box gets the plain
    bundle, with its own sha256 and the terms box ticked. The artifact copy is remade to both keys, with
    the earlier one's record kept. OneDrive isn't sent again, and `fetched_utc` and `files/` don't change.
  - New runs in the same run are brought back alone, and the slots' manifest follows.
  - When Box fails (its page answers 500), Box is stopped after one try and OneDrive goes on. A later
    fetch copies those bundles again for Box only, also in batches (`--max-bundles 1` passed through
    `orc_mlip.sh`).
  - `artifacts.csv` names the manifest inside each run's artifact. Neither link is printed, no planted
    private string reaches a bundle, and no plain bundle is left on the runner.

No real Box or OneDrive upload was possible here: the `claude` job doesn't receive the two links
(only `claude-orc` does), so the next ORC session runs `orc_mlip.sh upload-test` first
([`../BRIEF.md`](../BRIEF.md)).

## 1. Gate passes (campaign prod-test)

```
campaign prod-test: 8 jobs
j1a 7000001: 2 tasks: PENDING 2
└─ j1check 7000004 [afterany]: PENDING (Dependency)
   ├─ j1b 7000005 [afterok]: 1 task: PENDING (Dependency)
   ├─ j1c 7000006 [afterok]: 1 task: PENDING (Dependency)
   │  └─ j1c-2 7000007 [aftercorr]: 1 task: PENDING (Dependency)
   └─ j2 7000008 [afterok]: 2 tasks: PENDING 2 (Dependency)
j3 7000002: 2 tasks: PENDING 2
j1x-orb-v3-c-inf-mpa 7000003: 1 task: PENDING
```
- PASS: jobs.csv has the 8 submissions
- PASS: j1check afterany on j1a
- PASS: j1b afterok on j1check
- PASS: j1c afterok on j1check
- PASS: j2 afterok on j1check
- PASS: j1c-2 aftercorr on j1c

After the fake scheduler:

```
campaign prod-test: 8 jobs
j1a 7000001: 2 tasks: COMPLETED 2
└─ j1check 7000004 [afterany]: COMPLETED
   ├─ j1b 7000005 [afterok]: 1 task: COMPLETED
   ├─ j1c 7000006 [afterok]: 1 task: COMPLETED
   │  └─ j1c-2 7000007 [aftercorr]: 1 task: COMPLETED
   └─ j2 7000008 [afterok]: 2 tasks: COMPLETED 2
j3 7000002: 2 tasks: COMPLETED 2
j1x-orb-v3-c-inf-mpa 7000003: 1 task: COMPLETED
J1 check of j1a: PASS
```

- PASS: j1a COMPLETED
- PASS: j3 COMPLETED
- PASS: j1x-orb-v3-c-inf-mpa COMPLETED
- PASS: j1check COMPLETED
- PASS: j1b COMPLETED
- PASS: j1c COMPLETED
- PASS: j1c-2 COMPLETED
- PASS: j2 COMPLETED
- PASS: J1 check PASS
- PASS: j1/T1100_k5000_s101 finished (PROVENANCE.json)
- PASS: j1/T1300_k5000_s101 finished (PROVENANCE.json)
- PASS: j1/T1100_k5000_s102 finished (PROVENANCE.json)
- PASS: j1/T1100_k2500_s103 finished (PROVENANCE.json)
- PASS: j1c run: two segments
- PASS: j1c run: segment 1 stopped on its time limit
- PASS: j1c run: segment 2 resumed from a restart file
- PASS: j1c run: finished in segment 2
- PASS: j1c run: numbered restart files kept
- PASS: j1c run: 1 ps trajectory kept
- PASS: every run directory has PROVENANCE.json
- PASS: environment lock with its hash
- PASS: no TF32 recorded
- PASS: j2 frames kept (0.1 ps)
- PASS: j3 runs finished

## 2. Gate fails (same campaign, a temperature tolerance no run can meet)

```
campaign prod-test: 13 jobs
j1a 7000001: 2 tasks: COMPLETED 2
└─ j1check 7000004 [afterany]: COMPLETED
   ├─ j1b 7000005 [afterok]: 1 task: COMPLETED
   ├─ j1c 7000006 [afterok]: 1 task: COMPLETED
   │  └─ j1c-2 7000007 [aftercorr]: 1 task: COMPLETED
   └─ j2 7000008 [afterok]: 2 tasks: COMPLETED 2
j3 7000002: 2 tasks: COMPLETED 2
j1x-orb-v3-c-inf-mpa 7000003: 1 task: COMPLETED
j1check 7000009: FAILED exit 1:0 x1
├─ j1b 7000010 [afterok]: 1 task: CANCELLED (DependencyNeverSatisfied)
├─ j1c 7000011 [afterok]: 1 task: CANCELLED (DependencyNeverSatisfied)
│  └─ j1c-2 7000012 [aftercorr]: 1 task: CANCELLED (DependencyNeverSatisfied)
└─ j2 7000013 [afterok]: 2 tasks: CANCELLED 2 (DependencyNeverSatisfied)
J1 check of j1a: FAIL; T1100_k5000_s101: temperature; T1300_k5000_s101: temperature
```

- PASS: check FAILED (exit 1)
- PASS: j1b cancelled, never ran
- PASS: j1c cancelled, never ran
- PASS: j1c-2 cancelled, never ran
- PASS: j2 cancelled, never ran
- PASS: no new run segments after the failed gate
- PASS: the check says why

## 3. A crashed j1a task (campaign crash-test)

```
campaign crash-test: 6 jobs
j1a 7000014: 2 tasks: COMPLETED 1, FAILED 1 exit 1:0 x1
└─ j1check 7000015 [afterany]: FAILED exit 1:0 x1
   ├─ j1b 7000016 [afterok]: 1 task: CANCELLED (DependencyNeverSatisfied)
   ├─ j1c 7000017 [afterok]: 1 task: CANCELLED (DependencyNeverSatisfied)
   │  └─ j1c-2 7000018 [aftercorr]: 1 task: CANCELLED (DependencyNeverSatisfied)
   └─ j2 7000019 [afterok]: 2 tasks: CANCELLED 2 (DependencyNeverSatisfied)
J1 check of j1a: FAIL; T-5_k5000_s101: finished, atoms, temperature
```

- PASS: j1a has a FAILED task
- PASS: the check ran anyway (afterany) and failed
- PASS: the check names the crashed run
- PASS: j1b cancelled
- PASS: j1c cancelled
- PASS: j2 cancelled

## 4. Pack, fetch, the Box and OneDrive copies, and the runner's scan (campaign prod-test)

- PASS: bundles made
- PASS: MANIFEST.csv on ORC
- PASS: no planted private string in any bundle
- PASS: no home path in any bundle
- PASS: a Slurm log was scrubbed
- PASS: fetch: DATA.md
- PASS: fetch: small files in the results
- PASS: fetch: no trajectory or restart in the results
- PASS: fetch: every bundle encrypted into a slot
- PASS: fetch: each encrypted bundle decrypts to the sha256 ORC recorded
- PASS: fetch: MANIFEST.csv rows carry the artifact slot
- PASS: fetch: the plain bundles were deleted from the runner
- PASS: second fetch: 0 bundles
- PASS: Box: every bundle uploaded once
- PASS: OneDrive: every bundle uploaded once
- PASS: bundles.csv records both copies with the encrypted sha256
- PASS: MANIFEST.csv rows marked box and onedrive
- PASS: neither link printed by fetch
- PASS: artifact slots untouched (no second artifact copy)
- PASS: a bundle with a home path: flagged, nothing placed in the repo
### The data table this fetch wrote (`DATA.md`)

Written by `pack.py`; one line per bundle. ORC paths are under the work directory (`~/cnt_hpc/mlip` by default). Every file with its own sha256 is in `MANIFEST.csv`.

| bundle | what | files | size | sha256 | where |
|---|---|---|---|---|---|
| `prod-test_campaign_01.tar.zst` | campaign | 13 | 4.4 kB (17.5 kB unpacked) | `61599d7eb791f8d68ec4e4b2a05786eb5e6c428adda527b5163d59d5f31936cb` | ORC `fetch/prod-test/prod-test_campaign_01.tar.zst`; Actions artifact (run 48858337441, orc-data-01; `prod-test_campaign_01.tar.zst.age`, age sha256 `fbb7e444fe8b0df7...`); Box, VCL ORC data (uploaded 2026-12-11T20:31:14Z, prod-test_campaign_01.tar.zst.age sha256 1691a6c2062db6e6722bd7c52141f5aea8c2d2eea8ea152827254ee9e939450a); OneDrive (uploaded 2026-12-11T20:31:17Z, prod-test_campaign_01.tar.zst.age sha256 1691a6c2062db6e6722bd7c52141f5aea8c2d2eea8ea152827254ee9e939450a); repo (14 small files) |
| `prod-test_check-j1a_01.tar.zst` | check-j1a | 8 | 5.4 kB (20.8 kB unpacked) | `3997113fa0cc1e5387061d077b47dd39033b68de56050296e0f22542a766b5a0` | ORC `fetch/prod-test/prod-test_check-j1a_01.tar.zst`; Actions artifact (run 48858337441, orc-data-01; `prod-test_check-j1a_01.tar.zst.age`, age sha256 `6c0420b149c735f6...`); Box, VCL ORC data (uploaded 2026-12-11T20:31:19Z, prod-test_check-j1a_01.tar.zst.age sha256 38cfbab809f9a38df8a1b84f5ccfe021b2ad2a3f0425c09753354cc89a4073d1); OneDrive (uploaded 2026-12-11T20:31:22Z, prod-test_check-j1a_01.tar.zst.age sha256 38cfbab809f9a38df8a1b84f5ccfe021b2ad2a3f0425c09753354cc89a4073d1); repo (9 small files) |
| `prod-test_j1a_01.tar.zst` | j1a | 31 | 55.9 kB (189.2 kB unpacked) | `438f282fdedc4bdb5badddb54ca0e4363b956639bf5a66a8d20c0cf2a486e1f4` | ORC `fetch/prod-test/prod-test_j1a_01.tar.zst`; Actions artifact (run 48858337441, orc-data-01; `prod-test_j1a_01.tar.zst.age`, age sha256 `10e7581debeeb06d...`); Box, VCL ORC data (uploaded 2026-12-11T20:31:25Z, prod-test_j1a_01.tar.zst.age sha256 92f91f5a64ec4ccee0fe6f65b8b6d1a17d70b87ade401620999ab7ca55c467b3); OneDrive (uploaded 2026-12-11T20:31:28Z, prod-test_j1a_01.tar.zst.age sha256 92f91f5a64ec4ccee0fe6f65b8b6d1a17d70b87ade401620999ab7ca55c467b3); repo (20 small files) |
| `prod-test_j1a_02.tar.zst` | j1a | 3 | 14.0 kB (45.5 kB unpacked) | `ce682f35777e3dec32de7c86b67e00799748c0434c389f143dfc87c8739e21ba` | ORC `fetch/prod-test/prod-test_j1a_02.tar.zst`; Actions artifact (run 48858337441, orc-data-01; `prod-test_j1a_02.tar.zst.age`, age sha256 `10e7bfbf64100af3...`); Box, VCL ORC data (uploaded 2026-12-11T20:31:31Z, prod-test_j1a_02.tar.zst.age sha256 8e403c236e325a63a8c95feef1e731ecc99537ac22b60b9ef3c1e0659b3217b9); OneDrive (uploaded 2026-12-11T20:31:33Z, prod-test_j1a_02.tar.zst.age sha256 8e403c236e325a63a8c95feef1e731ecc99537ac22b60b9ef3c1e0659b3217b9); repo (2 small files) |
| `prod-test_j1b_01.tar.zst` | j1b | 17 | 42.0 kB (117.5 kB unpacked) | `55b6b4dfe102b7d72189b19e960f4d4ccabc44b52d65bcf4335717009cfd7b72` | ORC `fetch/prod-test/prod-test_j1b_01.tar.zst`; Actions artifact (run 48858337441, orc-data-01; `prod-test_j1b_01.tar.zst.age`, age sha256 `120c1277623f64e4...`); Box, VCL ORC data (uploaded 2026-12-11T20:31:36Z, prod-test_j1b_01.tar.zst.age sha256 e87bb9ec542a8e0523abb2a45f8ca189769aa9aa879657da77185a835701e55c); OneDrive (uploaded 2026-12-11T20:31:39Z, prod-test_j1b_01.tar.zst.age sha256 e87bb9ec542a8e0523abb2a45f8ca189769aa9aa879657da77185a835701e55c); repo (11 small files) |
| `prod-test_j1c_01.tar.zst` | j1c | 28 | 76.2 kB (195.1 kB unpacked) | `bb704071397a6a14d69ae59851b0710b8e49014d13543d27e153458b971045ad` | ORC `fetch/prod-test/prod-test_j1c_01.tar.zst`; Actions artifact (run 48858337441, orc-data-01; `prod-test_j1c_01.tar.zst.age`, age sha256 `ef91824721f190cb...`); Box, VCL ORC data (uploaded 2026-12-11T20:31:42Z, prod-test_j1c_01.tar.zst.age sha256 e7f33c40dcc3080f49f8c9e113eb539baf5735aafbfa539190ddc970e1b6cb3e); OneDrive (uploaded 2026-12-11T20:31:45Z, prod-test_j1c_01.tar.zst.age sha256 e7f33c40dcc3080f49f8c9e113eb539baf5735aafbfa539190ddc970e1b6cb3e); repo (9 small files) |
| `prod-test_j1c_02.tar.zst` | j1c | 19 | 75.6 kB (185.7 kB unpacked) | `dc8e5c4f7301cc02131cc8fe83b1a55b3f6c108ec8afd1d8849151b1d0dd28b6` | ORC `fetch/prod-test/prod-test_j1c_02.tar.zst`; Actions artifact (run 48858337441, orc-data-01; `prod-test_j1c_02.tar.zst.age`, age sha256 `d6f94c3b46788535...`); Box, VCL ORC data (uploaded 2026-12-11T20:31:47Z, prod-test_j1c_02.tar.zst.age sha256 f8bf617c5f0dbb6f4255ac747d700cf1752f6dec07725ed54c14333e1786ad5a); OneDrive (uploaded 2026-12-11T20:31:50Z, prod-test_j1c_02.tar.zst.age sha256 f8bf617c5f0dbb6f4255ac747d700cf1752f6dec07725ed54c14333e1786ad5a); repo (4 small files) |
| `prod-test_j1c_03.tar.zst` | j1c | 1 | 108.2 kB (334.5 kB unpacked) | `24bbbc502939f8fca1a0371127adf948ed0328906005964349f170a230c72246` | ORC `fetch/prod-test/prod-test_j1c_03.tar.zst`; Actions artifact (run 48858337441, orc-data-01; `prod-test_j1c_03.tar.zst.age`, age sha256 `21b03f59961457a1...`); Box, VCL ORC data (uploaded 2026-12-11T20:31:53Z, prod-test_j1c_03.tar.zst.age sha256 5b6b834db9bb161fcf4b61ed49ccad732ce7b592cc99d600a845cbc1bdb6484d); OneDrive (uploaded 2026-12-11T20:31:56Z, prod-test_j1c_03.tar.zst.age sha256 5b6b834db9bb161fcf4b61ed49ccad732ce7b592cc99d600a845cbc1bdb6484d); repo (1 small files) |
| `prod-test_j1c_04.tar.zst` | j1c | 2 | 2.0 kB (6.1 kB unpacked) | `db0e4311a95a749edf531ba721c5be59a43c012b32ae730d88bd20dba3790ff6` | ORC `fetch/prod-test/prod-test_j1c_04.tar.zst`; Actions artifact (run 48858337441, orc-data-01; `prod-test_j1c_04.tar.zst.age`, age sha256 `7fc1f663f1800e3f...`); Box, VCL ORC data (uploaded 2026-12-11T20:31:59Z, prod-test_j1c_04.tar.zst.age sha256 8504b9407059adebeeb21ff7424e655771b3af3a276a7555e328a16b8312637a); OneDrive (uploaded 2026-12-11T20:32:01Z, prod-test_j1c_04.tar.zst.age sha256 8504b9407059adebeeb21ff7424e655771b3af3a276a7555e328a16b8312637a); repo (3 small files) |
| `prod-test_j1x_01.tar.zst` | j1x | 18 | 37.9 kB (113.0 kB unpacked) | `4498648b7e828281709bf4277a0d55c99c484f8bb6e2ceb6b7fb3780c36ffa11` | ORC `fetch/prod-test/prod-test_j1x_01.tar.zst`; Actions artifact (run 48858337441, orc-data-01; `prod-test_j1x_01.tar.zst.age`, age sha256 `80171621802167fd...`); Box, VCL ORC data (uploaded 2026-12-11T20:32:04Z, prod-test_j1x_01.tar.zst.age sha256 897879bfc5c136ff762572eef11383f40fe3b7f748125d6ebee614e2d4893707); OneDrive (uploaded 2026-12-11T20:32:07Z, prod-test_j1x_01.tar.zst.age sha256 897879bfc5c136ff762572eef11383f40fe3b7f748125d6ebee614e2d4893707); repo (6 small files) |
| `prod-test_j2_01.tar.zst` | j2 | 30 | 38.6 kB (194.1 kB unpacked) | `75a8e9351156eef87acd08a81e8b7a63c611e731d979e35f53c4d99ca3c949db` | ORC `fetch/prod-test/prod-test_j2_01.tar.zst`; Actions artifact (run 48858337441, orc-data-01; `prod-test_j2_01.tar.zst.age`, age sha256 `a70cdc77fcdb15fc...`); Box, VCL ORC data (uploaded 2026-12-11T20:32:10Z, prod-test_j2_01.tar.zst.age sha256 22e4aa8c0922cd4aa7a7da08fb7290527709bd4a8fa7207904a25356bd296678); OneDrive (uploaded 2026-12-11T20:32:13Z, prod-test_j2_01.tar.zst.age sha256 22e4aa8c0922cd4aa7a7da08fb7290527709bd4a8fa7207904a25356bd296678); repo (10 small files) |
| `prod-test_j2_02.tar.zst` | j2 | 6 | 12.8 kB (34.9 kB unpacked) | `bfe0e2d2d8b4d6b9f7e078f2211de672ec7fb81e292f72aeaa44b5cd48408e15` | ORC `fetch/prod-test/prod-test_j2_02.tar.zst`; Actions artifact (run 48858337441, orc-data-01; `prod-test_j2_02.tar.zst.age`, age sha256 `1e5e3afafc92c278...`); Box, VCL ORC data (uploaded 2026-12-11T20:32:15Z, prod-test_j2_02.tar.zst.age sha256 44c6373c72f8855c62b1194a5698c47bbd3eb36bb945052054b82d24da3e3b99); OneDrive (uploaded 2026-12-11T20:32:18Z, prod-test_j2_02.tar.zst.age sha256 44c6373c72f8855c62b1194a5698c47bbd3eb36bb945052054b82d24da3e3b99); repo (2 small files) |
| `prod-test_j3_01.tar.zst` | j3 | 27 | 43.4 kB (180.8 kB unpacked) | `998745c9ce951f151a7d33212c085eea101935872445bb235ad0d3f50626f87f` | ORC `fetch/prod-test/prod-test_j3_01.tar.zst`; Actions artifact (run 48858337441, orc-data-01; `prod-test_j3_01.tar.zst.age`, age sha256 `d98214c46e4a325b...`); Box, VCL ORC data (uploaded 2026-12-11T20:32:21Z, prod-test_j3_01.tar.zst.age sha256 9eb199a29b1897df6282528a72e86b09d52fc1b3b9cb0ce5fdfc7233074768c3); OneDrive (uploaded 2026-12-11T20:32:24Z, prod-test_j3_01.tar.zst.age sha256 9eb199a29b1897df6282528a72e86b09d52fc1b3b9cb0ce5fdfc7233074768c3); repo (10 small files) |
| `prod-test_j3_02.tar.zst` | j3 | 9 | 24.2 kB (65.9 kB unpacked) | `10f1d901fe8c0a08a5a4be3b04487745ef6edc09cd6c606c2d994bf09e2bccb9` | ORC `fetch/prod-test/prod-test_j3_02.tar.zst`; Actions artifact (run 48858337441, orc-data-01; `prod-test_j3_02.tar.zst.age`, age sha256 `a4a2a51fabbcd03f...`); Box, VCL ORC data (uploaded 2026-12-11T20:32:26Z, prod-test_j3_02.tar.zst.age sha256 d79480f68959ac769ec541490ee6f01145415fffa60f979ed3d50491e611dc15); OneDrive (uploaded 2026-12-11T20:32:29Z, prod-test_j3_02.tar.zst.age sha256 d79480f68959ac769ec541490ee6f01145415fffa60f979ed3d50491e611dc15); repo (2 small files) |
| total | | 212 | 540.5 kB | | |

Repo copies: 89 files, 337.2 kB, under `simulation/mlip/orc/results/prod-test/files/`.

Checks failed: 0
