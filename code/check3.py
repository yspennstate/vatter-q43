"""Exactly j fixed points in Z_t skew Y_r: pole order at primitive (r+1)-th roots."""
import sys, time
from check import comps, inflate, denom, last_nonzero, bound_orders, Z_Y

def counts_j(peg, N, jmax):
    sigma, signs, caps = peg
    tab = [[0] * (N + 1) for _ in range(jmax + 1)]
    for n in range(N + 1):
        S = set(inflate(sigma, signs, l) for l in comps(n, len(sigma)))
        for p in S:
            f = sum(1 for i, v in enumerate(p, 1) if i == v)
            if f <= jmax:
                tab[f][n] += 1
    return tab

t0 = time.time()
ok = True
for (t, r, N) in [(1, 2, 32), (2, 2, 36), (1, 3, 38), (3, 2, 42)]:
    k, m = t + r, r + 1
    tab = counts_j(Z_Y(t, r), N, r)
    for j in range(r + 1):
        o = bound_orders(k)
        full = last_nonzero(tab[j], denom(o))
        D = denom(o)
        o2 = dict(o); o2[m] -= 1
        less = last_nonzero(tab[j], denom(o2))
        passed = full < N - 6 and less >= N - 6
        ok = ok and passed
        print("t %d r %d j %d N %d: bound holds up to %d (deg D %d), one order less nonzero to %d  %s"
              % (t, r, j, N, full, len(D) - 1, less, "PASS" if passed else "FAIL"))
    sys.stdout.flush()
print("ALL PASS" if ok else "SOME FAIL", "elapsed", round(time.time() - t0))
