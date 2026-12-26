"""Recheck PACKING.md with monotone Riemann sums and labelled permutations.

Run python -B packing_audit.py. Standard library only. The lower bound on
K is rigorous. The finite permutation experiments test the proof of the
packing inequality but make no claim to cover arbitrary candidate families.
"""

from collections import defaultdict
from decimal import Decimal as D, ROUND_FLOOR, localcontext
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, permutations
from math import factorial


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def laplace(n):
    # T(m/n) is decreasing in u at the integrand level, since H' <= 1.
    # Right endpoint sums through 16 suffice. Dyadic abscissae are exact.
    # At u=j/q the m dependence is r_m**j, so evaluate one polynomial
    # at each r_m by Horner, rounding all the products towards zero.
    q, scale = 1024, 10**17
    check(n == 1024, "dyadic mesh required")
    H, coefficients = D(0), []
    for j in range(1, 16 * q + 1):
        x = D(2 * j - 1) / (2 * q)
        # H' is a mixture of exponentials, hence convex. Integrate
        # H' on each cell by its midpoint as a lower bound for H.
        H += (D(1) - (-x).exp().next_plus()) / x / q
        coefficients.append(int((H - D(j) / q).exp().next_minus() * scale))
    coefficients.reverse()
    result = []
    for m in range(2 * n + 1):
        ratio = int((D(-m) / (n * q)).exp().next_minus() * scale)
        check(0 < ratio <= scale, "ratio")
        value = 0
        for w in coefficients:
            value = (value + w) * ratio // scale
        result.append(D(value) / (scale * q))
    return result


def credit(T, n):
    # Directly bound (1/(1+a)+1/(1+b))*T(a+b)*h(a,b) on
    # i/n < a < (i+1)/n, j/n < b < (j+1)/n. No change of variables
    # or convexity in a,b. The excluded grid lines have measure zero.
    one, half = D(1), D("0.5")
    inv = [D(n) / (n + k + 1) for k in range(n)]
    area = D(0)
    for i in range(n):
        # Upper bound on a*floor(1/a), using floor(1/a) < n/i for i>0.
        fraction = min(one, D((i + 1) * ((n - 1) // i)) / n) if i else one
        for j in range(i, n):
            # G is increasing in a and decreasing in b. Use the
            # lower-left a and upper-right b, even on a triangle.
            G = D((n + i) * n) / ((2 * n + i + j + 1) * (n + j + 1 - i))
            # Write h as a nonnegative sum to avoid subtracting a
            # rounded-down approximation to G with an incorrect sign.
            h = fraction * G + (one - fraction) * half
            area += (inv[i] + inv[j]) * T[i + j + 2] * h * (half if i == j else one)
    return area / (n * n)


def constant():
    # Decimal exp and ln round to nearest independently of the active
    # mode. Enclose those with a representable neighbour, using floor
    # rounding for the rest. The mass fractions in credit are dyadic.
    with localcontext() as ctx:
        ctx.prec, ctx.rounding = 42, ROUND_FLOOR
        one = D(1)
        k = 65536
        zeta = sum(one / (i * i) for i in range(1, k + 1))
        eg = k * sum(-one / i for i in range(1, k + 1)).exp().next_minus()
        L = sum((one + one / i).ln().next_minus() / (i + 1) for i in range(1, 8193))
        n = 1024
        T = laplace(n)
        A = T[0] - one - D(2).ln().next_plus()
        E = credit(T, n)
        check(min(zeta, eg, L, A, E) > 0, "positive terms")
        K = zeta * eg * (one + L + A + E)
        print("A >=", A, "E >=", E, "K >=", K, flush=True)
        check(K > D("2.45"), "constant")


# Unit, separation and interval width in integer coordinates.
U, EPS, ETA = 31 * 1024, 2 * 1024, 1


def allowed(x):
    return EPS <= x <= U and all(
        abs(i * x - U) > 6 * i * ETA for i in range(1, U // (EPS - 6 * ETA) + 1)
    )


@lru_cache(None)
def requested(values):
    # One separate weight per unordered last pair. Return integers
    # indexing that pair so repeated labels elsewhere stay distinct.
    loss = F(10 * ETA, EPS)
    if len(values) == 1:
        return [((), (1 - loss) / (1 + U // values[0]))]
    d = U + 4 * ETA
    terms = []
    for i, j in combinations(range(len(values)), 2):
        a, b = values[i], values[j]
        check(a + EPS <= b, "pair order")
        G = F((U + a) * U, (2 * U + a + b) * (U + b - a))
        h = F(1, 2) - F(a * (U // a), U) * (F(1, 2) - G)
        rest = values[:i] + values[i + 1 : j] + values[j + 1 :]
        rate = d + a + b
        W = sum(
            (-1) ** r * F(rate, rate + sum(group))
            for r in range(len(rest) + 1)
            for group in combinations(rest, r)
        )
        P = W * F(a * b, rate) * (F(1, d + a) + F(1, d + b))
        terms.append(((i, j), (1 + h - loss) * P))
    return terms


def candidates(pool):
    # Include every eligible subset in the given mass window.
    buckets = defaultdict(list)
    for r in range(1, len(pool) + 1):
        for ids in combinations(range(len(pool)), r):
            values = tuple(pool[i] for i in ids)
            if sum(pool) - sum(values) > U:
                continue
            if any(abs(a - b) < EPS for a, b in combinations(values, 2)):
                continue
            buckets[sum(values)].append(frozenset(ids))
    for low, group in buckets.items():
        family = group + buckets.get(low + ETA, [])
        if len(family) > 1:
            yield family


def families():
    labels = [
        1024 * k + offset
        for k in (3, 5, 7, 9, 12, 14, 17, 19, 21, 24, 26, 29)
        for offset in (0, 1)
        if allowed(1024 * k + offset)
    ]
    total = mixed = repeat = close = 0
    worst = F()
    for size in range(2, 6):
        for pool in combinations_with_replacement(labels, size):
            for fam in candidates(pool):
                total += 1
                mixed += len(set(map(len, fam))) > 1
                repeat += len(set(pool)) < len(pool)
                close += any(abs(x - y) == 1 for x, y in combinations(pool, 2))
                weight = sum(
                    v for s in fam for _, v in requested(tuple(sorted(pool[i] for i in s)))
                )
                check(weight <= 1, (pool, fam, weight))
                worst = max(worst, weight)
    check(min(mixed, repeat, close) > 0, "test coverage")
    print(
        "Families",
        total,
        "mixed",
        mixed,
        "repeated",
        repeat,
        "near",
        close,
        "largest claim",
        worst,
        flush=True,
    )


def audit(pool, split=lambda z: F(U + z, 2 * U)):
    check(all(allowed(m) for m in pool), "invalid mass")
    fam = max(candidates(pool), key=len)
    check(set().union(*fam) == set(range(len(pool))), "inactive label")
    E = U + 3 * ETA - sum(pool) + max(sum(pool[i] for i in s) for s in fam)
    parts = (4 * E + EPS - 1) // EPS
    check(2 * ETA < F(E, parts) <= F(EPS, 4), "artificial element")
    pool = pool + (F(E, parts),) * parts
    check(len(pool) <= 8, "too many permutations")
    prob, successes = {}, {}
    origins, received = defaultdict(list), defaultdict(F)
    for order in permutations(range(len(pool))):
        remaining, p = sum(pool), F(1)
        for i in order:
            p *= F(pool[i], remaining)
            remaining -= pool[i]
        prob[order] = p
        matches = [s for s in fam if frozenset(order[: len(s)]) == s]
        check(len(matches) <= 1, "two successes")
        if not matches:
            continue
        s = matches[0]
        r = len(s)
        pair = frozenset(order[r - 2 : r]) if r >= 2 else frozenset()
        successes[order] = s, pair
        received[s, pair] += p
        if abs(pool[order[r]] - pool[order[r - 1]]) > ETA:
            target = order[: r - 1] + (order[r], order[r - 1]) + order[r + 1 :]
            origins[target].append(order)
    check(len(prob) == factorial(len(pool)) and sum(prob.values()) == 1, "mass")
    doubles = 0
    for failure, sources in origins.items():
        check(failure not in successes, "swap did not fail")
        check(len(sources) in (1, 2), "too many sources")
        if len(sources) == 1:
            received[successes[sources[0]]] += prob[failure]
            continue
        doubles += 1
        short, long = sorted(sources, key=lambda a: len(successes[a][0]))
        j = len(successes[short][0])
        check(len(successes[long][0]) == j + 1, "non-consecutive sources")
        x, y, z = (pool[i] for i in failure[j - 1 : j + 2])
        check(abs(y - x - z) <= ETA, "two-source relation")
        share = split(z)
        check(0 <= share <= 1, "bad share")
        received[successes[short]] += prob[failure] * share
        received[successes[long]] += prob[failure] * (1 - share)
    check(sum(received.values()) <= 1, "over-allocation")
    for s in fam:
        ordered = sorted(s, key=lambda i: pool[i])
        for ij, value in requested(tuple(pool[i] for i in ordered)):
            pair = frozenset(ordered[k] for k in ij)
            check(received[s, pair] >= value, (pool, s, pair, received[s, pair], value))
    print("Permutations", len(prob), "candidates", len(fam), "two-source failures", doubles)
    return doubles


if __name__ == "__main__":
    constant()
    families()
    doubles = 0
    for labels, direction in [
        ((9, 21, 30), (1, 0, 0)),
        ((7, 7, 24, 24), (1, 0, 0, -1)),
        ((5, 9, 16, 30), (1, 0, 0, 0)),
        ((5, 9, 21, 30), (0, 1, 0, 0)),
    ]:
        for offset in (0, 1):
            double_pool = tuple(m * 1024 + offset * d for m, d in zip(labels, direction))
            doubles += audit(double_pool)
    check(doubles > 0, "double sources not exercised")
    print("All checks passed.")
