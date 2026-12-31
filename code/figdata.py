"""The degree-two example and the points plotted in the two ratio figures.

The first part compares the generating function of the example with a count
obtained by listing every member of the class.  The second part prints the
proportions plotted for the example and for the degree-one construction with
p/q = 1/2.
"""
from check import counts, inflate, is_der, Z_Y

N = 45


def series(shift, periods):
    """Coefficients of z**shift divided by the product of (1 - z**p)."""
    s = [0] * (N + 1)
    s[shift] = 1
    for p in periods:
        for i in range(p, N + 1):
            s[i] += s[i - p]
    return s


def example_series():
    g0 = series(3, [1, 1, 1])
    g1 = series(4, [2, 1, 2])
    g2 = series(5, [2, 2, 3])
    direct = [1 if n == 0 else (n // 2 if n % 2 == 0 else 0) for n in range(N + 1)]
    skew = series(2, [1, 1])
    skew_odd = series(3, [2, 2])
    decreasing = series(2, [2])
    return [g0[n] - 2 * g1[n] + g2[n] + direct[n] + skew[n] - skew_odd[n]
            - decreasing[n] for n in range(N + 1)]


def x_class(n, a):
    """Members of length n of I skew-summed with D of length at most a."""
    return {tuple(range(j + 1, n + 1)) + tuple(range(j, 0, -1))
            for j in range(min(a, n) + 1)}


def r_class(n, a, b):
    direct = {tuple(range(1, n - j + 1)) + tuple(range(n, n - j, -1))
              for j in range(min(b - a, n) + 1)}
    return x_class(n, a) | direct


def direct_sum_counts(n, left, right):
    out = set()
    for s in range(n + 1):
        for x in left(s):
            for y in right(n - s):
                out.add(x + tuple(v + len(x) for v in y))
    return len(out), sum(1 for p in out if is_der(p))


def main():
    c, a = counts([Z_Y(1, 2)], N)
    formula = example_series()
    print("example: formula and enumeration differ at",
          [n for n in range(N + 1) if formula[n] != a[n]])
    # The closed formula of the example, multiplied by 24.
    for n in range(1, N + 1):
        e24 = [24, 7, 16, 15, 16, 7][n % 6]
        even24 = 6 * n if n % 2 == 0 else 0
        assert 7 * n * n + even24 - e24 == 24 * a[n], n
    assert all(c[n] == n * (n + 1) // 2 for n in range(3, N + 1))
    print("example:", " ".join("(%d,%.4f)" % (n, a[n] / c[n]) for n in range(3, N + 1)))
    q, p = 2, 1
    long_cap = q * (q - 1) + 1
    points = []
    for n in range(3, 41):
        total, der = direct_sum_counts(
            n, lambda s: r_class(s, p * q, long_cap), lambda s: x_class(s, q))
        points.append("(%d,%.4f)" % (n, der / total))
    print("degree one:", " ".join(points))


if __name__ == "__main__":
    main()
