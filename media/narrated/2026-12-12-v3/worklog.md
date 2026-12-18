# Work log: narrated status v3

Newest at the top. Records work and working decisions, not approvals.

## 2026-12-12: agent run, ping D on PR 70 ([Actions run](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/actions/runs/48982679963))

- **Asked for:** Sterling's ping D on PR 70: narrated status video v3 from pings A (robot cell), B (build
  animations) and C (Doumont figures and the growth close-up), answering his notes on v2. A complete cut within
  about 2.5 hours, then a final with " (final)", both unlisted; script and build scripts in this folder.
- **Changed:** this folder (new). First complete cut [qvVafBbGQEw](https://www.youtube.com/watch?v=qvVafBbGQEw)
  (11:21, built at c694f23, uploaded 15:04 UTC); final [9ttOTTqbNMw](https://www.youtube.com/watch?v=9ttOTTqbNMw)
  (11:27, uploaded 15:22 UTC), whose cards and logs are in [`out/`](out) with `MANIFEST.json`. No MP4 or WAV is
  committed; the uploads' SHA-256 are in the README.
- **Found:**
  - Pings A and B committed no MP4s, and YouTube asks the runner to sign in, so the 20 clips came from the lab's
    channel through the lab Pi's tunnel (exit network: Brigham Young University; one clip at a time, rate-capped).
    The downloaded streams seek to stale frames, so a first test build showed wrong assembly steps; the clips are
    now re-encoded once (`fetch_clips.py`) and every cut was chosen from step titles read by Tesseract and checked
    again in the finished video.
  - Fact-check ([`factcheck.md`](factcheck.md)): HeatWave publishes no hydrogen rating for the 102746 heater;
    Lesker's ConFlat procedure goes around the flange, not in a star (ping B's captions say star); Lu 2012 gives
    0.56 MPa (the figure's 0.50 to 0.60 is the repo's reading of its Fig. 2); the UR12e's payload is 12.5 kg;
    NSF's $1.4M is a threshold for added review, not a cap; no YouTube Help page states that a time in a comment
    becomes a link (third-party guides do).
  - Design inconsistencies, listed in the README for Sterling: ping C's phase 8 draws a "robot fork" in the cell
    (REQ-704, IF-02); ping A's S2 caption says 60 °C at pickup, the cool-down figure 129 °C; three carrier sizes
    (IF-01); the used-arm saving is for a UR10e.
  - Forests a year: 4,000 to 5,600 around the clock on weekdays (200 running days × 20 to 28 runs), 1,200 to
    1,800 with one attended 8 h shift (6 to 9 whole runs a day).
  - Ping C's `baseline_run` figure (the control software on simulated devices) takes 125 min a run, with a 39 min
    heat-up and a 49 min cool-down to 50 °C; the thermal model behind `runs_per_day` gives 52 to 71 min. The
    simulated devices' heating and cooling rates aren't the thermal model's. The video uses the thermal model.
- **Decided (working):**
  - the throughput schedule (24 h on weekdays, 50 weeks, 1 day in 10 maintenance, 1 in 10 faults) is
    agent-proposed and labeled "schedule assumed" on screen; the one-shift case counts whole runs only;
  - the final cut shows ping A's load-lock tray at pickup instead of ping C's phase 8;
  - the example comment's time is taken from the plan, so the example link lands on the moment it asks about;
  - the question cards show only material from the records (counts, the indenter clip, IF-01 sizes, the facility
    requirements); question 5 stays text only, since a roles chart would be guesswork.
- **Unsure / blocked:** pronunciations of MiR ("M I R") and MuJoCo ("Moo Joe Co") follow common use; no official
  source gives them. The upload token can't edit playlists, so the videos aren't in a playlist.
- **Next:** Sterling: watch the final, add both cuts to the playlist, send the email. Then, once IF-02 is settled,
  ping C's phase-8 label and title, and ping B's bolt-order captions and `design/growth/build/ASSEMBLY.md`.
- **Time:** agent about 1.6 h (13:59 to about 15:35 UTC), research to final upload.
