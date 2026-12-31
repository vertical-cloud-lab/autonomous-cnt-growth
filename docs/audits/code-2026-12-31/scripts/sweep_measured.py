"""engine.LeaderSweep(center="measured") is documented to move each input of its center to the tallest measured level
once that input's sweep is back ("as one factor at a time does").  A noise-free separable test: y = -sum (u - 0.8)^2,
the leader fixed at 0.2 everywhere.  After one full pass (10 inputs x 11 levels) every center should be at 0.8.
The sweep's runs are a share of each decision, so a sweep usually ends in the middle of a decision's rows; the rows
come back together (standin.run_arm calls sweep.update(Ub[-sweep_rows:], ymid[-sweep_rows:]) once a decision)."""
from common import *
f = lambda U: -((np.atleast_2d(U) - 0.8) ** 2).sum(1)
lead = np.full(V.D, 0.2)
print("rows a decision | inputs whose center moved after one full pass (110 rows) | centers")
for n in (11, 2, 4, 14, 28):                       # 11: a sweep a decision; 2, 4, 14, 28: a quarter of 7, 16, 56, 112
    sw = E.LeaderSweep(list(range(V.D)), levels=11, span=0.25, shrink=0.6, center="measured", first="full")
    done = 0
    while done < 110:
        U = sw.take(n, lead); sw.update(U, f(U)); done += n
    c = np.array(sw.c)
    print(f"{n:15d} | {int((np.abs(c - 0.8) < 1e-9).sum()):2d} of 10 | {np.round(c, 2).tolist()}")
