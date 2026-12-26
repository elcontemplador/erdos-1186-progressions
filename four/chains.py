"""Independent of the LP software. Prices are witnesses, not assumed optimal."""

from exact import F, MAP, P, require, integral
from pathlib import Path
import numpy as np
import math, json
from time import perf_counter as clock


def groups(U, V):
    return [2**i * 3**j for i in range(U - 2) for j in range(V)]


def grid(U, V, N, T, parts):
    H = [2**i * 3**j for i in range(U) for j in range(V)]
    knots = {F(k, 3 * N * h) for h in H for k in range(N + 1)}
    k = 3
    while k < T:
        knots.add(F(1, k))
        k += max(1, k // 24)
    knots.add(F(1, T))
    base = sorted(knots)
    return sorted(
        knots
        | {
            a + (y - a) * j / parts
            for a, y in zip(base, base[1:])
            for j in range(1, parts)
            if a >= F(1, 55)
        }
    )


def read_schedule(file, bases):
    ans = {}
    for a, b, info in json.loads(Path(file).read_text(encoding="utf-8")):
        require(type(a) == type(b) == int and 0 <= a <= b and b > 0, "time")
        t = F(a, b)
        require(t not in ans, "duplicate point")
        transfers = {}
        for g, q, m, z in info:
            require(
                type(g) == type(q) == type(m) == int
                and g in bases
                and g * q in bases
                and q in (2, 3)
                and m in (4, 7 if q == 2 else 5),
                "link",
            )
            require(
                len(z) == 2 ** (m - 1) and all(type(i) == int and abs(i) <= P for i in z), "price"
            )
            require((g, q, m) not in transfers, "duplicate link")
            transfers[g, q, m] = np.asarray(z, dtype=np.int64)
        ans[t] = transfers
    return ans


MASK = np.arange(4096, dtype=np.int64)
BACK = ((MASK >> 1) ^ (-(MASK & 1))) & 2047


def idx(d, m):
    return sum(((MASK >> (d * j - 1)) & 1) << (j - 1) for j in range(1, m))


IDX = {(d, m): idx(d, m) for d in (1, 2, 3, 4) for m in (4, 5, 7) if d * (m - 1) <= 12}


def chain(N, A, t, g, L, info):
    a, b = t.numerator, t.denominator
    require(1 <= b <= 10**7 and 1 <= L <= 4096 and 80 * b * P * L < 2**62, "range")
    add = np.zeros((13, 4096), dtype=np.int64)
    # For even g the smaller two relative steps are accounted for elsewhere.
    for h in (1, 2, 4) if g % 2 else (4,):
        i, r = divmod(min(3 * N * h * g * a, b * N), b)
        x = (b - r) * A[:, i] + r * A[:, min(i + 1, N)]
        c = MAP @ x
        c[0] += 4 * b * P
        add[3 * h] += c[IDX[h, 4]]
    for (p, q, m), z in info.items():
        if p == g:
            add[q * (m - 1)] += b * z[IDX[q, m]]
        if p * q == g:
            add[m - 1] -= b * z[IDX[1, m]]
    np.cumsum(add, axis=0, out=add)
    best = [0, 0]
    prev = np.zeros(1, dtype=np.int64)
    for i in range(1, L):
        if i < 12:
            m = 1 << i
            prev = prev[BACK[:m] % (m // 2)] + add[i, :m]
        else:
            x = prev[BACK] + add[12]
            prev = np.minimum(x[:2048], x[2048:])
        best.append(int(prev.min()))
    return best


def endpoint(N, A, t, bases, words, info):
    top = max(words)
    vals = {}
    for z in [{}, info] if info else [{}]:
        costs = {h: chain(N, A, t, h, (top + h - 1) // h, z) for h in bases}
        for l in words:
            e = 0
            for h in bases:
                j, r = divmod(l, h)
                e += (h - r) * costs[h][j]
                if r:
                    e += r * costs[h][j + 1]
            price = F(e, P * t.denominator)
            vals[l] = max(vals.get(l, price), price)
    return vals


def evaluate(A, U, V, T, b, parts, file):
    N = A.shape[1] - 1
    bases = groups(U, V)
    ans = read_schedule(file, bases)
    pts = grid(U, V, N, T, parts)
    require(set(ans) <= set(pts), "unscheduled time")
    require(3 <= U <= 6 and 1 <= V <= 6 and 3 <= b <= T <= 4096 and 1 <= parts <= 8, "profile")
    work = {t: set() for t in pts}
    cells = []
    for x, y in zip(pts, pts[1:]):
        sub = {x, y}
        if x >= F(1, T):
            sub.update(F(1, l) for l in range(math.floor(1 / y) + 1, math.ceil(1 / x)))
        local = sorted(sub)
        for u, v in zip(local, local[1:]):
            if y <= F(1, T):
                terms = [(b, F(1, b) - u, F(1, b) - v)]
            else:
                l = math.floor(1 / v)
                require(3 <= l and F(1, l + 1) <= u < v <= F(1, l), "chain split")
                terms = [(l, (l + 1) * u - 1, (l + 1) * v - 1), (l + 1, 1 - l * u, 1 - l * v)]
            for l, c, d in terms:
                work[x].add(l)
                work[y].add(l)
                cells.append((x, y, u, v, l, c, d))
    t0 = clock()
    vals = {}
    for i, t in enumerate(pts):
        vals[t] = endpoint(N, A, t, bases, work[t], ans.get(t, {}))
        if i % 100 == 0:
            print("endpoint", i, round(clock() - t0, 2), flush=True)
    sm = tail = F()
    for x, y, u, v, l, c, d in cells:
        f = vals[x][l]
        g = vals[y][l]
        slope = (g - f) / (y - x)
        z = integral(u, v, c, d, f + (u - x) * slope, f + (v - x) * slope)
        if y <= F(1, T):
            tail += z
        sm += z
    fac = F(2 ** (U - 1) * 3 ** (V - 1), 2 * (2**U - 1) * (3**V - 1))
    print(
        "cells",
        len(pts) - 1,
        "prices",
        len(ans),
        "terms",
        len(cells),
        "gross",
        float(sm * fac),
        "tail",
        float(tail * fac),
        "seconds",
        round(clock() - t0, 2),
        flush=True,
    )
    return sm * fac
