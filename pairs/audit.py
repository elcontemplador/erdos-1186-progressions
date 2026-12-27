"""Alternative arithmetic check of the two-label argument, Sections 4-6.

Use check.py only to propose the weight and compare the final credit in
each cell. Test admissibility independently from the probability allocation.
For two types use trisection and different interval estimates. With --arb
also evaluate the base via weights/audit.py using python-flint.
"""

import argparse
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import ceil, floor, isqrt
from pathlib import Path
from runpy import run_path

if not __debug__:
    raise RuntimeError("Run Python without -O")

D, S, H = 1000, 10**9, 10**17
HERE = Path(__file__).resolve().parent
half, alpha = F(1, 2), F(1, 20)


def two_bound(case, box, heavy):
    m, n, i, j = case
    (s, t), (a, b), (c, d), (e, f) = box
    # Keep the original box for subdivision even after local tightening.
    # In the domain s>1/2, x1<x2<s/2 and for (7), m*x1<x2.
    if a >= d or 2 * max(a, c) >= t:
        return None
    s = max(s, 2 * max(a, c))
    c, d = max(c, a), min(d, t / 2)
    b = min(b, d)
    M = (m * a, m * b) if m else (a + e, b + f)
    if heavy and M[0] >= d:
        return None
    y = max(s / 2, s - b)
    Y = max(s / 2, s - d)
    d1 = M[0] - a + (n - 1) * y
    d2 = (i - 1) * c + (j - 1) * Y
    z = 1 - s - d1 - d2
    if z < 0:
        return None
    B = 1 + s

    def share(low, high, k, l):
        # k*x+l*y <= 1 is guaranteed. Also test u*x+v*y = v*s+(u-v)*x
        # at both ends of the interval for x.
        den = (k + 1) * (l + 1)
        for v in range(4):
            u = min((1 - v * (t - low)) // low, (1 - v * (t - high)) // high)
            if u >= 0:
                den = max(den, (u + 1) * (v + 1))
        return F(k * l, den)

    p = share(a, b, m, n) if m else 4 * n * M[1] * (t - a) / B**2
    P = share(c, d, i, j)

    # On both branches U(y,n) <= n/(1+x)^2 since 27*y*(B-y)^2 <= 4*B^3.
    def upper_y(low, count):
        bound = count / (1 + low) ** 2
        # 3y<=B is equivalent to 2s-3x<=1. When this holds the
        # first branch of (3) sometimes gives a tighter bound.
        if 2 * t - 3 * low <= 1:
            bound = min(bound, 27 * count * (t - low) / (4 * B**3))
        return bound

    k1 = max(27 * M[1] / (4 * B**3), upper_y(a, n))
    k2 = max(27 * i * d / (4 * B**3), upper_y(c, j))
    if heavy:
        r = 4 * (1 - y) / (4 - 3 * y)
        h = 2 - d
        # h >= 3/2, so v=4/(3h) < 1.
        term = max(k2 * r**2, 4 * r / (3 * h**2))
    else:
        # Two bounds for the same remainder.
        term = k2 * min(1 - d2 - n * y, z + M[1]) ** 2
    return p + P + k1 * z**2 + term


def ternary(heavy):
    roots = (
        ((m, 1, 1, 1) for m in range(12))
        if heavy
        else product(range(12), (1, 2), range(1, 12), (1, 2))
    )
    stats = Counter()
    worst, witness = F(0), ()
    depth = 0
    for case in roots:
        m, _, i, _ = case
        zero = F(0)
        root = (
            (half, F(1)),
            (alpha, half) if m else (zero, alpha),
            (alpha, half),
            (zero, zero if m else half),
        )
        todo = [(root, 0)]
        stats["roots"] += 1
        while todo:
            box, lev = todo.pop()
            depth = max(depth, lev)
            q = two_bound(case, box, heavy)
            if q is None:
                stats["empty"] += 1
            elif q <= 1:
                stats["ok"] += 1
                if q > worst:
                    worst, witness = q, (case, box)
            else:
                if lev >= 32:
                    raise ArithmeticError((case, box, q))
                stats["split"] += 1
                weights = (2, max(1, m), i, 1)
                axis = max(range(4), key=lambda k: weights[k] * (box[k][1] - box[k][0]))
                l, h = box[axis]
                step = (h - l) / 3
                for k in range(3):
                    new = box[:axis] + ((l + k * step, l + (k + 1) * step),) + box[axis + 1 :]
                    todo.append((new, lev + 1))
    assert stats["ok"] + stats["empty"] == stats["roots"] + 2 * stats["split"]
    print(
        "(7)" if heavy else "(6)",
        dict(stats),
        "depth",
        depth,
        "worst",
        worst,
        float(worst),
        "where",
        witness,
        flush=True,
    )


def sqrtceil(P, Q):
    v = isqrt(P // Q)
    return v + (v * v * Q != P)


def unit(x, m, B, budget):
    # L/Hh = max(x/B,min(1/3,m*x*S/(B*budget))).
    L, Hh = m * x * S, B * budget
    if 3 * L > Hh:
        L, Hh = 1, 3
    if x * Hh > B * L:
        L, Hh = x, B
    assert 0 < L < Hh
    # Price from (2) subject to both R<=1 and (m a/(B lambda))R^2<=T.
    A, C = m * x * S * Hh, B * L * budget
    return sqrtceil((S * D * Hh) ** 2 * max(A, C), (B * (Hh - L)) ** 2 * C)


def grid():
    candidate = run_path(str(HERE / "check.py"))
    choose = candidate["choose"]
    credit = candidate["credit"]
    stats = Counter()
    gross = precise = 0
    peak = 0
    witness = ()
    for s in range(D // 2, D - 1):
        B = D + s
        for a in range(D // 20, (s + 1) // 2):
            b = s - a
            w = choose(a, b, D)
            assert 0 <= w <= S
            stats["rectangles"] += 1
            if not w:
                stats["zero"] += 1
                assert credit(a, b, D, w) == 0
                continue
            # Reverse the loop order and enumerate all feasible pairs.
            for n in range(1, 2 + D // b):
                for m in range(1, 2 + D // a):
                    g = B - m * a - n * b
                    if g < 0:
                        break
                    stats["multiplicities"] += 1
                    R = S - m * n * w
                    assert R >= 0
                    rows = [(0, g, R, 0)]
                    if g >= s:
                        rows.append((1, g - s, R - S // 2, 0))
                        r = 3
                        while True:
                            e = b - (r - 2) * (a + 1)
                            if e <= a + 1:
                                e = 0
                            rows.append((r, g, R + (-S * g**r) // B**r, e))
                            if e == 0:
                                break
                            r += 1
                    for kind, h, T, e in rows:
                        stats["rows"] += 1
                        assert T >= 0
                        if h < a:
                            continue
                        assert T > 0 and h >= e
                        u = unit(a + 1, m, B, T) if h >= b else 0
                        v = unit(b + 1, n, B, T) if h >= e + a else 0
                        if kind != 1 and m * n == 1:
                            u = max(u, sqrtceil(S**3 * D**2, (2 * D - a - 1) ** 2 * T))
                        charge = u * h + max(0, v - u) * (h - e)
                        assert charge <= S * D, (a, b, w, m, n, kind, charge)
                        if charge > peak:
                            peak, witness = charge, (a, b, w, m, n, kind)
            x, y = F(2 * a + 1, 2 * D), F(2 * b + 1, 2 * D)
            gain = F(H * w, S * D**2) / (x * y * (1 - x))
            debits = [
                F(H, D**2) / ((1 - xx) * (1 + xx + yy) ** 2)
                for xx, yy in product((F(a, D), F(a + 1, D)), (F(b, D), F(b + 1, D)))
            ]
            value = max(0, floor(gain) - sum(map(ceil, debits)))
            assert value == credit(a, b, D, w)
            precise += max(0, floor(gain - sum(debits)))
            gross += value
            stats["positive"] += value > 0
    print(
        "grid",
        dict(stats),
        "gain",
        gross,
        "one floor",
        precise,
        "max (5)",
        peak,
        "/",
        D * S,
        "where",
        witness,
        flush=True,
    )
    assert (stats["rectangles"], stats["positive"], gross) == (162050, 154206, 4278509242099534)
    return gross


def coefficient(gain):
    from flint import arb, fmpq

    old = run_path(str(HERE.parent / "weights" / "audit.py"))
    series = 1 + old["rounded"](2048)
    series += sum(old["strip"](k) for k in range(2, 14))
    series += sum(sum(old["high_row"](k, 6)) for k in range(3, 14))
    factor = arb.pi() ** 2 / 6 * (-arb.const_euler()).exp()
    value = factor * (series + fmpq(gain, H))
    print("base", (factor * series).str(36), "K lower certificate", value.str(36))
    assert value > fmpq(3001393898774, 10**12)


if __name__ == "__main__":
    options = argparse.ArgumentParser(description=__doc__)
    options.add_argument(
        "--arb", action="store_true", help="check the combined coefficient with python-flint"
    )
    args = options.parse_args()
    ternary(False)
    ternary(True)
    gain = grid()
    if args.arb:
        coefficient(gain)
