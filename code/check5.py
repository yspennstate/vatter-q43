"""Period two for every number J of fixed points.

E_J is the class of direct sums of at most J points followed by at most k
decreasing permutations.  Its members with exactly J fixed points are counted
by building every member and counting fixed points directly.  The generating
function must have a pole of order exactly k at z = -1 and at z = 1.
"""


def compositions(n):
    if n == 0:
        yield ()
        return
    for first in range(1, n + 1):
        for rest in compositions(n - first):
            yield (first,) + rest


def member(comp, J, k):
    ones = 0
    while ones < len(comp) and comp[ones] == 1 and ones < J:
        ones += 1
    return len(comp) - ones <= k


def permutation(comp):
    out = []
    base = 0
    for size in comp:
        out.extend(range(base + size, base, -1))
        base += size
    return tuple(out)


def fixed_points(p):
    return sum(1 for i, v in enumerate(p, 1) if i == v)


def times(a, b, n):
    out = [0] * n
    for i, x in enumerate(a[:n]):
        if x:
            for j, y in enumerate(b[: n - i]):
                out[i + j] += x * y
    return out


def is_polynomial(series, factors):
    """Multiply by the factors and test that the last terms vanish."""
    n = len(series)
    for f in factors:
        series = times(series, f, n)
    return all(v == 0 for v in series[-5:])


def main():
    N = 19
    seen = {}
    for n in range(N):
        for comp in compositions(n):
            seen[comp] = permutation(comp)
    ok_all = True
    for k in (1, 2, 3):
        for J in (0, 1, 2, 3):
            counts = [0] * N
            members = [set() for _ in range(N)]
            for comp, p in seen.items():
                if member(comp, J, k):
                    members[len(p)].add(p)
            for n in range(N):
                counts[n] = sum(1 for p in members[n] if fixed_points(p) == J)
            minus = [[1, -1]] * k
            plus = [[1, 1]] * k
            full = is_polynomial(counts, minus + plus)
            short_at_minus_one = is_polynomial(counts, minus + plus[:-1])
            short_at_one = is_polynomial(counts, minus[:-1] + plus)
            ok = full and not short_at_minus_one and not short_at_one
            ok_all = ok_all and ok
            print("k=%d J=%d counts=%s ... %s" % (k, J, counts[:9], "ok" if ok else "FAIL"))
    print("all passed" if ok_all else "FAILURES")


if __name__ == "__main__":
    main()
