"""Integer comparisons for the coefficient in FOUR_LABELS.md. Standard library only."""

from fractions import Fraction as Q
from math import comb

S = 10**22


def lower(y):
    return Q(y.numerator * S // y.denominator, S)


def log_ratio(a, b):
    # For 1 <= a/b <= 2 the omitted tail in twice atanh(t) is nonnegative.
    t = Q(a - b, a + b)
    if not 0 <= t <= Q(1, 3):
        raise ArithmeticError("logarithm range")
    return lower(2 * sum(t**j / j for j in range(1, 26, 2)))


def exp_neg(x):
    if not 0 < x < 16:
        raise ArithmeticError("exponential range")
    val = Q(1)
    for k in range(17, 0, -1):
        val = 1 - val * x / (32 * k)
    if val <= 0:
        raise ArithmeticError("Taylor sign")
    return lower(val**32)


def numbers():
    n = 200000
    harmonic = Q(sum((S + i - 1) // i for i in range(1, n + 1)), S)
    gamma = n * exp_neg(harmonic - Q(1, 2 * (n + 1)))
    zeta = Q(sum(S // (i * i) for i in range(1, n + 1)), S) + Q(1, n + 1)
    ell = 2048
    L = sum(lower(log_ratio(i + 1, i) / (i + 1)) for i in range(1, ell + 1)) + Q(1, ell + 2)
    I2 = 2 * log_ratio(4, 3)
    I3 = Q(9, 4) * log_ratio(32, 27)
    I4 = Q(16, 9) * log_ratio(4096, 3645)
    K = lower(gamma * zeta * (1 + L + I2 + I3 + I4))
    if min(gamma, zeta, L, I2, I3, I4) <= 0 or K <= Q(272779, 100000):
        raise ArithmeticError("coefficient")
    for name, x in zip(
        ("exp(-Euler gamma)", "zeta(2)", "L", "I2", "I3", "I4", "K"),
        (gamma, zeta, L, I2, I3, I4, K),
        strict=True,
    ):
        print(name, ">=", int(x * 10**10), "/ 10^10")
    return K


def supports():
    b = Q(256, 27)
    for n in range(12, 14):
        a = Q(27, 2) + Q(128 * (n - 2), 3 * n)
        d = 9 * (n - b) / 2
        if not (a > d + 24 and a + 4 - (a - d + 24) / n < 4 * n):
            raise ArithmeticError("two largest small cases")
    for n in range(14, 17):
        if not 4 + 27 * Q(comb(n, 2), n**2) + 256 * Q(comb(n, 3), n**3) < 3 * n + b:
            raise ArithmeticError("large case")
    if not 4 + Q(27, 2) + Q(256, 6) < 3 * 17 + b:
        raise ArithmeticError("tail")
    print("Rational comparisons for supports of size at least 12 passed.")


if __name__ == "__main__":
    supports()
    numbers()
