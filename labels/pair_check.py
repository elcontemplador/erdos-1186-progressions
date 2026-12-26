"""A rational lower bound on the constant in PAIRS.md. Standard library only."""

from fractions import Fraction as F
from functools import lru_cache

SCALE = 10**20


def down(x):
    return F((x.numerator * SCALE) // x.denominator, SCALE)


def up(x):
    return -down(-x)


def exp_neg(x):
    """Lower bound on exp(-x) by the odd Taylor polynomial at -x/32."""
    if not 0 <= x <= 20:
        raise ValueError("exponential argument")
    s = F(1)
    for k in range(19, 0, -1):
        s = 1 - s * x / (32 * k)
    if s <= 0:
        raise ValueError("Taylor sign")
    return down(s**32)


def log_bounds(i):
    """Bounds for log(1+1/i) using the series for twice atanh(1/(2i+1))."""
    t = F(1, 2 * i + 1)
    lo = 2 * sum(t**k / k for k in range(1, 23, 2))
    return down(lo), up(lo + 2 * t**23 / (23 * (1 - t * t)))


@lru_cache(None)
def H(t):
    """Integrate (1-exp(-v))/v up to t, using an upper even Taylor sum for exp."""
    x = F(1)
    s = F(0)
    for k in range(1, 81):
        x *= -t / k
        s -= x / k
    return down(s)


GRID = 480
FINE = 128


def laplace():
    """Lower bounds for T(m/GRID) for m from 0 through 2*GRID-1."""
    # For each u interval, replace H by the chord through its lower
    # endpoint values, then apply Jensen. The extra exponential factor
    # for each increment of m is constant, so round products down.
    ans = [0] * (2 * GRID)
    for i in range(16 * FINE):
        a, b = F(i, FINE), F(i + 1, FINE)
        first = exp_neg((a + b - H(a) - H(b)) / 2)
        ratio = exp_neg((a + b) / (2 * GRID))
        term = int(first * SCALE)
        step = int(ratio * SCALE)
        for m in range(2 * GRID):
            ans[m] += term
            term = term * step // SCALE
    return [F(v, SCALE * FINE) for v in ans]


def credit(T):
    # The midpoint sum m/GRID occurs GRID-abs(m-GRID) times.
    n = GRID
    value = sum((n - abs(m - n)) * T[m] / (n + m) for m in range(1, 2 * n))
    return down(2 * value / n)


def lower_bound():
    n = 32768
    # H_n - log(n) decreases to Euler's constant. The sum of 1/j^2
    # after n dominates the integral from n+1 to infinity.
    harmonic = F(sum((SCALE + i - 1) // i for i in range(1, n + 1)), SCALE)
    eg = n * exp_neg(harmonic)
    zeta = F(sum(SCALE // (i * i) for i in range(1, n + 1)), SCALE) + F(1, n + 1)
    # log(1+1/i)/(i+1) >= 1/(i+1)^2, so the discarded tail is >= 1/(N+2).
    N = 2048
    L = sum(down(log_bounds(i)[0] / (i + 1)) for i in range(1, N + 1)) + F(1, N + 2)
    T = laplace()
    b = credit(T)
    terms = [zeta, eg, L, b]
    if min(terms) <= 0:
        raise ValueError("sign")
    K = down(zeta * eg * (1 + L + b))
    for label, minimum in zip(["zeta(2)", "exp(-gamma)", "L", "B", "K"], terms + [K]):
        print(label, ">=", 10**10 * minimum // 1, "/ 10^10")
    if K <= F(25626, 10000):
        raise ValueError("threshold")
    upper_L = sum(up(log_bounds(i)[1] / (i + 1)) for i in range(1, N + 1)) + F(1, N + 1)
    rosa_upper = (
        F(15, 8) - log_bounds(2)[0] / 4 - log_bounds(3)[0] / 8 + upper_L - log_bounds(1)[0] / 2
    )
    # Relative to the general result in endpoints.md, both zeta(2)
    # and exp(-gamma) cancel. All numerator errors go down and all
    # denominator errors go up.
    if rosa_upper <= 0 or 1 + L + b <= F(1272, 1000) * rosa_upper:
        raise ValueError("comparison")
    factor = down((1 + L + b) / rosa_upper)
    print("Ratio to Rosa's endpoints.md >=", 10**8 * factor // 1, "/ 10^8")
    return K


if __name__ == "__main__":
    lower_bound()
