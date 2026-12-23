"""Every exact-GP arm, 30 decisions on the stub lab (fast settings), hashed: proposals as exact floats and each
fit's hyperparameters. Run once on the pre-fix tree and once on the fixed tree; the hashes must agree.

    PYTHONHASHSEED=0 python twin/out/checks/memory/stubcmp.py REPO
"""
import hashlib, json, os, sys, warnings
REPO = sys.argv[1]
sys.path.insert(0, REPO); os.chdir(REPO)
from twin import repro as R  # noqa: E402
R.apply()
import numpy as np, torch  # noqa: E402
warnings.filterwarnings("ignore")
torch.set_num_threads(1)
from twin import policies as P, policy_loop as L  # noqa: E402
ARMS = ("qnipv", "qlognei", "ucb", "nipv_then_lognei", "mf_qnipv", "pigp_qlognei", "hybrid_ucb")
out = {}
for arm in ARMS:
    pol = P.make(arm, 0, fast=True)
    lab = L.LABS["stub"](0)
    hist, h = [], hashlib.sha256()
    for _ in range(30):
        props = pol.propose(hist, dict(n=2, fidelities=["insitu", "indent"]))
        if not props:
            continue
        recs = lab.run(np.array([p["recipe"] for p in props]), indent=np.array([p["indent"] for p in props]))
        for p, r in zip(props, recs):
            hist.append(dict(u=p["u"], rec=r))
            h.update(np.asarray(p["u"], float).tobytes())
    sur = getattr(pol, "two", None) or getattr(pol, "sur", None)
    model = getattr(sur, "model", None)
    if model is not None:
        for k, v in sorted(model.state_dict().items()):
            h.update(k.encode()); h.update(v.detach().double().numpy().tobytes())
    out[arm] = h.hexdigest()[:16]
print(json.dumps(out))
