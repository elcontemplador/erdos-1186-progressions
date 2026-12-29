"""Check the increment via simplex order statistics and iterated unit integrals."""
from fractions import Fraction as R
from functools import cache
from math import factorial as fac

GRID = 256
SCALE = 10**19


@cache
def cube(n, q, shift):
    # Integral of (sum of n uniform variables - shift/GRID)_+ ** q.
    if not n:
        return R(max(0, -shift), GRID)**q
    if n * GRID <= shift:
        return R(0)
    return (cube(n - 1, q + 1, shift - GRID) - cube(n - 1, q + 1, shift)) / (q + 1)


@cache
def peak(n):
    h = sum(R(1, i) for i in range(1, n + 1))
    g = sum(R(1, i*i) for i in range(1, n + 1))
    first = h / n
    second = (h*h + g) / (n * (n + 1))
    return (1 - first) / fac(n), (first - second) / fac(n)


def check():
    count = 0
    sums = [0] * 11
    for j in range(1, GRID + 1):
        right = 2 * GRID + j
        left = right - 1
        z = R(left - GRID, left + GRID)
        ell_a = R(0)
        for i in range(11, 0, -2):
            ell_a = ell_a * z * z + R(2, i)
        ell_a *= z
        a, b = R(left, GRID), R(right, GRID)
        for k in range(3, 11):
            if k * GRID <= right:
                continue
            for high in range(1, 5):
                c0, c1 = peak(high + 1)
                volume = cube(k, high + 1, right) * c0
                offset = cube(k, high + 2, right) * c1
                if min(volume, offset) <= 0:
                    raise ArithmeticError("empty")
                mean = b + offset / volume
                term = volume / mean * (k + a * high)
                term /= GRID * b**(high + 1) * fac(k) * fac(high)
                for middle in range(6):
                    if (right - GRID)**2 * (middle + high) <= GRID**2 * (k + middle + high):
                        sums[k] += (term * SCALE) // 1
                        count += 1
                    term *= ell_a / (middle + 1)
    print("Terms", count, "rows", sums[3:], "total", sum(sums))
    if sum(sums) != 8805079285442291:
        raise ArithmeticError("unexpected increment")
    bound = R(3001393898774, 10**12) + R(923, 1000) * R(sum(sums), SCALE)
    if bound <= R(30022, 10000):
        raise ArithmeticError("target")
    print("Using the stated base and 0.923 multiplier", bound)


if __name__ == "__main__":
    check()
