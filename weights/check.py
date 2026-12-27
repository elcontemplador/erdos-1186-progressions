"""Reproduce the rounded-weight lower bound. Python 3.10+ and the standard library."""

from fractions import Fraction as Q
from functools import cache
from math import comb, factorial as fac
from pathlib import Path
import runpy

old = runpy.run_path(str(Path(__file__).resolve().parents[1] / "rank" / "rank_check.py"))


def rounded(m=2048):
    # All edge sizes on which every pair exceeds one.
    total = Q(1, 2)
    for i in range(1, m + 1):
        total += old["down"](old["log_bounds"](i)[0] / (i + 2))
    return total + Q(1, m + 2) + Q(1, 4 * (m + 3) ** 2)


def strip(k):
    # 1 <= T <= 2 after subtracting the region covered by rounded().
    return (Q(2**k - k, fac(k)) - Q(3 * 2**k, fac(k + 2))) / fac(k - 1)


@cache
def moment(d, B, n, p):
    # Integral of T^(p-1) (d+2B-BT)^n/n! from 2 to 2+d/B.
    a = 2 * B + d
    if p:
        return sum(
            Q(
                comb(p - 1, i) * a ** (p - 1 - i) * (-1) ** i * d ** (n + 1 + i),
                (n + 1 + i) * B**p * fac(n),
            )
            for i in range(p)
        )
    # Integrate u^n/(a-u) by a positive series on [0,d].
    end = n + 144
    partial = sum(Q(d**j, j * a**j) for j in range(n + 1, end + 1))
    tail = Q(d ** (end + 1), (end + 1) * a**end * (a - d))
    return Q(a**n, fac(n)) * partial, Q(a**n, fac(n)) * (partial + tail)


def high(k, ell):
    # Exclude j failed upper bounds on the low variables and b on the high ones.
    value = Q(0)
    for j in range(k - 2):
        for b in range(ell + 1):
            sign = (-1) ** (j + b)
            count = comb(k, j) * comb(ell, b)
            for i in range(ell - b + 1):
                for v in range(b + 1):
                    mul = count * comb(ell - b, i) * comb(b, v) * 2 ** (ell - b - i)
                    p = b - v
                    entry = moment(k - j - 2, b + 1, k + ell + i + v - 1, p)
                    if p == 0:
                        entry = entry[0] if sign > 0 else entry[1]
                    value += sign * mul * entry
    return 2 * (k + 2 * ell) * value / (fac(k) * fac(ell) * 4**ell)


def run():
    eg, z2, _ = old["constants"]()
    base = rounded()
    value = 1 + base
    print("R >=", int(base * 10**12), "/ 10^12")
    for k in range(2, 14):
        parts = [strip(k)]
        if k >= 3:
            parts.extend(high(k, ell) for ell in range(7))
        if min(parts) <= 0:
            raise ArithmeticError(("unexpected sign", k))
        value += sum(parts)
        bound = eg * z2 * value
        print(
            f"k={k:2}  row >= {int(sum(parts) * 10**12):12d}/10^12  "
            f"K >= {int(bound * 10**12)}/10^12"
        )
    if bound < Q(2961879134879, 10**12):
        raise ArithmeticError("target not certified")
    return bound


if __name__ == "__main__":
    run()
