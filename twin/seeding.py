"""Seed streams and the seed record (INTERFACES.md section 6).

One master seed per replicate. Each stream is a numpy Generator built once, at the start, from
``[master, stream id]`` (and a sub-id for per-mode streams), and never re-seeded during a run, so no seed
switches mid-replay. Compared arms share master seeds (common random numbers): the facility, failure and
readiness streams then give every policy the same breakdowns, as byu-vcl's twin does (its Facility seeds
breakdowns from 30_000 + seed and its other draws from 40_000 + seed).

Twin child 5 (reproducibility) may extend this module; the stream ids are part of the interface and must
not change.
"""
from __future__ import annotations

import platform
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from twin import INTERFACES_VERSION

STREAM = dict(facility=1, failures=2, readiness=3, truth=4, policy=5, supply=6, torch=7)


def stream(master: int, name: str, *sub: int) -> np.random.Generator:
    return np.random.default_rng([int(master), STREAM[name], *[int(s) for s in sub]])


def _version(mod):
    try:
        m = __import__(mod)
        return getattr(m, "__version__", "?")
    except Exception:
        return None


def _commit() -> str | None:
    try:
        root = Path(__file__).resolve().parents[1]
        return subprocess.run(["git", "-C", str(root), "rev-parse", "--short=7", "HEAD"], capture_output=True,
                              text=True, timeout=10).stdout.strip() or None
    except Exception:
        return None


@dataclass
class Streams:
    """All of a replicate's generators, made once."""
    master: int
    rngs: dict = field(default_factory=dict)

    def __post_init__(self):
        for k in STREAM:
            self.rngs[k] = stream(self.master, k)

    def __getitem__(self, k) -> np.random.Generator:
        return self.rngs[k]

    def sub(self, name: str, i: int) -> np.random.Generator:
        """A per-item stream (e.g. one per failure mode), made on first use and kept."""
        key = f"{name}:{i}"
        if key not in self.rngs:
            self.rngs[key] = stream(self.master, name, i)
        return self.rngs[key]

    def fit_seed(self) -> int:
        """The next per-fit torch seed, drawn in order from the torch stream (use it inside
        ``torch.random.fork_rng()`` with ``torch.manual_seed``)."""
        return int(self.rngs["torch"].integers(2 ** 31 - 1))


def seed_record(master: int, extra: dict | None = None) -> dict:
    rec = dict(master=int(master), streams=dict(STREAM), numpy=np.__version__, torch=_version("torch"),
               botorch=_version("botorch"), simpy=_version("simpy"), python=platform.python_version(),
               commit=_commit(), interfaces=INTERFACES_VERSION,
               rule="np.random.default_rng([master, stream id, sub id...]); made once, never re-seeded")
    if extra:
        rec.update(extra)
    return rec
