"""Independent arithmetic for the length-186 packing.
Count marks around a circle by inspection, then scan each length in the
finite bands. No primitive for a single mark is used in this scan.
"""

from functools import cache
from fractions import Fraction
from math import lcm, prod
from pathlib import Path

PERIOD = 182
WEIGHT = 10**8
UNIT = lcm(*range(1, PERIOD + 1))
ACC = 10**40
PRIMES = [n for n in range(2, 46) if all(n % d for d in range(2, n))]
P = prod(Fraction(p - 1, p) for p in PRIMES)


@cache
def charges(m, e):
    if e <= 0 or m <= 0 or m * e > PERIOD:
        raise ValueError("marks")
    marks = set(range(0, m * e, e))
    sums = [0]
    for i in range(2 * PERIOD):
        sums.append(sums[-1] + (i % PERIOD in marks))
    return [
        (UNIT // m) * max(sums[t + 186 - 4 * j] - sums[t] for t in range(PERIOD))
        for j in range(1, 46)
    ]


def capacities(profiles):
    cost = {}
    for u, m, e, w in profiles:
        if u < 1 or w < 1:
            raise ValueError("multiplier")
        rem = u
        for p in reversed(PRIMES):
            while rem % p == 0:
                rem //= p
        if rem != 1:
            raise ValueError("non-smooth step")
        for i, k in enumerate(charges(m, e), 1):
            t = i * u
            cost[t] = cost.get(t, 0) + w * k
            if cost[t] > UNIT * WEIGHT:
                raise ValueError("charge")
    return Fraction(max(cost.values()), UNIT)


def finite(x, y, profiles):
    # For each possible subchain start z, the number of placements rises
    # by 1 for lengths D+1,...,D+u, where D=(185+z)*u.
    events = [0] * (y - x + 1)
    count = 0
    for u, m, e, w in profiles:
        inc = w * (UNIT // m)
        if m == PERIOD:
            count += inc * max(0, x - 185 * u)
            i = max(x + 1, 185 * u + 1)
            if i < y:
                events[i - x] += inc
            continue
        for z0 in range(0, m * e, e):
            for d in range((185 + z0) * u, y - 1, PERIOD * u):
                count += inc * min(max(0, x - d), u)
                lo = max(x + 1, d + 1)
                hi = min(y, d + u + 1)
                if lo < hi:
                    events[lo - x] += inc
                    events[hi - x] -= inc
    total = 0
    first = 0
    for i in range(x, y):
        first += events[i - x]
        count += first
        total += count * ACC // ((i - 1) * i * (i + 1))
    return total


def tail(x, profiles):
    total = 0
    for u, m, e, w in profiles:
        if (m, e) != (182, 1):
            raise ValueError("tail")
        n = max(x, 185 * u + 1)
        total += w * (UNIT // m) * (2 * n - 1 - 185 * u) * ACC // (2 * (n - 1) * n)
    return total


def audit(lines):
    expected = 186
    terms = 0
    high = Fraction(0)
    for s in lines:
        x, y, *a = map(int, s.split())
        if x != expected or x == 0 or (y != 0 and y <= x):
            raise ValueError("band")
        expected = y
        it = iter(a)
        data = list(zip(it, it, it, it, strict=True))
        high = max(high, capacities(data))
        terms += finite(x, y, data) if y else tail(x, data)
    if expected:
        raise ValueError("tail missing")
    value = P * 8 * terms / (UNIT * WEIGHT * ACC)
    stated = Fraction(75185298668849913115695011378131299, 1350291501048326492309570312500000000000)
    if not value >= stated > Fraction(55680, 10**9):
        raise ArithmeticError("lower bound")
    return value, high


if __name__ == "__main__":
    with Path(__file__).with_name("plan.txt").open(encoding="ascii") as f:
        q, h = audit(f)
        print("Maximum charge before division by 10^8", h)
        print("By successive lengths", q, "> 0.000055680, conditional on the length-186 minimum")
