"""Pinned commits every v3 figure reads its numbers from (git show <commit>:<path>).

The source files live on several branches; fetch them before rebuilding:
    git fetch origin main claude/simulation-wave claude/issue-63-20261212-0307 claude/issue-41-20261211-0429
"""
MAIN = "604c598"  # main, 2026-12-12 (ORC sessions per thread, PR 68)
SIM = "299882d"  # PR 42's branch claude/simulation-wave, 2026-12-12 (run 11 prod1 included)
PR65 = "41e91ec"  # PR 65's branch, the narrated status video (revised cut kiKcnP2ZDz8)
PR46 = "5922f58"  # PR 46's branch, the assembly animation (issue 41)
