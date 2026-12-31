"""The campaign's per-checkpoint diagnostics (simulation/campaign/campaign.py; code audit, issue 116, 2026-12-31).

    python -m pytest twin/tests/test_campaign_diagnostics.py -q        # about half a minute

``share_runs_forest`` should be the share of tested stripes whose LAST in-situ reading is over 50 um. A stripe keeps
one to four readings (``engine.Dataset.add`` drops those before the first minute), so the last one is not every fourth
row of the height readings: ``campaign.py``'s ``yH[3::4]`` mixes early readings into the share (0.2782 for 0.2891 on
the 98 Sobol runs below). The test is an expected failure until the fix lands. The fix is not in this change because
it alters one field of every campaign row, and with it the row hashes that the GP check at the start of each ORC job
compares (twin/out/checks/gpcheck.json): docs/audits/code-2026-12-31/patches/campaign-share-forest.patch holds the
fix and the tests that go with it, to apply when the reference rows are next remade.
"""
from __future__ import annotations

import sys
import warnings
from pathlib import Path

import numpy as np
import pytest
from scipy.stats import qmc

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "simulation" / "campaign"))
warnings.filterwarnings("ignore")

import campaign as C  # noqa: E402
import virtual_lab as V  # noqa: E402


@pytest.mark.xfail(strict=True, reason="campaign.py reads every fourth height reading, not each stripe's last one "
                                       "(code audit 2026-12-31, finding G); see the module docstring")
def test_a_campaign_row_reports_the_share_of_forests(tmp_path):
    """The field as a campaign writes it, against the lab's own records of the same runs (the Sobol policy's recipes
    and the lab's noise are functions of the seed, so the runs can be made again outside the campaign)."""
    n, seed = 98, 0
    res = C.run("sobol", seed, n, tmp_path / "row.json", checkpoints=[n])
    U = qmc.Sobol(V.D, scramble=True, seed=seed).random(n)
    recs = [r for r in V.Lab(seed=10_000 + seed).run(V.from_unit(U)) if r is not None]
    last = np.array([r["H_obs"][s, -1] for r in recs for s in range(V.N_STRIPES)])
    assert res["checkpoints"][0]["n_runs"] == n
    assert res["checkpoints"][0]["share_runs_forest"] == pytest.approx(float(np.mean(last > 50)), abs=1e-12)
