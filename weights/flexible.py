"""Rational check of the increase in FLEXIBLE.md. Standard library only."""
from fractions import Fraction as Q
from functools import cache
from math import comb, factorial
from pathlib import Path
import runpy
import sys

UNIT = 10**19
CUTOFF = 256
RANGES = (range(3, 11), range(1, 5), range(6))
OLD = Q(3001393898774, 10**12)
TARGET = Q(30022, 10000)


@cache
def coefficient(ell, r):
    # Upper restrictions z_i <= y are imposed by inclusion-exclusion.
    return factorial(r) * sum(
        Q((-1)**j * comb(ell, j) * (ell * (j + 1) + j * (r + 1)),
          (j + 1)**(r + 2))
        for j in range(ell + 1)
    )


@cache
def moment(k, ell, b, r):
    d = k + ell + 1 + r
    return coefficient(ell, r) * sum(
        (-1)**i * comb(k, i) * max(0, k - i - b)**d
        for i in range(k + 1)
    ) / factorial(d)


@cache
def factor(k, ell, a, b):
    q = moment(k, ell, b, 0)
    h = moment(k, ell, b, 1)
    if min(q, h) <= 0:
        raise ArithmeticError(("mass", k, ell, b))
    return (
        (b - a) * (k + a * ell) * q**2
        / (factorial(k) * factorial(ell) * b**(ell + 1) * (b * q + h))
    )


@cache
def lower_log(a):
    w = (a - 1) / (a + 1)
    return 2 * sum(w**d / d for d in range(1, 12, 2))


def totals():
    for k in RANGES[0]:
        acc = 0
        for ell in RANGES[1]:
            for m in RANGES[2]:
                for j in range(CUTOFF):
                    a = 2 + Q(j, CUTOFF)
                    b = a + Q(1, CUTOFF)
                    if b >= k or (b - 1)**2 * (ell + m) > k + ell + m:
                        break
                    area = factor(k, ell, a, b) * lower_log(a)**m / factorial(m)
                    acc += int(UNIT * area)
        yield k, acc


def run(include_base=False):
    base = OLD
    root = Path(__file__).resolve().parents[1]
    if include_base:
        base = runpy.run_path(str(root / "pairs" / "check.py"))["run"]()
        if base < OLD:
            raise ArithmeticError("base")
    eg, z2, _ = runpy.run_path(str(root / "rank" / "rank_check.py"))["constants"]()
    if eg * z2 <= Q(923, 1000):
        raise ArithmeticError("constants")
    rows = list(totals())
    add = sum(s for k, s in rows)
    print("New lower sums by k", rows)
    print("Increase in the integral >=", add, "/", UNIT)
    gain = Q(add, UNIT)
    if gain <= Q(88, 100000):
        raise ArithmeticError("increase")
    bound = base + gain * eg * z2
    print("Conditional on the earlier coefficient" if not include_base else "With base checked")
    print("K >=", int(bound * 10**12), "/ 10^12")
    if bound <= TARGET:
        raise ArithmeticError("lower bound")
    return bound


if __name__ == "__main__":
    run("--base" in sys.argv)
