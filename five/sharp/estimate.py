"""Exact lower bounds for each stated range, given the listed local tests."""
import argparse
from array import array
from bisect import bisect_right
from math import gcd, isqrt
from pathlib import Path
import sys
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import weights
from weights import require

X = 23_000_000
N = 4_000_000_000
S = 10**22
GOALS = {15:(11200,9600,9250), 16:(10500,9100,8750), 17:(9900,8600,8300)}
SHORT = {15:(11200,9600,9400), 16:(10500,9100,8900), 17:(9900,8600,8400)}


def rough(limit):
    marked = bytearray(b"\1") * (limit + 1)
    for p in weights.PRIMES:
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
    require(weights.PRIMES == (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43), "primes")
    seen = worst = 0
    for x in range(1, 211):
        worst = max(worst, abs(210 * seen - 48 * x))
        seen += int(gcd(x, 210) == 1)
        worst = max(worst, abs(210 * seen - 48 * x))
    require((seen, worst) == (48, 318) and 1024 * worst < 1551 * 210, "wheel")
    return 1551


def tighter():
    # The first seven primes leave seven more inclusion-exclusion factors.
    seen = maximum = 0
    for j in range(1,510511):
        t = 510510*seen - 92160*j
        seen += int(gcd(j,510510)==1)
        maximum = max(maximum, abs(t), abs(510510*seen - 92160*j))
    require((seen,maximum)==(92160,2776560) and 128*maximum<700*510510, "second wheel")
    return 700


def envelope(D, error=1551):
    """Lower bounds for 2D(x)/x^2 on half-lines. Store only new minima."""
    limit = len(D) - 1
    best = int(weights.DENSITY * S) - (4 * error * S + limit - 1) // limit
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


def tail(jumps, D, n, target, refine=False):
    error = tighter() if refine else discrepancy()
    pts, values = envelope(D, error)
    base = int(S*weights.DENSITY)
    def bound(a):
        lower = values[bisect_right(pts, n // a)]
        if refine:
            lower = max(lower, base - (4*error*S*a+n-1)//n)
        return lower
    total = sum(h * bound(a) // (2 * a * (a - 1)) for a,h in jumps)
    require(target * total > S, "analytic range")
    print("Envelope changes", len(pts), "lower numerator at scale 10^15", total * 10**15 // S)
    return total


def exact(n, jumps, R, D):
    """Sum of guaranteed credits at a single integer n."""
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
        excess = target * v - n * n
        require(excess > 0, ("lower bound failed", n))
        rel = excess * 10**10 // (n * n)
        if least is None or rel < least[0]:
            least = rel, n
        # The strict bound holds up to and including this integer.
        through = isqrt(target * v - 1)
        require(through >= n, "empty interval")
        count += 1
        n = through + 1
    print("Start", start, "intervals", count, "first unused", n, "minimum floor and location", least)
    return count, n, least


def limit(jumps, target):
    value = sum(h*S // (2*a*(a-1)) for a,h in jumps)
    low = weights.DENSITY * value / S
    print("Limiting lower bound at scale 10^15", int(low * 10**15))
    require(low * target > 1, "limiting lower bound")
    return low


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--level", type=int, choices=sorted(GOALS), default=17)
    parser.add_argument("--short",action="store_true",help="omit the 236-site concentration test")
    parser.add_argument("--large",action="store_true",help="additional level-17 thresholds from ten million")
    args = parser.parse_args()
    if args.large and args.level != 17:
        parser.error("--large is available at level 17")
    start = perf_counter()
    a,b,c = (SHORT if args.short else GOALS)[args.level]
    jumps = weights.levels(level=args.level,gains=not args.short)
    limit(jumps,c)
    R,D = rough(2*X if args.large else X)
    print("Table length, count, sum", len(R)-1, R[-1], D[-1], flush=True)
    if args.large:
        tail(jumps,D,2*N,c)
        tail(jumps,D,10**14 if args.short else 10**13,
             8358 if args.short else 8263,refine=True)
        intervals(jumps,R,D,10**7,2*N,c)
    else:
        tail(jumps,D,N,b)
        intervals(jumps,R,D,180 if args.level==15 else 181,10000,a)
        intervals(jumps,R,D,10000,N,b)
    print("Verified the deductions at level",args.level,"in",round(perf_counter()-start,1),"seconds.")


if __name__ == "__main__":
    main()
