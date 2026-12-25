"""Runs leave a policy's pending set (issue 72, 2026-12-25).

``Policy.inflight()`` used to match each proposal with the history by recipe; the history carries the measured film,
so almost no run ever left the pending set. Now every request carries a ``req_id``, and a run leaves the set when a
result with its id lands (a fault included), when the facility stops listing it in ``budget["open_requests"]``
(dropped before it started), or, with no such list, after ``PENDING_TTL_H`` hours with no word. These tests cover a
run that aborts on a fault, one snapped to another lot, one dropped before it starts and one that never reports back,
then child 1's facility end to end. The old matching stays selectable (``pending_match="recipe"``) and is shown to
keep the runs the new one clears.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pytest  # noqa: E402

from twin import policies as P  # noqa: E402
from twin import surrogates as S  # noqa: E402

LOTS = [dict(lot="L1", Fe=1.0, AlOx=10.0, n_hotel=5), dict(lot="L2", Fe=3.0, AlOx=30.0, n_hotel=5)]


def _budget(n, t, open_ids=None, lots=LOTS):
    b = dict(n=n, t_now_h=t, coupon_route="cleanroom", catalyst_lots=lots, fidelities=["insitu", "indent"])
    if open_ids is not None:
        b["open_requests"] = list(open_ids)
    return b


def _result(req, lot=None, film_noise=0.0, ok=True, rng=None):
    """A facility Result for request ``req``: the recipe snapped to ``lot`` (default: the request's own film), the
    film measured with ``film_noise`` nm of error, the obs a fault's (ok False) or three final heights."""
    x = np.asarray(req["recipe"], float).copy()
    if lot is not None:
        x[S.I_FE], x[S.I_AL] = lot["Fe"], lot["AlOx"]
    r = rng or np.random.default_rng(0)
    film = dict(Fe_nm=float(x[S.I_FE] + r.normal(0, film_noise)), AlOx_nm=float(x[S.I_AL] + r.normal(0, film_noise)))
    obs = dict(ok=False) if not ok else dict(ok=True, t_read_min=[x[S.I_TG]], H_um=[[50.0], [60.0], [55.0]])
    return dict(run_id=0, request=req, recipe_nominal=x, recipe_actual=x, snapped=lot is not None,
                film_measured=film if ok else None, obs=obs)


def _pol(match="id", seed=0):
    return P.make("random", seed=seed, pending_match=match)


def test_requests_carry_ids_and_join_the_pending_set():
    pol = _pol()
    reqs = pol.propose([], _budget(4, 10.0))
    assert len({r["req_id"] for r in reqs}) == 4
    assert len(pol.inflight()) == 4
    assert pol.pending_log["issued"] == 4


def test_a_fault_clears_its_request():
    pol = _pol()
    reqs = pol.propose([], _budget(3, 10.0))
    hist = [_result(reqs[0], ok=False)]
    pol.propose(hist, _budget(0, 11.0))
    assert len(pol.inflight()) == 2
    assert pol.pending_log["faulted"] == 1


@pytest.mark.parametrize("match,left", [("id", 0), ("recipe", 3)])
def test_runs_snapped_to_another_lot_or_measured_off_clear_by_id(match, left):
    """The old matching keeps a run whose film was snapped to another lot, or measured a little off; the id clears it."""
    pol = _pol(match)
    reqs = pol.propose([], _budget(3, 10.0))
    hist = [_result(reqs[0], lot=LOTS[1] if reqs[0]["x"]["Fe"] < 2 else LOTS[0]),      # snapped to the other lot
            _result(reqs[1], film_noise=0.05),                                          # film measured off
            _result(reqs[2], lot=LOTS[1] if reqs[2]["x"]["Fe"] < 2 else LOTS[0], film_noise=0.05)]
    pol.propose(hist, _budget(0, 12.0))
    assert len(pol.inflight()) == left


def test_a_request_the_facility_drops_before_it_starts_is_cleared():
    pol = _pol()
    reqs = pol.propose([], _budget(4, 10.0))
    kept = [r["req_id"] for r in reqs[:2]]                     # the facility took two and dropped two
    pol.propose([], _budget(0, 10.5, open_ids=kept))
    assert sorted(r["req_id"] for r in reqs[:2]) == sorted(pol._req_open)
    assert pol.pending_log["dropped"] == 2


def test_a_request_that_never_reports_back_expires():
    pol = _pol()
    pol.propose([], _budget(2, 10.0))
    pol.propose([], _budget(0, 10.0 + P.PENDING_TTL_H - 1.0))  # no open list: still waiting
    assert len(pol.inflight()) == 2
    pol.propose([], _budget(0, 10.0 + P.PENDING_TTL_H + 1.0))
    assert len(pol.inflight()) == 0
    assert pol.pending_log["expired"] == 2


def test_with_no_clock_requests_expire_after_decisions():
    pol = _pol()
    pol.propose([], 2)
    for _ in range(P.PENDING_TTL_DECISIONS + 2):
        pol.propose([], 1)
    assert pol.pending_log["expired"] >= 2


def test_loop_entries_without_ids_still_clear_by_recipe():
    pol = _pol()
    reqs = pol.propose([], 2)
    hist = [dict(u=r["u"], rec=None) for r in reqs]          # a loop that does not carry req_id
    pol.propose(hist, 0)
    assert len(pol.inflight()) == 0
    assert pol.pending_log["by_recipe"] == 2


def test_the_old_matching_is_unchanged():
    """pending_match="recipe" hands out no ids and matches as before (the same unit designs, the same pending set)."""
    a, b = _pol("recipe", 3), _pol("id", 3)
    ra, rb = a.propose([], _budget(5, 10.0)), b.propose([], _budget(5, 10.0))
    assert all("req_id" not in r for r in ra)
    assert np.array_equal(np.array([r["u"] for r in ra]), np.array([r["u"] for r in rb]))
    hist = [dict(u=r["u"], rec=None) for r in ra[:2]]
    a.propose(hist, _budget(0, 11.0))
    assert len(a.inflight()) == 3


class _Probe(P.Random):
    """The random policy, recording its pending set against the facility's open requests at every ask, and asking
    for ``extra`` more requests than the facility has room for (the facility drops them before they start)."""

    def __init__(self, *a, extra=0, strip_open=False, **k):
        super().__init__(*a, **k)
        self.extra, self.strip_open, self.checks = extra, strip_open, []

    def propose(self, history, budget, rng=None):
        if isinstance(budget, dict):
            budget = dict(budget, n=budget["n"] + self.extra)
            self._open_now = set(budget.get("open_requests") or [])
            if self.strip_open:
                budget.pop("open_requests", None)
        return super().propose(history, budget, rng)

    def _note_history(self, history, budget=None):
        super()._note_history(history, budget)
        if isinstance(budget, dict) and "t_now_h" in budget:
            self.checks.append((len(self.inflight()), len(self._open_now),
                                set(self._req_open) if self.pending_match == "id" else None, set(self._open_now)))


@pytest.mark.parametrize("extra,strip", [(0, False), (2, False), (0, True)])
def test_facility_pending_set_matches_what_the_facility_holds(extra, strip):
    """Child 1's facility, 160 days: at every ask the pending set is exactly the facility's open requests (or, with
    the open list hidden, the open requests plus those dropped in the last PENDING_TTL_H hours)."""
    from twin.campaign import run_one
    pol = _Probe(seed=1, name="random", extra=extra, strip_open=strip)
    s, f = run_one("proposed", pol, seed=11, years=160 / 365.25)
    assert len(f.history) > 300 and len(pol.checks) > 100
    if not strip:
        assert all(ids == open_ for _, _, ids, open_ in pol.checks)
    else:
        assert all(open_ <= ids for _, _, ids, open_ in pol.checks)
    assert max(n for n, *_ in pol.checks) <= max(no for _, no, *_ in pol.checks) + (40 if extra or strip else 0)
    if extra:
        assert pol.pending_log["dropped"] > 0
    assert f.open_req.keys() <= set(pol._req_open) | {None}


def test_facility_old_matching_keeps_landed_runs():
    """The fault itself, in child 1's facility: with the old matching the pending set grows with every measured film."""
    from twin.campaign import run_one
    pol = _Probe(seed=1, name="random", pending_match="recipe")
    run_one("proposed", pol, seed=11, years=160 / 365.25)
    late = pol.checks[-1]
    assert late[0] > 10 * max(1, late[1])
