# Reactor options B and C (issue 84, child 1): work in progress

Rob's comment on the v4 video at 2:14 ("cold wall reactors are pretty tricky compared to hot wall furnaces")
and the cold- versus hot-wall study (`research/edison/2026-12-15-cold-vs-hot-wall/README.md`) recommend
**option C**, a hot-wall tube with in-situ imaging and automated transfer, as the baseline for the first build,
and **option B**, today's cell heated from both sides, as the challenger. This folder develops both to the
depth of today's cell. [`params.yaml`](params.yaml) holds the numbers the CAD, the heat-flow cases, the loading
check and the cycle-time model share. Everything here is agent-proposed; DEC-301 stays with Rob and Sterling.
