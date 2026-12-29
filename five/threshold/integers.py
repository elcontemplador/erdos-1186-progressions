"""Exact finite check for every n >= 10000, conditional on the eight local tests."""
from array import array
from bisect import bisect_right
from math import gcd, isqrt
from pathlib import Path
import sys
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import levels
from levels import W, require, packing

X = 22_000_000
N = 4_000_000_000
S = 10**22


def rough(limit):
    marked = bytearray(b"\1") * (limit + 1)
    for p in packing.PRIMES:
        marked[::p] = bytes(limit // p + 1)
    R = array("I", [0])
    D = array("Q", [0])
    r = d = 0
    for i in range(1, limit + 1):
        if marked[i]:
            r += 1
            d += i
        R.append(r)
        D.append(d)
    return R, D


def discrepancy():
    require(packing.PRIMES == (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43), "primes")
    seen = worst = 0
    for x in range(1, 211):
        worst = max(worst, abs(210 * seen - 48 * x))
        seen += int(gcd(x, 210) == 1)
        worst = max(worst, abs(210 * seen - 48 * x))
    require((seen, worst) == (48, 318) and 1024 * worst < 1551 * 210, "wheel")
    return 1551


def envelope(D):
    """Lower bounds for 2D(x)/x^2 on half-lines. Store only new minima."""
    limit = len(D) - 1
    best = int(packing.DENSITY * S) - (4 * discrepancy() * S + limit - 1) // limit
    require(best > 0, "table too short")
    thresholds, values = [], [best]
    for i in range(limit, 0, -1):
        if D[i] != D[i-1]:
            v = 2 * D[i-1] * S // (i * i)
            if v < best:
                thresholds.append(i)
                values.append(v)
                best = v
    require(best == 0, "below the first rough step")
    return thresholds[::-1], values[::-1]


def tail(jumps, D, n, target):
    pts, values = envelope(D)
    total = sum(
        h * values[bisect_right(pts, n // a)] // (2 * a * (a - 1))
        for a, h in jumps
    )
    require(target * total > S * W, "analytic range")
    print("Envelope changes", len(pts), "lower numerator at scale 10^15", total * 10**15 // (S * W))
    return total


def exact(n, jumps, R, D):
    """Sum of guaranteed credits times W at a single integer n."""
    value = 0
    for a, h in jumps:
        if a > n:
            break
        x, y = n // a, n // (a - 1)
        c = D[x] + n * (R[y] - R[x]) - (a - 1) * (D[y] - D[x])
        value += h * c
    return value


def intervals(jumps, R, D, start, end, target):
    first = jumps[0][0]
    require(first > 1 and 0 < start < end and target > 0, "parameters")
    require((end - 1) // (first - 1) < len(R) == len(D), "table length")
    n = start
    count = 0
    least = None
    while n < end:
        v = exact(n, jumps, R, D)
        excess = target * v - W * n * n
        require(excess > 0, ("lower bound failed", n))
        rel = excess * 10**10 // (W * n * n)
        if least is None or rel < least[0]:
            least = rel, n
        # The strict bound holds up to and including this integer.
        through = isqrt((target * v - 1) // W)
        require(through >= n, "empty interval")
        count += 1
        n = through + 1
    print("Start", start, "intervals", count, "first unused", n, "minimum floor and location", least)
    return count, n, least


def main():
    t = perf_counter()
    jumps = levels.levels()
    print("Positive jumps", len(jumps), "last", jumps[-1], flush=True)
    R, D = rough(X)
    print("Rough count and sum", R[-1], D[-1], flush=True)
    tail(jumps, D, N, 9900)
    intervals(jumps, R, D, 10_000, N, 9900)
    intervals(jumps, R, D, 186, 10_000, 12_500)
    print("Conditional bounds passed in", round(perf_counter()-t, 1), "seconds")


if __name__ == "__main__":
    main()
