"""An exact check for two pair types, in both configurations.
Uses rational upper bounds on boxes in up to four variables. Python 3.10+.
"""

from fractions import Fraction as Q
from itertools import product

ALPHA = Q(1, 20)
HALF = Q(1, 2)


def cost(lo, hi, s0, s1, m, n, e1):
    """Upper bound for a pair's weight and its single-change factor."""
    y = s1 - lo
    B = 1 + s0
    M = m * hi if m else hi + e1
    u = 27 * M / (4 * B**3)
    v = 27 * n * y / (4 * B**3) if 3 * y <= B else n / (1 + lo) ** 2
    if m:
        den = (m + 1) * (n + 1)
        for t in range(4):
            if t * y <= 1:
                den = max(den, (1 + t) * (1 + (1 - t * y) // hi))
        value = Q(m * n, den)
    else:
        value = 4 * n * M * y / B**2
    return value, max(u, v)


def branch(m, n, i, j, heavy):
    # m=0 stands for a light label below ALPHA with arbitrary multiplicity.
    # In that case the extra mass of its copies is the fourth coordinate.
    zero = Q(0)
    initial = (HALF, ALPHA if m else zero, ALPHA, zero)
    end = (Q(1), HALF if m else ALPHA, HALF, zero if m else HALF)
    pending = [(initial, end, 0)]
    visited = 0
    while pending:
        lo, hi, depth = pending.pop()
        visited += 1
        s, a, c, e = lo
        t, b, d, f = hi
        # The smaller labels are x1 in [a,b], x2 in [c,d], x1<x2.
        s = max(s, 2 * c, 2 * a)
        c = max(c, a)
        d = min(d, t / 2)
        b = min(b, d)
        if b < a or s > t or d < c:
            continue
        y = max(a, s - b)  # lower bound on y1
        d1 = ((m - 1) * a if m else e) + (n - 1) * y
        d2 = (i - 1) * c + (j - 1) * max(c, s - d)
        z = 1 - s - d1 - d2
        if z < 0:
            continue
        if heavy and (m * a if m else a + e) >= d:
            continue
        p1, k1 = cost(a, b, s, t, m, n, f)
        p2, k2 = cost(c, d, s, t, i, j, zero)
        if heavy:
            # Allocate 3 y1/4 to the unique vertex with this mass.
            r = (1 - y) / (1 - 3 * y / 4)
            h = 2 - d
            v = Q(4, 3) / h
            extra = max(k2 * r * r, max(v, v * v) * r / h)
        else:
            extra = k2 * (1 - d2 - n * y) ** 2
        if p1 + p2 + k1 * z * z + extra <= 1:
            continue
        if depth >= 60:
            raise ArithmeticError(("inconclusive", lo, hi, m, n, i, j, heavy))
        lower = [s, a, c, e]
        upper = [t, b, d, f]
        widths = [t - s, (b - a) * max(1, m), (d - c) * i, f - e]
        axis = widths.index(max(widths))
        mid = (lower[axis] + upper[axis]) / 2
        lo2 = lower.copy()
        lo2[axis] = mid
        hi2 = upper.copy()
        hi2[axis] = mid
        pending.append((lower, hi2, depth + 1))
        pending.append((lo2, upper, depth + 1))
    return visited


def run():
    roots = list(product(range(12), (1, 2), range(1, 12), (1, 2)))
    usual = sum(branch(*row, False) for row in roots)
    heavy = sum(branch(m, 1, 1, 1, True) for m in range(12))
    print("Two types, common remaining labels", usual, "boxes")
    print("Two types, a remaining label replaced", heavy, "boxes")
    return usual, heavy


if __name__ == "__main__":
    run()
