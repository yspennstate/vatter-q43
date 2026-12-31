"""Exactly J = r + c fixed points in the class of iota_a (+) (Z_t skew Y_r), a <= c."""
import sys, time
from check import comps, inflate, denom, last_nonzero, bound_orders, Z_Y

def table(peg, N):
    sigma, signs, caps = peg
    return [set(inflate(sigma, signs, l) for l in comps(n, len(sigma))) for n in range(N + 1)]

t0 = time.time()
ok = True
for (t, r, c, N) in [(1, 2, 1, 32), (1, 2, 3, 34), (2, 2, 1, 36), (2, 2, 2, 36), (1, 3, 1, 38), (1, 3, 2, 38)]:
    k, m, J = t + r, r + 1, r + c
    base = table(Z_Y(t, r), N)
    tab = [0] * (N + 1)
    for n in range(N + 1):
        S = set()
        for a in range(min(c, n) + 1):
            head = tuple(range(1, a + 1))
            S.update(head + tuple(v + a for v in p) for p in base[n - a])
        tab[n] = sum(1 for p in S if sum(1 for i, v in enumerate(p, 1) if i == v) == J)
    o = bound_orders(k)
    D = denom(o)
    full = last_nonzero(tab, D)
    o2 = dict(o); o2[m] -= 1
    less = last_nonzero(tab, denom(o2))
    passed = full < N - 6 and less >= N - 6
    ok = ok and passed
    print("t %d r %d J %d N %d: bound holds up to %d (deg D %d), one order less nonzero to %d  %s"
          % (t, r, J, N, full, len(D) - 1, less, "PASS" if passed else "FAIL"))
    sys.stdout.flush()
print("ALL PASS" if ok else "SOME FAIL", "elapsed", round(time.time() - t0))
