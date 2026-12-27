"""Independent check of the weighted coefficient using FLINT rational polynomials and Arb.

Run python -I -B audit.py --compare in this directory with python-flint 0.8.0.
The optional comparison reads the candidate only after computing the independent bound.
"""

import sys
from math import comb, factorial as fac
from pathlib import Path
from runpy import run_path

from flint import arb, ctx, fmpq as Q, fmpq_poly as Poly

ctx.threads = 1
ctx.prec = 640
T = Poly([2, 1])  # polynomial variable w = T-2


def rounded(m):
    head = arb(1) / 2 + sum(arb(Q(i + 1, i)).log() / (i + 2) for i in range(1, m + 1))
    # log(1+1/i) = -log(1-1/(i+1)) >= 1/(i+1) + 1/(2(i+1)^2).
    # The second term after division by i+2 is >= 1/(2(i+2)^3).
    return head + Q(1, m + 2) + Q(1, 4 * (m + 3) ** 2)


def strip(k):
    # Condition on the second largest u and largest v, u <= v.
    # The other k-2 variables must be <=u with sum < 2-2(u+v) to fail.
    # After j upper-bound violations integrate (2-(j+2)u-2v)_+^(k-2)/(k-2)!
    # over 0 <= u <= v <= 1, then multiply by k(k-1).
    fail = sum(
        (-1) ** j * comb(k - 2, j) * Q(2 ** (k - 1), (j + 4) * fac(k - 2)) for j in range(k - 1)
    )
    return (Q(2**k - k, fac(k)) - fail) / fac(k - 1)


def convolve(terms):
    # A term (b,n): P represents P(w)*(d-b*w)_+^n/n!, d = k-2-j.
    # Convolve once in d against (2+z)*1_[0,w](z), using two primitives.
    new = {}
    for (b, n), P in terms.items():
        for key, coef in (
            ((b, n + 1), 2),
            ((b, n + 2), 1),
            ((b + 1, n + 1), -T),
            ((b + 1, n + 2), -1),
        ):
            new[key] = new.get(key, Poly()) + P * coef
    return new


def high_row(k, last):
    # Reflect the low variables back to y_i in [0,1] and sum them by density.
    # The relation is sum(low y_i) + sum(high z_i) = k-2-w.
    # Inclusion-exclusion for the upper bounds y_i <= 1 supplies j.
    terms = {(1, k - 1): Poly([1])}
    for ell in range(last + 1):
        total = arb(0)
        for j in range(k - 2):
            d = k - 2 - j
            for b in range(1, ell + 2):
                # Combine all terms with the same interval [0,d/b].
                F = Poly()
                for (idx, n), P in terms.items():
                    if idx == b:
                        F += P * Poly([d, -b]) ** n / fac(n)
                A, B = divmod(F, T)
                endpoint = Q(d, b)
                integ = A.integral()(endpoint) + B[0] * arb(1 + endpoint / 2).log()
                total += (-1) ** j * comb(k, j) * integ
        yield total * Q(2 * (k + 2 * ell), fac(k) * fac(ell) * 4**ell)
        terms = convolve(terms)


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions for this independent check.")
    R = rounded(2048)
    eg = (-arb.const_euler()).exp()
    z2 = arb.pi() ** 2 / 6
    coefficient = 1 + R
    rows = {}
    print("Lower estimate for R", R.str(32))
    for k in range(2, 14):
        L = strip(k)
        H = list(high_row(k, 6)) if k >= 3 else []
        assert L > 0 and all(x > 0 for x in H)
        rows[k] = (L, H)
        row = arb(L) + sum(H)
        print(k, row.str(32))
        coefficient += row
    lower = eg * z2 * coefficient
    print("Lower estimate for K", lower.str(32))
    assert lower > Q(2961879134879, 10**12)
    if "--compare" in sys.argv:
        candidate = run_path(str(Path(__file__).resolve().with_name("check.py")))
        asq = lambda x: Q(x.numerator, x.denominator)
        old_eg, old_z2, _ = candidate["old"]["constants"]()
        assert eg > asq(old_eg) and z2 > asq(old_z2)
        assert R > asq(candidate["rounded"]())
        gaps = []
        for k, (L, H) in rows.items():
            assert L == asq(candidate["strip"](k))
            for ell, exact in enumerate(H):
                gap = exact - asq(candidate["high"](k, ell))
                assert gap > 0, (k, ell, gap)
                gaps.append(gap)
        print("All 12 strip terms agree exactly. All 77 high terms lie above the checker.")
        print("Sum of high-term gaps", sum(gaps).str(32))


if __name__ == "__main__":
    main()
