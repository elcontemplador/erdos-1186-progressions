"""Small independent examples and tests that the packing checks can fail."""

from contextlib import redirect_stdout
from fractions import Fraction as F
import io
from itertools import product
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import packing_audit as audit
import packing_check as cert


def require(cond, reason):
    if not cond:
        raise AssertionError(reason)


def bit_count(k, n, x):
    bits = (1 << n) - 1
    total = 0
    for d in range(1, (n - 1) // (k - 1) + 1):
        red = x
        blue = x ^ bits
        for j in range(1, k):
            red &= x >> (j * d)
            blue &= (x ^ bits) >> (j * d)
        total += (red | blue).bit_count()
    return total


def direct(k, word):
    n = len(word)
    return sum(
        len(set(word[a : a + k * d : d])) == 1
        for a in range(n)
        for d in range(1, n)
        if a + (k - 1) * d < n
    )


def small():
    for k in (3, 4):
        counts = []
        for n in range(1, 17):
            vals = [bit_count(k, n, x) for x in range(1 << n)]
            if n <= 12:
                for x, w in enumerate(product((0, 1), repeat=n)):
                    # The tuple is in reverse spatial order, preserving APs.
                    require(vals[x] == direct(k, w), (w, k))
            counts.append(min(vals))
        print("Minima through 16 for k =", k, counts)
        if k == 3:
            require(counts[:9] == [0] * 8 + [1], "threshold for triples")
    require(bit_count(3, 5, 0) == 4, "all red on five points")


def host_checks(n, m, k, step_weight):
    """Charge all inner pairs directly and reject a multiple charge."""
    charges = {}
    for t, w in step_weight.items():
        blocks = 0
        for r in range(1, t + 1):
            chain = range(r, n + 1, t)
            for i in range(0, len(chain) - m + 1, m):
                block = chain[i : i + m]
                blocks += 1
                for j in range(1, (m - 1) // (k - 1) + 1):
                    for a in range(m - (k - 1) * j):
                        key = block[a], t * j
                        charges[key] = charges.get(key, 0) + w
        require(blocks >= t * (n // (m * t)), "short block count")
    if max(charges.values()) > 1:
        raise ValueError("multiple charge")
    return len(charges)


def rejects(f, reason):
    try:
        f()
    except ValueError as ex:
        require(str(ex) == reason, ("unexpected failure", str(ex), reason))
    else:
        raise AssertionError("checker accepted " + reason)


def main():
    small()
    require(host_checks(120, 9, 3, {3: F(1, 2), 6: F(1, 2), 11: 1}) > 0, "blocks")
    rejects(lambda: host_checks(120, 9, 3, {3: 1, 6: 1, 11: 1}), "multiple charge")
    pool = tuple(1024 * i for i in (9, 21, 30))
    require(audit.audit(pool) > 0, "no ambiguous swap")
    with redirect_stdout(io.StringIO()):
        requested = audit.requested

        def doubled(values):
            return [(ij, 2 * v) for ij, v in requested(values)]

        with patch.object(audit, "requested", doubled):
            try:
                audit.audit(pool)
            except ValueError as ex:
                require(isinstance(ex.args[0], tuple) and len(ex.args[0]) == 5, "wrong rejection")
            else:
                raise AssertionError("overpriced family passed")
        rejects(lambda: audit.audit(pool, split=lambda z: F(11, 10)), "bad share")
        with patch.object(cert, "credit", lambda t: F(22, 100)):
            rejects(cert.lower_bound, "threshold")
        with patch.object(cert, "laplace", lambda: [F(2)]):
            rejects(cert.lower_bound, "shorter version")
    print(
        "PASS. Rejected a double charge, inflated weights, an invalid split and two deficient bounds."
    )


if __name__ == "__main__":
    main()
