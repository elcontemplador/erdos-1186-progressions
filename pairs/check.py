"""Two replaceable labels. Deterministic lower sum and weight construction."""

import runpy
from fractions import Fraction as Q
from math import isqrt
from pathlib import Path

S = 10**9
SUM = 10**17


def up(a, b):
    return (a + b - 1) // b


def sqrt_up(n, d):
    return isqrt((n - 1) // d) + 1


def price(x, m, B, D, T):
    # All masses are in units of 1/D. Output in units of 1/S.
    if 3 * x >= B:
        return sqrt_up(S**3 * m * D**2, T * (B - x) ** 2)
    if 3 * m * x * S >= B * T:
        return sqrt_up(S**3 * 27 * m * x * D**2, T * 4 * B**3)
    return up(S * D * T, B * T - m * x * S)


def available(a, b, g, B, D, m, n, anchored, e, T):
    # a and b are the lower ends. The upper ends are a+1,b+1.
    if g < a:
        return T >= 0
    if T <= 0:
        return False
    s = price(a + 1, m, B, D, T) if g >= b else 0
    if anchored:
        s = max(s, sqrt_up(S**3 * D**2, T * (2 * D - a - 1) ** 2))
    t = price(b + 1, n, B, D, T) if g - e >= a else 0
    return (g - e) * max(s, t) + e * s <= S * D


def safe(a, b, D, w):
    s = a + b
    B = D + s
    for m in range(1, 2 + D // a):
        for n in range(1, 2 + (D - (m - 1) * a) // b):
            g = D - (m - 1) * a - (n - 1) * b
            T = S - m * n * w
            if T < 0:
                return False
            if g < a:
                continue
            anchored = m == n == 1
            if g < s:
                if not available(a, b, g, B, D, m, n, anchored, 0, T):
                    return False
                continue
            if T < S // 2 or not available(a, b, g - s, B, D, m, n, False, 0, T - S // 2):
                return False
            r = 3
            while True:
                e = b - (r - 2) * (a + 1) if b > (r - 1) * (a + 1) else 0
                t = T - up(S * g**r, B**r)
                if not available(a, b, g, B, D, m, n, anchored, e, t):
                    return False
                if not e:
                    break
                r += 1
    return True


def choose(a, b, D):
    # Largest integer product using the lower corner.
    den = max((1 + j) * (1 + (D - j * b) // a) for j in range(1 + D // b))
    hi = S // den
    if safe(a, b, D, hi):
        return hi
    lo = 0
    mid = 4 * a * b * S // (D + a + b) ** 2
    for i in range(5):
        w = (max(lo, mid) + hi) // 2
        if w >= hi:
            break
        if safe(a, b, D, w):
            lo = w
        else:
            hi = w
    return lo


def credit(a, b, D, w):
    # Separate convexity gives midpoint lower and corner-average upper values.
    if not w:
        return 0
    main = 8 * w * D * SUM // (S * (2 * a + 1) * (2 * b + 1) * (2 * (D - a) - 1))
    debit = sum(up(D * SUM, (D - i) * (D + i + j) ** 2) for i in (a, a + 1) for j in (b, b + 1))
    return max(0, main - debit)


def grid(D=1000):
    if D % 20:
        raise ValueError("mesh")
    gain = count = used = 0
    for a in range(D // 20, D // 2):
        for b in range(max(a + 1, D // 2 - a), D - 1 - a):
            x = choose(a, b, D)
            inc = credit(a, b, D, x)
            gain += inc
            count += 1
            used += int(inc > 0)
    print("Pairs", count, "boxes,", used, "positive,", gain, "/", SUM)
    if (count, used, gain) != (162050, 154206, 4278509242099534):
        raise ArithmeticError("grid discrepancy")
    return Q(gain, SUM)


def run():
    here = Path(__file__).resolve().parent
    calc = runpy.run_path(str(here.parent / "weights" / "check.py"))
    base = calc["run"]()
    eg, z2, _ = calc["old"]["constants"]()
    runpy.run_path(str(here / "two.py"))["run"]()
    result = base + eg * z2 * grid()
    print("K >=", int(result * 10**12), "/ 10^12")
    if result < Q(3001393898774, 10**12):
        raise ArithmeticError("target not certified")
    return result


if __name__ == "__main__":
    run()
