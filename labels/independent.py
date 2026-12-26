"""Reproduce the finite check in FOUR_LABELS.md in positive increments.

Run with Python 3.10+ and the standard library. No data files are needed.
Only integer arithmetic is used. There is no symmetric-difference test.
The branch order and the linear algebra differ from cover.py.
"""

from collections import Counter
from itertools import combinations
from math import gcd


def extend(basis, row):
    """Append an independent equation, or return the unchanged basis."""
    for pivot, old in basis:
        a, b = row[pivot], old[pivot]
        if a:
            d = gcd(a, b)
            a, b = a // d, b // d
            row = tuple(b * x - a * y for x, y in zip(row, old))
    if not any(row):
        return basis
    d = gcd(*row)
    row = tuple(v // d for v in row)
    pivot = min((j for j, x in enumerate(row) if x), key=lambda j: abs(row[j]))
    return basis + [(pivot, row)]


def possible(w, z):
    # A nonzero difference must take both signs to annihilate a positive vector.
    if w < z:
        return any(u > v for u, v in zip(w, z))
    return w > z and any(u < v for u, v in zip(w, z))


def audit(n):
    stats = Counter()
    # Write x_i = y_0 + ... + y_i, where y_j > 0. The coefficient of y_j
    # in an edge sum is the number of its vertices with index at least j.
    pairs = list(combinations(range(n), 2))
    edges = [s for k in (4, 3, 2) for s in combinations(range(n), k)]
    weights = [tuple(sum(v >= j for v in s) for j in range(n)) for s in edges]
    incidence = [sum(1 << j for j, (u, v) in enumerate(pairs) if u in s and v in s) for s in edges]
    rows = [sum(1 << i for i, e in enumerate(incidence) if (e >> j) & 1) for j in range(len(pairs))]
    comp = [sum(1 << i for i, w in enumerate(weights) if possible(w, z)) for z in weights]
    labels = [tuple(int(i >= j) for j in range(n)) for i in range(n)]

    def walk(basis, cols, pool, chosen, first):
        stats["visited"] += 1
        if not cols:
            stats["covers"] += 1
            # The difference equations must span no nonzero combination
            # of the labels within one edge. The change to increments is
            # invertible. The minor bound in FOUR_LABELS.md applies back
            # in the original coordinates, not to the integer rows here.
            for i in chosen:
                augmented = basis
                for j in edges[i]:
                    result = extend(augmented, labels[j])
                    if result is augmented:
                        return
                    augmented = result
            raise ArithmeticError("surviving cover", n, [edges[i] for i in chosen])

        # Choose a pair with fewest options. Break ties in descending order.
        count = len(edges) + 1
        left = cols
        while left:
            bit = left.bit_length() - 1
            left ^= 1 << bit
            options = pool & rows[bit]
            t = options.bit_count()
            if not t:
                return
            if t < count:
                take, count = options, t

        # In a hypothetical family, follow its first available option.
        while take:
            i = take.bit_length() - 1
            take ^= 1 << i
            pool ^= 1 << i
            if first is None:
                walk([], cols & ~incidence[i], pool & comp[i], [i], weights[i])
                continue
            new = extend(basis, tuple(x - y for x, y in zip(weights[i], first)))
            # The first edge supplies a common sum, so rank in differences
            # is one less than with an augmented column. Some four-edge
            # must be present in the full family, possibly still unchosen.
            if len(new) > n - 4:
                stats["rank"] += 1
                continue
            if new is not basis:
                _, r = new[-1]
                if max(r) <= 0 or min(r) >= 0:
                    stats["sign"] += 1
                    continue
            walk(new, cols & ~incidence[i], pool & comp[i], chosen + [i], first)

    walk([], (1 << len(rows)) - 1, (1 << len(edges)) - 1, [], None)
    return stats


if __name__ == "__main__":
    print("n visited covers rank_rejections sign_rejections")
    for n in range(5, 12):
        counts = audit(n)
        if counts["covers"] != (0, 1, 1, 6, 7, 181, 693)[n - 5]:
            raise ArithmeticError(("candidate count", n, counts))
        if counts["visited"] != (16, 52, 233, 1279, 9159, 87245, 1008306)[n - 5]:
            raise ArithmeticError(("node count", n, counts))
        print(n, counts["visited"], counts["covers"], counts["rank"], counts["sign"], flush=True)
    print("No surviving covers.")
