"""Independent positive quadrature for INTEGRALS.md, using python-flint 0.8.0.

Run python -I -B quadrature.py. Use --compare for the older convolution audit.
"""

from functools import cache
from math import factorial as fac
from pathlib import Path
from runpy import run_path
import sys

from flint import arb, ctx, fmpq as Q

ctx.threads = 1
ctx.prec = 160
NODES = 22
EPS = Q(1, 10**20)


def slices(t, sums, weight):
    # Density at s = j-h*t of k units, a plain spans [0,t] and b weighted
    # spans [0,t], each weighted by 2+z. Use the tangential flux identity.
    @cache
    def density(k, a, b, j, h):
        s = j - h * t
        length = k + (a + b) * t
        if s < 0 or s > length:
            return arb(0)
        if not (0 < s < length):
            raise ArithmeticError("node not separated from a knot")
        if k + a + b == 1:
            return 2 + s if b else arb(1)
        p = s / length
        q = 1 - p
        total = arb(0)
        if k:
            total += k * (p * density(k - 1, a, b, j, h) + q * density(k - 1, a, b, j - 1, h))
        if a:
            total += a * t * (p * density(k, a - 1, b, j, h) + q * density(k, a - 1, b, j, h + 1))
        if b:
            total += (
                b
                * t
                * (
                    2 * p * density(k, a, b - 1, j, h)
                    + (2 + t) * q * density(k, a, b - 1, j, h + 1)
                )
            )
            total += b * (2 + p * t) * density(k, a + 1, b - 1, j, h)
        return total / (k + a + 2 * b - 1)

    for k, ell in sums:
        if t < k - 2:
            sums[k, ell] += weight * density(k, 0, ell, k - 2, 1)
    density.cache_clear()


def integrate():
    # A common partition includes all possible knots for all 77 terms.
    cuts = sorted({Q(j, h) for j in range(12) for h in range(1, 8)})
    nodes = [arb.legendre_p_root(NODES, i, weight=True) for i in range(NODES)]
    sums = {(k, m): arb(0) for k in range(3, 14) for m in range(7)}
    for left, right in zip(cuts, cuts[1:]):
        if 10 * (right - left) > 4 + left + right:
            raise ArithmeticError("denominator variation")
        for root, wt in nodes:
            t = (right + left + root * (right - left)) / 2
            if not (left < t < right and wt > 0):
                raise ArithmeticError("quadrature rule")
            slices(t, sums, wt * (right - left) / 2 / (2 + t))
    for (k, m), x in sums.items():
        factor = Q(2 * (k + 2 * m), fac(k) * fac(m) * 4**m)
        sums[k, m] = (x * factor * (1 - EPS)).union(x * factor / (1 - EPS))
    return sums


def rows(H):
    for k in range(2, 14):
        L = (Q(2**k - k, fac(k)) - Q(3 * 2**k, fac(k + 2))) / fac(k - 1)
        yield k, L, [H[k, m] for m in range(7)] if k >= 3 else []


def decimal(x):
    # Require a single rounded result at 13 significant figures.
    x = arb(x)
    if not x > 0:
        raise ArithmeticError("expected a positive entry")
    e = 0
    while x < 1:
        x *= 10
        e -= 1
    n = (x * 10**12 + Q(1, 2)).floor().unique_fmpz()
    if n is None or not 10**12 <= n < 10**13:
        raise ArithmeticError("ambiguous rounding")
    digits = str(n)
    return digits[0] + "." + digits[1:] + f"e{e:+03d}"


def csv(H):
    lines = ["k,L,H0,H1,H2,H3,H4,H5,H6"]
    for k, L, terms in rows(H):
        columns = list(map(decimal, terms)) if terms else [""] * 7
        lines.append(",".join([str(k), decimal(L), *columns]))
    return "\n".join(lines)


def report(H):
    strip = sum(L for k, L, row in rows(H))
    high = sum(H.values())
    m = 2048
    R = arb(1) / 2 + sum(arb(Q(i + 1, i)).log() / (i + 2) for i in range(1, m + 1))
    R += Q(1, m + 2) + Q(1, 4 * (m + 3) ** 2)
    factor = arb.pi() ** 2 / 6 * (-arb.const_euler()).exp()
    base = 1 + R + strip + high
    gain = Q(4278509242099534, 10**17)  # supplied by the separate pair grid
    for name, value in [
        ("sum L", strip),
        ("sum H", high),
        ("R lower expression", R),
        ("factor", factor),
        ("base series", base),
        ("base coefficient", factor * base),
        ("with pair grid", factor * (base + gain)),
    ]:
        print(name, arb(value).str(28))
    if not factor * base > Q(2961879134879, 10**12):
        raise ArithmeticError("base threshold")
    if not factor * (base + gain) > Q(3001393898774, 10**12):
        raise ArithmeticError("combined threshold")


def compare(H):
    other = run_path(str(Path(__file__).with_name("audit.py")))
    for k, L, row in rows(H):
        if L != other["strip"](k):
            raise ArithmeticError(("strip", k))
        if row:
            for m, y in enumerate(other["high_row"](k, 6)):
                if not row[m].contains(y):
                    raise ArithmeticError(("high", k, m))
    print("All 12 exact strip terms and 77 convolution enclosures agree.")


if __name__ == "__main__":
    H = integrate()
    table = csv(H)
    print(table)
    if table != Path(__file__).with_name("terms.csv").read_text(encoding="ascii").strip():
        raise ArithmeticError("table mismatch")
    report(H)
    if "--compare" in sys.argv:
        compare(H)
