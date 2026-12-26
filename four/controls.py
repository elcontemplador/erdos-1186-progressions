"""Small exhaustive and negative controls for FOUR.md.

Run python -I -B controls.py. This supplements the full two verifiers.
The mutation checks substitute JSON in memory without modifying any file.
"""

from collections import Counter
from copy import deepcopy
from fractions import Fraction as F
import json
from pathlib import Path
import sys
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import verify  # noqa: F401 - set thread limits before NumPy loads.
import audit
import chains
import error
import exact
import matrix
import numpy as np


P, W = 10_000, 10**7
H = [h for h in range(1, 217) if 216 % h == 0]
GROUPS = sorted(g for g in H if 216 % (4 * g) == 0)
LINKS = [(g, q, m) for g in GROUPS for q, m in ((2, 4), (2, 7), (3, 4), (3, 5)) if q * g in GROUPS]


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def owner(h):
    # Partition by the 2-adic valuation of the original step.
    return h // 4 if h % 4 == 0 else h // 2 if h % 2 == 0 else h


def interpolate(rows, t):
    x = min(96 * t, F(32))
    k = x // 1
    return tuple(row[k] * (1 - (x - k)) + row[min(32, k + 1)] * (x - k) for row in rows)


def direct(words, rows, t, g, links):
    # Charge strings by their first position, in integer units of 1/(Pb).
    # g=0 evaluates the unmodified cost for the full sixteen-step problem.
    count, width = words.shape
    b = t.denominator
    check(80 * width * P * b < 2**62, "control range")
    delta = np.zeros((count, width + 1), dtype=np.int64)
    for h in H:
        if g and owner(h) != g:
            continue
        step = h // g if g else h
        if 3 * step >= width:
            continue
        weights = [v * b for v in interpolate(rows, h * t)]
        check(all(v.denominator == 1 for v in weights), "interpolation units")
        A, B, C = map(int, weights)
        for i in range(width - 3 * step):
            w, x, y, z = words[:, i : i + 3 * step + 1 : step].T
            Q = A * (w * x + y * z) + B * (w * y + x * z) + C * (w * z + x * y)
            R = 4 * P * b * ((w == x) & (x == y) & (y == z)) - Q
            check(int(R.min()) >= 0 and int(R.max()) <= 4 * P * b, "sign costs")
            delta[:, i + 3 * step + 1] += R
    for (p, q, m), price in links.items():
        if g not in (p, p * q):
            continue
        direction, step = (1, q) if g == p else (-1, 1)
        span = step * (m - 1)
        for i in range(width - span):
            # Start at the oldest sign. The nearest preceding symbol
            # becomes the least significant bit after the final shift.
            index = np.zeros(count, dtype=np.int64)
            for col in range(i, i + span, step):
                index = 2 * index + (words[:, col] != words[:, i + span])
            delta[:, i + span + 1] += direction * b * price[index]
    return np.cumsum(delta, axis=1)


def parse(records):
    with patch.object(Path, "read_text", return_value=json.dumps(records)):
        return chains.read_schedule(ROOT / "transfers.json", GROUPS), audit.transfers(
            ROOT / "transfers.json"
        )


def exhaustive(rows, A, record):
    t = F(*record[:2])
    schedule, opposite = parse([record])
    links = schedule[t]
    costs = audit.prices(t, audit.knot_costs(rows))
    width = 14
    words = 1 - 2 * ((np.arange(1 << width, dtype=np.int64)[:, None] >> np.arange(width)) & 1)
    check(len(words) == 16384, "word enumeration")
    for g in GROUPS:
        actual = direct(words, rows, t, g, links)
        check(np.array_equal(actual, actual[::-1]), "global sign symmetry")
        best = actual.min(axis=0).tolist()
        primary = chains.chain(32, A, t, g, width, links)
        replay = audit.minima(width, t.denominator, g, costs, opposite[t].get(g, ()))
        check(best == primary == replay, ("minimum", t, g, best, primary, replay))
    # Verify exact cancellation on all short words and selected long
    # words. The longest seven-sign transfer spans 324 positions and
    # the longest original progression spans 648 positions.
    rng = np.random.default_rng(20261226)
    long = np.vstack(
        (
            np.ones(700, dtype=np.int64),
            1 - 2 * (np.arange(700) % 2),
            1 - 2 * rng.integers(0, 2, (16, 700), dtype=np.int64),
        )
    )
    for sample in (words, long):
        raw = direct(sample, rows, t, 0, {})
        grouped = np.zeros_like(raw)
        for g in GROUPS:
            for residue in range(min(g, sample.shape[1])):
                local = direct(sample[:, residue::g], rows, t, g, links)
                grouped[:, residue + 1 :: g] += np.diff(local, axis=1)
        check(np.array_equal(raw, grouped.cumsum(axis=1)), ("cancellation", t))
    values = chains.endpoint(32, A, t, GROUPS, range(1, width + 1), links)
    exact_cost = direct(words, rows, t, 0, {}).min(axis=0)
    for n, value in values.items():
        check(0 <= value <= F(int(exact_cost[n]), P * t.denominator), ("lower bound", n))
    print("Direct word checks", t, len(links), "links", flush=True)


def matrix_controls(rows, A, D):
    # Reconstruct a small spatial matrix entry by entry at rational
    # coordinates, with the original start and end tests.
    n = 96
    scale = (30_000 * n) ** 2
    got = dict(matrix.assemble(32, A, D, n))
    midpoint = [F(2 * i + 1, 2 * n) for i in range(n)]
    pairs = ((0, 1, 0), (2, 3, 0), (0, 2, 1), (1, 3, 1), (0, 3, 2), (1, 2, 2))
    for i, x in enumerate(midpoint[: n // 2]):
        for j, y in enumerate(midpoint):
            sums = [F() for _ in range(4)]
            for a, b, channel in pairs:
                h = b - a
                t = abs(y - x) / h
                origin = min(x, y) - a * t
                if 0 <= origin and origin + 3 * t <= 1:
                    sums[h] += interpolate(rows, t)[channel] / (P * 2 * h * n)
            sums[0] = sum(sums)
            penalty = F(int(D[i // 4]), W) if i == j else F()
            for h, block in got.items():
                check((sums[h] + penalty) * scale == int(block[i, j]), ("matrix", i, j, h))
    print("Rational midpoint entries", 3 * n * n // 2, flush=True)


def crossing_controls():
    # Clip the unit square of offsets to the region where the test
    # changes truth value. Compute its area by the shoelace formula.
    square = [(F(x), F(y)) for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))]
    for h in (1, 2, 3):
        for i in range(4 - h):
            for gap in range(32):
                area = F()
                for k in range(2 * gap + 5):

                    def signed(vertex):
                        x, y = vertex
                        return h * (k + x) - i * (gap + y - x)

                    center = signed((F(1, 2), F(1, 2)))
                    corners = []
                    for a, b in zip(square, square[1:] + square[:1]):
                        p, q = signed(a), signed(b)
                        if (center >= 0) != (p >= 0):
                            corners.append(a)
                        if (p >= 0) != (q >= 0):
                            corners.append(tuple((p * v - q * u) / (p - q) for u, v in zip(a, b)))
                    polygon = zip(corners, corners[1:] + corners[:1])
                    area += abs(sum((x * v - u * y for (x, y), (u, v) in polygon), F())) / 2
                area *= 1 + (gap == 0)
                check(
                    area == error.crossings(h, i, gap) == audit.crossing(h, i, gap),
                    ("boundary", h, i, gap),
                )
    print("Boundary sums", 6 * 32, flush=True)


def rejects(action, label):
    try:
        action()
    except ValueError:
        return
    raise ValueError(("invalid witness accepted", label))


def negative_controls(weights, record, A):
    count = 0

    def replay_weights(path):
        rows, _ = audit.read(path)
        return audit.knot_costs(rows)

    for change in ("field", "bool", "negative", "penalty", "residual", "shape"):
        bad = deepcopy(weights)
        if change == "field":
            bad["extra"] = 0
        elif change == "bool":
            bad["channels"][1][0] = True
        elif change == "negative":
            bad["channels"][2][0] = -1
        elif change == "penalty":
            bad["diagonal"][0] = 10**7
        elif change == "residual":
            for row in bad["channels"]:
                row[0] = P
        else:
            bad["channels"][0].pop()
        with patch.object(Path, "read_text", return_value=json.dumps(bad)):
            for read in (exact.model, replay_weights):
                rejects(lambda: read(ROOT / "weights.json"), change)
                count += 1
    for change in ("duplicate", "time", "link", "span", "endpoint", "size", "bool", "price"):
        bad = deepcopy(record)
        info = bad[2]
        if change == "duplicate":
            info.append(info[0])
        elif change == "time":
            bad[1] = 0
        elif change == "link":
            info[0][0] = 54
        elif change == "span":
            info[0][2] = 14
        elif change == "size":
            info[0][3].pop()
        elif change == "bool":
            info[0][3][0] = True
        elif change == "price":
            info[0][3][0] = -P - 1
        items = [bad, bad] if change == "endpoint" else [bad]
        with patch.object(Path, "read_text", return_value=json.dumps(items)):
            for read in (lambda p: chains.read_schedule(p, GROUPS), audit.transfers):
                rejects(lambda: read(ROOT / "transfers.json"), change)
                count += 1
    for length, denominator in ((4097, 1), (7, 10**7 + 1)):
        rejects(lambda: chains.chain(32, A, F(1, denominator), 1, length, {}), "range")
        rejects(lambda: audit.minima(length, denominator, 1, {}, ()), "audit range")
        count += 2
    bad_matrix = np.array([[1, 2], [2, 1]], dtype=np.int64)
    for forged in (0.0, 30_000_001.0, np.nan):
        with patch.object(np.linalg, "cholesky", return_value=np.full((2, 2), forged)):
            rejects(lambda: matrix.test(bad_matrix, 30_000 * 96), "proposal")
            with patch.object(audit, "M", 4):
                rejects(lambda: audit.dominance(bad_matrix), "audit proposal")
            count += 2
    print("Rejected malformed inputs or factors", count, flush=True)


def main():
    weight_path, transfer_path = ROOT / "weights.json", ROOT / "transfers.json"
    weights = json.loads(weight_path.read_text(encoding="utf-8"))
    records = json.loads(transfer_path.read_text(encoding="utf-8"))
    rows = weights["channels"]
    n, A, D = exact.model(weight_path)
    check(n == 32 and len(D) == 12 and len(records) == 466, "published dimensions")
    check(sorted(chains.groups(4, 4)) == GROUPS == audit.BASES, "group coverage")
    check(len(H) == 16 and len(LINKS) == 20, "step and transfer coverage")
    moves = Counter(g for p, q, _ in LINKS for g in (p, p * q))
    check(max(moves.values()) <= 8, "position budget")
    schedule = chains.read_schedule(transfer_path, GROUPS)
    check(set(schedule) <= set(chains.grid(4, 4, n, 4096, 2)), "grid")
    check(len(chains.grid(4, 4, n, 4096, 2)) == 531, "endpoint count")
    check(max(80 * t.denominator * P * 4096 for t in schedule) < 2**62, "word budget")
    record = max(records, key=lambda row: len(row[2]))
    exhaustive(rows, A, record)
    # Exercise every possible link, including links not used by the
    # certificate. Use asymmetric prices with both signs and extremes.
    synthetic = [
        [p, q, m, [-P, P] + [(769 * i + 701 * j) % (2 * P + 1) - P for i in range(2, 1 << (m - 1))]]
        for j, (p, q, m) in enumerate(LINKS)
    ]
    exhaustive(rows, A, [1, 127, synthetic])
    matrix_controls(rows, A, D)
    crossing_controls()
    negative_controls(weights, record, A)
    print("Small controls passed.")


if __name__ == "__main__":
    main()
