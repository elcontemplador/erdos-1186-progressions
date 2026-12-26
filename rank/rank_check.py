"""A rational lower bound on K in the rank argument. Python 3.10+."""

from fractions import Fraction as Q
from math import comb, factorial

SCALE = 10**24
TERMS = 18


def down(y):
    return Q(y.numerator * SCALE // y.denominator, SCALE)


def log_bounds(i):
    # log((i+1)/i) equals twice atanh(1/(2i+1)).
    if i < 1:
        raise ValueError("positive index required")
    t = Q(1, 2 * i + 1)
    lo = 2 * sum(t**j / j for j in range(1, 2 * TERMS, 2))
    tail = 2 * t ** (2 * TERMS + 1) / ((2 * TERMS + 1) * (1 - t * t))
    return down(lo), -down(-lo - tail)


def integral(r):
    # Pair consecutive terms in the log formula by summation by parts.
    val = Q(0)
    for i in range(1, r + 1):
        a = (-1) ** (i + 1) * comb(r - 1, i - 1)
        low, high = log_bounds(i)
        val += a * (low if a > 0 else high)
    return down(val * Q(r**r, factorial(r) * factorial(r - 1)))


def exp_lower(x):
    # Taylor polynomial of odd degree for exp(-x/32) is a lower bound.
    if not 0 < x < 16:
        raise ValueError("Taylor range")
    val = Q(1)
    for i in range(21, 0, -1):
        val = 1 - val * x / (32 * i)
    if val <= 0:
        raise ArithmeticError("Taylor sign")
    return down(val**32)


def constants():
    n = 200000
    harmonic = Q(sum((SCALE + i - 1) // i for i in range(1, n + 1)), SCALE)
    eg = n * exp_lower(harmonic - Q(1, 2 * (n + 1)))
    z2 = Q(sum(SCALE // (i * i) for i in range(1, n + 1)), SCALE) + Q(1, n + 1)
    m = 2048
    single = sum(down(log_bounds(i)[0] / (i + 1)) for i in range(1, m + 1)) + Q(1, m + 2)
    if min(eg, z2, single) <= 0:
        raise ArithmeticError("constant sign")
    return eg, z2, single


def run():
    eg, z2, single = constants()
    value = 1 + single
    for r in range(2, 17):
        part = integral(r)
        if part <= 0:
            raise ArithmeticError("integral sign")
        value += part
        bound = down(eg * z2 * value)
        print(f"h={r:2d}  I_h >= {int(part * 10**12):12d}/10^12  "
              f"K_h >= {int(bound * 10**12)}/10^12")
    if bound <= Q(2866035, 10**6):
        raise ArithmeticError("target not certified")
    return bound


if __name__ == "__main__":
    run()
