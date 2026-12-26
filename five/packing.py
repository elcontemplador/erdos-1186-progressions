"""Exact integer verification of a length-based packing of 186-term windows."""

from collections import defaultdict
from functools import lru_cache
from fractions import Fraction
from math import lcm, prod
from pathlib import Path

W = 10**8
S = 10**27
P = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43]
density = Fraction(prod(x - 1 for x in P), prod(P))
L = 186
R = L - 4


def require(cond, reason):
    if not cond:
        raise ValueError(reason)


def smooth(n):
    if n <= 0:
        return False
    for p in P:
        while n % p == 0:
            n //= p
    return n == 1


def primitive(d, x):
    if x == 0:
        return S // (2 * d)
    if x <= d + 1:
        return 0
    return S * (x - 1 - d) * (x - d) // (2 * d * x * (x - 1))


@lru_cache(maxsize=400000)
def pieces(u, x, t):
    # Round down for the lower sum. Record an upper bound on the error.
    d = (L - 1 + t) * u
    value = 0
    err = 0
    while d + 1 < x:
        value += primitive(d, x) - primitive(d + u, x) - 1
        err += 2
        d += R * u
    return value, err


def window(x, u, m, e):
    if m == R:
        return primitive((L - 1) * u, x), 1
    require(x > 0, "bad tail")
    a, b = 0, 0
    for i in range(m):
        v, r = pieces(u, x, i * e)
        a += v
        b += r
    return a, b


def verify(data):
    first = L
    score = 0
    n = 0
    bands = 0
    for line in data:
        row = list(map(int, line.split()))
        require(len(row) >= 6 and len(row) % 4 == 2, "format")
        x, y = row[:2]
        require(first == x and first >= L and (not y or x < y), "bands")
        first = y
        count = defaultdict(int)
        for u, m, e, w in zip(row[2::4], row[3::4], row[4::4], row[5::4], strict=True):
            require(smooth(u) and 1 <= m and 1 <= e and m * e <= R, "profile")
            require(1 <= w <= W, "weight")
        common = lcm(*row[3::4])
        for off in range(2, len(row), 4):
            u, m, e, w = row[off : off + 4]
            for j in range(1, 46):
                c = min(m, (L - 4 * j + e - 1) // e)
                count[u * j] += w * (common // m) * c
            lo, err = window(x, u, m, e)
            hi, _ = window(y, u, m, e)
            score += w * (hi - lo - err) // m
            n += 1
        require(max(count.values()) <= common * W, "overload")
        bands += 1
    require(first == 0, "missing infinite band")
    return bands, n, 8 * score * density / (S * W)


def check(data):
    b, n, q = verify(data)
    require((b, n) == (261, 36693), "record count")
    require(
        q
        == Fraction(75185298668849913115695011378131299, 1350291501048326492309570312500000000000),
        "claimed rational",
    )
    require(q > Fraction(55680, 10**9), "bound")
    return b, n, q


if __name__ == "__main__":
    with Path(__file__).with_name("plan.txt").open(encoding="ascii") as f:
        b, n, q = check(f)
        print(b, "bands,", n, "weighted profiles")
        print(q, "> 0.000055680, conditional on the length-186 minimum")
