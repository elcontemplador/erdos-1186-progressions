"""Independent replay with raw sign masks, Simpson integration and reordered factors."""

import os

for name in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "BLIS_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
):
    os.environ[name] = "1"

from bisect import bisect_left, bisect_right
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path


import numpy as np


N, P, M, W = 32, 10_000, 5760, 10**7
SCALE = (30_000 * M) ** 2
LIMIT = 2**63 - 1
PAIRS = (((0, 1), (2, 3)), ((0, 2), (1, 3)), ((0, 3), (1, 2)))
STEPS = (1, 2, 4)


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def read(path):
    cert = json.loads(path.read_text(encoding="utf-8"))
    need(set(cert) == {"N", "channels", "diagonal"}, "unexpected certificate")
    need(type(cert["N"]) is int and cert["N"] == N, "unexpected N")
    rows, diag = cert["channels"], cert["diagonal"]
    need(len(rows) == 3 and all(len(r) == N + 1 for r in rows), "knot shape")
    need(len(diag) == 12, "penalty shape")
    for r in rows:
        need(all(type(v) is int and 0 <= v <= P for v in r), "bad weight")
    need(all(type(v) is int and 0 <= v <= W // 8 for v in diag), "bad penalty")
    return rows, diag


def knot_costs(rows):
    # All sixteen sign tuples, with no classification of their split.
    prices = []
    for signs in product((-1, 1), repeat=4):
        dots = [sum(signs[i] * signs[j] for i, j in family) for family in PAIRS]
        mono = len(set(signs)) == 1
        prices.append([4 * P * mono - sum(x * y for x, y in zip(dots, w)) for w in zip(*rows)])
    need(all(0 <= z <= 4 * P for r in prices for z in r), "invalid costs")
    return np.array(prices, dtype=np.int64).T


def crossing(h, i, gap):
    # Integrate the positive part of an affine function twice, clipping
    # against the four corners of a rectangle. No regime classification.
    if not i:
        return F()
    a, b = h + i, i
    value = 0
    for k in range(max(0, (i * gap - i) // h - 1), (i * gap + i - 1) // h + 1):
        x = a + b - abs(2 * i * gap - (2 * k + 1) * h)
        value += sum(
            sign * max(0, x - cut) ** 2
            for sign, cut in [(1, 0), (-1, 2 * a), (-1, 2 * b), (1, 2 * (a + b))]
        )
    return F(value * (1 + int(gap == 0)), 8 * a * b)


def kernels(rows):
    # Build full symmetric matrices by writing each admissible diagonal
    # interval, including ties on either test. Compute the variation
    # bound at the same time. Intermediate scalar arithmetic is Python int.
    need(M % (3 * N) == 0, "knots must be aligned with the cell boundaries")
    need(SCALE % W == 0 and 2 * SCALE * (W // 8) // W + 12 * SCALE // M < LIMIT, "matrix size")
    total = np.zeros((M, M), dtype=np.int64)
    variation = F()
    for h in (1, 2, 3):
        block = np.zeros_like(total)
        centers = [h * (2 * j + 1) for j in range(M)]
        unit = M * h // (3 * N)
        den = unit * P * 2 * h * M
        need(SCALE % den == 0, "matrix scale")
        for row, family in zip(rows, PAIRS):
            for left, right in family:
                if right - left != h:
                    continue
                i, j = left, 3 - right
                for gap in range(N * unit + 1):
                    # Intersect [gap-1,gap+1] with the knot intervals
                    # that it meets in positive length.
                    segments = [
                        l for l in range(N) if l * unit < gap + 1 and (l + 1) * unit > gap - 1
                    ]
                    peak = max(max(row[l : l + 2]) for l in segments)
                    slope = 3 * N * max(abs(row[l + 1] - row[l]) for l in segments)
                    jump = peak * (crossing(h, i, gap) + crossing(h, j, gap))
                    start = bisect_left(centers, 2 * gap * i)
                    stop = M - gap - bisect_left(centers, 2 * gap * j)
                    smooth = F(max(0, stop - start) * slope, 3 * M * h)
                    variation += (smooth + jump) * (1 + int(gap > 0)) / (2 * h * M * M * P)
                    if start >= stop:
                        continue
                    l = segments[0]
                    z = gap - unit * l
                    need(0 <= z <= unit and 0 <= start < stop <= M - gap, "gap")
                    weight = (row[l] * (unit - z) + z * row[l + 1]) * (SCALE // den)
                    need(0 <= weight <= SCALE // M, "matrix summand")
                    ids = np.arange(start, stop)
                    block[ids, ids + gap] += weight
                    if gap:
                        block[ids + gap, ids] += weight
        need(np.array_equal(block, block.T), "symmetry")
        need(np.array_equal(block, block[::-1, ::-1]), "reflection")
        total += block
        if h != 1:
            yield str(h), block, None
    need(variation == F(767623829, 2985984000000) < F("0.000257076"), "variation")
    print("Variation", variation, float(variation), flush=True)
    yield "sum", total, variation


def dominance(A):
    # Rotate the coordinate order before rounding an independently
    # proposed factor. Only exact integer checks certify the result.
    n = len(A)
    need(n == M // 2 and np.array_equal(A, A.T), "folded size or symmetry")
    need(A.dtype == np.int64, "matrix type")
    ids = np.r_[np.arange(0, n, 2), np.arange(1, n, 2)]
    A = A[np.ix_(ids, ids)]
    work = A.astype(float)
    work.flat[:: n + 1] -= SCALE / 1_000_000
    factor = np.rint(np.linalg.cholesky(work))
    need(np.isfinite(factor).all() and np.abs(factor).max() < 30_000_000, "factor range")
    L = factor.astype(np.int64)
    need(np.count_nonzero(np.triu(L, 1)) == 0, "nontriangular proposal")
    bound = max(abs(int(A.min())), abs(int(A.max())))
    limit = max(abs(int(L.min())), abs(int(L.max())))
    need(n * limit**2 + bound < LIMIT, "signed matrix product overflow")
    # Compute only blocks meeting the lower triangle. Sum off-diagonal
    # absolute values in Python integers, charging both endpoints.
    margin = [0] * n
    for lo in range(0, n, 96):
        hi = min(n, lo + 96)
        E = A[lo:hi, :hi] - L[lo:hi, :hi] @ L[:hi, :hi].T
        for k, row in enumerate(E, lo):
            margin[k] += int(row[k])
            for j, v in enumerate(row[:k].tolist()):
                margin[k] -= abs(v)
                margin[j] -= abs(v)
    need(min(margin) > 0, ("dominance", min(margin)))
    return min(margin)


def quadratic(rows, diag):
    # The six residue vectors explicitly diagonalize all three averages.
    vectors = [(1,) * 6, (1, -1) * 3, (1, -1, 0) * 2, (1, 1, -2) * 2]
    vectors += [tuple(a * b for a, b in zip(vectors[1], v)) for v in vectors[2:]]
    for i, v in enumerate(vectors):
        need(
            any(v) and all(sum(x * y for x, y in zip(v, u)) == 0 for u in vectors[:i]),
            "residue basis",
        )
        for h in (1, 2, 3):
            eigen = int(i == 0 or i == 1 and h == 2 or i in (2, 3) and h == 3)
            need(
                all(sum(v[r % h :: h]) == (6 // h) * eigen * v[r] for r in range(6)),
                "residue reduction",
            )
    d = [z for z in diag for _ in range(M // (2 * len(diag)))]
    need(len(d) * 2 == M and min(d) >= 0, "diagonal range")
    penalty = F(sum(d), len(d) * W)
    need(penalty == F(188723, 120000000) < F("0.001572692"), "mean penalty")
    print("Diagonal penalty", penalty, float(penalty), flush=True)
    k = M // 2
    for name, block, variation in kernels(rows):
        for parity in [1, -1]:
            A = block[:k, :k] + parity * block[k:, :k][::-1]
            A.flat[:: k + 1] += np.array(d, dtype=np.int64) * (SCALE // W)
            print("Margin", name, parity, dominance(A), flush=True)
    return (penalty + variation) / 4


# Process the word from right to left. The low bit in a 13-bit extension
# is its new leftmost symbol. This retains both members of each sign orbit.
EXT = np.arange(8192, dtype=np.int64).reshape(4096, 2)
BITS = [(EXT >> j) & 1 for j in range(13)]
PATTERN = {h: sum(BITS[h * j] << (3 - j) for j in range(4)) for h in STEPS}
INDEX = {
    (h, m): sum((BITS[h * (m - 1 - j)] ^ BITS[h * (m - 1)]) << (j - 1) for j in range(1, m))
    for (h, m) in [(1, 4), (1, 5), (1, 7), (2, 4), (2, 7), (3, 4), (3, 5)]
}

ROOT = Path(__file__).resolve().parent
U, V, T, SHORT, PARTS = 4, 4, 4096, 700, 2
STEPS_ALL = sorted(2**i * 3**j for j in range(V) for i in range(U))
BASES = sorted(d for d in STEPS_ALL if 4 * d in STEPS_ALL)
ASSIGN = {g: ([1, 2, 4] if g % 2 else [4]) for g in BASES}
need(sorted(g * d for g in BASES for d in ASSIGN[g]) == STEPS_ALL, "partition")


def transfers(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    need(type(data) is list, "transfer file")
    vectors = {}
    for a, b, entries in data:
        need(type(a) == type(b) == int and 0 <= 3 * a <= b and b > 0, "endpoint")
        t = F(a, b)
        need(t not in vectors, "duplicate endpoint")
        moves = defaultdict(list)
        seen = set()
        for g, q, m, z in entries:
            need(all(type(v) == int for v in (g, q, m)) and g in BASES and g * q in BASES, "groups")
            need((q, m) in ((2, 4), (2, 7), (3, 4), (3, 5)), "transfer length")
            need((g, q, m) not in seen, "duplicate")
            seen.add((g, q, m))
            need(
                type(z) == list
                and len(z) == 1 << (m - 1)
                and all(type(v) == int and abs(v) <= P for v in z),
                "price",
            )
            rates = np.array(z, dtype=np.int64)
            moves[g].append((q, m, rates))
            moves[g * q].append((1, m, -rates))
        vectors[t] = moves
    return vectors


def endpoints():
    # Build the outer chord partition. Split each chain-length interval
    # at these points and integrate its contributions to the two endpoints.
    knots = {F(k, 3 * N * d) for d in STEPS_ALL for k in range(N + 1)}
    k = 3
    while k < T:
        knots.add(F(1, k))
        k += max(1, k // 24)
    knots.add(F(1, T))
    base = sorted(knots)
    for x, y in zip(base, base[1:]):
        if 55 * x >= 1:
            knots.update(((PARTS - i) * x + i * y) / PARTS for i in range(1, PARTS))
    mesh = sorted(knots)
    weights = defaultdict(lambda: defaultdict(F))
    checks = [F(), F()]
    for l in range(3, T + 1):
        region = int(l == T)
        p, q = (F(0), F(1, T)) if region else (F(1, l + 1), F(1, l))
        tmp = [p] + mesh[bisect_right(mesh, p) : bisect_left(mesh, q)] + [q]
        for a, b in zip(tmp, tmp[1:]):
            middle = (a + b) / 2
            j = bisect_right(mesh, middle)
            x, y = mesh[j - 1 : j + 1]
            need(x <= a < b <= y, "cell containment")
            for z, mul in [(a, 1), (middle, 4), (b, 1)]:
                terms = (
                    [(SHORT, F(1, SHORT) - z)]
                    if region
                    else [(l, (l + 1) * z - 1), (l + 1, 1 - l * z)]
                )
                for length, scale in terms:
                    need(scale >= 0, "sign")
                    area = mul * scale * (b - a) / 6
                    checks[region] += area
                    weights[x][length] += area * (y - z) / (y - x)
                    weights[y][length] += area * (z - x) / (y - x)
    need(checks == [(F(1, 9) - F(1, T * T)) / 2, F(1, SHORT * T) - F(1, 2 * T * T)], "areas")
    need(set(weights) == knots, "all endpoints")
    print("Chord cells", len(knots) - 1, flush=True)
    return weights


def prices(t, costs):
    b = t.denominator
    result = {}
    for h in STEPS_ALL:
        k, r = divmod(min(N * b, t.numerator * 3 * N * h), b)
        result[h] = (b - r) * costs[k] + r * costs[min(k + 1, N)]
    return result


def minima(length, b, g, costs, trans):
    need(1 <= length <= T and 1 <= b <= 10**7 and 40 * b * P * length < LIMIT, "cost overflow")
    increments = defaultdict(list)
    for d in ASSIGN[g]:
        increments[3 * d + 1].append(costs[g * d][PATTERN[d]])
    for q, m, z in trans:
        increments[(m - 1) * q + 1].append(b * z[INDEX[q, m]])
    delta = np.zeros_like(EXT)
    buffer = np.empty_like(EXT)
    best = np.zeros(4096, dtype=np.int64)
    result = [0]
    for n in range(1, length + 1):
        for extra in increments.get(n, ()):
            delta += extra
        # The 12 right-hand positions start with arbitrary dummy signs.
        # A term is charged only when all its positions exist.
        np.add(best[:, None], delta, out=buffer)
        np.minimum(buffer[:2048], buffer[2048:], out=best.reshape(2048, 2))
        result.append(int(best.min()))
    return result


def count(words, prices_at_t, t, links):
    total = {l: 0 for l in words}
    for g in BASES:
        v = minima(1 + (max(words) - 1) // g, t.denominator, g, prices_at_t, links.get(g, []))
        for l in words:
            q, r = divmod(l, g)
            total[l] += g * v[q]
            if r:
                total[l] += r * (v[q + 1] - v[q])
    return total


def replay(costs, z):
    rule = endpoints()
    need(set(z) <= set(rule), "unknown endpoint")
    total = F()
    for i, (t, words) in enumerate(rule.items()):
        ts = prices(t, costs)
        direct = count(words, ts, t, {})
        alternate = count(words, ts, t, z[t]) if t in z else direct
        total += sum(max(direct[l], alternate[l]) * weight for l, weight in words.items()) / (
            t.denominator * P
        )
        if i % 150 == 0:
            print("Endpoint", i, flush=True)
    # Independent density from the two finite geometric sums.
    density = F(1, sum(F(1, 2**i) for i in range(U)) * sum(F(1, 3**j) for j in range(V)))
    return density * total / 4


def main():
    rows, diag = read(ROOT / "weights.json")
    costs = knot_costs(rows)
    z = transfers(ROOT / "transfers.json")
    gross = replay(costs, z)
    print("Gross", 10**15 * gross // 1, "/ 10^15 (floor)", flush=True)
    need(gross > F("0.00623528"), "chain target")
    value = gross - quadratic(rows, diag)
    print("Lower bound", 10**15 * value // 1, "/ 10^15 (floor)", flush=True)
    need(value > F("0.0057778") > F(1, 174), "threshold")
    need(10**15 * value // 1 == 5777842920327, "published floor")
    print("PASS")


if __name__ == "__main__":
    main()
