"""Tests of the CNT twin's truth (child 2): INTERFACES v0.2 observations, the hidden-truth rules (byu-vcl's pattern:
policies see what the instruments report and nothing of the truth), seeds, calibration anchors and the oracle.

    python -m pytest twin/tests/test_truth.py -q
"""
from __future__ import annotations

import ast
import copy
import json
import pickle
import random
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from twin import noise as NZ  # noqa: E402
from twin import physics as ph  # noqa: E402
from twin import truth as T  # noqa: E402
from twin import truth_growth as G  # noqa: E402

TWIN = ROOT / "twin"
FIDELITIES = ("insitu", "final", "indent", "indent_cyclic", "sem")
SHAPES = dict(ok=(), t_read_min=(4,), H_um=(3, 4), terminated=(3,), t_term_min=(3,), rho_g_cm3=(), E_MPa=(3,),
              R_recovery=(3,), cyc_retention=(3,), S_align=(3,), d_o_nm=(3,))
PROPERTY_FIELDS = ("rho_g_cm3", "E_MPa", "R_recovery", "cyc_retention", "S_align", "d_o_nm")
NOISE_KEYS = ("dT", "dW", "dW_abs", "dQ", "dTp", "run_lv", "run_lt", "run_ln", "str_lv", "str_lt", "str_ln",
              "lt_cliff", "cam_um", "cam_rel", "cam_scale", "cam_edge", "opt_um", "opt_rel", "bal_mg", "E_inst",
              "E_local", "F_noise_N", "z_noise_um", "E_shear", "R_meas", "R_depth_um", "cyc_meas", "sem_S", "sem_d",
              "t_term_min")
# the truth's modules: no policy or surrogate may import them
TRUTH_MODULES = {"twin.truth", "twin.truth_growth", "twin.truth_mech", "twin.oracle", "twin.calibrate_truth",
                 "twin.noise", "truth", "truth_growth", "truth_mech", "oracle", "calibrate_truth"}
TRUTH_CALLS = {"expected", "expected_batch", "fault_prob", "GrowthTruth", "MechTruth", "Truth", "true_max"}


def recipe(tg=10.0, fe=1.5, **kw):
    """BYU's hot-wall recipe with a 1.5 nm middle stripe (all three stripes grow a testable forest)."""
    x = G.byu_baseline()[0].copy()
    x[G.I_TG], x[G.I_FE] = tg, fe
    for k, v in kw.items():
        x[G.NAMES.index(k)] = v
    return x


@pytest.fixture(scope="module")
def truth():
    return T.Truth(0)


# ------------------------------------------------------------------ INTERFACES v0.2
def test_version_pin():
    assert T.INTERFACES == "0.2" and T.Truth.INTERFACES == "0.2"
    try:
        from twin import INTERFACES_VERSION
    except ImportError:
        pytest.skip("child 1's twin/__init__.py is not on this branch")
    assert INTERFACES_VERSION == T.INTERFACES


@pytest.mark.parametrize("fid", FIDELITIES)
def test_observation_fields_follow_interfaces(truth, fid):
    o = truth.sample(recipe(), np.random.default_rng(1), fid)
    assert set(o) == set(SHAPES) | {"sigma"}
    for k, shape in SHAPES.items():
        assert np.shape(o[k]) == shape, k
    assert o["ok"] is True
    measured = NZ.MEASURED[fid]
    assert set(o["sigma"]) == measured - {"terminated"}                 # a yes/no reading has no 1 sigma
    for k in PROPERTY_FIELDS:
        v = np.asarray(o[k], float)
        assert np.all(np.isfinite(v)) if k in measured else np.all(np.isnan(v)), (fid, k)
    H = o["H_um"]
    if fid == "final":
        assert np.all(np.isnan(H[:, :3])) and np.all(np.isfinite(H[:, 3]))
    else:
        assert np.all(np.isfinite(H)) and np.all(H >= 0)
    np.testing.assert_allclose(o["t_read_min"], [2.5, 5.0, 7.5, 10.0])
    for k, s in o["sigma"].items():
        s = np.asarray(s, float)
        assert np.shape(s) == np.shape(o[k]), k
        assert np.all(s[np.isfinite(s)] > 0), k


def test_modulus_is_nan_on_stripes_too_short_to_punch(truth):
    x = recipe(tg=1.0, fe=0.45, T_s=660.0)                      # a minute at 660 C: short stubs
    o = truth.sample(x, np.random.default_rng(2), "indent")
    short = truth.expected(x)["H"] < T.MIN_INDENT_UM
    assert short
    assert np.isnan(o["E_MPa"][1]) and np.isnan(o["R_recovery"][1])


def test_expected_has_the_scoring_targets(truth):
    e = truth.expected(recipe())
    for k in ("logH", "H", "logrho", "logE", "R", "S", "d_o", "cyc_retention", "perf"):
        assert np.isfinite(e[k]), k
    assert abs(e["logH"] - np.log(e["H"] + 1.0)) < 1e-12
    eb = truth.expected_batch(np.stack([recipe(), recipe(tg=20.0)]))
    assert eb["H"].shape == (2,) and eb["H"][1] > eb["H"][0]


def test_fault_prob_is_small_except_for_tar(truth):
    assert truth.fault_prob(recipe()) < 1e-3
    tarry = recipe(T_p=1000.0, Q=200.0, x_C2H4=0.5)
    assert 0.1 < truth.fault_prob(tarry) <= 0.25


# ------------------------------------------------------------------ the hidden-truth rules
def _leaves(obj, path="obs"):
    if isinstance(obj, dict):
        for k, v in obj.items():
            assert isinstance(k, str), path
            yield from _leaves(v, f"{path}.{k}")
    else:
        yield path, obj


def test_observations_carry_plain_data_only(truth):
    """No object, function or private state rides along with an observation (a policy holding the history could
    otherwise reach the truth through it)."""
    for fid in FIDELITIES:
        o = truth.sample(recipe(), np.random.default_rng(3), fid)
        for path, v in _leaves(o):
            if isinstance(v, np.ndarray):
                assert v.dtype.kind in "fb", (path, v.dtype)
            else:
                assert isinstance(v, (bool, float, int, np.floating, np.bool_)), (path, type(v))
        blob = pickle.dumps(o)
        for word in (b"twin.truth", b"GrowthTruth", b"MechTruth", b"RandomField", b"CouponMap", b"tau_v", b"rho0"):
            assert word not in blob, word


class _Trap:
    def __getattr__(self, name):
        raise AssertionError(f"a policy reached the truth ({name})")

    def __call__(self, *a, **k):
        raise AssertionError("a policy called the truth")


def test_a_policy_can_work_from_observations_with_the_truth_booby_trapped():
    """byu-vcl's pattern: once a run has landed, everything a policy needs is in the record; with the truth's
    internals replaced by traps that raise, deciding from the record still works."""
    tr = T.Truth(1)
    history = [dict(recipe_nominal=recipe(tg=t), obs=tr.sample(recipe(tg=t), np.random.default_rng(i), "indent"))
               for i, t in enumerate((5.0, 10.0, 20.0))]
    saved = {k: getattr(tr, k) for k in ("_Truth__growth", "_Truth__mech")}
    try:
        for k in saved:
            setattr(tr, k, _Trap())
        with pytest.raises(AssertionError):
            tr.expected(recipe())                                   # the trap is armed
        h = copy.deepcopy(pickle.loads(pickle.dumps(history)))     # a policy's own copy
        best = max(h, key=lambda r: np.nanmean(r["obs"]["H_um"][:, -1]))
        y = np.array([np.nanmean(r["obs"]["E_MPa"]) for r in h])
        assert best["recipe_nominal"][G.I_TG] == 20.0 and np.all(np.isfinite(y))
    finally:
        for k, v in saved.items():
            setattr(tr, k, v)


def _policy_files():
    pats = ("policies*.py", "policy*.py", "surrogates*.py", "acquisition*.py")
    files = sorted({p for pat in pats for p in TWIN.glob(pat)})
    return [p for p in files if p.name != "policy_loop.py"]       # the loop is the evaluator: it may see the truth


def _violations(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(), filename=str(path))
    bad = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            bad += [f"import {a.name}" for a in node.names if a.name in TRUTH_MODULES]
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            names = {f"{mod}.{a.name}" if mod else a.name for a in node.names}
            if mod in TRUTH_MODULES or names & TRUTH_MODULES:
                bad.append(f"from {mod} import ...")
        elif isinstance(node, ast.Attribute) and node.attr in TRUTH_CALLS | {"_Truth__growth", "_Truth__mech"}:
            bad.append(f".{node.attr} (line {node.lineno})")
        elif isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Constant) and node.slice.value == "recipe_actual":
            bad.append(f"['recipe_actual'] (line {node.lineno})")
        elif (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "get"
              and node.args and isinstance(node.args[0], ast.Constant) and node.args[0].value == "recipe_actual"):
            bad.append(f".get('recipe_actual') (line {node.lineno})")
        elif isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value.endswith("oracle.json"):
            bad.append(f"oracle.json (line {node.lineno})")
    return bad


def test_policies_never_import_or_call_the_truth():
    """Static check over every policy and surrogate module in twin/ (child 4's, once merged): no import of the
    truth's modules, no call of expected(), no read of recipe_actual or of the oracle file."""
    files = _policy_files()
    if not files:
        pytest.skip("no policy modules on this branch yet (child 4's twin/policies.py and twin/surrogates.py)")
    report = {p.name: _violations(p) for p in files}
    assert not any(report.values()), report


def test_the_static_check_catches_a_leak(tmp_path):
    leak = tmp_path / "policies_leak.py"
    leak.write_text("from twin import truth_growth\nimport twin.oracle\n"
                    "def propose(h, t):\n    return [r['recipe_actual'] for r in h] + [t.expected(h[0])]\n")
    assert len(_violations(leak)) >= 4


# ------------------------------------------------------------------ seeds and reproducibility
def test_the_truth_depends_only_on_its_seed():
    """byu-vcl's 'campaigns keep their own truths': two campaigns with the same seed share the landscape, another
    campaign's runs cannot change it, and the seed moves the hidden fields."""
    X = G.from_unit(np.random.default_rng(5).random((64, G.D)))
    a, b, c = T.Truth(3), T.Truth(3), T.Truth(4)
    ea = a.expected_batch(X)["H"]
    rng = np.random.default_rng(6)
    for _ in range(25):
        b.sample(X[rng.integers(64)], rng, "sem")
    np.testing.assert_array_equal(ea, b.expected_batch(X)["H"])
    np.testing.assert_array_equal(ea, a.expected_batch(X)["H"])
    assert np.max(np.abs(np.log(ea + 1) - np.log(c.expected_batch(X)["H"] + 1))) > 0.01


def test_samples_are_reproducible_and_leave_global_rngs_alone(truth):
    np.random.seed(123)
    random.seed(123)
    g0, p0 = np.random.get_state()[1].copy(), random.getstate()
    o1 = truth.sample(recipe(), np.random.default_rng(42), "sem")
    o2 = truth.sample(recipe(), np.random.default_rng(42), "sem")
    o3 = truth.sample(recipe(), np.random.default_rng(43), "sem")
    np.testing.assert_array_equal(np.random.get_state()[1], g0)
    assert random.getstate() == p0
    for k in SHAPES:
        np.testing.assert_array_equal(np.asarray(o1[k], float), np.asarray(o2[k], float))
    assert not np.allclose(o1["H_um"], o3["H_um"])


def test_the_film_is_not_drawn_again():
    """The facility draws the deposited film; the truth takes Fe and Al2O3 as given (INTERFACES section 2)."""
    x = recipe(fe=2.2, AlOx=17.0)
    xp = NZ.perturb_inputs(x, np.random.default_rng(0))
    assert xp[G.I_FE] == x[G.I_FE] and xp[G.I_AL] == x[G.I_AL]
    tr = T.Truth(2, noise={k: 0.0 for k in NOISE_KEYS})
    o = tr.sample(x, np.random.default_rng(9), "indent")
    e = tr.expected(x)
    assert o["H_um"][1, -1] == pytest.approx(e["H"], rel=1e-9)
    assert o["E_MPa"][1] == pytest.approx(e["E"], rel=1e-9)
    assert o["R_recovery"][1] == pytest.approx(e["R"], rel=1e-9)


# ------------------------------------------------------------------ noise: heteroscedastic, per output and fidelity
def test_in_situ_heights_are_noisier_than_the_final_optical_height(truth):
    x = recipe()
    s_in = truth.sample(x, np.random.default_rng(4), "insitu")["sigma"]["H_um"][:, -1]
    s_fin = truth.sample(x, np.random.default_rng(4), "final")["sigma"]["H_um"][:, -1]
    assert np.all(s_in > s_fin)


def test_sigmas_are_heteroscedastic():
    n = dict(NZ.NOISE)
    H = np.array([10.0, 100.0, 1000.0])
    s = NZ.camera_sigma(H, n)
    assert np.all(np.diff(s) > 0) and s[0] / H[0] > s[2] / H[2]           # absolute up, relative down
    sE = NZ.modulus_rel_sigma(np.array([5.0, 5.0]), np.array([25.0, 1000.0]), 0.25, 0.0, n)
    assert sE[0] > sE[1]                                                 # a short forest gives a noisy modulus
    sS = NZ.modulus_rel_sigma(5.0, 1000.0, 0.25, np.array([0.0, 0.9]), n)
    assert sS[1] > sS[0]                                                 # shear-dominated punch: inversion error
    sR = NZ.recovery_sigma(np.array([25.0, 1000.0]), 0.3, n)
    assert sR[0] > sR[1]


def test_run_scatter_matches_oliver_2013():
    """Oliver 2013's standard recipe, 26 to 29 repeats: 15 % height CV and 23 % density CV."""
    from twin.calibrate_truth import noise_stats, oliver2013_recipe
    st = noise_stats(T.Truth(0), oliver2013_recipe(), n_mc=300, seed=11)
    assert 0.11 < st["cv_H"] < 0.19
    assert 0.17 < st["cv_rho"] < 0.30


# ------------------------------------------------------------------ calibration and physics
def test_calibrated_parameters_load_and_stay_in_bounds():
    from twin import calibrate_truth as C
    d = json.loads((TWIN / "data" / "truth_growth_params.json").read_text())
    for k in C.FIT:
        assert k in d["params"], k
        lo, hi = C.BOUNDS.get(k, (-np.inf, np.inf))
        assert lo <= d["params"][k] <= hi, k
    assert d["chi2_reduced"] < 3.0
    m = json.loads((TWIN / "data" / "truth_mech_params.json").read_text())
    assert set(m["fitted"]) <= set(m["params"])
    nz = json.loads((TWIN / "data" / "truth_noise_params.json").read_text())
    assert abs(nz["achieved"]["cv_H"] - nz["target"]["cv_H"]) < 0.01


def test_anchors_at_byu_baseline():
    e = T.Truth(0).expected(G.byu_baseline()[0])
    assert 10.0 < e["v0"] < 40.0                                         # um/min, BYU's hot-wall rate class
    assert 0.02 < e["rho"] < 0.08                                        # g/cm^3
    assert 5.0 < e["E"] < 60.0 and 0.3 < e["R"] < 0.9


def test_physics_closed_forms():
    errs = ph.test_closed_forms()
    vals = errs.values() if isinstance(errs, dict) else np.atleast_1d(errs)
    assert all(abs(float(v)) < 1e-6 for v in vals)


def test_coupon_map_hook():
    m = G.CouponMap.load(case="no-such-case")
    assert np.allclose(m.offsets_K, 0.0)                                 # the hook: no map, no offsets


# ------------------------------------------------------------------ the oracle
def test_oracle_search_beats_its_own_sobol_points():
    from twin import oracle as O
    tr = T.Truth(1)
    r = O.search(tr, "H", seed=5, n_sobol=1024, n_starts=2)
    assert r["max"] >= r["sobol"]["best"]
    assert tr.expected(np.array([r["x_star"][n] for n in G.NAMES]))["H"] == pytest.approx(r["max"], rel=1e-9)


def test_oracle_file_matches_the_truth():
    from twin import oracle as O
    if not O.OUT.exists():
        pytest.skip("run python -m twin.oracle first")
    d = O.load()
    tr = T.Truth(0)
    U = np.random.default_rng(8).random((4096, G.D))
    eb = tr.expected_batch(G.from_unit(U))
    for obj in ("H", "perf"):
        r = d["seeds"]["0"][obj]
        x = np.array([r["x_star"][n] for n in G.NAMES])
        assert tr.expected(x)[obj] == pytest.approx(r["max"], rel=1e-6), obj
        assert r["max"] >= eb[obj].max(), obj
        assert r["within"]["1pct"] == pytest.approx(0.99 * r["max"])
    assert len(d["seeds"]) >= 12
    c = O.campaign_true_max(0)
    assert c["H_max_um"] == d["seeds"]["0"]["H"]["max"] and set(c["x_star"]) == set(G.NAMES)
