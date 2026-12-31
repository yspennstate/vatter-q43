"""Brute-force checks of the pole-order bound, sharpness and constructions."""
import random, itertools, sys, time

def comps(n, k):
    if k == 0:
        if n == 0:
            yield ()
        return
    if k == 1:
        yield (n,)
        return
    for a in range(n + 1):
        for rest in comps(n - a, k - 1):
            yield (a,) + rest

def inflate(sigma, signs, lens):
    # values: blocks ranked by sigma
    order = sorted(range(len(sigma)), key=lambda i: sigma[i])
    base = [0] * len(sigma)
    s = 0
    for i in order:
        base[i] = s
        s += lens[i]
    out = []
    for i, L in enumerate(lens):
        if signs[i] > 0:
            out.extend(range(base[i] + 1, base[i] + L + 1))
        else:
            out.extend(range(base[i] + L, base[i], -1))
    return bytes(out)

def is_der(p):
    for i, v in enumerate(p, 1):
        if i == v:
            return False
    return True

def counts(pegs, N):
    c, a = [], []
    for n in range(N + 1):
        S = set()
        for sigma, signs, caps in pegs:
            for l in comps(n, len(sigma)):
                if any(cp is not None and x > cp for x, cp in zip(l, caps)):
                    continue
                S.add(inflate(sigma, signs, l))
        c.append(len(S))
        a.append(sum(1 for p in S if is_der(p)))
    return c, a

def pmul(p, q):
    r = [0] * (len(p) + len(q) - 1)
    for i, x in enumerate(p):
        for j, y in enumerate(q):
            r[i + j] += x * y
    return r

PHI = {1: [-1, 1], 2: [1, 1], 3: [1, 1, 1], 4: [1, 0, 1], 5: [1, 1, 1, 1, 1], 6: [1, -1, 1]}

def denom(orders):
    D = [1]
    for m, e in orders.items():
        for _ in range(max(0, e)):
            D = pmul(D, PHI[m])
    return D

def last_nonzero(a, D):
    N = len(a) - 1
    prod = [sum(D[j] * a[n - j] for j in range(len(D)) if j <= n) for n in range(N + 1)]
    nz = [n for n, v in enumerate(prod) if v]
    return nz[-1] if nz else -1

def bound_orders(k):
    o = {1: k, 2: k}
    for m in range(3, 7):
        o[m] = max(0, k - m + 1)
    return o

def Z_Y(t, r):
    # I skew-sum (t times), skew-summed with D direct-sum (r times)
    k = t + r
    sigma = []
    for i in range(t):
        sigma.append(k - i)
    for j in range(r):
        sigma.append(j + 1)
    signs = [1] * t + [-1] * r
    return (tuple(sigma), tuple(signs), (None,) * k)

if __name__ == "__main__":
    t0 = time.time()
    print("== sharpness Z_t - Y_r")
    for (t, r, N) in [(1, 2, 30), (2, 2, 34), (1, 3, 36), (3, 2, 36), (2, 3, 38)]:
        k = t + r
        m = r + 1
        c, a = counts([Z_Y(t, r)], N)
        o = bound_orders(k)
        full = last_nonzero(a, denom(o))
        o2 = dict(o); o2[m] -= 1
        less = last_nonzero(a, denom(o2))
        print("t", t, "r", r, "k", k, "N", N, "| with bound: last nonzero", full, "deg", len(denom(o)) - 1,
              "| one order less at m=%d: last nonzero" % m, less)
        sys.stdout.flush()
    print("elapsed", round(time.time() - t0))
    print("== random classes (upper bound)")
    rng = random.Random(7)
    bad = 0
    trials = 0
    while time.time() - t0 < 100 and trials < 60:
        k = rng.choice([3, 3, 4])
        N = {3: 30, 4: 34}[k]
        pegs = []
        for _ in range(rng.choice([1, 1, 2, 3])):
            sigma = list(range(1, k + 1)); rng.shuffle(sigma)
            signs = tuple(rng.choice([1, -1]) for _ in range(k))
            caps = tuple(rng.choice([None, None, None, None, 1, 2]) for _ in range(k))
            pegs.append((tuple(sigma), signs, caps))
        c, a = counts(pegs, N)
        # true degree from the counts
        d = list(c[N - 12:]); deg = -1
        while any(d):
            d = [d[i + 1] - d[i] for i in range(len(d) - 1)]; deg += 1
        if deg < 0:
            continue
        K = deg + 1
        D = denom(bound_orders(K))
        ln = last_nonzero(a, D)
        trials += 1
        if ln > N - 8:
            bad += 1
            print("VIOLATION?", pegs, K, ln, len(D) - 1)
    print("random trials", trials, "violations", bad, "elapsed", round(time.time() - t0))
