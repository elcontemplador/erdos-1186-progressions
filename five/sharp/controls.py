"""Boundary, negative and direct checks for the two arithmetic verifiers."""
from fractions import Fraction
from hashlib import sha256
from math import ceil, gcd
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import weights as a
import independent as b
import estimate as c

if not __debug__:
    raise RuntimeError("Run without -O")

W = a.W


def tables():
    assert sha256(a.PLAN.read_bytes()).hexdigest() == (
        "dcdae8ec56bfa2d849cc1286610b07a35e8c9f5311d0e3e62508ec964bcbba07")
    assert a.PRIMES == b.PRIMES and a.DENSITY == b.MU and W == b.W
    assert a.KINDS.keys() == {str(w) for w in (*b.EARLY, *b.PLAIN)} | b.SPECIAL.keys()
    count = 0
    for level in (15, 16, 17):
        for short in (True, False):
            kinds = a.inputs(level, gains=not short)
            for key, (w, credit, extra) in kinds.items():
                width, h, rates = b.rule(key, level, short)
                assert (w, credit) == (width, h)
                for j in range(1, 47):
                    lhs = Fraction(a.price(extra, j), a.UNITS)
                    rhs = Fraction(rates[j-1], b.UNIT) if j <= len(rates) else 0
                    assert lhs == rhs
                    count += 1
    print("Charge comparisons", count)


def inspect(which, mode, size, rows):
    if which == "primary":
        data = [" ".join(map(str, r)) for r in rows]
        [(t, x, y, parsed)] = a.bands([f"{mode} {size} {size+1}", *data])
        if mode == "P":
            return a.position(x, parsed, a.inputs(17))
        return a.periodic(parsed, a.inputs(17))(x)
    if mode == "P":
        return b.positional(rows, size, 17)
    return b.periodic(rows, 17)(size)


def boundaries():
    failures = 0

    def check(mode, size, rows, expected=None):
        nonlocal failures
        for which in ("primary", "second"):
            try:
                result = inspect(which, mode, size, rows)
            except (ArithmeticError, AssertionError):
                if expected is not None:
                    raise
                failures += 1
            else:
                if result != expected or expected is None:
                    raise ArithmeticError((which, mode, size, rows, expected, result))

    # The *only* common physical step is 1*46 = 46*1.
    # A row weight increased by just 1/W makes a step overweight.
    for mode in ("P", "R"):
        def row(u, key, z, value):
            if mode == "P":
                return u, key, z, value
            return u, key, 1, 1, value
        def combined(h):
            return [row(1, "196Q", 0, W), row(46, "178", 0, h)]
        size = 178*46
        if mode == "P":
            expected = 17 + 23
        else:
            expected = 17*((size-196)//192 + 1) + 23
        check(mode, size, combined(W//2), expected)
        check(mode, size, combined(W//2 + 1))
        check(mode, size, [row(47, "178", 0, W//10)])
        check(mode, size, [row(0, "178", 0, 1)])
        check(mode, size, [row(1, "178", 0, -1)])
        check(mode, size, [row(1, "178", 0, 0)])
        check(mode, size, [row(1, "178", 0, W+1)])
        check(mode, size, [row(1, "178", 0, W), row(1, "179", 0, 1)])
    check("P", 8200, [(1, "196Q", 0, W), (46, "178", 12, W)], 17 + 46)
    check("P", 8200, [(1, "196Q", 0, W), (46, "178", 11, W)])
    check("P", 355, [(2, "178", 0, W)])
    check("P", 356, [(2, "178", 0, W)], 2)
    check("P", 356, [(2, "178", -1, W)])
    check("P", 356, [(2, "178", 1, W)])
    check("R", 180, [(1, "178", 7, 25, W)])
    check("R", 180, [(1, "178", 1, 0, W)])
    check("R", 180, [(1, "178", 0, 1, W)])
    print("Expected rejections across both programs", failures)


def starts():
    # Build starts by literal congruences, including the last partial block.
    count = 0
    for key in ("178", "185", "196Q", "198", "236", "312"):
        w, score, _ = a.KINDS[key]
        for u in (1, 2, 5, 46):
            for m, e in ((1, w-4), (7, 21), (w-4, 1), (2, 2)):
                row = [(u, key, m, e, W//3)]
                fn1, fn2 = a.periodic(row, a.KINDS), b.periodic(row, 17)
                allowed = {i*e for i in range(m)}
                sizes = {0, 1, u*(w-1)}
                for q in (0, 1, 3):
                    for j in (0, min(m-1, 2), m-1, m):
                        size = u*(w-1 + q*(w-4) + j*e)
                        sizes.update((size-1, size, size+1, size+u-1, size+u))
                seen = first = 0
                for size in sorted(sizes):
                    end = max(0, size-u*(w-1))
                    seen += sum((z//u) % (w-4) in allowed for z in range(first, end))
                    first = end
                    assert a.repeat(size, u, w, m, e) == seen
                    expected = ceil(Fraction(seen*score*(W//3), W*m))
                    assert fn1(size) == fn2(size) == expected
                    count += 1
    print("Periodic sizes", count)


def chains():
    # Artificial staircase to test the chain count independently of the plan.
    jumps = [(178, 1), (181, 3), (196, 12), (198, 2), (312, 2)]
    r, d = c.rough(1000)
    count = 0
    for n in [0, 177, 178, 179, 197, 198, 311, 312, 313, 32517, 100000]:
        direct = 0
        for s in range(1, n//177 + 1):
            if gcd(s, b.WHEEL) != 1:
                continue
            for site in range(1, s+1):
                direct += sum(h for length, h in jumps if site+(length-1)*s <= n)
        assert direct == c.exact(n, jumps, r, d)
        count += 1
    print("Literal chain sums", count)


if __name__ == "__main__":
    tables()
    boundaries()
    starts()
    chains()
