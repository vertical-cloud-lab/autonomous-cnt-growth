"""Tests of the repeatability and target option (twin/repeat_target.py, issue 122). A few seconds.

    python -m pytest twin/tests/test_repeat_target.py -q
"""
import math

import numpy as np
import pytest

from twin import repeat_target as RT
from twin import truth_growth as G
from twin.truth import Truth

REF = dict(T_s=750.0, Fe=2.0, AlOx=10.0, x_C2H4=0.2, s_H2=0.5, f_He=0.0, water=50.0, Q=700.0, T_p=25.0, t_g=10.0)


def _truth_records(n=4, seed=0, rng_seed=1, recipe=REF):
    tr = Truth(seed=seed, noise=dict(area_cm2=0.78))
    rng = np.random.default_rng(rng_seed)
    return [tr.sample(recipe, rng, fidelity="indent") for _ in range(n)]


def _rec(H_final, rho, s_flow=None):
    """A record with three stripes of the given final heights (um) and one density reading."""
    H = np.tile(np.asarray(H_final, float)[:, None], (1, 4))
    r = dict(ok=True, H_um=H, rho_g_cm3=float(rho), sigma={})
    if s_flow is not None:
        r["s_flow_nm"] = float(s_flow)
    return r


def test_default_is_off_and_equals_height_score():
    recs = _truth_records()
    plain = RT.height_score(recs)
    expect = np.mean([np.log(np.clip(r["H_um"][:, -1], 0, None) + 1.0) for r in recs])
    assert plain == pytest.approx(expect)
    assert RT.RepeatTarget().enabled is False
    assert RT.score(recs) == plain
    assert RT.score(recs, RT.RepeatTarget()) == plain
    # off ignores every other setting, even a pore target the truth cannot serve
    off = RT.RepeatTarget(enabled=False, w_repeat=5.0, target_rho_g_cm3=0.01, target_pore_nm=80.0)
    assert RT.score(recs, off) == plain
    assert RT.score(recs[:1], off) == RT.height_score(recs[:1])


def test_enabled_without_penalties_equals_height_score():
    recs = _truth_records()
    on = RT.RepeatTarget(enabled=True, w_repeat=0.0)
    assert RT.score(recs, on) == pytest.approx(RT.height_score(recs))
    on2 = RT.RepeatTarget(enabled=True, repeat_on=())
    assert RT.score(recs, on2) == pytest.approx(RT.height_score(recs))


def test_more_replicate_spread_scores_lower():
    on = RT.RepeatTarget(enabled=True, density_source="weighing", bal_mg=0.003)
    tight = [_rec([300, 300, 300], 0.020), _rec([310, 310, 310], 0.021), _rec([290, 290, 290], 0.019)]
    loose = [_rec([200, 200, 200], 0.012), _rec([400, 400, 400], 0.030), _rec([300, 300, 300], 0.018)]
    assert RT.height_score(tight) > RT.height_score(loose) - 0.2          # similar heights
    d_t, d_l = RT.details(tight, on), RT.details(loose, on)
    assert d_l["cv_H"] > d_t["cv_H"] and d_l["cv_rho"] > d_t["cv_rho"]
    assert d_l["score"] < d_t["score"]
    # the measurement noise is removed: identical readings give a net CV of zero, spread below the noise too
    same = [_rec([300, 300, 300], 0.02)] * 3
    assert RT.details(same, on)["cv_H"] == 0.0


def test_measurement_noise_is_removed_from_the_cv():
    """Replicates that differ only by the camera's own noise have a net height CV near zero, not the raw CV."""
    rng = np.random.default_rng(3)
    on = RT.RepeatTarget(enabled=True, repeat_on=("H",))
    nets, raws = [], []
    for _ in range(400):
        H = 300.0 * np.exp(rng.normal(0, 0.05, (2, 3)))                  # 5 % per stripe, like the edge effect
        d = RT.details([_rec(h, 0.02) for h in H], on)
        nets.append(d["cv_H"])
        raws.append(d["cv_H_raw"])
    assert np.mean(nets) < 0.6 * np.mean(raws)


def test_target_closeness():
    on = RT.RepeatTarget(enabled=True, w_repeat=0.0, target_rho_g_cm3=0.02, bal_mg=0.003)
    on_target = [_rec([300] * 3, 0.020), _rec([300] * 3, 0.020)]
    off_by_15 = [_rec([300] * 3, 0.030), _rec([300] * 3, 0.030)]
    d0, d1 = RT.details(on_target, on), RT.details(off_by_15, on)
    assert d0["rho_log_miss"] == pytest.approx(0.0)
    assert d1["rho_log_miss"] == pytest.approx(math.log(1.5))
    assert d1["pen_target"] == pytest.approx(math.log(1.5) / math.log(1.25))
    assert d0["score"] > d1["score"]
    # symmetric in ln: two thirds of the target costs the same as 1.5 times it
    low = [_rec([300] * 3, 0.02 / 1.5), _rec([300] * 3, 0.02 / 1.5)]
    assert RT.details(low, on)["pen_target"] == pytest.approx(d1["pen_target"])
    # a factor of 3 is past the cap; no forest gives no usable density and the capped penalty too
    far = [_rec([300] * 3, 0.060), _rec([300] * 3, 0.060)]
    assert RT.details(far, on)["pen_target"] == pytest.approx(on.cap)
    none = [_rec([2] * 3, 0.5), _rec([3] * 3, 0.5)]
    assert RT.details(none, on)["pen_target"] == pytest.approx(on.cap)


def test_pore_target_needs_real_droplet_readings():
    recs = _truth_records(n=2)
    pore = RT.RepeatTarget(enabled=True, target_pore_nm=90.0)
    with pytest.raises(NotImplementedError, match="s_flow_nm"):
        RT.score(recs, pore)
    with pytest.raises(NotImplementedError, match="no pore size"):
        RT.score(recs, RT.RepeatTarget(enabled=True, repeat_on=("H", "s_flow")))
    # records that carry the droplet's flow spacing are scored
    good = [_rec([300] * 3, 0.02, s_flow=90.0), _rec([300] * 3, 0.02, s_flow=92.0)]
    bad = [_rec([300] * 3, 0.02, s_flow=60.0), _rec([300] * 3, 0.02, s_flow=130.0)]
    opt = RT.RepeatTarget(enabled=True, target_pore_nm=90.0, repeat_on=("s_flow",))
    dg, db = RT.details(good, opt), RT.details(bad, opt)
    assert dg["s_flow_mean_nm"] == pytest.approx(91.0)
    assert dg["score"] > db["score"]
    with pytest.raises(ValueError):
        RT.score([good[0], _rec([300] * 3, 0.02)], opt)


def test_density_noise_models():
    opt_w = RT.RepeatTarget(enabled=True, bal_mg=0.02)
    # 500 um at 0.0094 g/cm3 (solid fraction 0.006) on the 0.78 cm2 window: the balance gives about 5 %
    sd = RT.density_meas_sd(0.0094, 500.0, opt_w) / 0.0094
    assert 0.04 < sd < 0.08
    # the drop's wetted area: about 0.03 in solid fraction at 500 um and 0.05 at 50 um (droplet error budget)
    assert RT.droplet_phi_sd(500.0) == pytest.approx(0.034, abs=0.004)
    assert RT.droplet_phi_sd(50.0) == pytest.approx(0.052, abs=0.004)
    assert RT.density_meas_sd(0.0094, 500.0, RT.RepeatTarget(density_source="droplet")) > 3 * 0.0094


def test_one_run_cannot_show_repeatability():
    recs = _truth_records(n=1)
    with pytest.raises(ValueError, match="replicate"):
        RT.score(recs, RT.RepeatTarget(enabled=True))
    d = RT.details(recs, RT.RepeatTarget(enabled=True, w_repeat=0.0, target_rho_g_cm3=0.02))
    assert np.isfinite(d["score"])


def test_bad_options_rejected():
    with pytest.raises(ValueError):
        RT.RepeatTarget(density_source="xray")
    with pytest.raises(ValueError):
        RT.RepeatTarget(repeat_on=("modulus",))
    with pytest.raises(ValueError):
        RT.RepeatTarget(target_rho_g_cm3=-1.0)


def test_truth_records_score_end_to_end():
    on = RT.RepeatTarget(enabled=True, target_rho_g_cm3=0.022)
    d = RT.details(_truth_records(n=3), on)
    assert d["n"] == 3 and np.isfinite(d["score"]) and d["score"] < d["plain"]
    assert 0.0 <= d["cv_H"] < 1.0 and np.isfinite(d["rho_mean_g_cm3"])
    assert len(G.NAMES) == 10
