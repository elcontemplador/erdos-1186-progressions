"""Optional cutting-plane search for the knot weights and the diagonal penalty."""

import sys
from fractions import Fraction as FQ
from collections import defaultdict
from pathlib import Path
import json
from time import perf_counter as clock
import highspy as hi
import numpy as np
from scipy.sparse import csr_matrix
from fit import Network, design, forms, eigcuts, TYPES, HERE


def mass(U, V):
    return 2 ** (U - 1) * 3 ** (V - 1) / (2 * (2**U - 1) * (3**V - 1))


def adding(H, G, v):
    if not len(v):
        return
    A = csr_matrix(G)
    H.addRows(
        len(v), np.full(len(v), -hi.kHighsInf), np.array(v), A.nnz, A.indptr, A.indices, A.data
    )


def grid(T, parts, N, U, V):
    kp = {FQ(1, l) for l in range(3, T + 1)}
    kp.update(
        FQ(k, 3 * N * h)
        for h in [2**i * 3**j for i in range(U) for j in range(V)]
        for k in range(N + 1)
        if k <= N * h
    )
    base = sorted(kp)
    knots = sorted(
        kp
        | {
            a + (y - a) * j / parts
            for a, y in zip(base, base[1:])
            for j in range(1, parts)
            if a >= FQ(1, 28)
        }
    )
    terms = defaultdict(float)
    b = min(540, int(T * 0.6))
    for x, y in zip(knots, knots[1:]):
        if y <= FQ(1, T):
            vals = [(b, FQ(1, b) - x, FQ(1, b) - y)]
        else:
            l = int(1 / y)
            vals = [(l, (l + 1) * x - 1, (l + 1) * y - 1), (l + 1, 1 - l * x, 1 - l * y)]
        for l, u, v in vals:
            # coarse grouping of the longer chains
            for z, c in [(x, 2 * u + v), (y, u + 2 * v)]:
                m = l
                if l >= 40 and y > FQ(1, T):
                    step = (
                        1
                        if l < 72
                        else 3
                        if l < 140
                        else 7
                        if l < 240
                        else 15
                        if l < 400
                        else 30
                        if l < 600
                        else 60
                    )
                    m = round(l / step) * step
                    z = FQ(1, m)
                if y <= FQ(1, T):
                    m = b
                real = min(m, b)
                terms[real, z] += float((y - x) * c / 6) * l / real
    return (
        np.array([l for l, t in terms]),
        np.array([float(t) for l, t in terms]),
        np.array(list(terms.values())),
    )


def optimize(U, W, T, parts, N, D, M, name, steps=80, seed=HERE.parent / "weights.json", mode=3):
    t0 = clock()
    L, t, d = grid(T, parts, N, U, W)
    ratio = float(mass(U, W))
    n, m, g = len(t), 6 * (N + 1), 6 * (N + 1) + D
    solvers = [Network(l, U, W) for l in L]
    F = [design(ti * op.base, N) for ti, op in zip(t, solvers)]
    p0 = np.tile([4.0] + [0] * 9, 3)
    forms0 = forms(M, N, D)
    target = 1e4 * np.r_[np.zeros(m), np.ones(D) * 0.25 / D, -d * ratio]
    lo = np.r_[
        np.full(4 * (N + 1), -0.2),
        np.full(2 * (N + 1), -0.4),
        np.zeros(D),
        np.full(n, -hi.kHighsInf),
    ]
    up = np.r_[
        np.full(4 * (N + 1), 1.2),
        np.full(2 * (N + 1), 0.4),
        np.full(D, 0.08),
        np.full(n, hi.kHighsInf),
    ]
    spec = []
    rhs = []
    ea = np.eye(g)
    for i in range(N + 1):
        ids = np.arange(6) * (N + 1) + i
        early = i <= int(np.ceil(3 * N / 32))
        if early or (mode & 1):
            for j in range(8):
                spec.append(-TYPES[j] @ ea[ids])
                rhs.append(4.0 * (j == 0))
        if early or i == N or (mode & 2):
            lo[ids[4:]] = up[ids[4:]] = 0.0
    H = hi.Highs()
    for par, val in [
        ("output_flag", False),
        ("threads", 1),
        ("presolve", "off"),
        ("solver", "simplex"),
        ("simplex_strategy", 1),
        ("dual_feasibility_tolerance", 1e-8),
        ("primal_feasibility_tolerance", 1e-8),
    ]:
        H.setOptionValue(par, val)
    a0 = (np.arange(N) + 0.5) / N
    scale = 1 / (12 * 5400)
    weights = scale * np.vstack(
        [2 * (1 - a0), 1 - a0, 1 - a0, (1 - a0) / 3, 1 - a0 / 3, (1 - 2 * a0 / 3) / 2]
    )
    if mode & 4:
        weights *= 0.25
    H.addCols(n + g, target, lo, up, 0, [], [], [])
    # Introduce one auxiliary variable per first difference.
    for j in range(6):
        for ix in range(N):
            p = j * (N + 1) + ix
            H.addCol(10000 * weights[j, ix], 0.0, 4.0, 0, [], [])
            r = H.getNumCol() - 1
            H.addRow(-hi.kHighsInf, 0.0, 3, [p, p + 1, r], [1.0, -1.0, -1.0])
            H.addRow(-hi.kHighsInf, 0.0, 3, [p, p + 1, r], [-1.0, 1.0, -1.0])
    adding(H, np.c_[np.array(spec), np.zeros((len(spec), n))], rhs)
    data = json.loads(Path(seed).read_text())
    if "x" in data:
        num = data["N"]
        diag = np.array(data["x"][-data["D"] :])
        A = np.array(data["x"][: -data["D"]]).reshape(-1, num + 1)
    else:
        num = data["N"]
        A = np.asarray(data["channels"]) / 10000.0
        diag = np.asarray(data["diagonal"]) / 1e7
    if len(A) == 3:
        A = np.vstack([A, A[-1], np.zeros((2, num + 1))])
    x = np.r_[
        np.array([np.interp(np.arange(N + 1) / N, np.arange(num + 1) / num, c) for c in A]).ravel(),
        np.interp((np.arange(D) + 0.5) / D, (np.arange(len(diag)) + 0.5) / len(diag), diag),
    ]
    x = np.clip(x, lo[:g], up[:g])
    best = -1e6
    seen = set()
    for it in range(steps):
        cost = np.zeros(n)
        total = 0
        cuts = []
        vals = []
        for i, op in enumerate(solvers):
            val, top, co, its = op.solve(p0 + F[i] @ x[:m], 75)
            cost[i] = val
            total += its
            vec = co @ F[i].reshape(-1, m)
            offset = top - vec @ x[:m]
            key = (i, vec.round(7).tobytes(), round(offset, 7))
            if key not in seen:
                seen.add(key)
                y = np.zeros(g + n)
                y[g + i] = 1.0
                y[:m] = -vec
                cuts.append(y)
                vals.append(offset)
        new, loss = eigcuts(x, forms0)
        val = (
            d @ cost * ratio
            - (x[m:].mean() - loss) / 4
            - np.sum(weights * np.abs(np.diff(x[:m].reshape(6, -1))))
        )
        if val > best:
            best = val
            bestx = x.copy()
            Path(name).write_text(
                json.dumps({"N": N, "D": D, "M": M, "T": T, "x": list(x), "gap": loss, "val": val})
            )
        for vector in new:
            cuts.append(np.r_[-vector, np.zeros(n)])
            vals.append(0.0)
        adding(H, cuts, vals)
        H.run()
        if H.getModelStatus() != hi.HighsModelStatus.kOptimal:
            H.clearSolver()
            H.setOptionValue("primal_feasibility_tolerance", 1e-7)
            H.setOptionValue("dual_feasibility_tolerance", 1e-7)
            H.run()
            if H.getModelStatus() != hi.HighsModelStatus.kOptimal:
                raise RuntimeError(H.getModelStatus())
        upper = -H.getObjectiveValue() / 10000
        print(
            it,
            H.getNumRow(),
            total,
            "point",
            round(val, 8),
            "best",
            round(best, 8),
            "relaxed",
            round(upper, 8),
            "gap",
            round(loss, 7),
            "time",
            round(clock() - t0, 3),
            flush=True,
        )
        if upper - best < 2e-7:
            break
        x = np.array(H.getSolution().col_value[:g])
    print(np.round(bestx[:m].reshape(6, -1), 4))
    print(np.round(bestx[m:], 6))


if __name__ == "__main__":
    if len(sys.argv) < 2 or len(sys.argv) > 3:
        raise ValueError("provide a new JSON path and optionally an iteration count")
    dest = Path(sys.argv[1])
    if dest.exists() or dest.suffix != ".json":
        raise FileExistsError(dest)
    steps = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    if steps < 1:
        raise ValueError("steps")
    optimize(3, 4, 1000, 1, 32, 12, 432, dest, steps)
