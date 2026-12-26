"""Choose rational weights for the finite-to-asymptotic implication.
This is a numerical search. It does not check the theorem."""

from functools import lru_cache
import math
from pathlib import Path
import numpy as np
from scipy import sparse
from scipy.optimize import linprog
import sys
import time

PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43)
DENS = math.prod(1 - 1 / p for p in PRIMES)
DEN = 100000000
RES = 182
SPAN = 185
STEPS = 45


def products(n):
    v = [1]
    for p in PRIMES:
        extra = []
        pk = p
        while pk <= n:
            extra.extend(a * pk for a in v if a * pk <= n)
            pk *= p
        v.extend(extra)
    return np.array(sorted(v), dtype=np.int64)


@lru_cache(None)
def profiles(kind):
    if kind == "basic":
        return [(1, 1), (182, 1)]
    if kind == "slide":
        return [(v, 1) for v in (1, 14, 30, 58, 90, 122, 154, 174, 182)]
    if kind == "pair":
        return (
            [(1, 1), (182, 1)]
            + [(2, z) for z in range(2, 91, 8)]
            + [(3, z) for z in range(6, 61, 8)]
            + [(v, 1) for v in (18, 58, 90, 158)]
        )
    if kind == "many":
        return sorted(
            set(
                profiles("pair")
                + [(v, 1) for v in range(2, 182, 8)]
                + [
                    (v, z)
                    for z in range(2, 91, 4)
                    for v in range(2, 1 + 182 // z)
                    if v in (2, 3, 4, 5, 7, 8, 11, 14, 18, 22, 32, 40, 50, 62)
                ]
            )
        )
    raise ValueError(kind)


@lru_cache(None)
def pressure(marks, spacing):
    q = 186 - 4 * np.arange(1, STEPS + 1)
    assert marks * spacing <= 182
    return np.minimum(marks, (q + spacing - 1) // spacing) / marks


def primitive(x, u, marks, spacing, tab):
    # Up to, excluding L=x. At i-th mark z=185+i, the gain from
    # a chain of length L is min(u,max(L-u*z,0)).
    if x == 0 or marks == 182:
        assert marks == 182 and spacing == 1
        if x == 0:
            return 1 / (2 * SPAN * RES * u)
        flag = np.maximum(x - 1 - u * SPAN, 0)
        return flag * (flag + 1) / (2.0 * u * SPAN * x * (x - 1) * RES)
    D = np.arange(marks) * spacing
    b = (SPAN + D)[None, :]
    U = u[:, None]
    count = np.maximum(0, (x - 1 - U * (b + 1)) // (RES * U) + 1)
    z = (b + RES * count) * U
    partial = np.maximum(0, x - 1 - z)
    return np.mean(
        tab[count, D] / U + (partial * (partial + 1) / z - count * U) / (2 * x * (x - 1)), axis=1
    )


def band(x, y, pr, all_u):
    if y == 0:
        pr = [(182, 1)]
        u = all_u
    else:
        u = all_u[all_u * SPAN < y - 1]
    tab = None
    if y:
        nr = max(1, (y + RES - 1) // RES + 1)
        z = np.arange(SPAN, SPAN + nr * RES, dtype=float)
        tab = np.vstack(
            [np.zeros((1, RES)), np.cumsum((0.5 / (z * (z + 1))).reshape(-1, RES), axis=0)]
        )
    costs = np.vstack([pressure(*p) for p in pr])
    rewards = np.vstack([primitive(y, u, *p, tab) - primitive(x, u, *p, tab) for p in pr])
    values = (u[:, None] * np.arange(1, STEPS + 1)).reshape(-1)
    ids, inv, counts = np.unique(values, return_inverse=True, return_counts=True)
    mask = counts[inv] > 1
    row = inv[mask]
    col = np.flatnonzero(mask) // STEPS
    index = np.flatnonzero(mask) % STEPS
    n = len(u)
    best = np.argmax(rewards, axis=0)
    used = np.ones((len(pr), n), dtype=bool)
    # A full charge for all possibly shared tests is redundant
    # whenever it earns less than the best choice of that kind.
    for j in range(len(pr)):
        limit = np.ones(n, dtype=float)
        forbid = costs[j][index] < 1 - 1e-10
        limit[col[forbid]] = 0
        used[j, (limit > 0) & (best != j)] = False
    ids2, idx = np.unique(row, return_inverse=True)
    m = sparse.vstack([sparse.eye(n, format="csr")], format="csr")
    shape = (len(ids2), n)
    blocks = [
        sparse.vstack([m, sparse.coo_matrix((v[index], (idx, col)), shape=shape)], format="csr")
        for v in costs
    ]
    mask = used.ravel()
    mat = sparse.hstack(blocks, format="csc")[:, mask]
    b = rewards.ravel()[mask]
    f = linprog(
        -b * 1e13,
        A_ub=mat,
        b_ub=np.ones(mat.shape[0]),
        bounds=(0, None),
        method="highs",
        options={"presolve": True},
    )
    if not f.success:
        raise RuntimeError(f.message)
    w = np.maximum(0.0, f.x)
    q = np.floor(w * DEN / (1e-10 + max(1.0, np.max(mat @ w)))).astype(np.int64)
    nz = np.flatnonzero(q)
    items = [(int(u[t % n]), *pr[t // n], int(q[i])) for i, t in zip(nz, np.flatnonzero(mask)[nz])]
    return 8 * DENS * (b @ q) / DEN, items


def run(name, kind, split, maxu):
    all_u = products(maxu)
    top = 185 * maxu + 1
    score = 0
    x = 186
    start = time.monotonic()
    count = 0
    with Path(name).open("x", encoding="ascii") as f:
        while x:
            step = (
                split if x < 8000 else max(split * 2, 0.08) if x < 40000 else max(split * 3, 0.16)
            )
            y = 0 if x >= top else min(top, max(x + 1, int(x * (1 + step) + 0.5)))
            pr = (
                profiles(kind)
                if y < 10000
                else profiles("slide")
                if y < 50000
                else profiles("basic")
            )
            credit, items = band(x, y, pr, all_u)
            print(x, y, *[x0 for record in items for x0 in record], file=f, flush=True)
            count += len(items)
            score += credit
            print(
                x,
                y,
                len(items),
                count,
                "%.12g" % score,
                round(time.monotonic() - start, 2),
                flush=True,
            )
            x = y


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Supply one new output filename")
    run(sys.argv[1], "many", 0.018, 12288)
