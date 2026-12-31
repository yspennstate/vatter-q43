"""Checks of the constructions for the set of limits, and of the block test."""
import itertools
from check import is_der, comps, inflate

def I(n): return tuple(range(1, n + 1))
def D(n): return tuple(range(n, 0, -1))
def dsum(a, b): return a + tuple(x + len(a) for x in b)
def ssum(a, b): return tuple(x + len(b) for x in a) + b

def X(n, a):
    return {ssum(I(n - j), D(j)) for j in range(0, min(a, n) + 1)}

def R(n, a, b):
    return X(n, a) | {dsum(I(n - j), D(j)) for j in range(0, min(b - a, n) + 1)}

def Z(n, d):
    out = set()
    for l in comps(n, d):
        p = ()
        for x in l:
            p = ssum(p, I(x))
        out.add(p)
    return out

def combine(n, left, right):
    S = set()
    for s in range(n + 1):
        for x in left(s):
            for y in right(n - s):
                S.add(dsum(x, y))
    return len(S), sum(1 for p in S if is_der(p))

ok = True
# degree 0
for a, b in [(0, 1), (2, 5), (4, 5)]:
    got = [(len(R(n, a, b)), sum(map(is_der, R(n, a, b)))) for n in range(14, 20)]
    good = all(g == (b, a) for g in got)
    ok &= good
    print("degree 0 R(%d,%d):" % (a, b), got[0], "PASS" if good else "FAIL")
# degree 1: first differences are exactly b^3 and a b^2 at large n
for a, b in [(0, 1), (1, 2), (2, 3), (1, 4)]:
    B = b * (b - 1) + 1
    vals = [combine(n, lambda s: R(s, a * b, B), lambda s: X(s, b)) for n in range(3 * B + 2 * b, 3 * B + 2 * b + 4)]
    dc = {vals[i + 1][0] - vals[i][0] for i in range(3)}
    da = {vals[i + 1][1] - vals[i][1] for i in range(3)}
    good = dc == {b ** 3} and da == {a * b * b}
    ok &= good
    print("degree 1 a=%d b=%d: slopes" % (a, b), dc, da, "PASS" if good else "FAIL")
# degree 2 and 3: second / third differences are b and a
for d, a, b in [(2, 2, 5), (3, 1, 3)]:
    vals = [combine(n, lambda s: R(s, a, b), lambda s: Z(s, d)) for n in range(2 * b + 8, 2 * b + 8 + 12)]
    for name, idx, target in [("count", 0, b), ("derangements", 1, a)]:
        seq = [v[idx] for v in vals]
        for _ in range(d):
            seq = [seq[i + 1] - seq[i] for i in range(len(seq) - 1)]
        mean = sum(seq) / len(seq)
        good = abs(mean - target) < 0.35
        ok &= good
        print("degree %d a=%d b=%d %s: order-%d differences" % (d, a, b, name, d), seq, "PASS" if good else "FAIL")
# block test on all permutations up to size 7
bad = 0
total = 0
for n in range(1, 8):
    for p in itertools.permutations(range(1, n + 1)):
        total += 1
        runs = [[p[0]]]
        for x in p[1:]:
            if abs(x - runs[-1][-1]) == 1:
                runs[-1].append(x)
            else:
                runs.append([x])
        pos = 0
        fixed = False
        for r in runs:
            L = len(r)
            Q = sum(len(s) for s in runs if min(s) < min(r))
            Dv = Q - pos
            if len(r) == 1 or r[1] > r[0]:
                hit = Dv == 0
            else:
                t = L - 1 - abs(Dv)
                hit = t >= 0 and t % 2 == 0
            if hit != any(v == pos + i for i, v in enumerate(r, 1)):
                bad += 1
            pos += L
print("block fixed-point test:", total, "permutations,", bad, "mismatches")
ok &= bad == 0
print("ALL PASS" if ok else "SOME FAIL")
